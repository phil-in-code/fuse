import pytest

from fuse.endpoints.handlers.exceptions import MissingIdentifierError
from fuse.utils.message import recipient


def test_recipient_omits_attributes_when_not_given() -> None:
    assert "attributes" not in recipient(external_id="user-1")


def test_recipient_sends_given_attributes() -> None:
    data = recipient(external_id="user-1", attributes={"plan": "pro"})

    assert data["attributes"] == {"plan": "pro"}


def test_recipient_by_external_id() -> None:
    assert recipient(external_id="user-1") == {
        "external_user_id": "user-1",
        "send_to_existing_only": True,
    }


def test_recipient_by_email_defaults_prioritization() -> None:
    assert recipient(email="a@example.com") == {
        "email": "a@example.com",
        "prioritization": ["most_recently_updated"],
        "send_to_existing_only": True,
    }


def test_recipient_by_email_with_prioritization() -> None:
    data = recipient(email="a@example.com", prioritization=["identified"])

    assert data["prioritization"] == ["identified"]


def test_external_id_supersedes_email() -> None:
    data = recipient(external_id="user-1", email="a@example.com")

    assert data["external_user_id"] == "user-1"
    assert "email" not in data


def test_recipient_requires_external_id_or_email() -> None:
    with pytest.raises(MissingIdentifierError, match="`external_id`"):
        recipient(alias_name="a", alias_label="l")


def test_recipient_sends_alias_and_properties() -> None:
    data = recipient(
        external_id="user-1",
        alias_name="a",
        alias_label="l",
        trigger_properties={"t": 1},
        canvas_entry_properties={"c": 2},
        send_to_existing_only=False,
    )

    assert data == {
        "external_user_id": "user-1",
        "user_alias": {"alias_name": "a", "alias_label": "l"},
        "trigger_properties": {"t": 1},
        "canvas_entry_properties": {"c": 2},
        "send_to_existing_only": False,
    }


@pytest.mark.parametrize("alias", [{"alias_name": "a"}, {"alias_label": "l"}])
def test_alias_name_and_label_must_be_given_together(alias: dict) -> None:
    with pytest.raises(MissingIdentifierError, match="together"):
        recipient(external_id="user-1", **alias)
