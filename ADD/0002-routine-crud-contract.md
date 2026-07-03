# 0002 - Routine CRUD Contract

**Date:** 2026-07-03
**Phase:** Phase 2
**Spec references:** Sections 7, 10, 11.3, 18; BR-001, BR-002

## What was built

Completed the service-level routine template CRUD contract for the backend MVP. The backend can now list routines, create a custom routine, enforce exactly one active routine, update routine metadata, archive a routine, add/update routine days, and add/update/delete planned exercises without rewriting historical workout logs.

## Files touched

- `backend/tests/test_backend_mvp.py` - modified - repaired root discovery imports and added the routine CRUD contract test.
- `backend/tests/test_seed_routine.py` - modified - added root discovery import bootstrap.
- `backend/app/services.py` - modified - added routine, routine day, and routine exercise CRUD methods plus ownership helpers.
- `docs/superpowers/plans/2026-07-03-backend-contract-completion.md` - created - records the backend-first implementation plan.
- `ADD/README.md` - modified - indexes this implementation diary entry.
- `ADD/0002-routine-crud-contract.md` - created - documents this implementation unit.

## API surface (if applicable)

| Method | Endpoint | Notes |
|---|---|---|
| GET | /api/v1/routines | Service method: `list_routines(token, active_only=False)` |
| POST | /api/v1/routines | Service method: `create_routine(token, payload)` |
| PATCH | /api/v1/routines/{routineId} | Service method: `update_routine(token, routine_id, payload)` |
| DELETE | /api/v1/routines/{routineId} | Service method: `delete_routine(token, routine_id)` archives by setting inactive |
| POST | /api/v1/routines/{routineId}/days | Service method: `add_routine_day(token, routine_id, payload)` |
| PATCH | /api/v1/routine-days/{dayId} | Service method: `update_routine_day(token, day_id, payload)` |
| POST | /api/v1/routine-days/{dayId}/exercises | Service method: `add_routine_exercise(token, day_id, payload)` |
| PATCH | /api/v1/routine-exercises/{exerciseId} | Service method: `update_routine_exercise(token, exercise_id, payload)` |
| DELETE | /api/v1/routine-exercises/{exerciseId} | Service method: `delete_routine_exercise(token, exercise_id)` |

## Database changes (if applicable)

No schema changes. This slice uses the existing `routine_templates`, `routine_days`, and `routine_exercises` tables.

## Key decisions

- Kept routine deletion as archive/inactivation because the requirements call for historical safety and exactly one active routine, not hard deletion of template history.
- When creating or updating a routine with `isActive=true`, the service deactivates all other routines for the same user to enforce BR-001.
- Exercise order defaults to the next one-based order index when the client does not provide `orderIndex`.
- Added root-level test import bootstrapping so `python -m unittest discover backend\tests -v` works from the repository root.

## Testing performed

Focused red check:

```powershell
backend\.venv\Scripts\python.exe -m unittest backend.tests.test_backend_mvp.BackendMvpTests.test_routine_crud_flow_preserves_active_template_rule -v
```

It failed first with `AttributeError: 'FitnessBackend' object has no attribute 'create_routine'`.

Focused green check passed after implementation. Full backend regression check:

```powershell
backend\.venv\Scripts\python.exe -m unittest discover backend\tests -v
```

Result: 8 tests passed.

## Known gaps / follow-ups

- These are service-level methods only; the actual HTTP router layer is still not implemented.
- Routine day deletion is not implemented because the current MVP route table only specifies deleting planned exercises and archiving routines.
