# Memory-lifecycle kit — `ai-tooling`

Durable, re-runnable assets for performing a **full persona memory-maintenance lifecycle** (analysis → plan → measured iterations → proposals → migrate → verify). Lives in-tree because `ai-tooling`'s "repo" *is* this persona — there is no external original to link to (the documented C8 exception in `00-memory-system.mdc § File Architecture`). Not read at session start; reached on demand from `../CONTEXT.md § Entry points`.

Runs: the **2026-09 CPy cycle** on branch `alex/ai-persona-maintanance` (Cursor SDK harness) the **2026-12 cycle** (Claude Code, staged copies; `universal/CHANGELOG.md § 2026-12-09 — cycle 2026-12`) and the **2026-12-16 cycle** (Claude Code, one autonomous scheduled run, staged copies; `universal/CHANGELOG.md § 2026-12-16 — cycle 2026-12-16`). Durable outcome is in `../../../universal/CHANGELOG.md § 2026-09-15 (umbrella)` + `../SESSION_LOG.md`; this kit preserves the *machinery + evidence* so an evolved persona can repeat the process.

## Contents

| Path | What | Reuse status |
|---|---|---|
| `launcher-prompt.md` | The kickoff spec: operating model (branch + coarse commits, no auto-merge), TARGET-vs-REFERENCE role split, iteration bounds, autonomy envelope, the cold-AI measurement harness + its two gotchas (permissions grant; stale probe keys), deliverables. | **Template** — re-point its paths (it names 2026-09 dirs) and re-confirm the autonomy/ask-triggers against the *then-current* foundational files before reuse. |
| `harness/run_probe.py` | Cold-AI retrieval-probe runner (Cursor Python SDK). Stages an out-of-workspace rule-tree copy, runs a probe with `--setting project --model auto`, captures the tool-call trace. Reads `CURSOR_API_KEY` from env (no key stored here). | **Runnable** as-is; verify the SDK API hasn't drifted. |
| `harness/cycle-2026-12/` | Claude Code instruments from the second run (2026-12-09): claims inventory + coverage checker, structure checker, section-reference check, probe-pool tools, copy-forward snapshots. Its `README.md` gives the working-folder layout and the probe method. | **Runnable** (stdlib); re-verify probe keys. |
| `harness/cycle-2026-12-16/` | Third run's instruments: log-archive window tool, verbatim-move check, concept split tool, and the inventory / coverage / section-check fixes; its `README.md` lists the changes against `cycle-2026-12/`. | **Runnable** (stdlib); re-verify probe keys. |
| `harness/check_budgets.py` | Size-budget check for the session-start reads (budgets: `00-memory-system.mdc § Maintenance` item 7). Prints each file vs its budget with its headroom (`low` under 15%), exit 1 if any is over; `--hook` prints only a warning block (the Claude Code SessionStart hook uses it). Standard library only. | **Runnable**; keep its budget table in step with `00 § Maintenance`. |
| `harness/probe-pool-v1.md` | Probe pool + measurement design (stratified reach targets; why raw REACH saturates on a strong navigator → judge on route-directness). | **Reusable**; regenerate probe *keys* per run (they go stale as memory evolves). |
| `archive/2026-09_EXPERIMENT-LOG.md` | Prior-run narrative: the critique-integration step (caught saturated probes + an ASK-gated-only index anchor before execution), the iteration log, decisions. | **Read-only record** — the source of the method's lessons. |
| `archive/2026-12_EXPERIMENT-LOG.md` | Second run (cycle 2026-12 + the directive-index experiment): timeline, size trajectory, probe programme, Alex's decisions, what worked, difficulties and fixes, tuning opportunities. Its § 9 *After adoption* is **maintained**: append each observed index miss or stale line. | **Read-only record** except § 9. |
| `archive/2026-12_cycle/` | The run's verbatim records (plan, heartbeat, review, ledgers, logs, kickoff prompts, staging entries, probe results) + `2026-12_cycle-raw.tar.gz` (whole working folder; all 17 snapshots as a diff chain from `d2f592f`). Map: its `README.md`. | **Read-only evidence.** |
| `archive/2026-12-16_EXPERIMENT-LOG.md` | Third run (one unattended scheduled run, the review round, the switchover and the 2026-12-18 follow-ups): timeline, sizes, Alex's decisions, what worked, difficulties, tuning for the next cycle, how to rebuild the data not kept. | **Read-only record.** |
| `archive/2026-12-16_cycle/` | The run's verbatim records (kickoff and switchover prompts, plans, sweep, heartbeat, review file, ledgers, probe pool and results, the pre-split session hook, the wrap-up plan). No raw archive: the snapshots are git tags and commits. Map: its `README.md`. | **Read-only evidence.** |
| `archive/2026-09_passes/` | Verbatim working notes of two smaller structure passes before the first cycle (corpus → persona integration, 2026-09-07; `PROVISIONAL`-marker confirm pass, 2026-09-08), formerly `ai-notes/corpus-persona-integration/` and `ai-notes/provisional-marker-pass/`. | **Read-only evidence.** |
| `archive/2026-09_final-probe-VERDICT.md` | The final paired-probe result (prior `8c4151b` vs candidate HEAD): no discoverability regression; `reference/_INDEX.md` exercised as a hub; REACH saturated as pre-registered. | **Read-only evidence.** |

