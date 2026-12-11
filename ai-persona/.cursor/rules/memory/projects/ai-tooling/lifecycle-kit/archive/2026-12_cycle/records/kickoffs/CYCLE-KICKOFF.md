I am Alex. Execute the 2026-12 memory-maintenance cycle of this persona. Execution is granted; the switchover is not.

- Plan (the task spec; read it whole first): `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/plan_v1.2.md`.
  Its folder is `WD/`. If `WD/RESUME.md` or `WD/HEARTBEAT.md` exists, resume from it instead of starting over.
- Boot: read `ai-persona/.cursor/rules/00-memory-system.mdc`, `01-interaction-style.mdc`, `04-multi-project.mdc`. Do not read
  `WORKING_STYLE.md` or `CODING_PRINCIPLES.md` whole at boot; they are the material of this cycle, read them in parts when needed.
- Decisions are taken (plan § Decisions taken); do not re-ask. Park anything new in `WD/SWITCHOVER-REVIEW.md` with a recommended
  default and keep going; a blocked sub-task never stops the run.
- Baseline is commit `d2f592f` on branch `display-verb-grid`. Other chats may edit live persona memory meanwhile; that is expected.
- Subagents: only the probes in plan § Measurement (`haiku`/`low` main arm, `sonnet`/`low` calibration arm, caps there).
- First action: I0 (`v0` from `git archive d2f592f ai-persona/`, `ref.sha256`, scripts, inventory, probe pool, `HEARTBEAT.md`).
- Hard stops: no live edits under `ai-persona/`, no edits outside `WD/`, no git writes, no deletions. When done (plan § Done), present
  `WD/SWITCHOVER-REVIEW.md` and ask me for the switchover grant.
