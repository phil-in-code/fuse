"""Models: Common.

Common models and metadata for supported endpoints.
"""

from enum import StrEnum


class Prioritization(StrEnum):
    """Enumeration for prioritization types.

    The Prioritization class is an enumeration that defines different types
    of prioritization strategies. It serves as a mechanism for classifying
    and handling various prioritization states in a structured and consistent
    manner.

    If an email address or phone number is specified as an identifier,
    a prioritization identifier must be included in the request.

    :ivar identified: Represents a state where the item is identified.
    :type identified: str
    :ivar unidentified: Represents a state where the item is unidentified.
    :type unidentified: str
    :ivar most_recently_updated: Represents a state where the most recently
        updated items are prioritized.
    :type most_recently_updated: str
    :ivar least_recently_updated: Represents a state where the least recently
        updated items are prioritized.
    :type least_recently_updated: str
    """

    identified = "identified"
    unidentified = "unidentified"
    most_recently_updated = "most_recently_updated"
    least_recently_updated = "least_recently_updated"

    @staticmethod
    def supported() -> list[str]:
        """Retrieves a list of all supported vendor names."""

        return [
            Prioritization.identified.value,
            Prioritization.unidentified.value,
            Prioritization.most_recently_updated.value,
            Prioritization.least_recently_updated.value,
        ]


class RequestFields:
    """Represents the fields used across various request categories.

    This class serves as a container defining various static fields
    for multiple categories like App, Canvas, Filters, and others. These fields
    are used as part of request payloads in different contexts.
    """

    class App:
        """App fields."""

        app_id = "app_id"

    class Canvas:
        """Canvas fields."""

        canvas_entry_properties = "canvas_entry_properties"
        canvas_id = "canvas_id"
        include_variant_breakdown = "include_variant_breakdown"
        include_step_breakdown = "include_step_breakdown"
        include_deleted_step_data = "include_deleted_step_data"

    class Filter:
        """Filter fields."""

        end_date = "end_date"
        limit = "limit"
        offset = "offset"
        page = "page"
        sort_direction = "sort_direction"
        start_date = "start_date"

    class CustomEvent:
        """Custom Event fields."""

        event = "event"

    class Email:
        """Email fields."""

        bounce_type = "bounce_type"
        subscription_state = "subscription_state"

    class Export:
        """Export fields."""

        callback_endpoint = "callback_endpoint"
        custom_attributes_to_export = "custom_attributes_to_export"
        ending_at = "ending_at"
        starting_at = "starting_at"
        fields_to_export = "fields_to_export"
        include_archived = "include_archived"
        last_edit_time = "last_edit.time[gt]"
        length = "length"
        output_format = "output_format"
        unit = "unit"

    class Message:
        """Message fields."""

        attachment = "attachment"
        audience = "audience"
        broadcast = "broadcast"
        campaign_id = "campaign_id"
        end_time = "end_time"
        external_user_id = "external_user_id"
        recipients = "recipients"
        send_id = "send_id"
        send_to_existing_only = "send_to_existing_only"
        trigger_properties = "trigger_properties"

    class Purchase:
        """Purchase fields."""

        product = "product"

    class Segment:
        """Segment fields."""

        segment_id = "segment_id"

    class SubscriptionGroup:
        """Subscription Group fields."""

        subscription_group_id = "subscription_group_id"

    class Template:
        """Template fields."""

        body = "body"
        content = "content"
        content_block_id = "content_block_id"
        description = "description"
        email_template_id = "email_template_id"
        include_has_translatable_content = "include_has_translatable_content"
        include_inclusion_data = "include_inclusion_data"
        modified_after = "modified_after"
        modified_before = "modified_before"
        name = "name"
        plaintext_body = "plaintext_body"
        preheader = "preheader"
        should_inline_css = "should_inline_css"
        state = "state"
        subject = "subject"
        tags = "tags"
        template_name = "template_name"

    class User:
        """User fields."""

        alias_name = "alias_name"
        alias_label = "alias_label"
        attributes = "attributes"
        braze_id = "braze_id"
        braze_ids = "braze_ids"
        device_id = "device_id"
        email = "email"
        email_address = "email_address"
        events = "events"
        external_id = "external_id"
        external_ids = "external_ids"
        phone = "phone"
        purchases = "purchases"
        subscription_groups = "subscription_groups"
        user_alias = "user_alias"
        user_aliases = "user_aliases"

    class UserData:
        """Track fields."""

        group_id = "group_id"
        prioritization = "prioritization"
        skip_optional_event_processing = "skip_optional_event_processing"
