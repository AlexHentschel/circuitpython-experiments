# Cycle 2026-12 — records and raw data

Companion of `../2026-12_EXPERIMENT-LOG.md` (read that first: it is the organized account). This folder keeps the cycle's working
records verbatim, so later maintenance runs can check the log against its sources. Read-only. Paths inside the records refer to the
cycle's working folder at the time (`WD/` = `ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/`, gitignored, since removed or
due for removal); the raw archive below restores it.

| Path | What it is |
|---|---|
| `records/plan_v1.0.md`, `records/plan_v1.2.md` | first plan (diagnosis with measured sizes) and the executed plan (targets, decisions, authority, iterations, measurement, loop bounds, failure defaults, switchover sequence) |
| `records/reviews/sweep-1__v1.1-to-v1.2.md` | the lens sweep that turned plan v1.1 into v1.2 (what each lens found and changed) |
| `records/HEARTBEAT.md` | the cycle's running log: dated decisions, health ledger per iteration, checkpoint per iteration, switchover steps |
| `records/SWITCHOVER-REVIEW.md` | the review file for Alex: budgets, merge table, staged rule wording, parked questions and his answers, probe summary, the index experiment |
| `records/ledger/MIGRATION.md` | disposition of every changed unit per step (migrated / corrected / added / merged / retired) |
| `records/ledger/waivers.tsv`, `merges.tsv`, `status_changes.tsv` | every intentional change to a baseline item, with its reason; merges with summed counts; status changes |
| `records/foldin/LOG.md`, `HUNKS.tsv` | fold-in of live edits and staged learnings (`v10`–`v13`, `v15`, `v16`) |
| `records/index-experiment/LOG.md`, `results.tsv`, `pool.json` | the directive-index experiment: steps, every run with its score and tokens, the probe pool with keys |
| `records/probes-cycle.tsv`, `probes-cycle-pool.json` | the cycle's 90 probe runs and its probe pool |
| `records/kickoffs/` | the four self-contained grant prompts (cycle, fold-in, index experiment, switchover): templates for the next run |
| `records/staging/` | the staging rules for the maintenance window and the three chats' staged entries with their fold-in fields |
| `2026-12_cycle-raw.tar.gz` | everything else (§ below) |

## Raw archive

`2026-12_cycle-raw.tar.gz` (1.45 MB; sha256 `7db714973ed78921ec9d1728e9c5d19ad0ab512200fd72dbfe0477e7b35a7721`):

- `working-folder/` — the whole working folder except the persona copies: plus the claims inventory (`ledger/inventory.jsonl`, 6,948
  items), checker and coverage reports per version, the I2 / I3 transform scripts and batches, the reference-repair batches, the
  fold-in scripts and hunks, the index experiment's raw probe answers, the staged and backed-up hooks and `/wake` skill.
- `personas-chain/` — the 17 persona snapshots as a diff chain from commit `d2f592f`, with per-version digests; its `README.md` gives the
  rebuild commands. Verified 2026-12-10: every snapshot rebuilds byte-identical, and the working folder extracts identical to the original.

Extract outside the persona tree (e.g. a scratch folder): `tar xzf 2026-12_cycle-raw.tar.gz`.
