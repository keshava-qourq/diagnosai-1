# Developer Guide

> Maintained by QuorQ AI SDLC. Text between `sdlc:auto` markers is regenerated; anything outside them is yours and is kept.

<!-- sdlc:auto:start status -->
_Up to date._
<!-- sdlc:auto:end status -->

<!-- sdlc:auto:start source -->
Generated from commit `b74b053` · model `auto`
<!-- sdlc:auto:end source -->

<!-- sdlc:auto:start overview -->
DiagnosAI is a single repository holding two generated applications for the 'Diagnostic Odyssey Copilot — axSpA Proof of Concept' PRD. `frontend/` is a Vite 6 + React 19 single-page app (React Router 7, Tailwind CSS 4, Vitest for component tests, Playwright for end-to-end tests) whose approved screens still render seeded sample data; calls to the API are meant to go through the openapi-fetch client generated into `src/api/` from the backend's OpenAPI document. `backend/` is a FastAPI 0.115 service using SQLAlchemy 2 with Alembic migrations that run on application startup, Pydantic 2 schemas that serialize as camelCase via a shared `ApiModel` base, and a JWT/bcrypt sign-in router. Only `/health` is implemented; the other generated routes are typed stubs. The database defaults to local SQLite (`sqlite:///./app.db`) so a fresh clone runs with no server, while `docker-compose.yml` provides PostgreSQL 16 and Redis 7 for test and architecture needs.
<!-- sdlc:auto:end overview -->

<!-- sdlc:auto:start prerequisites -->
- Python 3.12 (the backend Dockerfile builds on python:3.12-slim)
- Node.js 20+ with npm (required by Vite 6 / React 19 tooling)
- Docker and Docker Compose (for the PostgreSQL 16 and Redis 7 services in docker-compose.yml)
- A POSIX shell; git for cloning
<!-- sdlc:auto:end prerequisites -->

