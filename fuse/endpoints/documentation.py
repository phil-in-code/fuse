"""Endpoints: Documentation

Printable documentation for every endpoint the Fuse SDK wraps: the method
to call, the Braze HTTP method and path, what it does, and a link to the
Braze documentation.

Descriptions follow the Braze documentation (checked December 2026).
"""

from __future__ import annotations

import textwrap
from dataclasses import dataclass

_DOCS = "https://www.braze.com/docs/api/endpoints"
_WIDTH = 79


@dataclass(frozen=True)
class Endpoint:
    """One documented endpoint.

    :param call: The Fuse call, such as ``braze.email.list_hard_bounces()``.
    :param route: The Braze HTTP method and path, such as
        ``GET /email/hard_bounces``.
    :param description: What the endpoint does.
    :param url: The Braze documentation page.
    """

    call: str
    route: str
    description: str
    url: str


@dataclass(frozen=True)
class Section:
    """A group of endpoints, printed under one heading."""

    title: str
    endpoints: tuple[Endpoint, ...]


EMAIL = Section(
    "EMAIL",
    (
        Endpoint(
            "braze.email.delete_subscription_state()",
            "DELETE /users/subscription",
            "Deprecated: Braze no longer documents this endpoint; the link "
            "is an archived copy of its page. Deletes the subscription "
            "state value for an email address or phone number. Use "
            "change_subscription_status() instead.",
            "https://web.archive.org/web/20230925131448/"
            f"{_DOCS}/email/delete_remove_subscription_state",
        ),
        Endpoint(
            "braze.email.list_hard_bounces()",
            "GET /email/hard_bounces",
            "Pulls a list of email addresses that have hard bounced your "
            "email messages within a certain time frame.",
            f"{_DOCS}/email/get_list_hard_bounces/",
        ),
        Endpoint(
            "braze.email.list_subscription_state()",
            "GET /users/subscription",
            "Deprecated: Braze no longer documents this endpoint; the link "
            "is an archived copy of its page. Returns the subscription "
            "state value for an email address or phone number. Use "
            "subscription.status() or subscription.list_groups() instead.",
            "https://web.archive.org/web/20230925135236/"
            f"{_DOCS}/email/get_query_by_email_or_phone",
        ),
        Endpoint(
            "braze.email.list_unsubscribed()",
            "GET /email/unsubscribes",
            "Returns emails that unsubscribed between start_date and "
            "end_date.",
            f"{_DOCS}/email/get_query_unsubscribed_email_addresses/",
        ),
        Endpoint(
            "braze.email.change_subscription_status()",
            "POST /email/status",
            "Sets the email subscription state for your users.",
            f"{_DOCS}/email/post_email_subscription_status/",
        ),
        Endpoint(
            "braze.email.remove_hard_bounce()",
            "POST /email/bounce/remove",
            "Removes email addresses from your Braze bounce list and the "
            "bounce list maintained by your email provider.",
            f"{_DOCS}/email/post_remove_hard_bounces/",
        ),
        Endpoint(
            "braze.email.remove_spam()",
            "POST /email/spam/remove",
            "Removes email addresses from your Braze spam list and the spam "
            "list maintained by your email provider.",
            f"{_DOCS}/email/post_remove_spam/",
        ),
        Endpoint(
            "braze.email.blocklist_email()",
            "POST /email/blocklist",
            "Unsubscribes a user from email and marks them as hard bounced.",
            f"{_DOCS}/email/post_blocklist/",
        ),
        Endpoint(
            "braze.email.blacklist_email()",
            "POST /email/blacklist",
            "Legacy name for /email/blocklist: unsubscribes a user from "
            "email and marks them as hard bounced. Use blocklist_email().",
            f"{_DOCS}/email/post_blacklist/",
        ),
    ),
)

