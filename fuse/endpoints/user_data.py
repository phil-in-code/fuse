"""User Data Endpoints.

The Braze User Data Endpoints allow you to track information on your users by logging data about your users
that comes from outside your mobile app. You can also use this API to delete users for testing or other purposes.

Resources:
https://www.braze.com/docs/api/endpoints/user_data

"""

from __future__ import annotations

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    UserRequestError,
)
from fuse.endpoints.models.common import Prioritization, RequestFields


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

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def track(
        self,
        external_id: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        attributes: list[dict] | None = None,
        events: list[dict] | None = None,
        purchases: list[dict] | None = None,
        subscription_groups: list[dict] | None = None,
        merge_objects: bool = False,
        update_existing_only: bool = False,
    ) -> BrazeResponse:
        """Tracks attributes, events, purchases, and subscription groups for a specific user
        identified by `external_id`, `email`, or `phone`.

        This method sends data to the Braze API to update or create user profiles,
        depending on the provided flags and data.

        WARNING: Creating or updating custom attributes incurs data points, resulting in billing charges.

        :param external_id: The unique external identifier for the user.
        :param email: The email address of the user.
        :param phone: The phone number of the user.
        :param attributes: A list of dictionaries representing user attributes.
        :param events: A list of dictionaries representing events associated with the user.
        :param purchases: A list of dictionaries representing purchase data for the user.
        :param subscription_groups: A list of subscription groups linked to the user.
            Requires `attributes` to be provided.
        :param merge_objects: When True, deep-merges nested custom attribute objects rather than
            overwriting them. Applies to the attributes object only.
        :param update_existing_only: When True, prevents the creation of a new user
            profile if the `external_id` does not exist, and only updates existing profiles.
        :return: A BrazeResponse object containing the API response details.
        """

        if not any([external_id, email, phone]):
            raise MissingIdentifierError(
                "requires one of `external_id`, `email` or `phone`"
            )

        # `data` is the root object containing attributes, events and purchases objects.
        data = {}
        # Container for attributes, events and purchases objects.
        default = {}

        if external_id:
            default.update({RequestFields.User.external_id: external_id})

        if email:
            default.update({RequestFields.User.email: email})

        if phone:
            default.update({RequestFields.User.phone: phone})

        # If this value is omitted, Braze will create a new user profile if the `external_id` does not already exist.
        if update_existing_only:
            default.update({"_update_existing_only": True})

        for _obj in [attributes, events, purchases]:
            if _obj:
                if len(_obj) > 1:
                    raise UserRequestError(
                        "greater than one user object provided. Use the `track_batch` method"
                    )

                if not isinstance(_obj, list):
                    raise UserRequestError(f"{_obj} is not of an object-array")

        if not attributes and subscription_groups:
            raise UserRequestError(
                "subscription groups requires parent object: attributes"
            )

        if attributes:
            attribute = {**default, **attributes[0]}

            # `_merge_objects` only applies to user attribute objects (nested custom attributes).
            if merge_objects:
                attribute.update({"_merge_objects": True})

            data.update({RequestFields.User.attributes: [attribute]})

            if subscription_groups:
                data[RequestFields.User.attributes][0].update(
                    {
                        RequestFields.User.subscription_groups: subscription_groups
                    },
                )

        if events:
            data.update(
                {RequestFields.User.events: [{**default, **events[0]}]}
            )

        if purchases:
            data.update(
                {RequestFields.User.purchases: [{**default, **purchases[0]}]}
            )

        return self.api_post("users/track", data)

    def track_batch(
        self, attributes=None, events=None, purchases=None
    ) -> BrazeResponse:
        """Tracks a batch of user-related data, such as attributes, events, and purchases,
        and sends it to the Braze API.

        A request can contain up to 75 objects in total, combined across attributes, events
        and purchases. Braze's limit depends on your contract: 75 combined on current
        (MAU-based) pricing, or 75 of each on legacy rate limits. This method enforces the
        stricter combined limit so requests are valid on either.
        See https://www.braze.com/docs/api/api_limits/

        The method will raise an error if limits are exceeded.

        :param attributes: A list of user attributes to be tracked.
                           Each attribute object represents metadata about individual users.
        :param events: A list of event objects to be tracked.
                       Each event represents user-triggered actions or occurrences.
        :param purchases: A list of purchase objects to be tracked.
                          Each purchase object contains information about transactions made by users.
        :return: An instance of BrazeResponse containing the result of the post request.
        :raises UserRequestError: If the combined number of attribute, event and purchase objects exceeds 75.
        """

        total = sum(
            len(_obj) for _obj in (attributes, events, purchases) if _obj
        )
        if total > 75:
            raise UserRequestError(
                f"max objects (combined across attributes, events and purchases): 75, requested: {total}"
            )

        data = {}

        if attributes:
            data.update({RequestFields.User.attributes: attributes})

        if events:
            data.update({RequestFields.User.events: events})

        if purchases:
            data.update({RequestFields.User.purchases: purchases})

        return self.api_post("users/track", data)

    def delete(self, external_ids: list[str]) -> BrazeResponse:
        """Deletes multiple profiles based on the list of external IDs provided.

        The method sends a POST request to delete the specified user profiles from the system.
        If the number of external IDs exceeds the limit of 50, a UserRequestError is raised.

        WARNING: Deleting a user profile cannot be undone. It will permanently remove users
        which may cause discrepancies in your data.

        :param external_ids: List of external IDs representing the user profiles to be deleted.
                            The list must contain 50 or fewer entries.
        :type external_ids: list[str]
        :return: The response object containing the results of the delete operation.
        :rtype: BrazeResponse
        :raises UserRequestError: If the number of external IDs exceeds the allowed limit of 50.
        """

        if len(external_ids) > 50:
            raise UserRequestError(
                f"max profiles for deletion: 50, requested: {len(external_ids)}"
            )

        data = {RequestFields.User.external_ids: external_ids}

        return self.api_post("users/delete", data)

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

        data = {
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

        data = {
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

        data = {
            "aliases_to_identify": [
                {
                    RequestFields.User.external_id: external_id,
                    RequestFields.User.user_alias: {
                        RequestFields.User.alias_name: alias_name,
                        RequestFields.User.alias_label: alias_label,
                    },
                }
            ],
            "merge_behavior": "merge",
        }

        return self.api_post("users/identify", data)
