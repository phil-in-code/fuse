"""Error handling: validation errors, failed requests, rejected requests and
client configuration.

Usage:
    python examples/error_handling.py validation   # runs offline
    python examples/error_handling.py request
    python examples/error_handling.py config

Fuse reports problems in three ways:

1. An invalid request raises before anything is sent, with a FuseError
   subclass such as MissingIdentifierError.
2. A request that can't complete (connection error, timeout) raises
   BrazeClientError, with the original requests error as __cause__.
3. A request that Braze rejects doesn't raise: check res.is_ok() and
   res.error().
"""

from __future__ import annotations

import argparse
import sys

import requests
from _common import client, summary

from fuse import BrazeClient
from fuse.core.errors import BrazeClientError, FuseError
from fuse.endpoints.handlers.exceptions import (
    MissingIdentifierError,
    UserRequestError,
)


def validation(args: argparse.Namespace) -> int:
    """Shows requests that Fuse rejects before sending anything."""

    # No request is sent, so any key works here.
    braze = BrazeClient("not-a-real-key", region="US-01")
    event = {"name": "signed_up", "time": "2026-01-01T00:00:00Z"}

    attempts = {
        "no identifier": lambda: braze.user.track(events=[event]),
        "two identifiers": lambda: braze.user.track(
            external_id="user-123", braze_id="abc", events=[event]
        ),
        "event missing time": lambda: braze.user.track(
            external_id="user-123", events=[{"name": "signed_up"}]
        ),
        "76 objects": lambda: braze.user.track_batch(
            events=[{"external_id": "user-123", **event}] * 76
        ),
    }

    for name, attempt in attempts.items():
        try:
            attempt()
        except MissingIdentifierError as e:
            print(f"{name}: missing identifier: {e}")
        except UserRequestError as e:
            print(f"{name}: invalid request: {e}")

    # Bad client settings fail at once, too.
    for name, make in (
        ("unknown region", lambda: BrazeClient("key", region="EU-03")),
        # Type checkers flag the typo too; it's deliberate here.
        (
            "misspelt option",
            lambda: BrazeClient("key", fast_jsn=True),  # pyright: ignore[reportCallIssue]
        ),
    ):
        try:
            make()
        except (ValueError, TypeError) as e:
            print(f"{name}: {type(e).__name__}: {e}")

    return 0


def request(args: argparse.Namespace) -> int:
    """Handles every outcome of a real request."""

    braze = client()

    try:
        res = braze.export_campaigns.details("not-a-real-campaign-id")
    except BrazeClientError as e:
        # The request didn't complete: network trouble or a timeout.
        print(f"Request failed: {e} (cause: {e.__cause__!r})")
        return 1
    except FuseError as e:
        # Fuse rejected the request before sending it.
        print(f"Invalid request: {e}")
        return 1

    if not res.is_ok():
        # Braze answered, but rejected the request.
        # error() returns False only for a successful response.
        if error := res.error():
            print(f"Braze rejected the request: {error.code} {error.message}")
        return 1

    print(res.body())
    return 0


def config(args: argparse.Namespace) -> int:
    """Shows timeout, retry and session options."""

    # Retries: rate-limited requests (429) are retried with backoff, honouring
    # Retry-After; so are server errors, except for POST, to avoid sending a
    # message twice. max_retries=0 turns retries off.
    braze = client(timeout=10, max_retries=5)
    print(f"Timeout {braze.timeout}s, session {braze.session!r}")

    # Bring your own session, for example to add a proxy or extra headers.
    # max_retries is ignored: the session's own adapters decide.
    session = requests.Session()
    session.headers["X-Request-Source"] = "fuse-example"
    braze = client(session=session)

    # Every endpoint group shares the client's session and settings.
    assert braze.send.session is braze.export_users.session is session
    print("All endpoint groups share one session.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=summary(__doc__))
    commands = parser.add_subparsers(dest="command", required=True)
    for run in (validation, request, config):
        commands.add_parser(run.__name__, help=run.__doc__).set_defaults(
            run=run
        )

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
