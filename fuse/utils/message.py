"""Utilities: Messages

Helper functions for working with the Braze Message API.
"""

from __future__ import annotations

from fuse.endpoints.handlers.exceptions import MissingIdentifierError
from fuse.endpoints.models.common import Prioritization, RequestFields


def recipient(
    external_id: str | None = None,
    email: str | None = None,
    alias_name: str | None = None,
    alias_label: str | None = None,
    prioritization: list[Prioritization] | None = None,
    trigger_properties: dict | None = None,
    canvas_entry_properties: dict | None = None,
    send_to_existing_only: bool = True,
    attributes: dict | None = None,
) -> dict:
    """Constructs a dictionary representing recipient data for a notification system
    based on provided identifiers and attributes.

    A set of parameters can be used to identify the recipient, such as external ID,
    email, or phone. Attributes and preferences such as prioritization and
    trigger properties can also be configured. The function ensures that at least
    one of `external_id`, `email`, or `phone` is supplied to identify the recipient.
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
    :param prioritization: A list of prioritization strategies for interacting with
        the recipient. Defaults to `most_recently_updated` if `email` is provided
        but no prioritization is explicitly set.
    :param trigger_properties: A dictionary defining optional trigger property
        overrides.
    :param canvas_entry_properties: Optional dictionary of properties to override
        default canvas behaviors or provide additional context during message delivery.
    :param send_to_existing_only: Boolean indicating whether to exclusively send to
        existing recipients in the system. Defaults to True.
    :param attributes: A dictionary of custom attributes to associate with the
        recipient.
    :return: A dictionary containing the structured recipient data.

    :raises MissingIdentifierError: If none of `external_id`, `email`, or `phone`
        are provided, or if `alias_name` and `alias_label` are not properly paired.
    """

    data = {}
    _attributes = {}

    if not any([external_id, email]):
        raise MissingIdentifierError(
            "requires one of `external_user_id` or `email`"
        )

    if attributes:
        _attributes.update(attributes)

    if external_id:
        data.update({RequestFields.Message.external_user_id: external_id})
        _attributes.update(
            {RequestFields.Message.external_user_id: external_id}
        )

    if email:
        if not external_id:
            # The `external_id` supersedes `email` as the chosen identifier for sending
            #  as the `external_id` is uniqueness is more robust.
            data.update({RequestFields.User.email: email})
        _attributes.update({RequestFields.User.email: email})

        if not prioritization:
            prioritization = [str(Prioritization.most_recently_updated)]
        data.update({RequestFields.UserData.prioritization: prioritization})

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
                "requires one of `alias_name` or `alias_label`"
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

    # Add collected attributes fields to recipients object.
    data.update({RequestFields.User.attributes: attributes})

    return data
