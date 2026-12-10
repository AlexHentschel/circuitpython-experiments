# HEARTBEAT — memory-maintenance cycle 2026-12

Plan: `plan_v1.2.md`. Executor: Claude Code (Opus), started 2026-12-09 15:06.

## Top: unenacted deliverables, escalations, parked questions, degraded flags

Unenacted deliverables (tick when done):
- [x] I0 Prep — `v0`, `ref.sha256`, scripts, inventory, probe pool, ledgers
- [x] I1 Hygiene + staleness (`v1`, KEEP)
- [x] I2 Cards + evidence (`v2`, KEEP)
- [x] I3 Consolidation (`v3`, KEEP)
- [x] I4 Concepts (`v4`, KEEP)
- [x] I5 exp16 digest (`v5`, KEEP)
- [x] I6 Guard + planning (`v6`, KEEP)
- [x] Close (nav sweep, pool sweep, files-absent list, CHANGELOG / backlog / ai-tooling logs, learnings, `SWITCHOVER-KICKOFF.md`) — `v7`
- [x] Review round after Alex's answers (P4–P9, reference repair) — `v8`

Escalations: none. Parked questions: see `SWITCHOVER-REVIEW.md § Parked` (P1–P5). Degraded flags: none.
Close-sweep carry-overs: new file `universal/MONITORING_ARCHIVE.md` needs nav entries (00 file table — staged; central SoT map);
MONITORING *Cold-AI discoverability probes* trigger fired this cycle (see I1 decision) — resolve at close; MONITORING still 28.2 KB (>25).

## Instruments (WD/scripts)

| Script | Role |
|---|---|
| `inventory.py` | builds `ledger/inventory.jsonl` from `v0` (frozen after I0; bug fixes logged below) |
| `coverage.py <v>` | claims coverage of a snapshot vs the inventory; reads `ledger/merges.tsv`, `status_changes.tsv`, `waivers.tsv` |
| `checker.py <v> [--delta v0]` | sizes vs budgets, tables, header dates, refs (+ new-dangling delta), `_INDEX` coverage, duplicates, cards |
| `probes.py verify/brief/score` | probe pool (`probes/pool.json`, 16 probes, keys verified on `v0`) |
| `newversion.sh a b` / `v0check.sh` | copy-forward; `v0` digest re-check |

## Decisions (dated)

| Date | Decision | Why |
|---|---|---|
| 2026-12-09 | Inventory scope widened beyond the plan list: + rules `00`–`04`, `COLLABORATOR_GUIDE.md`, `mandates/`, `PATTERNS.md`, central `SESSION_LOG.md`, `MAINTENANCE_BACKLOG.md`, `projects/_INDEX.md`, `crossref/` | I1 edits these files too; a wider net is cheap and catches drops (A7) |
| 2026-12-09 | Coverage matching is content-based on a normalized form (asterisks, backticks, `\|` escapes and whitespace removed); quotes match verbatim up to whitespace | relocation into evidence files / topic files keeps text; markup changes are not losses |
| 2026-12-09 | Intentional text changes (corrections of incorrect statements, reworded rules) are recorded per item in `ledger/waivers.tsv` with the reason, and in `MIGRATION.md` | "fix incorrect aspects" replaces text; a waiver keeps the miss visible and reasoned |
| 2026-12-09 | Card design: keep the 5-column table (title + Goal/Evaluate/Act · Scope · Reinforcements · Last Applied · links). Notes column → siblings + pointer to the evidence entry; the evidence entry keeps the full v0 row text (Direction + Notes) verbatim | the learning mechanism (triggers, Stop hook) reads the existing columns; verbatim evidence makes zero-loss structural, so card wording can be tightened |
| 2026-12-09 | Parser fix before freeze: rows without a closing pipe and a row split by a blank line (WS L100+L102, count 10) are parsed as rows; inventory = 119 directives (58 WS + 61 CP) | v0 has 2 malformed rows; first parse missed 2 directives |

