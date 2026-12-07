""" Subscription Groups Endpoints.

Use the Subscription Group REST APIs to programmatically manage the subscription groups that you have stored
on the Braze dashboard, on the Subscription Group page. This applies to both SMS and email subscription groups.

Resources:
https://www.braze.com/docs/api/endpoints/subscription_groups

"""
from __future__ import annotations

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.models.common import RequestFields


class SubscriptionGroups(ClientCore):

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def status(
            self,
            subscription_group_id: str,
            external_id: str,
            email: str | None = None,
            phone: str | None = None,
    ) -> BrazeResponse:
        """ Check the subscription status of a user in a specific subscription group.

        This method checks the subscription status of a user in a specified
        subscription group. The user identification can be provided using
        either external ID, email, or phone number. The selection of user
        identifier determines which value will be used to perform the query.

        :param subscription_group_id: A string specifying the unique ID of the
            subscription group.
        :param external_id: A string that uniquely identifies the user
            within Braze. This parameter serves as the primary identifier unless
            an email or phone is provided.
        :param email: An optional string representing the email address
            of the user. If provided, this will override the external ID for
            looking up the subscription status.
        :param phone: An optional string representing the phone number
            of the user. If provided, this will override the external ID for
            looking up the subscription status.
        :return: A `BrazeResponse` object containing the data retrieved from
            the API, representing the subscription status of the user.
        """

        data = {
            RequestFields.SubscriptionGroup.subscription_group_id: subscription_group_id,
            RequestFields.User.external_id: external_id,
        }

        if email:
            data.pop(RequestFields.User.external_id)
            data.update({RequestFields.User.email: email})

        if phone:
            data.pop(RequestFields.User.external_id)
            data.update({RequestFields.User.phone: phone})

        return self.api_get('subscription/status/get', data)

    def list_groups(
            self,
            external_id: str,
            email: str | None = None,
            phone: str | None = None,
            limit: int | None = None,
            offset: int | None = None,
    ) -> BrazeResponse:
        """ Lists groups associated with a user based on their external identifier, email,
        or phone number.

        It retrieves data by making an API GET request to the `subscription/user/status` endpoint,
        allowing optional filtering by limit and offset for paginated results.

        :param external_id: The unique external identifier for a user.
        :type external_id: str
        :param email: The email address of the user. Optional, used as an alternative
                      to `external_id`.
        :type email: str, optional
        :param phone: The phone number of the user. Optional, used as an alternative
                      to `external_id`.
        :type phone: str, optional
        :param limit: Maximum number of records to return. Optional, useful for
                      limiting the results of a paginated response.
        :type limit: int, optional
        :param offset: Number of records to skip. Optional, useful for pagination to
                       retrieve subsequent results.
        :type offset: int, optional
        :return: A `BrazeResponse` object containing the result of the API request,
                 including the groups associated with the user.
        :rtype: BrazeResponse
        """

        data = {RequestFields.User.external_id: external_id}

        if email:
            data.pop(RequestFields.User.external_id)
            data.update({RequestFields.User.email: email})

        if phone:
            data.pop(RequestFields.User.external_id)
            data.update({RequestFields.User.phone: phone})

        if limit:
            data.update({RequestFields.Filter.limit: limit})

        if offset:
            data.update({RequestFields.Filter.offset: offset})

        return self.api_get('subscription/user/status', data)
