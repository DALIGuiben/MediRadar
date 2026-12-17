# MediRadar — PFA demonstration

Next.js / TypeScript, FastAPI, and Supabase PostgreSQL. All business data passes
through FastAPI. The three portals use fictional demonstration records.

## Requirements

- Node.js 22+ and npm
- Python 3.12+ and uv
- A Supabase PostgreSQL connection (IPv4 session pooler, port 5432)

## Local setup

Create `backend/.env` from `backend/.env.example`, keeping your existing
`DATABASE_URL`. Percent-encode special characters in the database password.
Create root `.env.local` from `.env.example`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

Backend, in one terminal:

```powershell
cd backend
uv sync
uv run python init_local_env.py
uv run alembic upgrade head
uv run python seed_platform.py
uv run uvicorn app.main:app --reload
```

Frontend, in another terminal at the repository root:

```powershell
npm ci
npm run dev
```

Open `http://localhost:3000`. API documentation: `http://localhost:8000/docs`.
Health: `http://localhost:8000/health`.

## Demo accounts

| Role | Email | Portal |
| --- | --- | --- |
| Médecin | `medecin@example.com` | `/medecin` |
| Pharmacie | `pharmacie@example.com` | `/pharmacie` |
| Patient | `patient@example.com` | `/patient` |

The shared local demo password is the generated `DEMO_PASSWORD` value in
`backend/.env`. It is never stored in source or in plaintext in PostgreSQL.
Additional accounts are `medecin2@example.com` through `medecin3@example.com`,
`pharmacie2@example.com` through `pharmacie5@example.com`, and
`patient2@example.com` through `patient12@example.com`.

The seed preserves existing records, passwords, stock changes, and decisions.
It creates 3 doctors, 5 pharmacies, 12 patients, 10 medicines, linked active
prescriptions, stock, notifications, and the original stored alerts/candidates.
`seed/demo.json` retains the original doctor demo values. Historical regional
pharmacy counts are stored aggregates; the seeded pharmacy accounts are a subset.

## Configuration

`init_local_env.py` creates random `JWT_SECRET` and `DEMO_PASSWORD` values in the
ignored backend `.env` without displaying them. Keep `JWT_SECRET` stable across
restarts. `FRONTEND_URL` defaults to `http://localhost:3000`.
Access tokens expire after `ACCESS_TOKEN_EXPIRE_MINUTES` (30); refresh sessions
last one day, or `REFRESH_TOKEN_EXPIRE_DAYS` (7) with “Se souvenir de moi”.
Use HTTPS and `COOKIE_SECURE=true` outside local development. Set
`ENABLE_REGISTRATION=false` to restrict the demonstration to seeded accounts.
Professional registration creates an empty workspace; credentials/licences are
not verified against an external professional registry.

Authentication uses Argon2 hashes, signed HS256 JWTs, rotating hashed refresh
tokens, revocable database sessions, HttpOnly cookies, origin checks on cookie
mutations, and server-side role/ownership checks. The Next.js `/api/backend`
route forwards browser requests to FastAPI; it never accesses PostgreSQL.
Authentication is cookie-only: access tokens are not returned in JSON and
`Authorization: Bearer` headers are not accepted. Login throttling is in-process
for this single-backend PFA deployment.

## Tests and production build

```powershell
# backend
uv run python -B -m unittest discover -s tests -v
uv run alembic check

# repository root, with FastAPI running
npx next typegen
npx tsc --noEmit
npm run lint
npm run build
npm run test:e2e
# Production preview after build:
npm run start
```

Backend business mutations are rolled back by integration tests. Browser tests
use the fictional accounts, restore stock/read states, and retain demonstration
decision/activity records. Do not run the demo suites against real patient data.

## Manual AI integration points

The following classes deliberately raise `NotImplementedError`:

1. `backend/app/ai/public_signal_model.py`: `PublicSignalAnalyzer.analyze`.
2. `backend/app/ai/shortage_model.py`: `ShortageRiskEngine.calculate_risk`.
3. `backend/app/ai/substitution_model.py`: `SubstitutionProvider.get_candidates`.

Typed input/output contracts live in `app/ai/contracts.py`. Trusted future
components can call `store_signal` and `store_risk` in
`app/services/signal_service.py` inside a database transaction. There is no public
unauthenticated model-ingestion endpoint. Stored scores and seeded candidates
drive today's UI; stock updates do not generate predictions. Doctor decisions
are saved separately and never automatically create or change prescriptions.
