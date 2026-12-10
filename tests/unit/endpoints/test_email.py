import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    OutOfBoundsError,
)


@pytest.mark.parametrize(
    ("kwargs", "expected"),
    [
        ({"email": "a@example.com"}, {"email": "a@example.com"}),
        ({"phone": "+15550100"}, {"phone": "+15550100"}),
        (
            {"email": "a@example.com", "phone": "+15550100"},
            {"email": "a@example.com", "phone": "+15550100"},
        ),
    ],
)
@pytest.mark.parametrize(
    ("method", "http_method"),
    [
        ("list_subscription_state", "GET"),
        ("delete_subscription_state", "DELETE"),
    ],
)
def test_subscription_state(
    client: BrazeClient, sent, method, http_method, kwargs, expected
) -> None:
    with pytest.warns(
        DeprecationWarning, match=f"{method}\\(\\) is deprecated"
    ):
        getattr(client.email, method)(**kwargs)

    (req,) = sent
    assert (req.endpoint, req.method, req.data) == (
        "users/subscription",
        http_method,
        expected,
    )


@pytest.mark.parametrize(
    "method", ["list_subscription_state", "delete_subscription_state"]
)
def test_subscription_state_requires_email_or_phone(
    client: BrazeClient, sent, method
) -> None:
    with (
        pytest.warns(DeprecationWarning),
        pytest.raises(MissingIdentifierError, match="email"),
    ):
        getattr(client.email, method)()

    assert sent == []


@pytest.mark.parametrize(
    ("method", "route", "instead"),
    [
        (
            "list_subscription_state",
            "GET",
            "subscription.status() or subscription.list_groups()",
        ),
        (
            "delete_subscription_state",
            "DELETE",
            "change_subscription_status()",
        ),
    ],
)
def test_subscription_state_warning_names_the_alternative(
    client: BrazeClient, sent, method, route, instead
) -> None:
    with pytest.warns(DeprecationWarning) as record:
        getattr(client.email, method)(email="a@example.com")

    (warning,) = record
    message = str(warning.message)
    assert f"Braze no longer documents {route} /users/subscription" in message
    assert f"Use {instead} instead." in message
    # stacklevel points the warning at the caller, not at fuse itself.
    assert warning.filename == __file__


@pytest.mark.parametrize(
    ("method", "endpoint"),
    [
        ("list_hard_bounces", "email/hard_bounces"),
        ("list_unsubscribed", "email/unsubscribes"),
    ],
)
def test_list_by_date_range(client: BrazeClient, sent, method, endpoint):
    getattr(client.email, method)(
        start_date="2026-01-01", end_date="2026-01-31", limit=500, offset=10
    )

    (req,) = sent
    assert (req.endpoint, req.method) == (endpoint, "GET")
    assert req.data == {
        "start_date": "2026-01-01",
        "end_date": "2026-01-31",
        "limit": 500,
        "offset": 10,
    }


@pytest.mark.parametrize("method", ["list_hard_bounces", "list_unsubscribed"])
def test_list_by_email(client: BrazeClient, sent, method) -> None:
    getattr(client.email, method)(email="a@example.com")

    # Both list methods send Braze's default page size of 100.
    assert sent[0].data == {"limit": 100, "email": "a@example.com"}


def test_list_unsubscribed_sends_sort(client: BrazeClient, sent) -> None:
    client.email.list_unsubscribed(start_date="2026-01-01", sort="asc")

    assert sent[0].data == {
        "start_date": "2026-01-01",
        "limit": 100,
        "sort_direction": "asc",
    }


@pytest.mark.parametrize("method", ["list_hard_bounces", "list_unsubscribed"])
def test_list_requires_a_date_or_email(
    client: BrazeClient, sent, method
) -> None:
    with pytest.raises(MissingIdentifierError, match="start_date"):
        getattr(client.email, method)(limit=10)

    assert sent == []


@pytest.mark.parametrize("method", ["list_hard_bounces", "list_unsubscribed"])
def test_list_limit_is_at_most_500(client: BrazeClient, sent, method) -> None:
    with pytest.raises(OutOfBoundsError, match="<= 500"):
        getattr(client.email, method)(start_date="2026-01-01", limit=501)

    assert sent == []


@pytest.mark.parametrize(
    "email", ["a@example.com", ["a@example.com", "b@example.com"]]
)
def test_change_subscription_status(client: BrazeClient, sent, email) -> None:
    client.email.change_subscription_status(email, "opted_in")

    (req,) = sent
    assert (req.endpoint, req.method) == ("email/status", "POST")
    assert req.data == {"email": email, "subscription_state": "opted_in"}


@pytest.mark.parametrize(
    "email", ["a@example.com", ["a@example.com", "b@example.com"]]
)
@pytest.mark.parametrize(
    ("method", "endpoint"),
    [
        ("remove_hard_bounce", "email/bounce/remove"),
        ("remove_spam", "email/spam/remove"),
        ("blocklist_email", "email/blocklist"),
        ("blacklist_email", "email/blacklist"),
    ],
)
def test_address_list_endpoints(
    client: BrazeClient, sent, method, endpoint, email
) -> None:
    getattr(client.email, method)(email)

    (req,) = sent
    assert (req.endpoint, req.method, req.data) == (
        endpoint,
        "POST",
        {"email": email},
    )
