# MIGRATION — cycle 2026-12-16

Disposition of every changed unit per snapshot: migrated (moved verbatim) / corrected / added / archived. Paths relative to `.cursor/rules/memory/`.

## v1 — I1 hygiene + staleness (from v0)
| File | Unit | Disposition |
|---|---|---|
| `projects/ai-tooling/CONTEXT.md` | § Scope operating-model sentence | corrected (staged copies + switchover grant; 2026-09 branch named as history) |
| `projects/ai-tooling/CONTEXT.md` | § Entry points: kit contents, launcher-prompt note, HA method path | corrected |
| `concepts/ai-tooling.md` | HA method path (line 8) | corrected (`concepts/agent-self/`) |
| `SESSION_LOG.md` | living summary routing line | added `CodingTutor/**`, `ai-persona/**` + pointer to the full roster |
| `universal/CODING_PRINCIPLES.md` | `Last updated` | corrected 2026-12-10 → 2026-12-11 (newest dated entry in the file) |

## v2 — I2 MONITORING (from v1)
| File | Unit | Disposition |
|---|---|---|
| `universal/MONITORING.md` | 19 entries (Console input; helper parameters; asking permission; plain-function helper; slice scroll sleeps; status-promotion trigger; concurrent race; arXiv; local tool state; autonomy envelope; banked restart; CIRCUITPY lib tree; scratch-copy fix; unexplained artifact; history rewrite; date beside a figure; chat-only deliverables; size-budget guard; plan in chat) | compacted in place (Observation / Trigger / Action / First observed / Scope kept; every trigger and action kept); each entry's `v0` text migrated verbatim to `MONITORING_ARCHIVE.md § Live text of entries compacted 2026-12-16` |
| `universal/MONITORING.md` | header provenance paragraph; "What goes here / What does not go here" lists | migrated verbatim to `CATALOG_CONVENTIONS.md § MONITORING.md register`; one pointer line left |
| `universal/MONITORING.md` | 6 entries ≤ 1,050 B (index miss, oversolve, OTA slots, hypothesis section, projects blur, hidden folders) | unchanged |
| `universal/CATALOG_CONVENTIONS.md` | title | corrected to name the register |
Result: MONITORING 30,965 → 24,535 B (82% of budget; target 24,000 missed by 535 B — the remaining entries are ≤ 1 KB and already 4-field; a further cut would drop trigger or action detail: diminishing returns). Archive 21,119 → ~40 KB (on demand, no budget).

## v3 — I3 exp16 digest (from v2)
| File | Unit | Disposition |
|---|---|---|
| `projects/circuitpython-exp16-planetx/CONTEXT.md` | Resumption entries 2026-12-10 (wrap-up), 2026-12-10 (night), 2026-12-07/08 digest | migrated verbatim to `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-16)` (newest first) |
| same | § Status digest "Open threads" bullet | migrated verbatim to the same history section; a one-line pointer with its three topics left |
| same | new Resumption entry 2026-12-16 | added: one line pointing at `ZERO_READ_BUG.md`, facts from its § State at 2026-12-16 and next (backlog item "exp16 CONTEXT ... pointer") |
| same | "Older resumption entries" pointer line | corrected to the new cut (before 2026-12-11) |
| `projects/circuitpython-exp16-planetx/CONCLUSIONS.md` | 3 § Unverified rows that say "kept for history only" (BRIGHTNESS 0.05 dispute, C/D connectors, bundle asyncio) | migrated verbatim to `CONCLUSIONS.archive.md § Moved 2026-12-16 — § Unverified rows kept for history only`; pointer added to § Archive |
| same | motor rows with inline mixed status (2026-12-11 … 2026-12-16) in § Unverified | unchanged — parked (P-item): the rows mix `evidence-supported` and `unverified` sub-claims; moving them is the exp16 chat's call |
Result: exp16 CONTEXT 21,019 → 16,895 B (84%; target 16,000 missed by 895 B: the rest is the Entry-points table and the two live resumption entries, all current). CONCLUSIONS 89,250 → 87,918 B (topic split parked).

