# 0003 - Backend CRUD Completion

**Date:** 2026-07-03
**Phase:** Phase 2-5
**Spec references:** Sections 10, 11.4-11.9, 18; BR-004, BR-005, BR-006, BR-008

## What was built

Completed the remaining service-level CRUD contract for the backend MVP. The backend now supports workout listing/detail/update/complete/delete, extra exercise deletion, exercise history, food search, meal templates, meal log list/update/delete/from-template, cardio log list/update/delete, body metric list/update/delete, progress photo metadata, and daily check-in list/update.

## Files touched

- `backend/tests/test_backend_mvp.py` - modified - added an integration-style test covering the missing CRUD service methods.
- `backend/app/services.py` - modified - added missing service methods, meal-template persistence tables, serializers, and ownership helpers.
- `ADD/README.md` - modified - indexes this implementation diary entry.
- `ADD/0003-backend-crud-completion.md` - created - documents this implementation unit.

## API surface (if applicable)

| Method | Endpoint | Notes |
|---|---|---|
| GET/PATCH/DELETE | /api/v1/workouts, /workouts/{sessionId} | Service methods for list/detail/update/delete |
| POST | /api/v1/workouts/{sessionId}/complete | Service method marks session `COMPLETED` |
| GET | /api/v1/exercises/history | Service method filters by exercise/date range |
| DELETE | /api/v1/exercise-logs/{logId} | Only extra exercise logs can be deleted |
| GET | /api/v1/food-items | Service method supports `q`, `category`, and `userOnly` filters |
| GET/POST/PATCH | /api/v1/meal-templates | Planned meal templates and template items |
| GET/PATCH/DELETE/POST | /api/v1/meal-logs | Actual meal logs and create-from-template flow |
| GET/PATCH/DELETE | /api/v1/cardio-logs | Cardio list/update/delete |
| GET/PATCH/DELETE | /api/v1/body-metrics | Body metric list/update/delete |
| GET/POST/DELETE | /api/v1/progress-photos | Progress photo metadata only |
| GET/PATCH | /api/v1/checkins | Daily check-in list/update |

## Database changes (if applicable)

- `meal_templates` - added to store planned meal structure.
- `meal_template_items` - added to store food/custom items inside a meal plan.

## Key decisions

- Kept progress photos metadata-only, matching the requirement that image files live outside PostgreSQL/object storage.
- Extra exercise deletion rejects planned routine exercise logs to preserve workout history safety.
- Meal template create-from-template copies planned items into an actual `meal_logs` record so later template edits do not rewrite old meal history.
- The backend remains framework-independent until an HTTP dependency stack is introduced.

## Testing performed

Focused red check:

```powershell
backend\.venv\Scripts\python.exe -m unittest backend.tests.test_backend_mvp.BackendMvpTests.test_remaining_crud_contract_for_logs_templates_and_history -v
```

It failed first with `AttributeError: 'FitnessBackend' object has no attribute 'list_workouts'`.

Focused green check passed after implementation. Full backend regression check:

```powershell
backend\.venv\Scripts\python.exe -m unittest discover backend\tests -v
```

Result: 9 tests passed.

## Known gaps / follow-ups

- The route/controller layer is still pending.
- Meal template deletion is not included because the current route table only specifies create/list/update for templates.
