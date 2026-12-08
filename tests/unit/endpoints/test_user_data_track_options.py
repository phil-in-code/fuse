from unittest import mock

import pytest

from fuse import BrazeClient
from fuse.core.model import MIME
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    OutOfBoundsError,
    UserRequestError,
)

EVENT = {"external_id": "u1", "name": "login", "time": "2026-01-01"}


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def _post(client: BrazeClient, method: str, **kwargs) -> tuple:
    with mock.patch.object(client.user, "api_post") as api_post:
        getattr(client.user, method)(**kwargs)
    return api_post.call_args.args


@pytest.mark.parametrize(
    ("method", "kwargs"),
    [
        ("track", {"external_id": "u1", "events": [EVENT]}),
        ("track_batch", {"events": [EVENT]}),
    ],
)
def test_track_options_sent(client: BrazeClient, method, kwargs) -> None:
    _, data = _post(
        client,
        method,
        group_id="run-1.a~b",
        skip_optional_event_processing=True,
        **kwargs,
    )

    assert data["group_id"] == "run-1.a~b"
    assert data["skip_optional_event_processing"] is True


def test_track_options_omitted_by_default(client: BrazeClient) -> None:
    _, data = _post(client, "track_batch", events=[EVENT])

    assert data == {"events": [EVENT]}


@pytest.mark.parametrize("group_id", ["", "has space", "x" * 129, "a/b"])
def test_invalid_group_id_rejected(client: BrazeClient, group_id) -> None:
    with pytest.raises(UserRequestError, match="group_id"):
        client.user.track_batch(events=[EVENT], group_id=group_id)


def test_track_batch_max_objects_allows_legacy_limit(
    client: BrazeClient,
) -> None:
    _, data = _post(
        client,
        "track_batch",
        attributes=[{"external_id": "u1"}] * 75,
        events=[EVENT] * 75,
        max_objects=225,
    )

    assert len(data["attributes"]) == len(data["events"]) == 75


def test_track_batch_default_limit_is_combined(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="requested: 76"):
        client.user.track_batch(
            attributes=[{"external_id": "u1"}], events=[EVENT] * 75
        )


def test_track_batch_limits_each_type(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="max `events` objects: 75"):
        client.user.track_batch(events=[EVENT] * 76, max_objects=225)


@pytest.mark.parametrize("max_objects", [0, 226])
def test_track_batch_max_objects_bounds(
    client: BrazeClient, max_objects
) -> None:
    with pytest.raises(OutOfBoundsError):
        client.user.track_batch(events=[EVENT], max_objects=max_objects)


def test_track_bulk_uses_bulk_endpoint(client: BrazeClient) -> None:
    events = [{**EVENT, "external_id": f"u{i}"} for i in range(1000)]
    endpoint, data = _post(client, "track_bulk", events=events)

    assert endpoint == "users/track/bulk"
    assert data == {"events": events}


def test_track_bulk_limits_total(client: BrazeClient) -> None:
    events = [{**EVENT, "external_id": f"u{i}"} for i in range(1001)]
    with pytest.raises(UserRequestError, match="requested: 1001"):
        client.user.track_bulk(events=events)


def test_track_bulk_max_objects_for_older_policy(client: BrazeClient) -> None:
    events = [{**EVENT, "external_id": f"u{i}"} for i in range(1001)]
    endpoint, _ = _post(
        client, "track_bulk", events=events, max_objects=10_000
    )

    assert endpoint == "users/track/bulk"


def test_track_bulk_limits_objects_per_user(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="per user: 100"):
        client.user.track_bulk(
            attributes=[{"external_id": "u1"}], events=[EVENT] * 100
        )


def test_track_bulk_requires_identifier(client: BrazeClient) -> None:
    with pytest.raises(MissingIdentifierError):
        client.user.track_bulk(events=[{"name": "login", "time": "x"}])


def test_track_bulk_limits_body_size(client: BrazeClient) -> None:
    big = "x" * 30_000
    attributes = [{"external_id": f"u{i}", "bio": big} for i in range(70)]
    with pytest.raises(UserRequestError, match="body size"):
        client.user.track_bulk(attributes=attributes)


def test_bulk_header_constant_removed() -> None:
    assert not hasattr(MIME.Header, "x_braze_bulk")
