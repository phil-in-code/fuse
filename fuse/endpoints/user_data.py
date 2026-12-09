"""User Data Endpoints.

The Braze User Data Endpoints allow you to track information on your users by logging data about your users
that comes from outside your mobile app. You can also use this API to delete users for testing or other purposes.

Resources:
https://www.braze.com/docs/api/endpoints/user_data

"""

from __future__ import annotations

import re
from typing import Any

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    OutOfBoundsError,
    UserRequestError,
)
from fuse.endpoints.models.common import Prioritization, RequestFields

# Max objects per /users/track request, combined across attributes, events
# and purchases (current pricing; legacy contracts allow 75 of each).
MAX_TRACK_OBJECTS = 75
# Max objects of each type per /users/track request.
MAX_TRACK_OBJECTS_PER_TYPE = 75

# /users/track/bulk limits: objects per request (1,000 under the current
# bulk rate-limit policy, 10,000 under the older one), objects per user, and
# request body size.
MAX_BULK_OBJECTS = 1_000
MAX_BULK_OBJECTS_LEGACY = 10_000
MAX_BULK_OBJECTS_PER_USER = 100
MAX_BULK_BYTES = 2_000_000

# `group_id` for /users/track request status tracking (beta).
_GROUP_ID = re.compile(r"[A-Za-z0-9._~-]{1,128}")

# Braze accepts exactly one of these per object.
_PRIMARY_IDENTIFIERS = (
    RequestFields.User.external_id,
    RequestFields.User.user_alias,
    RequestFields.User.braze_id,
)


def _identifier(
    external_id: str | None,
    user_alias: dict | None,
    braze_id: str | None,
    email: str | None,
) -> dict | None:
    """Returns the identifier to find the user by: the one primary
    identifier given, else `email`. None if neither was given."""

    primaries = {
        k: v
        for k, v in zip(
            _PRIMARY_IDENTIFIERS, (external_id, user_alias, braze_id)
        )
        if v
    }
    if len(primaries) > 1:
        raise UserRequestError(
            "give only one of `external_id`, `user_alias` or `braze_id`, "
            f"got: {', '.join(primaries)}"
        )

    if user_alias and not (
        isinstance(user_alias, dict)
        and user_alias.get(RequestFields.User.alias_name)
        and user_alias.get(RequestFields.User.alias_label)
    ):
        raise UserRequestError(
            "`user_alias` requires `alias_name` and `alias_label`"
        )

    if primaries:
        return primaries
    if email:
        return {RequestFields.User.email: email}
    return None


def _single_object(obj: dict | list[dict] | None) -> dict | None:
    """Returns the attributes object, accepting a list of one object."""

    if obj is None:
        return None
    if isinstance(obj, list):
        if len(obj) > 1:
            raise UserRequestError(
                "`attributes` takes one object per user. Use the "
                "`track_batch` method for more than one user"
            )
        obj = obj[0] if obj else None
    if obj is not None and not isinstance(obj, dict):
        raise UserRequestError("`attributes` must be an object (dict)")
    return obj


def _object_list(objects: list[dict] | None, name: str) -> list[dict]:
    """Checks that `objects` is a list of objects (dicts)."""

    if not objects:
        return []
    if not isinstance(objects, list) or not all(
        isinstance(o, dict) for o in objects
    ):
        raise UserRequestError(f"`{name}` must be a list of objects (dicts)")
    return objects


def _batch_data(
    attributes: list[dict] | None,
    events: list[dict] | None,
    purchases: list[dict] | None,
) -> dict:
    """Builds the attributes, events and purchases arrays of a request,
    requiring at least one object."""

    data: dict[str, Any] = {
        name: _object_list(objects, name)
        for name, objects in (
            (RequestFields.User.attributes, attributes),
            (RequestFields.User.events, events),
            (RequestFields.User.purchases, purchases),
        )
        if objects
    }
    if not data:
        raise UserRequestError(
            "requires at least one of `attributes`, `events` or `purchases`"
        )
    return data


