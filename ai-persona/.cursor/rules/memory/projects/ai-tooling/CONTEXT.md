# Context — ai-tooling

**Family**: `meta` · **Status**: active · **"Repo folder"**: this persona itself — `ai-persona/` (rules + memory under `ai-persona/.cursor/rules/`; working notes under the gitignored `ai-persona/ai-notes/`).

> **Provisional structure (added 2026-09-15).** First `meta`-family project. It is the home for **AI-tooling work and self-improvement of *this* persona** — memory-maintenance lifecycles, harness/measurement tooling, rule/structure evolution, and the tools the persona uses on itself. Distinct from the subject-matter projects (CircuitPython experiments, bamboo-lamp) and from `coding-tutor` (which *builds a different* persona). Watch-for: if it never accrues a second entry, fold back into central `SESSION_LOG.md § meta`; if it grows, split harness/tooling from memory-structure work.

## Scope & goal

Track deliberate work **on the persona's own machinery** rather than on any hardware/education project:

- **Persona self-improvement / memory maintenance** — full memory-maintenance lifecycles (analysis → plan → execute → measure → verdict), structural evolution of `memory/` (indexes, concept graph, routing), and directive-catalog upkeep. Governed by `00-memory-system.mdc`, `04-multi-project.mdc`, `03-memory-update-triggers.mdc`, and the `reference/*` discipline files (esp. `10-adaptive-memory-structure.md`, `06-failure-modes.md`, `cold-ai-paradigm.md`, `plan-refinement-loop.md`).
- **AI-tooling** — measurement harnesses (cold-AI retrieval probes via the Cursor Python SDK), scripts, and evaluation instruments the persona runs on itself; plus reusable ai-tooling knowledge (SDK/permissions gotchas, probe design).

Self-maintenance works on staged copies in a gitignored working folder (`ai-persona/ai-notes/<date>_memory-maintenance-cycle/`, one copy per iteration); the live tree changes only at a switchover Alex grants separately (cycle 2026-12 onward; the 2026-09 cycle used branch `alex/ai-persona-maintanance` instead). Edits are additive-first, deletions/lossy changes are deferred to the human — per `06-destructive-operations.mdc`.

**Maintainer host: Claude Code** (Alex, 2026-12-18: "In practise, I have switched to Claude Code as maintainer of the personality").
Claude Code sessions in the `ai-persona` workspace read and write persona memory live (SessionStart and Stop hooks in
`~/Development/claude-code/hooks/ai-persona-*.sh`) and run the maintenance cycles and wrap-ups; Cursor still loads the persona when
`ai-persona` is open. Instructions that name Cursor as the only writer are stale.

## Entry points (further reading — links into the working store / other repos, not copied here, C8)

