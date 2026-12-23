# STATE: current state of the Tutor build

Holds: phase, go-aheads, decisions, open questions, next step. Current state only; history in `LOG.md`.
Last updated: 2026-12-23 (end of overnight run 2).

## Phase

**Planning v0 done; sandbox prototype built and tested with simulated students (2026-12-23, overnight run 2).** Plan, architecture
and setup proposal: `PLAN.md`, `architecture.md`, `setup-proposal.md` (all proposals, not agreed). First behavioural tests:
`experiments/2026-12-23_scenario-tests.md`. The prototype plugin lives in a sandbox outside this repository; it moves here only
with a go-ahead. Milestones M1 (sandbox prototype) and M2 (scenario tests) of `PLAN.md` are reached in simulation; M3 onward
need the auditor (`PLAN.md` § Decisions).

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

## Next step

Overnight run 2 (2026-12-23, go-aheads above): deployment options from the current Claude Code docs, a setup proposal, plan v0,
architecture and gap list, then a sandbox prototype with behavioural tests against simulated students. Then Alex reviews the
results; the field-test questions above stay open until asked.
