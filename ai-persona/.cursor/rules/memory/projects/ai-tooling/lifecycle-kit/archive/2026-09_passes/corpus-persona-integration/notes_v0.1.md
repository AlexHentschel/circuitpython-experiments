# notes_v0.1 — review of plan_v0.0

**Dated:** 2026-09-07. AI-only. Cold-AI: this file records what changed and why; the carried artefact is `plan_v0.1.md`.

## R1 — Substance / goal-fit

v0.0 would *copy files* and *add directives* but does not:

- Distinguish **shelf** (recipe snapshot) from **house** (always-injected + WS). Blind overwrite of `reference/01-memory-system.md` is fine; blindly porting its `verified` tier / TECHNICAL.md / session-start order into `00.mdc` would regress the warm reset.
- Name the **preserve-list** (no `verified`, no per-concept files, no symlink fanout, no 11 re-execution, no 5th trigger).
- Layer commitment: step lists are pre-committed shape.
- Separate **hygiene** (stale C4 symlink in `00.mdc`) from **ingest**.
- Keep always-on lean.

**Change:** rewrite as layered gap-close: Phase 1 shelf → Phase 2 fireable directives (targets, not wording) → Phase 3 hygiene/router → Phase 4 verify. Lock preserve-list as a **constraint**. Authority map + checkpoints + exit ramps. Corpus = adaptable prior.

## R2 — Paradigm-compliance

v0.0 fails flexible-plans: no Fix/Provisional/Open table, no checkpoints, no criteria-revision, no exit ramps, no diminishing-returns stop. Cold-AI: “all missing named files” is undecodable (which files?).

**Change:** add layered-commitment table; decode file classes via pointer to `analysis/gap-matrix.md` rather than duplicating the matrix; mark directive *wording* and *exact file list at copy time* as open until execution `cmp`.

## R3 — Economy

v0.0’s numbered 1–5 is both too much shape and too little constraint. Cut the step recipe; keep targets + preserve-list + phase *purposes*. Do not add a new `.mdc`. Do not copy `writes-thinks-speaks`, `EXTRACTION-PLAN`, corpus `README`.

## Change-magnitude summary

- Breadth: entire plan (all sections).
- Depth: **T3 structural** (core design: gap-close layers vs copy-everything).
- Goal-adequacy unknowns discharged: “is the right move a second warm reset?” → No. “is the corpus SOT?” → No, prior.
- Trend: first real design. Verdict: **not-converged** (expected at v0.0→v0.1).

## Reflection

Next: write `plan_v0.1.md` as the layered plan. Then a confirm pass; if only T1, promote.
