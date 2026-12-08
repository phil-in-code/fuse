from unittest import mock

import pytest

from fuse import BrazeClient


def test_client_region_is_url() -> None:
    assert BrazeClient("key", region="US-01").region == (
        "https://rest.iad-01.braze.com"
    )


def test_client_region_defaults_to_eu02() -> None:
    assert BrazeClient("key").region == "https://rest.fra-02.braze.eu"


@pytest.mark.parametrize("region", ["", None])
def test_client_rejects_missing_region(region) -> None:
    with pytest.raises(ValueError, match="unknown region"):
        BrazeClient("key", region=region)


@mock.patch("fuse.core.client.BrazeResponse")
@mock.patch("fuse.core.client._http_request")
def test_direct_api_call_uses_region_url(
    http_request: mock.Mock, _response: mock.Mock
) -> None:
    BrazeClient("key", region="US-01").api_get("campaigns/list")

    assert http_request.call_args.args[0] == (
        "https://rest.iad-01.braze.com/campaigns/list"
    )
