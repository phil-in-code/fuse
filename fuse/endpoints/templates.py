"""Templates Endpoints.

Using the Template endpoints, you can create and manage your templates for email and Content Blocks.

Resources:
https://www.braze.com/docs/api/endpoints/templates

"""

from __future__ import annotations

import re
from typing import Any

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.exceptions import (
    MissingFieldError,
    MissingIdentifierError,
    OutOfBoundsError,
    UnsupportedValueError,
)
from fuse.endpoints.handlers.validation import if_greater_than
from fuse.endpoints.models.common import RequestFields

# Limits from the Braze OpenAPI documents for each endpoint (December 2026):
# https://www.braze.com/docs/api/endpoints/templates
MAX_LIST_LIMIT = 1000
# "Up to 400 KB". Counted as 400 * 1024 bytes, the more lenient reading, so
# Fuse never refuses a body Braze would accept.
MAX_EMAIL_BODY_BYTES = 400 * 1024
MAX_CONTENT_BLOCK_NAME = 100
MAX_CONTENT_BLOCK_DESCRIPTION = 250
CONTENT_BLOCK_NAME = re.compile(r"[A-Za-z0-9_-]+")
CONTENT_BLOCK_STATES = ("active", "draft")


def _list_filters(
    modified_after: str | None,
    modified_before: str | None,
    limit: int | None,
    offset: int | None,
) -> dict[str, Any]:
    data: dict[str, Any] = {}

    if modified_after:
        data[RequestFields.Template.modified_after] = modified_after

    if modified_before:
        data[RequestFields.Template.modified_before] = modified_before

    if limit:
        if_greater_than(
            limit,
            MAX_LIST_LIMIT,
            f"`limit` must be {MAX_LIST_LIMIT} or less",
        )
        data[RequestFields.Filter.limit] = limit

    if offset:
        data[RequestFields.Filter.offset] = offset

    return data


def _email_body(body: str) -> str:
    if len(body.encode()) > MAX_EMAIL_BODY_BYTES:
        raise OutOfBoundsError(
            f"`body` must be {MAX_EMAIL_BODY_BYTES // 1024} KB or less"
        )
    return body


def _content_block_name(name: str) -> str:
    if len(name) > MAX_CONTENT_BLOCK_NAME:
        raise OutOfBoundsError(
            f"`name` must be {MAX_CONTENT_BLOCK_NAME} characters or fewer"
        )
    if not CONTENT_BLOCK_NAME.fullmatch(name):
        raise UnsupportedValueError(
            "`name` may only contain letters, numbers, `_` and `-`"
        )
    return name


def _content_block_description(description: str) -> str:
    if len(description) > MAX_CONTENT_BLOCK_DESCRIPTION:
        raise OutOfBoundsError(
            "`description` must be "
            f"{MAX_CONTENT_BLOCK_DESCRIPTION} characters or fewer"
        )
    return description


