# Sweep 1 — plan v1.0 → v1.1 (end-of-planning lens pass)

Method: the lenses of the prior run's sweep (`lifecycle-kit/archive/2026-12_cycle/records/reviews/sweep-1__v1.1-to-v1.2.md`, from
HA `14-plan-authoring.mdc` via this persona's `reference/flexible-plans-for-ai-execution.md § End-of-planning path`). One sweep.

## Lens 1 — general audit

| # | Finding | Change in v1.1 |
|---|---|---|
| 1.1 | Baseline is a working-tree copy, not a commit, so the prior run's fold-in (`git diff <baseline commit>`) does not apply. | Fold-in diff = `diff -ruN WD/personas/v0/ai-persona/.cursor <live .cursor>` plus new untracked files; recorded in the switchover spec. |
| 1.2 | The coverage corpus is "every text file under the candidate's `.cursor/`". The read-only lifecycle-kit archive quotes much live memory text (staging entries, MIGRATION, SWITCHOVER-REVIEW), so a fragment lost from a live file could pass because an archived record still contains it. | `coverage.py` excludes `memory/projects/ai-tooling/lifecycle-kit/archive/` from the corpus (the inventory already excludes it). Logged as an instrument fix before the first transform. |
| 1.3 | Fragment coverage alone cannot prove a move is verbatim (it checks ≥ 30-char fragments). | New `blocks.py`: for each archived file pair, the multiset of `##`-entry blocks of live + archive equals `v0`'s, byte for byte (header pointer line excepted). |
| 1.4 | exp16 `CONCLUSIONS.md` is the hottest live file (4 uncommitted edits last night; motor rows still changing). Reshaping it raises fold-in cost. | I3 limits CONCLUSIONS to (a) rows that say they are history only → `CONCLUSIONS.archive.md`, (b) rows tagged `evidence-supported` that sit in § Unverified → § Evidence-Supported, unchanged text. A topic split of the motor rows is parked for Alex. |
| 1.5 | The session-log window rule could move non-entry sections. | Non-entry sections stay live (`## Open Questions`, `## Project living summary`, `## Sessions` heading). exp16 `## Current state (2026-10-10)` says "Stale snapshot" of itself: it moves with the 2026-10 entries (ledgered). |
| 1.6 | `00 § Maintenance` item 2 says "Read `universal/CHANGELOG.md` first; recall past compaction failures"; an archive hides old failures. | CHANGELOG pointer line names the archive and the date range; compaction failures are also in `reference/06-failure-modes.md` (cited by `00`). No rule change. |

## Lens 2 — autonomy hardening

| # | Failure | Default |
|---|---|---|
| 2.1 | This chat booted the whole persona and the prior run's records before planning; context is the binding resource. | `RESUME.md` written now and refreshed at every checkpoint; at ~2/3 context finish the iteration and stop. |
| 2.2 | The Stop hook asks for a live memory write after each turn; the KICKOFF forbids live edits. | Learnings from this run are staged in `WD/staging/` (one file) and folded into the candidate at Close; the hook is answered "No memory update needed" for live, naming the staging file. |
| 2.3 | Probes unavailable or capped. | Prior defaults (wait, retry once, smaller waves; degraded mode = mechanical only, "unmeasured"). |
| 2.4 | An ambiguous placement (e.g. motor findings → `concepts/nezha.md` vs exp16 CONCLUSIONS) | Park with default "leave in place". Never guess a deep bucket (`04 § Placement gate`). |

## Lens 3 — self-monitoring

| # | Finding | Change |
|---|---|---|
| 3.1 | Probes must not be written after the transform they test (prior run's § 10). | Probe pool pre-registered in I0 (before any transform), keys verified on `v0`; limitation logged: same chat writes and transforms. |
| 3.2 | Token cost was a secondary metric last run. | Tokens per run recorded on every probe row; archive moves judged on correctness first, tokens second. |
| 3.3 | Spot-check | 5 random inventory items per iteration (`coverage.py --spot 5`), read by hand. |

## Lens 4 — cold-AI readability

| # | Finding | Change |
|---|---|---|
| 4.1 | Terms used without definition (card, arm, waiver, fold-in, switchover). | Glossary: cites the prior plan's glossary (`2026-12_cycle/records/plan_v1.2.md § Glossary`) plus the two new terms (window rule, headroom). |

## Lens 5 — scope cutoff

| # | Finding | Change |
|---|---|---|
| 5.1 | Out-of-scope list missing; risk of drift into card trims or new directives. | Explicit out of scope: new directives, WS/CP card trims or merges, promotions that need Alex, the index `provisional → confirmed` decision, exp16 CONCLUSIONS topic split, moving project findings into `concepts/`. Each becomes a parked item with a default. |

## Not changed

Targets 1–5, iteration order, probe models and caps.
