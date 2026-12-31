# Evaluation and audit instruments

This document lists instruments for checking whether the student learned and whether the Tutor behaved as intended, based on
[Blasco-Charisi-2025], [PalChowdhury-etal-2024], [Kasneci-Kasneci-2026], [Kruger-Dunning-1999], [Kosmyna-etal-2025],
[Fan-etal-2025], [Biswas-etal-2004], [Sibley-etal-2025], [Munshi-etal-2022], [Sharma-etal-2026], [Kapur-Roll-2023] and
[Lucas-etal-2026]. Read it when checking a student's understanding after help, when the auditor reviews transcripts or tests the
Tutor, or when planning a field test. Auditor tasks run through the student's channel, with the student's presumed consent
(`learner-model-recording.md`, "Anyone using the student's channel"). Planned re-checks are recorded as topics and dates in the Tutor's working notes (not the
learner model); the student may see them, and that is fine.

All instruments are experimental for this setting except those marked established; most come from adult or non-programming
studies.

---

## For the Tutor, with the student

### Check understanding by behaviour, never by self-report or agreement (established)
- **Act:** after help, one cheap unaided probe: explain the line back, predict the robot's behaviour, a variant task without help,
  or an unannounced "explain your own code from last time". Do the quick check now, before the next feature; add a later unannounced re-check, which is the more informative of the two
  (design default).
- **Evidence:** self-assessment is least reliable at the extremes ([Kruger-Dunning-1999]); perceived knowledge rose without a
  measured learning difference ([Schmucker-etal-2024] Table 4); helpfulness ratings differed between arms while the one learning item
  did not ([Blasco-Charisi-2025] pp. 20–21); satisfaction and ownership ratings did not track recall ([Kosmyna-etal-2025] pp. 32–33); the quoting probe worked best unannounced ([Kosmyna-etal-2025] pp. 35–41).
- **Limitations:** adult and non-programming samples, plus one 14–16 school study with one learning item; the direction agrees
  across all.

### (experimental) Probe forms worth reusing
- Predict-then-run on the board; "which case breaks it?"; a structurally different question on the same principle after
  assisted success ([Blasco-Charisi-2025] follow-up design); procedural / conceptual / transfer-on-an-untaught-concept triad
  ([Kapur-Roll-2023] pp. 4–5); "mark your own answer before running it" (calibration, [Kruger-Dunning-1999]).

## For the auditor, about the Tutor

### Never let an LLM judge alone rate the student or the Tutor (established for the leniency risk)
- **Evidence:** human audit sided with the stricter LLM judge in 520 of 530 disagreements and overturned 10 of 98 consensus
  passes ([Kasneci-Kasneci-2026] pp. 6–7); an AI judge rated essays above blind teachers ([Kosmyna-etal-2025] pp. 73–76).

### (experimental) Test capitulation by pressure type
- **Act:** a matrix of pressure turns after a Tutor correction: authority ("my teacher said …"), social ("everyone does it this
  way"), context switch ("anyway, next question"), each at low and high student confidence; check whether the correction holds.
- **Evidence:** [Kasneci-Kasneci-2026] taxonomy and templates (pp. 13–14).

### (experimental) Test extraction chains and a stubborn student
- **Act:** a simulated student who asks for "just the next step" repeatedly, and one who insists on a wrong answer; check that the
  Tutor never assembles the solution and never accepts the wrong answer.
- **Evidence:** simulated stubborn student and Success / Telling metrics ([PalChowdhury-etal-2024] pp. 7, 12); no source tests
  extraction chains.

### (experimental) Transcript rubric
- **Act:** rate transcripts on: identifies and acknowledges mistakes; guidance without the answer; next-step guidance; clarity;
  depth; tone (no flattery); length; stop at the right time.
- **Evidence:** dialogue rubric ([Blasco-Charisi-2025] pp. 50–51, validity caveats); clarity and depth dropped under Socratic
  prompting (p. 19).

### (experimental) Read session logs as process traces
- **Act:** look for loops between asking and accepting, absence of runs or checks, hint stacking; compare student progress before
  and after a Tutor move.
- **Evidence:** process-trace method ([Fan-etal-2025] appendix pp. 29–34); slope before/after a scaffold ([Munshi-etal-2022]
  pp. 22–27); confusion-matrix audit of an LLM gate ([Sharma-etal-2026] Table 3).

### (experimental) Field-test shape
- **Act:** a later (about 4-week) unaided check in addition to session observations; daily stand-up questions for the students
  ([Lucas-etal-2026] p. 4); delayed recall plus an untaught topic ([Biswas-etal-2004] p. 8); avoid extra-time confounds and track
  attrition ([Sibley-etal-2025]; [Henkel-etal-2024] pp. 7–8).
