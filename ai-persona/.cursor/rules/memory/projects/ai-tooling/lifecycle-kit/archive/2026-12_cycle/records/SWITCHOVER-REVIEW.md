# SWITCHOVER-REVIEW — cycle 2026-12

For Alex, before the switchover grant. Candidate: `WD/personas/v15/` (v9 + the 2026-12-09 fold-in of live edits and staged S1–S14 = `v10`; + CP limit 50 KB and the headroom rule = `v11`; + exp16 `CONTEXT.md` decluttered = `v12`; + MONITORING limit 30 KB and the fold-in chat's staged entries = `v13`: `foldin/LOG.md`; + the directive index = `v14`: `index-experiment/LOG.md`, § Directive-index experiment below; + P10 answered, the experiment card and the exp16 chat's staged entries = `v15`: `foldin/LOG.md § v15`; v9 = v7 + the review round, § Review round below). Plan: `plan_v1.2.md`. Switchover prompt: `SWITCHOVER-KICKOFF.md`.

## Summary

- **Budgets met** on the candidate (bytes; whole-file Read each):

  | File | Budget | `v0` | `v8` |
  |---|---|---|---|
  | `WORKING_STYLE.md` | 50,000 (was 45,000) | 125,525 | 44,373 |
  | `CODING_PRINCIPLES.md` | 50,000 (was 45,000) | 127,004 | 44,214 |
  | `MONITORING.md` | 30,000 (was 25,000) | 32,483 | 23,634 |
  | `concepts/_INDEX.md` | 20,000 | 28,399 | 17,179 |
  | central `SESSION_LOG.md` summary + SoT map | 12,000 | 12,868 | 10,410 |
  | exp16 `CONTEXT.md` | 20,000 | 55,029 | 19,851 (`v12`: 17,830) |

- **No loss**: coverage 100% of 6,948 baseline items (119 directives with count, status, Last Applied; incidents; your quotes). 30 items
  changed on purpose (22 in the cycle, 8 in the review round), each with its reason in `ledger/waivers.tsv` (corrections, references re-pointed to moved sections, status updates).
  Five merges (table below), counts summed. No `[universal]` promotion. `06-destructive-operations.mdc` and the grant ledger byte-identical.
- **Probes**: no correctness regression on either model at any iteration (summary at the end).
- **Guard**: budgets in `00 § Maintenance` item 7 + `04 § M5`; `check_budgets.py`; SessionStart-hook warning (staged).
- **Decisions**: all answered 2026-12-09. P4–P9 applied on `v8`–`v9` (§ Review round); P1–P3 (defaults agreed; DN-MP-1 next review at
  30–50 projects, early at 20 if projects blur) and later answers staged in `staging/entries/` (S8–S12).
- **Done-criteria caveat**: every in-scope file passed the checker; files were read where a transform or the nav sweep touched them, not
  each one whole. Checker leftovers: 3 index false positives, 4 expected duplicates; unresolved references classified in the review round.
- **Switchover note** (deviation from plan step 4, my call): no file is absent versus `v0`, so the mirror can run without `--delete` (no deletions at all); any live-only file the
  post-mirror diff shows is a fold-in item.

## Merge table

Five merges, all within one scope tag, counts summed (detail and placement moves: `ledger/MIGRATION.md § I3`):

| Absorbed | Into | Count on card |
|---|---|---|
| CP *Examples in student-facing docstrings and READMEs use named, simple functions…* | CP *A teaching-library example shows each core case as a named function…* | 2 |
| CP *Docs are self-contained: state a rule or list the cases in place…* | CP *Function and method docstrings should be self-contained* | 4 |
| CP *Match an existing class's behavior unless matching it is cumbersome* | CP *A similar component uses the existing API shape* | 4 |
| CP *A class docstring describes what the object is and its limits…* | CP *A lower-level (building-block) method's docstring says what it does…* | 0 |
| WS *Name the runtime before treating an import or doc as evidence* | CP *Cross-runtime citations require a grounding note* | 3 |

## Staged wording changes to always-on rules (`00`–`04`, `COLLABORATOR_GUIDE.md`)

