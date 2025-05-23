from fuse.endpoints.handlers.validation import if_greater_than


def test_validation() -> None:

    try:
        if_greater_than(2, 1)
    except Exception as e:
        assert str(e) == "out of bounds, enter a value <= 1"
