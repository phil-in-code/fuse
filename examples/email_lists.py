"""Email lists and subscriptions: bounces, unsubscribes and opt-in state.

Usage:
    python examples/email_lists.py hard-bounces --days 7
    python examples/email_lists.py unsubscribes --days 7
    python examples/email_lists.py subscription --external-id user-123
    python examples/email_lists.py unsubscribe --email ada@example.com
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime, timedelta

from _common import client, report, summary


def _since(days: int) -> tuple[str, str]:
    """Returns (start, end) dates covering the last `days` days."""

    today = datetime.now(UTC).date()
    return (today - timedelta(days=days)).isoformat(), today.isoformat()


def hard_bounces(args: argparse.Namespace) -> int:
    """Lists addresses that hard bounced recently."""

    start, end = _since(args.days)
    res = client().email.list_hard_bounces(start_date=start, end_date=end)
    return report(res)


def unsubscribes(args: argparse.Namespace) -> int:
    """Lists addresses that unsubscribed recently."""

    start, end = _since(args.days)
    res = client().email.list_unsubscribed(start_date=start, end_date=end)
    return report(res)


def subscription(args: argparse.Namespace) -> int:
    """Lists the subscription groups a user belongs to."""

    return report(client().subscription.list_groups(args.external_id))


def unsubscribe(args: argparse.Namespace) -> int:
    """Unsubscribes an address from all email."""

    res = client().email.change_subscription_status(
        args.email, subscription_state="unsubscribed"
    )
    return report(res)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=summary(__doc__))
    commands = parser.add_subparsers(dest="command", required=True)

    for name, run in (
        ("hard-bounces", hard_bounces),
        ("unsubscribes", unsubscribes),
    ):
        p = commands.add_parser(name, help=run.__doc__)
        p.add_argument("--days", type=int, default=7)
        p.set_defaults(run=run)

    p = commands.add_parser("subscription", help=subscription.__doc__)
    p.add_argument("--external-id", required=True)
    p.set_defaults(run=subscription)

    p = commands.add_parser("unsubscribe", help=unsubscribe.__doc__)
    p.add_argument("--email", required=True)
    p.set_defaults(run=unsubscribe)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