def _check_counts(
    data: dict, max_objects: int, max_per_type: int | None = None
) -> None:
    """Checks the number of objects in a request, in total and of each
    type."""

    if max_per_type is not None:
        for name, objects in data.items():
            if len(objects) > max_per_type:
                raise UserRequestError(
                    f"max `{name}` objects: {max_per_type}, "
                    f"requested: {len(objects)}"
                )

    total = sum(len(v) for v in data.values())
    if total > max_objects:
        raise UserRequestError(
            f"max objects (combined across attributes, events and "
            f"purchases): {max_objects}, requested: {total}"
        )


def _track_options(
    data: dict, group_id: str | None, skip_optional_event_processing: bool
) -> dict:
    """Adds the optional top-level /users/track fields to `data`."""

    if group_id is not None:
        if not isinstance(group_id, str) or not _GROUP_ID.fullmatch(group_id):
            raise UserRequestError(
                "`group_id` must be 1-128 characters of letters, digits "
                "and . _ ~ -"
            )
        data[RequestFields.UserData.group_id] = group_id

    if skip_optional_event_processing:
        data[RequestFields.UserData.skip_optional_event_processing] = True

    return data


def _bulk_user(obj: dict) -> str:
    """Returns a key for the user an object updates, for counting objects
    per user. Requires an identifier, as /users/track/bulk does."""

    for key in (*_PRIMARY_IDENTIFIERS, RequestFields.User.email):
        if obj.get(key):
            return f"{key}={obj[key]!r}"
    if obj.get(RequestFields.User.phone):
        return f"phone={obj[RequestFields.User.phone]!r}"
    raise MissingIdentifierError(
        "each object requires one of `external_id`, `user_alias`, "
        "`braze_id`, `email` or `phone`"
    )


# Fields Braze requires on each event and purchase object.
_REQUIRED_FIELDS = {
    RequestFields.User.events: ("name", "time"),
    RequestFields.User.purchases: ("product_id", "currency", "price", "time"),
}
# Max purchase `quantity` on /users/track.
MAX_PURCHASE_QUANTITY = 100


def _check_objects(data: dict, max_quantity: int | None = None) -> None:
    """Checks that event and purchase objects have their required fields,
    and that purchase quantities are within `max_quantity`."""

    for name, fields in _REQUIRED_FIELDS.items():
        for index, obj in enumerate(data.get(name, [])):
            missing = [f for f in fields if obj.get(f) in (None, "")]
            if missing:
                raise UserRequestError(
                    f"`{name}[{index}]` is missing required field(s): "
                    f"{', '.join(missing)}"
                )

    if max_quantity is not None:
        for index, obj in enumerate(
            data.get(RequestFields.User.purchases, [])
        ):
            quantity = obj.get("quantity")
            if quantity is not None and not 1 <= quantity <= max_quantity:
                raise UserRequestError(
                    f"`purchases[{index}].quantity` must be from 1 to "
                    f"{max_quantity}, got: {quantity}"
                )


def _check_object_identifier(obj: dict, identifier: dict) -> None:
    """Rejects an object whose own primary identifier differs from the one
    given: Braze rejects objects with more than one."""

    for key in _PRIMARY_IDENTIFIERS:
        if key in obj and obj[key] != identifier.get(key):
            raise UserRequestError(
                f"object has its own `{key}`, which conflicts with the user "
                "identifier given. Pass the identifier as an argument only"
            )


