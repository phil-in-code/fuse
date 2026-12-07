import pytest

from fuse import BrazeClient
from fuse.settings import Region


def test_us10_url() -> None:
    assert Region().map_region("us-10") == "https://rest.us-10.braze.com"


def test_unknown_region_raises() -> None:
    with pytest.raises(ValueError, match="unknown region 'US01'"):
        Region().map_region("US01")


def test_client_rejects_unknown_region() -> None:
    with pytest.raises(ValueError):
        BrazeClient("key", region="EU-03")
