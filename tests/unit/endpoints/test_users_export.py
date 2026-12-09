from unittest import mock

import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import MissingIdentifierError


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def test_users_profile_accepts_phone_only(client: BrazeClient) -> None:
    with mock.patch.object(client.export_users, "api_post") as api_post:
        client.export_users.profile(phone="+15555550100")

    api_post.assert_called_once_with(
        "users/export/ids", {"phone": "+15555550100"}
    )


def test_users_profile_error_names_every_identifier(
    client: BrazeClient,
) -> None:
    with pytest.raises(MissingIdentifierError) as exc:
        client.export_users.profile(fields_to_export=["email"])

    for name in (
        "external_ids",
        "user_aliases",
        "device_id",
        "braze_id",
        "email_address",
        "phone",
    ):
        assert f"`{name}`" in str(exc.value)
