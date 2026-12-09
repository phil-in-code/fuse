"""Quickstart: create a client, call an endpoint and read the response.

Usage:
    python examples/quickstart.py
"""

from __future__ import annotations

import argparse
import os
import sys

from fuse import BrazeClient


def main(argv: list[str] | None = None) -> int:
    # No options; parsing gives the script a --help.
    argparse.ArgumentParser(
        description=(__doc__ or "").partition("\n")[0],
        epilog="Reads BRAZE_API_KEY and BRAZE_REGION (default EU-02).",
    ).parse_args(argv)

    api_key = os.environ.get("BRAZE_API_KEY")
    if not api_key:
        sys.exit("Set BRAZE_API_KEY to a Braze REST API key.")

    # The region is the code of the Braze instance your workspace is on.
    braze = BrazeClient(
        api_key, region=os.environ.get("BRAZE_REGION", "EU-02")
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
