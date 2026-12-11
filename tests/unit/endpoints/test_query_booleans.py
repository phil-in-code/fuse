"""Boolean query parameters reach Braze as lowercase `true`.

These tests build the real request through `requests`, so they check the
URL Braze receives rather than the dict an endpoint method builds.
"""

from __future__ import annotations

from urllib.parse import parse_qs, urlsplit

import pytest
import requests

from fuse import BrazeClient


@pytest.fixture
def urls(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    seen: list[str] = []

    def send(self, prepared, **kwargs):
        seen.append(prepared.url)
        res = requests.Response()
        res.status_code = 200
        res._content = b"{}"
        return res

    monkeypatch.setattr(requests.Session, "send", send)
    return seen


def _query(url: str) -> dict[str, list[str]]:
    return parse_qs(urlsplit(url).query)


@pytest.mark.parametrize("scope", ["analytics", "summary"])
def test_canvas_export_breakdown_flags(urls, scope) -> None:
    BrazeClient("key", region="US-01").export_canvas.export(
        scope,
        "c1",
        "2026-01-01",
        "2026-01-07",
        include_variant_breakdown=True,
        include_step_breakdown=True,
        include_deleted_step_data=True,
    )

    (url,) = urls
    query = _query(url)
    assert query["include_variant_breakdown"] == ["true"]
    assert query["include_step_breakdown"] == ["true"]
    assert query["include_deleted_step_data"] == ["true"]


@pytest.mark.parametrize("group", ["export_campaigns", "export_canvas"])
def test_list_include_archived(urls, group) -> None:
    getattr(BrazeClient("key", region="US-01"), group).list(archived=True)

    (url,) = urls
    assert _query(url)["include_archived"] == ["true"]


def test_content_block_information_flags(urls) -> None:
    BrazeClient("key", region="US-01").template.content_block_information(
        "cb1",
        include_inclusion_data=True,
        include_has_translatable_content=True,
    )

    (url,) = urls
    query = _query(url)
    assert query["include_inclusion_data"] == ["true"]
    assert query["include_has_translatable_content"] == ["true"]


def test_flags_left_off_are_not_sent(urls) -> None:
    BrazeClient("key", region="US-01").export_canvas.export(
        "analytics", "c1", "2026-01-01", "2026-01-07"
    )

    (url,) = urls
    assert not any(key.startswith("include_") for key in _query(url))
    # Nothing else is mocked: no request reaches the network.
    assert url.startswith("https://rest.iad-01.braze.com/canvas/data_series")
