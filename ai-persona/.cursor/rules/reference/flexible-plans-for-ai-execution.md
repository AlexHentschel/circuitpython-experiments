<!-- Corpus snapshot 2026-09-07 — capability recipe, not house SOT; shared caveats (recipe-not-SOT, do-not-port legacy artifacts) live in reference/_INDEX.md header. Live recipe (may move): /Users/alex/Git/rnd-ai-skills/generalized-agent-learnings/Flexible Plans for AI Execution.md. Fireable cue: WORKING_STYLE.md Core Principle *Flexible-plan layered commitment*. Sections *Loop bounds*, *Defaults keyed on recoverability*, *Learning plans: both levels* and *End-of-planning path* are adapted from the high-assurance persona's `14-plan-authoring.mdc` (read-only sibling, reached through the `persona-knowledge-bridge` skill), 2026-12-09. -->

# Flexible Plans for AI Execution

Compressed calibration for drafting plans executed by agents under closed-loop feedback, where the full evaluation criteria cannot be known at draft time because execution itself will surface new understanding. Receiver shares vocabulary and disposition; what follows is the accumulated sense of where plans quietly fail under autonomous execution.

## Structural tension

A plan executed by an agent must be two things at once:

- **Executable now** — decidable enough that the agent can take action without constant human interpretation.
- **Gracefully revisable** — structured so that new learnings surfaced during execution *update* the plan rather than being absorbed, ignored, or post-hoc rationalised.

These pull in opposite directions. Over-specified plans are executable but calcify; under-specified plans preserve flexibility but leave the agent without decidable next actions, producing drift or stalling. The resolution is **layered commitment**: pre-commit to targets and constraints, provisionally commit to approach and initial criteria (labelled as such), and leave artifact shape and step sequences to be decided per-situation by the executing agent.

## What to fix, label provisional, or leave open

**Fix (load-bearing, changes require authority escalation)**:

- **Targets** — outcomes, not artifacts.
- **Constraints** — invariants that must hold (safety, scope, authority handoffs, quality floors).
- **Known unknowns** — explicitly listed investigation targets the plan is designed to resolve.
- **Checkpoints** — where audible reassessment fires.
- **Exit ramps** — conditions that pause execution for plan revision rather than continuing.
- **Authority handoff map** — which decisions the agent takes autonomously vs. which escalate.

**Provisional (label as such; expected to evolve)**:

- **Approach / method** — investigation or construction direction.
- **Initial success criteria** — explicitly marked *initial*, revisable.
- **Design sketches, artifact proposals** — only as labelled *hypotheses* or *starting points for critical evaluation*, never as commitments.

**Don't fix**:

- Artifact shape (file layouts, function signatures, module structure, exact wordings).
- Step sequences beyond the first atomic next action.
- Criteria for properties that can only be evaluated after the system exists.

A plan that fixes too much becomes a script the agent follows regardless of what execution reveals. A plan that fixes too little lacks decidability and surfaces into the human layer for every choice.

## Evaluation criteria evolve — design for it

Some evaluation criteria are unknowable at draft time because the problem-from-inside is not yet visible. Pre-committing the full criterion set forces one of three failures:

- **Post-hoc rationalisation** — new criteria retrofitted as if always intended; decision history lost.
- **Criterion lock-in** — new criteria dismissed because they weren't in the plan; execution converges on the wrong surface.
- **Premature closure** — execution terminated when pre-committed criteria are met in a shallow sense that misses what now matters.

Mitigations:

