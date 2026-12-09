# Memory Maintenance Backlog

Deferred, non-trivial memory-lifecycle work (splits / merges / re-tags / reorgs / marker changes) to batch into a deliberate, **user-gated** maintenance iteration — *not* done as a side effect of task work (`00-memory-system.mdc § Maintenance` rule 5). Running an iteration is gated like compaction; proactively *recommend* one when this list grows or retrieval degrades. Log each completed action in `universal/CHANGELOG.md` and strike it here.

Created 2026-06-15 (first entry).

## Open items

- [ ] **2026-12 memory-maintenance cycle (planned 2026-12-09, Alex-approved scope).** Always-read catalogs outgrew one read
  (`WORKING_STYLE.md` 123 KB, `CODING_PRINCIPLES.md` 127 KB), so session start reads them only partly. Scope: directive cards + on-demand
  evidence files, directive consolidation, persona-wide staleness/correctness/cross-link sweep, `concepts/_INDEX.md` + `circuitpython-runtime.md`
  split, exp16 `CONTEXT`/`CONCLUSIONS` slimming, size-budget guard, adaptive-planning ingest. Runs on staged copies; live switchover is
  Alex-gated. Plan + state: `ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/` (gitignored; `plan_v1.2.md`, `KICKOFF.md`, `HEARTBEAT.md` once running). Execution granted by Alex 2026-12-09; switchover not yet granted.
- [ ] DN-MP-1 new-project-vs-extend heuristic: past its "refine after 3–5 projects" review point (6 projects); fold into the 2026-12 cycle's
  staleness sweep or escalate to Alex.

## Completed

- [x] **Promote the concept-graph / retrieval-placement layout from PROVISIONAL → confirmed.** Executed **2026-09-08** (Alex grant: “please proceed with pass”). Edit set followed `ai-notes/provisional-marker-pass/analysis/marker-inventory.md`, not only the original three-file list. Durable record: `universal/CHANGELOG.md § 2026-09-08`. Did **not** re-open dedicated-root (2026-07-15). Did **not** rewrite `00-memory-system.mdc § Content vs structure` (future structure still gets a provisional marker).
