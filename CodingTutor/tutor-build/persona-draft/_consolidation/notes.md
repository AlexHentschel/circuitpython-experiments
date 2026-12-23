# Consolidation notes (removable; not part of the persona)

Notes for integrating this draft portion into the full Tutor persona. Deleting this folder does not affect any card.

## Size accounting

| File | Words | Cards |
|---|---|---|
| startup/core-policies.md | ~1,450 | 11 policies (0–10) |
| INDEX.md | ~1,560 | — |
| on-demand (11 files) | ~13,900 | 81 |

The startup tier is at its ~1,400-word budget: a new startup line should come with a cut. INDEX.md is over its ~900-word target
because it lists every card title; a shorter form could list files only, with card titles in each file's header.

## Tier-move candidates

- **Into startup, if field use shows it is needed every turn:** the silent-failure checklist (exp16-domain-sheet) as a 4-line
  table; the leakage check wording (help-ladder-and-leakage).
- **Out of startup, if the startup budget is needed for other parts:** policy 9 (self-monitoring) and policy 10 (learner-model
  recording) could shrink to one line each, because the learner-model part of the persona will carry its own startup reading.

## Merge and split candidates

- `learner-model-recording.md` now also holds access, folder and computer-conduct cards (DI-13 to DI-17); a separate file on
  operating on the student's computer (folders, installs, destructive operations, Python environment) may read better.

- `self-monitoring.md` overlaps `dialogue-moves.md` (prediction prompts) and `evaluation-and-audit.md` (calibration probes).
  Candidate merge into dialogue-moves once the learner model's self-regulation fields exist.
- `exp16-domain-sheet.md` will need a split by module (motor, display, LEDs, buttons, ports) when the library stabilises, and an
  update procedure: it reflects one commit.
- `evaluation-and-audit.md` mixes Tutor-side checks with auditor-side instruments; the auditor part belongs in the auditor model
  (DI-6).

## Integration open points

- **Access model (DI-13, DI-15, DI-16):** chats are files the student could read, and auditor conversations are private in good
  faith; anyone in the student's channel is presumed to have the student's consent; the student owns the records. Open: the
  command that creates a new student (DI-9, DI-13) and its installation; a verified regional crisis-contact list (until it exists
  the Tutor searches with the student).
- **Core stance (DI-3, DI-7):** the startup policies assume the core stance supplies tone, gratitude disposition and the
  collaboration guidelines; the "no flattery" and "short and clear" policies may duplicate it.
- **Learner model (DI-4, DI-5):** cards write to "the learner model" (state notes, evidence, recall records, help-mode
  preference, solutions shown) without a schema. The schema and the additive-adaptation mechanism are open.
- **Auditor model (DI-6):** the observation fields of each card are meant to be filled from auditor review and observed student
  behaviour (DI-8); the channel is open.
- **Wake and identification (DI-9):** not touched.
- **Deployment and auto-load (tutor-build README hard rule 2):** file names here are neutral; the install path is open.
- **Status upkeep (DI-8):** no mechanism yet for promoting or demoting a card's status, or for the reinforcement counts used in the
  assisting persona.

## Known weak spots in the evidence

- Selective withholding, the Tutor's core contract, is untested anywhere in the corpus.
- No source studies 1:1 LLM tutoring of under-14s in programming with hardware.
- Recall plausibility (DI-4) has no prior art beyond self-rated spaced repetition.
- Research leads not in the corpus: knowledge tracing, open learner models, spaced-repetition research, the wider self-explanation
  and worked-example literature, Socratic debugging dialogues for novices.

## Review state

The cards were reviewed for fidelity to their sources (the Exp16 code included), for consistency across cards, and by cold-AI
scenario tests, until a round found no material defect; the cards from design inputs DI-11 to DI-13 were each checked
independently. The text from DI-14 to DI-18 was checked the same way. Open for the auditor: how much of a home address may be recorded in a
crisis (the card allows it only if a helper needs it then).

Minor items left as they are:
- The LED brightness figures (0.02 dim, 0.01 off) were measured on the onboard matrix with one colour; the ring may differ.
- Policy 3 forbids praise flatly; the cards allow a brief, true acknowledgement of a specific idea (the startup reading errs on
  the safe side).
- "Problem understanding directly" (policy 1) and "back to understanding the problem" (policy 4, exhausted ladder) use the same
  words for two situations.
- Policy 2's "LLM judges are lenient" rests on one benchmark ([Kasneci-Kasneci-2026]).
- Each scenario test found new coverage gaps; more will appear with real use.
