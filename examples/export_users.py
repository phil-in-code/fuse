"""Export users: fetch profiles, or export a whole segment.

Usage:
    python examples/export_users.py profile --external-id user-123
    python examples/export_users.py profile --email ada@example.com
    python examples/export_users.py segment --segment-id ID \\
        --callback-endpoint https://example.com/braze-export
"""

from __future__ import annotations

import argparse
import sys

from _common import client, report

# Exporting only the fields you need is faster and lighter on rate limits.
FIELDS = ["external_id", "first_name", "email", "custom_attributes"]


def profile(args: argparse.Namespace) -> int:
    """Fetches up to 50 profiles by external ID, or one by email."""

    res = client().export_users.profile(
        external_ids=args.external_id,
        email_address=args.email,
        fields_to_export=FIELDS,
    )
    if report(res):
        return 1

    # Braze lists IDs it couldn't find rather than failing the request.
    for missing in res.body().get("invalid_user_ids", []):
        print(f"No profile for: {missing}")
    return 0


def segment(args: argparse.Namespace) -> int:
    """Starts an export of every user in a segment.

    Braze builds the export in the background, then posts the file locations
    to the callback endpoint (or to your workspace's cloud storage).
    """

    res = client().export_users.segment(
        segment_id=args.segment_id,
        fields_to_export=FIELDS,
        callback_endpoint=args.callback_endpoint,
    )
    return report(res)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("profile", help=profile.__doc__)
    user = p.add_mutually_exclusive_group(required=True)
    user.add_argument("--external-id", action="append")
    user.add_argument("--email")
    p.set_defaults(run=profile)

    p = commands.add_parser("segment", help=segment.__doc__.splitlines()[0])
    p.add_argument("--segment-id", required=True)
    p.add_argument("--callback-endpoint")
    p.set_defaults(run=segment)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
