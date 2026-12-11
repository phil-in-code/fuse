"""Fuse is an SDK for the Braze REST-based API.

It provides a simple and intuitive way to interact with the Braze API.

The SDK is built on top of the requests library and supports Python 3.11+.
"""

from __future__ import annotations

# Kept equal to VERSION by `just bump`; checked by the tests and on release.
__version__ = "0.14.0-rc.1"


from functools import cached_property
from typing import TypeVar

import requests

from . import utils  # noqa: F401 (keeps fuse.utils available)

# Core API client.
from .core.client import ClientCore
from .core.model import API

# Braze endpoint groups.
from .endpoints.documentation import Documentation
from .endpoints.email import Email
from .endpoints.export import (
    Campaigns,
    Canvas,
    CustomEvents,
    Export,
    KPIs,
    Purchases,
    Segments,
    Sessions,
    Users,
)
from .endpoints.messages import Schedule, Send
from .endpoints.subscription_groups import SubscriptionGroups
from .endpoints.templates import Templates
from .endpoints.user_data import UserData
from .settings import Region

__all__ = ["BrazeClient", "ClientCore", "Region", "__version__"]

# Manage datacenter allocation.
datacenter = Region()

_Group = TypeVar("_Group", bound=ClientCore)


class BrazeClient(ClientCore):
    """Client for the Braze REST API.

    Endpoints are grouped as attributes that follow the Braze documentation,
    for example ``client.export_users`` or ``client.send``. All groups share
    the client's settings and one HTTP session.

    :param api_key: A Braze REST API key.
    :param region: The code of the Braze instance the workspace is on, such
        as ``"US-01"`` or ``"EU-02"`` (case-insensitive). See
        :class:`fuse.settings.Region` for the supported codes.
    :param timeout: Connection timeout in seconds; the read timeout is double
        this value.
    :param fast_json: Use ``orjson`` to serialize requests and parse
        responses. Requires ``pip install orjson``.
    :param max_retries: How many times to retry rate-limited and failed
        requests; ``0`` disables retries. Ignored when ``session`` is given.
    :param session: A ``requests.Session`` to send requests with, in place of
        the one the client creates.
    :raises ValueError: If ``region`` is not a supported region code.
    :raises ImportError: If ``fast_json`` is set and ``orjson`` is missing.
    """

    def __init__(
        self,
        api_key: str,
        region: str = API.Region.code,
        timeout: int = API.timeout,
        *,
        fast_json: bool = False,
        max_retries: int = 3,
        session: requests.Session | None = None,
    ) -> None:
        # Map the region code to its URL before initialising the core client,
        # so `self.region` is a URL for direct `api_*` calls too. A missing
        # region raises rather than defaulting to a datacenter.
        region = datacenter.map_region(region)

        super().__init__(
            api_key,
            region,
            timeout,
            session=session,
            max_retries=max_retries,
            fast_json=fast_json,
        )

    def _group(self, group: type[_Group]) -> _Group:
        """Builds an endpoint group that shares this client's settings and
        session (connection pool and retry policy)."""

        return group(
            self.api_key,
            self.region,
            self.timeout,
            session=self.session,
            fast_json=self.fast_json,
        )

    # Endpoint groups follow the Braze model and documentation. Each is built
    # on first use and then reused.

    @cached_property
    def documentation(self) -> Documentation:
        return Documentation()

    # Export group.
    @cached_property
    def export(self) -> Export:
        return self._group(Export)

    @cached_property
    def export_campaigns(self) -> Campaigns:
        return self._group(Campaigns)

    @cached_property
    def export_canvas(self) -> Canvas:
        return self._group(Canvas)

    @cached_property
    def export_custom_events(self) -> CustomEvents:
        return self._group(CustomEvents)

    @cached_property
    def export_kpis(self) -> KPIs:
        return self._group(KPIs)

    @cached_property
    def export_purchases(self) -> Purchases:
        return self._group(Purchases)

    @cached_property
    def export_segments(self) -> Segments:
        return self._group(Segments)

    @cached_property
    def export_sessions(self) -> Sessions:
        return self._group(Sessions)

    @cached_property
    def export_users(self) -> Users:
        return self._group(Users)

    # Email Lists & Addresses group.
    @cached_property
    def email(self) -> Email:
        return self._group(Email)

    # Messages group.
    @cached_property
    def schedule(self) -> Schedule:
        return self._group(Schedule)

    @cached_property
    def send(self) -> Send:
        return self._group(Send)

    # Subscription Groups group.
    @cached_property
    def subscription(self) -> SubscriptionGroups:
        return self._group(SubscriptionGroups)

    # Template group.
    @cached_property
    def template(self) -> Templates:
        return self._group(Templates)

    # User Data group.
    @cached_property
    def user(self) -> UserData:
        return self._group(UserData)
