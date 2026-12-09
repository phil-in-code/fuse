import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import (
    MissingFieldError,
    OutOfBoundsError,
    UnsupportedValueError,
)

EMAIL_RECIPIENT = {
    "email": "a@example.com",
    "prioritization": ["identified", "most_recently_updated"],
}


def test_list_upcoming_campaigns(client: BrazeClient, sent) -> None:
    client.schedule.list_upcoming_campaigns("2026-12-31T00:00:00Z")

    (req,) = sent
    assert (req.endpoint, req.method) == (
        "messages/scheduled_broadcasts",
        "GET",
    )
    assert req.data == {"end_time": "2026-12-31T00:00:00Z"}


@pytest.mark.parametrize(
    ("send_id", "expected"),
    [
        (None, {"campaign_id": "c1"}),
        ("s1", {"campaign_id": "c1", "send_id": "s1"}),
    ],
)
def test_create_id(client: BrazeClient, sent, send_id, expected) -> None:
    client.send.create_id("c1", send_id=send_id)

    (req,) = sent
    assert (req.endpoint, req.method, req.data) == (
        "sends/id/create",
        "POST",
        expected,
    )


def test_campaign_sends_only_campaign_id_by_default(
    client: BrazeClient, sent
) -> None:
    client.send.campaign("c1")

    (req,) = sent
    assert (req.endpoint, req.method) == ("campaigns/trigger/send", "POST")
    assert req.data == {"campaign_id": "c1"}


def test_campaign_sends_every_option(client: BrazeClient, sent) -> None:
    client.send.campaign(
        "c1",
        send_id="s1",
        trigger_properties={"k": "v"},
        audience={"AND": []},
        recipients=[{"external_user_id": "u1"}, EMAIL_RECIPIENT],
        attachment=[{"file_name": "a.pdf", "url": "https://x/a.pdf"}],
    )

    assert sent[0].data == {
        "campaign_id": "c1",
        "send_id": "s1",
        "trigger_properties": {"k": "v"},
        "audience": {"AND": []},
        "recipients": [{"external_user_id": "u1"}, EMAIL_RECIPIENT],
        "attachment": [{"file_name": "a.pdf", "url": "https://x/a.pdf"}],
    }


def test_campaign_broadcast_drops_attachments(
    client: BrazeClient, sent
) -> None:
    # Braze accepts attachments only on non-broadcast sends.
    client.send.campaign(
        "c1", broadcast=True, attachment=[{"file_name": "a.pdf"}]
    )

    assert sent[0].data == {"campaign_id": "c1", "broadcast": True}


def test_canvas_message_sends_every_option(client: BrazeClient, sent) -> None:
    client.send.canvas_message(
        "cv1",
        canvas_entry_properties={"k": "v"},
        broadcast=True,
        audience={"AND": []},
        recipients=[EMAIL_RECIPIENT],
    )

    (req,) = sent
    assert (req.endpoint, req.method) == ("canvas/trigger/send", "POST")
    assert req.data == {
        "canvas_id": "cv1",
        "canvas_entry_properties": {"k": "v"},
        "broadcast": True,
        "audience": {"AND": []},
        "recipients": [EMAIL_RECIPIENT],
    }


def test_canvas_message_sends_only_canvas_id_by_default(
    client: BrazeClient, sent
) -> None:
    client.send.canvas_message("cv1")

    assert sent[0].data == {"canvas_id": "cv1"}


@pytest.mark.parametrize("method", ["campaign", "canvas_message"])
def test_recipients_are_limited_to_50(
    client: BrazeClient, sent, method
) -> None:
    recipients = [{"external_user_id": f"u{i}"} for i in range(51)]

    with pytest.raises(OutOfBoundsError, match="<= 50"):
        getattr(client.send, method)("id", recipients=recipients)

    assert sent == []


@pytest.mark.parametrize("method", ["campaign", "canvas_message"])
def test_50_recipients_are_accepted(client: BrazeClient, sent, method) -> None:
    recipients = [{"external_user_id": f"u{i}"} for i in range(50)]

    getattr(client.send, method)("id", recipients=recipients)

    assert len(sent[0].data["recipients"]) == 50


@pytest.mark.parametrize("method", ["campaign", "canvas_message"])
def test_email_recipient_requires_prioritization(
    client: BrazeClient, sent, method
) -> None:
    with pytest.raises(MissingFieldError, match="prioritization"):
        getattr(client.send, method)(
            "id", recipients=[{"email": "a@example.com"}]
        )

    assert sent == []


@pytest.mark.parametrize("method", ["campaign", "canvas_message"])
def test_email_recipient_rejects_unknown_prioritization(
    client: BrazeClient, sent, method
) -> None:
    recipient = {"email": "a@example.com", "prioritization": ["newest"]}

    with pytest.raises(UnsupportedValueError, match="'newest'"):
        getattr(client.send, method)("id", recipients=[recipient])

    assert sent == []
