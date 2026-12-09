"""Analytics: campaigns, segments, KPIs and revenue from the Export API.

Usage:
    python examples/analytics.py campaigns
    python examples/analytics.py campaign --campaign-id ID --days 7
    python examples/analytics.py segments
    python examples/analytics.py kpis --days 30
    python examples/analytics.py revenue --days 30
"""

from __future__ import annotations

import argparse
import sys

from _common import client, report, summary


def campaigns(args: argparse.Namespace) -> int:
    """Lists campaigns, most recently created first, page by page."""

    braze = client()
    page = 0
    while True:
        res = braze.export_campaigns.list(page=page)
        if not res.is_ok():
            return report(res)

        batch = res.body().get("campaigns", [])
        for campaign in batch:
            print(f"{campaign['id']}  {campaign['name']}")

        # Braze returns up to 100 campaigns per page.
        if len(batch) < 100:
            return 0
        page += 1


def campaign(args: argparse.Namespace) -> int:
    """Shows a campaign's details and its daily analytics."""

    braze = client()
    if report(braze.export_campaigns.details(args.campaign_id)):
        return 1
    return report(
        braze.export_campaigns.analytics(args.campaign_id, args.days)
    )


def segments(args: argparse.Namespace) -> int:
    """Lists segments."""

    return report(client().export_segments.list())


def kpis(args: argparse.Namespace) -> int:
    """Shows daily and monthly active users, and new users."""

    braze = client()
    for name, call in (
        ("Daily active users", braze.export_kpis.daily_actives),
        ("Monthly active users", braze.export_kpis.monthly_actives),
        ("New users", braze.export_kpis.daily_users),
    ):
        print(f"\n{name} (last {args.days} days)")
        if report(call(days=args.days)):
            return 1
    return 0


def revenue(args: argparse.Namespace) -> int:
    """Shows daily revenue, optionally for one product."""

    res = client().export_purchases.revenue(
        days=args.days, unit="day", product=args.product
    )
    return report(res)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=summary(__doc__))
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("campaigns", help=campaigns.__doc__).set_defaults(
        run=campaigns
    )

    p = commands.add_parser("campaign", help=campaign.__doc__)
    p.add_argument("--campaign-id", required=True)
    p.add_argument("--days", type=int, default=7)
    p.set_defaults(run=campaign)

    commands.add_parser("segments", help=segments.__doc__).set_defaults(
        run=segments
    )

    p = commands.add_parser("kpis", help=kpis.__doc__)
    p.add_argument("--days", type=int, default=30)
    p.set_defaults(run=kpis)

    p = commands.add_parser("revenue", help=revenue.__doc__)
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--product")
    p.set_defaults(run=revenue)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
