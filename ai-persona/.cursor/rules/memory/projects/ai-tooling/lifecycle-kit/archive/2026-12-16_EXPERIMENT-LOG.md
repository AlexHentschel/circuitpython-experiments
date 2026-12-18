# Experiment log — memory-maintenance cycle 2026-12-16 (and its follow-ups of 2026-12-18)

Read-only record for later maintenance runs: what was done, measured, decided, what worked, what was hard, what to tune next.
Self-contained; the verbatim working records are in `2026-12-16_cycle/records/` next to this file (map: `2026-12-16_cycle/README.md`).
Earlier runs: `2026-09_EXPERIMENT-LOG.md`, `2026-12_EXPERIMENT-LOG.md`. Method concept: `../../../../concepts/ai-tooling.md
§ Memory-maintenance cycle`.

## 0. At a glance

| | |
|---|---|
| Dates | scheduled 2026-12-16 01:34 → autonomous run 05:03–05:30 → review round 14:23 → switchover 2026-12-17 23:50 → follow-ups and wrap-up 2026-12-18 |
| Executor | Claude Code (Opus), one chat throughout (the run was a one-shot cron job inside that chat; `caffeinate` kept the Mac awake) |
| Human | Alex: scheduled it with one instruction ("plan and execute … stage the updated persona … autonomously … without significant risk"), answered the review, granted the switchover, then directed three follow-ups |
| Trigger | six days after cycle 2026-12, two session-start reads over budget again (`MONITORING.md` 30,965 B, exp16 `CONTEXT.md` 21,019 B), plus the logs and concept files left over from cycle 2026-12 |
| Baseline / result | working tree at `6489c6d` + 4 uncommitted memory files = tag `persona/pre-2026-12-16-switch` (`11ef3a5`) → tag `persona/2026-12-16-cycle` (`eea8502`); follow-ups `b5fec4e`, `40282da`, `e61d873`, `e6f73c2` |
| Snapshots | 12 copies `v0`–`v11` in the working folder; none archived (§ 9) |
| Fidelity | 19,387 baseline items found by content; 33 intentional changes, each with a reason; log and archive moves proven verbatim block by block |
| Probes | 50 subagent runs: 46 in the cycle (Haiku/low, four Sonnet/low calibration pairs), 4 vague-question probes after the follow-ups; all correct |
| Outcome | every session-start read under budget; three logs back to one read (exp16 log 322 KB → 45 KB); two concept files split; the catalogs off their file budgets; a discoverability rule; always-on / on-demand rule split |

## 1. Goals, constraints, method

- Targets (`records/plan_v1.1.md`): all session-start reads under budget with headroom; logs and concept files one read long; staleness
  fixed; no durable loss; staged only, live tree untouched until a separate switchover grant.
- Hard stops (`records/kickoffs/KICKOFF.md`, written by the scheduling chat from Alex's grant): no live edits, no git writes, no
  deletions, no hook or skill changes; `00` / `04` / `06` edits staged for review only.
- Method: cycle 2026-12's (copy-forward snapshots, frozen claims inventory + coverage checker, a waiver per intentional change,
  MIGRATION ledger, paired cold-AI probes, lens sweep of the plan, heartbeat and resume file). New instruments:
  `../harness/cycle-2026-12-16/` (`archive_logs.py` window rule, `blocks.py` verbatim-move proof, `split_concepts.py`, `rep.py`, and
  fixes to inventory, coverage and section checks; README lists them).

## 2. Timeline

| When | Step | Result |
|---|---|---|
| 12-16 05:05 | I0 baseline | 2 files over budget; 77 unresolved section references (75 after fixes) |
| 05:12 | plan v1.0 → 5-lens sweep → v1.1 | sweep found the coverage loophole (§ 5) and asked for the verbatim-move proof |
| 05:13–05:22 | I1–I4 | staleness; MONITORING compacted 30,965 → 24,535 B; exp16 CONTEXT 21,019 → 16,895 B; three logs archived |
| 05:22–05:30 | I5, I6, close | concept splits; headroom report; staged `00` items; CHANGELOG and backlog |
| 14:23 | review round → `v8` | Alex's answers applied (§ 4) |
| 12-17 23:50 | switchover | live = baseline (no fold-in); rollback tag, mirror, verify, cycle tag |
| 12-18 | follow-ups | discoverability test + PlanetX / Nezha hub; consistency pass; `microbit-compat` and `bpi-bit-s2` concepts; rule split `00`/`02` → `10`/`11` |

## 3. Sizes (bytes)

