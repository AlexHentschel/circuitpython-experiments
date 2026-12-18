# HEARTBEAT — memory-maintenance cycle 2026-12-16

## Status at a glance
- Phase: **SWITCHED OVER (2026-12-17 23:5x)** on Alex's grant: `v8` mirrored live; tags `persona/pre-2026-12-16-switch` (11ef3a5) and `persona/2026-12-16-cycle` (eea8502). Follow-up 2026-12-18 (live, normal session): `04` discoverability test, WS card, hub `concepts/planetx-nezha.md`.
- Staged candidate: `personas/v8/ai-persona/` (manifest `v8.sha256`; `v7` + Alex's answers): coverage 100% (33 waivers), 75 unresolved refs (= v0), 0 new dangling, `06` + grant ledger = v0.
- Probes: 46 runs on v0–v7 (Haiku/low + 4 Sonnet/low pairs), every answer correct; Haiku tokens −4% overall. v8 not re-probed (wording only).
- Live persona: untouched (no live edits, no git writes, no deletions); live `.cursor` = `v0` apart from `.DS_Store` (checked 14:2x).
- Last update: 2026-12-16 14:23 MST.

## Log (newest last)

### 2026-12-16 05:03 — launch
- Fired by the session-local one-shot schedule (kickoff: `KICKOFF.md`). Booted via `/wake` read order (00, 01, 04 rules; M5 step-1 reads).
- Active project: `ai-tooling` (work on the persona itself; glob `ai-persona/**`).

### 2026-12-16 05:05 — I0 baseline
- `v0` = working-tree copy of every tracked + untracked-not-ignored file under `ai-persona/` (159 files, 5.1 MB) at HEAD `6489c6d`
  plus 4 uncommitted memory files (`v0-uncommitted.patch`). File list `v0-filelist.txt`; manifest `v0.sha256`.
- `check_budgets.py`: 2 OVER — `universal/MONITORING.md` 30,965 / 30,000 B; exp16 `CONTEXT.md` 21,019 / 20,000 B. All others ok
  (WS 47,745 / 50,000; CP 46,639 / 50,000; concepts `_INDEX` 19,212 / 20,000; central living summary 10,567 / 12,000).
- `gen_directive_index.py --check`: up to date.

### 2026-12-16 05:12 — planning done (plan v1.0 → sweep → v1.1)
- `plan_v1.0.md` (diagnosis with measured sizes), `reviews/sweep-1__v1.0-to-v1.1.md` (5 lenses), `plan_v1.1.md` = the executed plan.
- Instruments copied from `lifecycle-kit/harness/cycle-2026-12/` into `scripts/`. Changes before the first transform (logged here as
  instrument decisions): `inventory.py` widened to every memory `.md` except the read-only lifecycle-kit archive, headings from all
  files (19,387 items); `coverage.py` corpus excludes the lifecycle-kit archive (sweep 1.2); new `blocks.py` (verbatim-move check, sweep 1.3).
- Baseline reports: `reports/checker-v0.json`, `reports/sections-v0.tsv` (77 unresolved section refs at baseline). coverage `v0` 100%.
- Probe pool pre-registered (`probes/pool.json`, 13 probes: 3 MONITORING, 3 exp16, 3 logs, 3 concepts, 1 control); keys verified on `v0`.

### 2026-12-16 05:13–05:22 — checkpoints I1–I4
| It | Snapshot | Change | Sizes | Coverage / refs | Probes (Haiku v0 → cand; Sonnet) | Verdict |
|---|---|---|---|---|---|---|
| I1 | `v1` | staleness: ai-tooling CONTEXT (operating model, kit contents, HA path), central routing line, CP header date | living summary 10,567 → 10,672 | 100% (5 waivers); new dangling 0 | — (no answer moved) | KEEP |
| I2 | `v2` | MONITORING: 19 entries compacted (v0 text verbatim in archive); scope lists → CATALOG_CONVENTIONS | MON 30,965 → 24,535 (82%) | 100% (+2 waivers) | Q01–Q03 3/3 → 3/3; Q02 Sonnet 1 → 1; tokens Q03 44k → 59k | KEEP |
| I3 | `v3` | exp16 CONTEXT: 3 resumption entries + open-threads bullet → history; 2026-12-16 motor pointer; CONCLUSIONS: 3 history-only rows → archive | CONTEXT 21,019 → 16,895 (84%); CONCLUSIONS 89,250 → 87,918 | 100% (+1 waiver) | Q04–Q06 3/3 → 3/3; Q05 Sonnet 1 → 1 | KEEP |
| I4 | `v4` | log archives: exp16 + exp14 SESSION_LOG, CHANGELOG (window rule, `archive_logs.py`) | exp16 log 322,374 → 45,231; exp14 106,908 → 51,304; CHANGELOG 120,874 → 31,968 | 100%; `blocks.py` OK ×3; section refs 75 → 75 | Q07–Q09 3/3 → 3/3; Q09 Sonnet 1 → 1 | KEEP |
- Observe: every probe on both arms answers correctly (reach saturated, as in both prior runs); probes mostly grep the tree, so verbatim archives in the same folder cost little (Q09 49k vs 64k tokens on v0; Q03 +33%).
- Evaluate / revise: targets for MONITORING (24,000) and exp16 CONTEXT (16,000) missed by 535 B and 895 B; remaining text is current and already compact — accepted as near-irreducible (diminishing returns), no plan change. Haiku probes sometimes call unrelated tools (artifact / docs tools, all denied or harmless): logged, brief unchanged to keep pairs comparable.
- `v0check.sh`: run at each checkpoint (OK).

### 2026-12-16 05:22–05:30 — I5, I6, Close
| It | Snapshot | Change | Sizes | Coverage / refs | Probes | Verdict |
|---|---|---|---|---|---|---|
| I5 | `v5` | concept splits (`tooling.md` → 3 topic files; performance → timings + native); hub stubs; `_INDEX` lines cut, full text in `_INDEX_DETAIL.md`; CP card pointer | tooling 60,869 → 26,745; performance 50,485 → 20,741; `_INDEX` 19,212 → 17,432 | 100% (+5 waivers); refs 75 → 75 | Q10–Q12 3/3 → 3/3; Q12 Sonnet 1 → 1 | KEEP |
| I6 | `v6` | `check_budgets.py` headroom; staged `00` items 7–8 + table row; MONITORING schema length; instruments `harness/cycle-2026-12-16/` | — | 100% (+2) | — | KEEP |
| Close | `v7` | CHANGELOG entry; backlog; ai-tooling log + resumption; method concept n=3; 3 card applications (Last Applied only, counts unchanged); stale Disputed row in exp16 CONCLUSIONS | WS 47,745 (unchanged) | 100% (21 waivers); refs 75 | full sweep Q01–Q13 13/13 | KEEP |
- Anti-criteria: `06` and the grant ledger byte-identical to `v0`; `lifecycle-kit/archive/` identical; no file absent from `v7` that `v0` had.
- Correction: the times in this log were first written as estimates; they are now from `date` (the run started 05:03 and closed about 05:30).

## Decisions
| Date | Decision | Why |
|---|---|---|
| 2026-12-16 05:05 | `v0` = working-tree copy, not `git archive` | KICKOFF: keep the 4 uncommitted edits |
| 2026-12-16 05:12 | exp16 CONCLUSIONS: only history rows out + tier-section fixes; motor topic split parked | hottest live file; fold-in cost (sweep 1.4) |
| 2026-12-16 05:12 | WS / CP: no trims this cycle | slow growth; index is the session-start read; prior run hit diminishing returns on trims |
| 2026-12-16 05:16 | MONITORING target 24,000 B accepted as missed (24,535 B) | further cuts drop trigger/action detail |
| 2026-12-16 05:18 | exp16 CONTEXT target 16,000 B accepted as missed (16,895 B) | rest is current Entry points + live entries |
| 2026-12-16 05:18 | exp16 CONCLUSIONS mixed-status motor rows not moved between tier sections | rows mix sub-claim statuses; exp16 chat's call (parked) |
| 2026-12-16 05:20 | `archive_logs.py`: entry date = heading-start date; non-dated sub-sections travel with their entry | the CHANGELOG I1 entry holds relocated `##` headings with old dates |
| 2026-12-16 05:21 | `sections.py` resolves refs against a log's `.archive.md` sibling | pointer line names the archive; one extra hop (Q09 probes: correct on both models) |
| 2026-12-16 14:23 | Review round → `v8`: § 2 items 1–3 accepted; catalogs off budget, index confirmed (HA model), card cap 1.4 KB; P5 declined → MONITORING entry on vendor reference code | Alex's answers; checks pass (coverage 100%, 33 waivers, refs 75, 0 new dangling); CONCLUSIONS suggestions sent, not applied |
