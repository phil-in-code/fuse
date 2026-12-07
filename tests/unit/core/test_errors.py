from unittest import mock

import pytest
import requests

from fuse.core.errors import BrazeClientError, FuseError
from fuse.core.http_client import _http_request
from fuse.endpoints.handlers import exceptions


@pytest.mark.parametrize(
    "error",
    [
        BrazeClientError,
        *(
            obj
            for obj in vars(exceptions).values()
            if isinstance(obj, type)
            and issubclass(obj, Exception)
            and obj is not FuseError
        ),
    ],
)
def test_all_errors_share_base(error: type) -> None:
    assert issubclass(error, FuseError)


@mock.patch(
    "fuse.core.http_client.requests.request",
    side_effect=requests.ConnectionError("boom"),
)
def test_request_errors_are_chained(_request: mock.Mock) -> None:
    with pytest.raises(BrazeClientError, match="boom") as info:
        _http_request("https://rest.example.com/x", "get", {})

    assert isinstance(info.value.__cause__, requests.ConnectionError)