<!-- sdlc:auto:start setup -->
1. Clone the repository and copy the sample environment file: `cp .env.example .env`
2. Start the backing services if you need PostgreSQL or Redis: `docker compose up -d`
3. Create the backend virtual environment where the tooling expects it (playwright.config.ts and the `gen:api` script both reference `backend/.venv`): `cd backend && python3 -m venv .venv && source .venv/bin/activate`
4. Install backend dependencies: `pip install -r requirements.txt`
5. Run the API (it applies Alembic migrations and seeds on startup, using SQLite by default): `uvicorn app.main:app --reload`
6. In a second shell, install frontend dependencies: `cd frontend && npm install`
7. Start the SPA: `npm run dev` (serves on http://localhost:5173, which the backend's default CORS origins already allow)
8. Optional: to point the SPA at a non-default API, set `VITE_API_BASE_URL` before building/serving; to allow a non-default frontend origin, set `ALLOWED_ORIGINS` (comma separated) for the backend; to use PostgreSQL, set `DATABASE_URL` (e.g. `postgresql+psycopg://<db-user>:<db-password>@localhost:5432/app`)
<!-- sdlc:auto:end setup -->

<!-- sdlc:auto:start run -->
| Name | Command | Description |
|---|---|---|
| backend dev | `cd backend && uvicorn app.main:app --reload` | Runs the FastAPI service with auto-reload; prepares the database via Alembic and seeds users on startup. |
| frontend dev | `cd frontend && npm run dev` | Starts the Vite dev server for the React SPA. |
| frontend build | `cd frontend && npm run build` | Bundles the SPA with Vite. Note: it does not typecheck. |
| frontend preview | `cd frontend && npm run preview` | Serves the production build locally (Playwright uses it on port 4173). |
| services | `docker compose up -d` | Starts PostgreSQL 16 and Redis 7 with healthchecks and persistent volumes. |
| backend container | `cd backend && docker build -t diagnosai-backend . && docker run -p 8000:8000 diagnosai-backend` | Builds and runs the backend image (uvicorn on 0.0.0.0:8000, non-root user, /health healthcheck). |
| gen:api | `cd frontend && npm run gen:api` | Exports the backend OpenAPI document via backend/scripts/export_openapi.py and regenerates src/api/schema.ts with openapi-typescript. |
| lint (backend) | `cd backend && ruff check .` | Lints the Python code with Ruff (config in backend/ruff.toml). |
| format (backend) | `cd backend && ruff format .` | Formats the Python code with Ruff. |
| lint (frontend) | `cd frontend && npm run lint` | Runs ESLint over the app; `npm run lint:fix` applies auto-fixes. |
| format (frontend) | `cd frontend && npm run format` | Runs Prettier over the repo files; `npm run format:check` verifies without writing. |
| typecheck | `cd frontend && npm run typecheck` | Runs `tsc --noEmit`; the build intentionally skips typechecking. |
<!-- sdlc:auto:end run -->

<!-- sdlc:auto:start structure -->
| Path | Purpose |
|---|---|
| `.devcontainer/` | VS Code dev container definition. |
| `.quorq/` | Platform metadata (handoff.json) written by the generator. |
| `backend/` | FastAPI service: requirements.txt, Dockerfile, alembic.ini, pytest.ini, ruff.toml. |
| `backend/app/` | Application code: main.py (app factory, CORS, lifespan, /health), database.py (engine/session/Base), models.py, schemas.py, api_model.py (camelCase JSON base), auth.py, seed.py, services.py. |
| `backend/app/routers/` | Generated routers, one per architecture component that owns endpoints. |
| `backend/alembic/` | Migration environment (env.py, script.py.mako) and versions/ with 0001_initial.py; run automatically at startup. |
| `backend/scripts/` | Utility scripts: export_openapi.py (OpenAPI dump for the frontend client) and smoke.py. |
| `backend/tests/` | pytest suite split into unit/ and integration/ (test_auth.py, test_health.py) with shared conftest fixtures. |
| `frontend/` | Vite + React SPA: package.json, vite.config.ts, tsconfig.json, eslint.config.js, playwright.config.ts, index.html. |
| `frontend/src/` | Application source: main.tsx bootstraps BrowserRouter, index.css holds the brand tokens, test-setup.ts configures Vitest. |
| `frontend/src/api/` | Generated OpenAPI types (schema.ts) and the typed openapi-fetch client (client.ts). |
| `frontend/src/lib/` | Shared helpers: api.ts (base URL and session token storage), ui.tsx, icons.tsx, navigate.ts. |
| `frontend/e2e/` | Playwright acceptance specs plus support/admin.ts helpers. |
<!-- sdlc:auto:end structure -->

<!-- sdlc:auto:start conventions -->
- Monorepo with two independently installed and run apps: `backend/` (pip) and `frontend/` (npm).
- Backend layering: models.py (SQLAlchemy `Mapped`/`mapped_column` declarative style on a shared `Base`), schemas.py (Pydantic), routers/ one module per architecture component, services.py for shared service config.
- API JSON uses camelCase field names because every schema inherits `ApiModel` (app/api_model.py), while Python attributes stay snake_case.
- Unimplemented endpoints return a typed `StubResponse` instead of raising, so the OpenAPI document stays complete.
- Schema changes go through Alembic migrations in `backend/alembic/versions/`, never `create_all`; the app runs `upgrade head` in its lifespan hook.
- Configuration comes from environment variables with local-friendly defaults: `DATABASE_URL` (SQLite default), `ALLOWED_ORIGINS`, `VITE_API_BASE_URL`, `VITE_API_PROJECT_ID`, `E2E_BASE_URL`.
- Frontend imports use the `@/` alias mapped to `src/` (vite.config.ts and tsconfig paths).
- Frontend HTTP calls go through the generated `src/api/client.ts`, not ad-hoc `fetch`; the session bearer token is handled by `src/lib/api.ts` and stored in localStorage.
- Component tests live beside the components they cover under `src/`; Playwright specs live in `e2e/` and are excluded from the Vitest include pattern.
- Test names carry their test case id (e.g. `tc102`) and every runner writes JUnit XML to `reports/junit/` (see TESTING.md).
- Python is linted and formatted with Ruff; TypeScript with ESLint plus Prettier (eslint-config-prettier).
<!-- sdlc:auto:end conventions -->

<!-- sdlc:auto:start testing -->
| Name | Command | Description |
|---|---|---|
| backend tests | `cd backend && pytest` | Runs the pytest suite in tests/ (unit + integration) and writes reports/junit/pytest.xml. The suite expects PostgreSQL — start it with `docker compose up -d db` and see TESTING.md. |
| backend coverage | `cd backend && pytest --cov=app --cov-report=json` | Runs the suite with pytest-cov and emits the JSON coverage summary the platform dashboard reads. |
| frontend unit tests | `cd frontend && npm test` | Runs Vitest component tests under src/ in jsdom (`vitest run --passWithNoTests`), writing reports/junit/vitest.xml. |
| e2e install | `cd frontend && npm run test:e2e:install` | Downloads the Chromium browser Playwright needs. |
| e2e tests | `cd frontend && npm run test:e2e` | Runs the Playwright specs in e2e/. Without E2E_BASE_URL it boots the backend from backend/.venv and builds/previews the SPA on port 4173; with E2E_BASE_URL set it targets that deployment. |
| smoke | `cd backend && python -m scripts.smoke` | Runs the backend smoke script. |
<!-- sdlc:auto:end testing -->

<!-- sdlc:auto:start troubleshooting -->
| Problem | Solution |
|---|---|
| `pytest` fails with `ModuleNotFoundError: No module named 'app'`. | Run pytest from the `backend/` directory so pytest.ini's `pythonpath = .` applies. |
| Backend tests fail to connect to a database. | The tests expect PostgreSQL (see tests/conftest.py and TESTING.md). Start it with `docker compose up -d db` and set `DATABASE_URL` to that server, e.g. `postgresql+psycopg://<db-user>:<db-password>@localhost:5432/app`. |
| Startup raises 'alembic.ini is missing beside app/'. | Start uvicorn from the `backend/` directory and keep `alembic.ini` and `alembic/` next to `app/`; the Dockerfile copies both into the image. |
| Browser blocks SPA requests to the API with a CORS error. | The backend only allows http://localhost:5173 and http://127.0.0.1:5173 by default. Set `ALLOWED_ORIGINS` (comma separated) to the origin actually serving the frontend and restart the API. |
| `npm run build` succeeds but deployment fails on TypeScript errors. | The build does not typecheck. Run `npm run typecheck` (`tsc --noEmit`) and fix the reported errors — typically untyped `useState({})` later read for named fields. |
| `npm run gen:api` fails because the Python interpreter is missing. | It defaults to `backend/.venv/bin/python`. Create that venv and install requirements, or override it: `PYTHON=python3 npm run gen:api`. |
| Playwright's webServer never becomes ready. | It launches `backend/.venv/bin/python -m uvicorn ...` and waits on http://127.0.0.1:8000/health; make sure `backend/.venv` exists with requirements installed, or set `E2E_BASE_URL` to run against an already-running deployment. |
| Chromium crashes during e2e runs inside a container. | The config already passes `--disable-dev-shm-usage`; if it still crashes, increase the container's /dev/shm size or keep workers at 1 as configured. |
| `docker compose up` fails with a port conflict on 5432 or 6379. | Stop the local PostgreSQL/Redis already bound to those ports, or change the published port mappings in docker-compose.yml. |
<!-- sdlc:auto:end troubleshooting -->
