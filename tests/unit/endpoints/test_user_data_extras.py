from unittest import mock

import pytest
from requests import Response

from fuse import BrazeClient
from fuse.core.handlers.response import BrazeResponse
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    UserRequestError,
)

PURCHASE = {
    "external_id": "u1",
    "product_id": "sku",
    "currency": "USD",
    "price": 1.0,
    "time": "2026-01-01",
}
ALIAS = {"alias_name": "a", "alias_label": "l"}


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def _response(status: int, content: bytes) -> BrazeResponse:
    res = Response()
    res.status_code = status
    res._content = content
    return BrazeResponse(res)


def test_partial_errors_listed_on_success() -> None:
    res = _response(
        201,
        b'{"message": "success", "errors": '
        b'[{"type": "bad time", "input_array": "events", "index": 0}]}',
    )

    assert res.is_ok()
    assert res.partial_errors() == [
        {"type": "bad time", "input_array": "events", "index": 0}
    ]


@pytest.mark.parametrize(
    ("status", "content"),
    [
        (201, b'{"message": "success"}'),
        (400, b'{"message": "bad", "errors": [{"type": "x"}]}'),
        (201, b"<html>"),
    ],
)
def test_partial_errors_empty_otherwise(status, content) -> None:
    assert _response(status, content).partial_errors() == []


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [
        ("track", {"external_id": "u1", "events": [{"name": "login"}]}),
        ("track_batch", {"events": [{"external_id": "u1", "time": "t"}]}),
        ("track_bulk", {"events": [{"external_id": "u1", "name": "x"}]}),
    ],
)
def test_events_require_name_and_time(
    client: BrazeClient, method, kwargs
) -> None:
    with pytest.raises(UserRequestError, match=r"events\[0\]"):
        getattr(client.user, method)(**kwargs)


def test_purchases_require_fields(client: BrazeClient) -> None:
    purchase = {k: v for k, v in PURCHASE.items() if k != "currency"}
    with pytest.raises(UserRequestError, match="currency"):
        client.user.track_batch(purchases=[purchase])


@pytest.mark.parametrize("quantity", [0, 101])
def test_purchase_quantity_bounds(client: BrazeClient, quantity) -> None:
    with pytest.raises(UserRequestError, match="quantity"):
        client.user.track_batch(purchases=[{**PURCHASE, "quantity": quantity}])


@pytest.mark.parametrize(
    ("kwargs", "data"),
    [
        ({"external_ids": ["u1"]}, {"external_ids": ["u1"]}),
        ({"user_aliases": [ALIAS]}, {"user_aliases": [ALIAS]}),
        ({"braze_ids": ["b1"]}, {"braze_ids": ["b1"]}),
    ],
)
def test_delete_identifiers(client: BrazeClient, kwargs, data) -> None:
    with mock.patch.object(client.user, "api_post") as api_post:
        client.user.delete(**kwargs)

    api_post.assert_called_once_with("users/delete", data)


def test_delete_one_kind_of_identifier(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="only one"):
        client.user.delete(["u1"], braze_ids=["b1"])


def test_delete_requires_identifiers(client: BrazeClient) -> None:
    with pytest.raises(MissingIdentifierError):
        client.user.delete()


def test_delete_limit(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="requested: 51"):
        client.user.delete(braze_ids=["b"] * 51)


def test_delete_rejects_incomplete_alias(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="alias_label"):
        client.user.delete(user_aliases=[{"alias_name": "a"}])
