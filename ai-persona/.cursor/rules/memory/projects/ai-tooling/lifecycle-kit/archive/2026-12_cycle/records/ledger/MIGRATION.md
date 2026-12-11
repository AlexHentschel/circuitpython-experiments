# MIGRATION ledger — cycle 2026-12

One row per unit moved, abstracted, merged, corrected or dropped. Dispositions: **migrated** (moved verbatim) · **abstracted** (card
wording tightened; full v0 text kept beneath in the evidence entry) · **merged** (see merge table) · **corrected** (source named; waiver
id in `waivers.tsv`) · **archived** (moved verbatim to an archive sibling) · **dropped-low-sensitivity** (reason).
Never dropped: behaviour, Alex feedback, the sole instance of a grounding fact.

## I1 — hygiene + staleness

| Unit | From (v0) | To | Disposition | Note |
|---|---|---|---|---|
| WS header provenance chain + pointer | WS L3, L5 | CHANGELOG § 2026-12-09 | migrated | header now `Last updated: 2026-12-09.` + pointer |
| CP header provenance chain (4.7 KB) + pointer | CP L3, L5 | CHANGELOG § 2026-12-09 | migrated | same |
| WS scope legend `[project]` row | WS L22 | CHANGELOG § 2026-12-09 | corrected | named exp14 only; memory is multi-project since 2026-06-14 |
| WS *Re-read before editing* row split by a blank line | WS L100–102 | same file, one row | migrated | table repair; count 10 now on the row |
| CP L62 row without closing pipe; 9 blank lines inside the CP table | CP L62–96 | same file | migrated | rows from L63 on now render inside the table |
| BY_PATTERN orphaned row | BY_PATTERN L18 | same file | migrated | blank line removed |
| WS *cold-AI write-time gate* status | WS L49 | same row, `(experimental)` prefix | corrected | Notes record status `(experimental)` with an unmet promotion bar; `status_changes.tsv`; parked P1 |
| WS § Hypothesis-test directives (empty since 2026-09-07) | WS L141–162 | pointer paragraph in WS; full text CHANGELOG § 2026-12-09; MONITORING *Hypothesis-test section unused* | abstracted | its own watch-for (unused across 3+ structural decisions → MONITORING deferral) |
| MONITORING: exp14 font swap; `str.translate` verification; 09 Attempt 4 | MONITORING L78, L92, L113 | `MONITORING_ARCHIVE.md` | archived | retention rule: stale (no recurrence across 3+ sessions of active work in the domain); reasons per entry |
| MONITORING: MicroPython perf-guidance promotion trigger | MONITORING L71 | `MONITORING_ARCHIVE.md` | archived | trigger fired and actioned (`const()`, native/viper concepts exist) |
| MONITORING header date | MONITORING L3 | same | corrected | 2026-09-27 → 2026-12-09 + archive pointer |
| Central SL living summary: reachability (struck-through), Bamboo-Lamp history, retrieval confirm, corpus ingest, project status pointers | SL L18–35 | CHANGELOG § 2026-12-09; current-state paragraphs in place | abstracted | reachability now names Claude Code (hook + `/wake`); project status → roster |
| Central SL resolved OQ-MP-1..3 + notes on open mandates | SL L232–257 | CHANGELOG § 2026-12-09 | migrated | DN-MP-1 stays, "revisit due" (6 projects) — parked P3 |
| Roster cells: exp14/exp15/bamboo status + last-touched; coding-tutor, exp16, ai-tooling last-touched; exp16 status narrative | `projects/_INDEX.md` | same (v0 cells in CHANGELOG § 2026-12-09) | corrected | source: newest dated entry of each project `SESSION_LOG.md` |
| exp14 CONCLUSIONS header | L3 | CHANGELOG § 2026-12-09 | corrected | date → newest finding 2026-06-11 |
| Rule wording: `00` loading sentence; `COLLABORATOR_GUIDE` Claude Code bullet; `02` seeded-domain list + `sensors` | rules | staged | corrected | SWITCHOVER-REVIEW § Staged |

## I2 — cards + evidence