## How to repeat (on this or an evolved persona)

1. **Method first, not this prompt.** The *sequencing discipline* is `.cursor/skills/experiment-wrapup-to-memory/` (SKILL + `reference.md § Playbook`) for the wrap-up phase, and `00-memory-system.mdc § Maintenance` for the whole-persona maintenance posture (deliberate, user-gated, split-over-prune, log every action in `CHANGELOG.md`). `launcher-prompt.md` is the concrete *invocation* of that method — adapt it, don't treat it as canon.
2. **Branch + coarse commits; nothing auto-merges to `master`.** Additive-first; foundational `.mdc` (00/04/06) edits are *proposed, not auto-enacted*; deletions/lossy changes are human-gated; fidelity by claims-coverage, not line-diff.
3. **Measure, don't assume.** Use `harness/run_probe.py` for paired prior-vs-candidate probes on any structural change whose discoverability effect is uncertain. **Banked lesson** (`../../../concepts/ai-tooling.md` § *Cold-AI retrieval probes*, 2026-09-15 + 2026-12-09): raw REACH saturates even on a weak model — pre-register route-directness / hub-consultation controls, or use a weaker model / unguessable target filename, or the metric can't discriminate.
4. **Migrate through the placement gate** (`04-multi-project.mdc § Placement gate`); every durable write passes the cold-AI test (`reference/cold-ai-paradigm.md`).

5. **Plan the review round; sweep after rule changes; smoke-test every host.** The unattended run does the mechanical work; the
   structural decisions come from Alex's answers to the review file. After any rule change, sweep the rules and cards for
   contradictions. The smoke test checks what each host actually loads (Cursor: `alwaysApply` rules; Claude Code: the SessionStart
   hook's list), not only the memory read order. Probe with vague-subject questions as well as term-anchored ones.
6. **Archive the records, not the snapshots**, when git holds the baseline and the result (tags) and the ledgers cover the steps
   between; keep a raw archive only for states git does not hold.

## Evolved-persona adjustments

- Re-derive the probe pool against the *then-current* rule tree (targets/orphans change as structure evolves).
- Re-confirm `launcher-prompt.md`'s ask-triggers point at whatever the foundational files are called then (`00`/`04`/`06` may be renamed/split).
- The method is a concept since the second clean run (cycle 2026-12): `../../../concepts/ai-tooling.md § Memory-maintenance cycle`. It references the high-assurance persona's method instead of copying it; this kit stays meta-project-local.
