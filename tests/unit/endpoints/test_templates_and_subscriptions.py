import pytest

from fuse import BrazeClient


def test_templates_list_sends_every_filter(client: BrazeClient, sent) -> None:
    client.template.list(
        modified_after="2026-01-01",
        modified_before="2026-02-01",
        limit=50,
        offset=10,
    )

    (req,) = sent
    assert (req.endpoint, req.method) == ("templates/email/list", "GET")
    assert req.data == {
        "modified_after": "2026-01-01",
        "modified_before": "2026-02-01",
        "limit": 50,
        "offset": 10,
    }


def test_templates_list_without_filters(client: BrazeClient, sent) -> None:
    client.template.list()

    assert sent[0].data == {}


def test_templates_information(client: BrazeClient, sent) -> None:
    client.template.information("t1")

    (req,) = sent
    assert (req.endpoint, req.method) == ("templates/email/info", "GET")
    assert req.data == {"email_template_id": "t1"}


@pytest.mark.parametrize(
    ("kwargs", "identifier"),
    [
        ({}, {"external_id": "u1"}),
        ({"email": "a@example.com"}, {"email": "a@example.com"}),
        ({"phone": "+15550100"}, {"phone": "+15550100"}),
    ],
)
def test_subscription_status_identifier(
    client: BrazeClient, sent, kwargs, identifier
) -> None:
    # An email or phone replaces the external ID.
    client.subscription.status("g1", "u1", **kwargs)

    (req,) = sent
    assert (req.endpoint, req.method) == ("subscription/status/get", "GET")
    assert req.data == {"subscription_group_id": "g1", **identifier}


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({}, {"external_id": "u1"}),
        (
            {"email": "a@example.com", "limit": 10, "offset": 5},
            {"email": "a@example.com", "limit": 10, "offset": 5},
        ),
        ({"phone": "+15550100"}, {"phone": "+15550100"}),
    ],
)
def test_subscription_list_groups(
    client: BrazeClient, sent, kwargs, expected
) -> None:
    client.subscription.list_groups("u1", **kwargs)

    (req,) = sent
    assert (req.endpoint, req.method) == ("subscription/user/status", "GET")
    assert req.data == expected