| Unit | From (v0) | To | Disposition | Note |
|---|---|---|---|---|
| 58 WS directive rows | `WORKING_STYLE.md` tables | cards in place; full Direction + Notes → `WORKING_STYLE_EVIDENCE.md` (heading = title) | abstracted | card text: `work/i2/cards_01..05.txt`; Alex-stated rows (abbreviations, line length, commit format, date check, `working-docs/`) kept verbatim except agent meta-notes |
| 61 CP directive rows | `CODING_PRINCIPLES.md` table | cards in place; full text → `CODING_PRINCIPLES_EVIDENCE.md` | abstracted | card text: `work/i2/cards_05..10.txt`; Alex quotes on cards kept verbatim (CP *Library code carries no logic…* 2026-12-09 rationale) |
| Notes column | both catalogs | Siblings column (≤ 3 titles detected from the row text) | migrated | evidence pointer is one header note per file |

## I3 — consolidation (merge table)

| Absorbed directive | Into | Counts (v0 → card) | Disposition | Note |
|---|---|---|---|---|
| CP *Examples in student-facing docstrings and READMEs use named, simple functions…* (`[user]`, 0) | CP *A teaching-library example shows each core case as a named function…* | 2 + 0 = 2; Last Applied 2026-10-02 | merged | same claim (student examples = named simple functions, no lambda); act cues of both on the card |
| CP *Docs are self-contained: state a rule or list the cases in place…* (`[user]`, 0) | CP *Function and method docstrings should be self-contained* | 4 + 0 = 4 | merged | one principle (answer at the reading site); enumerate-the-cases cue kept |
| CP *Match an existing class's behavior unless matching it is cumbersome* (`[user]`, 1) | CP *A similar component uses the existing API shape* | 3 + 1 = 4; Last Applied 2026-12-08 | merged | second component mirrors the first in names *and* behavior |
| CP *A class docstring describes what the object is and its limits…* (`[user]`, 0) | CP *A lower-level (building-block) method's docstring says what it does…* | 0 + 0 = 0 | merged | same rule (describe the thing, not who calls it) at class vs helper level |
| WS *Name the runtime before treating an import or doc as evidence* (`[user]`, 1) | CP *Cross-runtime citations require a grounding note* | 2 + 1 = 3 | merged (after move) | CP card already carried the full rule; WS card said "full citation rule: CP" |

