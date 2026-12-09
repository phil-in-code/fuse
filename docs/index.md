# Fuse

```{image} public/assets/fuse-banner.svg
:alt: Fuse: the FUSE title in chrome lettering beside a green snake in welding goggles fusing a pipe, on a retro neon background
:width: 100%
```

Fuse is a Python SDK for the [Braze REST API](https://www.braze.com/docs/api/basics). It gives
applications, data pipelines and scheduled jobs typed, documented access to Braze's endpoints,
grouped the same way as the Braze documentation.

```python
from fuse import BrazeClient

braze = BrazeClient("YOUR_REST_API_KEY", region="US-01")

res = braze.user.track(
    external_id="user-123",
    attributes={"plan": "premium"},
)
if not res.is_ok():
    print(res.status(), res.error_message())
```

- **Follows the Braze docs.** Endpoint groups and method names mirror the
  [Braze API reference](https://www.braze.com/docs/api/endpoints).
- **Catches mistakes before they reach Braze.** Requests are checked against Braze's documented
  rules and raise a clear exception before anything is sent.
- **Safe by default.** One pooled HTTP session with timeouts and retries; a `POST` that fails with
  a server error isn't retried, so a message is never sent twice.
- **Light.** One required dependency, `requests`, with optional `orjson` for faster JSON.

Start with [Getting started](getting-started.md), then the [User guide](guide.md). The
[API reference](api/client.rst) documents every class and method, generated from the docstrings.

```{toctree}
:maxdepth: 2
:caption: Guide
:hidden:

getting-started
guide
```

```{toctree}
:maxdepth: 2
:caption: API reference
:hidden:

api/client
api/endpoints
api/responses
api/exceptions
api/utilities
```

```{toctree}
:maxdepth: 1
:caption: Project
:hidden:

changelog
GitHub repository <https://github.com/phil-in-code/fuse>
```
