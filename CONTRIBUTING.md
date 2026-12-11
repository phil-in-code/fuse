# Contributing to Fuse

Thanks for helping improve Fuse. This guide covers what to change, how to set up, and what a pull
request needs. It's short because the SDK is small; please read it before opening a PR.

## Where does my contribution go?

| You want to... | Do this |
| --- | --- |
| Fix a bug | Open a PR with a reproduction and a test that fails without the fix. |
| Fix a payload, path or limit that doesn't match Braze's docs | Open a PR that links the Braze docs page you checked. |
| Add a method for a Braze endpoint | Open a PR; for a whole new endpoint group, open an issue first. |
| Change existing behaviour or a public signature | Open an issue first. Callers depend on the current API. |
| Add a dependency | Open an issue first (see [Dependencies](#dependencies)). |
| Ask a question or report a problem | Open an [issue](https://github.com/phil-in-code/fuse/issues). |
| Report a security problem | Don't open an issue. Follow [SECURITY.md](SECURITY.md). |

## Guiding principles

- **Braze's documentation is the source of truth.** Paths, field names and limits come from the
  [Braze API reference](https://www.braze.com/docs/api/endpoints), not from memory. Braze changes
  limits; check the page each time.
- **Catch mistakes before they reach Braze.** A request that breaks a documented rule should raise
  a `FuseError` before anything is sent.
- **Be safe by default.** Don't widen the retry policy: a `POST` is retried only on 429, so a
  message is never sent twice.
- **Stay light.** The only runtime dependency is `requests` (plus `urllib3`, which `requests`
  already installs).

## Bug fixes

1. Describe how to reproduce the bug: the call you made, what you expected and what happened.
2. Add a test that fails before your fix and passes after it. If a test isn't possible, say why in
   the PR and explain how you checked the fix.

## New endpoint methods

Each Braze endpoint group is a module in `fuse/endpoints/` and an attribute of `BrazeClient`. A new
method or group needs:

- [ ] A docstring with a link to the endpoint's Braze docs page, its limits and the errors it raises.
- [ ] Field names from `RequestFields` in `fuse/endpoints/models/common.py`; add any new field there.
- [ ] Validation of documented rules (identifiers, counts, ranges, allowed values) that raises a
      `FuseError` subclass, with limits as named module constants (e.g. `MAX_TRACK_OBJECTS = 75`).
- [ ] Requests sent through `self.api_get`, `api_post`, `api_put`, `api_patch` or `api_delete`, so
      they use the shared session and retry policy.
- [ ] For a new group: a `cached_property` on `BrazeClient` built with `self._group(...)`, a row in
      the README's endpoint table and a section in `fuse/endpoints/documentation.py`.
- [ ] Tests for the payload and every validation rule (see [Tests](#tests)).
- [ ] README, `docs/` and `examples/` updated if the change affects them. The API reference is
      generated from docstrings, so check `just docs` builds without warnings.

## Dependencies

Fuse depends only on `requests` and `urllib3` (pinned for the retry policy; `requests` installs it
anyway). `orjson` is an optional extra. A PR that adds a runtime dependency needs an issue first explaining why the standard
library or `requests` isn't enough. Development tools go in `requirements-dev.txt`.

## Development setup

You need Python 3.11+ and, ideally, [`just`](https://github.com/casey/just).

```sh
git clone https://github.com/phil-in-code/fuse.git
cd fuse
just prepare   # creates .venv, then formats, lints, type-checks and tests
```

`just` creates `.venv` and installs what each recipe needs. Run `just` to list the recipes; the
ones you'll use most are:

| Recipe | What it does |
| --- | --- |
| `just prepare` | Everything CI checks: format, lint, typecheck, and tests with the coverage minimum |
| `just test` | `pytest`; arguments pass through, e.g. `just test -k track` |
| `just coverage` | Tests with a branch coverage report; fails below 90% |
| `just typecheck` | `pyright` with the settings in `pyproject.toml` |
| `just lint-fix` | Ruff fixes it can apply automatically |
| `just test-all` | The tests on Python 3.11, 3.12 and 3.13 with tox |
| `just docs` | The Sphinx documentation in `docs/_build/html`; warnings fail the build |

Without `just`:

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[json]" -r requirements-dev.txt
ruff format fuse tests tools examples docs && ruff check fuse tests tools examples docs && pyright
coverage run -m pytest && coverage report
```

## Pull request workflow

1. Branch from an up-to-date `main`, named `<type>/<topic>`, for example `fix/track-alias` or
   `feat/catalogs`.
2. Keep each PR to one change. Unrelated fixes go in separate PRs.
3. Add or update tests, and update the README, docstrings and `examples/` where they're affected.
4. For a change users would notice, add an entry under `## [Unreleased]` in
   [CHANGELOG.md](CHANGELOG.md), in the right section (`Added`, `Changed`, `Deprecated`,
   `Removed`, `Fixed` or `Security`). Mark breaking changes **Breaking**. Tests, CI and
   internal refactors don't need an entry.
5. Run `just prepare` and fix anything it reports.
6. Open the PR against `main` with:
   - **Summary**: what changed and why, with links to the Braze docs you relied on.
   - **Test plan**: the commands you ran and their results, and anything you couldn't test.
7. CI must pass: Ruff, Pyright, and the tests on Python 3.11-3.13 with at least 90% branch
   coverage.

Don't change `VERSION` or `__version__`, or add a version heading to the changelog; that happens
when releasing.

**Commit messages** follow [Conventional Commits](https://www.conventionalcommits.org/), with an
optional scope: `feat(user_data): ...`, `fix: ...`, `test: ...`, `docs: ...`, `chore: ...`. The
body explains what changed and why.

## Releasing

Maintainers only. Fuse uses [Semantic Versioning](https://semver.org/): while the major version is
0, a minor release may break the API and a patch release doesn't. `VERSION` holds the version;
`fuse.__version__` mirrors it, and releases are tagged `v<version>`.

1. On an up-to-date `main`, check `## [Unreleased]` in `CHANGELOG.md` is complete.
2. On a `chore/release-X.Y.Z` branch, run `just bump minor` (or `major` or `patch`). It updates
   `VERSION` and `fuse.__version__`, and moves the Unreleased entries under a dated `## [X.Y.Z]`
   heading with a compare link.
3. Review the diff, then commit and merge it as `chore: release X.Y.Z`.
4. On the updated `main`, run `just tag`, which checks the files agree and creates an annotated
   tag, then push it: `git push origin vX.Y.Z`.

Pushing the tag runs the [Release workflow](.github/workflows/release.yml). It checks the tag
matches `VERSION` and the changelog and is on `main`, runs the tests, builds the package,
publishes it to [PyPI](https://pypi.org/project/braze-fuse/), and then publishes a GitHub release
with the changelog entry as its notes and the built files attached.

Uploads to PyPI are permanent: a version number can never be used again, even after deleting it.
Never upload by hand with `twine`; only the Release workflow publishes.

### Trial releases on TestPyPI

To try a release before it goes to PyPI, release a pre-release version first:

1. Run `just bump X.Y.Z-rc.1`, then commit, merge and tag it as above. A pre-release updates
   `VERSION` and `fuse.__version__` but leaves the changelog alone: its notes are the Unreleased
   entries.
2. The tag publishes to [TestPyPI](https://test.pypi.org/project/braze-fuse/) instead of PyPI,
   and the GitHub release is marked as a pre-release. Python writes the version as `X.Y.Zrc1`.
3. Check the project page renders the README, then install it in a fresh virtualenv:

   ```sh
   pip install --index-url https://test.pypi.org/simple/ \
       --extra-index-url https://pypi.org/simple/ "braze-fuse==X.Y.Zrc1"
   python -c "import fuse; print(fuse.__version__)"
   ```

4. If something is wrong, fix it and release `X.Y.Z-rc.2`. When it's right, run `just bump patch`,
   which releases `X.Y.Z` itself with the Unreleased entries, and continue from step 3 above.

### One-time setup

The Release workflow publishes with
[Trusted Publishing](https://docs.pypi.org/trusted-publishers/), so there are no API tokens to
store or rotate. It needs:

- **On PyPI and on TestPyPI:** a trusted publisher for the project `braze-fuse`, with owner
  `phil-in-code`, repository `fuse`, workflow `release.yml`, and environment `pypi` on PyPI or
  `testpypi` on TestPyPI. Before the first upload, add it as a
  [pending publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
  under your account's Publishing settings.
- **On GitHub:** environments named `pypi` and `testpypi` (Settings, then Environments). Limit
  them to `v*` tags, and add yourself as a required reviewer on `pypi` to approve each upload.

## Coding standards

- Python 3.11 syntax: `X | None`, `list[str]`, `StrEnum`, `datetime.UTC`. Ruff's `UP` rules enforce
  this.
- Ruff for linting and formatting, line length 79.
- Pyright in standard mode must pass. Annotate payloads as `dict[str, Any]`. Fix type errors
  rather than silencing them; an unavoidable `# pyright: ignore[<rule>]` needs a comment saying why.
- Docstrings use reStructuredText fields (`:param:`, `:return:`, `:raises:`).
- Comments explain why: a Braze quirk, the source of a limit, a deliberate omission.
- Exceptions come from `fuse.endpoints.handlers.exceptions` and subclass `FuseError`.
- Use timezone-aware datetimes (`datetime.now(UTC)`).

## Tests

Unit tests live in `tests/unit/`, mirroring the package, and never call Braze or the network. For
an endpoint method, use the `client` and `sent` fixtures from `tests/unit/conftest.py`: `sent`
records each request, with its JSON body decoded, instead of sending it.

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

- Write field names as strings in assertions, not `RequestFields` constants, so a test catches a
  renamed field.
- For a validation rule, check the exception type and message (`pytest.raises(..., match=...)`) and
  that nothing was sent (`assert sent == []`).
- Use `pytest.mark.parametrize` rather than near-duplicate tests.
- Tests that need `orjson` start with `pytest.importorskip("orjson")`.

## Trying changes against Braze

Unit tests are the requirement, but it's worth checking a change against a real workspace. The
scripts in `examples/` read `BRAZE_API_KEY` and `BRAZE_REGION` from the environment:

```sh
export BRAZE_API_KEY=... BRAZE_REGION=US-01
python examples/quickstart.py
```

Use a test workspace and test users. Never commit API keys, real user IDs, email addresses or
other customer data, in code, tests, examples or PR descriptions.

## License

By contributing, you agree that your contributions are licensed under the project's
[MIT License](LICENSE).
