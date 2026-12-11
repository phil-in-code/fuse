# CLAUDE.md

Fuse (`braze-fuse`) is a Python SDK for the Braze REST API. Read `README.md` for what it does and
how it's used, and `CONTRIBUTING.md` for the contributor workflow; this file covers how to work on
it. Topic rules live in `.claude/rules/`.

## Commands

Use `just` (it creates `.venv` and installs what each recipe needs):

```sh
just prepare         # format, lint, typecheck, and test with the coverage minimum; run before every commit
just test            # pytest; arguments pass through, e.g. just test -k track
just test-one NAME   # one test by name
just coverage        # tests + branch coverage report (fails below 90%)
just lint            # ruff check fuse tests tools examples
just format          # ruff format fuse tests tools examples
just test-all        # tox: Python 3.11, 3.12 and 3.13
just typecheck       # pyright on fuse, tests, tools, examples and docs (settings in pyproject.toml)
just docs            # Sphinx HTML docs into docs/_build/html; warnings are errors
```

Without `just`: `ruff check fuse tests tools examples docs`,
`ruff format fuse tests tools examples docs`, `pyright`, `pytest`,
`coverage run -m pytest && coverage report`, `sphinx-build -W docs docs/_build/html`.

CI (`.github/workflows/ci.yml`) runs Ruff and Pyright on `fuse`, `tests`, `tools`, `examples` and
`docs`, builds the docs with warnings as errors, and runs the tests under coverage on 3.11-3.13, failing below 90% branch coverage (`fail_under` in
`pyproject.toml`). Tagging `v*` runs `.github/workflows/release.yml`, which publishes to PyPI (TestPyPI for a
pre-release tag) and creates the GitHub release.

## Layout

| Path | What's there |
| --- | --- |
| `fuse/__init__.py` | `BrazeClient`: maps the region code to a URL and exposes each endpoint group as a `cached_property` |
| `fuse/core/client.py` | `ClientCore`: `api_get/post/put/patch/delete`, headers, JSON (`json` or `orjson` with `fast_json`) |
| `fuse/core/http_client.py` | `_http_request`, `create_session` and the retry policy |
| `fuse/core/handlers/response.py` | `BrazeResponse`, returned by every method |
| `fuse/core/model.py`, `fuse/settings.py` | Defaults (timeout, region, headers) and region code to URL mapping |
| `fuse/endpoints/*.py` | One module per Braze endpoint group; each class subclasses `ClientCore` |
| `fuse/endpoints/handlers/` | `exceptions.py` (all subclass `FuseError`) and `validation.py` helpers |
| `fuse/endpoints/models/common.py` | `RequestFields` (wire field names) and `Prioritization` |
| `fuse/utils/` | `message.recipient()` and `moment` ISO 8601 helpers |
| `tests/unit/` | Unit tests; `conftest.py` has the `client` and `sent` fixtures |
| `examples/` | Runnable scripts using `BRAZE_API_KEY` and `BRAZE_REGION` |
| `docs/` | Sphinx site: `conf.py`, Markdown pages (MyST), `api/*.rst` autodoc pages; `public/` is served as `_static/` |
| `tools/release.py` | Release helper behind `just bump`, `just release-check`, `just tag` |
| `VERSION`, `CHANGELOG.md` | The release version (SemVer) and the Keep a Changelog history |

## How a request flows

`braze.user.track(...)` validates its arguments and raises a `FuseError` subclass before anything
is sent, builds a payload from `RequestFields` names, and calls `self.api_post(path, data)`.
`ClientCore` adds the bearer token and JSON headers and sends through the client's shared
`requests.Session`. The result is wrapped in a `BrazeResponse`; an HTTP error from Braze does not
raise, only transport failures do (`BrazeClientError`).

Retries (`_BrazeRetry`): idempotent methods retry on 429 and 5xx; `POST` retries only on 429,
because a 5xx may follow a partial write such as a message already sent. Don't widen this.

## Versions and releases

`VERSION` is the single source of the version; `fuse.__version__` mirrors it and a test checks they
match. User-facing changes get an entry under `## [Unreleased]` in `CHANGELOG.md` in the same PR.
Never edit `VERSION`, `__version__` or add a version heading by hand, and never create or push tags:
releasing (`just bump`, then `just tag`) is the maintainer's call. See "Releasing" in
`CONTRIBUTING.md`.

## Constraints

- Python 3.11+ (`requires-python = ">=3.11"`); Ruff with line length 79 and the `UP` rules.
- One runtime dependency, `requests`. `orjson` is optional (`[json]` extra). Don't add
  dependencies without asking.
- The package is published to PyPI only by `release.yml`, through Trusted Publishing. Never
  upload it by hand (`twine upload` is denied in `.claude/settings.json`) or add PyPI API tokens.
- Braze's documentation is the source of truth for paths, field names and limits. Check the
  endpoint's page before changing a payload, and link it in the docstring.
