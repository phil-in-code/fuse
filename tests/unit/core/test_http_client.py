from unittest import mock

from fuse.core.http_client import _http_request
from fuse.core.model import MIME

URL = "https://rest.example.com/users/track"
USER_AGENT = {MIME.Header.user_agent: MIME.Header.UserAgent.fuse_client}


@mock.patch("fuse.core.http_client.requests.request")
def test_none_headers_sends_user_agent(request: mock.Mock) -> None:
    _http_request(URL, "post", {"a": 1}, headers=None)

    assert request.call_args.kwargs["headers"] == USER_AGENT


@mock.patch("fuse.core.http_client.requests.request")
def test_headers_are_merged_without_mutating_caller(
    request: mock.Mock,
) -> None:
    headers = {"Authorization": "Bearer key"}

    _http_request(URL, "get", {"a": 1}, headers=headers)

    assert request.call_args.kwargs["headers"] == {**headers, **USER_AGENT}
    assert headers == {"Authorization": "Bearer key"}
