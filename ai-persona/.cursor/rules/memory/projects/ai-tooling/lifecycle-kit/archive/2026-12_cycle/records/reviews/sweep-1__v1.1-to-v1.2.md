# Sweep 1 — plan v1.1 → v1.2 (end-of-planning lens pass)

Method: HA `/Users/alex/Git/onflow/high-assurance-engineering/.cursor/rules/14-plan-authoring.mdc` (§ What to fix / provisional / open,
§ Evaluation criteria evolve, § Closed-loop cycle, § Authority handoffs, § Failure modes, § The end-of-planning path lenses 1–5,
§ Learning plans — both levels) plus this persona's `reference/plan-refinement-loop.md` (substance → form → economy). One sweep, as
Alex asked; a second sweep was not run, so convergence is not claimed.

## Lens 1 — general audit

| # | Finding | Change in v1.2 |
|---|---|---|
| 1.1 | `v0` was "copy of `ai-persona/.cursor/`" from the working tree; the working tree already holds a post-baseline live edit (subagent directive, this chat). Non-deterministic reference. | Baseline = a commit; `v0` = `git archive <baseline> ai-persona/` (tracked files only). Fold-in diff = `git diff <baseline>` + untracked files. Baseline recommitted to include this chat's live edits. |
| 1.2 | Persona scope undefined beyond `.cursor/`. Tracked tree is `.cursor/rules` (rules, `COLLABORATOR_GUIDE.md`, `mandates/`, `memory/`, `reference/`), `.cursor/skills/`, `.gitignore`, `stubArchive/` (CircuitPython stubs, not persona). Outside-repo readers: `~/Development/claude-code/hooks/ai-persona-*.sh`, `~/Development/claude-code/skills/{wake,persona-knowledge-bridge}`, `~/.cursor/skills/handoff-exec-prompt/reference.md`. | § Scope table: edit set vs nav-only set vs out of scope. |
| 1.3 | Budget 45 KB is unreachable by I2 alone (Direction cells are ~54 KB WS / ~64 KB CP before any Notes). The plan implied I2 meets it. | Leading-indicator size milestones per iteration; budget checked after I3; load-bearing assumption A5 (compressibility) with the HA generated-index fallback as exit ramp. |
| 1.4 | Probe keys were "file paths"; I2/I4/I5 move content, so a path key scores the candidate wrong by construction. | Keys = expected answer facts + an accepted file set per arm. |
| 1.5 | KEEP/REVERT rule had no scoring definition. | Initial scoring: answer correct (0/1), key content reached (0/1), files opened (count, secondary). Marked initial. |
| 1.6 | Switchover had no named executor or prompt. | Close produces `WD/SWITCHOVER-KICKOFF.md`; switchover runs in a fresh chat on Alex's grant. |
| 1.7 | `reference/` holds dated corpus snapshots ("recipe, not SOT"); a persona-wide sweep could rewrite them. | Anti-criterion: `reference/` snapshot bodies unchanged except nav/links, `_INDEX.md`, and the I6 planning refresh. |
| 1.8 | Evidence file names were fixed; artifact shape should stay open. | Names marked provisional. |

## Lens 2 — autonomy hardening (defaults keyed on recoverability without a human)

| # | Failure | Default |
|---|---|---|
| 2.1 | Executor context fills (catalogs alone are ~250 KB; this planning chat hit that) | Waitable by design: each iteration ends with state in `HEARTBEAT.md`; at roughly two-thirds context, finish the current iteration, write a resume prompt to `WD/RESUME.md`, stop. A fresh chat continues from it. |
| 2.2 | Subagent cap ("limit reached") | Transient: wait for the wave to finish, retry once, then continue with fewer per wave. |
| 2.3 | Probe reads live `ai-persona/` (contamination) | Discard the run, re-run once with the stricter brief; repeat → mark that probe class "unmeasured". |
| 2.4 | Auto-mode blocks a probe's large reads | Brief tells probes to read in chunks; a blocked read is reported, not routed around. |
| 2.5 | Model unavailable or probes fail to start | Human-only fix → degraded mode immediately (no backoff budget). |
| 2.6 | A transform script errors | Fix and re-run on a fresh copy of the prior version; never patch a half-transformed copy in place. |
| 2.7 | Blocked sub-task (e.g. an ambiguous merge) | Park in `SWITCHOVER-REVIEW.md` with a default; the run continues. |

## Lens 3 — self-monitoring / adaptive method

| # | Finding | Change |
|---|---|---|
| 3.1 | Verification of no-loss was done by the same code path that transforms (executor self-attestation). | Claims inventory and coverage checker are written in I0, before any transform, and not edited afterwards except for bug fixes logged in the heartbeat; plus a manual spot-check of 5 random items per iteration. |
| 3.2 | Load-bearing assumptions incomplete. | Added A5 compressibility, A6 Haiku representativeness (measured by the Sonnet arm), A7 inventory completeness. |
| 3.3 | Loop bounds: the cross-cutting "fresh analysis finds new items" loop and the persona-wide staleness loop had no cap. | Loop table: every loop has a diminishing-returns signal and a numeric cap; items found after I4 go to the backlog unless trivial. |
| 3.4 | No decision log for mid-run flips. | `HEARTBEAT.md § Decisions` with dates; a row added only at close is labelled late-recorded. |
| 3.5 | Method knobs fixed at kickoff. | Compression aggressiveness, probe count per step and staleness depth are re-set at each checkpoint and logged. |
| 3.6 | Both levels of learning not provisioned. | Close output: Level 1 (directive/method edits, staged) and Level 2 (attention areas → `MONITORING.md` / ai-tooling notes). |

## Lens 4 — cold-AI readability

| # | Finding | Change |
|---|---|---|
| 4.1 | Undefined terms: card, evidence file, arm, paired probe, claims coverage, fold-in, switchover, `v0`, `WD`. | Glossary at the top. |
| 4.2 | "Alex's verbatim framing" had no operational test. | Defined: quoted Alex text, and any Direction text the row marks as stated by Alex; moved verbatim, never reworded. |
| 4.3 | Version-change narration in the plan header. | Moved here; plan keeps one line. |
| 4.4 | Chat-only facts: baseline hash, this chat's live edits, the probe-cost decision. | Persisted in the plan and the kickoff. |

## Lens 5 — scope cutoff / exit criteria

| # | Finding | Change |
|---|---|---|
| 5.1 | Scope anchored to a paraphrase. | Anchored to Alex's Q3 answer verbatim ("apply staleness sweeps across the persona, consolidate bloat, fix incorrect aspects, add missing cross links"). |
| 5.2 | Anti-criteria incomplete. | Added: no invented incidents or counts; counts never decrease except a logged merge; no edits outside `ai-persona/` before switchover; HA tree read-only; `stubArchive/` untouched. |
| 5.3 | "Done" for the staleness sweep undefined. | Done = every in-scope file passed once through the mechanical script and a read; each finding fixed or listed in the backlog. |

## Economy

Plan grew from v1.1 mainly by the glossary, scope table and loop table. Removed: duplicate HA method descriptions now cited by path only.

## Not changed (explicit)

Targets 1–5, Alex's decisions Q1–Q4, the probe model/effort/budget decisions, switchover sequence (refined only), deferred items.
