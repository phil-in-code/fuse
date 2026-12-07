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
