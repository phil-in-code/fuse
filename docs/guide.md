# User guide

## Endpoint groups

Each group is an attribute of {class}`~fuse.BrazeClient`, created the first time it's used. All
groups share the client's settings and HTTP session.

| Attribute | Braze endpoint group | Reference |
| --- | --- | --- |
| `user` | [User data](https://www.braze.com/docs/api/endpoints/user_data) | {class}`~fuse.endpoints.user_data.UserData` |
| `send` | [Send messages](https://www.braze.com/docs/api/endpoints/messaging/send_messages) | {class}`~fuse.endpoints.messages.Send` |
| `schedule` | [Schedule messages](https://www.braze.com/docs/api/endpoints/messaging/schedule_messages) | {class}`~fuse.endpoints.messages.Schedule` |
| `email` | [Email lists and addresses](https://www.braze.com/docs/api/endpoints/email) | {class}`~fuse.endpoints.email.Email` |
| `subscription` | [Subscription groups](https://www.braze.com/docs/api/endpoints/subscription_groups) | {class}`~fuse.endpoints.subscription_groups.SubscriptionGroups` |
| `template` | [Templates](https://www.braze.com/docs/api/endpoints/templates) | {class}`~fuse.endpoints.templates.Templates` |
| `export_campaigns` | [Export: campaigns](https://www.braze.com/docs/api/endpoints/export/campaigns) | {class}`~fuse.endpoints.export.Campaigns` |
| `export_canvas` | [Export: Canvas](https://www.braze.com/docs/api/endpoints/export/canvas) | {class}`~fuse.endpoints.export.Canvas` |
| `export_custom_events` | [Export: custom events](https://www.braze.com/docs/api/endpoints/export/custom_events) | {class}`~fuse.endpoints.export.CustomEvents` |
| `export_kpis` | [Export: KPIs](https://www.braze.com/docs/api/endpoints/export/kpi) | {class}`~fuse.endpoints.export.KPIs` |
| `export_purchases` | [Export: purchases](https://www.braze.com/docs/api/endpoints/export/purchases) | {class}`~fuse.endpoints.export.Purchases` |
| `export_segments` | [Export: segments](https://www.braze.com/docs/api/endpoints/export/segments) | {class}`~fuse.endpoints.export.Segments` |
| `export_sessions` | [Export: sessions](https://www.braze.com/docs/api/endpoints/export/sessions) | {class}`~fuse.endpoints.export.Sessions` |
| `export_users` | [Export: users](https://www.braze.com/docs/api/endpoints/export/user_data) | {class}`~fuse.endpoints.export.Users` |
| `documentation` | (prints Braze docs links) | {class}`~fuse.endpoints.documentation.Documentation` |

For an endpoint without a method, call it directly with `api_get`, `api_post`, `api_put`,
`api_patch` or `api_delete` (see {class}`~fuse.core.client.ClientCore`):

```python
res = braze.api_get("catalogs")
```

## Tracking users

{meth}`~fuse.endpoints.user_data.UserData.track` updates one user: attributes, any number of events
and purchases, and subscription groups. Identify the user with one of `external_id`, `user_alias`
or `braze_id`, or with `email` or `phone` alone:

```python
res = braze.user.track(
    external_id="user-123",
    attributes={"first_name": "Ada", "plan": "premium"},
    events=[{"name": "signed_up", "time": "2026-01-01T09:00:00Z"}],
)
```

For several users, {meth}`~fuse.endpoints.user_data.UserData.track_batch` sends objects that each
carry their own identifier, up to 75 per request. For backfills,
{meth}`~fuse.endpoints.user_data.UserData.track_bulk` uses Braze's `/users/track/bulk` endpoint
(limited beta), up to 1,000 objects per request.

:::{important}
Braze responds `201` even when it rejects some objects in a track request. Check
{meth}`~fuse.core.handlers.response.BrazeResponse.partial_errors` as well as `is_ok()`.
:::

## Sending messages

{func}`fuse.utils.message.recipient` builds a recipient object for the send endpoints:

```python
from fuse.utils.message import recipient

res = braze.send.campaign(
    campaign_id="YOUR_CAMPAIGN_ID",
    recipients=[
        recipient(
            external_id="user-123", trigger_properties={"offer": "spring"}
        )
    ],
)
```

## Handling errors

Fuse raises an exception **before sending** when a request breaks a documented rule, such as a
missing identifier or too many objects. Every exception is a subclass of
{class}`~fuse.core.errors.FuseError` (see [Exceptions](api/exceptions.rst)). A request that Braze
rejects doesn't raise: check `res.is_ok()` and `res.error()`.

```python
from fuse.core.errors import FuseError

try:
    res = braze.user.track(
        events=[{"name": "signed_up", "time": "2026-01-01"}]
    )
except FuseError as e:
    print(f"Invalid request: {e}")
```

## Retries and sessions

Requests share one pooled {class}`requests.Session`. Rate-limited (429) requests are retried with
exponential backoff that honours `Retry-After`; server errors (5xx) are retried for every method
except `POST`, because a `POST` that failed with a 5xx may already have been processed, such as a
message that was sent. Set `max_retries=0` to turn retries off, or pass your own `session`.
