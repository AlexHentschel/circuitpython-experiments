# Memory-maintenance cycle 2026-12 — plan v1.0

Status: draft, awaiting Alex's answers to the up-front questions (Q1–Q4 below). Gitignored working note; durable record goes to
`memory/universal/CHANGELOG.md` at the end.

## Target

The session-start read order (`04-multi-project.mdc § M5`) can be executed **in full** again: every always-read file fits one read
(budget ≤ ~45 KB each, ~12k tokens), with no loss of any directive, count, status, or incident, and a guard so it does not regrow.

Trigger: a wake on 2026-12-09 read only the first half of `WORKING_STYLE.md` (123 KB) and `CODING_PRINCIPLES.md` (127 KB). Directives
that are not read cannot fire. Growth since the 2026-10-20 hook note: WS 109 → 123 KB, CP 98 → 127 KB (~7 weeks).

## Diagnosis (measured 2026-12-09)

| File | Size | Composition / defect |
|---|---|---|
| `universal/WORKING_STYLE.md` | 123 KB, ~56 rows | Direction cells ~54 KB, Notes (incident narrative) ~45 KB; 36 rows `(experimental)` |
| `universal/CODING_PRINCIPLES.md` | 127 KB, ~61 rows | Direction ~64 KB, Notes ~53 KB; 39 `(experimental)`; header "Prior:" chain 4.7 KB regrew after the 2026-09-15 relocation; table broken by 10 blank lines (rows ~71–96 render outside the table) |
| `projects/circuitpython-exp16-planetx/CONTEXT.md` | 55 KB | session-start read for the active project; a "digest" at 55 KB |
| `projects/circuitpython-exp16-planetx/CONCLUSIONS.md` | 64 KB | read when evaluating findings |
| `concepts/_INDEX.md` | 28 KB | always-read; `circuitpython-runtime` lines grew into paragraphs ("one line per concept" eroded) |
| `concepts/circuitpython-runtime.md` | 94 KB | on-demand; past the D8 "split when unwieldy" point |
| `universal/MONITORING.md` | 32 KB | header date stale (2026-09-27, entries to 2026-11-12); several entries past their own 3-session staleness rule (exp14 font swap, `str.translate`, 09 Attempt 4); many entries exceed the 2–4-line schema |
| central `SESSION_LOG.md` | 41 KB | OQ-MP-1..3 still "open" though resolved at the warm reset; "Notes on open mandates" still says wait for warm reset; DN-MP-1 revisit point (3–5 projects) reached (6); living summary carries struck-through history |
| `projects/_INDEX.md` | — | exp14 / exp15 status "active" with last-touched June |
| exp16 `SESSION_LOG.md` 254 KB, exp14 107 KB, `CHANGELOG.md` 95 KB | — | not session-start loads (last entries / compaction only); defer |

Content debt inside the catalogs (consolidation candidates, to confirm by claims, not by title):
- Duplicates: CP two "no `lambda`, named functions in student examples" rows; CP "Docs are self-contained" vs "Function and method
  docstrings should be self-contained"; WS line length 120–160 vs CP comment width 120–140 / soft cap 160 (numbers differ).
- Overlap clusters: CP docstring cluster (~12 rows: audiences, multi-axis triage, public contract, typical-case-first, magic constants,
  class docstring = contract, building-block docstring, student sample code, fillers, affirmative facts, comment describes code as it is);
  runtime naming (WS *Name the runtime*, WS *say CircuitPython not MicroPython*, CP *Cross-runtime citations*); MCU cost (WS *Library
  primitives…* / CP *Primitive convenience…* are documented siblings — keep, check cross-link); WS *read timings before per-frame code* vs
  CP *hot-path 1%*.
- Status inconsistencies: prefix `(experimental)` vs Notes "established from the start" (e.g. CP *Source describes what the file does*);
  no prefix vs Notes "Status (experimental)" (WS *cold-AI write-time gate*); counts 0 with recorded incidents. Promotion-due rows by the
  file's own bar (e.g. CP *Test design follows the bug taxonomy*, 3 incidents).
- Stale `[task]` row in WS § Problem-Specific (exp16, 2026-09-03). WS § Hypothesis-test directives empty since 2026-09-07 (its own
  watch-for: evaluate after 3+ structural decisions).

## Constraints