| 2026-12-09 | MONITORING *Cold-AI discoverability probes: a strong `auto` navigator saturates raw REACH* fires on this cycle: scoring stays answer-correctness first; "key file reached" is secondary; pre-registered extra controls = files opened (route directness) and whether an `_INDEX` hub was consulted; Haiku is the weaker navigator | the entry's Action on trigger |
| 2026-12-09 | Checker fix: header-date check reads the first 10 lines only | CHANGELOG quotes old headers further down (false positive) |
| 2026-12-09 | Coverage-checker bug fixes at I2 (inventory unchanged): a quote item spanning table cells is checked per cell piece; a v0 row without a bold title (keyed by its first 120 chars) matches a card whose title it prefixes | both were parse artifacts of the per-line inventory, surfaced when Direction and Notes moved to separate places |
| 2026-12-09 | Card layout: Notes column replaced by a Siblings column; no per-card evidence link — one header note says the evidence entry sits under a heading equal to the card title | per-card links cost ~9 KB of the always-read budget |
| 2026-12-09 | Merges only within one scope tag; P5 flipped from "merge" to "unmerged" | absorbing a `[user]`/`[task]` row into a `[universal]` card would be a scope promotion (anti-criterion) |
| 2026-12-09 | Probe pool + P17–P22 (merged/moved topics), keys verified on `v0`; I3 brief asks for answers under 80 words | the fixed pool had no probe on merged topics; shorter reports cut executor context, same brief on both arms |
| 2026-12-09 | I3 applied as one transform (`i3.py`) plus three verified increments (`i3b.py` card trims ×4, `i3c.py` siblings/purpose/pointers) on `v3` | each increment started from a complete, coverage-verified state |
| 2026-12-09 | I1 increment `i1b.py` applied on `v1` (archive of the fired perf-guidance trigger) rather than a fresh copy | `v1` was a complete, verified state, not a half-transformed copy |

## Health ledger

| Iteration | WS | CP | MON | c/_INDEX | exp16 CONTEXT | central SL (summary+SoT) | Coverage | Probe deltas (Haiku / Sonnet) | Agreement | Tokens/probe | v0 digest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| I0 (`v0`) | 125,525 | 127,004 | 32,483 | 28,399 | 55,029 | 12,868 | 100% (6,948 items) | — | — | — | OK (87 files) |
| I1 (`v1`) | 124,317 | 122,479 | 28,229 | 28,399 | 55,029 | 9,665 | 100% (4 waived) | not probed (plan) | — | — | OK |
| I2 (`v2`) | 54,369 | 50,993 | 28,229 | 28,399 | 55,029 | 9,665 | 100% (3 waived) | Haiku 8/8 → 8/8 (Δ0); Sonnet P03 1 → 1 (Δ0) | agree (1/1) | Haiku mean 42.8k (29–58k); Sonnet 30–38k | OK |
| I3 (`v3`) | 44,984 | 44,200 | 24,175 | 28,399 | 55,029 | 9,665 | 100% (3 waived) | Haiku 6/6 → 6/6 (Δ0; P19 v3 correct via concepts, key file not reached); Sonnet P19 1 → 1 | agree (2/2 cum.) | Haiku mean 41.3k; Sonnet 28k | OK |
| I4 (`v4`) | 44,995 | 44,214 | 24,175 | 16,764 | 55,029 | 9,665 | 100% (3 waived) | Haiku 6/6 → 6/6 (Δ0); Sonnet P11 1 → 1 (Δ0) | agree (3/3 cum.) | Haiku mean 39.7k (v3 42.0k → v4 37.4k); Sonnet 26k → 30k | OK |
| I5 (`v5`) | 44,995 | 44,214 | 24,175 | 16,764 | 19,889 | 9,665 | 100% (3 waived) | Haiku 5/5 → 5/5 (Δ0); Sonnet P16 0 → 0 (Δ0; partial on both arms) | agree (4/4 cum.) | Haiku v4 42.1k → v5 50.3k (+19%; P16 +59%, P27 +70%); Sonnet 35k → 35k | OK |
| I6 (`v6`) | 44,995 | 44,214 | 24,175 | 16,764 | 19,889 | 9,665 | 100% (6 waived) | not probed (plan: checker only) | — | — | OK |
| Close (`v7`) | 44,995 | 44,214 | 23,634 | 16,969 | 19,889 | 10,410 | 100% (22 waived) | Haiku 15/15 → 15/15 (`v0` → `v7`); Sonnet P21 1 → 1 | agree (5/5 cum.) | Haiku `v0` 64.0k → `v7` 60.8k; Sonnet 41k → 36k | OK |
| Review (`v8`) | 44,373 | 44,214 | 23,634 | 17,179 | 19,851 | 10,410 | 100% (30 waived) | no probes (content-only round) | — | — |

