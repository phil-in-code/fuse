import sys
from importlib.resources import files
from unittest import mock

import pytest

from fuse import BrazeClient
from fuse.core.client import ClientCore


def test_unknown_option_raises() -> None:
    with pytest.raises(TypeError):
        BrazeClient("key", region="US-01", fast_jsn=True)


@mock.patch.dict(sys.modules, {"orjson": None})
def test_fast_json_without_orjson_raises_with_cause() -> None:
    with pytest.raises(ImportError, match="pip install orjson") as exc:
        BrazeClient("key", region="US-01", fast_json=True)

    assert isinstance(exc.value.__cause__, ImportError)


@mock.patch.dict(sys.modules, {"orjson": None})
def test_fast_json_checked_before_session_created() -> None:
    with (
        mock.patch("fuse.core.client.create_session") as create_session,
        pytest.raises(ImportError),
    ):
        ClientCore("key", fast_json=True)

    create_session.assert_not_called()


def test_package_is_marked_typed() -> None:
    assert files("fuse").joinpath("py.typed").is_file()
