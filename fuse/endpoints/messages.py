"""Messages.

The Braze Messaging API provides you with two distinct options for sending messages to your users.
You can provide the message contents and configuration in the API request
with the /messages/send and /messages/schedule endpoints.

Resources:
https://www.braze.com/docs/api/endpoints/messaging

"""

from __future__ import annotations

from fuse.core.client import ClientCore
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.validation import (
    email_prioritization,
    if_greater_than,
)
from fuse.endpoints.models.common import RequestFields


class Schedule(ClientCore):
    """Manages interactions with the Braze API related to scheduled broadcasts.

    This class allows the user to retrieve information about scheduled broadcast campaigns
    from the Braze platform. It extends the functionality provided by the ClientCore base
    class, adding targeted methods for specific schedule-related operations.

    :ivar api_key: The API key used for authentication with the Braze API.
    :type api_key: str
    :ivar region: The region associated with the Braze account.
    :type region: str
    :ivar timeout: The timeout value (in seconds) for API requests.
    :type timeout: int
    """

    def __init__(self, api_key: str, region: str, timeout: int):
        super().__init__(api_key, region, timeout)

    def list_upcoming_campaigns(self, end_time: str) -> BrazeResponse:
        """Retrieves a list of upcoming scheduled broadcast campaigns that are set to be sent
        or active before the specified end time.

        This method interacts with the Braze API to fetch the data for the campaigns.

        :param end_time: The end time as a string in ISO 8601 format. Campaigns with a send
            or activation time before this timestamp will be included.
        :return: An instance of BrazeResponse containing the response from the API with
            details about the upcoming campaigns.
        """

        data = {RequestFields.Message.end_time: end_time}

        return self.api_get("messages/scheduled_broadcasts", data)


class Send(ClientCore):
    def __init__(self, api_key, region, timeout, **kwargs):
        super().__init__(api_key, region, timeout, **kwargs)

    def create_id(
        self, campaign_id: str, send_id: str | None = None
    ) -> BrazeResponse:
        """Generates and sends a request to create an ID for a campaign along with an optional send ID.

        The method constructs the required data payload and utilizes the Braze API endpoint
        to complete the operation.

        :param campaign_id: A unique identifier for the campaign for which the ID is
            to be created.
        :param send_id: An optional identifier for the specific send event. It can be
            used to provide additional context or segmentation for the campaign activity.
        :return: An instance of BrazeResponse containing the results of the API call,
            including the created ID and any related metadata or error messages.
        """

        data = {RequestFields.Message.campaign_id: campaign_id}

        if send_id:
            data.update({RequestFields.Message.send_id: send_id})

        return self.api_post("sends/id/create", data)

    def campaign(
        self,
        campaign_id: str,
        send_id: str | None = None,
        trigger_properties: dict | None = None,
        broadcast: bool = False,
        audience: dict | None = None,
        recipients: list[dict] | None = None,
        attachment: list[dict] | None = None,
    ) -> BrazeResponse:
        """Sends a campaign trigger via the Braze API. This allows triggering a predefined campaign
        with specified recipients, audience, or additional properties.

        The method supports customization such as including trigger properties, attachments,
        and whether to only target existing users.

        :param campaign_id: Unique identifier for the campaign to be triggered.
        :param send_id: Optional unique identifier for the send action within the campaign.
        :param trigger_properties: Dictionary of key-value pairs representing additional data
            that can be associated with the campaign trigger.
        :param broadcast: Indicates whether the campaign is sent as a broadcast to multiple users.
        :param audience: Dictionary defining segments or specific filters for targeting users.
        :param recipients: List of dictionaries defining the recipient details for the email trigger.
            Each dictionary represents an individual recipient.
        :param attachment: List of dictionaries containing information about attachments to include
            when triggering the campaign. Attachments can only be included if the campaign is
            not set as a broadcast.
        :return: A `BrazeResponse` object encapsulating the outcome or status of the API request.
        """

        data = {RequestFields.Message.campaign_id: campaign_id}

        if send_id:
            data.update({RequestFields.Message.send_id: send_id})

        if trigger_properties:
            data.update(
                {RequestFields.Message.trigger_properties: trigger_properties}
            )

        if broadcast:
            # You must set broadcast to true when sending a message to an entire segment
            # that a campaign or Canvas targets. This parameter defaults to false (as of August 31, 2017).
            data.update({RequestFields.Message.broadcast: broadcast})

        if audience:
            data.update({RequestFields.Message.audience: audience})

        if recipients:
            if_greater_than(len(recipients), 50)

            email_prioritization(recipients)

            data.update({RequestFields.Message.recipients: recipients})

        if attachment and not broadcast:
            data.update({RequestFields.Message.attachment: attachment})

        return self.api_post("campaigns/trigger/send", data)

    def canvas_message(
        self,
        canvas_id: str,
        canvas_entry_properties: dict | None = None,
        broadcast: bool = False,
        audience: dict | None = None,
        recipients: list[dict] | None = None,
    ) -> BrazeResponse:
        """Sends a message via a specified canvas in the Braze customer engagement platform.

        This function triggers the delivery of a message to the targeted audience using
        the specified canvas. The behavior of the delivery can be further customized
        through optional parameters, such as specifying entry properties, sending to
        specific recipients or audience segments, and enabling broadcast mode for broad sends.

        :param canvas_id: The unique identifier of the canvas to be triggered.
        :param canvas_entry_properties: Optional dictionary of properties to override
            default canvas behaviors or provide additional context during message delivery.
        :param broadcast: A boolean indicating whether the message should be sent to the
            entire audience segment targeted by this canvas. If set to True, the entire
            canvas audience will be targeted. Defaults to False.
        :param audience: Optional dictionary identifying a particular audience segment
            for message delivery. Defined filters must conform to Braze audience
            object specifications.
        :param recipients: Optional list of recipient dictionaries specifying individual
            users to whom the message should be sent. The number of recipients must
            not exceed 50.
        :return: BrazeResponse containing the result of the API call, including
            delivery status and other relevant metadata.
        """

        data = {RequestFields.Canvas.canvas_id: canvas_id}

        if canvas_entry_properties:
            data.update(
                {
                    RequestFields.Canvas.canvas_entry_properties: canvas_entry_properties
                }
            )

        if broadcast:
            # You must set broadcast to true when sending a message to an entire segment
            # that a campaign or Canvas targets. This parameter defaults to false (as of August 31, 2017).
            data.update({RequestFields.Message.broadcast: broadcast})

        if audience:
            data.update({RequestFields.Message.audience: audience})

        if recipients:
            if_greater_than(len(recipients), 50)

            email_prioritization(recipients)

            data.update({RequestFields.Message.recipients: recipients})

        return self.api_post("canvas/trigger/send", data)