EXPORT_CAMPAIGNS = Section(
    "EXPORT: CAMPAIGNS",
    (
        Endpoint(
            "braze.export_campaigns.analytics()",
            "GET /campaigns/data_series",
            "Retrieves a daily series of various stats for a campaign over "
            "time.",
            f"{_DOCS}/export/campaigns/get_campaign_analytics/",
        ),
        Endpoint(
            "braze.export_campaigns.details()",
            "GET /campaigns/details",
            "Retrieves relevant information on a campaign, identified by "
            "its campaign_id.",
            f"{_DOCS}/export/campaigns/get_campaign_details/",
        ),
        Endpoint(
            "braze.export_campaigns.list()",
            "GET /campaigns/list",
            "Exports a list of campaigns, each with its name, campaign API "
            "identifier, whether it is an API campaign, and its tags. "
            "Campaigns are returned in groups of 100, oldest first by "
            "default.",
            f"{_DOCS}/export/campaigns/get_campaigns/",
        ),
        Endpoint(
            "braze.export_campaigns.send()",
            "GET /sends/data_series",
            "Retrieves a daily series of various stats for a tracked send_id.",
            f"{_DOCS}/export/campaigns/get_send_analytics/",
        ),
    ),
)

EXPORT_CANVAS = Section(
    "EXPORT: CANVAS",
    (
        Endpoint(
            'braze.export_canvas.export(scope="analytics")',
            "GET /canvas/data_series",
            "Exports time series data for a Canvas.",
            f"{_DOCS}/export/canvas/get_canvas_analytics/",
        ),
        Endpoint(
            'braze.export_canvas.export(scope="summary")',
            "GET /canvas/data_summary",
            "Exports rollups of time series data for a Canvas: a concise "
            "summary of its results.",
            f"{_DOCS}/export/canvas/get_canvas_analytics_summary/",
        ),
        Endpoint(
            "braze.export_canvas.details()",
            "GET /canvas/details",
            "Exports metadata about a Canvas, such as its name, when it was "
            "created and its current status.",
            f"{_DOCS}/export/canvas/get_canvas_details/",
        ),
        Endpoint(
            "braze.export_canvas.list()",
            "GET /canvas/list",
            "Exports a list of Canvases, each with its name, Canvas API "
            "identifier and tags.",
            f"{_DOCS}/export/canvas/get_canvases/",
        ),
    ),
)

EXPORT_CUSTOM_EVENTS = Section(
    "EXPORT: CUSTOM EVENTS",
    (
        Endpoint(
            "braze.export_custom_events.list()",
            "GET /events/list",
            "Exports a list of the custom events recorded for your app, in "
            "groups of 250 sorted alphabetically.",
            f"{_DOCS}/export/custom_events/get_custom_events/",
        ),
        Endpoint(
            "braze.export_custom_events.analytics()",
            "GET /events/data_series",
            "Retrieves a series of the number of occurrences of a custom "
            "event in your app over a time period.",
            f"{_DOCS}/export/custom_events/get_custom_events_analytics/",
        ),
    ),
)

EXPORT_KPIS = Section(
    "EXPORT: KPIs",
    (
        Endpoint(
            "braze.export_kpis.daily_users()",
            "GET /kpi/new_users/data_series",
            "Retrieves a daily series of the total number of new users on "
            "each date.",
            f"{_DOCS}/export/kpi/get_kpi_daily_new_users_date/",
        ),
        Endpoint(
            "braze.export_kpis.daily_actives()",
            "GET /kpi/dau/data_series",
            "Retrieves a daily series of the total number of unique active "
            "users on each date.",
            f"{_DOCS}/export/kpi/get_kpi_dau_date/",
        ),
        Endpoint(
            "braze.export_kpis.monthly_actives()",
            "GET /kpi/mau/data_series",
            "Retrieves a daily series of the total number of unique active "
            "users over a 30-day rolling window.",
            f"{_DOCS}/export/kpi/get_kpi_mau_30_days/",
        ),
        Endpoint(
            "braze.export_kpis.app_uninstalls()",
            "GET /kpi/uninstalls/data_series",
            "Retrieves a daily series of the total number of uninstalls on "
            "each date.",
            f"{_DOCS}/export/kpi/get_kpi_uninstalls_date/",
        ),
    ),
)

