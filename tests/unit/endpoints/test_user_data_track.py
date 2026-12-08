from unittest import mock

import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    UserRequestError,
)

EVENT = {"name": "login", "time": "2026-01-01T00:00:00Z"}
PURCHASE = {
    "product_id": "sku",
    "currency": "USD",
    "price": 1.0,
    "time": "2026-01-01T00:00:00Z",
}
ALIAS = {"alias_name": "a", "alias_label": "l"}


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def _sent(client: BrazeClient, method: str = "track", **kwargs) -> dict:
    with mock.patch.object(client.user, "api_post") as api_post:
        getattr(client.user, method)(**kwargs)
    endpoint, data = api_post.call_args.args
    assert endpoint == "users/track"
    return data


def test_track_sends_many_events_and_purchases(client: BrazeClient) -> None:
    data = _sent(
        client,
        external_id="u1",
        events=[EVENT, EVENT, EVENT],
        purchases=[PURCHASE, PURCHASE],
    )

    assert data["events"] == [{"external_id": "u1", **EVENT}] * 3
    assert data["purchases"] == [{"external_id": "u1", **PURCHASE}] * 2


def test_track_limits_combined_objects(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="requested: 76"):
        client.user.track(
            external_id="u1",
            attributes={"first_name": "A"},
            events=[EVENT] * 75,
        )


@pytest.mark.parametrize(
    "attributes", [{"first_name": "A", "last_name": "B"}, [{"a": 1}]]
)
def test_track_accepts_attributes_dict_or_list_of_one(
    client: BrazeClient, attributes
) -> None:
    data = _sent(client, external_id="u1", attributes=attributes)

    expected = attributes if isinstance(attributes, dict) else attributes[0]
    assert data["attributes"] == [{"external_id": "u1", **expected}]


def test_track_rejects_more_than_one_attributes_object(
    client: BrazeClient,
) -> None:
    with pytest.raises(UserRequestError, match="track_batch"):
        client.user.track(external_id="u1", attributes=[{"a": 1}, {"b": 2}])


@pytest.mark.parametrize("attributes", ["name", 1, ["name"]])
def test_track_rejects_non_object_attributes(
    client: BrazeClient, attributes
) -> None:
    with pytest.raises(UserRequestError, match="object"):
        client.user.track(external_id="u1", attributes=attributes)


def test_track_subscription_groups_without_attributes(
    client: BrazeClient,
) -> None:
    groups = [{"subscription_group_id": "g", "subscription_state": "x"}]
    data = _sent(client, external_id="u1", subscription_groups=groups)

    assert data["attributes"] == [
        {"external_id": "u1", "subscription_groups": groups}
    ]


@pytest.mark.parametrize(
    ("kwargs", "identifier"),
    [
        ({"user_alias": ALIAS}, {"user_alias": ALIAS}),
        ({"braze_id": "b1"}, {"braze_id": "b1"}),
        ({"email": "a@b.co"}, {"email": "a@b.co"}),
        ({"phone": "+441234"}, {"phone": "+441234"}),
    ],
)
def test_track_identifiers(client: BrazeClient, kwargs, identifier) -> None:
    data = _sent(client, events=[EVENT], **kwargs)

    assert data["events"] == [{**identifier, **EVENT}]


def test_track_email_and_phone_are_attributes_with_primary(
    client: BrazeClient,
) -> None:
    data = _sent(
        client, external_id="u1", email="a@b.co", phone="+44", events=[EVENT]
    )

    assert data["attributes"] == [
        {"external_id": "u1", "email": "a@b.co", "phone": "+44"}
    ]
    assert data["events"] == [{"external_id": "u1", **EVENT}]


def test_track_email_finds_user_before_phone(client: BrazeClient) -> None:
    data = _sent(client, email="a@b.co", phone="+44", events=[EVENT])

    assert data["attributes"] == [{"email": "a@b.co", "phone": "+44"}]
    assert data["events"] == [{"email": "a@b.co", **EVENT}]


def test_track_rejects_two_primary_identifiers(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="only one"):
        client.user.track(external_id="u1", braze_id="b1", events=[EVENT])


def test_track_rejects_conflicting_object_identifier(
    client: BrazeClient,
) -> None:
    with pytest.raises(UserRequestError, match="conflicts"):
        client.user.track(
            external_id="u1", events=[{**EVENT, "user_alias": ALIAS}]
        )


def test_track_rejects_incomplete_alias(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="alias_label"):
        client.user.track(user_alias={"alias_name": "a"}, events=[EVENT])


def test_track_requires_identifier(client: BrazeClient) -> None:
    with pytest.raises(MissingIdentifierError):
        client.user.track(events=[EVENT])


def test_track_requires_an_object(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="at least one"):
        client.user.track(external_id="u1")


def test_track_update_existing_only_on_every_object(
    client: BrazeClient,
) -> None:
    data = _sent(
        client,
        external_id="u1",
        attributes={"a": 1},
        events=[EVENT],
        update_existing_only=True,
    )

    for name in ("attributes", "events"):
        assert data[name][0]["_update_existing_only"] is True


def test_track_batch_requires_an_object(client: BrazeClient) -> None:
    with pytest.raises(UserRequestError, match="at least one"):
        client.user.track_batch()


def test_track_batch_sends_objects(client: BrazeClient) -> None:
    events = [{"external_id": "u1", **EVENT}]
    data = _sent(client, "track_batch", events=events)

    assert data == {"events": events}
