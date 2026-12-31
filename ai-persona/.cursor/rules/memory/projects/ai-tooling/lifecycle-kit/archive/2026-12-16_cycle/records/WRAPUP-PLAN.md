# Wrap-up plan — memory-maintenance cycle 2026-12-16 (+ its 2026-12-18 follow-ups)

**Started:** 2026-12-18 · **Project:** `ai-tooling` (M1: `ai-persona/**`) · **Mode:** draft-plan · **Granted phase:** plan
**Playbook:** `.cursor/skills/experiment-wrapup-to-memory/` (SKILL + `reference.md § Playbook`), adapted below where noted.
**Template:** how cycle 2026-12 was closed: `lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md` + `archive/2026-12_cycle/` (records + raw tar).

## Identity
- Writer of durable memory: this Claude Code chat, **if Alex confirms** (see Q1). Subject: the cycle run, the review rounds, the
  follow-up sessions of 2026-12-17/18 (same chat), and the working folder `ai-notes/2026-12-16_memory-maintenance-cycle/` (= WD).

## Already held (G1 survey) — not re-derived
- Outcome and numbers: `universal/CHANGELOG.md` § 2026-12-16 (cycle) and the three § 2026-12-18 entries.
- Session narrative: `projects/ai-tooling/SESSION_LOG.md` entries 2026-12-16 and 2026-12-18.
- Method concept: `concepts/ai-tooling.md § Memory-maintenance cycle` (n=3 and this run's additions).
- Instruments: `lifecycle-kit/harness/cycle-2026-12-16/` (scripts, README, probe pool); `check_budgets.py`.
- Level-1 already migrated: cards *File knowledge where a cold AI…* (new, established), *Categories form by accumulate-then-split*
  (2), *When a memory-structure change is foreseeable…* (2), three Last-Applied updates. Level-2: MONITORING entry on vendor
  reference code. Rules: `00`/`04` budget and index wording, discoverability test, C7, M3, the `00`/`02` → `10`/`11` split.
- Domain knowledge from the follow-ups: `concepts/planetx-nezha.md`, `microbit-compat.md`, `bpi-bit-s2.md`.

## What is NOT yet held (the wrap-up's content)
1. An organised account of this run for the next cycle: **`archive/2026-12-16_EXPERIMENT-LOG.md`** (sections as in the 2026-12 log:
   at a glance, goals and method, timeline, size trajectory, probes, human decisions, what worked, difficulties and fixes, tuning
   opportunities, reconstructing the data). Includes which of cycle 2026-12's tuning items this run acted on.
2. Process learnings (Level 1/2 candidates, dedup against live cards first, G12):
   - L-a **The review round after an autonomous run produced the structural decisions** (catalog budgets dropped, index confirmed,
     discoverability rule, rule split); the autonomous part produced the mechanical ones. → method concept addition, not a card.
   - L-b **Rule changes need a self-consistency sweep right after** (today's sweep found C7 contradicting a card, M3 conflated with
     seeding, stale "provisional" text). → add as a step to the method concept and `lifecycle-kit/README.md § How to repeat`.
   - L-c **A smoke test must cover what each host actually loads**, not only the memory read order (the Claude Code hook never named
     `00`/`02`; three cycles missed it). → method concept + MONITORING-style check in the kit README.
   - L-d **Vague-subject probes are the informative probe type** (no project name, no exact terms): reach and correctness answered
     the discoverability question that the 13 term-anchored cycle probes saturated on. → `concepts/ai-tooling.md § Cold-AI retrieval
     probes` refinement; probe pool note in the kit.
   - L-e **In-session cron + `caffeinate` is the working way to schedule a local run** (cloud tasks cannot see local or uncommitted
     files). → method concept, one line.
   - L-f **Snapshots no longer need an archive**: the baseline and the result are git tags; interim snapshots `v1`–`v7` carry no
     insight beyond `ledger/MIGRATION.md`. → kit README (archive policy).
3. A stale instruction found while planning (Q1): the skill says a Claude Code chat is **compiler-only** (must not write
   `.cursor/rules/`), while this workspace's operating model since the Stop hook has Claude Code write persona memory live
   (global `CLAUDE.md`, `04`). → fix the skill's Claude Code section after Alex decides.

## Retain vs drop (G7; Alex: interim personas only if they carry insight)
| WD item | Size | Decision | Why |
|---|---|---|---|
| `personas/v0` … `v11` | 59 MB | **drop** (not archived) | `v0` = tag `persona/pre-2026-12-16-switch`, `v8` = tag `persona/2026-12-16-cycle`, `v9`–`v11` are check copies of the post-switch states, committed as `b5fec4e`, `40282da`, `e6f73c2`; `v1`–`v7` are steps whose every change is in `ledger/MIGRATION.md` + `waivers.tsv` |
| `ledger/inventory.jsonl` | 4.4 MB | **drop** | regenerable: `inventory.py` on tag `v0` |
| `reports/*` | 220 KB | **drop**, keep numbers in the log | figures are quoted in the log and CHANGELOG |
| plan v1.0/v1.1, sweep, KICKOFF, HEARTBEAT, RESUME, SWITCHOVER-REVIEW/-KICKOFF, MIGRATION, waivers, probes pool/results/answers | ~75 KB | **archive verbatim** to `archive/2026-12-16_cycle/records/` | evidence the log cites; KICKOFF + SWITCHOVER-KICKOFF are the templates for an unattended run |
| `work/mon_compact*.md`, hook backup, `foldin/` (empty patch), `staging/README.md` | small | hook backup: keep in records; rest drop | the compaction drafts are in MONITORING_ARCHIVE; the patch was empty |
| `scripts/` | 100 KB | **drop** | already in `harness/cycle-2026-12-16/` (check equal before cleanup) |

No raw tarball this time (cycle 2026-12 kept 1.4 MB): adaptation justified by git tags covering every snapshot that matters.

## Phases
| Phase | Grant | Durable writes |
|---|---|---|
| plan (this file) | your `/experiment-wrapup-to-memory` | none |
| stage + migrate (merged; adaptation) | **needs your go** | `archive/2026-12-16_EXPERIMENT-LOG.md`, `archive/2026-12-16_cycle/`, L-a…L-f into `concepts/ai-tooling.md` + kit README, skill fix (Q1), log lines; one commit |
| cleanup-prep | after migrate | none: a dry-run script for you to delete WD (`06`), with the inbound-reference sweep |

Merging stage and migrate is the adaptation: the content is small, every target file is named above, and git makes the migrate one
revertible commit; a separate staging tree would only copy the same text twice. Caps: one extraction pass over WD + this chat's
records (bounded, fully read); aggregation stops when a pass adds nothing to L-a…L-f; cap 2 passes.

## Questions for Alex
- **Q1 — answered 2026-12-18**: Alex: "this is outdated now. In practise, I have switched to Claude Code as maintainer of the personality." Skill rewritten (maintainer chat writes; compiler mode only for a chat outside the workspace). Original question: May this Claude Code chat write the wrap-up into persona memory (as it has all along), and should the skill's "Claude Code
  is compiler-only" section be rewritten to match that? Recommended: yes to both.
- **Q2** Go for the merged stage+migrate phase as listed? Recommended: yes.