EXPORT_PURCHASES = Section(
    "EXPORT: PURCHASES",
    (
        Endpoint(
            "braze.export_purchases.list_products()",
            "GET /purchases/product_list",
            "Returns a paginated list of product IDs.",
            f"{_DOCS}/export/purchases/get_list_product_id/",
        ),
        Endpoint(
            "braze.export_purchases.revenue()",
            "GET /purchases/revenue_series",
            "Returns the total money spent in your app over a time range.",
            f"{_DOCS}/export/purchases/get_revenue_series/",
        ),
        Endpoint(
            "braze.export_purchases.quantity()",
            "GET /purchases/quantity_series",
            "Returns the total number of purchases in your app over a time "
            "range.",
            f"{_DOCS}/export/purchases/get_number_of_purchases/",
        ),
    ),
)

EXPORT_SEGMENTS = Section(
    "EXPORT: SEGMENTS",
    (
        Endpoint(
            "braze.export_segments.list()",
            "GET /segments/list",
            "Exports a list of segments, each with its name, Segment API "
            "identifier, and whether it has analytics tracking enabled.",
            f"{_DOCS}/export/segments/get_segment/",
        ),
        Endpoint(
            "braze.export_segments.analytics()",
            "GET /segments/data_series",
            "Retrieves a daily series of the estimated size of a segment "
            "over time.",
            f"{_DOCS}/export/segments/get_segment_analytics/",
        ),
        Endpoint(
            "braze.export_segments.details()",
            "GET /segments/details",
            "Retrieves relevant information on a segment, identified by its "
            "segment_id.",
            f"{_DOCS}/export/segments/get_segment_details/",
        ),
    ),
)

EXPORT_SESSIONS = Section(
    "EXPORT: SESSIONS",
    (
        Endpoint(
            "braze.export_sessions.app()",
            "GET /sessions/data_series",
            "Retrieves a series of the number of sessions for your app over "
            "a time period.",
            f"{_DOCS}/export/sessions/get_sessions_analytics/",
        ),
    ),
)

EXPORT_USERS = Section(
    "EXPORT: USERS",
    (
        Endpoint(
            "braze.export_users.profile()",
            "POST /users/export/ids",
            "Exports data from any user profile by specifying a user "
            "identifier.",
            f"{_DOCS}/export/user_data/post_users_identifier/",
        ),
        Endpoint(
            "braze.export_users.segment()",
            "POST /users/export/segment",
            "Exports all the users within a segment.",
            f"{_DOCS}/export/user_data/post_users_segment/",
        ),
        Endpoint(
            "braze.export_users.export_control_group()",
            "POST /users/export/global_control_group",
            "Exports all the users within the Global Control Group.",
            f"{_DOCS}/export/user_data/post_users_global_control_group/",
        ),
    ),
)

MESSAGES_SCHEDULE = Section(
    "MESSAGES: SCHEDULE",
    (
        Endpoint(
            "braze.schedule.list_upcoming_campaigns()",
            "GET /messages/scheduled_broadcasts",
            "Returns information about scheduled campaigns and entry "
            "Canvases between now and the end_time in the request.",
            f"{_DOCS}/messaging/schedule_messages/get_messages_scheduled/",
        ),
    ),
)

MESSAGES_SEND = Section(
    "MESSAGES: SEND",
    (
        Endpoint(
            "braze.send.create_id()",
            "POST /sends/id/create",
            "Creates send IDs that can be used to send messages and track "
            "their performance programmatically, without creating a "
            "campaign for each send.",
            f"{_DOCS}/messaging/send_messages/post_create_send_ids/",
        ),
        Endpoint(
            "braze.send.campaign()",
            "POST /campaigns/trigger/send",
            "Sends immediate, one-off messages to designated users with "
            "API-triggered delivery: the content stays in the Braze "
            "dashboard while your API call decides when, and to whom, it "
            "is sent.",
            f"{_DOCS}/messaging/send_messages/post_send_triggered_campaigns/",
        ),
        Endpoint(
            "braze.send.canvas_message()",
            "POST /canvas/trigger/send",
            "Sends Canvas messages with API-triggered delivery: the content "
            "stays in the Braze dashboard while your API call decides "
            "when, and to whom, it is sent.",
            f"{_DOCS}/messaging/send_messages/post_send_triggered_canvases/",
        ),
    ),
)

