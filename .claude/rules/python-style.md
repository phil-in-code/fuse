---
paths:
  - "fuse/**/*.py"
  - "tests/**/*.py"
  - "examples/**/*.py"
---

# Python style

- Target Python 3.11: `X | None`, built-in generics (`list[str]`), `StrEnum`, `datetime.UTC`.
  Ruff's `UP` rules enforce this.
- Line length is 79. Let `ruff format` wrap code; wrap docstrings and comments by hand.
- Docstrings use reStructuredText fields (`:param x:`, `:return:`, `:raises SomeError:`), as the
  existing code does. Document what a caller needs: limits, defaults, which errors are raised.
- Comments explain why, not what: a Braze quirk, a limit's source, a deliberate omission.
- Use timezone-aware datetimes (`datetime.now(UTC)`), not `datetime.now()` or `date.today()`.
- Raise exceptions from `fuse.endpoints.handlers.exceptions` (all subclass `FuseError`); a value
  error should also subclass `ValueError`, as `OutOfBoundsError` does. Chain with `from e`.
- Code must pass `pyright` (standard mode). Annotate payload dicts as `dict[str, Any]` so mixed
  value types type-check. Fix a type error rather than silence it; when an ignore is unavoidable
  (e.g. a test that passes a wrong argument on purpose), use
  `# pyright: ignore[<rule>]` with a comment saying why.
- Keep `__all__` in `fuse/__init__.py` in step with the public API.
