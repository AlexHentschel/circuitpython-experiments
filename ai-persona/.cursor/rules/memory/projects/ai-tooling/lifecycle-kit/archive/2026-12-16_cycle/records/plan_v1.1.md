# Memory-maintenance cycle 2026-12-16 — plan v1.1

Status: **executing** (execution granted by `KICKOFF.md`, Alex, 2026-12-16; switchover NOT granted). Prior version and the lens
sweep that produced this one: `plan_v1.0.md`, `reviews/sweep-1__v1.0-to-v1.1.md`.
Working folder (gitignored): `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-16_memory-maintenance-cycle/`
(below `WD/`). Persona root `AP/` = `/Users/alex/Development/VsCode/CircuitPython/ai-persona/`; repo root its parent, branch
`alex/PlanetX-motor`, HEAD `6489c6d` + 4 uncommitted memory files (`WD/v0-uncommitted.patch`).

## Glossary

As in `memory/projects/ai-tooling/lifecycle-kit/archive/2026-12_cycle/records/plan_v1.2.md § Glossary` (card, evidence file, `v0`,
probe / arm / paired probe, claims coverage, fold-in, switchover, Alex's verbatim framing), plus: **waiver** — an inventory item changed
on purpose, with one reason (`ledger/waivers.tsv`); **headroom** — bytes left under a budget; **window rule** — § Iterations.

## Diagnosis (measured on `v0`, 2026-12-16 05:05)

Six days after cycle 2026-12 went live (`f646242`, 2026-12-10). The structure from that cycle holds (cards + evidence files, directive
index up to date, 0 index misses recorded in its § 9); the pressure is regrowth, almost all from exp16 (board work, strip review, motor bug).

| File | Budget | 2026-12-10 | `v0` | Note |
|---|---|---|---|---|
| `universal/MONITORING.md` | 30,000 | 26,961 | **30,965 OVER** | 21 entries; schema says 2–4 lines per entry, 9 entries are longer; +4 KB in 6 days (exp16 review entries) |
| exp16 `CONTEXT.md` | 20,000 | 18,215 | **21,019 OVER** | Resumption point lacks the 2026-12-15/16 motor work (zero-read bug); 3 older resumption entries still inline |
| `concepts/_INDEX.md` | 20,000 | 17,625 | 19,212 (96%) | 4 lines > 400 chars (one 1,184) |
| `universal/WORKING_STYLE.md` | 50,000 | 47,745 | 47,745 (95%) | no growth since the cycle |
| `universal/CODING_PRINCIPLES.md` | 50,000 | 45,257 | 46,639 (93%) | header date stale (2026-12-10 vs newest 2026-12-11) |
| central living summary + SoT map | 12,000 | 10,410 | 10,567 (88%) | routing line names 4 of 6 projects |
| `DIRECTIVES_INDEX.md` | 30,000 | 16,964 | 17,091 (57%) | ok |

Unbudgeted, past one Read call (on-demand files; noise in keyword searches; backlog items):

| File | 2026-12-10 | `v0` |
|---|---|---|
| exp16 `SESSION_LOG.md` | 259,887 | 322,374 (317 entries; order mixed below the top; `## Open Questions` at line 1270; stale "Current state (2026-10-10)") |
| `universal/CHANGELOG.md` | 118,935 | 120,874 |
| exp14 `SESSION_LOG.md` | 106,908 | 106,908 (project idle since 2026-08-23) |
| exp16 `CONCLUSIONS.md` | 50,008 | 89,250 (+39 KB; motor rows up to 6.5 KB per cell; several rows tagged `evidence-supported` sit in § Unverified; resolved / strike-through rows kept "for history") |
| `concepts/tooling.md` | 59,590 | 60,869 (12 concepts; one 14 KB) |
| `concepts/circuitpython-runtime-performance.md` | 40,213 | 50,485 (native/viper 13 KB, measured timings 16 KB) |

Other `v0` findings: `checker.py` — 3 table defects (all in read-only archive records), 1 stale header date (CP), 6 long duplicates
(MONITORING ↔ ARCHIVE pairs by design, evidence quotes), 3 promotion-due cards (bar check); `sections.py` — 77 unresolved section refs
(baseline; delta is what counts); staleness spotted while reading: ai-tooling `CONTEXT.md` (names the 2026-09 branch as current, an old
HA method path, "being cleaned" for removed folders), central living summary routing line.

## Targets [fixed]

1. Every budgeted session-start read under budget **with headroom** (prior run's § 10 tuning: both near-limit files overflowed the same
   day). Close criterion: MONITORING ≤ 24,000 B (80%); exp16 CONTEXT ≤ 16,000 B (80%); concepts `_INDEX` ≤ 17,000 B (85%); the others
   keep at least their `v0` headroom. WS / CP: no target beyond "no growth" (slow growth; the index is the session-start read).
2. Backlog items done: session-log + CHANGELOG archives, oversize concept files split, exp16 CONTEXT pointer to the motor work.
3. Staleness / correctness / cross-link sweep, light (one pass per touched file; persona-wide only for the items in § Diagnosis).
4. Zero durable loss: every `v0` inventory item (19,387: 120 directives, 1,424 quotes, 1,294 headings, 16,549 text fragments) found by
   content in the candidate; intentional changes as waivers with a reason.
5. Regrowth guard strengthened where the diagnosis shows the cause (MONITORING entry length; on-demand logs), staged for Alex.

## Decisions taken (Alex) — do not re-ask

Carried from `KICKOFF.md`: plan + execute granted; switchover not; work on copies in `WD/`; no live edits, no git writes, no deletions;
`00`/`04`/`06` wording proposals staged only; probes allowed with the prior run's model choices and caps; park questions with defaults.
Carried from cycle 2026-12 (`lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md § 6`): merges autonomous with summed counts, quotes verbatim;
clear promotions autonomous by the high-assurance framing, unclear ones parked; leave headroom to learn; probes Haiku/low + Sonnet/low.

## Scope

| Set | Paths | Treatment |
|---|---|---|
| Edit set (on copies) | `AP/.cursor/rules/**` except the read-only archive `memory/projects/ai-tooling/lifecycle-kit/archive/**` | transform in `v1…vN` |
| Outside repo | hooks, skills | not touched (KICKOFF hard stop); proposals only |
| Read-only | the archive records; HA persona; project repos | never edited |
| Out of scope (parked with a default) | new directives; WS/CP card trims or merges; promotions that need Alex; the directive index `provisional → confirmed`; exp16 CONCLUSIONS topic split of the motor rows; moving project findings into `concepts/` | listed in `SWITCHOVER-REVIEW.md § Parked` |

## Constraints and anti-criteria [fixed]

- `v0` = working-tree copy (not `git archive`, which would drop the 4 uncommitted edits); `ref.sha256`; `v0check.sh` at every checkpoint.
- Fold-in reference: `v0` is a working-tree copy, so the fold-in diff is `diff -ruN WD/personas/v0/ai-persona/.cursor <live .cursor>` plus
  new untracked files (not `git diff <commit>`).
- Coverage corpus excludes the read-only lifecycle-kit archive (it quotes live text; a loss could hide behind it); `blocks.py` proves
  archive moves verbatim (multiset of entry blocks, live + archive = `v0`).
- Learnings of this run are staged in `WD/staging/`, folded into the candidate at Close; no live memory write (Stop hook answered so).
- Copy-forward only (`scripts/newversion.sh`); never edit an earlier version; no `rm` anywhere.
- Byte-identical at the end: `06-destructive-operations.mdc`, `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md`, the lifecycle-kit archive.
- A move is verbatim (byte-identical text blocks); archives keep original order; every move leaves a pointer naming what moved.
- No invented incidents, counts or outcomes; a count never decreases except by a logged merge; no `[universal]` promotion; Alex's
  verbatim framing unchanged.

## Iterations [approach provisional — re-plan at each checkpoint]

Each: copy → fresh look → change list → apply with `ledger/MIGRATION.md` in lockstep → `coverage.py`, `checker.py --delta v0`,
`sections.py` (after every move, prior run's lesson) → probes where the change moves answers → KEEP / discard → checkpoint in `HEARTBEAT.md`.

| It | Work | Expected effect |
|---|---|---|
| I1 Hygiene + staleness | header dates; ai-tooling CONTEXT staleness; central routing line; exp16 CONCLUSIONS rows in the wrong tier section; MONITORING retention review (closed / settled entries) | small |
| I2 MONITORING | long entries → 2–4-line live entries (Observation / Trigger / Action / First observed / Scope), full text verbatim to `MONITORING_ARCHIVE.md § Full text of compacted live entries` (P8 precedent) | ≤ 24 KB |
| I3 exp16 digest | CONTEXT: 2026-12-10 and 2026-12-07/08 resumption entries → `CONTEXT.history.md` verbatim; one 2026-12-16 line pointing at `ZERO_READ_BUG.md`; CONCLUSIONS (hot live file, so only): rows that say they are history only → `CONCLUSIONS.archive.md`; rows tagged `evidence-supported` sitting in § Unverified → § Evidence-Supported, text unchanged | CONTEXT ≤ 16 KB |
| I4 Log archives | exp16 + exp14 `SESSION_LOG.md`, `CHANGELOG.md`: older entries verbatim to `<name>.archive.md` (window rule below); pointer line; section-ref sweep | live logs read in one call |
| I5 Concepts | `tooling.md` and `circuitpython-runtime-performance.md` split into topic files (hub keeps stub headings, as for `circuitpython-runtime.md`); `_INDEX` long lines → `_INDEX_DETAIL.md` | `_INDEX` ≤ 17 KB; concept files ≤ 30 KB |
| I6 Guard (staged) | `check_budgets.py` reports headroom; proposed rule text for the log-archive window and MONITORING entry length; lifecycle-kit + concept learnings | — |
| Close | nav sweep, full probe sweep, CHANGELOG / backlog / ai-tooling entries on the candidate, `SWITCHOVER-REVIEW.md`, `SWITCHOVER-KICKOFF.md`, draft experiment log | all targets |

Window rule for on-demand logs (proposal): the live file keeps the newest entries that fit one Read call (target ≤ 60 KB) and at least the
last two entries; older entries move verbatim, original order, to `<name>.archive.md` in the same folder; the live file's header says
what moved and where. Session logs cut at a date boundary. Non-entry sections (`## Open Questions`, a living summary, a `## Sessions`
heading) stay live; a dated snapshot that calls itself stale moves with its month.

## Measurement

- Mechanical: budgets + headroom; coverage 100% (waivers listed); `sections.py` / `checker.py` deltas vs `v0` = 0 new.
- Spot-check: 5 random inventory items per iteration (`coverage.py --spot 5`), read by hand.
- Probes (pre-registered in I0, before any transform; limitation: the same chat writes probes and transforms): paired `v0` vs candidate, Haiku/low main arm, one Sonnet/low calibration pair per
  measured iteration; brief confined to the snapshot; score correctness first, then files opened and tokens per run. ≈ 5 pairs per
  moving iteration (I2–I5) + 10-pair close sweep; cap 80 runs.
- Verdict: KEEP if coverage 100% and no probe regresses on the governing model.

## Loop bounds and failure defaults

Prior plan's tables apply (`2026-12_cycle/records/plan_v1.2.md`): iteration cap 8; 1 re-run per prior-arm miss; context at ~2/3 →
finish the iteration, write `RESUME.md`, stop (`RESUME.md` kept current at every checkpoint); probes unavailable → mechanical-only, marked "unmeasured"; `v0` drift → hard stop.

## Done

Targets met (or a measured near-irreducible finding); coverage 100%; no probe regression; anti-criteria hold; `SWITCHOVER-REVIEW.md` +
`SWITCHOVER-KICKOFF.md` written; final message asks Alex for the switchover grant.