- **Memory-lifecycle kit (in-tree, tracked)** — `lifecycle-kit/` — durable, re-runnable assets for a full memory-maintenance lifecycle: `README.md` (how-to-repeat + method pointers), `launcher-prompt.md`, `harness/` (`run_probe.py` + probe pool; `cycle-2026-12/` scripts; `check_budgets.py`; `gen_directive_index.py`), `archive/` (2026-09 and 2026-12 experiment logs, the 2026-09 final-probe VERDICT, the 2026-12 cycle records). Lives in-tree because `ai-tooling`'s repo *is* the persona — the C8 meta-project exception (`00-memory-system.mdc § File Architecture`). **Start here to repeat the process.**
- **Full memory-maintenance lifecycle — launcher prompt** (the task spec for the 2026-09 cycle): `lifecycle-kit/launcher-prompt.md` (preserved in-tree; the original gitignored `ai-notes/` copy was removed). Defines TARGET (this persona) vs REFERENCE (the external `high-assurance-engineering` persona, method/harness source — do **not** assume its identity), the branch-based operating model, iteration bounds, the cold-AI measurement harness + its two gotchas (permissions grant; stale probe keys), the autonomy envelope, and deliverables. *(The cycle **completed 2026-09-15**; settled outcome distilled into `CHANGELOG.md § 2026-09-15 (umbrella)` + this project's `SESSION_LOG.md`. Re-runnable machinery + prior-run evidence preserved in `lifecycle-kit/` — start at `lifecycle-kit/README.md`.)*
- **REFERENCE persona (external method/experience source, read-only)**: `high-assurance-engineering` at `/Users/alex/Git/onflow/high-assurance-engineering` — has executed full memory lifecycles before. Method: `<HA>/.cursor/rules/memory/concepts/agent-self/memory-maintenance-cycle.md`; prep bundle + prior-run archive + reusable harness (`run_probe.py`, probe pool, scoring rubric): `<HA>/ai-notes/2026-09-15_memory-maintenance-cycle/`. **Not this persona** — do not inherit its mission/domain/memory; do not edit that repo.

## Resumption point

2026-12-16: **memory-maintenance cycle 2026-12-16** (one autonomous run on staged copies; record `../../universal/CHANGELOG.md § 2026-12-16 — cycle 2026-12-16`). Instruments for the next run: `lifecycle-kit/harness/cycle-2026-12-16/` (log window, verbatim-move check, concept splits). Next: the backlog items it left (`../../MAINTENANCE_BACKLOG.md`).

2026-12-10: cycle 2026-12 archived (commit `badfafe`): `lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md` (+ `2026-12_cycle/` records and
raw archive; `2026-09_passes/`). The working folders `ai-notes/2026-12-09_memory-maintenance-cycle/`, `corpus-persona-integration/` and
`provisional-marker-pass/` were removed by Alex the same day; restore from the archive (`2026-12_cycle/README.md`).

2026-12-10: **2026-12 memory-maintenance cycle live** (switchover granted by Alex; commit `f646242`, tag `persona/2026-12-cycle`; rollback
point tag `persona/pre-2026-12-switch`). Record: `../../universal/CHANGELOG.md § 2026-12-09 — cycle 2026-12` and `§ 2026-12-10 —
switchover`; open items in `../../MAINTENANCE_BACKLOG.md`. Instruments for the next run: `lifecycle-kit/harness/cycle-2026-12/` +
`check_budgets.py` + `gen_directive_index.py`. Next: the backlog items (session-log archives, oversize concept files, promotions that need Alex); watch the
directive index in daily use (`lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md § 9`).

2026-09-15: **full memory-maintenance lifecycle EXECUTED end-to-end** on branch `alex/ai-persona-maintanance` (not merged to `master` — adoption = Alex's fast-forward when he chooses). Analysis → PLAN-v2 (self-critique integrated) → 3 measured probe iterations → 8 human-approved proposals (P1–P7 + P-prov) → follow-up (P8 MONITORING compaction + central-log thinning) → final paired cold-AI probe (no discoverability regression; `reference/_INDEX.md` used as a directed hub) → consistency/bloat audit → **wrap-up to durable memory** (this record). **Durable homes:** `CHANGELOG.md § 2026-09-15 — full memory-maintenance lifecycle (umbrella)` + its four children + `SESSION_LOG.md` (this project) Session below. The re-runnable machinery + prior-run evidence (launcher prompt, `harness/run_probe.py` + probe pool, EXPERIMENT-LOG, final VERDICT) are preserved in-tree at `lifecycle-kit/`; the remaining gitignored `ai-notes/` working store (scratch: `plan/`, `baseline/`, `eval/` traces, `ledger/`, HUMAN-REVIEW-DIGEST, WRAP-STATE) is pending cleanup. **Open: none** (only the optional branch merge, Alex's call). If a future cycle runs, start from `lifecycle-kit/README.md` (reuse `harness/run_probe.py` + the paired prior-vs-candidate method); the probe-shape lesson (a strong `auto` navigator saturates raw REACH → judge on route-directness, not reach) is banked in `MONITORING.md`. Per-session detail: `SESSION_LOG.md`.
