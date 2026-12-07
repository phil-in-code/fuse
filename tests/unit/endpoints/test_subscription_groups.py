from unittest import mock

import pytest

from fuse import BrazeClient


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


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