- No loss: every directive, reinforcement count, status, Last Applied date, incident, and Alex quote reappears by content
  (claims-coverage, not line diff — WS § Retention). Counts and promotion status stay in the always-read file (global CLAUDE.md
  exception: the learning mechanism reads them).
- No deletion of files, no `git rm`, no history ops (`06-destructive-operations.mdc`). Snapshot before the first edit; restore path
  verified before editing.
- Alex's wording in directives is his framing: compress Agent prose, move Alex's verbatim quotes to evidence, do not rephrase them.
- Structure change is Level 2: mark new structure provisional with a watch-for (`00 § Content vs structure`); log in CHANGELOG.
- Another session (exp16) currently has uncommitted edits in WS, CP, exp16 CONTEXT/SESSION_LOG, `concepts/_INDEX.md`. Concurrent writes
  during the cycle are a last-write-wins race (MONITORING entry) → no other session writes memory while the cycle runs.

## Approach (provisional — may change at checkpoints)

Primary lever: **directive card + evidence ledger** split.
- Always-read card file keeps per row: title, Goal / Evaluate / Act (tight), scope, count, status, Last Applied, siblings, and
  `Evidence: <file>#<anchor>`.
- On-demand `universal/WORKING_STYLE_EVIDENCE.md` / `universal/CODING_PRINCIPLES_EVIDENCE.md`: dated incidents, Alex quotes, rationale,
  keyed by the directive title. Read when applying a directive in a borderline case, updating it, or promoting it.
- Then consolidation (merge duplicates; fold sub-cases under an umbrella with summed counts), which also shrinks the card file.
- Rejected: topic-split into several on-demand directive files — directives must be resident to fire (same reason MONITORING is
  always-read). Compress-in-place only — smaller gain, regrows.

## Phases and checkpoints

| Phase | Work | Checkpoint (explicit reflection: revise or "no change") |
|---|---|---|
| P0 Prep | date; snapshot `memory/` + `*.mdc` to this folder; claims inventory script (row titles, counts, status, dated incidents, quotes) → `inventory.json`; read CHANGELOG past compactions + `reference/06-failure-modes.md` F1/F8/F10; seed `MAINTENANCE_BACKLOG.md` with this cycle's items | inventory count plausible vs manual row count |
| P1 Hygiene | table breaks; CP/WS header provenance → CHANGELOG; status/count inconsistencies; promotion-due sweep by the stated bar; stale `[task]` row | each status change listed with its rule |
| P2 Consolidate | per cluster: claims table → merge or keep-as-siblings with reason; counts summed; placement gate re-check (WS vs CP) | merge table; ambiguous cases left unmerged and listed |
| P3 Split | cards + evidence ledgers; tighten Agent-written Direction prose | size budget met? if not → stop, report, propose next lever |
| P4 Scope items | per Q3 answer | per item |
| P5 Wire-up | `00` file table, `03` item 1 (incident → evidence, count → card), `04 § M5` (evidence on demand), central SoT map, skills (`memory-light`, `experiment-wrapup-to-memory`, `wake`), SessionStart hook text if it names files; two-pass vocabulary sweep; CHANGELOG + backlog | grep for stale references = 0 |
| P6 Verify | claims-coverage script (every inventory item found by content; counts preserved or summed); size budgets; Markdown table lint; optional cold-reader probe | pass/fail table |
| P7 Report | what changed, merge table, deferred items (→ `MAINTENANCE_BACKLOG.md`), commit proposal | — |

Termination: diminishing returns (no revision and nothing discharged at a checkpoint), not phase count.

## Exit ramps

- Claims-coverage fails and the gap cannot be closed from the snapshot → restore that file from the snapshot, report.
- Budget unreachable without merging directives Alex framed → stop at the split, list the candidate merges for his decision.
- Another session's edit lands in a file during the cycle → stop, reconcile against the snapshot diff, ask.

## Up-front questions (answers recorded here)

- Q1 Catalog architecture — recommended: card + evidence split.
- Q2 Merge authority — recommended: autonomous merges with summed counts, verbatim quotes preserved, merge table reviewed at the end.
- Q3 Extra scope — recommended: staleness sweep, concepts index discipline + runtime split, exp16 CONTEXT/CONCLUSIONS slimming, regrowth
  guard. Deferred to backlog: archiving exp16/exp14 session logs and CHANGELOG.
- Q4 Baseline / VCS — recommended: snapshot into this folder, edit in the working tree, no commits; Alex reviews `git diff` and commits.
