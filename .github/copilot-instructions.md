# Cards service

The Cards service manages the bank's debit cards and decides card authorizations for the card network gateway. Every change ships through a reviewed pull request linked to a change request.

## Stack

Python 3.11 or later, FastAPI, Pydantic v2, pydantic-settings, SQLAlchemy 2.1 (sync) on SQLite, pytest, and Ruff (line length 100). pip installs every package from `requirements.txt`; the service isn't installed, and the tests find it in `src/` through `pythonpath` in `pyproject.toml`.

## Commands

Run from the repository root, one at a time. On macOS, use `.venv/bin/python` in place of `.venv\Scripts\python`.

```powershell
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m ruff check
.venv\Scripts\python -m ruff format --check
.venv\Scripts\python scripts/check_dependencies.py
.venv\Scripts\python -m fastapi dev src/cards/main.py
```

## Layers

- `api/`: routers and dependencies. Routers turn HTTP into service calls and hold no rules. `api/errors.py` builds every error response.
- `services/card_service.py`: `CardService` owns the transaction for every change (authorizations, closing a card) and records the audit event before it commits.
- `services/authorization_rules.py`: each rule is a small function over `AuthorizationContext` that returns a decline code or `None`. `DEFAULT_RULES` runs in order and the first decline wins. Every code has a reason in `DECLINE_REASONS`.
- `repositories/`: queries and inserts, no rules. `models.py`: the SQLAlchemy tables.
- `config.py`: `CARDS_*` settings, the per-tier `CardTierPolicy`, and the blocked merchant categories. `clock.py`: the `Clock` protocol and `SystemClock`. `audit.py`: `record` and `list_events`. `seed.py`: synthetic cards for local runs and tests.

## Authorization decisions

- `POST /cards/{card_id}/authorizations` always answers **200** with a decision. A decline is a business outcome, not an error: `approved: false`, a `decline_code`, and a `decline_reason`.
- Approved and declined authorizations are both stored and both audited (`authorization.approved`, `authorization.declined`). `GET /cards/{card_id}/authorizations` lists both.
- Decline codes are part of the gateway contract: add codes, never rename or remove one.

## Rules every change follows (docs/adr/)

- **ADR 0001:** money is an `int` in minor units. No `float` or `Decimal` for amounts.
- **ADR 0002:** errors are `application/problem+json` with a `code`, raised as a `CardsError` subclass from `domain/errors.py`: 400 for a malformed request, 404 for an unknown card, 409 when the card's state doesn't allow the change.
- **ADR 0003:** every state change and every decision records an event with `audit.record` in the same transaction. Actions are named `<entity>.<past-tense verb>`, such as `card.closed`. `details` holds identifiers and codes only.
- **ADR 0004:** the current time comes only from the injected `Clock`, as timezone-aware UTC. Never call `datetime.now()`, `datetime.utcnow()`, or `date.today()` outside `clock.py`.

`tests/test_conventions.py` checks the rules that can be checked mechanically.

## Card data

- A card holds a vault `token` and the last four digits (`last4`) only. Never store, log, or return a full card number, and never return the token from the API.
- All data is synthetic: the seeded cards are `CRD-2001` to `CRD-2005`. Don't add real names or numbers anywhere, tests included.

## Changes

- Don't add a dependency unless it's approved in `dependency-policy.toml`.
- Update `docs/ARCHITECTURE.md` when behavior or the rule order changes, and add an entry under `[Unreleased]` in `CHANGELOG.md`.
- Keep a change to the task you were given.
