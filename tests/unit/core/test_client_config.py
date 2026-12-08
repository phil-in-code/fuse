import inspect

from fuse import BrazeClient
from fuse.core.client import ClientCore
from fuse.core.http_client import _http_request


def _groups(client: BrazeClient) -> list:
    return [
        v
        for v in (getattr(client, n) for n in dir(type(client)))
        if isinstance(v, ClientCore)
    ]


def test_options_reach_every_endpoint_group() -> None:
    client = BrazeClient("key", region="US-01", timeout=12, fast_json=False)

    groups = _groups(client)
    assert len(groups) == 15
    for group in groups:
        assert group.timeout == 12
        # The default is None, so False shows the option was passed through.
        assert group.fast_json is False


def test_default_timeouts_match() -> None:
    def default(func) -> int:
        return inspect.signature(func).parameters["timeout"].default

    assert (
        default(BrazeClient) == default(ClientCore) == default(_http_request)
    )
