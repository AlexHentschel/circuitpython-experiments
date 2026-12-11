# Memory-maintenance cycle 2026-12 — plan v1.2

Status: **execution GRANTED** (Alex, 2026-12-09) for iterations I0–Close on staged copies. **switchover GRANTED (Alex, 2026-12-10)** — **DONE 2026-12-10**: candidate `v16`, commit `f646242`, tags `persona/pre-2026-12-switch` / `persona/2026-12-cycle`; log `HEARTBEAT.md § Switchover`.
Prior versions and the lens-sweep notes that produced this one: `plan_v1.0.md`, `plan_v1.1.md`, `reviews/sweep-1__v1.1-to-v1.2.md`.

Working folder (gitignored): `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/`
(below `WD/`). Persona root: `/Users/alex/Development/VsCode/CircuitPython/ai-persona/` (below `AP/`). Repo root is its parent
(`CircuitPython/`), branch `display-verb-grid`. **Baseline commit `d2f592f`** ("AI memory: maintenance-cycle baseline").

## Glossary

- **Card** — a directive row in the always-read catalog, reduced to: title, Goal / Evaluate / Act, scope, reinforcement count, status,
  Last Applied, siblings, and a link to its evidence entry.
- **Evidence file** — on-demand companion of a catalog holding each directive's dated incidents, Alex quotes and rationale, one entry
  per directive under a heading equal to the directive title (file names provisional, e.g. `universal/WORKING_STYLE_EVIDENCE.md`).
- **`v0`** — frozen reference copy of the persona at the baseline commit; `v1…vN` — working copies, one per iteration.
- **Probe / arm / paired probe** — a probe is a subagent that answers one question from a persona snapshot; an arm is one snapshot
  (prior or candidate); a paired probe runs the same question on both arms with the same model and effort; the **delta** between arms is
  the measurement.
- **Claims coverage** — every item in the I0 claims inventory is found by content in the candidate (relocated is fine, missing is not).
- **Fold-in** — porting live persona edits made after the baseline into the candidate before switchover.
- **Switchover** — replacing live `AP/.cursor/` with the candidate (human-gated, separate chat).
- **Alex's verbatim framing** — text in quotes attributed to Alex, and any Direction text a row marks as stated by Alex. It moves
  verbatim and is never reworded.

## Targets [fixed]

1. The session-start read order (`AP/.cursor/rules/04-multi-project.mdc § M5`) runs in full: each always-read file is read whole in one
   Read call. Initial budgets: `WORKING_STYLE.md`, `CODING_PRINCIPLES.md` ≤ 45 KB each; `MONITORING.md` ≤ 25 KB; `concepts/_INDEX.md`
   ≤ 20 KB; central `SESSION_LOG.md` living summary + Source-of-truth map ≤ 12 KB; active-project `CONTEXT.md` ≤ 20 KB (exp16 tested).
2. Alex's scope words (2026-12-09): "apply staleness sweeps across the persona, consolidate bloat, fix incorrect aspects, add missing
   cross links".
3. Zero durable loss: every directive, count, status, Last Applied date, incident and Alex quote reappears by content.
4. A guard keeps the budgets from silently regrowing.
5. The adaptive-planning discipline of HA `14-plan-authoring.mdc` is part of this persona.

Diagnosis with measured sizes: `plan_v1.0.md § Diagnosis`.

## Decisions taken (Alex, 2026-12-09) — do not re-ask

| Topic | Decision |
|---|---|
| Catalog structure | Cards + evidence files |
| Merges | Autonomous; counts summed; quotes kept verbatim; merge table reviewed at the end; unclear cases unmerged and listed |
| Extra scope | Persona-wide staleness sweep; `concepts/_INDEX.md` + `circuitpython-runtime.md` split; exp16 `CONTEXT`/`CONCLUSIONS` slimming; regrowth guard (rule budget + SessionStart-hook size warning) |
| Staging | Work on copies; switchover is a short human-authorized step with fold-in; commits allowed on `display-verb-grid` for files in `AP/` |
| Probes | Subagents allowed: `haiku`/`low` main arm, ≤ 100 runs, no count cuts for cost (report tokens per probe after wave 1); `sonnet`/`low` calibration arm of 10 runs; no other subagents |
| Method | HA's maintenance-cycle method, taking what fits |

## Scope

