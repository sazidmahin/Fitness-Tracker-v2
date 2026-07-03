# 0006 - API Integration and Deployment Wiring

**Date:** 2026-07-03
**Phase:** Phase 1-5
**Spec references:** Sections 10, 11, 15, 16, 18; file upload, deployment, and API response standards

## What was built

Added an actual HTTP-style API adapter around the tested backend service contract. The backend now exposes `/api/v1` route handling for auth, profile, goals, routines, workouts, exercise logs, food, meal templates/logs, cardio, body metrics, progress photos, check-ins, dashboard, calendar, analytics, health, and local-dev progress photo upload. The frontend dashboard and today's workout pages now use an API client that reads from `NEXT_PUBLIC_API_BASE_URL` and falls back to local data when no API is configured.

## Files touched

- `.gitignore` - modified - ignores frontend dependencies/build output, local databases, storage, and env files.
- `backend/app/http_api.py` - created - dependency-free REST adapter and local HTTP server handler.
- `backend/run_server.py` - created - backend server entrypoint for local/Render execution.
- `backend/tests/test_http_api.py` - created - verifies API route envelopes, auth, workout seed/start flow, dashboard, and upload validation.
- `backend/tests/test_backend_mvp.py` - modified - covers goal update/delete service behavior.
- `backend/app/services.py` - modified - adds goal update/delete support.
- `backend/schema.postgres.sql` - created - Neon/PostgreSQL schema mirror for the MVP tables and indexes.
- `backend/.env.example` - created - documents backend env vars.
- `frontend/.env.example` - created - documents frontend API env vars.
- `frontend/lib/api-client.ts` - created - frontend API client with local fallback.
- `frontend/app/dashboard/page.tsx` - modified - reads dashboard data through the API client.
- `frontend/app/workout/today/page.tsx` - modified - reads today's workout through the API client.
- `render.yaml` - created - Render web-service deployment skeleton.
- `ADD/README.md` - modified - indexes this implementation diary entry.
- `ADD/0006-api-integration-and-deployment-wiring.md` - created - documents this implementation unit.

## API surface (if applicable)

| Method | Endpoint | Notes |
|---|---|---|
| GET | /api/v1/health | Health check |
| POST/GET | /api/v1/auth/* | Register/login/me/refresh/logout/change-password adapter routes |
| GET/PUT | /api/v1/profile | Profile adapter routes |
| GET/POST/PATCH/DELETE | /api/v1/goals | Goal adapter routes |
| GET/POST/PATCH/DELETE | /api/v1/routines and children | Routine, day, exercise, active, and seed adapter routes |
| GET/POST/PATCH/DELETE | /api/v1/workouts and exercise-logs | Workout session and log adapter routes |
| GET/POST/PATCH/DELETE | /api/v1/food-items, meal-templates, meal-logs | Food and meal adapter routes |
| GET/POST/PATCH/DELETE | /api/v1/cardio-logs, body-metrics, progress-photos, checkins | Tracking adapter routes |
| POST | /api/v1/uploads/progress-photo | Local-dev image upload with type and size validation |
| GET | /api/v1/dashboard/today, /calendar, /analytics/* | Reporting adapter routes |

## Database changes (if applicable)

- Added `backend/schema.postgres.sql` with PostgreSQL tables, foreign keys, unique constraints, and indexes matching the MVP domain.
- Runtime code still uses SQLite locally for dependency-free operation; `DATABASE_URL` is documented for Neon production wiring.

## Key decisions

- Used a standard-library HTTP adapter instead of adding FastAPI because the current backend is dependency-free and already tested at the service layer.
- Kept local-dev upload storage under `storage/uploads/progress-photos`, returning `local://progress-photos/...` URLs while preserving the future Cloudinary/S3 shape.
- Added frontend API integration with fallback so production can use real APIs via env vars while local static builds keep working.
- Expanded `.gitignore` so `node_modules`, `.next`, local storage, DBs, and env files are not accidentally added.

## Testing performed

Backend route/service verification:

```powershell
backend\.venv\Scripts\python.exe -m unittest discover backend\tests -v
```

Result: 13 tests passed.

Frontend build verification:

```powershell
npm run build
```

Result: Next.js production build completed successfully and prerendered all app routes. The build requires network access for `next/font/google` to fetch Inter, Space Grotesk, and JetBrains Mono.

## Known gaps / follow-ups

- The PostgreSQL schema is present, but runtime persistence still uses SQLite until a PostgreSQL driver/ORM is introduced.
- Auth tokens are service tokens, not production JWTs yet.
- Upload storage is local-dev only; Cloudinary/S3 provider implementation is still a future production hardening task.