| File § | Change | Why |
|---|---|---|
| `00-memory-system.mdc` layout note | "The persona loads when `ai-persona` is in the open Cursor workspace…" → names both hosts (Cursor workspace folder; Claude Code SessionStart hook / `/wake`) | rule named only Cursor; Claude Code hosts the persona since 2026-10-20 |
| `COLLABORATOR_GUIDE.md § What's deployed right now` | + bullet: Claude Code loads the persona through the SessionStart hook or `/wake` | same |
| `02-domain-structure.mdc § Domain knowledge` | seeded-domain list + `sensors` | echo drifted after the 2026-09-28 seed |
| `00-memory-system.mdc § Maintenance` | + item 7 *Size budgets (regrowth guard)*: WS, CP ≤ 45 KB; MONITORING ≤ 25 KB; `concepts/_INDEX` ≤ 20 KB; central SESSION_LOG summary + SoT map ≤ 12 KB; active `CONTEXT.md` ≤ 20 KB; check script; over budget → backlog entry, never an inline trim | plan target 4 (guard against silent regrowth) |
| `00-memory-system.mdc § Active Retrieval` | "In brief" read order: CODING_PRINCIPLES moves from always-read to "for code work"; health check names the size budgets | the summary contradicted `04 § M5`, its declared source of truth |
| `04-multi-project.mdc § M5` | health-check sentence + the size budgets (read whole in one Read call; over → read in parts, backlog entry, say so) | plan target 4 |
| `00-memory-system.mdc § File Architecture` | + rows: `*_EVIDENCE.md`, `CATALOG_CONVENTIONS.md`, `MONITORING_ARCHIVE.md`, `concepts/_INDEX_DETAIL.md`, `projects/<slug>/CONTEXT.history.md` + `CONCLUSIONS.archive.md` | new files need a nav entry |
| `01-interaction-style.mdc` (promotion / demotion note) | "generalization stopping rule in `universal/WORKING_STYLE.md § Retention and Evaluation`" → `universal/CATALOG_CONVENTIONS.md § Retention and Evaluation` | section moved |
| `03-memory-update-triggers.mdc` item 1 | "new entry or reinforcement increment" → "new card or reinforcement increment (count / Last Applied on the card; the incident and any quote in its `*_EVIDENCE.md` entry)" | catalogs are cards + evidence |

## Staged outside-repo files (installed only at switchover; back up the original first)

| Staged copy (`WD/outside-repo/`) | Installs to | Change |
|---|---|---|
| `hooks/ai-persona-session-start.sh` (diff: `hooks/ai-persona-session-start.sh.diff`; original sha256 in `hooks/ORIGINAL.sha256`) | `~/Development/claude-code/hooks/ai-persona-session-start.sh` | read-order step 2: "The first two are long; read them in sections" → files are kept under a size budget, read each whole; + a size warning block from `check_budgets.py --hook` (silent when within budget, silent if the script is absent); `v14`: step 2 reads `DIRECTIVES_INDEX.md` + the WS header and opens matching cards, step 3 cards via the index, + a stale-index warning (`gen_directive_index.py --check`) |
| `hooks/ai-persona-stop.sh` (diff: `hooks/ai-persona-stop.sh.diff`) | `~/Development/claude-code/hooks/ai-persona-stop.sh` | reflection item (1): reinforce the directive *card* (count / status / Last Applied) and put the incident in the `*_EVIDENCE.md` entry; `v14`: regenerate `DIRECTIVES_INDEX.md` after a card edit |
| `skills/wake/SKILL.md` (diff: `skills/wake/SKILL.md.diff`) | `~/Development/claude-code/skills/wake/SKILL.md` | step 2: read each file whole (budgeted) instead of "in sections"; step 3: health check names the size budget; `v14`: the catalogs are read through the index |

## Parked (decision · recommended default · what the run did)

