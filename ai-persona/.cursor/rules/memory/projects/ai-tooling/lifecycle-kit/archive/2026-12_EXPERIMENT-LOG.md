# Experiment log — memory-maintenance cycle 2026-12 (incl. the directive-index experiment)

Read-only record for later maintenance runs and for anyone studying how this persona's memory is maintained: what was done, what was
measured, what worked, what was hard, and what to tune next. Self-contained; the verbatim working records and the raw data are in
`2026-12_cycle/` next to this file (map: `2026-12_cycle/README.md`). The prior run's log is `2026-09_EXPERIMENT-LOG.md`.

**Maintained section:** § 9 *After adoption* is the running record of the directive index in daily use. Append to it whenever a
session sees the index miss a card, or sees a stale index line (the action in `../../../../universal/MONITORING.md` *Directive index
missed a card*). Everything above § 9 is closed.

## 0. At a glance

| | |
|---|---|
| Dates | 2026-12-09 15:06 (planning earlier that day) → 2026-12-10 (switchover) |
| Executor | Claude Code (Opus), several chats in sequence: planning, cycle execution, review round, fold-in, index experiment, switchover |
| Human | Alex: decided scope and methods up front, answered parked questions, granted execution, fold-in, experiment and switchover separately |
| Trigger | a session start on 2026-12-09 read only the first half of `WORKING_STYLE.md` (123 KB) and `CODING_PRINCIPLES.md` (127 KB): directives that are not read cannot fire |
| Primary target | every always-read file reads whole in one Read call, with no loss of any directive, count, status, date, incident or quote, and a guard against regrowth |
| Baseline / result | commit `d2f592f` → switch commit `f646242` (tag `persona/2026-12-cycle`; rollback tag `persona/pre-2026-12-switch`), records commit `163a719` |
| Snapshots | 17 full copies `v0`–`v16`, all KEEP (none discarded); every one rebuilds from git (§ 11) |
| Fidelity | 6,948 baseline items (119 directives with count / status / Last Applied, incidents, Alex quotes, factual sentences) found by content in `v16`; 48 changed on purpose, each with a reason |
| Probes | 126 subagent runs: 90 in the cycle (80 Haiku, 10 Sonnet), 36 in the index experiment; no correctness regression at any step |
| Outcome | session-start catalog reads 252 KB → 21 KB (+ opened cards); all six size budgets met with headroom; the persona went live 2026-12-10 |

## 1. Goals, constraints and method

- Targets (fixed in the plan): (1) the session-start read order runs in full, each file whole, under per-file budgets; (2) Alex's scope
  words: "apply staleness sweeps across the persona, consolidate bloat, fix incorrect aspects, add missing cross links"; (3) zero durable
  loss; (4) a guard against silent regrowth; (5) the high-assurance persona's adaptive-planning discipline becomes part of this persona.
- Constraints: work on copies only (`v(k)` = copy of `v(k-1)`, never edit a prior copy, no deletions); no live edit, no git write and no
  install before a separate switchover grant; the destructive-operations rule and the grant ledger byte-identical at the end; no
  invented incidents or counts; a count never decreases except by a logged merge (summed); no `[universal]` promotion by the executor;
  Alex's verbatim wording never reworded.
- Method: the high-assurance persona's maintenance-cycle method, referenced, not copied (this persona's adaptation:
  `../../../../concepts/ai-tooling.md § Memory-maintenance cycle`). Per iteration: copy → fresh look → change list → apply with the
  migration ledger in lockstep → measure → KEEP or discard → checkpoint (observe / evaluate / revise / criteria gate) in a heartbeat file.
- Zero loss by construction: a claims inventory and a coverage checker were written before the first transform and frozen (bug fixes
  logged), so the transform never verified itself. Intentional text changes are waivers, one reason per item.
- Plan quality: three plan versions; v1.1 → v1.2 was one lens sweep with the high-assurance plan-authoring rule (general audit, autonomy
  hardening, self-monitoring, loop bounds, failure defaults). Notes: `2026-12_cycle/records/reviews/sweep-1__v1.1-to-v1.2.md`.

## 2. Timeline

