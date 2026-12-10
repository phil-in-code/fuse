"""Utilities: Messages

Helper functions for working with the Braze Message API.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from fuse.endpoints.handlers.exceptions import MissingIdentifierError
from fuse.endpoints.models.common import Prioritization, RequestFields


def recipient(
    external_id: str | None = None,
    email: str | None = None,
    alias_name: str | None = None,
    alias_label: str | None = None,
    prioritization: Sequence[str] | None = None,
    trigger_properties: dict | None = None,
    canvas_entry_properties: dict | None = None,
    send_to_existing_only: bool = True,
    attributes: dict | None = None,
) -> dict:
    """Constructs a dictionary representing recipient data for a notification system
    based on provided identifiers and attributes.

    A set of parameters can be used to identify the recipient, such as external ID,
    or email. Attributes and preferences such as prioritization and
    trigger properties can also be configured. The function ensures that at least
    one of `external_id` or `email` is supplied to identify the recipient.
    Additional validation is performed for alias-related fields to ensure they are
    used in pairs (`alias_name` and `alias_label`).

    Model is based on the following official documentation:
    https://www.braze.com/docs/api/objects_filters/recipient_object

    :param external_id: The unique external identifier for the recipient.
    :param email: The email address of the recipient.
    :param alias_name: The alias name for the recipient, used in conjunction with
        `alias_label`.
    :param alias_label: The alias label for the recipient, used in conjunction
        with `alias_name`.
    :param prioritization: Prioritization values (strings or
        :class:`~fuse.endpoints.models.common.Prioritization` members) for
        an email recipient. Defaults to `most_recently_updated` when `email`
        is given without one.
    :param trigger_properties: A dictionary defining optional trigger property
        overrides.
    :param canvas_entry_properties: Optional dictionary of properties to override
        default canvas behaviors or provide additional context during message delivery.
    :param send_to_existing_only: Boolean indicating whether to exclusively send to
        existing recipients in the system. Defaults to True.
    :param attributes: A dictionary of custom attributes to associate with the
        recipient.
    :return: A dictionary containing the structured recipient data.

    :raises MissingIdentifierError: If neither `external_id` nor `email`
        are provided, or if `alias_name` and `alias_label` are not properly paired.
    """

    data: dict[str, Any] = {}

    if not any([external_id, email]):
        raise MissingIdentifierError(
            "requires one of `external_id` or `email`"
        )

    if external_id:
        data.update({RequestFields.Message.external_user_id: external_id})

    if email:
        if not external_id:
            # The `external_id` supersedes `email` as the chosen identifier for sending
            #  as the `external_id` is uniqueness is more robust.
            data.update({RequestFields.User.email: email})

        if not prioritization:
            prioritization = [Prioritization.most_recently_updated.value]
        data.update(
            {RequestFields.UserData.prioritization: list(prioritization)}
        )

    if alias_name and alias_label:
        data.update(
            {
                RequestFields.User.user_alias: {
                    RequestFields.User.alias_name: alias_name,
                    RequestFields.User.alias_label: alias_label,
                }
            }
        )
    else:
        if (alias_name and not alias_label) or (
            alias_label and not alias_name
        ):
            raise MissingIdentifierError(
                "`alias_name` and `alias_label` must be given together"
            )

    if trigger_properties:
        data.update(
            {RequestFields.Message.trigger_properties: trigger_properties}
        )

    if canvas_entry_properties:
        data.update(
            {
                RequestFields.Canvas.canvas_entry_properties: canvas_entry_properties
            }
        )

    data.update(
        {RequestFields.Message.send_to_existing_only: send_to_existing_only}
    )

    if attributes:
        data.update({RequestFields.User.attributes: attributes})

    return data
