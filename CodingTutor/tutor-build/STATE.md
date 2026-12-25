# STATE: current state of the Tutor build

Holds: phase, go-aheads, decisions, open questions, next step. Current state only; history in `LOG.md`.
Last updated: 2026-12-23 (after overnight run 2; outlook and next chats set).

## Phase

**Planning v0 done; sandbox prototype built and tested with simulated students (2026-12-23, overnight run 2).** Plan, architecture
and setup proposal: `PLAN.md`, `architecture.md`, `setup-proposal.md` (all proposals, not agreed). First behavioural tests:
`experiments/2026-12-23_scenario-tests.md`. The prototype plugin lives in a sandbox outside this repository; it moves here only
with a go-ahead. Milestones M1 (sandbox prototype) and M2 (scenario tests) of `PLAN.md` are reached in simulation; M3 onward
need the auditor (`PLAN.md` § Decisions). Not yet re-tested: the plugin fixes made after the last test round.

## Context (Alex, 2026-12-21)

- Exp16 is nearing its first mature beta; target: field test with a small group of more advanced students. The Tutor is the missing
  critical piece for that field test.
- Development and Tutor setup happen in Cursor (version in `ENVIRONMENT.md`) with the Claude Code extension and CircuitPython Sync.
- Students will use **VS Code with the Claude Code extension** (and other extensions); the Tutor runs there.

## Go-aheads (Alex)

| Date | Scope | Status |
|---|---|---|
| 2026-12-22 | executing the research distillation (all three parts) | **given and used**: run completed 2026-12-22 (overnight) |
| 2026-12-23 | planning the Tutor as a whole: plan v0, architecture (draft mapped onto Claude Code mechanisms), gap list | **given** (overnight run 2) |
| 2026-12-23 | setting up the Tutor, **limited to a sandbox prototype** in a new folder outside every workspace; nothing installed; behavioural tests with simulated students | **given** (overnight run 2) |
| — | setting up the Tutor anywhere else (student machines, this repo under auto-loaded names) | **not given** |
| — | executing the candidate work A1 to A5 below | **not given**: only on Alex's explicit instruction (2026-12-23) |
| 2026-12-23 11:32 MST | executing `PLAN-next.md` parts **A1, A2, A4 and A5**, in the order A1, A2, A4, then A5; A3 was named at 11:32 and withdrawn at 11:33 (Alex: "do NOT execute A3 yet"; its instructions are refined in a parallel chat and run there later) | **given** (execution run 3) |
| 2026-12-23 12:37 MST | executing `PLAN-next.md` part **A3** (learning-path draft and Exp16 scenario tests) in its own chat, under the parallel-run rules of `PLAN-next.md` § 5; anchors in `DESIGN-INPUTS.md` DI-20 | **given** |

## Settled (Alex)

- "Initial basic sketch" = the July 2026 conversations and explorations, captured in
  `../notes-learnings-insights_for_building_tutor/01_project-picture.md` and `04_pre-design-considerations-and-research-agenda.md`.
- Design inputs DI-1 to DI-18 (2026-12-21 to 2026-12-23; index at the top of `DESIGN-INPUTS.md`). New input from Alex goes there as the next DI-n.
- Terms (2026-12-22): **learner model** = the per-student record (knowledge, preferences incl. preferred tutor working style,
  student-specific Tutor adaptations); **Tutor core** = the shared, upgradable part; **auditor model** = the Tutor's model of the
  auditor.