- Mark every initial criterion *initial*; expectation of revision is explicit, not implicit.
- Include a **criteria-revision gate** at every checkpoint: *are the criteria still the right ones?* Answered audibly, not silently.
- Record newly-surfaced criteria with dated provenance (*what execution revealed this*) so deciding authority can evaluate adoption on evidence.
- Tag **load-bearing assumptions** (ones the plan's validity rests on) distinctly from peripheral ones; revisit load-bearing first when evidence arrives.

## Closed-loop cycle structure

Each loop iteration — phase, audit-revise cycle, spike — has four explicit moves:

1. **Observe** — what did execution reveal? New facts, contradictions, surprises, dead-ends, unexpected easy wins.
2. **Evaluate** — does this change targets, constraints, known unknowns, criteria, or approach? (If yes → which category; this routes the revision.)
3. **Revise** — state out loud either the specific plan change *or* explicit no-change ("nothing changes, continuing"). Silence at a revision gate is the default failure.
4. **Continue** — with the updated plan, explicitly.

Termination by **diminishing returns**, not iteration count. Iteration count is a fallback guard against non-termination, not the primary criterion. Diminishing returns means the latest loop produced no revision and no new known-unknown was discharged — if this is uncertain, iterate once more before terminating.

**Loop bounds — completeness check.** Before execution, list *every* loop the plan contains, including cross-cutting and aggregation loops (a sweep over all phases, a retry-until-green round, a probe wave), not only the per-phase inner loops. Each needs **both** a diminishing-returns signal **and** a numeric cap. An aggregation loop left with diminishing returns only is the easy miss.

## Authority handoffs

Specify explicitly, at draft time, which kinds of decisions the agent takes autonomously during execution and which escalate:

- **Target-preserving adjustments** (different approach, artifact, or ordering that still serves the committed target under committed constraints) — autonomous.
- **Criterion additions** surfaced by execution — escalate for adoption decision; provisionally continue only if they don't conflict with existing criteria.
- **Scope changes, target revisions, load-bearing-assumption invalidations, contradictions with plan assumptions** — escalate; never silently absorb.

**Defaults keyed on recoverability.** For an unattended run, turn each blocking escalation into a conservative default + a log line + continue, and choose the default by whether the failure can recover without a human:

- *Waits out* (timeout, rate limit, service outage) → bounded backoff: retry once, then capped sleep-and-retry.
- *Needs a human* (interactive sign-in, broken environment, a permission only the human grants) → take the fallback path at once; do not spend a backoff budget on a failure that waiting cannot fix.
- **A blocked sub-task never idles the whole run**: park it with its default, continue with the rest, report it at the end.
- Add a pre-flight check (tools, permissions, sign-ins) before the first long step, plus a pre-committed convergence criterion and caps.

**Scope discipline under surprise**: when execution reveals that work is bigger than planned, surface the discovery and propose a plan revision *before* expanding. Silent scope expansion is the single most common way closed-loop autonomous execution produces drift.

## Failure modes

| Symptom | Root | Fix |
|---|---|---|
| Plan reads as script; agent executes steps regardless of what is revealed | Over-specified shape; target not separated from approach | Rewrite with explicit target / constraint / known-unknown / initial-approach layers |
| Agent silently expands scope when execution surfaces adjacent work | No exit ramp or escalation clause for scope change | Add authority handoff: scope changes require check-in |
| New criteria emerge but are absorbed without notice | No criteria-revision gate; criteria not marked *initial* | Add gate at every checkpoint; label initial criteria as such |
| Loop iterates indefinitely | No termination heuristic; or agent can't recognise diminishing returns | Specify diminishing-returns signal + iteration-count fallback |
| Loop terminates too early | Shallow criterion satisfaction; agent optimising the pre-committed surface | Require audible revision statement before declaring phase done |
| Design sketches in plan become de facto commitments | Hypothesis framing absent; register drifted from *might* to *will* | Explicit markers on every sketch; receiving agent prompts authority if marker is missing |
| Checkpoint passes without revision statement | Reflection silently skipped | Enforce: every checkpoint produces either a specific revision or explicit no-change |
| Contradiction between plan assumption and new finding absorbed without decision | New-is-right / old-is-right bias; no contradiction-handling clause | Escalate with both sides and evidence; authority decides; losing side retained with dated note |
| Execution bypasses the plan entirely ("planning was just the setup") | Plan treated as artefact, not control surface | Treat plan as living document; revision is the steady state, not the exception |

## Right-sized phases

Phase size should match the expected rate of new-learning surface. Too small → revision overhead dominates real work. Too large → drift accumulates before the revision gate fires. Signals:

- Phases running long with no new learnings → likely mechanical; compress or merge.
- Phases producing revisions every few minutes → likely too large; decompose at the learning-rate frequency.
- Phases whose known-unknowns are mostly unresolved at end → phase was correctly sized but approach was wrong; revise approach, not phase size.

## Learning plans: both levels

When a plan's purpose is to **learn** (extraction pass, reflection, maintenance cycle), make "capture both levels of learning" an explicit target and give each level an output place:

- **Level 1** — concrete better ways of working → directive or concept edits.
- **Level 2** — an improvement-potential map: areas with room to improve but no formed fix yet, kept at honest status (`experimental` / `unverified`), not dropped for being weak.

A plan with only a Level-1 output place silently discards Level-2 learnings.

## End-of-planning path

Finishing an interactively drafted plan is not one final read-through but a short sequence of review passes, each with its own lens, ending in a kickoff prompt for a fresh chat. Reload the plan-design guidance before each pass. Run the passes the plan warrants (usually 2–3):

| Lens | Question | Typical yield |
|---|---|---|
| 1. General audit | "Check it end to end." | stale numbering, contradictory to-dos, target ↔ phase mismatches |
| 2. Autonomy hardening | "Can it run unattended, start to finish?" | escalations turned into recoverability-keyed defaults; caps; pre-flight check |
| 3. Self-monitoring | "Does the method watch and improve itself?" | revision gate per checkpoint; health ledger; leading indicators; assumptions register; the loop-bounds check |
| 4. Cold-AI readability | "Is everything a fresh AI needs in the plan or memory, not only in this chat?" | chat-only insight persisted; version-history narrative moved to the audit trail; commitment tags only where autonomy is a live question |
| 5. Scope and exit | "Where does it stop; what is done?" | exit criteria and anti-criteria fixed before execution; scope anchored to the human's verbatim words |

**Execute in a fresh chat.** A finished plan is self-contained and the persona + memory are shared, so the executor needs none of the drafting transcript; a clean context keeps its attention on the plan and avoids acting on superseded drafting reasoning.

**Kickoff prompt — six elements, kept short** (orientation, not a restatement of the plan):

1. **Reference, don't repeat** — point at the plan, memory and notes by path.
2. **Boot order** — name the session-start reads (`04-multi-project.mdc § M5`) and any plan-specific reads.
3. **Autonomy envelope** — which decision classes are autonomous, which escalate, which are only logged.
4. **Carry-forward state** — parked decisions, uncommitted git state, open questions that memory does not hold.
5. **Persist state before handing over** — write the phase transition into the project's `SESSION_LOG.md` / `CONTEXT.md`; if the plan's own gate still says the next phase is blocked, flip it to granted in the same pass (the kickoff is the grant; the plan must agree).
6. **Boundary directives** — first action; hard stops; do not re-run completed stages; human-gated terminal steps.

## Distillation

> A flexible plan pre-commits to **targets, constraints, and reflection cadence**; labels its **approach and initial criteria provisional**; leaves **artifact shape to the situation**; and specifies **which decisions escalate**. Its execution produces one of two audible outputs at every checkpoint: a specific revision, or explicit no-change. Silence at a checkpoint is the primary failure mode.
