# Personal Finance Assistant

Monorepo foundation for a personal finance assistant, with an independent React frontend and FastAPI backend. The product is designed mobile-first and does not include AI features at this stage.

## Stack

- Frontend: React, Vite, TypeScript, Tailwind CSS, React Router, TanStack Query.
- Backend: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic.
- Database: PostgreSQL.
- Integration: Pluggy server-side banking data access.

## Environment

Use one ignored `.env` file at the repository root for local development. The backend loads the root file and optionally uses `backend/.env` as a local override. Vite is configured with the repository root as its environment directory.

Only variables prefixed with `VITE_` are available to browser code. Never add Pluggy credentials or other secrets with a `VITE_` prefix.

```powershell
Copy-Item .env.example .env
```

Do not print, commit, or copy the `.env` file into an image.

## Quick start with Docker

From the repository root:

```powershell
docker compose up --build
```

The backend is bound to `http://localhost:8000`. PostgreSQL is available only on the internal Compose network and is not published to the host.

Backend documentation is available at `http://localhost:8000/docs` when enabled.

## Frontend development

The frontend can run independently:

```powershell
cd frontend
npm install
npm run dev
```

The frontend is available at `http://localhost:5173` and uses the root `VITE_API_URL` value for API communication.

## Backend development without Docker

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

The backend reads the root `.env` automatically. It does not require a second environment file.

## Quality checks

```powershell
cd backend
python -m pytest
python -m ruff check .
cd ..\frontend
npm run lint
npm run format
npm run test:run
npm run build
```

See `backend/README.md`, `frontend/README.md`, and `docs/architecture.md` for details.