## Checkpoints

### I0 — 2026-12-09

- Observe: `v0` = 87 files (2.8 MB incl. `stubArchive/`). Checker baseline: 6 of 7 budgets over; 15 table defects (CP L62 row without closing pipe +
  9 blank lines inside the CP table, so CP rows from L63 on render outside the table; WS L100/L102 one row split by a blank line — the
  count-10 *Re-read before editing* directive; BY_PATTERN L18); 4 stale header dates; 211 unresolved refs (baseline for the delta); 7
  `concepts/_INDEX.md` entries without a file (mostly `ai-notes/` pointers and historical `TECHNICAL.md`); 10 card flags (6 promotion-due
  candidates, 2 status/Notes mismatches). Live `AP/` drift vs `d2f592f`: none at 15:50.
- Evaluate: feasibility of WS/CP ≤ 45 KB — Title + first Goal sentence + Evaluate + Act alone measures 40 KB (WS) and 50 KB (CP), so moving
  Notes out is not enough; card prose must be tightened (A5) and I3 merges matter for CP.
- Revise: no plan change. Knobs: compression — cards keep Goal/Evaluate/Act cues, drop rationale prose to evidence; probe counts as planned;
  staleness depth — one pass per file.
- Criteria gate: budgets, probes and scoring still right. Added one scoring note: a probe that cites the key file but answers from a sibling
  directive is a miss on "correct", a hit on "reached".

### I1 — 2026-12-09

- Observe: checker delta on `v1` — tables 15 → 0, stale header dates 4 → 0, new dangling refs 0, refs 211 → 210; central SL summary + SoT
  9.7 KB (budget met); MONITORING 32.5 → 28.2 KB. Coverage 100% (4 waivers: corrected echo lists, staged rule sentences, a cross-cell
  parse artifact); 1 logged status change (P1). Manual spot-check 5/5 found.
- Evaluate: staleness pass done once per in-scope file named in the plan. MONITORING retention rule removed 4 entries; the rest are
  live or not decidable without evidence I do not have (kept). WS/CP sizes barely moved (provenance was 1–5 KB): the budgets depend on I2/I3.
- Revise: MONITORING's remaining 3.2 KB → at I3, move directive-promotion triggers (e.g. *Status-promotion trigger: When localizing a
  bug…*) onto the directive's evidence entry with a one-line card note, and drop duplication between MONITORING entries and directives.
- Criteria gate: unchanged. Verdict: KEEP `v1`.

### I2 — 2026-12-09

- Observe: 119 directives → cards (WS 58, CP 61); full Direction + Notes verbatim in `WORKING_STYLE_EVIDENCE.md` (125 KB) and
  `CODING_PRINCIPLES_EVIDENCE.md` (132 KB). WS 124.3 → 54.4 KB, CP 122.5 → 51.0 KB (milestone 60–70 KB beaten). Coverage 100%.
  Paired probes P01–P08 (Haiku/low): 16/16 correct, key file reached 16/16 — REACH saturated again (MONITORING *Cold-AI discoverability
  probes* — second run consistent with the first); route directness similar (v2 arms open 5–10 files, v1 arms 5–11). Calibration
  P03 on Sonnet/low: correct on both arms; agreement with Haiku 1/1. Contamination: none; 2 out-of-root reads were refused by the
  sandbox classifier and not retried (A2 holds). One v2 probe called an unrelated docs MCP tool (menu only).
- Evaluate: A1 holds (no probe lost an act cue). A5: card prose shrank ~55% on WS and ~25% relative to the mechanical G/E/A extract on CP
  without a measured loss. Budget gap: WS −9.4 KB, CP −6.0 KB; non-card bytes: WS 11.9 KB, CP 3.4 KB.