| Set | Paths | Treatment |
|---|---|---|
| Edit set (on copies) | `AP/.cursor/rules/**` (rules `00`–`04`, `COLLABORATOR_GUIDE.md`, `mandates/`, `memory/`, `reference/`), `AP/.cursor/skills/**`, `AP/.gitignore` | transform in `v1…vN` |
| Nav-only, outside repo | `~/Development/claude-code/hooks/ai-persona-session-start.sh`, `ai-persona-stop.sh`; `~/Development/claude-code/skills/wake/`, `persona-knowledge-bridge/`; `~/.cursor/skills/handoff-exec-prompt/reference.md` | staged copies in `WD/outside-repo/`; installed only at switchover |
| Read-only | HA tree `/Users/alex/Git/onflow/high-assurance-engineering/`; project repos (exp16 code etc.) | never edited |
| Out of scope | `AP/stubArchive/`, Claude auto-memory, `~/Git/claude-persona` | untouched |

## Constraints and anti-criteria [fixed]

- `v0` = `git archive d2f592f ai-persona/` extracted into `WD/personas/v0/`; sha256 manifest `WD/ref.sha256`; re-checked at each
  checkpoint (drift = hard stop). Live `AP/` will drift (other chats); that is fold-in material, not a stop.
- Copy-forward only: `v(k)` starts as a copy of `v(k-1)`; never edit a prior version; no `rm` anywhere.
- No live edit in `AP/`, no outside-repo edit, no git write, no tag before the switchover grant.
- Must hold at the end: `06-destructive-operations.mdc` and `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md` byte-identical to `v0`;
  `reference/` snapshot bodies unchanged except links, `reference/_INDEX.md` and the I6 planning refresh; no invented incidents, counts
  or outcomes ("evaluation due" where an outcome is unknown); a reinforcement count never decreases except through a logged merge
  (summed); no `[universal]` promotion; Alex's verbatim framing unchanged.
- Counts, status and promotion bars stay on the cards (the learning mechanism reads them).

## Authority [fixed]

| Class | Handling |
|---|---|
| Target-preserving work on copies: transforms, merges per decision, staleness/correctness fixes backed by a source, cross-links, scripts, probes within budget | autonomous; logged in `WD/ledger/MIGRATION.md` |
| Wording changes to always-on rules `00`–`04`, `COLLABORATOR_GUIDE.md` | staged on the copy; listed in `WD/SWITCHOVER-REVIEW.md`; continue |
| Merge or correction where evidence and Alex's framing conflict; a criterion added by execution; scope growth beyond § Scope | park in `SWITCHOVER-REVIEW.md` with a recommended default; continue with the conservative default (no merge, no scope growth) |
| Load-bearing assumption invalidated (below) | follow its exit ramp; record in `HEARTBEAT.md § Decisions`; continue with what remains valid |
| `06`, grant ledger, live edits, outside-repo installs, git writes, deletions | blocked until the switchover grant |

## Iterations [approach provisional — re-plan at each checkpoint]

Every iteration: copy `v(k-1)` → `v(k)`; look at `v(k-1)` fresh (do not inherit earlier framing); change list; apply with
`MIGRATION.md` in lockstep (each unit: migrated / abstracted with detail kept beneath / dropped-low-sensitivity + reason; never drop
behaviour, Alex feedback or the sole instance of a grounding fact); measure; verdict KEEP or discard `v(k)` and continue from `v(k-1)`;
checkpoint.

