# FastAPI Boilerplate

A clean, feature-based FastAPI starting point. No database and no auth on purpose: clone it,
then add only what the project needs (guides below).

## Quick start
~~~bash
cp .env.example .env
make setup          # creates .venv and installs dependencies
make dev            # http://localhost:8000/docs
make test
~~~

Requires Python 3.12+ with `python3-venv` and `make`
(`sudo apt install python3-venv python3-pip make` on Ubuntu).

## Commands
| Command | Purpose |
|---|---|
| `make setup` | create .venv and install dependencies |
| `make dev` | run the server with auto-reload |
| `make test` | run pytest |
| `make lint` / `make format` | ruff |
| `make typecheck` | mypy |
| `make feature name=orders` | scaffold a new feature |

No `make`? Open the Makefile and run the commands directly with `.venv/bin/...`.

## Adding a new feature
1. `make feature name=orders` (plural, snake_case)
2. Edit `schemas.py` for your fields
3. Put your rules in `service.py`
4. Restart the server. There is nothing to register.

`items` is the complete reference (search, sorting, pagination, error handling).
Read `docs/ARCHITECTURE.md` for the layer rules and the cross-feature rule.

## Adding a database (SQLAlchemy example)
1. Install `sqlalchemy[asyncio]`, `asyncpg`, and `alembic` with pip, add them to `requirements.txt`, and add `DATABASE_URL` to `.env` and `core/config.py`.
2. Create `app/db/session.py` (async engine, session maker, `get_db` dependency) and `app/db/base.py` (declarative Base).
3. Create the engine in `lifespan` in `main.py` and dispose it on shutdown.
4. In each feature, add `models.py` and rewrite the **repository methods only** to use the session. Keep the same method signatures.
5. In `dependencies.py`, build the repository per request from the session instead of using `lru_cache`.
6. Run `.venv/bin/alembic init -t async alembic`, import your models in `alembic/env.py`, then migrate.
7. Add a `/ready` endpoint that runs `SELECT 1` and returns 503 on failure.
8. In tests, override the DB dependency with a test database.

## Adding auth (JWT example)
1. Install `pyjwt`, `bcrypt`, and `python-multipart` with pip, add them to `requirements.txt`, and add `SECRET_KEY` and token lifetimes to config.
2. Create `app/core/security.py` (hash/verify password, create/decode token).
3. Create `app/features/users` and `app/features/auth` (register, login, refresh). Auth calls the users **service**, never its repository.
4. Create a `get_current_user` dependency (and `require_roles(...)` for roles) in `auth/dependencies.py`.
5. Protect a router with `APIRouter(dependencies=[Depends(get_current_user)])`, or inject the user per endpoint.
6. Raise `UnauthorizedError` / `ForbiddenError`; the global handlers already format them.

## Optional extras
- **Redis/cache**: add `app/core/cache.py`, initialise in `lifespan`, expose via a dependency.
- **Background jobs**: use FastAPI `BackgroundTasks` for light work; for heavy or scheduled work add a separate worker (Celery/ARQ).
- **File uploads**: create a `files` feature with a storage client (S3/R2) in its service. Do not store files on the server disk.
- **WebSockets**: add a `ws.py` to the feature and include it in `main.py` (auto-discovery covers REST routers only).
- **Email**: add `app/core/email.py` with one `send_email()` and call it from services via `BackgroundTasks`.
- **Rate limiting**: add slowapi when you need it.

## Deploy
Build with the included Dockerfile. Set `ENVIRONMENT=production`; this disables `/docs`.
Keep secrets in environment variables, never in the repo.