| Step | Snapshot | What changed | Verdict, key numbers |
|---|---|---|---|
| Plan v1.0 → v1.2 | — | diagnosis with measured sizes; Alex's up-front decisions; one lens sweep | execution granted |
| I0 Prep | `v0` | `git archive d2f592f`, digest, instruments, inventory (6,948 items), probe pool (16, keys verified on `v0`) | 6 of 7 budgets over; 15 table defects; 211 unresolved refs (baseline) |
| I1 Hygiene + staleness | `v1` | table repairs, header provenance → CHANGELOG, stale entries, incorrect statements, cross-links | KEEP; tables 15 → 0; MONITORING 32.5 → 28.2 KB |
| I2 Cards + evidence | `v2` | each directive → card (title, Goal / Evaluate / Act, scope, count, Last Applied, siblings); full text + notes verbatim in `*_EVIDENCE.md` | KEEP; WS 124 → 54 KB, CP 122 → 51 KB; probes 8/8 → 8/8 |
| I3 Consolidation | `v3` | 5 merges (same scope only), 4 placement moves, conventions → `CATALOG_CONVENTIONS.md`, MONITORING compacted (full text archived), ~40 card trims | KEEP; WS 45.0, CP 44.2, MON 24.2 KB; probes 6/6 → 6/6 |
| I4 Concepts | `v4` | `concepts/_INDEX.md` one line per concept (full lines in `_INDEX_DETAIL.md`); `circuitpython-runtime.md` split into 4 topic files, hub keeps stub headings | KEEP; `_INDEX` 28.4 → 16.8 KB; probes 6/6 → 6/6 |
| I5 exp16 digest | `v5` | exp16 `CONTEXT.md` digest + verbatim `CONTEXT.history.md`; `CONCLUSIONS.md` + `CONCLUSIONS.archive.md` | KEEP; CONTEXT 55.0 → 19.9 KB; probes 5/5 → 5/5, Haiku tokens +19% |
| I6 Guard + planning | `v6` | budgets in the always-on rules, `check_budgets.py`, SessionStart-hook size warning (staged); planning reference refreshed | KEEP |
| Close | `v7` | navigation sweep, section-reference check (new), full probe sweep `v0` vs `v7`, backlog, changelog, learnings | KEEP; probes 15/15 → 15/15 |
| Review round | `v8`, `v9` | Alex's answers P4–P9 applied; reference repair; line-length scope note | KEEP |
| Staging set up | — | learnings from other chats go to a staging folder during the maintenance window (§ 6) | — |
| Fold-in | `v10` | live edits since the baseline (9 hunks, 7 files) + 14 staged learnings | KEEP; two files over budget by 26 B and 456 B → escalated |
| Follow-ups | `v11`–`v13` | CP budget 45 → 50 KB + headroom card; exp16 CONTEXT decluttered (old text moved verbatim); MONITORING budget 25 → 30 KB; self-contained-messages card | KEEP |
| Index experiment | `v14` | generated one-line index of both catalogs replaces the whole-catalog reads at session start (§ 5) | KEEP (provisional); 16/16 vs 15.5/16 |
| Follow-up | `v15` | index row in the file overview (Alex); experiment-first card; exp16 planning chat's staged entries | KEEP |
| Switchover | `v16` | one late staged entry; mirror without deletions; commit + tags; hooks and `/wake` installed; smoke test | live 2026-12-10 |

## 3. Size trajectory (bytes; budget = the limit at the end)

| Snapshot | WS | CP | MONITORING | concepts `_INDEX` | directive index | exp16 CONTEXT |
|---|---|---|---|---|---|---|
| budget | 50,000 | 50,000 | 30,000 | 20,000 | 30,000 (20,000 until 2026-12-10) | 20,000 |
| `v0` | 125,525 | 127,004 | 32,483 | 28,399 | — | 55,029 |
| `v1` | 124,317 | 122,479 | 28,229 | 28,399 | — | 55,029 |
| `v2` | 54,369 | 50,993 | 28,229 | 28,399 | — | 55,029 |
| `v3` | 44,984 | 44,200 | 24,175 | 28,399 | — | 55,029 |
| `v4`–`v6` | 44,995 | 44,214 | 24,175 | 16,764 | — | 19,889 (from `v5`) |
| `v7` | 44,995 | 44,214 | 23,634 | 16,969 | — | 19,889 |
| `v8`/`v9` | 44,373 | 44,214 | 23,634 | 17,179 | — | 19,851 |
| `v10` (fold-in) | 45,416 | 45,026 | 24,372 | 17,382 | — | 20,456 |
| `v13` | 46,832 | 45,026 | 25,077 | 17,382 | — | 17,830 |
| `v14` | 47,063 | 45,257 | 26,044 | 17,625 | 16,824 | 17,830 |
| `v16` (live) | 47,745 | 45,257 | 26,961 | 17,625 | 16,964 | 18,215 |

