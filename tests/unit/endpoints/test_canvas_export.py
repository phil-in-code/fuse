from unittest import mock

import pytest

from fuse import BrazeClient


@pytest.fixture
def client() -> BrazeClient:
    return BrazeClient("key", region="US-01")


def test_canvas_export_uses_braze_date_params(client: BrazeClient) -> None:
    with mock.patch.object(client.export_canvas, "api_get") as api_get:
        client.export_canvas.export(
            "analytics", "cid", "2024-01-01", "2024-01-07"
        )

    api_get.assert_called_once_with(
        "canvas/data_series",
        {
            "canvas_id": "cid",
            "starting_at": "2024-01-01",
            "ending_at": "2024-01-07",
        },
    )


def test_canvas_export_days_sends_length(client: BrazeClient) -> None:
    with mock.patch.object(client.export_canvas, "api_get") as api_get:
        client.export_canvas.export(
            "summary", "cid", "2024-01-01", "2024-01-07", days=7
        )

    api_get.assert_called_once_with(
        "canvas/data_summary",
        {"canvas_id": "cid", "ending_at": "2024-01-07", "length": 7},
    )