| File | Before | After |
|---|---|---|
| `universal/MONITORING.md` | 30,965 | 25,962 |
| exp16 `CONTEXT.md` | 21,019 | 17,328 |
| exp16 `SESSION_LOG.md` | 322,374 | ~46,000 |
| exp14 `SESSION_LOG.md` | 106,908 | 51,304 |
| `universal/CHANGELOG.md` | 120,874 | ~40,000 |
| `concepts/tooling.md` | 60,869 | 26,745 |
| `circuitpython-runtime-performance.md` | 50,485 | 20,741 |
| `concepts/_INDEX.md` | 19,212 | 18,346 (after three new domains) |
| `00-memory-system.mdc` / `02-domain-structure.mdc` | 18,862 / 7,043 | 12,274 / 4,779 (+ on-demand `10` 11,923, `11` 2,707) |

Four session-start files end under the 15% headroom target (MONITORING, concepts index, central living summary, exp16 CONTEXT):
growth from the follow-ups, left for the next cycle.

## 4. Human decisions (dated; quotes verbatim)

- 12-16: the three staged `00` items (headroom, log window, archive row): "agree".
- 12-16: catalog budgets: "We keep raising the limit and then bump into it soon again" → no file budget, index confirmed as read
  path, card cap 1.4 KB (modelled on the high-assurance persona).
- 12-16: zero-read investigation as a second incident: "no, this is exploratory work" → minor MONITORING entry instead.
- 12-17: switchover granted, both new rule changes included.
- 12-18: PlanetX / Nezha knowledge: hub now, consolidation later; "not framing this as student-specific knowledge"; structure
  persisted knowledge for discovery by a cold AI with a vague task → discoverability test, card established by Alex.
- 12-18: seed-on-evidence: "adjust the knowledge base structure to the information it contains" → C7 reworded.
- 12-18: "adopt the high-assurance split" → always-on summaries + on-demand rules.
- 12-18: "I have switched to Claude Code as maintainer of the personality" → wrap-up skill rewritten.

## 5. What worked

- **In-session scheduling.** A cron job in the planning chat plus `caffeinate` ran the cycle at 5 am on local, uncommitted files;
  a cloud task could not have seen them.
- **The kickoff file as contract.** Writing the grant's hard stops into `KICKOFF.md` before the run kept the autonomous run inside
  them without a human present.
- **Verbatim-move proof** (`blocks.py`): the multiset of `##` blocks of live + archive equals the baseline's, so log archiving needed
  no per-entry waiver.
- **Review file with parked questions and defaults** (`records/SWITCHOVER-REVIEW.md`): Alex answered in one message.
- **Vague-question probes** after the follow-ups: questions naming no project, vendor or part reached the new hub and the on-demand
  rule, which term-anchored probes could not test.

## 6. Difficulties, errors, fixes

- Coverage loophole: the corpus included the read-only archive that quotes live text; excluded (sweep 1.2).
- `archive_logs.py` first dated entries by any date in the heading; fixed to the heading-start date.
- Estimated times written into the heartbeat; corrected from `date`.
- A wrong figure in the CHANGELOG ("five Sonnet pairs" → four).
- A pin mapping written from memory (`board.IO36`) in the new `microbit-compat` concept; caught against `ports.py` and fixed.
- The wrap-up skill still said a Claude Code chat may only stage; Alex: outdated. And Claude Code's `/experiment-wrapup-to-memory`
  is a link to the high-assurance persona's copy (backlog).

## 7. Tuning for the next cycle

- **Plan for a review round** after the autonomous part: it produced every structural decision; the run produced the mechanical work.
- **Consistency sweep right after any rule change** (found C7 contradicting a card, M3 read as a seeding gate, stale "provisional").
- **Smoke-test what each host loads**, rules included: the Claude Code hook named only `01` and `04` for three cycles.
- **Probe pool**: add vague-subject questions (no project name, no exact terms); keep a few term-anchored ones as controls. Probe
  authorship is still the transform's author (open since cycle 2026-12).
- Cycle 2026-12's tuning list, acted on: headroom at close (yes, 15% rule); checks after every move (yes, per checkpoint); tokens per
  run (yes); calibration pairs (four); deferred backlog (all five files done). Not acted on: independent probe authorship; Cursor has
  no hooks.
- Open backlog: exp16 `CONCLUSIONS.md` (88 KB, next exp16 session); PlanetX / Nezha consolidation (trigger in the hub); promotions that
  need Alex; the Claude Code skill link.

## 8. Instruments

`../harness/cycle-2026-12-16/` holds every script this run changed or added; unchanged ones are in `../harness/cycle-2026-12/`
(`checker.py` there still carries the retired 50 KB catalog budgets: ignore its two catalog size lines).

## 9. Data not kept, and how to rebuild it

- Persona snapshots: `v0` = tag `persona/pre-2026-12-16-switch`; `v8` = tag `persona/2026-12-16-cycle`; later states = the follow-up
  commits. `v1`–`v7` were intermediate steps: every change they made is in `records/ledger/MIGRATION.md` and `waivers.tsv`.
- Claims inventory (4.4 MB): `inventory.py` on a `git archive` of the baseline tag rebuilds it.
- Reports (coverage, checker, section tables): figures quoted above and in `universal/CHANGELOG.md § 2026-12-16`.