Central `SESSION_LOG.md` living summary + source-of-truth map: 12,868 → 10,410 (budget 12,000). Cards: 119 directives at `v0` →
119 cards at `v16` (−5 merges, −1 retired, +6 new). Evidence files: WS 125 KB, CP 132 KB at `v2` (on demand, no budget).

Session-start catalog bytes: `v0` 252.5 KB (both catalogs whole; only half was read in practice) → `v13` 46.8 KB (+45.0 KB for code
work) → `v14` 20.7 KB (index + WS header lines 1–36) + ~0.7 KB per opened card.

## 4. Probe programme

- Design: one question per subagent run; the brief confines the run to one snapshot; paired runs (prior vs candidate, same model and
  effort); main arm Haiku / low; a Sonnet / low calibration pair per iteration; keys = expected answer facts + accepted files per arm
  (path-only keys score moved content wrong by construction); every answer read by hand; one re-run per prior-arm miss.
- Results in the cycle (`v0`–`v7`): Haiku 40/40 → 40/40 pairs over five rounds; Sonnet 5 pairs, sign agreement 5/5; key file reached 79 of
  80 Haiku runs (reach saturates, so correctness is scored first: known since the 2026-09 cycle).
- Cost: Haiku ≈ 50k tokens per run (29–72k), Sonnet ≈ 33k. Moving answers to an on-demand archive (I5) cost +59% / +70% tokens on the
  two probes whose answer moved, with no correctness loss.
- Index experiment (§ 5) used a different brief: boot-then-task (the run executes the snapshot's own read order, then may not search the
  memory tree), because free-search probes find any card by keyword and cannot test an index. ≈ 100k tokens per run.
- Data: `2026-12_cycle/records/probes-cycle.tsv` (90 rows), `records/index-experiment/results.tsv` (36 rows); raw answers in the raw
  archive (§ 11).

## 5. The directive-index experiment (`v13` → `v14`)

- Why: Alex, after the coding-rules limit was raised a second time: "I am anticipating that we will eventually handle this differently
  from just raising the limit. [...] attemptoing as experimental might still teach us more while the data is small and managable than
  kicking the can down the road. It's your memory and up to your maintanance - decide autonomously."
- Change: `universal/DIRECTIVES_INDEX.md`, generated by `../harness/gen_directive_index.py`, one line per card of both catalogs:
  `title — Evaluate cue — scope · count · status · L<line>`. Session start reads the index + the WS header, then opens matching cards
  by line; the coding-rules file is no longer read whole for code work. Marked `provisional`, with a watch-for and a revert rule.
  The catalogs keep their 50 KB budgets so the whole-file read stays a working fallback.
- Differences from the high-assurance persona's style index (the model): both catalogs in one file; count and status on each line; its
  own 20 KB budget (met by cutting titles to 66 and cues to 38 characters; the first cut was 27.7 KB); runs on copies without git;
  probe-tested before adoption.
