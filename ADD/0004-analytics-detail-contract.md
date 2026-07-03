# 0004 - Analytics Detail Contract

**Date:** 2026-07-03
**Phase:** Phase 4
**Spec references:** Sections 11.10, 13, 18; BR-006, BR-007

## What was built

Added service-level analytics detail methods for weight, waist, workouts, cardio, and meals. These methods calculate 7-day moving average weight, waist trend points, weighted workout completion, skipped exercise counts, cardio minutes by type, total cardio minutes, and meal logging consistency from persisted user data.

## Files touched

- `backend/tests/test_backend_mvp.py` - modified - added analytics contract tests for the spec formulas.
- `backend/app/services.py` - modified - added analytics detail methods.
- `ADD/README.md` - modified - indexes this implementation diary entry.
- `ADD/0004-analytics-detail-contract.md` - created - documents this implementation unit.

## API surface (if applicable)

| Method | Endpoint | Notes |
|---|---|---|
| GET | /api/v1/analytics/weight | Service method: `analytics_weight(token, start, end)` |
| GET | /api/v1/analytics/waist | Service method: `analytics_waist(token, start, end)` |
| GET | /api/v1/analytics/workouts | Service method: `analytics_workouts(token, start, end)` |
| GET | /api/v1/analytics/cardio | Service method: `analytics_cardio(token, start, end)` |
| GET | /api/v1/analytics/meals | Service method: `analytics_meals(token, start, end)` |

## Database changes (if applicable)

N/A

## Key decisions

- Weight moving averages are calculated over the available trailing window until seven points exist, then over the latest seven values.
- Workout completion follows the spec weighting: DONE counts as 1, PARTIAL counts as 0.5, and all planned logs are the denominator.
- Cardio analytics groups persisted `cardio_logs.duration_min` by `cardio_type`.
- Meal consistency currently measures distinct logged days over the requested date span because calorie/protein targets are future extensions.

## Testing performed

Focused red check:

```powershell
backend\.venv\Scripts\python.exe -m unittest backend.tests.test_backend_mvp.BackendMvpTests.test_analytics_detail_contracts_use_spec_formulas -v
```

It failed first with `AttributeError: 'FitnessBackend' object has no attribute 'analytics_weight'`.

Focused green check passed after implementation. Full backend regression check:

```powershell
backend\.venv\Scripts\python.exe -m unittest discover backend\tests -v
```

Result: 10 tests passed.

## Known gaps / follow-ups

- Plateau and overload warnings are still only represented as empty dashboard warnings; they need a dedicated warning engine if required in a later backend slice.
- Analytics methods are service-level only until the HTTP router layer is added.