| It | Work | Instrument | Size milestone (leading indicator) |
|---|---|---|---|
| I0 Prep | `v0` + `ref.sha256`; `WD/scripts/`: mechanical checker (file sizes; table column counts; blank lines inside tables; header date vs newest dated entry; unresolved path refs, all reference forms; `_INDEX` ↔ file coverage; duplicate paragraphs > 200 chars; card status/count consistency), claims inventory (WS, CP, MONITORING, `concepts/*`, exp16 `CONTEXT`/`CONCLUSIONS`: titles, scope, counts, status, dates, quoted text, factual sentences), coverage checker; probe pool ≈ 15 (ambiguous-entry and specific; each key = expected answer facts + accepted file set per arm; every key verified on `v0`); `HEARTBEAT.md`, `MIGRATION.md`, `SWITCHOVER-REVIEW.md` | baseline report | — |
| I1 Hygiene + staleness | table repairs; header provenance chains → `CHANGELOG.md`; status/count inconsistencies; promotion-due rows by each file's own bar (list, do not self-promote to `[universal]`); stale items persona-wide (MONITORING per its retention rule; central SESSION_LOG open questions, mandate notes, struck-through history; roster statuses; WS `[task]` row; empty Hypothesis section per its watch-for; `Last updated` lines; DN-MP-1); incorrect statements (e.g. hook-era file sizes, rules naming only Cursor where Claude Code also hosts); missing cross-links | checker delta; coverage | small |
| I2 Cards + evidence | WS and CP split into cards + evidence files; Agent-written Direction prose tightened; headings kept | coverage; paired probes ≈ 8 | WS, CP ≈ 60–70 KB |
| I3 Consolidation | clusters re-derived from the inventory (`plan_v1.0.md § Content debt` is a start): merge, fold under an umbrella, or keep as cross-linked siblings; placement re-check (code shape → CP, collaboration → WS); merge table | coverage; paired probes ≈ 6 on merged topics | WS, CP ≤ 45 KB |
| I4 Concepts | `_INDEX.md` to one line per concept; `circuitpython-runtime.md` split into topic files, original kept as hub with stub headings so inbound refs resolve; `_RELATIONS.md` wired; other oversize concept files checked | resolve-all-links; paired probes ≈ 6 | `_INDEX` ≤ 20 KB |
| I5 exp16 digest | `CONTEXT.md` → digest + verbatim `CONTEXT.history.md`; `CONCLUSIONS.md` → active claims + archive sibling with pointers; last because exp16 is the most-edited live area | coverage; paired probes ≈ 5 | `CONTEXT` ≤ 20 KB |
| I6 Guard + planning | budgets into `00 § Maintenance` + `04 § M5` health check (staged); budget checker script tracked in `AP/`; SessionStart-hook size warning (staged copy); refresh `reference/flexible-plans-for-ai-execution.md` from HA `14` (end-of-planning lens path, loop-bounding check, recoverability-keyed autonomy defaults, both-levels learning target, kickoff shape) + `reference/_INDEX.md`; this cycle logged as an application on WS *Flexible-plan layered commitment* and *Internally iterate a non-trivial plan* (evidence; no self-promotion) | checker on candidate | — |
| Close | nav sweep of every surface naming a moved/split file (rules, `reference/_INDEX.md`, central SoT map, skills in and outside `AP/`, hooks, ai-tooling `lifecycle-kit/README.md`); full pool sweep `v0` vs final; files-absent-vs-`v0` list; `CHANGELOG.md`, `MAINTENANCE_BACKLOG.md` (deferred items), ai-tooling `SESSION_LOG`/`CONTEXT` on the candidate; learnings at both levels (Level 1: directive/method edits, staged; Level 2: attention areas → `MONITORING.md` / ai-tooling); write `WD/SWITCHOVER-KICKOFF.md` | all checks | all budgets |

Deferred to the backlog: archiving exp16 (254 KB) and exp14 (107 KB) session logs and `CHANGELOG.md` (95 KB); importing HA's cycle
method as a concept of this persona (propose at close).

## Measurement [initial criteria — revise at checkpoints]

- **Probe brief**: no persona boot; root = the given snapshot path only, never `AP/`; start at `00-memory-system.mdc` and the indexes;
  read large files in chunks; answer the one question; report answer + every file opened + any blocked read.
- **Scoring (initial)**: answer correct (0/1); key content reached (0/1); files opened (secondary). Read each answer before counting a
  miss (a cited-but-unopened key is not a clean miss). Re-run each prior-arm complete miss once (repeat = stable, flip = noise).
- **Main arm**: `model: haiku`, `effort: low`, same for both arms and re-runs; waves ≤ 20; ≈ 8/6/6/5 pairs at I2/I3/I4/I5, 15 pairs at
  close; cap 100 runs (runaway guard). Report tokens per probe after wave 1; do not cut counts for cost.
- **Calibration arm**: `model: sonnet`, `effort: low`; one pair per I2–I5 + one at close (10 runs); pick the probe whose Haiku result
  decides the verdict, else seeded random. Record sign agreement Haiku vs Sonnet. Disagreement → Sonnet governs and that probe class is
  flagged "not represented by Haiku". Helps only Haiku = "no harm", not a gain; helps Haiku but regresses Sonnet = revert. Never add
  structure only to help Haiku.
- **Verdict**: KEEP if coverage = 100% and no probe regresses on the governing model; otherwise discard the iteration's change (or the
  offending part) and record why. Under-claim: "no regression shown" unless a gain is measured.
- **Primary target check** is mechanical (budgets; whole-file Read).
- No other subagents. Executor scores; coverage checker and inventory are fixed after I0 (bug fixes logged), so the transform does not
  verify itself; plus a manual spot-check of 5 random inventory items per iteration.

## Checkpoints, monitoring, loop bounds