SUBSCRIPTION_GROUPS = Section(
    "SUBSCRIPTION GROUPS",
    (
        Endpoint(
            "braze.subscription.status()",
            "GET /subscription/status/get",
            "Gets the subscription state of a user in a subscription group.",
            f"{_DOCS}/subscription_groups/"
            "get_list_user_subscription_group_status/",
        ),
        Endpoint(
            "braze.subscription.list_groups()",
            "GET /subscription/user/status",
            "Lists the subscription groups of a user.",
            f"{_DOCS}/subscription_groups/get_list_user_subscription_groups/",
        ),
    ),
)

TEMPLATES = Section(
    "TEMPLATES",
    (
        Endpoint(
            "braze.template.list()",
            "GET /templates/email/list",
            "Gets a list of the email templates in your Braze account.",
            f"{_DOCS}/templates/email_templates/get_list_email_templates/",
        ),
        Endpoint(
            "braze.template.information()",
            "GET /templates/email/info",
            "Gets information on an email template.",
            f"{_DOCS}/templates/email_templates/"
            "get_see_email_template_information/",
        ),
        Endpoint(
            "braze.template.create()",
            "POST /templates/email/create",
            "Creates an email template on the Braze dashboard. The response "
            "includes its email_template_id, for later updates.",
            f"{_DOCS}/templates/email_templates/post_create_email_template/",
        ),
        Endpoint(
            "braze.template.update()",
            "POST /templates/email/update",
            "Updates an email template on the Braze dashboard.",
            f"{_DOCS}/templates/email_templates/post_update_email_template/",
        ),
        Endpoint(
            "braze.template.list_content_blocks()",
            "GET /content_blocks/list",
            "Lists your existing Content Blocks.",
            f"{_DOCS}/templates/content_blocks_templates/"
            "get_list_email_content_blocks/",
        ),
        Endpoint(
            "braze.template.content_block_information()",
            "GET /content_blocks/info",
            "Gets information on a Content Block, optionally with the "
            "campaigns and Canvases that include it.",
            f"{_DOCS}/templates/content_blocks_templates/"
            "get_see_email_content_blocks_information/",
        ),
        Endpoint(
            "braze.template.create_content_block()",
            "POST /content_blocks/create",
            "Creates a Content Block.",
            f"{_DOCS}/templates/content_blocks_templates/"
            "post_create_email_content_block/",
        ),
        Endpoint(
            "braze.template.update_content_block()",
            "POST /content_blocks/update",
            "Updates a Content Block.",
            f"{_DOCS}/templates/content_blocks_templates/"
            "post_update_content_block/",
        ),
    ),
)

USER_DATA = Section(
    "USER DATA",
    (
        Endpoint(
            "braze.user.track()",
            "POST /users/track",
            "Records custom events and purchases and updates profile "
            "attributes for one user.",
            f"{_DOCS}/user_data/post_user_track/",
        ),
        Endpoint(
            "braze.user.track_batch()",
            "POST /users/track",
            "Records custom events and purchases and updates profile "
            "attributes for several users, each object carrying its own "
            "identifier; up to 75 objects per request.",
            f"{_DOCS}/user_data/post_user_track/",
        ),
        Endpoint(
            "braze.user.track_bulk()",
            "POST /users/track/bulk",
            "Records custom events and purchases and updates profile "
            "attributes in bulk, up to 1,000 objects per request. The "
            "endpoint is in limited beta.",
            f"{_DOCS}/user_data/post_user_track_bulk/",
        ),
        Endpoint(
            "braze.user.track_email_alias()",
            "POST /users/track",
            "Creates an alias-only user profile identified by email "
            "address, using _update_existing_only set to false.",
            f"{_DOCS}/user_data/post_user_track/"
            "#creating-an-alias-only-user-profile",
        ),
        Endpoint(
            "braze.user.identify()",
            "POST /users/identify",
            "Identifies an unidentified (alias-only, email-only or phone "
            "number-only) user with the external ID provided.",
            f"{_DOCS}/user_data/post_user_identify/",
        ),
        Endpoint(
            "braze.user.merge_email()",
            "POST /users/merge",
            "Merges one user into another: here, two profiles that share "
            "an email address, chosen by prioritization rules.",
            f"{_DOCS}/user_data/post_users_merge/",
        ),
        Endpoint(
            "braze.user.delete()",
            "POST /users/delete",
            "Deletes any user profile by specifying a known user identifier.",
            f"{_DOCS}/user_data/post_user_delete/",
        ),
    ),
)

