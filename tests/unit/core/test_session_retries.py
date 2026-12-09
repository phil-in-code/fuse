from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import ClassVar

import pytest

from fuse import BrazeClient
from fuse.core.client import ClientCore


class _Handler(BaseHTTPRequestHandler):
    statuses: ClassVar[list[int]] = []
    calls: ClassVar[int] = 0

    def _respond(self) -> None:
        type(self).calls += 1
        status = type(self).statuses.pop(0) if type(self).statuses else 200
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"{}")

    do_GET = do_POST = _respond

    def log_message(self, format: str, *args: object) -> None:
        pass


@pytest.fixture
def server():
    _Handler.statuses = []
    _Handler.calls = 0
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def _client(url: str, max_retries: int = 2) -> ClientCore:
    return ClientCore("key", region=url, timeout=5, max_retries=max_retries)


def test_post_is_retried_on_429(server: str) -> None:
    _Handler.statuses = [429, 200]

    res = _client(server).api_post("users/track", {})

    assert res.status_code() == 200
    assert _Handler.calls == 2


def test_post_is_not_retried_on_5xx(server: str) -> None:
    _Handler.statuses = [503, 200]

    res = _client(server).api_post("users/track", {})

    assert res.status_code() == 503
    assert _Handler.calls == 1


def test_get_is_retried_on_5xx(server: str) -> None:
    _Handler.statuses = [503, 200]

    res = _client(server).api_get("campaigns/list")

    assert res.status_code() == 200
    assert _Handler.calls == 2


def test_last_response_returned_when_retries_run_out(server: str) -> None:
    _Handler.statuses = [429, 429, 429]

    res = _client(server, max_retries=2).api_post("users/track", {})

    assert res.status_code() == 429
    assert _Handler.calls == 3


def test_max_retries_zero_disables_retries(server: str) -> None:
    _Handler.statuses = [429, 200]

    res = _client(server, max_retries=0).api_post("users/track", {})

    assert res.status_code() == 429
    assert _Handler.calls == 1


def test_endpoint_groups_share_one_session() -> None:
    client = BrazeClient("key", region="US-01")

    groups = [
        v
        for v in (getattr(client, n) for n in dir(type(client)))
        if isinstance(v, ClientCore)
    ]
    assert {id(g.session) for g in groups} == {id(client.session)}
