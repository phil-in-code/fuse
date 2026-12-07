from fuse.utils.message import recipient


def test_recipient_omits_attributes_when_not_given() -> None:
    assert "attributes" not in recipient(external_id="user-1")


def test_recipient_sends_given_attributes() -> None:
    data = recipient(external_id="user-1", attributes={"plan": "pro"})

    assert data["attributes"] == {"plan": "pro"}