SECTIONS = (
    EMAIL,
    EXPORT_CAMPAIGNS,
    EXPORT_CANVAS,
    EXPORT_CUSTOM_EVENTS,
    EXPORT_KPIS,
    EXPORT_PURCHASES,
    EXPORT_SEGMENTS,
    EXPORT_SESSIONS,
    EXPORT_USERS,
    MESSAGES_SCHEDULE,
    MESSAGES_SEND,
    SUBSCRIPTION_GROUPS,
    TEMPLATES,
    USER_DATA,
)


def render(section: Section) -> str:
    """Formats a section as text: a heading, then each endpoint's call,
    route, description and link.

    :param section: The section to format.
    :return: The formatted text, ending in a newline.
    """

    rule = "-" * _WIDTH
    lines = [rule, section.title, rule, ""]
    for ep in section.endpoints:
        lines.append(ep.call)
        lines.append(f"    {ep.route}")
        lines.extend(
            textwrap.wrap(
                ep.description,
                _WIDTH,
                initial_indent="    ",
                subsequent_indent="    ",
            )
        )
        lines.append(f"    {ep.url}")
        lines.append("")
    lines.append(rule)
    return "\n".join(lines) + "\n"


class Documentation:
    """Prints the endpoints in each group, with links to the Braze
    documentation.

    Each method prints one group, such as ``braze.documentation.email()``;
    :meth:`all` prints every group.
    """

    @staticmethod
    def all() -> None:
        """Prints every endpoint group."""

        print("\n".join(render(section) for section in SECTIONS), end="")

    @staticmethod
    def email() -> None:
        """Prints the Email endpoints."""

        print(render(EMAIL), end="")

    @staticmethod
    def export_campaigns() -> None:
        """Prints the Export: Campaigns endpoints."""

        print(render(EXPORT_CAMPAIGNS), end="")

    @staticmethod
    def export_canvas() -> None:
        """Prints the Export: Canvas endpoints."""

        print(render(EXPORT_CANVAS), end="")

    @staticmethod
    def export_custom_events() -> None:
        """Prints the Export: Custom Events endpoints."""

        print(render(EXPORT_CUSTOM_EVENTS), end="")

    @staticmethod
    def export_kpis() -> None:
        """Prints the Export: KPIs endpoints."""

        print(render(EXPORT_KPIS), end="")

    @staticmethod
    def export_purchases() -> None:
        """Prints the Export: Purchases endpoints."""

        print(render(EXPORT_PURCHASES), end="")

    @staticmethod
    def export_segments() -> None:
        """Prints the Export: Segments endpoints."""

        print(render(EXPORT_SEGMENTS), end="")

    @staticmethod
    def export_sessions() -> None:
        """Prints the Export: Sessions endpoints."""

        print(render(EXPORT_SESSIONS), end="")

    @staticmethod
    def export_users() -> None:
        """Prints the Export: Users endpoints."""

        print(render(EXPORT_USERS), end="")

    @staticmethod
    def messages_schedule() -> None:
        """Prints the Messages: Schedule endpoints."""

        print(render(MESSAGES_SCHEDULE), end="")

    @staticmethod
    def messages_send() -> None:
        """Prints the Messages: Send endpoints."""

        print(render(MESSAGES_SEND), end="")

    @staticmethod
    def subscription_groups() -> None:
        """Prints the Subscription Groups endpoints."""

        print(render(SUBSCRIPTION_GROUPS), end="")

    @staticmethod
    def templates() -> None:
        """Prints the Templates endpoints."""

        print(render(TEMPLATES), end="")

    @staticmethod
    def user_data() -> None:
        """Prints the User Data endpoints."""

        print(render(USER_DATA), end="")
