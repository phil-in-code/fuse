"""Templates Endpoints.

Using the Template endpoints, you can create and manage your templates for email and Content Blocks.

Resources:
https://www.braze.com/docs/api/endpoints/templates

"""

from __future__ import annotations

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.models.common import RequestFields


class Templates(ClientCore):
    """Represents the Templates class that provides functionality to work with email templates.

    The class enables actions such as retrieving lists of email templates and fetching
    detailed information about specific templates. The methods support filtering, pagination,
    and are specifically tailored to interact with Braze API endpoints.

    :ivar api_key: The API key used for authenticating requests to the Braze API.
    :type api_key: str
    :ivar region: The Braze API region for the account.
    :type region: str
    :ivar timeout: The timeout setting for API requests, in seconds.
    :type timeout: int
    """

    def __init__(self, api_key, region, timeout):
        super().__init__(api_key, region, timeout)

    def list(
        self,
        modified_after: str | None = None,
        modified_before: str | None = None,
        limit: str | None = None,
        offset: str | None = None,
    ) -> BrazeResponse:
        """Fetches a list of email templates based on the provided filters.

        This method allows the user to filter email templates based on modification time
        and supports pagination to limit or offset the items retrieved.

        :param modified_after: A string in ISO 8601 format specifying the start date-time for
            filtering templates that were modified after this time.
        :param modified_before: A string in ISO 8601 format specifying the end date-time for
            filtering templates that were modified before this time.
        :param limit: A string representing the maximum number of email templates to retrieve
            in a single request, for pagination purposes.
        :param offset: A string representing the number of email templates to skip, for
            pagination purposes.
        :return: An instance of `BrazeResponse` object containing the result of the API
            request.
        """

        data = {}

        if modified_after:
            data.update(
                {RequestFields.Template.modified_after: modified_after}
            )

        if modified_before:
            data.update(
                {RequestFields.Template.modified_before: modified_before}
            )

        if limit:
            data.update({RequestFields.Filter.limit: limit})

        if offset:
            data.update({RequestFields.Filter.offset: offset})

        return self.api_get("templates/email/list", data)

    def information(self, template_id: str | None = None) -> BrazeResponse:
        """Retrieve information about a specific email template using its template ID.

        This method sends a GET request to the endpoint `templates/email/info`
        with the specified `template_id` to fetch details about the email
        template. The response contains status and details of the requested
        template.

        IMPORTANT: Templates built using the drag-and-drop editor for email are not supported.

        :param template_id: An optional unique identifier for the email template
            to retrieve information about.
        :type template_id: str, optional
        :return: A BrazeResponse object containing the details of the email
            template information response.
        :rtype: BrazeResponse
        """

        data = {RequestFields.Template.email_template_id: template_id}

        return self.api_get("templates/email/info", data)
