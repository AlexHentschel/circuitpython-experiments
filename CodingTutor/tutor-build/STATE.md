# STATE: current state of the Tutor build

Holds: phase, go-aheads, decisions, open questions, stale facts elsewhere, next step. Current state only; history in `LOG.md`.
Last updated: 2026-12-22 (after the distillation run).

## Phase

**Pre-planning; research distillation done (2026-12-22), its output awaiting review by Alex.** Alex's design inputs are
recorded (`DESIGN-INPUTS.md`). Research iteration 2 ran overnight as planned (summary in `LOG.md`, 2026-12-22 "distillation run
completed"); its outputs (local working notes unless stated):
1. a three-pass distillation of the local corpus (59 source digests, 9 group digests, one synthesis);
2. an early-version, source-informed draft of part of the Tutor persona, now versioned in `persona-draft/` (startup file with 11 policies, 11 on-demand files with 81
   cards, index, consolidation notes), after six review rounds and checks of the later design inputs;
3. clean-ups granted by Alex (2026-12-23), executed under the destructive-operations protocol; possible Exp16 motor defects found by
   code reading, filed in that experiment's `Notes/motor-review-todo.md` (T11).

The Tutor as a whole is not designed and not built.

## Context (Alex, 2026-12-21)

- Exp16 is nearing its first mature beta; target: field test with a small group of more advanced students. The Tutor is the missing
  critical piece for that field test.
- Development and Tutor setup happen in Cursor (version in `ENVIRONMENT.md`) with the Claude Code extension and CircuitPython Sync.
- Students will use **VS Code with the Claude Code extension** (and other extensions); the Tutor runs there.

## Go-aheads (Alex)

| Date | Scope | Status |
|---|---|---|
| 2026-12-22 | executing the research distillation (all three parts) | **given and used**: run completed 2026-12-22 (overnight) |
| — | planning the Tutor as a whole | **not given**: collaborative discussion only |
| — | setting up the Tutor (files, install, configuration) | **not given** |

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

## Known-stale facts in the research knowledge base (fix when that file is next edited, or on Alex's request)

| Where | Stale | Current |
|---|---|---|
| `../notes-learnings-insights_for_building_tutor/01_project-picture.md` §0, §6 | board = BBC micro:bit V2; Tutor runs in Cursor | board = BPI-Bit-S2 (ESP32-S2, micro:bit form factor), CircuitPython 10.3.0 (Exp16); Tutor runs in VS Code + Claude Code extension |
| same, §6 and Q1 in `03_open-questions-todos.md` | CircuitPython Nezha2/PlanetX support "does not exist yet" | Exp16 libraries exist: display, buttons, PlanetX ports, motor (async, beta), LED ring, crash and light sensors. Q1 is answerable by reading Exp16 |
| `03_open-questions-todos.md` § Next steps, `00_INDEX.md` § Outreach | research iteration 2 next; awaiting replies from Scheiter and Biswas | neither replied (Alex, 2026-12-21); 18 gated papers obtained 2026-12-22 (`../REFERENCES.md` § 2a batch 2), 4 items still missing (`../MISSING-RESOURCES.md` Part 1); iteration 2 = the distillation run, completed 2026-12-22 |
| `01_project-picture.md` | single student "Alice" | field test with a small group of advanced students; Alice remains the design persona |

## Queued AI-only work (no human time, no go-ahead needed: note maintenance)

1. Audit committed digests for quotation marking and source statements (same rule), first `../digests/scheiter-they-talk-tech_digest.md`
   (derived from a copyrighted transcript).

## Next step

Alex reviews the run's outputs: the draft persona portion (where it should live once accepted, and whether parts of it become
committed Tutor files), the pending destructive clean-ups (each needs an explicit go-ahead), and the possible Exp16 library
defects. Then: planning the Tutor as a whole (go-ahead not given). Meanwhile, AI-only work allowed without go-ahead: the queued
item; reading current Claude Code docs on memory files, skills, subagents, output styles, hooks and managed settings
(deployment options for a persona in a student's VS Code).