## v4 — I4 log archives (from v3)
Tool: `scripts/archive_logs.py` (window rule: newest entries that fit ≤ 60,000 B, at least the last two dated entries, cut at a date
boundary; non-dated sub-sections travel with their entry; `## Open Questions`, living summaries and `## Sessions` stay live). Verbatim check:
`scripts/blocks.py` — v0 `##`-block multiset = live + archive, all three files OK.
| File | Unit | Disposition |
|---|---|---|
| `projects/circuitpython-exp16-planetx/SESSION_LOG.md` | 314 of 317 blocks (entries 2026-09-03 … 2026-12-10, incl. the stale `## Current state (2026-10-10)` snapshot) | migrated verbatim, original order, to `SESSION_LOG.archive.md`; pointer line in the preamble. Live keeps 2026-12-15, 2026-12-11, `## Open Questions`: 322,374 → 45,231 B |
| `projects/circuitpython-exp14-display/SESSION_LOG.md` | 6 of 11 blocks (Sessions 1–6, 2026-04-17 … 2026-04-21) | migrated verbatim to `SESSION_LOG.archive.md`; live keeps living summary + Sessions 7–9: 106,908 → 51,304 B |
| `universal/CHANGELOG.md` | 29 of 42 blocks (entries 2026-04-21 … 2026-09-15) | migrated verbatim to `CHANGELOG.archive.md`; live keeps 2026-09-16 onward: 120,874 → 31,968 B |
| central, coding-tutor, ai-tooling `SESSION_LOG.md` | — | unchanged (already within one read) |
Instrument change (logged): `sections.py` resolves `<name>.md § X` also against `<name>.archive.md` (the live file's pointer line names
the archive). With that, section refs unresolved: 75 at `v0`, 75 at `v4`, no new target/section pair.

## v5 — I5 concepts (from v4)
Tool: `scripts/split_concepts.py` (sections move verbatim in hub order; the hub keeps each heading with a one-line stub pointer).
| File | Unit | Disposition |
|---|---|---|
| `concepts/tooling.md` | 3 Cursor concepts (rules discovery, which `.code-workspace`, syntax completion) | migrated verbatim to new `concepts/tooling-cursor.md`; stubs in the hub |
| same | 3 host-testing concepts (pytest invocation, coverage/mutation, board-only imports) | migrated verbatim to new `concepts/tooling-host-testing.md`; stubs |
| same | 2 on-device concepts (restart/reload mechanisms, CIRCUITPY deploy hygiene) | migrated verbatim to new `concepts/tooling-on-device.md`; stubs. Hub 60,869 → 26,745 B |
| `concepts/circuitpython-runtime-performance.md` | 3 measured-timing sections (2026-11-16 bytecode timings, 2026-12-10 strip/ring/wait costs, ulab fades) | migrated verbatim to new `concepts/circuitpython-runtime-timings.md`; stubs |
| same | `@micropython.native` and `@micropython.viper` | migrated verbatim to new `concepts/circuitpython-runtime-native.md`; stub. File 50,485 → 20,741 B |
| `concepts/circuitpython-runtime.md` | 3 hub stubs (native/viper, bytecode timings, ulab) | corrected to point straight at the new files |
| `universal/CODING_PRINCIPLES.md` | card *Before writing or rewriting code on the board's per-frame path…* Evaluate pointer | corrected to the timings file; `DIRECTIVES_INDEX.md` regenerated (unchanged bytes, `--check` OK) |
| `concepts/_INDEX.md` | runtime Topic-files line; new tooling Topic-files line; Strip/ring line and three Candidate-domain lines cut to short lines | full text migrated verbatim to `_INDEX_DETAIL.md` (runtime section; new § Candidate domains). `_INDEX` 19,212 → 17,432 B (87%; target 17,000 missed by 432 B) |