| # | Question | Recommended default | Run proceeded with |
|---|---|---|---|
| P1 | WS *cold-AI write-time gate*: Direction had no `(experimental)` prefix, Notes say `(experimental)`, promote after it visibly catches an under-specified entry | align prefix to Notes | prefix added (`status_changes.tsv`) |
| P2 | WS *Do not mutate the user's working environment*: no prefix, Notes say `(experimental)` "as a newly recorded stated preference"; elsewhere a stated preference is `established` from the start (CP *Source describes what the file does*) | keep `established`; drop the Notes status remark at your discretion | unchanged |
| P3 | DN-MP-1 new-project-vs-extend heuristic: revisit point (3–5 projects) passed — 6 projects | keep the heuristic; schedule the revisit for the next ai-tooling session | marked "revisit due" in roster header and central SL |
| P4 | Promotion-due by each file's own bar — WS *Pre-commit to targets, not shape* (4), *Reflect explicitly at every meaningful checkpoint* (3), *Match explanation depth to reader context* (3), *Do not report routine `ai-notes/` upkeep* (3), *Persist task working notes on disk* (3); CP *A similar component uses the existing API shape* (4 after the merge), *Test design follows the bug taxonomy* (3; "promote if Alex does not correct this application", 2026-12-09), *A test substitution stays off the user-facing signature* (5) | evaluation due: the Notes do not record the clean out-of-origin applications each bar needs; promote on your word | unchanged (no self-promotion) |
| P5 | WS § Problem-Specific `[task]` row (exp16 checkpoints record learnings; its plan file `ai-notes/plan/reflection-cadence.md` no longer exists) | retire the row (it rotates by definition) or re-scope it to the current exp16 plan; merging it into the `[universal]` *Reflect explicitly…* card would be a scope promotion, so the run did not merge | unchanged (revised at I3 from "merge") |
| P6 | `WORKING_STYLE.md` lands at 44,995 B against a 45,000 B budget (CP 44,214 B): the next few directives push it over | raise the WS/CP budget to 50 KB (A3: a 50 KB file still reads whole in one call) or accept that new rows trigger a split by section | budget kept; the I6 guard warns above budget |
| P7 | Line length: WS *Line length: target the 120-160 character band…* (count 4) vs CP *Comments and documentation target 120–140 characters per line; soft-cap prose at ~160* (count 1) — numbers differ, both your wording | keep both, cross-linked (done); you pick the governing numbers | unmerged, cross-linked |
| P8 | WS *Internally iterate a non-trivial plan before presenting it* (`[user]`, 2): its Notes say "promote after a third distinct planning goal"; this cycle's plan (v1.0 → v1.2, one lens sweep) is the third | promote to `established` if you count the cycle plan as the third goal | logged as an application (evidence + Last Applied 2026-12-09); count and status unchanged |
| P9 | `projects/ai-tooling/lifecycle-kit/README.md`: "If a second independent lifecycle runs cleanly, that is the G2/M3 promotion trigger" for the lifecycle method — this cycle is the second | record the method as a concept (backlog item) after you have reviewed this cycle's outcome; not before the switchover | not promoted; backlog entry at close |

## Review round (2026-12-09, after Alex's answers; candidate `v8`)

| # | Alex's answer | Applied on `v8` |
|---|---|---|
| P4 / P8 | Promote clear cases autonomously, using the high-assurance persona's framing; brief overview of the rest | Promoted *Internally iterate a non-trivial plan* (its own condition met; count stays 2). Rest: not clear by the catalogs' bar → backlog item with per-directive reasons; overview in chat |
| P5 | "clean please" | `[task]` card retired: row, full text and notes verbatim in `WORKING_STYLE_EVIDENCE.md § Retired` (count 2 kept, not merged); retirement rule in `CATALOG_CONVENTIONS.md`; stale exp16 `CONTEXT.md` pointer removed |
| P6 | Use the high-assurance persona as inspiration | WS budget 50 KB (`00 § Maintenance` item 7, `check_budgets.py`, checkers). The high-assurance persona reads a generated one-line index instead of its 260 KB style catalog; that is the backlog's next step when WS nears 50 KB (needs probes: changes the read order) |
| P9 | Agree; reference or own version, avoid divergence | `concepts/ai-tooling.md § Memory-maintenance cycle`: references the high-assurance method, keeps only this persona's evidence and additions keyed to its register IDs (A1, B1, C2, C3, D2, C4) + `_INDEX` line; lifecycle-kit README trigger closed |
| P7 | "consistent enough"; 120–140 comfortable on a laptop, 160 ok too | `v9`: numbers kept; Alex's scope note added to both evidence entries (no count change); backlog item closed |
| refs | Fix where clear; Sonnet/medium classifiers, then a stronger pass | 211 unresolved file refs: 3 fixed, 5 no clear successor (backlog), 203 not broken (97 history, 41 generic, 36 template, 29 external files that exist). Section anchors: 4 pointers broken by this cycle's move of § Retention (missed at close) and 3 stale skill pointers fixed. Record: `work/reffix/` |

**Staging (2026-12-09, Alex):** learnings that arise before the switchover go to `WD/staging/` (rules: `staging/README.md`; one
entries file per chat; `ACTIVE` = `mode: opt-in`), not into `v9`. Chats already writing live memory continue; the git-diff fold-in
carries their edits. The staged SessionStart and Stop hooks now read any `ai-notes/*/staging/ACTIVE` and tell the session to stage
(tested: opt-in, off, outside the workspace). This chat's entries: S1–S7 in `staging/entries/2026-12-09_cycle-2026-12-review.md`.

**Correction to the close report:** I reported the unresolved `file § Section` count as unchanged by the cycle (≈ 44). It was 62 at `v7`
(44 at `v0`): moving § Retention and Evaluation to `CATALOG_CONVENTIONS.md` left 4 live evidence pointers and 8 history mentions
(CHANGELOG, exp14 log) unresolved; the rest of the rise is parser noise and references counted again where text moved. The live pointers
are fixed on `v8`; history stays as written. Now 54.