- Revise: I3 must close the gap. Changes planned: placement moves (code-shape rows out of WS), clear merges only within one scope tag
  (absorbing a `[user]`/`[task]` row into a `[universal]` card would be a scope promotion — not allowed; P5 revised), WS § Retention and
  the legends to an on-demand companion with a pointer (provisional structure), MONITORING long entries compacted with full text in
  the archive. Probe criterion unchanged; because REACH saturates, the I3 probes target merged topics where the *answer* can degrade.
- Verdict: KEEP `v2` (coverage 100%, no regression on the governing model; under-claim: no gain measured).

### I3 — 2026-12-09

- Observe: 5 merges (same scope only), 4 placement moves, conventions → `CATALOG_CONVENTIONS.md` (provisional), MONITORING compacted
  (5 entries; full text in the archive). WS 54.4 → 45.0 KB, CP 51.0 → 44.2 KB, MONITORING 28.2 → 24.2 KB — all three within budget.
  Coverage 100%. Probes P17–P22 (merged/moved topics, Haiku): 12/12 correct; calibration P19 Sonnet 2/2; agreement holds.
- Evaluate: budgets met only with ~40 card trims; WS sits 16 B under its budget (P6). Card trimming hit diminishing returns (four
  passes, < 300 B each in the last two) — the next structural lever would be a split by section, not more wording cuts.
  Duplicates report 3 = compacted MONITORING fields repeated verbatim in the archive's full text (expected).
- Revise: no plan change for I4–I5. Knob: I4/I5 are mechanical (index compaction, topic split, digest) — fewer judgment calls,
  probes ≈ 6 and ≈ 5 as planned.
- Verdict: KEEP `v3`.

### I4 — 2026-12-09

- Observe: `concepts/_INDEX.md` 28.4 → 16.8 KB (over-long concept lines cut to one line; full lines verbatim in `concepts/_INDEX_DETAIL.md`);
  `circuitpython-runtime.md` split into four topic files (`-memory`, `-asyncio`, `-performance`, `-language`), the original kept as hub with
  stub headings so inbound refs resolve; `_RELATIONS.md` wired. WS/CP card refs pointed at the topic files (WS 44,995 B, CP 44,214 B).
  new_dangling 0; coverage 100%. Probes P11–P14, P23, P24 (Haiku): 12/12 correct; Sonnet calibration P11 2/2.
- Evaluate: probes followed the hub stubs to the topic files (P24 v4 explicitly); the Sonnet v4 arm answered from CONCLUSIONS + hub without
  opening the topic file — still correct. Haiku tokens fell 11% on the candidate. First run used abbreviated file names in stubs
  (`-asyncio.md`), which produced dangling refs and `_INDEX` gaps — fixed by full names; the tooling sidecar entries now carry a
  "Sidecar notes" line instead of a cut.
- Revise: no plan change. Other oversize concept files (`tooling.md` 59.6 KB, `circuitpython-runtime-performance.md` 40 KB) are deferred to
  `MAINTENANCE_BACKLOG.md` at close — the I4 target was `_INDEX` ≤ 20 KB and it is met.
- Verdict: KEEP `v4`.

### I5 — 2026-12-09

- Observe: exp16 `CONTEXT.md` 55.0 → 19.9 KB — resumption entries dated before 2026-12-07 moved verbatim to `CONTEXT.history.md` (37.3 KB),
  a digest replaces the 12-07 entry (full text in history). `CONCLUSIONS.md` 50.0 KB: dated review sections + § Invalidated moved verbatim to
  `CONCLUSIONS.archive.md` (14.4 KB), pointers stay. Coverage 100%; new_dangling 0. Probes P15, P16, P25–P27 (Haiku): 10/10 correct;
  Sonnet calibration P16 partial on both arms (tier label not read: one grep, boot reads skipped) — Δ0, agrees with Haiku.
- Evaluate: correctness held, but candidate Haiku cost rose 19% (P27 +70%: answer now sits in `CONCLUSIONS.archive.md`; P16 +59%). Leading
  indicator: moving content to a sibling archive costs search effort, not correctness. Within tolerance (no correctness loss; budget is the
  fixed target). P26's answer now lives only in `CONTEXT.history.md` (2026-12-02) — found via grep.
