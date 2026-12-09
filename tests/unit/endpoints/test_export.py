"""Request payloads for the export endpoint groups.

Each case calls one method and checks the path, HTTP method and body it
sends. Field names are written out, so they pin Braze's wire format rather
than the RequestFields constants.
"""

import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import (
    CampaignExportError,
    CanvasExportError,
    MissingIdentifierError,
    SegmentExportError,
)

DAYS_AND_END = {"length": 7, "ending_at": "2026-01-31"}

CASES = [
    # Export
    pytest.param(
        "export",
        "details_request",
        ("campaign_id", "c1", "campaigns/details"),
        {},
        "campaigns/details",
        "GET",
        {"campaign_id": "c1"},
        id="export.details_request",
    ),
    # Campaigns
    pytest.param(
        "export_campaigns",
        "analytics",
        ("c1", 7),
        {"end_date": "2026-01-31"},
        "campaigns/data_series",
        "GET",
        {"campaign_id": "c1", **DAYS_AND_END},
        id="campaigns.analytics",
    ),
    pytest.param(
        "export_campaigns",
        "analytics",
        ("c1", 100),
        {},
        "campaigns/data_series",
        "GET",
        {"campaign_id": "c1", "length": 100},
        id="campaigns.analytics-max-days",
    ),
    pytest.param(
        "export_campaigns",
        "details",
        ("c1",),
        {},
        "campaigns/details",
        "GET",
        {"campaign_id": "c1"},
        id="campaigns.details",
    ),
    pytest.param(
        "export_campaigns",
        "list",
        (),
        {},
        "campaigns/list",
        "GET",
        {"sort_direction": "desc"},
        id="campaigns.list-defaults",
    ),
    pytest.param(
        "export_campaigns",
        "list",
        (),
        {
            "page": 2,
            "sort": "asc",
            "archived": True,
            "last_edit": "2026-01-01T00:00:00",
        },
        "campaigns/list",
        "GET",
        {
            "page": 2,
            "sort_direction": "asc",
            "include_archived": True,
            "last_edit.time[gt]": "2026-01-01T00:00:00",
        },
        id="campaigns.list-all",
    ),
    pytest.param(
        "export_campaigns",
        "send",
        ("c1", "s1", 7),
        {"end_date": "2026-01-31"},
        "sends/data_series",
        "GET",
        {"campaign_id": "c1", "send_id": "s1", **DAYS_AND_END},
        id="campaigns.send",
    ),
    # Canvas
    pytest.param(
        "export_canvas",
        "export",
        ("summary", "cv1", "2026-01-01", "2026-01-31"),
        {
            "include_variant_breakdown": True,
            "include_step_breakdown": True,
            "include_deleted_step_data": True,
        },
        "canvas/data_summary",
        "GET",
        {
            "canvas_id": "cv1",
            "starting_at": "2026-01-01",
            "ending_at": "2026-01-31",
            "include_variant_breakdown": True,
            "include_step_breakdown": True,
            "include_deleted_step_data": True,
        },
        id="canvas.export-summary",
    ),
    pytest.param(
        "export_canvas",
        "export",
        ("ANALYTICS", "cv1", "2026-01-01", "2026-01-31"),
        {"days": 14},
        "canvas/data_series",
        "GET",
        {"canvas_id": "cv1", "ending_at": "2026-01-31", "length": 14},
        id="canvas.export-scope-case-insensitive",
    ),
    pytest.param(
        "export_canvas",
        "details",
        ("cv1",),
        {},
        "canvas/details",
        "GET",
        {"canvas_id": "cv1"},
        id="canvas.details",
    ),
    pytest.param(
        "export_canvas",
        "list",
        (),
        {
            "page": 1,
            "sort": "asc",
            "archived": True,
            "last_edit": "2026-01-01T00:00:00",
        },
        "canvas/list",
        "GET",
        {
            "page": 1,
            "sort_direction": "asc",
            "include_archived": True,
            "last_edit.time[gt]": "2026-01-01T00:00:00",
        },
        id="canvas.list",
    ),
    # Custom events
    pytest.param(
        "export_custom_events",
        "list",
        (),
        {},
        "events/list",
        "GET",
        {},
        id="custom_events.list",
    ),
    pytest.param(
        "export_custom_events",
        "list",
        (),
        {"page": 3},
        "events/list",
        "GET",
        {"page": 3},
        id="custom_events.list-page",
    ),
    pytest.param(
        "export_custom_events",
        "analytics",
        ("login", 7),
        {
            "unit": "day",
            "end_date": "2026-01-31",
            "app_id": "a1",
            "segment_id": "sg1",
        },
        "events/data_series",
        "GET",
        {
            "event": "login",
            **DAYS_AND_END,
            "unit": "day",
            "app_id": "a1",
            "segment_id": "sg1",
        },
        id="custom_events.analytics",
    ),
    # KPIs
    *[
        pytest.param(
            "export_kpis",
            method,
            (7,),
            {"end_date": "2026-01-31", "app_id": "a1"},
            endpoint,
            "GET",
            {**DAYS_AND_END, "app_id": "a1"},
            id=f"kpis.{method}",
        )
        for method, endpoint in [
            ("daily_users", "kpi/new_users/data_series"),
            ("daily_actives", "kpi/dau/data_series"),
            ("monthly_actives", "kpi/mau/data_series"),
            ("app_uninstalls", "kpi/uninstalls/data_series"),
        ]
    ],
    pytest.param(
        "export_kpis",
        "daily_actives",
        (7,),
        {},
        "kpi/dau/data_series",
        "GET",
        {"length": 7},
        id="kpis.daily_actives-defaults",
    ),
    # Purchases
    pytest.param(
        "export_purchases",
        "list_products",
        (),
        {"page": "2"},
        "purchases/product_list",
        "GET",
        {"page": "2"},
        id="purchases.list_products",
    ),
    *[
        pytest.param(
            "export_purchases",
            method,
            (7,),
            {
                "end_date": "2026-01-31",
                "unit": "hour",
                "app_id": "a1",
                "product": "sku",
            },
            endpoint,
            "GET",
            {**DAYS_AND_END, "unit": "hour", "app_id": "a1", "product": "sku"},
            id=f"purchases.{method}",
        )
        for method, endpoint in [
            ("revenue", "purchases/revenue_series"),
            ("quantity", "purchases/quantity_series"),
        ]
    ],
    # Segments
    pytest.param(
        "export_segments",
        "list",
        (),
        {"page": 1, "sort": "asc"},
        "segments/list",
        "GET",
        {"page": 1, "sort_direction": "asc"},
        id="segments.list",
    ),
    pytest.param(
        "export_segments",
        "analytics",
        ("sg1", 7),
        {"end_date": "2026-01-31"},
        "segments/data_series",
        "GET",
        {"segment_id": "sg1", **DAYS_AND_END},
        id="segments.analytics",
    ),
    pytest.param(
        "export_segments",
        "details",
        ("sg1",),
        {},
        "segments/details",
        "GET",
        {"segment_id": "sg1"},
        id="segments.details",
    ),
    # Sessions
    pytest.param(
        "export_sessions",
        "app",
        (7,),
        {
            "unit": "day",
            "end_date": "2026-01-31",
            "app_id": "a1",
            "segment_id": "sg1",
        },
        "sessions/data_series",
        "GET",
        {**DAYS_AND_END, "unit": "day", "app_id": "a1", "segment_id": "sg1"},
        id="sessions.app",
    ),
    # Users
    pytest.param(
        "export_users",
        "profile",
        (),
        {
            "external_ids": ["u1"],
            "user_aliases": [{"alias_name": "a", "alias_label": "l"}],
            "device_id": "d1",
            "braze_id": "b1",
            "email_address": "a@example.com",
            "phone": "+15550100",
            "fields_to_export": ["email"],
        },
        "users/export/ids",
        "POST",
        {
            "external_ids": ["u1"],
            "user_aliases": [{"alias_name": "a", "alias_label": "l"}],
            "device_id": "d1",
            "braze_id": "b1",
            "email_address": "a@example.com",
            "phone": "+15550100",
            "fields_to_export": ["email"],
        },
        id="users.profile",
    ),
    pytest.param(
        "export_users",
        "segment",
        ("sg1", ["email"]),
        {},
        "users/export/segment",
        "POST",
        {"segment_id": "sg1", "fields_to_export": ["email"]},
        id="users.segment-defaults",
    ),
    pytest.param(
        "export_users",
        "segment",
        ("sg1", ["email"]),
        {
            "callback_endpoint": "https://x/cb",
            "custom_attributes": ["plan"],
            "output_format": "gzip",
        },
        "users/export/segment",
        "POST",
        {
            "segment_id": "sg1",
            "fields_to_export": ["email"],
            "callback_endpoint": "https://x/cb",
            "custom_attributes_to_export": ["plan"],
            "output_format": "gzip",
        },
        id="users.segment-all",
    ),
    pytest.param(
        "export_users",
        "export_control_group",
        (["email"],),
        {"callback_endpoint": "https://x/cb", "output_format": "zip"},
        "users/export/global_control_group",
        "POST",
        {
            "fields_to_export": ["email"],
            "callback_endpoint": "https://x/cb",
            "output_format": "zip",
        },
        id="users.export_control_group",
    ),
]


