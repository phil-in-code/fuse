"""Shared fixtures for the unit tests."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from unittest import mock

import pytest

from fuse import BrazeClient
from fuse.core.client import ClientCore


@dataclass
class Request:
    """A request an endpoint method sent, with its body decoded."""

    endpoint: str
    method: str
    data: Any
    headers: dict | None


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


@pytest.fixture
def sent(monkeypatch: pytest.MonkeyPatch) -> list[Request]:
    """Records every request instead of sending it.

    JSON bodies (POST, PUT, PATCH and DELETE) are decoded back into Python
    objects, so tests can compare them with plain dicts.
    """

    requests: list[Request] = []

    def record(self, endpoint, method, data, headers=None):
        if isinstance(data, (bytes, str)):
            data = json.loads(data)
        requests.append(Request(endpoint, method, data, headers))
        return mock.sentinel.response

    monkeypatch.setattr(ClientCore, "_http_request", record)
    return requests
