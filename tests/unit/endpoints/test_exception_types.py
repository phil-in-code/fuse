import pytest

from fuse import BrazeClient
from fuse.endpoints.handlers.exceptions import (
    CampaignExportError,
    CanvasExportError,
    MissingFieldError,
    OutOfBoundsError,
    UnsupportedValueError,
)
from fuse.endpoints.handlers.validation import (
    email_prioritization,
    if_greater_than,
)


def test_out_of_bounds_is_still_a_value_error() -> None:
    with pytest.raises(OutOfBoundsError) as info:
        if_greater_than(2, 1)

    assert isinstance(info.value, ValueError)


def test_unsupported_prioritization() -> None:
    with pytest.raises(UnsupportedValueError, match="'newest'") as info:
        email_prioritization(
            [{"email": "a@example.com", "prioritization": ["newest"]}]
        )

    assert isinstance(info.value, MissingFieldError)


def test_canvas_errors_use_canvas_type() -> None:
    client = BrazeClient("key", region="US-01")

    # An invalid scope is rejected before any request is sent.
    with pytest.raises(CanvasExportError) as info:
        client.export_canvas.export(
            "bad-scope", "cid", "2024-01-01", "2024-01-07"
        )

    assert isinstance(info.value, CampaignExportError)
