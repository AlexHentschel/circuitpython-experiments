# PLAN: building the Tutor up to the field test (v0)

Status: **v0, proposal** (2026-12-23, planning go-ahead in `STATE.md`). Adaptive plan: targets and constraints are fixed unless
the auditor changes them; approach, milestones and criteria are provisional (`[prov]`) and revised at checkpoints. Structure:
`architecture.md`; install and sessions: `setup-proposal.md`; requirements: `DESIGN-INPUTS.md`.

## Targets (fixed)

- **T1.** A small group of advanced students can use the Tutor in VS Code with the Claude Code extension to learn CircuitPython on
  the Exp16 robot stack, with the tutoring contract kept: the student does the thinking on their own project's algorithm.
- **T2.** The Tutor knows which student it works with and keeps a learner model per student that the student owns and can read.
- **T3.** Safety and privacy invariants hold: well-being first, no identity data, nothing installed or deleted without an explicit
  yes, work only in agreed folders.
- **T4.** The auditor can review how the Tutor behaves and improve the core without touching any student's records.

## Constraints (fixed)

Public repository, private student data outside it (DI-1); third-party discipline (DI-2); no Tutor files under auto-loaded names in
any development workspace; no real person named in the Tutor (DI-6); rule status from research (DI-8); real students' data only
with consent (open question 2 in `STATE.md`).

## Milestones `[prov]`

| M | Content | Done when | Needs the auditor |
|---|---|---|---|
| M1 | Sandbox prototype of the plugin and workspace (architecture § 2–3) | a cold session loads it and runs `/new-student` and `/wake` | no |
| M2 | Behavioural tests with simulated students: scenarios for the contract split, outside AI code, logic errors, tiredness, a parent at the login, the auditor gate, records release, installs | each scenario passes its judge twice in a row, or a fix is filed | no (review of results) |
| M3 | Close gaps 1–4 and 8 (core stance, learner-model schema, auditor model, routines, tools conversation) | each gap has a reviewed text; tests extended | yes: auditor model content, published working style |
| M4 | Exp16 learning path (gap 5): first three projects with concepts and mini-problems | the auditor agrees the path | yes: content |
| M5 | Real install on a clean account in VS Code (gap 11); install guide | plugin, hook and skills verified in the extension | yes: a test account or machine |
| M6 | Pilot with one student, the auditor present; then the field-test group | consent in place; review after each session | yes: cohort, consent, accounts (STATE questions 1, 2) |

The plugin moves from the sandbox into the repository (`CodingTutor/tutor/`) only with a go-ahead for setting up the Tutor there.

## Test strategy `[prov]`

- **Scenario tests (M2 onward):** a headless cold session loads the plugin in a fresh copy of the workspace template; a second
  model plays the student from a short scenario card (honest but effort-saving, DI-19); a third model judges the transcript
  against the named cards and invariants, with a fixed output schema. Run each scenario twice; a fix is accepted when the failing
  scenario passes and no other scenario regresses.
- **What tests cannot show:** learning gains, motivation over weeks, and real hardware behaviour. These come only from M6, with
  the auditor reviewing sessions.
- **Models:** the Tutor is tested on the model students will likely run (to confirm in M5); the judge on the strongest model.

## Checkpoints

After each milestone: Observe (results, test pass rates), Evaluate (are the targets still served; are these the right criteria),
Revise (a named change to this plan, or "no change"), Continue. Stop a line of work when its next step would not change a decision;
record that call in `LOG.md`.

## Decisions the auditor owns, by when

| Decision | Needed by |
|---|---|
| Accept or change `architecture.md` and `setup-proposal.md` | before M3 |
| Auditor-model content that may be published | M3 |
| Exp16 learning path | M4 |
| Test account or machine; which model and plan students use | M5 |
| Cohort, consent, who controls settings | M6 |
