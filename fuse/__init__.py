"""Fuse is an SDK for the Braze REST-based API.

It provides a simple and intuitive way to interact with the Braze API.

The SDK is built on top of the requests library and supports Python 3.11+.
"""

__version__ = "0.8.4"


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
    def __init__(
        self, api_key: str, region: str = "EU-02", timeout: int = 30, **kwargs
    ) -> None:
        # Map the region code to its URL before initialising the core client,
        # so `self.region` is a URL for direct `api_*` calls too.
        region = datacenter.map_region(region) if region else datacenter.EU02

        super().__init__(api_key, region, timeout, **kwargs)

        if kwargs.get("fast_json") and kwargs.get("fast_json") is True:
            try:
                import orjson  # noqa: F401 (availability check)
            except ImportError as e:
                raise ImportError(
                    f"{e}, `orjson` library is required to use the Fuse SDK with `fast_json` serialization, "
                    "please install with `pip install orjson`"
                )

        # Share one session (connection pool and retry policy) across groups.
        kwargs.pop("max_retries", None)
        kwargs["session"] = self.session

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
