"""Shared helpers for the examples.

The examples read their settings from environment variables:

- ``BRAZE_API_KEY``: a Braze REST API key (required).
- ``BRAZE_REGION``: your Braze instance code, such as ``US-01`` (default
  ``EU-02``).
"""

from __future__ import annotations

import json
import os
import sys

from fuse import BrazeClient
from fuse.core.handlers.response import BrazeResponse


def summary(doc: str | None) -> str:
    """Returns the first line of a docstring, for argparse help text."""

    return (doc or "").strip().partition("\n")[0]


def client(**options) -> BrazeClient:
    """Creates a client from the environment; `options` go to BrazeClient."""

    api_key = os.environ.get("BRAZE_API_KEY")
    if not api_key:
        sys.exit("Set BRAZE_API_KEY to a Braze REST API key.")

    return BrazeClient(
        api_key, region=os.environ.get("BRAZE_REGION", "EU-02"), **options
    )


def report(res: BrazeResponse) -> int:
    """Prints a response and returns an exit code: 0 on success, else 1."""

    print(res.status())

    if not res.is_ok():
        print(f"Error: {res.error_message()}")
        return 1

    print(json.dumps(res.body(), indent=2))

    # Braze can accept a request but reject some of its objects.
    for error in res.partial_errors():
        print(f"Rejected object: {error}")

    remaining = res.rate_limit_remaining()
    if remaining is not None:
        print(f"Rate limit remaining: {remaining}")

    return 0
