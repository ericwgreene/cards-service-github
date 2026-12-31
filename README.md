# Cards Service

Debit card lifecycle and authorization decisions for the bank's card network gateway: per-tier
authorization caps, blocked merchant categories, and an audit trail of every decision and change.

## Requirements

- Python 3.11 or later
- Git

## Set up

```powershell
# Windows
py -m venv .venv
```

```zsh
# macOS
python3 -m venv .venv
```

```powershell
# Windows
.venv\Scripts\python -m pip install -r requirements.txt
```

```zsh
# macOS
.venv/bin/python -m pip install -r requirements.txt
```

The first command makes `.venv` with the Python that `py` (Windows) or `python3` (macOS) starts; on
Windows without `py`, use `python -m venv .venv`. `requirements.txt` pins every package, the
development tools included. The service itself isn't installed: the tests find it in `src/`
(`pythonpath` in `pyproject.toml`), and `fastapi dev` loads it from the path it's given.

## Run the tests and checks

```powershell
# Windows
.venv\Scripts\python -m pytest
```

```zsh
# macOS
.venv/bin/python -m pytest
```

```powershell
# Windows
.venv\Scripts\python -m ruff check
```

```zsh
# macOS
.venv/bin/python -m ruff check
```

```powershell
# Windows
.venv\Scripts\python -m ruff format --check
```

```zsh
# macOS
.venv/bin/python -m ruff format --check
```

```powershell
# Windows
.venv\Scripts\python scripts/check_dependencies.py
```

```zsh
# macOS
.venv/bin/python scripts/check_dependencies.py
```

The same checks run in CI on every pull request (`.github/workflows/ci.yml`).

## Run the service

```powershell
# Windows
.venv\Scripts\python -m fastapi dev src/cards/main.py
```

```zsh
# macOS
.venv/bin/python -m fastapi dev src/cards/main.py
```

The API docs are at http://127.0.0.1:8000/docs. On first start the service creates `cards.db` and
seeds it with synthetic cards (`src/cards/seed.py`). Delete the file to start over.

Authorize a purchase:

```powershell
# Windows
$body = '{"merchant_name":"Synthetic Grocer","merchant_category":"5411","amount_minor":4250,"currency":"USD"}'
```

```powershell
# Windows
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/cards/CRD-2001/authorizations `
  -Headers @{ "X-Actor" = "network-gateway" } -ContentType "application/json" -Body $body
```

```zsh
# macOS
curl -X POST http://127.0.0.1:8000/cards/CRD-2001/authorizations \
  -H "X-Actor: network-gateway" -H "Content-Type: application/json" \
  -d '{"merchant_name":"Synthetic Grocer","merchant_category":"5411","amount_minor":4250,"currency":"USD"}'
```

## Endpoints

| Method and path | Description |
|---|---|
| `GET /health` | Check service and database health. |
| `GET /cards` | List cards, optionally filtered by `status`. |
| `GET /cards/{id}` | Get a card. |
| `POST /cards/{id}/authorizations` | Decide a purchase authorization. |
| `GET /cards/{id}/authorizations` | List decisions in order; `approved=true` or `approved=false` filters approvals or declines. Omit it for both. |
| `POST /cards/{id}/close` | Close a card. |
| `GET /audit-events` | List audit events. |

## Configuration

Settings come from environment variables prefixed with `CARDS_` (`src/cards/config.py`):

| Variable | Default |
|---|---|
| `CARDS_DATABASE_URL` | `sqlite:///./cards.db` |
| `CARDS_SEED_ON_STARTUP` | `true` |
| `CARDS_TIERS` | JSON object with every tier; defaults in `config.py` (`max_authorization_minor`: classic 100000, gold 500000, corporate 2500000) |
| `CARDS_BLOCKED_MERCHANT_CATEGORIES` | `["7995"]` |

## Project layout

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) and the decisions in [docs/adr/](docs/adr/).

## Dependencies

Every direct dependency must be listed in `dependency-policy.toml` with its license and approval
reference. `scripts/check_dependencies.py` fails the build when one isn't.

## Contributing

Open a pull request against `main` using the template. Every change needs a linked change request,
tests, and an approving review.
