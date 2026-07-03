# Backend Seed Routine Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first verified backend domain slice for the Sazid default routine so later API, database, and UI work can consume one canonical seed routine definition.

**Architecture:** Create a small Python backend package with typed enums, dataclasses, and a seed-routine factory. Keep the code framework-independent for this first slice so tests run locally through the backend venv before API/database dependencies are introduced.

**Tech Stack:** Python 3.14 venv, standard-library `unittest`, dataclasses, enums.

---

### Task 1: Seed Routine Domain Contract

**Files:**
- Create: `backend/tests/test_seed_routine.py`
- Create: `backend/app/__init__.py`
- Create: `backend/app/domain.py`
- Create: `backend/app/seed_routine.py`
- Create: `ADD/README.md`
- Create: `ADD/0001-seed-routine-foundation.md`

- [ ] Write failing tests that assert the seed routine metadata, day order, daily exercise counts, enum coverage, and stable exercise ordering from requirement sections 6, 7, 8, 18, and 19.
- [ ] From `backend/`, run `.\.venv\Scripts\python.exe -m unittest tests.test_seed_routine -v` and verify RED with import failure for `app.domain`.
- [ ] Implement minimal typed domain models and `build_sazid_default_routine()`.
- [ ] From `backend/`, run `.\.venv\Scripts\python.exe -m unittest tests.test_seed_routine -v` and verify GREEN.
- [ ] Write `/ADD` diary entry for this coherent unit.

