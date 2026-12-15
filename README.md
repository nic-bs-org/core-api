# core-api

Backend API for the Parcelwise platform: orders, shipments and carrier rate quotes.

## Stack

- Python 3.12, FastAPI, Pydantic v2
- PostgreSQL (SQLAlchemy 2.0) in production, SQLite for local dev and tests
- Redis for rate-quote caching

## Local development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
make dev        # uvicorn on :8000 with reload
make test       # pytest
make lint       # ruff + mypy
```

API docs are served at `http://localhost:8000/docs`.

## Layout

```
app/
  main.py          # FastAPI app factory
  config.py        # settings (env vars, prefixed CORE_)
  db.py            # engine + session helpers
  models.py        # SQLAlchemy models
  schemas.py       # Pydantic request/response models
  routers/         # health, orders, shipments, rates
  services/        # business logic (pricing, carrier selection)
tests/
```

## CI

| Workflow | Trigger | What it does |
|---|---|---|
| `ci.yml` | push, PR | ruff, mypy, pytest (3.11 + 3.12) |
| `docker.yml` | push to main, PR | builds the service image |
| `integration.yml` | PR | pytest against Postgres + Redis service containers |
| `release.yml` | tag `v*` | builds and pushes the image to GHCR |
