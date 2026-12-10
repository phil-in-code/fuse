"""Email Lists & Addresses.

The set of endpoints supports the management of a user’s email subscription status,
supporting bidirectional sync between Braze and other email systems or your own database.

Resources:
https://www.braze.com/docs/api/endpoints/email

"""

from __future__ import annotations

import warnings
from typing import Any

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.exceptions import MissingIdentifierError
from fuse.endpoints.handlers.validation import if_greater_than
from fuse.endpoints.models.common import RequestFields

# Braze no longer documents GET and DELETE /users/subscription: their pages
# redirect to the subscription groups index (checked December 2026).
_USERS_SUBSCRIPTION_DEPRECATED = (
    "{method}() is deprecated and will be removed in a future release: "
    "Braze no longer documents {route} /users/subscription. {instead}"
)


def _warn_users_subscription(method: str, route: str, instead: str) -> None:
    warnings.warn(
        _USERS_SUBSCRIPTION_DEPRECATED.format(
            method=method, route=route, instead=instead
        ),
        DeprecationWarning,
        stacklevel=3,
    )


class Email(ClientCore):
    """Represents the Email endpoints which provide various email management functionalities.

    The Email service interacts with an external platform (Braze) to manage email-related
    features such as handling subscription states, listing hard bounces, unsubscribes,
    and modifying email settings. This class extends from `ClientCore`, thereby
    inheriting its foundational capabilities while adding email-specific functionalities.

    :ivar api_key: The API key used for authenticating requests to the Braze API.
    :type api_key: str
    :ivar region: The geographical region where the API operates.
    :type region: str
    :ivar timeout: The timeout duration for API requests.
    :type timeout: int
    """

    def delete_subscription_state(
        self, email: str | None = None, phone: str | None = None
    ) -> BrazeResponse:
        """Deletes the subscription state for a user based on the provided identifier.

        .. deprecated:: 0.12.0
           Braze no longer documents ``DELETE /users/subscription``. Use
           :meth:`change_subscription_status` to set a user's email
           subscription state instead. This method will be removed in a
           future release.

        This method removes the subscription state of a user identified by either their email or phone number.
        At least one identifier must be provided. If both identifiers are given, subscription
        state will be updated for both.

        :param email: The email address of the user whose subscription state is to be deleted.
            This parameter is optional.
        :type email: str | None
        :param phone: The phone number of the user whose subscription state is to be deleted.
            This parameter is optional.
        :type phone: str | None
        :return: Returns a BrazeResponse object indicating the result of the deletion
            request.
        :rtype: BrazeResponse
        :raises MissingIdentifierError: Raised if none of the identifiers (`email` or `phone`)
            are provided.
        """

        _warn_users_subscription(
            "delete_subscription_state",
            "DELETE",
            "Use change_subscription_status() instead.",
        )
        data: dict[str, Any] = {}

        if not any([email, phone]):
            raise MissingIdentifierError("one of `email` or `phone` required")

        if email:
            data.update({RequestFields.User.email: email})

        if phone:
            data.update({RequestFields.User.phone: phone})

        return self.api_delete("users/subscription", data)

    def list_hard_bounces(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        limit: int = 100,
        offset: int | None = None,
        email: str | None = None,
    ) -> BrazeResponse:
        """Retrieves a list of hard bounce events for emails. A hard bounce occurs when an
        email cannot be delivered permanently due to issues such as an invalid email
        address.

        The method requires at least one of the following parameters:
        `start_date`, `end_date`, or `email`. The results can be constrained with
        optional parameters like `limit` and `offset`.

        :param start_date: The starting date for the range of the query. Optional.
        :param end_date: The ending date for the range of the query. Optional.
        :param limit: The maximum number of results to return (default is 100; cannot
            exceed 500). Optional.
        :param offset: The number of records to skip before beginning to return results.
            Useful for pagination. Optional.
        :param email: The email address to filter results by. Optional.
        :return: An instance of `BrazeResponse` containing the results of the query.
        """

        data: dict[str, Any] = {}

        if not any([email, start_date, end_date]):
            raise MissingIdentifierError(
                "one of `start_date`, `end_date` or `email` required"
            )

        if start_date:
            data.update({RequestFields.Filter.start_date: start_date})

        if end_date:
            data.update({RequestFields.Filter.end_date: end_date})

        if limit:
            if_greater_than(limit, 500)
            data.update({RequestFields.Filter.limit: limit})

        if offset:
            data.update({RequestFields.Filter.offset: offset})

        if email:
            data.update({RequestFields.User.email: email})

        return self.api_get("email/hard_bounces", data)

    def list_subscription_state(
        self, email: str | None = None, phone: str | None = None
    ) -> BrazeResponse:
        """Retrieves the subscription state of a user identified by their email or phone number.

        .. deprecated:: 0.12.0
           Braze no longer documents ``GET /users/subscription``. Use
           :meth:`~fuse.endpoints.subscription_groups.SubscriptionGroups.status`
           or
           :meth:`~fuse.endpoints.subscription_groups.SubscriptionGroups.list_groups`
           instead. This method will be removed in a future release.

        This function interacts with the Braze API to fetch the user's subscription state.
        Either the `email` or `phone` argument must be provided to identify the user.
        If neither is provided, a `MissingIdentifierError` is raised.

        :param email: Optional email address of the user for which the subscription state
            should be retrieved.
        :type email: str | None
        :param phone: An optional phone number of the user for which the subscription state
            should be retrieved.
        :type phone: str | None
        :return: A `BrazeResponse` object containing the subscription state of the identified
            user.
        :rtype: BrazeResponse
        :raises MissingIdentifierError: If neither `email` nor `phone` is given.
        """

        _warn_users_subscription(
            "list_subscription_state",
            "GET",
            "Use subscription.status() or subscription.list_groups() instead.",
        )
        data: dict[str, Any] = {}

        if not any([email, phone]):
            raise MissingIdentifierError("requires one of `email` or `phone`")

        if email:
            data.update({RequestFields.User.email: email})

        if phone:
            data.update({RequestFields.User.phone: phone})

        return self.api_get("users/subscription", data)

    def list_unsubscribed(
        self,
        start_date: str | None = None,
        end_date: str | None = None,
        limit: int = 100,
        offset: int | None = None,
        sort: str | None = None,
        email: str | None = None,
    ) -> BrazeResponse:
        """Fetches a list of unsubscribed emails based on the given filters.

        This method allows retrieving unsubscribed email addresses using optional
        query parameters such as date range, search limits, offsets, sorting, and specific email addresses.

        :param start_date: The starting date for the unsubscribe records to retrieve.
                          If provided, must be in the appropriate date format.
        :param end_date: The ending date for the unsubscribe records to retrieve.
                        If provided, must be in the appropriate date format.
        :param limit: The maximum number of unsubscribe records to retrieve. Defaults to 100.
                     Cannot exceed a value of 500.
        :param offset: The starting point for the records retrieval, used for pagination.
        :param sort: The sorting criteria for the results, typically by date or other sorting
                    fields supported by the endpoint.
        :param email: A specific email address to filter and retrieve its unsubscribe status.
        :return: A BrazeResponse object containing the fetched unsubscribe records.
        """

        data: dict[str, Any] = {}

        if not any([email, start_date, end_date]):
            raise MissingIdentifierError(
                "requires one of `start_date`, `end_date` or `email`"
            )

        if start_date:
            data.update({RequestFields.Filter.start_date: start_date})

        if end_date:
            data.update({RequestFields.Filter.end_date: end_date})

        if limit:
            if_greater_than(limit, 500)
            data.update({RequestFields.Filter.limit: limit})

        if offset:
            data.update({RequestFields.Filter.offset: offset})

        if sort:
            data.update({RequestFields.Filter.sort_direction: sort})

        if email:
            data.update({RequestFields.User.email: email})

        return self.api_get("email/unsubscribes", data)

    def change_subscription_status(
        self, email: str | list[str], subscription_state: str
    ) -> BrazeResponse:
        """Changes the subscription status of an email address or multiple email addresses
        to the specified subscription state through the Braze API.

        This method sends a POST request to update the subscription status.

        NOTE: Users can be `opted_in`, `unsubscribed`, or `subscribed` (not specifically opted in or out).

        :param email: The email address or list of email addresses whose subscription status
            needs to be updated.
        :type email: Union[str, List[str]]
        :param subscription_state: The new subscription state to set for the email(s).
            Possible values can include "subscribed", "unsubscribed", or other valid
            statuses recognized by Braze.
        :type subscription_state: str
        :return: A BrazeResponse object representing the response from the API containing
            the result of the subscription status update.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {
            RequestFields.User.email: email,
            RequestFields.Email.subscription_state: subscription_state,
        }

        return self.api_post("email/status", data)

    def remove_hard_bounce(self, email: str | list[str]) -> BrazeResponse:
        """Removes email addresses from the hard bounce suppression list in the Braze account.

        This is used to re-enable communications with email addresses that were previously
        suppressed due to hard bounce events.

        :param email: The email address or a list of email addresses to remove from the hard
                      bounce suppression list.
        :type email: Union[str, List[str]]
        :return: The response object containing details of the operation performed.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {RequestFields.User.email: email}

        return self.api_post("email/bounce/remove", data)

    def remove_spam(self, email: str | list[str]) -> BrazeResponse:
        """Removes the specified email(s) from the spam suppression list.

        The `remove_spam` function allows users to take email addresses or a list of
        email addresses and un-suppress them from the spam list within the Braze
        platform's email system. This is primarily useful for reinstating communication
        through email after their suppression.

        :param email: Email address or list of email addresses to be removed from the
            spam suppression list.
        :type email: Union[str, List[str]]
        :return: Response object containing the outcome of the API call to remove the
            email(s) from the spam list.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {RequestFields.User.email: email}

        return self.api_post("email/spam/remove", data)

    def blocklist_email(self, email: str | list[str]) -> BrazeResponse:
        """Blocks one or multiple email addresses by adding them to the blocklist.

        This function sends a request to blocklist the provided email address(es).
        The blocklisted emails will not be eligible to receive any further
        email communications. The function accepts either a single email string
        or a list of email strings.

        :param email: Email address(es) to be blocklisted. It can be either a single
            email string or a list of email strings. The provided emails must
            follow standard email format.
        :type email: Union[str, List[str]]
        :return: Response received from the Braze API after attempting to blocklist
            the provided email address(es). This response indicates whether
            the operation was successful or if there were issues in the process.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {RequestFields.User.email: email}

        return self.api_post("email/blocklist", data)

    def blacklist_email(self, email: str | list[str]) -> BrazeResponse:
        """Adds the given email or list of emails to the blacklist by sending a
        POST request to the 'email/blacklist' endpoint. This operation is used
        to prevent specified email(s) from receiving further communications.

        NOTICE: this is a legacy endpoint. The `blocklist_email` method should be called instead.

        :param email: A single email or list of emails to be blacklisted.
        :type email: str or list of str
        :return: Response from the Braze API containing the result of the
            blacklist operation.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {RequestFields.User.email: email}

        return self.api_post("email/blacklist", data)
