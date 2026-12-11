import json
from unittest import mock

import pytest

from fuse.core.client import ClientCore
from fuse.core.http_client import _http_request

URL = "https://rest.example.com/catalogs/shoes/items"


@pytest.mark.parametrize(
    ("call", "method"),
    [("api_delete", "DELETE"), ("api_put", "PUT"), ("api_patch", "PATCH")],
)
@mock.patch("fuse.core.client.BrazeResponse")
@mock.patch("fuse.core.client._http_request")
def test_body_methods_send_json(
    http_request: mock.Mock, _response: mock.Mock, call: str, method: str
) -> None:
    client = ClientCore("key", region="https://rest.example.com")

    getattr(client, call)("catalogs/shoes/items", {"items": [{"id": "1"}]})

    _url, sent_method, body, _headers, *_ = http_request.call_args.args
    assert sent_method == method
    assert json.loads(body) == {"items": [{"id": "1"}]}


@mock.patch("fuse.core.client.BrazeResponse")
@mock.patch("fuse.core.client._http_request")
def test_delete_without_data_sends_no_body(
    http_request: mock.Mock, _response: mock.Mock
) -> None:
    ClientCore("key", region="https://rest.example.com").api_delete(
        "catalogs/shoes"
    )

    assert http_request.call_args.args[2] is None


@pytest.mark.parametrize("method", ["delete", "put", "patch", "post"])
@mock.patch("fuse.core.http_client.requests.request")
def test_only_get_sends_query_params(request: mock.Mock, method: str) -> None:
    _http_request(URL, method, '{"a": 1}')

    assert request.call_args.kwargs["params"] is None
    assert request.call_args.kwargs["data"] == '{"a": 1}'


@mock.patch("fuse.core.http_client.requests.request")
def test_get_sends_query_params(request: mock.Mock) -> None:
    _http_request(URL, "get", {"a": 1})

    assert request.call_args.kwargs["params"] == {"a": 1}
    assert request.call_args.kwargs["data"] is None


@mock.patch("fuse.core.http_client.requests.request")
def test_get_sends_booleans_as_lowercase(request: mock.Mock) -> None:
    # requests would write Python's True as "True"; Braze expects "true".
    _http_request(URL, "get", {"a": True, "b": False, "c": 1, "d": "True"})

    assert request.call_args.kwargs["params"] == {
        "a": "true",
        "b": "false",
        "c": 1,
        "d": "True",
    }


@pytest.mark.parametrize("data", [None, "a=1"])
@mock.patch("fuse.core.http_client.requests.request")
def test_get_passes_other_data_through(request: mock.Mock, data) -> None:
    _http_request(URL, "get", data)

    assert request.call_args.kwargs["params"] == data


@mock.patch("fuse.core.http_client.requests.request")
def test_body_booleans_are_left_to_json(request: mock.Mock) -> None:
    _http_request(URL, "post", '{"a": true}')

    assert request.call_args.kwargs["data"] == '{"a": true}'
