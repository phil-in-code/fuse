---
paths:
  - "tests/**/*.py"
  - "fuse/**/*.py"
---

# Tests

- Every change to `fuse/` comes with tests in `tests/unit/`, mirroring the package layout
  (`tests/unit/endpoints/test_<module>.py`). Branch coverage must stay at or above 90%.
- Tests never call Braze or the network. For endpoint methods use the `client` and `sent` fixtures
  from `tests/unit/conftest.py`: `sent` records each request with its JSON body decoded.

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

- Write wire field names as string literals in assertions, not `RequestFields` constants, so a
  test catches a renamed field.
- For validation, assert the exception type and a `match=` on its message, and assert `sent == []`
  to prove nothing was sent.
- Prefer `pytest.mark.parametrize` and table-driven cases over near-duplicate tests.
- Tests that need `orjson` start with `pytest.importorskip("orjson")`. Tests of time helpers must
  pass in any timezone: compare instants, not formatted local strings.
- A bug fix includes a test that fails without the fix; check it does before committing.
