import pytest

from fuse.endpoints.handlers.exceptions import (
    MissingFieldError,
    OutOfBoundsError,
)
from fuse.endpoints.handlers.validation import (
    email_prioritization,
    if_greater_than,
)


def test_validation() -> None:
    with pytest.raises(ValueError, match="out of bounds, enter a value <= 1"):
        if_greater_than(2, 1)


def test_if_greater_than_allows_the_threshold() -> None:
    if_greater_than(1, 1)


def test_if_greater_than_uses_a_custom_description() -> None:
    with pytest.raises(OutOfBoundsError, match="^too many$"):
        if_greater_than(2, 1, description="too many")


def test_email_prioritization_ignores_recipients_without_email() -> None:
    email_prioritization([{"external_user_id": "u1"}])


def test_email_prioritization_accepts_supported_values() -> None:
    email_prioritization(
        [
            {
                "email": "a@example.com",
                "prioritization": [
                    "identified",
                    "unidentified",
                    "most_recently_updated",
                    "least_recently_updated",
                ],
            }
        ]
    )


def test_email_prioritization_checks_every_recipient() -> None:
    recipients = [
        {"email": "a@example.com", "prioritization": ["identified"]},
        {"email": "b@example.com"},
    ]

    with pytest.raises(MissingFieldError):
        email_prioritization(recipients)
