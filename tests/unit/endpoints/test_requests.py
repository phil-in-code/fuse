from unittest import mock

import pytest

from fuse import BrazeClient


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def test_templates_list_sends_modified_before(client: BrazeClient) -> None:
    with mock.patch.object(client.template, "api_get") as api_get:
        client.template.list(modified_before="2024-01-01")

    api_get.assert_called_once_with(
        "templates/email/list", {"modified_before": "2024-01-01"}
    )


def test_canvas_export_uses_braze_date_params(client: BrazeClient) -> None:
    with mock.patch.object(client.export_canvas, "api_get") as api_get:
        client.export_canvas.export(
            "analytics", "cid", "2024-01-01", "2024-01-07"
        )

    api_get.assert_called_once_with(
        "canvas/data_series",
        {
            "canvas_id": "cid",
            "starting_at": "2024-01-01",
            "ending_at": "2024-01-07",
        },
    )


def test_canvas_export_days_sends_length(client: BrazeClient) -> None:
    with mock.patch.object(client.export_canvas, "api_get") as api_get:
        client.export_canvas.export(
            "summary", "cid", "2024-01-01", "2024-01-07", days=7
        )

    api_get.assert_called_once_with(
        "canvas/data_summary",
        {"canvas_id": "cid", "ending_at": "2024-01-07", "length": 7},
    )


@pytest.mark.parametrize("method", ["status", "list_groups"])
def test_subscription_accepts_email_and_phone(
    client: BrazeClient, method: str
) -> None:
    args = ("group-1", "user-1") if method == "status" else ("user-1",)

    with mock.patch.object(client.subscription, "api_get") as api_get:
        getattr(client.subscription, method)(
            *args, email="a@example.com", phone="+15555550100"
        )

    data = api_get.call_args.args[1]
    assert "external_id" not in data
    assert data["email"] == "a@example.com"
    assert data["phone"] == "+15555550100"


def test_users_profile_accepts_phone_only(client: BrazeClient) -> None:
    with mock.patch.object(client.export_users, "api_post") as api_post:
        client.export_users.profile(phone="+15555550100")

    api_post.assert_called_once_with(
        "users/export/ids", {"phone": "+15555550100"}
    )
