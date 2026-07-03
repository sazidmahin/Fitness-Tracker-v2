# Backend Contract Completion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Finish the backend MVP contract from the Context requirements before starting frontend work.

**Architecture:** Keep the current standard-library Python backend and SQLite persistence so work can run without dependency downloads. Expand `FitnessBackend` into the complete application-service surface for the MVP REST contract, with tests exercising the same request and response shapes the future HTTP layer will expose.

**Tech Stack:** Python standard library, SQLite, `unittest`, dataclasses/enums.

---

### Task 1: Backend Test Harness Repair

**Files:**
- Modify: `backend/tests/test_backend_mvp.py`
- Modify: `backend/tests/test_seed_routine.py`

- [ ] Replace the accidental literal `` `r`n `` text in `test_backend_mvp.py` with real new lines.
- [ ] Add a small `sys.path` bootstrap to backend tests so root-level discovery can import `app`.
- [ ] Run `backend\.venv\Scripts\python.exe -m unittest discover backend\tests -v`; expected result is tests execute rather than import errors.

### Task 2: Routine CRUD Contract

**Files:**
- Modify: `backend/tests/test_backend_mvp.py`
- Modify: `backend/app/services.py`
- Create: `ADD/0002-routine-crud-contract.md`
- Modify: `ADD/README.md`

- [ ] Write failing tests for listing routines, creating a routine, patching a routine active, adding/updating days, adding/updating/deleting routine exercises, and archiving a routine.
- [ ] Implement the minimal service methods and serializers required by the tests.
- [ ] Verify all backend tests pass.
- [ ] Write `/ADD` entry 0002.

### Task 3: Workout, Meal, Metric, Cardio, Check-In, Photo CRUD Completion

**Files:**
- Modify: `backend/tests/test_backend_mvp.py`
- Modify: `backend/app/services.py`
- Create: `ADD/0003-backend-crud-completion.md`
- Modify: `ADD/README.md`

- [ ] Write failing tests for missing list/get/patch/delete methods in workout sessions, exercise logs, cardio logs, food items, meal templates, meal logs, body metrics, progress photos, and check-ins.
- [ ] Implement service methods with user ownership checks and the standard `{success,data}` / `{success,false,error}` envelopes.
- [ ] Verify all backend tests pass.
- [ ] Write `/ADD` entry 0003.

### Task 4: Analytics Detail Endpoints

**Files:**
- Modify: `backend/tests/test_backend_mvp.py`
- Modify: `backend/app/services.py`
- Create: `ADD/0004-analytics-detail-contract.md`
- Modify: `ADD/README.md`

- [ ] Write failing tests for weight analytics with 7-day moving average, waist analytics, workout analytics, cardio analytics, and meal analytics.
- [ ] Implement analytics helpers using persisted logs only.
- [ ] Verify all backend tests pass.
- [ ] Write `/ADD` entry 0004.

### Scope Notes

- Frontend implementation is intentionally out of scope until the backend tests pass.
- A real FastAPI/Nest/Spring HTTP layer is deferred until the backend service contract is stable; this repo currently has no dependency manager or web framework installed.
