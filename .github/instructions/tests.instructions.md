---
description: Conventions for the Cards service tests
applyTo: "tests/**"
---

# Test conventions

- Tests are plain `pytest` functions named for the behavior, such as `test_closing_a_closed_card_is_a_409_problem`, with `-> None` and type hints on every parameter.
- Take the shared fixtures (`client`, `session`, `service`, `clock`, `app`, `settings`) from `tests/conftest.py`, and the helpers (`FrozenClock`, `authorization_body`) from `tests/support.py`. Add a helper to `support.py` only when two modules need it.
- Test an endpoint through the `client` fixture. Assert the status code and the specific fields in the body.
- An authorization decision is 200 whether approved or declined: assert `approved` and, for a decline, `decline_code`. Don't expect an error status for a decline.
- An error is a problem document: assert `status_code` and `code`.
- Time is the `FrozenClock` fixture; move it with `clock.advance(...)`. Never read the real time.
- Rule tests in `test_authorization_rules.py` build an `AuthorizationContext` directly and add a row to the parametrized decline table for each new code.
- Use the seeded cards (`CRD-2001` active classic USD, `CRD-2002` gold, `CRD-2003` corporate, `CRD-2004` EUR, `CRD-2005` closed). Data is synthetic: no real names, card numbers, or tokens.
- One behavior per test. Use `pytest.mark.parametrize` for several cases of one rule; don't add test dependencies.
