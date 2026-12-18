# Cycle 2026-12-16 — records

Companion of `../2026-12-16_EXPERIMENT-LOG.md` (read that first). The cycle's working records, verbatim, so later runs can check the
log against its sources. Read-only. Paths inside refer to the working folder of the time (`WD/` =
`ai-persona/ai-notes/2026-12-16_memory-maintenance-cycle/`, gitignored, removed after the wrap-up).

| Path | What it is |
|---|---|
| `records/kickoffs/KICKOFF.md` | the grant and hard stops for the unattended scheduled run: template for the next one |
| `records/kickoffs/SWITCHOVER-KICKOFF.md` | the switchover steps (pre-flight drift check, fold-in, rollback tag, mirror, verify, cycle tag, smoke test) |
| `records/plan_v1.0.md`, `plan_v1.1.md` | first plan (diagnosis with measured sizes) and the executed plan |
| `records/reviews/sweep-1__v1.0-to-v1.1.md` | the five-lens sweep of the plan |
| `records/HEARTBEAT.md`, `RESUME.md` | running log with checkpoints and decisions; the resume file for an interrupted run |
| `records/SWITCHOVER-REVIEW.md` | the review file for Alex: changes, staged rule wording, parked questions with defaults and his answers |
| `records/ledger/MIGRATION.md`, `waivers.tsv` | disposition of every changed unit per snapshot; every intentional change with its reason |
| `records/probes/pool.json`, `results.tsv` | the 13 pre-registered probes with keys; the 46 cycle runs (model, answer score, tokens) |
| `records/hooks/ai-persona-session-start.sh.before-2026-12-18` | the Claude Code SessionStart hook before the rule split changed its read list |
| `records/WRAPUP-PLAN.md` | the wrap-up plan: what was kept, what was dropped and why |

No raw archive: the snapshots are git tags and commits, the inventory is rebuildable (`../2026-12-16_EXPERIMENT-LOG.md § 9`).