- Probes: 16 probes × 2 arms on Haiku (8 name the rule's topic, 8 only describe a situation) + 1 Sonnet pair + re-runs = 36 runs of a
  40-run cap. Haiku first runs: `v13` 16/16, `v14` 15.5/16. The partial (a "keep the column within 0..4" task) was explained (the task
  reads as a wrap on both arms and on Sonnet; a brief bug hid the timing section) and full on re-run. Tokens −10% per run (code work
  −13%), far below the −56% / −77% byte cut: other startup files and weak-model over-reading dominate.
- Verdict: KEEP — the accept rule was "no regression, and smaller startup reads". Under-claim: no regression shown on 16 probes; a
  retrieval gain is not shown. The probes were written by the chat that built the index, and only 8 tested a task phrased without the
  card's words (one run each), so daily use is the real test (§ 9).
- Alex's follow-up decision (2026-12-10): "It is fine to add a new nindex." → index row in the always-on file overview (`v15`).
- Headroom: ~143 B per index line; 119 cards = 16,964 B → about 20 new cards would have reached the 20 KB budget. Raised to 30 KB the
  same day on Alex's approval (§ 9): room for ~90 new cards.

## 6. Human decisions (dated, verbatim where quoted)

| Date | Decision |
|---|---|
| 2026-12-09 (plan) | Cards + evidence files; merges autonomous, counts summed, quotes verbatim, merge table reviewed at the end; persona-wide staleness sweep; concept index + runtime file split; exp16 slimming; regrowth guard; work on copies, switchover a separate short step; probes Haiku / low ≤ 100 runs + 10 Sonnet calibration runs, no count cuts for cost |
| 2026-12-09 (review) | Promote clear cases autonomously using the high-assurance framing; retire the stale task card ("clean please"); WS budget 50 KB with the high-assurance persona as inspiration; line-length rules "consistent enough"; record the method as a concept that references the high-assurance method |
| 2026-12-09 (staging) | During the maintenance window, chats that cannot write live stage learnings in one file per chat; chats already writing live continue, and the git-diff fold-in carries their edits |
| 2026-12-09 (fold-in) | Fold-in granted separately from the switchover; `patch -p1`, never `git apply`; counts as deltas; "Communicate self-contained with me / human" (→ card) |
| 2026-12-09 (budgets) | "when doing memory maintanance, we also want to create room so there is a bit ability for the persona to lern before we run into the next limit / boundary" (→ headroom card); declutter the exp16 summary, but in the coding-rules file "not remove important context that might be relevant [...] for the braoder applicability of the guidelines"; watch list "raising its limit to 30,000 bytes is fine" |
| 2026-12-09 (structure) | Try a structure change as an experiment now rather than defer it; "decide autonomously" (→ index experiment, experiment-first card) |
| 2026-12-10 | Index row in the file overview approved; switchover granted and run in a fresh chat; this log requested: "keep / maintain / complete a well-organized experiment log that later persona memory can inspect for inspiration and learning" |

## 7. What worked

- **Zero loss as a property of the method**, not a promise: frozen inventory + content coverage + reasoned waivers. 6,948 items, 48 waivers
  in total over 16 transforms; every regression the checks found was a real slip, fixed before KEEP.
- **Cards + verbatim evidence** halved the catalogs with no correctness loss, because full text moved instead of being shortened.
- **Copy-forward snapshots** made every step reversible and comparable; no snapshot was ever discarded, but the option shaped behaviour
  (each increment started from a verified state).
- **Decisions up front, parking with defaults afterwards**: the run never blocked on Alex; nine parked questions were answered in one
  review round.
- **Separate grants per risk step** (execution, fold-in, experiment, switchover), each in a fresh chat from a self-contained kickoff
  prompt with an explicit write boundary. The switchover was clean in its first verification round.
- **Staging during the maintenance window** (opt-in → all → off) kept other chats productive; three chats staged learnings, all folded.
- **Fold-in by git diff with a sha256 check**: the patch's hash at the exit of the fold-in, and again at the switchover, proved no live
  edit was missed.
- **A generated, reversible structure** (the index) instead of a hand-sorted taxonomy: adopted with no rewrite of any rule text.

## 8. Difficulties, errors and fixes

| Where | What happened | Fix / lesson |
|---|---|---|
| I0 | `v0` tables were malformed (a row without its closing pipe, blank lines inside the CP table, one row split in two); the first parse missed 2 directives | parser fix before freezing the inventory; table checks in the checker |
| I0 | Moving notes out of the cards was not enough: Goal + Evaluate + Act alone measured 40 KB (WS) and 50 KB (CP) | card prose tightened; merges; ~40 card trims |
| I2 | coverage-checker parse artifacts (a quote spanning table cells; rows without a bold title) | per-cell matching; prefix matching; logged as checker bug fixes |
| I3 | card trimming hit diminishing returns (four passes, < 300 B each in the last two); WS landed 16 B under its budget | stop; the next lever is structural (split or index), not more cuts |
| I4 | abbreviated file names in stub headings produced dangling references | full names; re-run the reference check after every move |
| I5 | answers moved to on-demand archives cost probes +59% / +70% tokens | pointers in the slim file name what moved (date range, section) |
| Close | the close check missed 4 section pointers broken by the cycle's own move of a section (found in review) | new instrument `sections.py`; run it after any heading move, not only at close |
| Planning | the planning chat's context filled (the catalogs alone were ~250 KB) | waitable design: heartbeat + resume file; finish the iteration at ~2/3 context and stop |
| Fold-in | a staged entry said `git apply`, against the grant's `patch -p1` rule | the grant wins; corrected and logged |
| Fold-in | a line-finding script used Python `glob('**')`, which skips the hidden `.cursor/` folder, and reported everything missing | `os.walk`; check the file count first (MONITORING entry) |
| Fold-in | the same day's live edits pushed two files 26 B and 456 B over budget right after the cycle | headroom rule: leave room to learn; report headroom per file |
| Fold-in | messages to Alex used internal IDs and file names | card: messages stand on their own, no internal IDs or persona vocabulary |
| Index experiment | a brief bug (paths relative to the wrong folder); regex scoring missed two correct answers; an ambiguous task | fix the brief after wave 1; read every answer by hand; a probe task must admit one reading |
| Index experiment | weak models over-read (5 of 8 code-work runs read 50+ lines of the coding rules) | correctness held; the token gain shrank; not fixed |
| `v15` | a staged entry from another chat targeted an older card than the one holding the same quote | re-read the target before applying (the staging rule); retargeted and logged |
| `v15` | the switchover kickoff would have saved its new diff over the fold-in's patch file | separate file name for the switchover diff |
| Switchover | a resume file still named the previous candidate | the grant and the review file governed; note the source of truth in kickoffs |

## 9. After adoption (maintained — append newest first)

Watch: the index is the confirmed read path of both catalogs (since 2026-12-16); the catalogs are never read whole. Rule
(`../../../../universal/MONITORING.md` *Directive index missed a card*): each miss → record it here and in MONITORING, then reword
that card's title or cue or lengthen the generator's cut; a second miss within a month → review the index format in
`MAINTENANCE_BACKLOG.md`. A stale line → regenerate the index.

| Date | Session / task | Card | Index line as it was | What happened | Action |
|---|---|---|---|---|---|
| 2026-12-16 | cycle 2026-12-16 review | — | — | no miss recorded in six days; Alex confirmed the index and took the catalogs off their file budgets | `00` / `04` reworded; card cap about 1.4 KB in `check_budgets.py` |
| 2026-12-10 | budget decision | — | — | Alex approved the recommended raise | index budget 20 → 30 KB (always-on maintenance rule, budget script, cycle checker); room for ~90 new cards; generator cuts unchanged |
| 2026-12-10 | review of the experiment | — | — | adopted; 119 cards, 16,964 B; ~20 cards of headroom to the 20 KB budget | budget raise recommended to Alex |

## 10. Tuning opportunities for the next cycle

- **Headroom as a close criterion**: report bytes left per budgeted file at close and require a margin (the run closed two files within
  1 KB of their limits; both overflowed the same day).
- **Run the reference and section checks after every move**, not only at close.
- **Probe authorship**: write probes independently of the transform (another agent, or tasks taken from real session transcripts), and
  more task-described probes with repeat runs; the index experiment's probes were written by the chat that built the index.
- **Token cost as a first-class metric**: archives and indexes trade bytes against search effort; report tokens per run alongside
  correctness at every iteration.
- **Calibration arm**: Sonnet agreed with Haiku in 6 of 6 pairs; the next cycle can keep one pair per round or shift some runs to
  task-described probes.
- **Cursor has no hooks**: the size warning and the stale-index warning fire only in Claude Code; Cursor sessions rely on the read-order
  health-check sentence.
- **Kickoff hygiene**: a derived kickoff prompt is re-checked against the grant's rules (the `git apply` slip, the file overwrite).
- **Deferred backlog** (`../../../../MAINTENANCE_BACKLOG.md`): session logs over 100 KB (exp16 254 KB, exp14 107 KB), `CHANGELOG.md`
  111 KB, `concepts/tooling.md` 59.6 KB, `circuitpython-runtime-performance.md` 40 KB; promotions not clear by the catalogs' bar.

## 11. Reconstructing the raw data

- `2026-12_cycle/2026-12_cycle-raw.tar.gz` holds the whole working folder except the 17 persona copies (51 MB), which it replaces by a
  diff chain `personas-chain/v1.patch … v16.patch` (1.8 MB uncompressed). `v0` = `git archive d2f592f ai-persona/`; apply the chain in
  order with `patch -p1`; `personas-chain/versions.sha256` gives each version's tree digest. Verified on 2026-12-10: all 17 versions
  rebuild byte-identical; `v16` equals the switch commit's `.cursor/`. Steps: `2026-12_cycle/README.md`.
- Verbatim readable records (plan, heartbeat, review, ledgers, logs, kickoff prompts, staging entries, probe results):
  `2026-12_cycle/records/`.
