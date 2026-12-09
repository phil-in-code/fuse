from __future__ import annotations

import pytest
import requests

from fuse.core.handlers.response import BrazeResponse, BrazeResponseError


def _response(status: int, body: bytes, headers: dict | None = None):
    res = requests.Response()
    res.status_code = status
    res._content = body
    res.headers.update(headers or {})
    return res


def test_body_returns_parsed_json_or_raw_bytes() -> None:
    raw = _response(201, b'{"message": "success"}', {"X-Id": "1"})
    res = BrazeResponse(raw)

    assert res.body() == {"message": "success"}
    assert res.body(as_json=False) == b'{"message": "success"}'
    assert res.raw_body() == b'{"message": "success"}'
    assert res.native_response() is raw
    assert res.return_headers()["x-id"] == "1"
    assert res.status_code() == 201


def test_fast_json_parses_with_orjson() -> None:
    pytest.importorskip("orjson")

    res = BrazeResponse(_response(200, b'{"a": [1, 2]}'), fast_json=True)

    assert res.is_ok()
    assert res.body() == {"a": [1, 2]}


def test_fast_json_reports_parse_errors() -> None:
    pytest.importorskip("orjson")

    res = BrazeResponse(_response(502, b"<html>"), fast_json=True)

    assert res.is_ok() is False
    err = res.error()
    assert isinstance(err, BrazeResponseError)
    assert err.code == 502


def test_is_ok_accepts_another_status_prefix() -> None:
    res = BrazeResponse(_response(302, b"{}"))

    assert res.is_ok() is False
    assert res.is_ok("3") is True


def test_error_is_false_for_a_successful_response() -> None:
    assert BrazeResponse(_response(201, b"{}")).error() is False


@pytest.mark.parametrize(
    ("body", "message"),
    [
        (b'{"error": "invalid key"}', "invalid key"),
        (b'{"message": "bad request"}', "bad request"),
        # `error` wins when Braze sends both keys.
        (b'{"error": "e", "message": "m"}', "e"),
        (b"{}", "an error occurred but no details were provided"),
        (b"[]", "an error occurred but no details were provided"),
    ],
)
def test_error_message(body: bytes, message: str) -> None:
    res = BrazeResponse(_response(400, body))

    assert res.error_message() == message
    err = res.error()
    assert isinstance(err, BrazeResponseError)
    assert err.message == message


def test_error_repr() -> None:
    assert repr(BrazeResponseError(400, "bad")) == (
        "BrazeResponseError(code=400, message='bad')"
    )


@pytest.mark.parametrize(
    ("status", "body", "expected"),
    [
        (201, b'{"errors": [{"type": "x"}]}', [{"type": "x"}]),
        (201, b'{"message": "success"}', []),
        (201, b'{"errors": "not a list"}', []),
        (201, b"[]", []),
        (400, b'{"errors": [{"type": "x"}]}', []),
    ],
)
def test_partial_errors(status: int, body: bytes, expected: list) -> None:
    assert BrazeResponse(_response(status, body)).partial_errors() == expected


def test_rate_limit_reads_a_named_header() -> None:
    res = BrazeResponse(_response(200, b"{}", {"X-Custom-Limit": "10"}))

    assert res.rate_limit("X-Custom-Limit") == 10
    assert res.rate_limit_remaining() is None
    assert res.rate_limit_reset() is None
