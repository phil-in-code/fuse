"""User data: track attributes, events and purchases, and manage profiles.

Usage:
    python examples/user_data.py track --external-id user-123
    python examples/user_data.py nested --external-id user-123
    python examples/user_data.py batch --external-id user-1 --external-id user-2
    python examples/user_data.py alias --email ada@example.com --external-id user-123
    python examples/user_data.py delete --external-id user-123 --yes

WARNING: these requests change real profiles, and Braze counts a data point
for each attribute it processes. Use a test workspace.
"""

from __future__ import annotations

import argparse
import sys

from _common import client, report, summary

from fuse.utils.moment import iso8601_timestamp


def track(args: argparse.Namespace) -> int:
    """Updates one user's attributes, and logs an event and a purchase."""

    now = iso8601_timestamp()
    res = client().user.track(
        external_id=args.external_id,
        attributes={"first_name": "Ada", "plan": "premium"},
        # A user can have any number of events and purchases per request.
        events=[
            {"name": "signed_up", "time": now},
            {"name": "viewed_pricing", "time": now, "properties": {"page": 2}},
        ],
        purchases=[
            {
                "product_id": "annual",
                "currency": "GBP",
                "price": 49.0,
                "time": now,
            }
        ],
        # Only update a profile that already exists.
        update_existing_only=args.existing_only,
    )
    return report(res)


def nested(args: argparse.Namespace) -> int:
    """Updates nested custom attributes without overwriting the rest."""

    res = client().user.track(
        external_id=args.external_id,
        attributes={
            # Deep-merged into the existing object by `merge_objects`.
            "preferences": {"newsletter": True, "topics": {"sport": True}},
            # Updates the array item whose `id` is 1.
            "memberships": {
                "$update": [
                    {
                        "$identifier_key": "id",
                        "$identifier_value": 1,
                        "$new_object": {"status": "active"},
                    }
                ]
            },
        },
        merge_objects=True,
        update_existing_only=True,
    )
    return report(res)


def batch(args: argparse.Namespace) -> int:
    """Updates several users in one request; each object names its user."""

    now = iso8601_timestamp()
    res = client().user.track_batch(
        attributes=[
            {"external_id": user, "plan": "trial"} for user in args.external_id
        ],
        events=[
            {"external_id": user, "name": "trial_started", "time": now}
            for user in args.external_id
        ],
    )
    return report(res)


def alias(args: argparse.Namespace) -> int:
    """Creates an alias-only profile for an email, then identifies it."""

    braze = client()
    alias_name, alias_label = args.email, "email"

    # An alias-only profile, for a user who has no external ID yet.
    if report(
        braze.user.track_email_alias(args.email, alias_name, alias_label)
    ):
        return 1

    # Later, once they sign up, merge the alias into their identified profile.
    return report(
        braze.user.identify(args.external_id, alias_name, alias_label)
    )


def delete(args: argparse.Namespace) -> int:
    """Permanently deletes profiles."""

    if not args.yes:
        print("Deleting profiles can't be undone. Pass --yes to confirm.")
        return 1

    return report(client().user.delete(external_ids=args.external_id))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=summary(__doc__))
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("track", help=track.__doc__)
    p.add_argument("--external-id", required=True)
    p.add_argument("--existing-only", action="store_true")
    p.set_defaults(run=track)

    p = commands.add_parser("nested", help=nested.__doc__)
    p.add_argument("--external-id", required=True)
    p.set_defaults(run=nested)

    p = commands.add_parser("batch", help=batch.__doc__)
    p.add_argument("--external-id", action="append", required=True)
    p.set_defaults(run=batch)

    p = commands.add_parser("alias", help=alias.__doc__)
    p.add_argument("--email", required=True)
    p.add_argument("--external-id", required=True)
    p.set_defaults(run=alias)

    p = commands.add_parser("delete", help=delete.__doc__)
    p.add_argument("--external-id", action="append", required=True)
    p.add_argument("--yes", action="store_true", help="confirm the deletion")
    p.set_defaults(run=delete)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