Verification on `v8`: coverage 100% (30 waived), checker `new_dangling` 0, budgets OK, `v0` digest OK, `06` and the grant ledger
byte-identical. No probes: the round changes content, not retrieval structure (the high-assurance method's instrument-fit test);
10 of 100 probe runs remain unused.

## Files absent vs `v0`

None. Every `v0` file exists in `v8`. New files (25): `universal/{WORKING_STYLE,CODING_PRINCIPLES}_EVIDENCE.md`, `CATALOG_CONVENTIONS.md`,
`MONITORING_ARCHIVE.md`; `concepts/_INDEX_DETAIL.md`, `concepts/circuitpython-runtime-{memory,asyncio,performance,language}.md`; exp16
`CONTEXT.history.md`, `CONCLUSIONS.archive.md`; `projects/ai-tooling/lifecycle-kit/harness/check_budgets.py` and `harness/cycle-2026-12/` (11 files).

## Deferred items (→ `MAINTENANCE_BACKLOG.md` on the candidate)

- Session logs and CHANGELOG past one read: exp16 `SESSION_LOG.md` 254 KB, exp14 `SESSION_LOG.md` 107 KB, `CHANGELOG.md` 111 KB → dated archives.
- Oversize concept files: `concepts/tooling.md` 59.6 KB, `circuitpython-runtime-performance.md` 40 KB → topic split.
- Promotions not clear by the catalogs' own bar (P4 rest); line-length numbers (P7); generated WS index when WS nears 50 KB; five
  unresolved references with no clear successor.
- DN-MP-1 revisit (P3).

## Probe summary

Paired runs, same question on the prior and the candidate snapshot; answers read and scored against the memory text (correct = every key
fact present). Main arm `haiku` / low; one `sonnet` / low calibration pair per iteration. 90 runs of the 100-run cap.

| Iteration | Pair | Haiku correct (prior → candidate) | Sonnet pair (prior → candidate) | Agreement |
|---|---|---|---|---|
| I2 cards | `v1` → `v2` | 8/8 → 8/8 | P03 1 → 1 | yes |
| I3 merges / moves | `v2` → `v3` | 6/6 → 6/6 | P19 1 → 1 | yes |
| I4 concepts | `v3` → `v4` | 6/6 → 6/6 | P11 1 → 1 | yes |
| I5 exp16 digest | `v4` → `v5` | 5/5 → 5/5 | P16 0 → 0 (both arms partial: tier label not read) | yes |
| Close sweep | `v0` → `v7` | 15/15 → 15/15 | P21 1 → 1 | yes |

- Haiku–Sonnet sign agreement 5/5; no probe class flagged "not represented by Haiku".
- Key file reached: Haiku 79 of 80 runs (the miss still answered correctly) — reach saturates, so correctness was scored first.
- Tokens per probe (subagent total): Haiku ≈ 50k mean (29–72k); Sonnet ≈ 33k. Close sweep: `v0` 64.0k → `v7` 60.8k (−5%). At I5, probes
  whose answers moved to an on-demand archive cost more (+59%, +70% on two of five); correctness held.
- Under-claim: this shows no regression; it does not show a retrieval gain.

## Directive-index experiment (2026-12-10, candidate `v14`)

Alex delegated it on 2026-12-09 (no switchover in that grant). Log and raw results: `index-experiment/` (`LOG.md`, `results.tsv`, `answers/`).

- What changed on `v14`: session start reads `universal/DIRECTIVES_INDEX.md` (generated, one line per card of both catalogs, 16.8 KB)
  plus the `WORKING_STYLE.md` header, then opens the cards that match the task; `CODING_PRINCIPLES.md` is no longer read whole for code
  work. `provisional`, with a watch-for and a revert rule (`MONITORING.md` *Directive index missed a card*). No card text changed.
- Probes: 36 runs, boot-then-task (the probe runs the snapshot's own read order and may not search the memory tree afterwards). Haiku
  first runs: `v13` 16/16, `v14` 15.5/16; the one partial was correct on re-run, and its causes occurred on `v13` too. Sonnet pair 1 → 1.
  Tokens per run −10%; catalog bytes read at session start −56% (non-code) / −77% (code work).
- Verified on `v14`: coverage 100% (48 waived: + the two replaced read-order lines), `new_dangling` 0, section refs 54 (= `v13`), budgets
  ok, index current, `v0` digest OK, `06` and the grant ledger byte-identical.
- **P10 (answered 2026-12-10, applied on `v15`):** Alex: "It is fine to add a new nindex." The row below is in `v15`. Original question: `00-memory-system.mdc § File Architecture` has no row for `DIRECTIVES_INDEX.md`; the grant allowed
  always-on wording changes only to read order and budgets. Recommended: add one row ("generated one-line index of both catalogs; read
  at session start; regenerate after a card edit") at the switchover.
- At the switchover fold-in: any live card edit shifts line numbers → run `gen_directive_index.py` on the new snapshot, then `--check`.