@pytest.mark.parametrize(
    ("group", "method", "args", "kwargs", "endpoint", "http_method", "data"),
    CASES,
)
def test_export_request(
    client: BrazeClient,
    sent,
    group,
    method,
    args,
    kwargs,
    endpoint,
    http_method,
    data,
) -> None:
    getattr(getattr(client, group), method)(*args, **kwargs)

    (req,) = sent
    assert (req.endpoint, req.method) == (endpoint, http_method)
    assert req.data == data


@pytest.mark.parametrize("days", [0, 101])
@pytest.mark.parametrize(
    ("group", "call", "error"),
    [
        (
            "export_campaigns",
            lambda g, d: g.analytics("c1", d),
            CampaignExportError,
        ),
        (
            "export_campaigns",
            lambda g, d: g.send("c1", "s1", d),
            CampaignExportError,
        ),
        (
            "export_segments",
            lambda g, d: g.analytics("sg1", d),
            SegmentExportError,
        ),
    ],
    ids=["campaigns.analytics", "campaigns.send", "segments.analytics"],
)
def test_days_must_be_1_to_100(
    client: BrazeClient, sent, group, call, error, days
) -> None:
    with pytest.raises(error, match="length of days"):
        call(getattr(client, group), days)

    assert sent == []


@pytest.mark.parametrize("days", [-1, 15])
def test_canvas_days_must_be_1_to_14(client: BrazeClient, sent, days) -> None:
    with pytest.raises(CanvasExportError, match="length of days"):
        client.export_canvas.export(
            "analytics", "cv1", "2026-01-01", "2026-01-31", days=days
        )

    assert sent == []


def test_canvas_rejects_unknown_scope(client: BrazeClient, sent) -> None:
    with pytest.raises(CanvasExportError, match="scope"):
        client.export_canvas.export(
            "totals", "cv1", "2026-01-01", "2026-01-31"
        )

    assert sent == []


def test_users_profile_requires_an_identifier(
    client: BrazeClient, sent
) -> None:
    with pytest.raises(MissingIdentifierError):
        client.export_users.profile(fields_to_export=["email"])

    assert sent == []
