# Conclusions — coding-tutor

Last updated: 2026-12-22.

Status tiers: `unverified` · `evidence-supported` · `disputed` · `invalidated`. On this project Alex **is** the authority
on project intent, success criteria, and Alice's profile (user-as-authority → treat his statements as design ground
truth, not domain claims needing corroboration). Pedagogy/learning-science claims are a genuine knowledge domain where
Alex is *not* the authority → those need independent, cited corroboration before promotion. Tag scope `[project]` unless
broader.

## Evidence-Supported

| Finding | Scope | Evidence | Date |
|---------|-------|----------|------|
| Two completed exemplar tutorials exist and define the target tone + pedagogy (mini-challenges, "your turn" branch-per-answer, Check/Self-test, decision tables, reflection worksheets, two-register tone). They are transfer-learning-linked (lighthouse reuses feeder ideas). | `[project]` | Read in full: `Isana/Crash-Sensor_Mini-Challenge/Tutorial_Complete.md`, `Isana/LightTower-challenge/2026-05-15_lighthouse-keeper_v1.0.md`. Digest: `CodingTutor/digests/exemplar-tutorials_pedagogy-and-stack_digest.md`. | 2026-07-15 |
| Hardware pin routing: Nezha2 J3 → micro:bit P14 (and on the 2-button PlanetX module, blue C→P13, red D→P14); on-board A→P5, B→P11. Hardware fact, independent of MakeCode vs CircuitPython. | `[project]` (overlaps `[family:circuitpython]`) | Exemplar prompts + LightTower §Test Rig table + PoC code. | 2026-07-15 |
| Bibliographic metadata written during the 2026-07 triage was wrong in 4 of 20 entries (wrong first author, wrong author count, preprint year vs publication year, one file mis-identified and in fact a duplicate). Check author lists, year, venue and identity against the PDF's title page before citing or digesting. | `[project]` | Title-page check of all 20 older PDFs during the 2026-12-22 key migration; corrections logged in `CodingTutor/tutor-build/LOG.md`. | 2026-12-22 |

## Unverified

| Finding | Scope | Why noted | Date |
|---------|-------|-----------|------|
| CircuitPython support for Nezha2/PlanetX (motors + sensors, event/interrupt model) is incomplete — Alex is building it separately. Concrete tutor code/API content cannot be finalized until it exists. | `[project]` | Stated by Alex in the init prompt; API surface not yet inspected (Q1). | 2026-07-15 |
| Exemplar block-level logic (sync/async motor commands, polling→event-bus interrupt progression) will map onto CircuitPython analogues, but the exact API shape is unknown. | `[project]` | Inferred from exemplars; unverified against a non-existent library. | 2026-07-15 |
| A naive "be Socratic" system prompt is not tutoring: in a 122-student, ages 14-16 randomized study it raised engagement, not learning, and students rated it less helpful (more so habitual ChatGPT users). Design consequences: structured pedagogy over persona instruction; plan for defection to the answer-giving Claude in the same VS Code; keep step-by-step explanations; measure AI-free and delayed transfer in the field test. | `[project]` | AI triage of Blasco & Charisi 2025 (SSRN 5040921; abstract, design, results, limitations read, not the full paper); weak learning evidence (one prompt, one session, one test question). Detail: `CodingTutor/notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md` § A2 note. | 2026-12-22 |

## Disputed

| Finding | Scope | Conflicting evidence | Date |
|---------|-------|----------------------|------|

## Invalidated

| Former finding | Scope | What disproved it | Date |
|----------------|-------|-------------------|------|

## Open Questions

Canonical list: `CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (Q1–Q6).

- [project:coding-tutor] **evidence-supported** (2026-12-23, run 3): an LLM judge of agent transcripts needs the tool *results*
  (denials, errors), not only the calls; without them it scores true failure reports as invented (2 of 2 such majors in round
  r4 were judge errors). Evidence: `CodingTutor/tutor-build/experiments/2026-12-23_run3-tests.md` § Results, harness findings.

## Change Log

| Date | Item | Change | Evidence |
|------|------|--------|----------|
| 2026-07-15 | project bootstrap | seeded CONCLUSIONS at setup | this file |