def _content_block_state(state: str) -> str:
    if state not in CONTENT_BLOCK_STATES:
        raise UnsupportedValueError(
            "`state` must be one of: " + ", ".join(CONTENT_BLOCK_STATES)
        )
    return state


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

    def list(
        self,
        modified_after: str | None = None,
        modified_before: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> BrazeResponse:
        """Fetches a list of email templates based on the provided filters.

        This method allows the user to filter email templates based on modification time
        and supports pagination to limit or offset the items retrieved.

        :param modified_after: A string in ISO 8601 format specifying the start date-time for
            filtering templates that were modified after this time.
        :param modified_before: A string in ISO 8601 format specifying the end date-time for
            filtering templates that were modified before this time.
        :param limit: The maximum number of email templates to retrieve
            in a single request: up to 1,000. Braze returns 100 when omitted.
        :param offset: The number of email templates to skip, for
            pagination purposes.
        :return: An instance of `BrazeResponse` object containing the result of the API
            request.
        :raises OutOfBoundsError: If `limit` is over 1,000.
        """

        return self.api_get(
            "templates/email/list",
            _list_filters(modified_after, modified_before, limit, offset),
        )

    def information(self, template_id: str | None = None) -> BrazeResponse:
        """Retrieve information about a specific email template using its template ID.

        This method sends a GET request to the endpoint `templates/email/info`
        with the specified `template_id` to fetch details about the email
        template. The response contains status and details of the requested
        template.

        IMPORTANT: Templates built using the drag-and-drop editor for email are not supported.

        :param template_id: An optional unique identifier for the email template
            to retrieve information about.
        :type template_id: str | None
        :return: A BrazeResponse object containing the details of the email
            template information response.
        :rtype: BrazeResponse
        """

        data: dict[str, Any] = {
            RequestFields.Template.email_template_id: template_id
        }

        return self.api_get("templates/email/info", data)

    def create(
        self,
        template_name: str,
        subject: str,
        body: str,
        *,
        plaintext_body: str | None = None,
        preheader: str | None = None,
        tags: list[str] | None = None,
        should_inline_css: bool | None = None,
    ) -> BrazeResponse:
        """Creates an email template on the Braze dashboard.

        The response includes the new template's ``email_template_id``, which
        :meth:`update` takes.

        https://www.braze.com/docs/api/endpoints/templates/email_templates/post_create_email_template/

        :param template_name: The name of the email template.
        :param subject: The subject line.
        :param body: The body, which may include HTML; up to 400 KB.
        :param plaintext_body: A plaintext version of the body.
        :param preheader: The preheader some email clients show in previews.
        :param tags: Tags for the template. Each must already exist in Braze.
        :param should_inline_css: Whether to inline CSS for this template.
            Omitted, Braze uses the workspace's default.
        :return: The Braze response.
        :raises MissingFieldError: If `template_name`, `subject` or `body` is
            empty.
        :raises OutOfBoundsError: If `body` is over 400 KB.
        """

        for field, value in (
            ("template_name", template_name),
            ("subject", subject),
            ("body", body),
        ):
            if not value:
                raise MissingFieldError(f"`{field}` is required")

        data: dict[str, Any] = {
            RequestFields.Template.template_name: template_name,
            RequestFields.Template.subject: subject,
            RequestFields.Template.body: _email_body(body),
        }
        data.update(
            self._email_options(
                plaintext_body, preheader, tags, should_inline_css
            )
        )

        return self.api_post("templates/email/create", data)

    def update(
        self,
        email_template_id: str,
        *,
        template_name: str | None = None,
        subject: str | None = None,
        body: str | None = None,
        plaintext_body: str | None = None,
        preheader: str | None = None,
        tags: list[str] | None = None,
        should_inline_css: bool | None = None,
    ) -> BrazeResponse:
        """Updates an email template on the Braze dashboard.

        Only the fields given are sent; Braze keeps the others.

        https://www.braze.com/docs/api/endpoints/templates/email_templates/post_update_email_template/

        :param email_template_id: The email template's API identifier.
        :param template_name: A new name.
        :param subject: A new subject line.
        :param body: A new body, which may include HTML; up to 400 KB.
        :param plaintext_body: A new plaintext version of the body.
        :param preheader: A new preheader.
        :param tags: Tags for the template. Each must already exist in Braze.
        :param should_inline_css: Whether to inline CSS for this template.
            Omitted, the template keeps its current setting.
        :return: The Braze response.
        :raises MissingIdentifierError: If `email_template_id` is empty.
        :raises MissingFieldError: If no field to update is given; Braze
            requires at least one.
        :raises OutOfBoundsError: If `body` is over 400 KB.
        """

        if not email_template_id:
            raise MissingIdentifierError("`email_template_id` is required")

        data: dict[str, Any] = {}
        if template_name is not None:
            data[RequestFields.Template.template_name] = template_name
        if subject is not None:
            data[RequestFields.Template.subject] = subject
        if body is not None:
            data[RequestFields.Template.body] = _email_body(body)
        data.update(
            self._email_options(
                plaintext_body, preheader, tags, should_inline_css
            )
        )

        if not data:
            raise MissingFieldError(
                "give at least one field to update, such as `subject`"
            )

        return self.api_post(
            "templates/email/update",
            {RequestFields.Template.email_template_id: email_template_id}
            | data,
        )

    @staticmethod
    def _email_options(
        plaintext_body: str | None,
        preheader: str | None,
        tags: list[str] | None,
        should_inline_css: bool | None,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {}
        if plaintext_body is not None:
            data[RequestFields.Template.plaintext_body] = plaintext_body
        if preheader is not None:
            data[RequestFields.Template.preheader] = preheader
        if tags is not None:
            data[RequestFields.Template.tags] = list(tags)
        if should_inline_css is not None:
            data[RequestFields.Template.should_inline_css] = should_inline_css
        return data

    def list_content_blocks(
        self,
        modified_after: str | None = None,
        modified_before: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> BrazeResponse:
        """Lists your existing Content Blocks.

        https://www.braze.com/docs/api/endpoints/templates/content_blocks_templates/get_list_email_content_blocks/

        :param modified_after: Only Content Blocks updated at or after this
            ISO 8601 time.
        :param modified_before: Only Content Blocks updated at or before this
            ISO 8601 time.
        :param limit: The most Content Blocks to return: up to 1,000. Braze
            returns 100 when omitted.
        :param offset: The number of Content Blocks to skip.
        :return: The Braze response.
        :raises OutOfBoundsError: If `limit` is over 1,000.
        """

        return self.api_get(
            "content_blocks/list",
            _list_filters(modified_after, modified_before, limit, offset),
        )

    def content_block_information(
        self,
        content_block_id: str,
        *,
        include_inclusion_data: bool = False,
        include_has_translatable_content: bool = False,
    ) -> BrazeResponse:
        """Gets information on a Content Block.

        https://www.braze.com/docs/api/endpoints/templates/content_blocks_templates/get_see_email_content_blocks_information/

        :param content_block_id: The Content Block's API identifier.
        :param include_inclusion_data: Also return the message variation API
            identifiers of the campaigns and Canvases that include this
            Content Block, excluding archived or deleted ones.
        :param include_has_translatable_content: Also return
            ``has_translatable_content``.
        :return: The Braze response.
        :raises MissingIdentifierError: If `content_block_id` is empty.
        """

        if not content_block_id:
            raise MissingIdentifierError("`content_block_id` is required")

        data: dict[str, Any] = {
            RequestFields.Template.content_block_id: content_block_id
        }
        # Query parameters: send the lowercase `true` Braze expects, not
        # Python's `True`.
        if include_inclusion_data:
            data[RequestFields.Template.include_inclusion_data] = "true"
        if include_has_translatable_content:
            data[RequestFields.Template.include_has_translatable_content] = (
                "true"
            )

        return self.api_get("content_blocks/info", data)

    def create_content_block(
        self,
        name: str,
        content: str,
        *,
        description: str | None = None,
        state: str | None = None,
        tags: list[str] | None = None,
    ) -> BrazeResponse:
        """Creates a Content Block.

        https://www.braze.com/docs/api/endpoints/templates/content_blocks_templates/post_create_email_content_block/

        :param name: The name: up to 100 letters, numbers, ``_`` or ``-``.
        :param content: The HTML or text content.
        :param description: A description of up to 250 characters.
        :param state: ``"active"`` or ``"draft"``. Braze uses ``"active"``
            when omitted.
        :param tags: Tags for the Content Block. Each must already exist in
            Braze.
        :return: The Braze response.
        :raises MissingFieldError: If `name` or `content` is empty.
        :raises OutOfBoundsError: If `name` or `description` is too long.
        :raises UnsupportedValueError: If `name` has other characters, or
            `state` isn't ``"active"`` or ``"draft"``.
        """

        if not name:
            raise MissingFieldError("`name` is required")
        if not content:
            raise MissingFieldError("`content` is required")

        data: dict[str, Any] = {
            RequestFields.Template.name: _content_block_name(name),
            RequestFields.Template.content: content,
        }
        data.update(self._content_block_options(description, state, tags))

        return self.api_post("content_blocks/create", data)

    def update_content_block(
        self,
        content_block_id: str,
        *,
        name: str | None = None,
        content: str | None = None,
        description: str | None = None,
        state: str | None = None,
        tags: list[str] | None = None,
    ) -> BrazeResponse:
        """Updates a Content Block.

        Only the fields given are sent; Braze keeps the others. An active
        Content Block can't be changed back to ``"draft"``.

        https://www.braze.com/docs/api/endpoints/templates/content_blocks_templates/post_update_content_block/

        :param content_block_id: The Content Block's API identifier.
        :param name: A new name: up to 100 letters, numbers, ``_`` or ``-``.
        :param content: New HTML or text content.
        :param description: A new description of up to 250 characters.
        :param state: ``"active"`` or ``"draft"``. Omitted, the Content Block
            keeps its current state.
        :param tags: Tags for the Content Block. Each must already exist in
            Braze.
        :return: The Braze response.
        :raises MissingIdentifierError: If `content_block_id` is empty.
        :raises OutOfBoundsError: If `name` or `description` is too long.
        :raises UnsupportedValueError: If `name` has other characters, or
            `state` isn't ``"active"`` or ``"draft"``.
        """

        if not content_block_id:
            raise MissingIdentifierError("`content_block_id` is required")

        data: dict[str, Any] = {
            RequestFields.Template.content_block_id: content_block_id
        }
        if name is not None:
            data[RequestFields.Template.name] = _content_block_name(name)
        if content is not None:
            data[RequestFields.Template.content] = content
        data.update(self._content_block_options(description, state, tags))

        return self.api_post("content_blocks/update", data)

    @staticmethod
    def _content_block_options(
        description: str | None,
        state: str | None,
        tags: list[str] | None,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {}
        if description is not None:
            data[RequestFields.Template.description] = (
                _content_block_description(description)
            )
        if state is not None:
            data[RequestFields.Template.state] = _content_block_state(state)
        if tags is not None:
            data[RequestFields.Template.tags] = list(tags)
        return data
