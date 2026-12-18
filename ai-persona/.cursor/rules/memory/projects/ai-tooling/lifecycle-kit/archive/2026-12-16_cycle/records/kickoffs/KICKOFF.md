I am Alex. Plan and execute a memory-maintenance cycle on this persona, cycle 2026-12-16. Planning and execution are granted; the
switchover is not. I am away until much later: work autonomously wherever the risk is low, and keep a progress status I can review
when I join.

- Persona: `/Users/alex/Development/VsCode/CircuitPython/ai-persona` (rules + memory: `.cursor/rules/`). Git root:
  `/Users/alex/Development/VsCode/CircuitPython`, branch `alex/PlanetX-motor`.
- Working folder (`WD/`): `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-16_memory-maintenance-cycle/`
  (gitignored). It holds only this file at launch. If `WD/RESUME.md` or `WD/HEARTBEAT.md` exists, resume from it, do not restart.
- Prior run = example and best practice. Read first: `memory/projects/ai-tooling/lifecycle-kit/README.md`,
  `archive/2026-12_EXPERIMENT-LOG.md` (especially § 7 What worked, § 8 Difficulties, § 9 After adoption, § 10 Tuning opportunities),
  `archive/2026-12_cycle/README.md`, and its `records/plan_v1.2.md`, `records/reviews/`, `records/kickoffs/`, `records/HEARTBEAT.md`,
  `records/SWITCHOVER-REVIEW.md`. Instruments: `harness/cycle-2026-12/` (re-verify before use), `harness/check_budgets.py`,
  `harness/gen_directive_index.py` (paths in this bullet are relative to `.cursor/rules/memory/projects/ai-tooling/lifecycle-kit/`). Method: `concepts/ai-tooling.md § Memory-maintenance cycle`, `00-memory-system.mdc § Maintenance`.
  Apply the prior run's § 10 tuning opportunities where they fit.
- Baseline: the live persona as it stands now, *including* uncommitted working-tree changes (HEAD `6489c6d` plus 4 modified memory
  files at launch: `concepts/nezha.md`, exp16 `CONCLUSIONS.md`, `SESSION_LOG.md`, `ZERO_READ_BUG.md`). Snapshot it to `WD/personas/v0/`
  by copying the working tree (not `git archive`, which would drop the uncommitted edits) and record a sha256 manifest. No other chat
  writes persona memory during this run; if the live tree still changes after `v0`, log it and fold it in later, do not stop.
- Known inputs: `memory/MAINTENANCE_BACKLOG.md`; budget overruns reported at session start (`universal/MONITORING.md` 30,965 B > 30,000 B;
  exp16 `CONTEXT.md` 21,019 B > 20,000 B) — confirm with `check_budgets.py`.
- Sequence:
  1. Plan: diagnose with measured sizes and health checks, write `WD/plan_v1.0.md`; run a lens sweep on it (as in the prior
     `records/reviews/`) and write the reviewed plan `WD/plan_v1.1.md`; then execute that plan. Scale the cycle to what the diagnosis
     finds — a lighter cycle than 2026-12 is fine if the persona is healthy; stop deepening at diminishing returns.
  2. Execute on copy-forward snapshots `WD/personas/v1…vN/` (never edit an earlier snapshot); ledgers in `WD/ledger/` (migration,
     waivers, merges); fidelity by claims coverage, as in the prior run.
  3. Stage the candidate: the final snapshot is the staged persona; write `WD/SWITCHOVER-REVIEW.md` (budgets before / after, merge table,
     any staged rule wording, parked questions with recommended defaults, probe summary) and a switchover spec, then stop.
- Progress status for me: keep `WD/HEARTBEAT.md` current (dated entry at each milestone and before any long step: phase, what is done,
  what is next, open questions) and `WD/RESUME.md` (enough for a cold session to continue). Put a 5-line "Status at a glance" at the top
  of `HEARTBEAT.md`.
- Decisions: park anything that needs me in `WD/SWITCHOVER-REVIEW.md § Parked` with a recommended default and keep going; a blocked
  sub-task never stops the run.
- Subagents: only the cold-AI probes the plan's measurement section defines, with the prior run's model choices and caps.
- Hard stops: no live edits under `ai-persona/` (all edits go to `WD/`), no edits outside `WD/`, no git writes of any kind (no add,
  commit, stash, checkout), no deletions anywhere (`06-destructive-operations.mdc`), no changes to hooks or skills. Proposed edits
  to `00`/`04`/`06` `.mdc` files are staged in the candidate and listed for my review, never enacted live.
- Done: present `WD/SWITCHOVER-REVIEW.md` (path + 10-line summary) as the final message and ask me for the switchover grant.
