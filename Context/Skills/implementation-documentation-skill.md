# Implementation Skill — Log Every Build to /ADD

Give this file to Codex alongside the technical requirements doc and the frontend design instructions. It governs how Codex should work through implementation tasks for the Personal Fitness Management Web App, and requires a written record after every piece of work.

## 1. Core rule

**After implementing anything — a feature, an endpoint, a schema change, a page, a bugfix — Codex must create one new markdown file inside a top-level `/ADD` folder documenting what was done, before considering the task complete.**

This is not optional and not a summary-on-request. It happens automatically, every time, as the last step of the task — the same way tests or a build check would be a final step. If `/ADD` doesn't exist yet, create it on the first implementation.

"ADD" = **A**pplication **D**evelopment **D**iary — a running, file-per-entry log of what was actually built, in what order, and why, so a human (or a future Codex session with no memory of this one) can reconstruct the project's history without re-reading every diff.

## 2. Folder structure

```
/ADD
  README.md                 <- running index, one line per entry, newest first
  0001-auth-and-jwt.md
  0002-routine-template-crud.md
  0003-seed-routine-endpoint.md
  0004-workout-today-page.md
  ...
```

- Files are numbered sequentially, zero-padded to 4 digits, in the order they were completed — not by date, not by phase. The number is the single source of truth for ordering.
- Slug after the number is 2-5 words, kebab-case, describing the feature (`0007-cardio-weekly-summary.md`, not `0007-update.md`).
- `README.md` in `/ADD` is a table of contents: append one row per entry, never rewrite history. Newest entry goes at the top.

`README.md` row format:

```
| # | File | Summary | Phase |
|---|---|---|---|
| 0004 | 0004-workout-today-page.md | Built /workout/today with ledger-grid checklist | Phase 2 |
```

## 3. When to write an entry (granularity)

One entry per **coherent unit of work**, not per file touched and not per entire phase. Use judgment with this rule of thumb:

- A single endpoint + its handler + its test → one entry.
- A single frontend page/route + its components → one entry.
- A schema migration (new table, altered columns) → one entry, even if small.
- A cluster of tightly related small endpoints built in the same pass (e.g. all 6 `/auth/*` routes) → one entry covering the cluster.
- Pure refactors, dependency bumps, or config changes with no behavior change → one entry, but keep it short (see the "Minor entry" format below).
- Don't split one logical feature across multiple entries just because it touched many files, and don't lump unrelated features into one entry just to save time.

## 4. Required entry template

Every non-minor entry must use this structure. Fill every section — write "N/A" rather than deleting a section, so the template stays scannable across entries.

```markdown
# 000X — <Feature Title>

**Date:** <ISO date>
**Phase:** <Phase 1–5, from the roadmap, or "N/A">
**Spec references:** <section numbers / rule IDs / endpoint paths from the requirements doc, e.g. "Section 11.3, BR-001">

## What was built

Plain-language description of the feature/change, written for someone who has not seen the code. 2-5 sentences.

## Files touched

- `path/to/file.ts` — created / modified / deleted — one-line reason
- `path/to/other.ts` — created / modified / deleted — one-line reason

## API surface (if applicable)

| Method | Endpoint | Notes |
|---|---|---|
| POST | /api/v1/... | ... |

## Database changes (if applicable)

- Table(s) affected, migration file name, and what changed (new columns, indexes, constraints).

## Key decisions

Any choice that wasn't fully dictated by the spec — naming, validation rules, error handling, edge cases — and the reasoning. If a decision deviates from the requirements doc, say so explicitly and why.

## Testing performed

What was actually run/checked: unit tests added, manual API calls made (with example request/response if useful), UI states verified, edge cases checked. If nothing was tested, say that plainly — don't omit the section.

## Known gaps / follow-ups

Anything left incomplete, deferred, or that should be revisited (e.g. "no rate limiting yet," "error messages not localized"). Write "None" if genuinely none.
```

### Minor entry format (refactors, config, dependency bumps only)

```markdown
# 000X — <Short Title>

**Date:** <ISO date>
**Type:** Minor (refactor / config / chore)

<3-6 sentences: what changed, why, files touched, anything a future session should know.>
```

## 5. Rules for content quality

- Write entries as if the reader has the requirements doc open but has never seen the codebase. Reference spec sections, business rule IDs (BR-001, etc.), and enum names from the spec so the entry is traceable back to source truth.
- No filler ("various improvements were made"). Be concrete: name the endpoint, the table, the component.
- Include real request/response examples for API work when practical — copy the actual JSON used while testing, not a paraphrase.
- If an implementation intentionally deviates from the technical requirements doc (different field name, different status code, different flow), the entry **must** flag this under "Key decisions" — this is the mechanism that keeps the spec and the codebase from silently drifting apart.
- Never edit or delete a past `/ADD` entry to reflect later changes. If a later task changes something an earlier entry described, the later entry notes the change and links back to the earlier entry number (e.g. "Supersedes decision in 0003 — see below").

## 6. Placement and format rules

- Location: `/ADD` at the repository root (sibling to `/frontend`, `/backend`, etc.), not inside either app.
- Format: GitHub-flavored Markdown, `.md` extension, UTF-8.
- No binary attachments (screenshots, etc.) inside `/ADD` — if a screenshot is genuinely useful, describe what it shows in text instead.
- Keep entries under ~150 lines. If a feature is big enough to need more than that, it should have been split into multiple entries per the granularity rule in Section 3.

## 7. Workflow Codex should follow for every task

1. Implement the feature/change per the technical requirements doc and the design instructions.
2. Run/verify it (tests, manual check, or build) before writing the entry — the entry documents what was actually verified, not what was intended.
3. Determine the next sequential number by checking the highest-numbered file already in `/ADD`.
4. Write the entry using the appropriate template above.
5. Append a row to `/ADD/README.md`.
6. Only then report the task as complete back to the user.

If a task is too small to warrant a full feature (e.g. fixing a typo, renaming a variable), Codex may skip the `/ADD` entry — but anything that changes behavior, adds a route, touches the schema, or adds/changes a UI page requires one.
