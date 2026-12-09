from __future__ import annotations

import json

import pytest

from fuse import BrazeClient


def test_default_headers_authenticate_and_send_json(
    client: BrazeClient, sent
) -> None:
    client.api_get("x")

    assert sent[0].headers == {
        "Content-Type": "application/json",
        "Authorization": "Bearer key",
    }


def test_custom_headers_are_added_and_can_override(
    client: BrazeClient, sent
) -> None:
    client.api_post(
        "x", {}, headers={"X-Extra": "1", "Content-Type": "text/plain"}
    )

    assert sent[0].headers == {
        "Content-Type": "text/plain",
        "Authorization": "Bearer key",
        "X-Extra": "1",
    }


@pytest.mark.parametrize(
    ("method", "http_method"),
    [("api_put", "PUT"), ("api_patch", "PATCH"), ("api_post", "POST")],
)
def test_body_methods_send_json(
    client: BrazeClient, sent, method, http_method
) -> None:
    getattr(client, method)("x", {"a": 1})

    assert (sent[0].method, sent[0].data) == (http_method, {"a": 1})


def test_json_payload_uses_the_standard_library_by_default(
    client: BrazeClient,
) -> None:
    assert client._format_json_payload({"a": 1}) == json.dumps({"a": 1})


def test_fast_json_payload_uses_orjson() -> None:
    orjson = pytest.importorskip("orjson")
    client = BrazeClient("key", region="US-01", fast_json=True)

    payload = client._format_json_payload({"a": 1})

    assert payload == orjson.dumps({"a": 1})
    assert isinstance(payload, bytes)


def test_fast_json_reaches_endpoint_groups(sent) -> None:
    pytest.importorskip("orjson")
    client = BrazeClient("key", region="US-01", fast_json=True)

    client.send.create_id("c1")

    assert sent[0].data == {"campaign_id": "c1"}
