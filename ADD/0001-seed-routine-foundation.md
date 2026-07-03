# 0001 - Seed Routine Foundation

**Date:** 2026-07-03
**Phase:** Phase 2
**Spec references:** Sections 6, 7, 8, 18, 19; BR-003, BR-009, BR-010

## What was built

Built the first backend domain slice for the Sazid default routine. The backend now has typed enum and dataclass models for routine templates, routine days, and routine exercises, plus a canonical `build_sazid_default_routine()` factory with the full Saturday-first weekly routine from the requirements document.

## Files touched

- `.gitignore` - created - excludes the backend venv, workspace temp files, and Python bytecode.
- `docs/superpowers/plans/2026-07-03-backend-seed-routine-foundation.md` - created - records the first implementation plan.
- `backend/app/__init__.py` - created - marks the backend application package.
- `backend/app/domain.py` - created - defines routine enums and dataclasses.
- `backend/app/seed_routine.py` - created - defines the Sazid default routine factory and full seed data.
- `backend/tests/test_seed_routine.py` - created - verifies the seed routine contract.
- `ADD/README.md` - created - indexes implementation diary entries.
- `ADD/0001-seed-routine-foundation.md` - created - documents this implementation unit.

## API surface (if applicable)

N/A

## Database changes (if applicable)

N/A

## Key decisions

- Used standard-library `unittest` instead of pytest for this first backend slice because `backend/.venv` exists but `ensurepip` cannot currently install pip due local Windows permission failures while copying bundled wheels.
- Kept this slice framework-independent. The seed routine can later be consumed by FastAPI routes, migrations, or database seed scripts without coupling it to a web framework.
- Normalized exercise names to ASCII hyphen characters so backend source files stay ASCII while preserving the requirement meaning.

## Testing performed

Red check was run first from the repository root with:

```powershell
backend\.venv\Scripts\python.exe -m unittest backend.tests.test_seed_routine -v
```

It failed because `app.domain` did not exist. After implementation, the passing backend check was run from `backend/` with:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_seed_routine -v
```

Result: 4 tests passed.

## Known gaps / follow-ups

- No REST API endpoint or database persistence exists yet for the seed routine.
- The backend venv has Python but no pip because `ensurepip` is blocked by local filesystem permissions.