- Research distillation (2026-12-22): autonomous, no human gate between passes, interim documents for AI only; corpus = the local
  papers, the podcast transcript, LearnHarness, the two exemplar tutorials and the Exp16 driver (the last two as representatives of
  the Tutor's domain, not its limits); first pass on Haiku 5.5, later passes by source class from a calibration; budget not a
  concern; extensive quoting only in the local notes; a source is marked low relevance only on strong evidence; persona rules take
  their entry status from the research behind them (DI-8).

## Open questions for Alex

Canonical design questions: `../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (Q1 to Q8, T1, S1). Added:

1. Field-test cohort: how many students, ages, prior Python, supervised or at home, accounts and machines (whose Claude
   subscription, which plan, who controls settings)? Not yet asked.
2. Privacy and consent for logging real students' sessions (parents' consent; what may be stored where). Not yet asked.
3. What should a student be told, when they ask who sees their records, about the Tutor raising well-being notes with the
   auditor? The prototype only forbids promising confidentiality; DI-13 says to mention the auditor only when asked (touches
   policy 0).
4. Card format: add confirm and refute signals (what observed behaviour would support or contradict the rule) to the draft's
   cards, or only to new and experimental ones?
5. Accept the startup design found by testing: the startup printed in four parts (stance and session block; policies 0-5;
   policies 6-10; the single student's start-read records) instead of one block, and `wake` / `wrap-up` / `tidy-notes` as
   model-invocable skills.

## Queued AI-only work (no human time, no go-ahead needed: note maintenance)

(none queued)

## Candidate autonomous work toward a first version (planning needed; execute only on Alex's explicit instruction)

Proposed 2026-12-23 after run 2. Alex: engage on these soon, but nothing runs without his explicit instruction. None has a
detailed plan yet: `PLAN.md` covers them at milestone level only. Before execution each needs, per the adaptive-planning
discipline (`../../ai-persona/.cursor/rules/reference/flexible-plans-for-ai-execution.md`), its known unknowns, initial criteria (marked initial), a diminishing-returns signal and a numeric cap on every loop,
defaults by recoverability for unattended work, a pre-flight check, exit criteria, output places for concrete fixes and for
improvement areas without a fix yet, review passes over the plan, and a kickoff prompt for a fresh chat.

| # | Work | Why | Current cover |
|---|---|---|---|
| A1 | Re-run all 13 scenarios twice on the current plugin | the fixes after round e4 (invented record-keeping claims, confidentiality promises) are untested | `PLAN.md` § Test strategy only; no round cap, budget stop or pre-flight |
| A2 | Multi-session tests: 3 to 5 sessions per simulated student (wake, wrap-up, compaction), judged on record accuracy over time | the largest untested risk to T2; M2 has no such scenario | none |
| A3 | Draft the Exp16 learning path per DI-20 (onboarding mini-experiments by library functionality group, adaptive order, synchronous first then async, the Lighthouse port for early testers) from the Exp16 code and the Lighthouse exemplar; then Exp16-specific scenarios | the auditor reviews a draft instead of authoring one | M4 says "the auditor agrees the path"; an AI draft first is a plan change to record |
| A4 | Skills for the tools conversation (Python environment, CIRCUITPY drive, serial) and for the student reporting robot behaviour and serial output; test in new scenarios | gaps 8 and 9 in `architecture.md` § 6 | gap list only |
| A5 | Research for the learner-model schema and recall estimate (knowledge tracing, open learner models) | gap 2; DI-4 names the leads, not yet read | none; lowest priority, may not change a decision yet |

Go-ahead status: the 2026-12-23 sandbox go-ahead covers A1, A2 and A4 in scope; A3 and A5 are new drafting work. Execution of
any of them waits for Alex's instruction.

`PLAN.md` gaps against the same discipline, to fix in the planning session: no list of known unknowns, no assumptions register,
no numeric cap on "run twice until it passes".

Budget (2026-12-23, 11:15 MST): Alex's weekly usage resets at 15:00 MST today and much of it is unused (seven-day window at 12%
at 03:44; about 94% left in the current five-hour window, per Alex). Alex wants it used before the reset, so plan quickly and run
the most expensive, best-defined work (A1, A2) first and in parallel. Both chats draw on the same subscription.

## Next step

Two fresh chats, which can run in parallel:

1. **Planning chat (AI-led): done** (2026-12-23, about 11:30 MST). Plan for A1 to A5: `PLAN-next.md` (budget rule, caps,
   pre-flight); `PLAN.md` has its known unknowns, assumptions register and fix-loop cap. Execution of A1, A2, A4 and A5: **done**
   (11:32 to about 13:30 MST; `experiments/2026-12-23_run3-tests.md`, `learner-model-schema-proposal.md`, `LOG.md`). Next
   for the auditor: the improvement areas there (over-attribution in the learner model, the Tutor doing the student's mapping)
   point to one structural step, an end-of-session or pre-send check by a separate model call; it needs a decision before it is
   built and tested. **A3 is granted** (anchors: DI-20) and runs in its own chat under
   `PLAN-next.md` § 5, "Running A3 in its own chat".
   **Run 4 (2026-12-24, 01:20 to about 05:00 MST): done** (`experiments/2026-12-24_run4-tests.md`, LOG entry): second A1
   iteration, robot safety, distress replies, two-part start-read, the record audit built in the sandbox and tested offline.
   Next: a labelled set for the audit; the parent-question ambiguity (LOG entry, "Open for the auditor").
2. **Decisions chat with Alex:** in this order, by how much autonomous work each unlocks:
   (a) open questions 3 to 5 above;
   (b) anchors for the learning path: which Exp16 projects first, what the students know from MakeCode;
   (c) auditor-model content that may be published (`PLAN.md` § Decisions, M3);
   (d) the install test (a clean macOS user or a separate Claude Code config folder) and a go-ahead to move the plugin into
       `CodingTutor/tutor/` (M5);
   (e) open questions 1 and 2 (cohort, consent), not urgent.
   It also covers the review of run 2's results and `setup-proposal.md` § Decisions.

File ownership while both run: only the decisions chat writes `STATE.md` § Open questions and Go-aheads, and
`DESIGN-INPUTS.md`. The planning chat writes `PLAN.md`, the new plan file and `LOG.md`; it adds to `STATE.md` only its own
next-step line. Re-read a file before editing it.
