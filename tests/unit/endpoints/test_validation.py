import pytest

from fuse.endpoints.handlers.validation import if_greater_than


def test_validation() -> None:
    with pytest.raises(ValueError, match="out of bounds, enter a value <= 1"):
        if_greater_than(2, 1)
