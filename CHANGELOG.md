# Changelog

All notable changes to Fuse are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). While the major version is
0, a minor release may include breaking changes; they're marked **Breaking** below.

## [Unreleased]

## [0.14.1] - 2026-12-11

### Added

- The documentation is published on [Read the Docs](https://braze-fuse.readthedocs.io/). The
  README and the PyPI project page link to it, and the README shows the latest version on PyPI.

## [0.14.0] - 2026-12-11

### Added

- Fuse is published on [PyPI](https://pypi.org/project/braze-fuse/): `pip install braze-fuse`.

### Changed

- The `json` extra accepts any orjson 3 release from 3.10 on, instead of only 3.10.x, so
  `braze-fuse[json]` installs alongside projects that need a newer orjson.

### Removed

- The unused `formatting` extra, which only installed Ruff. Contributors get Ruff from
  `requirements-dev.txt`.
- The `docs` extra. The documentation tools are now a `docs` dependency group, which `just docs`
  installs; without `just`, run `pip install -e . --group docs` (pip 25.1 or later).

## [0.13.0] - 2026-12-11

### Added

- The `template` group covers every Braze template endpoint:
  - email templates: `create()` and `update()`;
  - Content Blocks: `list_content_blocks()`, `content_block_information()`,
    `create_content_block()` and `update_content_block()`.

  They validate Braze's documented rules before sending: required fields, at least one field
  for an email template update, a body of up to 400 KB, Content Block names of up to 100
  letters, numbers, `_` or `-`, descriptions of up to 250 characters, and a state of `active`
  or `draft`.

### Changed

- `template.list()` raises `OutOfBoundsError` for a `limit` over 1,000, Braze's maximum, instead
  of sending the request.

### Fixed

- Boolean query parameters reach Braze as `true` or `false`. `requests` wrote them as `True`, so
  the `include_variant_breakdown`, `include_step_breakdown` and `include_deleted_step_data` flags
  of `export_canvas.export()`, and `archived` on `export_campaigns.list()` and
  `export_canvas.list()`, were sent as `...=True`, which Braze's boolean parameters may not
  accept.

## [0.12.0] - 2026-12-10

### Deprecated

- `email.list_subscription_state()` and `email.delete_subscription_state()` emit a
  `DeprecationWarning` and will be removed in a future release. Braze no longer documents
  `GET` and `DELETE /users/subscription`: their pages redirect to the subscription groups index.
  Use `subscription.status()` or `subscription.list_groups()` to read a user's subscription
  state, and `email.change_subscription_status()` to set their email subscription state.

## [0.11.0] - 2026-12-10

### Added

- `braze.documentation.all()` prints every endpoint group.
- The `documentation` group covers every endpoint method, adding `send.campaign()`,
  `send.canvas_message()`, `user.track_batch()`, `user.track_bulk()` and `user.identify()`. Each
  entry now shows the Fuse call and the Braze HTTP method and path; a test checks every public
  endpoint method has an entry that matches the path it sends to.

### Fixed

- `documentation` links and descriptions match the current Braze docs: the campaign list entry
  had its description in place of its link, and the `email.delete_subscription_state()` and
  `email.list_subscription_state()` pages, which Braze no longer publishes, link to archived
  copies.

## [0.10.0] - 2026-12-10

### Added

- Sphinx documentation in `docs/`: getting started, a user guide, an API reference generated from
  the docstrings, and the changelog. Build it with `just docs`; CI builds it on every push and
  pull request and uploads the HTML as the `docs-html` artifact.

## [0.9.1] - 2026-12-09

### Changed

- The package metadata declares its license as the SPDX expression `MIT` (PEP 639) instead of the
  deprecated license table and classifier. Building from source needs setuptools 77 or later,
  which pip installs automatically.

### Fixed

- `BrazeResponse.body()` is typed as returning the parsed JSON, or `bytes` with `as_json=False`,
  so code such as `res.body().get("message")` type-checks.

## [0.9.0] - 2026-12-09

### Added

- `BrazeClient` options `max_retries` and `session`. All endpoint groups share one pooled HTTP
  session that retries rate-limited (429) requests, and server errors (5xx) for methods other
  than `POST`, with exponential backoff.
- `api_put` and `api_patch`; `api_delete` sends its data as a JSON body.
- `user.track` accepts any number of events and purchases, identifies users by `user_alias` or
  `braze_id` as well as `external_id`, `email` or `phone`, and supports `group_id` and
  `skip_optional_event_processing`.
- `user.track_batch` options `max_objects`, `group_id` and `skip_optional_event_processing`.
- `user.track_bulk` for Braze's `/users/track/bulk` endpoint (limited beta).
- `user.delete` by `user_aliases` or `braze_ids`.
- `BrazeResponse.partial_errors()`, for objects Braze rejects in a `201` track response.
- `FuseError`, the base class of every exception Fuse raises; request errors keep the original
  exception as `__cause__`. Validation raises `OutOfBoundsError` and `UnsupportedValueError`,
  which are also `ValueError`s.
- A `py.typed` marker (PEP 561), so type checkers use Fuse's annotations.

### Changed

- **Breaking:** Fuse requires Python 3.11 or later.
- **Breaking:** an unknown, empty or non-string `region` raises `ValueError`. It used to fall back
  to `EU-02` silently, sending requests to the wrong instance.
- **Breaking:** `fast_json`, `max_retries` and `session` are keyword-only, and an unknown option
  raises `TypeError` instead of being ignored.
- Endpoint groups are created on first use and share the client's settings and session.
- `BrazeResponse.error_message()` returns Braze's error message, and the `rate_limit*()` methods
  read Braze's rate-limit headers.
- Requires `requests>=2.32.4,<3`.
- Type annotations corrected: `Templates.list` takes integer `limit` and `offset`, and
  `recipient(prioritization=...)` accepts a list of strings.

### Removed

- The unused `X-Braze-Bulk` header constant; Braze's bulk endpoint doesn't need the header.

### Fixed

- `user.track` payloads, batch limits and identifier handling.
- The `US-10` instance URL.
- Canvas exports send Braze's parameter names.
- `Templates.list` sends `modified_before`.
- `subscription.status` and `list_groups` accept email and phone together.
- `export_users.profile` accepts a phone number on its own.
- `recipient()` no longer sends `null` attributes.
- Requests with `headers=None` no longer crash.
- Client options reach every endpoint group.
- `BrazeResponse.status()` omits a missing reason.
- Error messages from `export_users.profile` and `recipient()` name the right arguments.

## [0.8.4] - 2025-08-04

### Fixed

- `user.track` with `merge_objects` no longer replaces the attributes with the `_merge_objects`
  flag; the flag is sent with the other shared fields.

## [0.8.3] - 2025-07-30

### Fixed

- Requests use the standard `json` module when `fast_json` is off.

## [0.8.2] - 2025-06-10

### Added

- `recipient()` accepts `canvas_entry_properties`.

## [0.8.1] - 2025-06-09

### Added

- `recipient()` sends `external_user_id`.

## [0.8.0] - 2025-05-23

### Added

- The `documentation` group, which prints links to the Braze docs.

## [0.7.0] - 2025-05-23

### Added

- User data endpoints.

## [0.6.0] - 2025-05-23

### Added

- Email template endpoints.

## [0.5.0] - 2025-05-23

### Added

- Subscription group endpoints.

## [0.4.0] - 2025-05-23

### Added

- Messaging endpoints: sending campaigns and Canvases, and scheduled broadcasts.

## [0.3.0] - 2025-05-23

### Added

- Export endpoints.
- Utilities for building recipients and formatting dates.

## [0.2.0] - 2025-05-23

### Added

- Email list and address endpoints.

## [0.1.0] - 2025-05-23

### Added

- The Fuse SDK for the Braze REST API.

[unreleased]: https://github.com/phil-in-code/fuse/compare/v0.14.1...HEAD
[0.14.1]: https://github.com/phil-in-code/fuse/compare/v0.14.0...v0.14.1
[0.14.0]: https://github.com/phil-in-code/fuse/compare/v0.13.0...v0.14.0
[0.13.0]: https://github.com/phil-in-code/fuse/compare/v0.12.0...v0.13.0
[0.12.0]: https://github.com/phil-in-code/fuse/compare/v0.11.0...v0.12.0
[0.11.0]: https://github.com/phil-in-code/fuse/compare/v0.10.0...v0.11.0
[0.10.0]: https://github.com/phil-in-code/fuse/compare/v0.9.1...v0.10.0
[0.9.1]: https://github.com/phil-in-code/fuse/compare/v0.9.0...v0.9.1
[0.9.0]: https://github.com/phil-in-code/fuse/compare/d496467...v0.9.0
[0.8.4]: https://github.com/phil-in-code/fuse/commit/d496467
[0.8.3]: https://github.com/phil-in-code/fuse/commit/c3b0604
[0.8.2]: https://github.com/phil-in-code/fuse/commit/062db52
[0.8.1]: https://github.com/phil-in-code/fuse/commit/2a7d3ec
[0.8.0]: https://github.com/phil-in-code/fuse/commit/5c5b5d7
[0.7.0]: https://github.com/phil-in-code/fuse/commit/fa85dd5
[0.6.0]: https://github.com/phil-in-code/fuse/commit/68fe5cd
[0.5.0]: https://github.com/phil-in-code/fuse/commit/58df87d
[0.4.0]: https://github.com/phil-in-code/fuse/commit/7ec709a
[0.3.0]: https://github.com/phil-in-code/fuse/commit/6090e73
[0.2.0]: https://github.com/phil-in-code/fuse/commit/2aea416
[0.1.0]: https://github.com/phil-in-code/fuse/commit/cc180cc