At every iteration end, in `WD/HEARTBEAT.md` (top: unenacted-deliverables checklist, escalations, parked questions, degraded flags):
Observe → Evaluate → Revise (specific plan change, or "no change, continuing") → Continue; criteria-revision gate ("are budgets, probes,
scoring still right?"); re-set method knobs (compression aggressiveness, probe counts, staleness depth) and log them; dated rows in
`§ Decisions` for any flip (rows added only at close are "late-recorded"); health ledger row: sizes, coverage %, probe deltas per arm,
Haiku–Sonnet agreement, tokens per probe, `v0` digest check.

Load-bearing assumptions (re-check first when evidence arrives):

| # | Assumption | Exit ramp if false |
|---|---|---|
| A1 | A card keeps enough text for its directive to fire | keep the fuller Act text for that row; budget yields |
| A2 | Probes read only the snapshot | discard + re-run once; repeat → class unmeasured |
| A3 | ≤ 45 KB reads whole in one Read call | lower the budget |
| A4 | Live drift stays fold-in-able in one sitting | list it; switchover chat decides |
| A5 | Agent-written Direction prose shrinks ~30% without losing an act cue | stop at cards; add a generated one-line index (HA `memory/style/_INDEX.md` pattern) and list merge candidates for Alex |
| A6 | Haiku deltas represent Sonnet deltas | Sonnet governs; later cycles probe mainly with Sonnet |
| A7 | The I0 inventory captures every claim | spot-check miss → extend inventory, re-check all earlier versions |

| Loop | Diminishing-returns signal | Cap |
|---|---|---|
| Iterations | checkpoint with no revision and nothing discharged | 8 (I0–I6 + 1 spare) |
| Re-measure within an iteration | delta stable across runs | 2 |
| Consolidation clusters | next cluster yields no merge | each cluster once (+1 on probe regression) |
| New items found while working | items get smaller / already listed | after I4: backlog unless a one-line fix |
| Staleness sweep | a file pass finds nothing new | one pass per in-scope file |
| Probe re-runs | — | 1 per prior-arm miss |
| Context budget of the executing chat | — | at about two-thirds full: finish the iteration, write `WD/RESUME.md`, stop |

## Failure defaults (recoverability without a human)

| Failure | Default |
|---|---|
| Subagent cap reached | wait for the wave, retry once, smaller waves |
| Probe contamination or blocked read | per A2; blocked reads reported, never routed around |
| Model unavailable / probes do not start | degraded mode at once: mechanical instruments only, iterations marked "unmeasured" |
| Transform script error | fix, re-run on a fresh copy of `v(k-1)`; never patch a half-transformed copy |
| Ambiguous decision | park with default, continue |
| `v0` digest drift | hard stop, report |

## Switchover [fixed sequence; separate grant; fresh chat from `WD/SWITCHOVER-KICKOFF.md`]

0. Alex pauses other chats that write persona memory.
1. Pre-flight: `v0` digest unchanged; list live changes `git diff d2f592f -- ai-persona/` plus untracked files there.
2. Fold-in each live change into the candidate via `MIGRATION.md` (e.g. new incident → evidence file; count/Last Applied → card);
   re-diff ≤ 3 rounds until clean.
3. Commit remaining live persona state; annotated tag `persona/pre-2026-12-switch`.
4. Mirror candidate over live (`rsync -a --delete` of `.cursor/`; deletions only those in the reviewed files-absent list).
5. Verify: whole-tree diff vs candidate clean; anti-criteria files byte-identical; resolve-check delta 0 new dangling.
6. Commit + tag `persona/2026-12-cycle`; back up then install outside-repo staged files.
7. Reconcile every surface that says "cycle in progress" (`MAINTENANCE_BACKLOG.md`, ai-tooling `SESSION_LOG`/`CONTEXT`).
8. Smoke test: fresh `/wake` reads every M5 file whole.

Rollback: `git revert` of the switch commit, or `git checkout persona/pre-2026-12-switch -- ai-persona/.cursor` followed by a
`git clean` of that path (destructive: own grant); outside-repo files from `WD/outside-repo-backup/`.

## Done [fixed]

Budgets met (or a measured near-irreducible finding per file); coverage 100%; close sweep shows no regression on the governing model;
anti-criteria hold; every in-scope file passed once through checker + read, each finding fixed or in the backlog;
`SWITCHOVER-REVIEW.md` ready (merge table, staged rule wording, decisions with defaults, files-absent list, deferred items, probe
summary incl. Haiku–Sonnet agreement and tokens per probe); `SWITCHOVER-KICKOFF.md` written. Then stop and ask Alex for the
switchover grant.
