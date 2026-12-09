---
paths:
  - "fuse/endpoints/**/*.py"
  - "fuse/__init__.py"
---

# Endpoint methods

- Mirror Braze: one module per endpoint group, method names that match the docs, and a link to the
  endpoint's Braze page in the module or method docstring. Check that page before changing a
  path, field or limit; don't rely on memory, Braze changes limits.
- Build payloads with `RequestFields` names (`fuse/endpoints/models/common.py`); add a field there
  rather than writing a string literal in the method.
- Validate before sending: missing identifiers, mutually exclusive identifiers, object counts,
  ranges and allowed values raise a `FuseError` subclass, so a bad request never costs an API call.
  Put documented limits in named module constants (e.g. `MAX_TRACK_OBJECTS = 75`) with a comment
  citing the source.
- Send through `self.api_get/api_post/api_put/api_patch/api_delete`. Never call `requests` directly
  or bypass the shared session, which carries the retry policy.
- Return the `BrazeResponse` unchanged. Don't raise on Braze's HTTP errors; callers check
  `is_ok()`, `error()` and, for track requests, `partial_errors()`.
- A new endpoint group is a `cached_property` on `BrazeClient` built with `self._group(...)`, a row
  in the README's endpoint table and a section in `fuse/endpoints/documentation.py`.
- When behaviour changes, update the README and the affected script in `examples/`.
