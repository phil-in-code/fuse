"""Quickstart: create a client, call an endpoint and read the response.

Usage:
    python examples/quickstart.py
"""

from __future__ import annotations

import os
import sys

from fuse import BrazeClient


def main() -> int:
    # The region is the code of the Braze instance your workspace is on.
    braze = BrazeClient(
        os.environ["BRAZE_API_KEY"],
        region=os.environ.get("BRAZE_REGION", "EU-02"),
    )

    # Endpoint groups follow the Braze docs: here, Export > Campaigns.
    res = braze.export_campaigns.list()

    # Braze rejecting a request doesn't raise: check the response.
    if not res.is_ok():
        print(f"{res.status()}: {res.error_message()}")
        return 1

    campaigns = res.body().get("campaigns", [])
    print(f"Found {len(campaigns)} campaigns:")
    for campaign in campaigns:
        print(f"- {campaign.get('name')} ({campaign.get('id')})")

    print(
        f"Requests left this rate-limit window: {res.rate_limit_remaining()}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
