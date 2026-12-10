# Getting started

## Installation

Fuse needs Python 3.11 or later. It isn't on PyPI; install it from GitHub, pinned to a
[release](https://github.com/phil-in-code/fuse/releases) tag. These docs are for version
{{ release }}:

```sh
pip install "braze-fuse @ git+https://github.com/phil-in-code/fuse.git@vX.Y.Z"
```

Add the `json` extra for the optional [orjson](https://github.com/ijl/orjson) backend:

```sh
pip install "braze-fuse[json] @ git+https://github.com/phil-in-code/fuse.git@vX.Y.Z"
```

## Create a client

You need a [REST API key](https://www.braze.com/docs/api/basics#rest-api-key) with permission for
the endpoints you call, and the code of the
[Braze instance](https://www.braze.com/docs/api/basics#endpoints) your workspace is on:

```python
import os

from fuse import BrazeClient

braze = BrazeClient(os.environ["BRAZE_API_KEY"], region="US-01")
```

| Argument | Default | Description |
| --- | --- | --- |
| `api_key` | (required) | A Braze REST API key. |
| `region` | `"EU-02"` | Instance code, case-insensitive, such as `US-01` or `EU-02`. An unknown or empty code raises `ValueError`. |
| `timeout` | `30` | Connection timeout in seconds; the read timeout is double this. |
| `fast_json` | `False` | Use `orjson` for request and response JSON. Raises `ImportError` if it isn't installed. |
| `max_retries` | `3` | Retries for rate-limited (429) and, except for `POST`, server-error (5xx) responses. `0` disables retries. |
| `session` | `None` | Your own {class}`requests.Session`, used in place of the one the client creates. |

The options after `timeout` are keyword-only. See {class}`fuse.BrazeClient` for details.

## Call an endpoint

Endpoint groups are attributes of the client, named after the Braze docs:

```python
res = braze.export_campaigns.list()

if res.is_ok():
    for campaign in res.body()["campaigns"]:
        print(campaign["name"])
else:
    print(res.status(), res.error_message())
```

Every method returns a {class}`~fuse.core.handlers.response.BrazeResponse`. A request that Braze
rejects doesn't raise; check {meth}`~fuse.core.handlers.response.BrazeResponse.is_ok`.

The [examples](https://github.com/phil-in-code/fuse/tree/main/examples) in the repository are
runnable scripts for common tasks.
