from __future__ import annotations

import requests

from fuse.core.handlers.response import BrazeResponse, BrazeResponseError


def _response(status: int, body: bytes, headers: dict | None = None):
    res = requests.Response()
    res.status_code = status
    res._content = body
    res.headers.update(headers or {})
    return res


def test_error_returns_message_from_json_body() -> None:
    err = BrazeResponse(_response(400, b'{"message": "bad request"}')).error()

    assert isinstance(err, BrazeResponseError)
    assert err.code == 400
    assert err.message == "bad request"


def test_error_returns_parse_error_for_non_json_body() -> None:
    err = BrazeResponse(_response(502, b"<html>")).error()

    assert isinstance(err, BrazeResponseError)
    assert err.code == 502
    assert "Expecting value" in err.message


def test_is_ok_is_false_for_non_json_success() -> None:
    assert BrazeResponse(_response(200, b"<html>")).is_ok() is False


def test_is_ok_is_true_for_empty_json_success() -> None:
    assert BrazeResponse(_response(201, b"{}")).is_ok() is True


def test_rate_limit_headers_are_read() -> None:
    res = BrazeResponse(
        _response(
            200,
            b"{}",
            {
                "X-RateLimit-Limit": "250000",
                "X-RateLimit-Remaining": "249999",
                "X-RateLimit-Reset": "1700000000",
            },
        )
    )

    assert res.rate_limit() == 250000
    assert res.rate_limit_remaining() == 249999
    assert res.rate_limit_reset() == 1700000000


def test_rate_limit_is_none_when_header_missing() -> None:
    assert BrazeResponse(_response(200, b"{}")).rate_limit() is None
