<p align="center">
  <img src="https://raw.githubusercontent.com/phil-in-code/fuse/main/docs/public/assets/fuse-banner.svg" width="100%"
       alt="Fuse: the FUSE title in chrome lettering beside a green snake in welding goggles fusing a pipe, on a retro neon background">
</p>

| Category | Badges |
| --- | --- |
| **Build** | [![CI](https://github.com/phil-in-code/fuse/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/phil-in-code/fuse/actions/workflows/ci.yml) |
| **Package** | [![PyPI](https://img.shields.io/pypi/v/braze-fuse?logo=pypi&logoColor=white)](https://pypi.org/project/braze-fuse/) |
| **Stack** | [![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![requests](https://img.shields.io/badge/requests-2.32+-2C2C2C?logo=python&logoColor=white)](https://requests.readthedocs.io/) [![Braze](https://img.shields.io/badge/Braze-REST_API-212124)](https://www.braze.com/docs/api/basics) |
| **Code quality** | [![Ruff](https://img.shields.io/badge/Ruff-linter_and_formatter-D7FF64?logo=ruff&logoColor=white)](https://docs.astral.sh/ruff/) [![Typed](https://img.shields.io/badge/typing-PEP_561-3776AB?logo=python&logoColor=white)](https://peps.python.org/pep-0561/) [![Pyright](https://img.shields.io/badge/types-Pyright-3776AB)](https://github.com/microsoft/pyright) |
| **Testing** | [![pytest](https://img.shields.io/badge/pytest-8.x-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/) [![Coverage](https://img.shields.io/badge/coverage-%E2%89%A590%25-brightgreen)](https://github.com/phil-in-code/fuse/actions/workflows/ci.yml) |
| **Tooling** | [![just](https://img.shields.io/badge/just-command_runner-2C2C2C?logo=just&logoColor=white)](https://github.com/casey/just) |
| **License** | [![MIT](https://img.shields.io/badge/License-MIT-green)](https://github.com/phil-in-code/fuse/blob/main/LICENSE) |

Fuse is a Python SDK for the [Braze REST API](https://www.braze.com/docs/api/basics). It gives
applications, data pipelines and scheduled jobs typed, documented access to Braze's endpoints,
grouped the same way as the Braze documentation.

The [documentation](https://braze-fuse.readthedocs.io/) has a getting-started guide and the full
API reference.

## Goals

- **Follow the Braze docs.** Endpoint groups and method names mirror the
  [Braze API reference](https://www.braze.com/docs/api/endpoints), and docstrings link back to it.
- **Catch mistakes before they reach Braze.** Requests are checked against Braze's documented
  rules (required identifiers, object limits, field formats) and raise a clear exception before
  anything is sent, so a bad request doesn't cost an API call or data points.
- **Be safe by default.** Requests use one pooled HTTP session with timeouts and retries.
  Rate-limited requests are retried, but a `POST` that fails with a server error is not, to avoid
  sending a message twice.
- **Stay light.** One required dependency (`requests`), with optional `orjson` for faster JSON.

## Installation

Install from [PyPI](https://pypi.org/project/braze-fuse/):

```sh
pip install braze-fuse
```

With the optional [`orjson`](https://github.com/ijl/orjson) JSON backend:

```sh
pip install "braze-fuse[json]"
```

To pin a release, give its version, such as `braze-fuse==X.Y.Z`. The
[changelog](https://github.com/phil-in-code/fuse/blob/main/CHANGELOG.md) lists each version's changes.

To try unreleased changes, install from GitHub:

```sh
pip install "braze-fuse @ git+https://github.com/phil-in-code/fuse.git"
```

Or from a clone of this repository:

```sh
python -m pip install .
```

### Requirements

Python **3.11+**. CI tests Python 3.11, 3.12 and 3.13.

### Versioning

Fuse follows [Semantic Versioning](https://semver.org/). While the major version is 0, a minor
release may include breaking changes; [CHANGELOG.md](https://github.com/phil-in-code/fuse/blob/main/CHANGELOG.md) marks them **Breaking**.
Releases are tagged `v<version>` and published to PyPI and as GitHub releases.

## Usage

Create a client with a [REST API key](https://www.braze.com/docs/api/basics#rest-api-key) and the
code of the [Braze instance](https://www.braze.com/docs/api/basics#endpoints) your workspace is on:

```python
from fuse import BrazeClient

braze = BrazeClient("YOUR_REST_API_KEY", region="US-01")

res = braze.export_campaigns.list()

if res.is_ok():
    print(res.body())
else:
    print(res.status(), res.error_message())
```

### Client options

| Argument | Default | Description |
| --- | --- | --- |
| `api_key` | (required) | A Braze REST API key with permission for the endpoints you call. |
| `region` | `"EU-02"` | Instance code, case-insensitive: `US-01` to `US-06`, `US-08`, `US-10`, `EU-01`, `EU-02`, `AU-01` or `ID-01`. An unknown or empty code raises `ValueError`, so requests can't go to the wrong datacenter. |
| `timeout` | `30` | Connection timeout in seconds; the read timeout is double this. |
| `fast_json` | `False` | Use `orjson` to serialize requests and parse responses. Raises `ImportError` at once if `orjson` isn't installed. |
| `max_retries` | `3` | Retries for rate-limited (429) and, except for `POST`, server-error (5xx) responses, with exponential backoff that honours `Retry-After`. `0` disables retries. |
| `session` | `None` | Your own `requests.Session`, used in place of the one the client creates. |

The options after `timeout` are keyword-only, and an unknown option raises `TypeError`.

### Endpoint groups

Each group is an attribute of the client, created the first time it's used. All groups share the
client's settings and HTTP session.

| Attribute | Braze endpoint group | Methods |
| --- | --- | --- |
| `user` | [User data](https://www.braze.com/docs/api/endpoints/user_data) | `track`, `track_batch`, `track_bulk`, `track_email_alias`, `identify`, `merge_email`, `delete` |
| `send` | [Send messages](https://www.braze.com/docs/api/endpoints/messaging/send_messages) | `campaign`, `canvas_message`, `create_id` |
| `schedule` | [Schedule messages](https://www.braze.com/docs/api/endpoints/messaging/schedule_messages) | `list_upcoming_campaigns` |
| `email` | [Email lists and addresses](https://www.braze.com/docs/api/endpoints/email) | `blocklist_email`, `change_subscription_status`, `list_hard_bounces`, `list_unsubscribed`, `remove_hard_bounce`, `remove_spam`; deprecated: `list_subscription_state`, `delete_subscription_state` |
| `subscription` | [Subscription groups](https://www.braze.com/docs/api/endpoints/subscription_groups) | `list_groups`, `status` |
| `template` | [Templates](https://www.braze.com/docs/api/endpoints/templates): email templates and Content Blocks | `list`, `information`, `create`, `update`, `list_content_blocks`, `content_block_information`, `create_content_block`, `update_content_block` |
| `export_campaigns` | [Export: campaigns](https://www.braze.com/docs/api/endpoints/export/campaigns) | `list`, `details`, `analytics`, `send` |
| `export_canvas` | [Export: Canvas](https://www.braze.com/docs/api/endpoints/export/canvas) | `list`, `details`, `export` |
| `export_custom_events` | [Export: custom events](https://www.braze.com/docs/api/endpoints/export/custom_events) | `list`, `analytics` |
| `export_kpis` | [Export: KPIs](https://www.braze.com/docs/api/endpoints/export/kpi) | `daily_actives`, `daily_users`, `monthly_actives`, `app_uninstalls` |
| `export_purchases` | [Export: purchases](https://www.braze.com/docs/api/endpoints/export/purchases) | `list_products`, `quantity`, `revenue` |
| `export_segments` | [Export: segments](https://www.braze.com/docs/api/endpoints/export/segments) | `list`, `details`, `analytics` |
| `export_sessions` | [Export: sessions](https://www.braze.com/docs/api/endpoints/export/sessions) | `app` |
| `export_users` | [Export: users](https://www.braze.com/docs/api/endpoints/export/user_data) | `profile`, `segment`, `export_control_group` |
| `documentation` | (prints Braze docs links) | One method per group, such as `export_users()`, and `all()` |

For an endpoint without a method, call it directly with `api_get`, `api_post`, `api_put`,
`api_patch` or `api_delete`; these return the same response object:

```python
res = braze.api_get("catalogs")
```

### Tracking users

`track` updates one user: their attributes, any number of events and purchases, and subscription
groups. Identify the user with one of `external_id`, `user_alias` or `braze_id`, or with `email` or
`phone` alone:

```python
res = braze.user.track(
    external_id="user-123",
    attributes={"first_name": "Ada", "plan": "premium"},
    events=[{"name": "signed_up", "time": "2026-01-01T09:00:00Z"}],
    purchases=[
        {
            "product_id": "annual",
            "currency": "GBP",
            "price": 49.0,
            "time": "2026-01-01T09:00:00Z",
        }
    ],
)
```

For several users, `track_batch` sends objects that each carry their own identifier, up to Braze's
limit of 75 per request (`max_objects=225` on legacy contracts). For large backfills,
`track_bulk` uses Braze's [`/users/track/bulk`](https://www.braze.com/docs/api/endpoints/user_data/post_user_track_bulk)
endpoint (limited beta), which takes up to 1,000 objects per request.

> [!IMPORTANT]
> Braze responds `201` even when it rejects some objects in a track request. Check
> `res.partial_errors()` as well as `res.is_ok()`.

> [!WARNING]
> Braze counts a [data point](https://www.braze.com/docs/user_guide/data/data_points) for each
> attribute it processes, which affects billing.

### Sending messages

`fuse.utils.message.recipient` builds a recipient object for the send endpoints:

```python
from fuse.utils.message import recipient

res = braze.send.campaign(
    campaign_id="YOUR_CAMPAIGN_ID",
    recipients=[
        recipient(
            external_id="user-123",
            trigger_properties={"offer": "spring"},
        )
    ],
)
```

### Exporting data

```python
# Profiles for specific users.
res = braze.export_users.profile(
    external_ids=["user-123"],
    fields_to_export=["first_name", "email"],
)

# Daily active users for the last 7 days.
res = braze.export_kpis.daily_actives(days=7)
```

### Working with responses

Every method returns a `BrazeResponse`:

| Method | Returns |
| --- | --- |
| `is_ok()` | `True` for a 2xx status with a JSON body. |
| `body()` | The parsed JSON body (`body(as_json=False)` for raw bytes). |
| `status_code()` / `status()` | The HTTP status code, or code and reason, such as `"201 Created"`. |
| `partial_errors()` | Objects Braze rejected in a successful response, or `[]`. |
| `error()` / `error_message()` | A `BrazeResponseError` with `code` and `message`, or `False` on success; the error message as text. |
| `rate_limit()`, `rate_limit_remaining()`, `rate_limit_reset()` | Values of Braze's rate-limit headers. |
| `return_headers()` | The response headers. |
| `native_response()` | The underlying `requests.Response`. |

### Handling errors

Fuse raises an exception **before sending** when a request breaks a documented rule, such as a
missing identifier or too many objects. A request that Braze rejects does not raise: check
`res.is_ok()` and `res.error()`.

Every exception Fuse raises is a subclass of `fuse.core.errors.FuseError`:

| Exception | Raised when |
| --- | --- |
| `BrazeClientError` | The HTTP request fails, for example a connection error or timeout. The original error is kept as `__cause__`. |
| `MissingIdentifierError` | A user identifier is missing or incomplete, such as an alias name without a label. |
| `MissingFieldError` | A required field is missing. |
| `UnsupportedValueError` | A value isn't one Braze accepts (also a `ValueError`). |
| `OutOfBoundsError` | A number is outside its allowed range (also a `ValueError`). |
| `UserRequestError`, `EmailRequestError`, `MessageRequestError`, `TemplateRequestError` | A request to that endpoint group is invalid. |
| `CampaignExportError`, `CanvasExportError`, `SegmentExportError`, `UserExportError` | An export request is invalid. |

The endpoint exceptions live in `fuse.endpoints.handlers.exceptions`.

```python
from fuse.core.errors import FuseError

try:
    res = braze.user.track(events=[{"name": "signed_up", "time": "2026-01-01"}])
except FuseError as e:
    print(f"Invalid request: {e}")
```

### Utilities

`fuse.utils.moment` formats dates and timestamps as ISO 8601, as Braze expects:

```python
from fuse.utils.moment import (
    iso8601_date,
    iso8601_timestamp,
    iso8601_timestamp_days_ago,
    iso8601_timestamp_from_epoch,
)

iso8601_timestamp()                        # now
iso8601_date("20260622")                   # from YYYYMMDD
iso8601_timestamp_days_ago(7)              # 7 days ago
iso8601_timestamp_from_epoch(1687441037)   # from a Unix timestamp
```

### Braze documentation

The `documentation` group prints each endpoint in a group: the Fuse call, the Braze HTTP method
and path, a description and a link to the official Braze docs. `all()` prints every group:

```python
braze.documentation.export_users()
braze.documentation.all()
```

More examples are in [`examples/`](https://github.com/phil-in-code/fuse/tree/main/examples).

## Development

Tasks run through [`just`](https://github.com/casey/just), which creates `.venv` and installs what
each recipe needs:

```sh
just            # list recipes
just prepare    # format, lint, typecheck, and test with the coverage minimum, as CI does
just test       # run the unit tests (arguments go to pytest)
just coverage   # run the tests and report branch coverage
just test-all   # run the tests on Python 3.11-3.13 with tox
just lint       # ruff check
just typecheck  # pyright type checks
just format     # ruff format
just build      # build the package and check it with twine
just docs       # build the Sphinx documentation into docs/_build/html
```

CI runs on every push to `main` and every pull request: Ruff lint and format checks, Pyright type
checks, a Sphinx documentation build, and the test suite on Python 3.11, 3.12 and 3.13. Each test job adds a branch coverage table to its summary and
fails if coverage drops below 90% (`fail_under` in `pyproject.toml`).

### Writing tests

Unit tests live in `tests/unit` and never call Braze. For an endpoint method, use the `client` and
`sent` fixtures from `tests/unit/conftest.py`: `sent` records each request instead of sending it,
with the JSON body decoded, so a test can check the path, HTTP method and payload:

```python
def test_create_id(client, sent):
    client.send.create_id("c1")

    (req,) = sent
    assert (req.endpoint, req.method, req.data) == (
        "sends/id/create",
        "POST",
        {"campaign_id": "c1"},
    )
```

See [CONTRIBUTING.md](https://github.com/phil-in-code/fuse/blob/main/CONTRIBUTING.md) for how to propose changes and what a pull request needs,
and [SECURITY.md](https://github.com/phil-in-code/fuse/blob/main/SECURITY.md) to report a vulnerability.

## License

[MIT](https://github.com/phil-in-code/fuse/blob/main/LICENSE)