- Revise: no plan change. Note for close: the history/archive pointers in `CONTEXT.md` / `CONCLUSIONS.md` should name what moved (date range,
  section names) so a reader can route without grepping — checked in the nav sweep.
- Verdict: KEEP `v5`.

### I6 — 2026-12-09

- Observe: budgets staged into `00 § Maintenance` (item 7) and `04 § M5`; `00 § Active Retrieval` "In brief" corrected (it listed
  CODING_PRINCIPLES as always-read, contradicting M5). `check_budgets.py` added to `lifecycle-kit/harness/` (stdlib; `--hook` mode) and
  tested: `v6` all within budget (exit 0, hook silent); `v0` six files over (warning block). SessionStart hook staged in
  `WD/outside-repo/hooks/` with the size warning and the "read them in sections" text replaced; tested against `v0`/`v6` copies.
  `reference/flexible-plans-for-ai-execution.md` 8.7 → 13.1 KB (+ loop bounds, recoverability-keyed defaults, both-levels learning,
  end-of-planning path + kickoff shape); `_INDEX` row updated. WS evidence: two application entries; Last Applied 2026-12-09 on both
  cards, counts unchanged. Coverage 100% (3 new waivers for the staged rewordings); new_dangling 0; `06` + grant ledger byte-identical.
- Evaluate: target 4 (guard) and target 5 (HA `14` discipline in the persona) are met on the candidate; the guard fires in Claude Code
  only (Cursor has no SessionStart hook) — Cursor relies on the M5 health-check sentence. Two promotion conditions surfaced (P8, P9) —
  parked, not self-applied.
- Revise: no plan change. Close next.
- Verdict: KEEP `v6`.

### Close — 2026-12-09

- Observe: nav sweep — new `scripts/sections.py` (section-reference check) found 5 references broken by moves (WS § Retention → 
  `CATALOG_CONVENTIONS.md`; exp16 `CONCLUSIONS.md § 2026-10-17` → archive); fixed, plus `00` file table + SoT map rows for the new files,
  `03` item 1 / Stop hook / in-AP skills / `/wake` routing incidents to `*_EVIDENCE.md` (rules + outside-repo staged). Learnings: L1 =
  concept `ai-tooling.md § Cold-AI retrieval probes` (MONITORING entry resolved and archived), kit instruments `harness/cycle-2026-12/`,
  lifecycle-kit README; L2 = MONITORING *The size-budget guard is automatic only in Claude Code*, backlog items. CHANGELOG cycle entry,
  backlog, ai-tooling SESSION_LOG / CONTEXT, central living-summary line. Files absent vs `v0`: none. Pool sweep `v0` vs `v7`: Haiku
  15/15 → 15/15; Sonnet P21 1 → 1. Coverage 100% (22 waived); new_dangling 0; `06` + grant ledger identical; `v0` digest OK.
- Evaluate: Done criteria — budgets met; coverage 100%; no regression on the governing model; anti-criteria hold. "Every in-scope file
  passed once through checker + read": every file passed the checker; files were read where a transform or the nav sweep touched them,
  not each one whole — stated in the review. Checker `index` findings (3) are false positives (mentions of `TECHNICAL.md`, `CLAUDE.md`,
  `CONCLUSIONS.md` in prose); `dups` (4) are the archive's verbatim full text and the topic files' shared header line.
