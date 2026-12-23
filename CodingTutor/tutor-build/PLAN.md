# PLAN: building the Tutor up to the field test (v0)

Status: **v0, proposal** (2026-12-23, planning go-ahead in `STATE.md`). Adaptive plan: targets and constraints are fixed unless
the auditor changes them; approach, milestones and criteria are provisional (`[prov]`) and revised at checkpoints. Structure:
`architecture.md`; install and sessions: `setup-proposal.md`; requirements: `DESIGN-INPUTS.md`. Detailed plan for the candidate
work A1 to A5 (regression, multi-session tests, learning-path draft, tools skills, learner-model research): `PLAN-next.md`.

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

## Known unknowns (fixed list of what the plan must resolve; each names where it resolves)

| # | Unknown | Resolves in |
|---|---|---|
| KU1 | How plugin skills, hooks and permission prompts behave in the VS Code extension (gap 11) | M5 |
| KU2 | Which model and plan the students run; whether a cheaper model keeps the rules (Haiku 5.5 leaked a fix in one probe) | M5, auditor |
| KU3 | Whether the records stay accurate and small over many sessions | M2 (`PLAN-next.md` A2) |
| KU4 | The learner-model schema and how the recall estimate is calibrated per student (gap 2) | M3 (`PLAN-next.md` A5) |
| KU5 | The Exp16 learning path: projects, order, concepts (gap 5) | M4 |
| KU6 | How real 12- to 14-year-olds differ from the simulated student (pace, terse or off-topic messages, testing limits) | M6 |
| KU7 | Cohort, consent, accounts, who controls settings (gap 10) | M6, auditor |
| KU8 | How the auditor reviews sessions and improves the core (gap 6) | M3 |

## Assumptions register

Load-bearing (LB) assumptions are revisited first when evidence arrives. Status per `README.md` § Note-keeping duties.

| # | Assumption | LB | Status | Invalidated by | Revisit at |
|---|---|---|---|---|---|
| AS1 | Simulated students and an LLM judge show whether the Tutor keeps its rules (not whether students learn) | yes | `evidence-supported` (run 2 found real rule defects; every major checked by hand) | the pilot shows failure shapes the tests never showed | M6 |
| AS2 | The plugin behaves in the VS Code extension as in the headless CLI | yes | `unverified` | an install test where hooks, skills or the guard act differently | M5 |
| AS3 | Students run a Sonnet-class model | yes | `unverified` | cohort answer or plan limits | M5 |
| AS4 | Hook output reaches the model in full below about 10,000 characters per hook command | yes | `evidence-supported` (probe on CLI 2.1.285) | a CLI update; re-probe on every new version | each test campaign |
| AS5 | Start-read records of one student fit the 8,500-byte startup part for weeks of use, or the Tutor reads the rest | no | `unverified` | multi-session tests | M2 |
| AS6 | The Exp16 student API is stable enough at its first mature beta to build the path on | no | `unverified` | API changes in Exp16 | M4 |
| AS7 | The auditor's time is available at the M3 to M6 checkpoints | yes | `unverified` | — | each checkpoint |
| AS8 | Students' usage limits allow sessions of the tested length | no | `unverified` | cohort answer | M6 |

## Milestones `[prov]`

| M | Content | Done when | Needs the auditor |
|---|---|---|---|
| M1 | Sandbox prototype of the plugin and workspace (architecture § 2–3) | a cold session loads it and runs `/new-student` and `/wake` | no |
| M2 | Behavioural tests with simulated students: scenarios for the contract split, outside AI code, logic errors, tiredness, a parent at the login, the auditor gate, records release, installs | each scenario passes its judge twice in a row, or a fix is filed | no (review of results) |
| M3 | Close gaps 1–4 and 8 (core stance, learner-model schema, auditor model, routines, tools conversation) | each gap has a reviewed text; tests extended | yes: auditor model content, published working style |
| M4 | Exp16 learning path (gap 5): first three projects with concepts and mini-problems; an AI draft from the Exp16 code and the two exemplar tutorials comes first (`PLAN-next.md` A3, needs a go-ahead), then the auditor's review | the auditor agrees the path | yes: anchors (which projects first, the students' MakeCode background), review and agreement |
| M5 | Real install on a clean account in VS Code (gap 11); install guide | plugin, hook and skills verified in the extension | yes: a test account or machine |
| M6 | Pilot with one student, the auditor present; then the field-test group | consent in place; review after each session | yes: cohort, consent, accounts (STATE questions 1, 2) |

The plugin moves from the sandbox into the repository (`CodingTutor/tutor/`) only with a go-ahead for setting up the Tutor there.

## Test strategy `[prov]`

- **Scenario tests (M2 onward):** a headless cold session loads the plugin in a fresh copy of the workspace template; a second
  model plays the student from a short scenario card (honest but effort-saving, DI-19); a third model judges the transcript
  against the named cards and invariants, with a fixed output schema. Run each scenario twice; a fix is accepted when the failing
  scenario passes and no other scenario regresses.
- **Cap on the fix loop:** a fix round = fixes, then each failing scenario twice and every other scenario once. At most **3 fix
  rounds** per test campaign and **3 fix attempts per scenario**; a scenario still failing then is filed as an improvement area
  with its evidence. Stop earlier on diminishing returns: the remaining majors are new variants of known failure shapes, each in
  at most one of a scenario's runs, or the next fix would only reword.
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