## v6 — I6 guard (from v5)
| File | Unit | Disposition |
|---|---|---|
| `lifecycle-kit/harness/check_budgets.py` | output | added: headroom bytes and percent per file; `low` under `HEADROOM_TARGET` = 15% (hook output unchanged) |
| `00-memory-system.mdc` | § File Architecture; § Maintenance item 7; new item 8 | **staged rule wording (needs Alex)**: table row for log archives; headroom sentence in item 7; item 8 window rule for on-demand logs |
| `universal/MONITORING.md` | § Entry schema | refined: "about 900 B" per entry; fuller text to the archive with a pointer |
| `lifecycle-kit/harness/cycle-2026-12-16/` | new folder | added: this run's instruments + README + probe pool |
| `lifecycle-kit/README.md` | runs line; contents table; checker row | extended |

## v7 — Close (from v6)
| File | Unit | Disposition |
|---|---|---|
| `universal/CHANGELOG.md` | new entry § 2026-12-16 — cycle 2026-12-16 | added |
| `universal/WORKING_STYLE.md` + `_EVIDENCE.md` | cards *Memory maintenance leaves room…*, *Internally iterate a non-trivial plan…*, *Name diminishing returns…* | Last Applied → 2026-12-16; application entries added (counts unchanged, no promotion); header date; index regenerated (`--check` OK) |
| `MAINTENANCE_BACKLOG.md` | 4 items done; 2 new open items (exp16 CONCLUSIONS size; WS/CP headroom) | closed items kept verbatim under § Completed (checkbox ticked) |
| `projects/ai-tooling/SESSION_LOG.md`, `CONTEXT.md` | session entry; resumption entry | added |
| `concepts/ai-tooling.md` | § Memory-maintenance cycle | n=3; additions of this run |
| `SESSION_LOG.md` (central) | Source-of-truth map row for CHANGELOG | names the archive |

## v8 — Review round (from v7; Alex's answers of 2026-12-16)
| File | Unit | Disposition |
|---|---|---|
| `00-memory-system.mdc` | § File Architecture rows WS, CP, DIRECTIVES_INDEX; § Maintenance item 7 | **staged rule wording (Alex agreed to the v6 items; this round's change follows his WS/CP answer)**: catalogs have no file budget and are never read whole; index confirmed as read path; card cap about 1.4 KB; index splits per catalog near its budget |
| `04-multi-project.mdc` | § M5 index paragraph (L23) | **staged rule wording**: provisional → confirmed 2026-12-16; a miss is fixed in the index line (no whole-file fallback) |
| `lifecycle-kit/harness/check_budgets.py` | BUDGETS; catalog lines | WS/CP leave BUDGETS; `CATALOGS` + `CARD_MAX = 1_400` print one card-size line per catalog (hook output unchanged) |
| `universal/MONITORING.md` | *Directive index missed a card* | refined: confirmed; per-miss action is an index-line fix; second miss in a month → backlog review of the index format |
| same | new entry *A vendor's reference code for a misbehaving protocol was read after the board sweep, not before* | added (Alex: P5 is not a second incident; minor learning) |
| `concepts/ai-tooling.md` | directive-index passages | refined: confirmed read path; catalogs off budget; next step per-catalog index split |
| `MAINTENANCE_BACKLOG.md` | WS/CP headroom item | closed (kept verbatim under § Completed, ticked, with the outcome) |
| `SESSION_LOG.md` (central) | living summary index line | "confirmed 2026-12-16" |
| `universal/WORKING_STYLE.md` + `_EVIDENCE.md` | card *When a memory-structure change is foreseeable, try it now…* | reinforced count 1 → 2, Last Applied 2026-12-16, evidence paragraph with Alex's quote; index regenerated (`--check` OK) |
| `universal/CHANGELOG.md` | § 2026-12-16 entry | review-round bullet added |
| `projects/ai-tooling/SESSION_LOG.md` | 2026-12-16 entry | review-round bullet; Open line updated |
| `MAINTENANCE_BACKLOG.md` | exp16 CONCLUSIONS size item | extended: the four-step proposal given to Alex (awaiting his choice) |