- Revise: none — the run ends here. Verdict: KEEP `v7` as the candidate. Switchover not started (needs Alex's grant).

### Review round — 2026-12-09 (`v8`)

- Trigger: Alex answered P4–P9 and asked for reference repair (Sonnet/medium classifiers, then a stronger pass) and a diminishing-returns watch.
- Done: P5 card retired to `WORKING_STYLE_EVIDENCE.md § Retired`; P8 promoted; P6 WS budget 50 KB; P9 method concept referencing the
  high-assurance method; refs: 3 file + 7 section pointers fixed, 5 left with no clear successor (`work/reffix/`). Ledgers: 8 waivers,
  2 status changes.
- Observe: the close check missed 4 section pointers broken by the cycle's own move of § Retention; corrected in `SWITCHOVER-REVIEW.md`.
- Evaluate: coverage 100% (30 waived), new_dangling 0, budgets OK, `v0` digest OK, `06` + grant ledger identical. No probes (content only).
- Revise: none. Verdict: KEEP `v8` as the candidate. Diminishing returns reached for reference repair (the remaining unresolved
  references are not broken). Switchover not started.
- P7 answered (Alex: "consistent enough"): `v9` = `v8` + his scope note in both line-length evidence entries, backlog item closed. Coverage 100% (30 waived), new_dangling 0, `v0` digest OK. KEEP `v9`.
- Staging set up (Alex): `staging/` README + `ACTIVE` (opt-in) + this chat's entries S1–S7; staged hooks read the marker (tested). KICKOFF fold-in now includes staged entries and the `all` → `off` mode steps.

## Switchover

Grant: Alex, 2026-12-10 (switchover chat). Candidate `v15`; baseline `d2f592f`; repo HEAD at start `fe73389`.

- 2026-12-10 — status line written in `plan_v1.2.md`. Step 0: asked Alex to confirm other persona-writing chats are paused; waiting.
- 2026-12-10 — note: `RESUME.md` line "candidate = `personas/v14/`" is stale (grant and `SWITCHOVER-REVIEW.md` name `v15`); `v15` used.
- 2026-12-10 — Step 0: Alex confirmed no other AI chat writes the persona. `v0check.sh` OK.
- Step 1: switchover patch sha256 = fold-in patch (`caa08197…`) → no new live hunk; `untracked.txt` empty; HEAD `fe73389`, no uncommitted persona files.
- Step 3b: exp16 S4 was the only `pending` entry → `v16` (`foldin/LOG.md § v16`). Verify round 1 clean (coverage 100%, 48 waived; new_dangling 0; sections 54; budgets ok; index current; `v0` OK; `06` + ledger identical). 1 of ≤ 3 rounds used.
- Step 4: `ACTIVE` → `mode: all`; re-diff sha256 unchanged; no entry newer than the fold-in.
- Plan step 3: nothing uncommitted to commit; annotated tag `persona/pre-2026-12-switch` on `fe73389`.
- Mirror: `rsync -a` (no `--delete`) of `v16/.cursor/` over live `.cursor/`. Post-mirror: whole-tree diff vs `v16` clean (excluding live-only `.claude/`, `.pytest_cache/`, the skill-catalog zip — outside `.cursor/`, untouched); no live-only file in `.cursor/`; `06` + grant ledger byte-identical to `v0`.
- Commit `f646242` (only `ai-persona/.cursor`, 57 files) + annotated tag `persona/2026-12-cycle`.
- Outside-repo: originals' sha256 = `ORIGINAL.sha256`; staged copies match their `.diff`s; backed up to `outside-repo-backup/` (+ `BACKUP.sha256`, verified); installed hooks (Session Start, Stop) and `/wake` SKILL.md; `bash -n` OK.
- `ACTIVE` → `mode: off`.
- Step 7 reconcile: `MAINTENANCE_BACKLOG.md` cycle item → Completed with tags; ai-tooling `CONTEXT` resumption + `SESSION_LOG` entry; `CHANGELOG.md § 2026-12-10 — switchover`. Commit `163a719` (4 persona files). Index current, budgets ok after the edits.
- Step 8 smoke test: installed SessionStart hook run → no size or stale-index warning. M5 files each read whole in one Read call: `DIRECTIVES_INDEX.md`, `WORKING_STYLE.md`, `CODING_PRINCIPLES.md`, `MONITORING.md`, `projects/_INDEX.md`, `concepts/_INDEX.md`, exp16 `CONTEXT.md`, central `SESSION_LOG.md` summary + SoT map (lines 1–57). PASS.
- Health notes (not fixed, report only): WS header "Last updated: 2026-12-09" while one card has Last Applied 2026-12-10 (checker `dates` 1); roster last-touched for exp16 / ai-tooling still 2026-12-09.
- Switchover DONE. Not pushed.