class UserData(ClientCore):
    """Handles user data operations utilizing the Braze API.

    This class extends the functionality of ClientCore to provide methods for managing user
    profiles, tracking user-related events and attributes, handling bulk updates, deleting profiles,
    and merging user profiles. The methods operate on individual or batch user datasets, depending on
    the use case, and ensure adherence to specific request limits and configurations.

    :ivar api_key: API key used for authenticating requests to the Braze API.
    :type api_key: str
    :ivar region: The region associated with the API instance.
    :type region: str
    :ivar timeout: Timeout duration for API requests, in seconds.
    :type timeout: int
    """

    def track(
        self,
        external_id: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        attributes: dict | list[dict] | None = None,
        events: list[dict] | None = None,
        purchases: list[dict] | None = None,
        subscription_groups: list[dict] | None = None,
        merge_objects: bool = False,
        update_existing_only: bool = False,
        *,
        user_alias: dict | None = None,
        braze_id: str | None = None,
        group_id: str | None = None,
        skip_optional_event_processing: bool = False,
    ) -> BrazeResponse:
        """Tracks attributes, events, purchases and subscription groups for
        one user.

        Identify the user with exactly one primary identifier: `external_id`,
        `user_alias` or `braze_id`. With none, `email` is used to find the
        user, then `phone`. When a primary identifier is given, `email` and
        `phone` are stored as profile attributes, as Braze does. Objects must
        not carry a different primary identifier of their own.

        Up to 75 objects are sent in one request: the attributes object plus
        every event and purchase. Use `track_batch` for more than one user.

        Braze responds 201 even when some objects are rejected, so check
        ``res.partial_errors()`` as well as ``res.is_ok()``.

        WARNING: Braze counts a data point for each attribute it processes,
        including custom attributes, which results in billing charges.

        See https://www.braze.com/docs/api/endpoints/user_data/post_user_track

        :param external_id: The user's external ID.
        :param email: The user's email address.
        :param phone: The user's phone number, in E.164 format.
        :param attributes: The user's attributes, as one object. A list
            holding a single object is also accepted.
        :param events: Event objects for the user.
        :param purchases: Purchase objects for the user.
        :param subscription_groups: Subscription group updates, sent in the
            attributes object (one is created if `attributes` is not given).
        :param merge_objects: When True, deep-merges nested custom attribute
            objects rather than overwriting them. Applies to the attributes
            object only.
        :param update_existing_only: When True, only updates an existing
            profile and never creates one.
        :param user_alias: The user's alias, as
            ``{"alias_name": ..., "alias_label": ...}``.
        :param braze_id: The Braze-assigned user ID.
        :param group_id: Tracks processing of the request through
            ``GET /users/track/status`` (beta). 1-128 characters of letters,
            digits and ``. _ ~ -``.
        :param skip_optional_event_processing: When True, Braze skips optional
            processing of the events.
        :return: A BrazeResponse object containing the API response details.
        :raises MissingIdentifierError: If no identifier is given.
        :raises UserRequestError: If the identifiers or objects are invalid (including
            events or purchases missing required fields),
            or more than 75 objects would be sent.
        """

        identifier = _identifier(external_id, user_alias, braze_id, email)
        if identifier is None:
            if not phone:
                raise MissingIdentifierError(
                    "requires one of `external_id`, `user_alias`, "
                    "`braze_id`, `email` or `phone`"
                )
            identifier = {RequestFields.User.phone: phone}

        # Email and phone not used to find the user are profile attributes.
        profile = {
            k: v
            for k, v in (
                (RequestFields.User.email, email),
                (RequestFields.User.phone, phone),
            )
            if v and k not in identifier
        }

        attribute = _single_object(attributes)
        events = _object_list(events, RequestFields.User.events)
        purchases = _object_list(purchases, RequestFields.User.purchases)
        for obj in [attribute or {}, *events, *purchases]:
            _check_object_identifier(obj, identifier)

        # Shared by every object: the identifier, and whether profiles may be
        # created. Omitted, Braze creates a profile for an unknown user.
        default: dict[str, Any] = dict(identifier)
        if update_existing_only:
            default["_update_existing_only"] = True

        data: dict = {}

        if attribute is not None or subscription_groups or profile:
            attribute = {**default, **profile, **(attribute or {})}
            # `_merge_objects` only applies to user attribute objects.
            if merge_objects:
                attribute["_merge_objects"] = True
            if subscription_groups:
                attribute[RequestFields.User.subscription_groups] = (
                    subscription_groups
                )
            data[RequestFields.User.attributes] = [attribute]

        if events:
            data[RequestFields.User.events] = [
                {**default, **e} for e in events
            ]

        if purchases:
            data[RequestFields.User.purchases] = [
                {**default, **p} for p in purchases
            ]

        if not data:
            raise UserRequestError(
                "requires at least one of `attributes`, `events`, "
                "`purchases` or `subscription_groups`"
            )

        _check_counts(data, MAX_TRACK_OBJECTS)
        _check_objects(data, MAX_PURCHASE_QUANTITY)
        _track_options(data, group_id, skip_optional_event_processing)

        return self.api_post("users/track", data)

    def track_batch(
        self,
        attributes: list[dict] | None = None,
        events: list[dict] | None = None,
        purchases: list[dict] | None = None,
        *,
        max_objects: int = MAX_TRACK_OBJECTS,
        group_id: str | None = None,
        skip_optional_event_processing: bool = False,
    ) -> BrazeResponse:
        """Tracks attributes, events and purchases for any number of users.

        Each object must carry its own user identifier.

        Braze's limit on objects per request depends on your contract: 75
        combined across attributes, events and purchases on current
        (MAU-based) pricing, or 75 of each on legacy rate limits. The default
        enforces the combined limit, which is valid on either; pass
        ``max_objects=225`` on a legacy contract. No more than 75 objects of
        each type are ever sent.
        See https://www.braze.com/docs/api/api_limits/

        For large backfills, see `track_bulk`.

        Braze responds 201 even when some objects are rejected, so check
        ``res.partial_errors()`` as well as ``res.is_ok()``.

        :param attributes: A list of user attribute objects.
        :param events: A list of event objects.
        :param purchases: A list of purchase objects.
        :param max_objects: The most objects to allow in the request, from 1
            to 225.
        :param group_id: Tracks processing of the request through
            ``GET /users/track/status`` (beta). 1-128 characters of letters,
            digits and ``. _ ~ -``.
        :param skip_optional_event_processing: When True, Braze skips optional
            processing of the events.
        :return: An instance of BrazeResponse containing the result of the post request.
        :raises OutOfBoundsError: If `max_objects` is not from 1 to 225.
        :raises UserRequestError: If no objects are given, more objects are
            given than allowed, or `group_id` is invalid.
        """

        limit = 3 * MAX_TRACK_OBJECTS_PER_TYPE
        if not 1 <= max_objects <= limit:
            raise OutOfBoundsError(
                f"`max_objects` must be from 1 to {limit}, got: {max_objects}"
            )

        data = _batch_data(attributes, events, purchases)
        _check_counts(data, max_objects, MAX_TRACK_OBJECTS_PER_TYPE)
        _check_objects(data, MAX_PURCHASE_QUANTITY)
        _track_options(data, group_id, skip_optional_event_processing)

        return self.api_post("users/track", data)

    def track_bulk(
        self,
        attributes: list[dict] | None = None,
        events: list[dict] | None = None,
        purchases: list[dict] | None = None,
        *,
        max_objects: int = MAX_BULK_OBJECTS,
    ) -> BrazeResponse:
        """Tracks attributes, events and purchases for many users in one
        request, for large backfills and syncs.

        Uses ``POST /users/track/bulk``, a limited beta: the workspace must
        have it enabled (otherwise Braze responds 404 "Feature not enabled")
        and the API key needs the ``users.track.bulk`` permission. For
        real-time updates, use `track` or `track_batch`, which Braze
        prioritises during peak traffic.

        Each object must carry its own user identifier: one of
        `external_id`, `user_alias`, `braze_id`, `email` or `phone`. The
        endpoint does not support `_update_existing_only` or `group_id`.

        Limits checked before sending: up to 1,000 objects in total (10,000
        under the older bulk rate-limit policy; set `max_objects`), up to 100
        objects per user, and a request body of up to 2 MB.

        Braze responds 201 even when some objects are rejected, so check
        ``res.partial_errors()`` as well as ``res.is_ok()``.

        WARNING: Braze counts a data point for each attribute it processes,
        including custom attributes, which results in billing charges.

        See https://www.braze.com/docs/api/endpoints/user_data/post_user_track_bulk

        :param attributes: A list of user attribute objects.
        :param events: A list of event objects.
        :param purchases: A list of purchase objects.
        :param max_objects: The most objects to allow in the request, from 1
            to 10,000.
        :return: An instance of BrazeResponse containing the result of the post request.
        :raises OutOfBoundsError: If `max_objects` is not from 1 to 10,000.
        :raises MissingIdentifierError: If an object has no user identifier.
        :raises UserRequestError: If no objects are given, or a limit is
            exceeded.
        """

        if not 1 <= max_objects <= MAX_BULK_OBJECTS_LEGACY:
            raise OutOfBoundsError(
                f"`max_objects` must be from 1 to {MAX_BULK_OBJECTS_LEGACY}, "
                f"got: {max_objects}"
            )

        data = _batch_data(attributes, events, purchases)
        _check_counts(data, max_objects)
        _check_objects(data)

        per_user: dict[str, int] = {}
        for objects in data.values():
            for obj in objects:
                user = _bulk_user(obj)
                per_user[user] = per_user.get(user, 0) + 1
                if per_user[user] > MAX_BULK_OBJECTS_PER_USER:
                    raise UserRequestError(
                        f"max objects per user: {MAX_BULK_OBJECTS_PER_USER}, "
                        f"exceeded for {user}"
                    )

        body = self._format_json_payload(data)
        size = len(body.encode() if isinstance(body, str) else body)
        if size > MAX_BULK_BYTES:
            raise UserRequestError(
                f"max request body size: {MAX_BULK_BYTES} bytes, "
                f"requested: {size}"
            )

        return self.api_post("users/track/bulk", data)

    def delete(
        self,
        external_ids: list[str] | None = None,
        *,
        user_aliases: list[dict] | None = None,
        braze_ids: list[str] | None = None,
    ) -> BrazeResponse:
        """Deletes up to 50 user profiles.

        Identify the profiles with one of `external_ids`, `user_aliases` or
        `braze_ids`: Braze accepts only one kind of identifier per request.

        WARNING: Deleting a user profile cannot be undone. It will permanently remove users
        which may cause discrepancies in your data.

        See https://www.braze.com/docs/api/endpoints/user_data/post_user_delete

        :param external_ids: External IDs of the profiles to delete.
        :param user_aliases: Aliases of the profiles to delete, each as
            ``{"alias_name": ..., "alias_label": ...}``.
        :param braze_ids: Braze-assigned IDs of the profiles to delete.
        :return: The response object containing the results of the delete operation.
        :rtype: BrazeResponse
        :raises MissingIdentifierError: If no identifiers are given.
        :raises UserRequestError: If more than one kind of identifier or
            more than 50 profiles are given, or an alias is incomplete.
        """

        given = {
            k: v
            for k, v in (
                (RequestFields.User.external_ids, external_ids),
                (RequestFields.User.user_aliases, user_aliases),
                (RequestFields.User.braze_ids, braze_ids),
            )
            if v
        }
        if not given:
            raise MissingIdentifierError(
                "requires one of `external_ids`, `user_aliases` or `braze_ids`"
            )
        if len(given) > 1:
            raise UserRequestError(
                "give only one of `external_ids`, `user_aliases` or "
                f"`braze_ids`, got: {', '.join(given)}"
            )

        ((name, ids),) = given.items()
        if len(ids) > 50:
            raise UserRequestError(
                f"max profiles for deletion: 50, requested: {len(ids)}"
            )
        if name == RequestFields.User.user_aliases and not all(
            isinstance(a, dict)
            and a.get(RequestFields.User.alias_name)
            and a.get(RequestFields.User.alias_label)
            for a in ids
        ):
            raise UserRequestError(
                "each user alias requires `alias_name` and `alias_label`"
            )

        return self.api_post("users/delete", {name: ids})

    def merge_email(
        self,
        email: str,
        merge_prioritization: list[str] | None = None,
        keep_prioritization: list[str] | None = None,
    ) -> BrazeResponse:
        """Merges user profiles in the system based on the provided email address.

        This function sends a request to merge user data, specifying which profiles to prioritize
        during the merge and handling cases of conflicting information.

        The function allows prioritization of profiles based on predefined order
        or fallback to default prioritization behavior.

        :param email: The email address to identify the profiles involved in the merge.
        :type email: str
        :param merge_prioritization: A list of prioritization rules for the profile to be merged.
            Defaults to ['unidentified', 'most_recently_updated'] if not specified.
        :type merge_prioritization: List[str], optional
        :param keep_prioritization: A list of prioritization rules for the profile to retain.
            Defaults to ['identified', 'most_recently_updated'] if not specified.
        :type keep_prioritization: List[str], optional
        :return: The response from the API indicating the result of the merge operation.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {
            "merge_updates": [
                {
                    "identifier_to_merge": {
                        RequestFields.User.email: email,
                        RequestFields.UserData.prioritization: merge_prioritization
                        if merge_prioritization
                        else [
                            Prioritization.unidentified.value,
                            Prioritization.most_recently_updated.value,
                        ],
                    },
                    "identifier_to_keep": {
                        RequestFields.User.email: email,
                        RequestFields.UserData.prioritization: keep_prioritization
                        if keep_prioritization
                        else [
                            Prioritization.identified.value,
                            Prioritization.most_recently_updated.value,
                        ],
                    },
                }
            ]
        }

        return self.api_post("users/merge", data)

    def track_email_alias(
        self, email: str, alias_name: str, alias_label: str
    ) -> BrazeResponse:
        """Tracks an email and its associated alias details in the Braze platform
        by sending user attributes in a JSON format.

        This function constructs a payload containing user attributes such as the email, alias name, and alias label,
        and sends it to the Braze API. If the operation is successful, a BrazeResponse object indicating the result
        of the API request is returned.

        :param email: A string representing the email address of the user.
        :param alias_name: A string representing the unique alias name assigned to the user.
        :param alias_label: A string representing the label or type of the alias for the user.
        :return: A BrazeResponse object containing the API response data and status.
        """

        data: dict[str, Any] = {
            RequestFields.User.attributes: [
                {
                    "_update_existing_only": False,
                    RequestFields.User.user_alias: {
                        RequestFields.User.alias_name: alias_name,
                        RequestFields.User.alias_label: alias_label,
                    },
                    RequestFields.User.email: email,
                }
            ],
        }

        return self.api_post("users/track", data)

    def identify(
        self, external_id: str, alias_name: str, alias_label: str
    ) -> BrazeResponse:
        """Identifies a user by linking an external ID with a user alias composed of a name and a label.

        This method sends a request to the Braze API to merge or link the user profile
        based on the provided external ID and alias information.

        :param external_id: The external identifier associated with the user.
        :param alias_name: The alias name that uniquely identifies the user.
        :param alias_label: The label describing the alias type for the user.
        :return: A BrazeResponse object containing the result of the API call.
        """

        data: dict[str, Any] = {
            "aliases_to_identify": [
                {
                    RequestFields.User.external_id: external_id,
                    RequestFields.User.user_alias: {
                        RequestFields.User.alias_name: alias_name,
                        RequestFields.User.alias_label: alias_label,
                    },
                }
            ],
            # Not in Braze's current /users/identify docs; kept as sent before.
            "merge_behavior": "merge",
        }

        return self.api_post("users/identify", data)