Placement moves (I3): WS *Library primitives do not bake convenience operations…* → CP (after *Primitive convenience…*; code shape);
WS *Before writing or rewriting code on the board's per-frame path…* → CP (after *Take a hot-path saving of about 1%…*); CP *Fix a slip in
the user's edit…* → WS § Code Editing (after *Re-read the current file state…*; editing behaviour). Evidence entries moved with them;
a stub heading stays in the source evidence file. Unmerged by rule (different scope tags; absorbing into a `[universal]` card would
promote): WS *Library primitives…* `[user]` vs CP *Primitive convenience…* `[universal]` (cross-linked siblings); CP *Fix a slip…*
`[user]` vs WS *Re-read…* `[universal]`; WS § Problem-Specific `[task]` row vs WS *Reflect explicitly…* `[universal]` (P5). Unmerged as
unclear: WS *Line length 120-160* vs CP *Comments and documentation target 120–140; soft-cap ~160* (numbers differ; Alex's words in both — P7).

Other I3 units: WS header conventions (abstraction, importing, status notation) + WS § Retention and Evaluation + CP schema, § Purpose
and § Retention → new `universal/CATALOG_CONVENTIONS.md` (verbatim; provisional, watch-for in its header), pointers left in both catalogs.
MONITORING: 5 longest live entries compacted (Observation / Trigger / Action) with the full entries verbatim in `MONITORING_ARCHIVE.md
§ Full text of compacted live entries`. Card bodies tightened again (≈ 40 cards; sibling labels ≤ 6 words).

## I4 — concepts

| Unit | From (v0) | To | Disposition | Note |
|---|---|---|---|---|
| Concept lines > 200 chars | `concepts/_INDEX.md` | same (one line each) + `concepts/_INDEX_DETAIL.md` | moved verbatim | full lines kept in the detail file |
| Runtime § Memory and allocation | `concepts/circuitpython-runtime.md` | `concepts/circuitpython-runtime-memory.md` | moved verbatim | hub keeps stub headings |
| Runtime § asyncio | same | `concepts/circuitpython-runtime-asyncio.md` | moved verbatim | hub keeps stub headings |
| Runtime § bytecode / `.mpy` / performance | same | `concepts/circuitpython-runtime-performance.md` | moved verbatim | 40 KB; split deferred to backlog |
| Runtime § language / module gaps | same | `concepts/circuitpython-runtime-language.md` | moved verbatim | hub keeps stub headings |
| Topic-file edges | `concepts/_RELATIONS.md` | same | edited (links) | |
| WS/CP card refs to runtime sections | WS, CP cards | same | edited (links) | point at the topic files |

## I5 — exp16 digest

| Unit | From (v0) | To | Disposition | Note |
|---|---|---|---|---|
| Resumption entries before 2026-12-07 | exp16 `CONTEXT.md` | exp16 `CONTEXT.history.md` | moved verbatim | pointer line left in § Resumption point |
| Resumption entry 2026-12-07 | exp16 `CONTEXT.md` | digest in place; full text in `CONTEXT.history.md` | digested + moved verbatim | |
| Dated review sections + § Invalidated | exp16 `CONCLUSIONS.md` | exp16 `CONCLUSIONS.archive.md` | moved verbatim | pointer names each moved section |

## I6 — guard + planning

| Unit | From (v0) | To | Disposition | Note |
|---|---|---|---|---|
| Size budgets | — | `00-memory-system.mdc § Maintenance` item 7 (staged) | added | waiver-free (new text) |
| Read-order summary + health check | `00 § Active Retrieval` | same (staged) | corrected / extended | waivers ab416792fadb, 4b0849d7f7f0 |
| M5 health check | `04 § M5` | same (staged) | extended | waiver de84b12ea2d1 |
| Budget checker | — | `projects/ai-tooling/lifecycle-kit/harness/check_budgets.py` + README row | added | stdlib; `--hook` mode |
| SessionStart hook | outside repo | `WD/outside-repo/hooks/ai-persona-session-start.sh` (staged copy) | edited | installed at switchover only |
| Flexible-plans reference | `reference/flexible-plans-for-ai-execution.md` | same | extended | + loop bounds, recoverability-keyed defaults, both-levels learning, end-of-planning path + kickoff shape (from HA `14`); `reference/_INDEX.md` row |
| Applications of WS *Flexible-plan layered commitment* + *Internally iterate a non-trivial plan* | — | `WORKING_STYLE_EVIDENCE.md` entries; card Last Applied 2026-12-09 | added | counts unchanged; no promotion |

## Close — nav sweep, learnings, records

| Unit | From (v0) | To | Disposition | Note |
|---|---|---|---|---|
| References to WS § Retention | `01` (staged), MONITORING ×2, exp14 SESSION_LOG, `reference/_INDEX.md`, `CATALOG_CONVENTIONS.md` | `CATALOG_CONVENTIONS.md § Retention and Evaluation` | re-pointed | CHANGELOG / evidence history left as written |
| exp16 SESSION_LOG ref to `CONCLUSIONS.md § 2026-10-17` | same | `CONCLUSIONS.archive.md § 2026-10-17` | re-pointed | |
| MONITORING action "Notes column of the entry" | MONITORING | evidence entry in `CODING_PRINCIPLES_EVIDENCE.md` | re-pointed | waiver |
| New-file nav | — | `00 § File Architecture` (staged) + central SoT map + living summary | added | |
| Reinforcement routing | `03` item 1 (staged), Stop hook + `/wake` (outside-repo staged), in-AP skills `experiment-wrapup-to-memory`, `memory-light` | same | edited | incident → `*_EVIDENCE.md` |
| MONITORING *Cold-AI discoverability probes* | `MONITORING.md` | `MONITORING_ARCHIVE.md` + concept `concepts/ai-tooling.md § Cold-AI retrieval probes` + `_INDEX` line | resolved + promoted | second run confirmed |
| Guard gap observation | — | MONITORING *The size-budget guard is automatic only in Claude Code* | added (L2) | |
| Cycle instruments | `WD/scripts`, `WD/probes/pool.json` | `projects/ai-tooling/lifecycle-kit/harness/cycle-2026-12/` + README | copied | generic tools only; transforms stay in WD |
| Cycle record | — | `CHANGELOG.md § 2026-12-09 — cycle 2026-12`; `MAINTENANCE_BACKLOG.md`; ai-tooling SESSION_LOG / CONTEXT | added / updated | backlog item status waivers |

## Review round (2026-12-09, `v8`)

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| WS `[task]` card *Exp16: every planning and execution checkpoint…* | `WORKING_STYLE.md § Problem-Specific` | `WORKING_STYLE_EVIDENCE.md § Retired` | archived | P5; waiver ca376c1fca23; count 2 kept, not merged |
| WS *Internally iterate a non-trivial plan* | card `(experimental)` | card `established` | corrected | P8; waiver c32639a8b100; `status_changes.tsv` |
| CP evidence pointers to `WORKING_STYLE.md § Retention` (4) | — | `CATALOG_CONVENTIONS.md § Retention and Evaluation` | corrected | waivers f1a9122b11ab, 859ad4c98f7c, 4240e74f7413, 6a208cad2a02 |
| exp16 `CONTEXT.md` pointer to `plan/reflection-cadence.md` | `CONTEXT.md` | — | corrected | P5; file gone; waiver 71518166dbbd |
| `mandates/multi-project.md` line 196 path | `memory/WORKING_STYLE.md` | `memory/universal/WORKING_STYLE.md` | corrected | waiver 041bfec448a8 |
| HA paths (launcher prompt, wrap-up skill reference) | `concepts/authoring/` | `concepts/agent-self/` | corrected | text changed in a pointer only |
| skill pointers `00 § The cold-AI test` (3) | `00-memory-system.mdc` | `04-multi-project.mdc § Cold-AI write gate` | corrected | |
| Method concept | — | `concepts/ai-tooling.md § Memory-maintenance cycle` + `_INDEX` line | added | P9 |
| Retirement rule | — | `CATALOG_CONVENTIONS.md` | added | |
| WS budget | 45 KB | 50 KB | corrected | P6; `00` item 7, `check_budgets.py`, checkers |
| Line-length scope note (P7) | — | WS + CP evidence entries for the two line-length directives | added | `v9`; Alex quote verbatim; counts unchanged |

## Fold-in (2026-12-09, `v9` → `v10`)

Live patch `foldin/live-since-d2f592f.patch` (9 hunks, `foldin/HUNKS.tsv`) and staged entries S1–S14
(`staging/entries/2026-12-09_cycle-2026-12-review.md`). Log: `foldin/LOG.md`.

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| Live: class rename `PlanetXRainbowRing` → `RainbowRing` (H01–H05) | live `_INDEX.md`, `led-driving.md`, exp16 `CONCLUSIONS.md` / `CONTEXT.md` | `_INDEX_DETAIL.md`, `led-driving.md`, `CONCLUSIONS.md`, `CONTEXT.md`, `CONTEXT.history.md` | corrected | 9 waivers ("class renamed"); the `CONTEXT.md` 2026-12-07/08 digest renamed too (derived) |
| Live: exp16 resumption entry "2026-12-09 (evening) — API names" (H05) | live `CONTEXT.md § Resumption point` | `CONTEXT.md § Resumption point`, top | migrated | budget escalation E2 |
| Live: two exp16 session entries 2026-12-09 night / evening (H06) | live `SESSION_LOG.md` | same file, same position | migrated | |
| Live: CP "Last updated" head entry (H07) | live CP header | `universal/CHANGELOG.md § From CODING_PRINCIPLES.md header` | migrated | 1 waiver (old head is now the first "Prior:") |
| Live: CP *A shared name lives in the module whose scope matches the name…* (H08) | live CP row | CP card (first row) + `CODING_PRINCIPLES_EVIDENCE.md` entry | migrated | new card; budget escalation E1 |
| Live: *Before writing or rewriting code on the board's per-frame path…* reinforcement 2 (H09) | live WS row | CP card (moved WS → CP in the cycle) + CP evidence Notes | migrated | count delta +1 (1 → 2), Last Applied 2026-12-09 |
| S1 method bullet | staged entry | `concepts/ai-tooling.md § Memory-maintenance cycle`, Additions | corrected | staged text said "`git apply` for files the cycle did not reshape"; the fold-in grant forbids `git apply` (it writes the live tree), so the bullet says `patch -p1 -d <candidate>`; "first run at the 2026-12 switchover" → first run = this fold-in; S14 sentence merged in |
| S2 staging concept + `_INDEX` line | staged entry | `concepts/ai-tooling.md § Concepts` + `concepts/_INDEX.md` | migrated | |
| S3 tiered delegation | staged entry | WS card *Every subagent plan…* Act + evidence | migrated | count unchanged |
| S4, S5 new WS cards | staged entries | WS § Workflow & Artifacts (end) + WS evidence entries | migrated | `established` (S8 rule), count 1 each |
| S7, S13 evidence notes | staged entries | WS evidence entries | migrated | |
| S8 status rule | staged entry | `CATALOG_CONVENTIONS.md`, both **Status notation** items | migrated | target re-read: the WS item sits under § From `WORKING_STYLE.md` header (line 13), the CP item under § From `CODING_PRINCIPLES.md` (line 35), not under the § Retention headings the entry named |
| S9, S10 promotions (5 cards) | `experimental` | `established` | corrected | `status_changes.tsv`; 6 waivers (prefix in Direction text); S10 counts +1 |
| S11 DN-MP-1 decision | staged entry | `projects/_INDEX.md` heading, central SoT row, `MONITORING.md` new entry, backlog item → Completed | migrated | SoT row keeps the six-project list |
| S12 P1 / P2 | staged entry | `status_changes.tsv` reason; WS evidence *Do not mutate…* Notes | corrected | 1 waiver |
| S6, S14 session-log bullets | staged entries | `projects/ai-tooling/SESSION_LOG.md` 2026-12-09 executed entry | migrated | |

## Fold-in follow-up (2026-12-09, `v10` → `v11`, Alex's answer on the coding-rules budget)

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| `CODING_PRINCIPLES.md` size limit | 45 KB | 50 KB | corrected | Alex chose "raise the limit"; `00-memory-system.mdc § Maintenance` item 7, `check_budgets.py`, both `checker.py` copies |
| New WS card *Memory maintenance leaves room for the persona to learn…* | Alex, 2026-12-09 | WS § Workflow & Artifacts + evidence entry | added | `staging/entries/2026-12-09_foldin.md` S4 |
| Headroom sentence | — | `concepts/ai-tooling.md`, *Size budgets* Additions bullet | added | same source |

## Fold-in follow-up 2 (2026-12-09, `v11` → `v12`, Alex: declutter the exp16 summary; keep rule context)

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| exp16 `CONTEXT.md` status headline + open threads (as of 2026-11-22 / 09-29) | `CONTEXT.md` status digest | `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-09)` | archived | shorter current versions stay in `CONTEXT.md` |
| exp16 entry-point rows *Stage 3 test script*, *Deploy-to-board scripts* | `CONTEXT.md § Entry points` | same history section | archived | Stage 3 row corrected: "re-run pending" → passed on the board 2026-11-27; deploy row keeps scripts, Run Task, `cpfiles.txt` inline-comment trap |
| exp16 2026-12-07/08 digest | `CONTEXT.md § Resumption point` | same history section | archived | condensed version stays (Alex-edits rule, settled wording, brightness, `_place`, open comment, manifest); direction-pair remark corrected to the shared pair |
| WS headroom card Act | — | + "never shorten away context…; a project summary may be decluttered" | added | staged S5 |

## Fold-in follow-up 3 (2026-12-09, `v12` → `v13`, Alex: watch-list limit 30 KB)

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| `MONITORING.md` size limit | 25 KB | 30 KB | corrected | `00 § Maintenance` item 7, `check_budgets.py`, both `checker.py` copies |
| Fold-in chat's staged S1 (session log), S2 (monitoring), S3 (new WS card *A message to the human stands on its own…*) | `staging/entries/2026-12-09_foldin.md` | `projects/ai-tooling/SESSION_LOG.md`, `MONITORING.md`, WS § Communication Style + evidence | migrated | all entries of both staging files now folded |

## Directive-index experiment (2026-12-10, `v13` → `v14`, Alex's delegated experiment; log `index-experiment/LOG.md`)

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| Directive index | — | `universal/DIRECTIVES_INDEX.md` (118 lines, 16,824 B) + generator `projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py` | added | derived from the cards; no card text changed |
| Session-start read order | `04 § M5` steps 1–2: WS whole; CP whole for code work | index + WS header lines; matching cards by line; CP cards via the index | corrected | `provisional` + watch-for; 2 waivers (the replaced M5 lines); `00 § Active Retrieval` summary in step |
| Budgets | `00 § Maintenance` item 7, `check_budgets.py`, both `checker.py` copies | + `DIRECTIVES_INDEX.md` ≤ 20 KB; WS / CP stay 50 KB (fallback) | corrected | |
| Regeneration duty | — | WS / CP header line 5, `CATALOG_CONVENTIONS.md` reading note; staged Stop hook | added | SessionStart hook warns when stale |
| Watch entry | — | `MONITORING.md` *Directive index missed a card* | added | |
| Finding | — | `concepts/ai-tooling.md` § *Generated directive index instead of whole-catalog reads* + `_INDEX` line | added | `evidence-supported` (n=1) |
| Records | — | `CHANGELOG.md § 2026-12-10 — directive index`; `projects/ai-tooling/SESSION_LOG.md` 2026-12-10; `CONTEXT.md` instruments line | added | |
| Staged hooks / `/wake` | `v13`-staged copies (backup: `index-experiment/outside-repo-v13-staged/`) | `outside-repo/` updated, diffs regenerated vs originals (sha256 OK) | corrected | installed only at switchover |
| `00 § File Architecture` row for the index | — | — | parked | P10 in `SWITCHOVER-REVIEW.md` |


## Fold-in follow-up 4 (2026-12-10, `v14` → `v15`, Alex's answer on P10; staged entries pending after the experiment; log `foldin/LOG.md § v15`)

| Unit | From | To | Disposition | Note |
|---|---|---|---|---|
| `00 § File Architecture` row for the index | — | row `memory/universal/DIRECTIVES_INDEX.md` (generated, `provisional`, read at session start, regenerate after a card edit) | added | P10; Alex 2026-12-10: "It is fine to add a new nindex." |
| WS card *When a memory-structure change is foreseeable, try it now as a reversible, measured experiment…* | staged `2026-12-09_foldin.md` S6 | `WORKING_STYLE.md § Workflow & Artifacts` (count 1, Last Applied 2026-12-10) + evidence entry with the experiment's result | added | `experimental` |
| WS card *Name diminishing returns when they set in, and tell the human* | count 1, 2026-12-09 | count 2, 2026-12-10; Reinforcement 2 in the evidence entry | corrected | staged exp16 S3, retargeted from *Spend human time…* (the source sentence is this card's) |
| exp16 strip `render_pattern` plan | staged exp16 S1 | exp16 `SESSION_LOG.md` 2026-12-10 entry; `CONTEXT.md` resumption line + entry-points row | added | "tracked" → "in the repo's `Notes/`" (file not committed yet) |
| MONITORING *A requested plan stayed in chat and gitignored notes…* | staged exp16 S2 | `MONITORING.md` | added | |
| ai-tooling `SESSION_LOG.md` 2026-12-10 "Open" bullet | open | answered | corrected | |
| `DIRECTIVES_INDEX.md` | 118 lines, 16,824 B | 119 lines, 16,964 B | regenerated | `--check` up to date; `verify_index.py` 0 mismatches |
