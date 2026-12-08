"""Fuse is an SDK for the Braze REST-based API.

It provides a simple and intuitive way to interact with the Braze API.

The SDK is built on top of the requests library and supports Python 3.11+.
"""

from __future__ import annotations

__version__ = "0.8.4"


import requests

# Import Core API client.
from fuse.settings import Region

from . import utils  # noqa: F401 (keeps fuse.utils available)
from .core.client import ClientCore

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

# Manage datacenter allocation.
datacenter = Region()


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
        region: str = "EU-02",
        timeout: int = 30,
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

        # Share the client's settings and one session (connection pool and
        # retry policy) across groups.
        kwargs = {"session": self.session, "fast_json": fast_json}

        self.documentation = Documentation()
        # Endpoints are grouped according to Braze model and documentation.
        # Export group.
        self.export = Export(api_key, region, timeout, **kwargs)
        self.export_campaigns = Campaigns(api_key, region, timeout, **kwargs)
        self.export_canvas = Canvas(api_key, region, timeout, **kwargs)
        self.export_custom_events = CustomEvents(
            api_key, region, timeout, **kwargs
        )
        self.export_kpis = KPIs(api_key, region, timeout, **kwargs)
        self.export_purchases = Purchases(api_key, region, timeout, **kwargs)
        self.export_segments = Segments(api_key, region, timeout, **kwargs)
        self.export_sessions = Sessions(api_key, region, timeout, **kwargs)
        self.export_users = Users(api_key, region, timeout, **kwargs)
        # Email Lists & Addresses group.
        self.email = Email(api_key, region, timeout, **kwargs)
        # Messages group.
        self.schedule = Schedule(api_key, region, timeout, **kwargs)
        self.send = Send(api_key, region, timeout, **kwargs)
        # Subscription Groups group.
        self.subscription = SubscriptionGroups(
            api_key, region, timeout, **kwargs
        )
        # Template group.
        self.template = Templates(api_key, region, timeout, **kwargs)
        # User Data group.
        self.user = UserData(api_key, region, timeout, **kwargs)
