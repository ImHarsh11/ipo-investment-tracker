# IPO Investment & Application Tracker

A personal, privacy-conscious dashboard for tracking Indian IPO applications across multiple Demat accounts. This Milestone 1 foundation uses fictional seeded data only; it does not place trades, collect IPO data automatically, or store sensitive brokerage credentials.

## Architecture

- `frontend/` — Next.js + TypeScript + Tailwind dashboard
- `backend/` — FastAPI + SQLAlchemy API and financial calculation source of truth
- `docs/` — architecture decisions and future extension points
- PostgreSQL — primary persistence target (SQLite is supported for local tests)

## Local setup

1. Start PostgreSQL: `docker compose up -d postgres`
2. Backend: `cd backend`, copy `.env.example` to `.env`, then `python -m venv .venv`, `.venv\\Scripts\\activate`, `pip install -e ".[dev]"`, and `uvicorn app.main:app --reload`.
3. Frontend: `cd frontend`, copy `.env.example` to `.env.local`, `npm install`, then `npm run dev`.

The API serves at `http://localhost:8000` and interactive API docs at `/docs`. The dashboard serves at `http://localhost:3000`.

## Environment variables

Backend: `DATABASE_URL` (defaults to a local SQLite database), `CORS_ORIGINS`.

Frontend: `NEXT_PUBLIC_API_URL` (defaults to `http://localhost:8000/api`). No secrets belong in the frontend environment.

## Commands

- Backend tests: `cd backend && pytest`
- Seed data: data is seeded automatically on API startup for an empty database.
- Frontend build: `cd frontend && npm run build`

## API surface (Milestone 1)

- `GET/POST /api/ipos`, `GET /api/ipos/{id}`
- `GET/POST /api/accounts`, `GET /api/accounts/{id}`
- `GET/POST /api/applications`, `GET /api/applications/{id}`
- `GET/POST /api/allotments`, `GET /api/dashboard`

## Roadmap

Milestone 2 should add editing workflows, holdings and sales APIs, database migrations, authentication for personal deployment, and verified manual/official-source IPO data provider implementations.

