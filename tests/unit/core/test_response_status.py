import requests

from fuse.core.handlers.response import BrazeResponse


def _response(reason):
    res = requests.Response()
    res.status_code = 200
    res._content = b"{}"
    res.reason = reason
    return res


def test_status_includes_reason() -> None:
    assert BrazeResponse(_response("OK")).status() == "200 OK"


def test_status_omits_missing_reason() -> None:
    assert BrazeResponse(_response(None)).status() == "200"
