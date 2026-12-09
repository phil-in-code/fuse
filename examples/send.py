"""Messaging: trigger a campaign or Canvas for a user.

Usage:
    python examples/send.py campaign --campaign-id ID --external-id user-123
    python examples/send.py canvas --canvas-id ID --email ada@example.com \\
        --property offer=spring

The campaign or Canvas must use API-triggered delivery.
"""

from __future__ import annotations

import argparse
import sys

from _common import client, report, summary

from fuse.utils.message import recipient


def _recipient(args: argparse.Namespace, *, canvas: bool) -> dict:
    """Builds the recipient, passing --property values to the message:
    as Canvas entry properties for a Canvas, else trigger properties."""

    properties = dict(p.split("=", 1) for p in args.property) or None
    return recipient(
        external_id=args.external_id,
        email=args.email,
        # Only message users who already exist in Braze.
        send_to_existing_only=True,
        trigger_properties=None if canvas else properties,
        canvas_entry_properties=properties if canvas else None,
    )


def campaign(args: argparse.Namespace) -> int:
    """Triggers an API-triggered campaign."""

    braze = client()

    # A send ID groups sends for reporting with export_campaigns.send().
    send_id = None
    if args.with_send_id:
        res = braze.send.create_id(args.campaign_id)
        if report(res):
            return 1
        send_id = res.body()["send_id"]

    res = braze.send.campaign(
        campaign_id=args.campaign_id,
        send_id=send_id,
        recipients=[_recipient(args, canvas=False)],
    )
    return report(res)


def canvas(args: argparse.Namespace) -> int:
    """Triggers an API-triggered Canvas."""

    res = client().send.canvas_message(
        canvas_id=args.canvas_id,
        recipients=[_recipient(args, canvas=True)],
    )
    return report(res)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=summary(__doc__))
    commands = parser.add_subparsers(dest="command", required=True)

    for name, run, id_flag in (
        ("campaign", campaign, "--campaign-id"),
        ("canvas", canvas, "--canvas-id"),
    ):
        p = commands.add_parser(name, help=run.__doc__)
        p.add_argument(id_flag, required=True)
        user = p.add_mutually_exclusive_group(required=True)
        user.add_argument("--external-id")
        user.add_argument("--email")
        p.add_argument(
            "--property",
            action="append",
            default=[],
            metavar="KEY=VALUE",
            help="a property for the message's Liquid; repeatable",
        )
        p.set_defaults(run=run)

    commands.choices["campaign"].add_argument(
        "--with-send-id",
        action="store_true",
        help="create a send ID first, for send-level analytics",
    )

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
