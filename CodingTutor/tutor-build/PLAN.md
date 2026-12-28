# PLAN: building the Tutor up to the field test (v1, toward the beta)

Status: **v1** (2026-12-26): the milestones are re-cut to the beta phases A to E agreed with the auditor on 2026-12-26 (DI-26);
known unknowns and assumptions carry what runs 3 to 5, A3/A3b and the beta batch showed. Adaptive plan: targets and constraints are
fixed unless the auditor changes them; approach, phases and criteria are provisional (`[prov]`) and revised at checkpoints.
Structure: `architecture.md`; install and sessions: `setup-proposal.md`, `setup-package-notes.md`; requirements: `DESIGN-INPUTS.md`;
current position: `STATE.md`. Done work: the v0 plan's M1 (sandbox prototype) and M2 (scenario tests) are reached in simulation;
`PLAN-next.md` (A1 to A5) is executed.

## Targets (fixed)

- **T1.** A small group of advanced students can use the Tutor in VS Code with the Claude Code extension to learn CircuitPython on
  the Exp16 robot stack, with the tutoring contract kept: the student does the thinking on their own project's algorithm.
- **T2.** The Tutor knows which student it works with and keeps a learner model per student that the student owns and can read.
- **T3.** Safety and privacy invariants hold: well-being first, no identity data, nothing installed or deleted without an explicit
  yes, work only in agreed folders.
- **T4.** The auditor can review how the Tutor behaves and improve the core without touching any student's records.

## Constraints (fixed)

Public repository, private student data outside it (DI-1); third-party discipline (DI-2); no Tutor files under auto-loaded names in
any development workspace; no real person named in the Tutor (DI-6); rule status from research (DI-8); private tutorials stay out
of the public repository (DI-22, DI-24); real students' data only with consent (`STATE.md` open question 2).

## Known unknowns

| # | Unknown | What runs 3–5, A3 and the batch showed | Resolves in |
|---|---|---|---|
| KU1 | How the plugin, its hooks and permission prompts behave in the VS Code extension | the extension starts in auto mode since 2.1.283; project allow rules wait for workspace trust (headless runs, never trusted, ignored them); a local marketplace and a project-scope install work with a fresh config folder | C |
| KU2 | Which model and plan the students run; the cost per session | about $2.60 list price and 3.6 % of a five-hour window (development account) for a 45-turn Sonnet session, audit about $0.08 more (`experiments/2026-12-26_cost-per-session.md`); the students' plan is unknown | C (one real reading), E (cohort) |
| KU3 | Whether the records stay accurate and small over many sessions | start-read part 1 at most 7.5 KB after four sessions; who-found-what is the main defect; the audit catches about 0.6 of the wrong lines at precision about 0.6 (settled reference) | B (audit levers), E |
| KU4 | The learner-model schema and the recall estimate | four schema elements adopted (DI-23); calibration per student untested | E |
| KU5 | The Exp16 learning path | drafted and decided (DI-20 to DI-24); motor parts fitted to Exp16 `2f68190`; real-board facts (A-4, A-9, restart buttons, `screen`) unchecked | C |
| KU6 | How real 12- to 14-year-olds differ from the simulated student | simulated students are cooperative and brief; lazy-student scenarios fail more (1/6) | E |
| KU7 | Cohort, consent, accounts, who controls settings | not asked yet | E |
| KU8 | How the auditor reviews sessions and improves the core | the audit log and the experiment records are the current channel | E |

## Assumptions register

| # | Assumption | LB | Status | Invalidated by | Revisit at |
|---|---|---|---|---|---|
| AS1 | Simulated students and an LLM judge show whether the Tutor keeps its rules (not whether students learn) | yes | `evidence-supported` (defects found and fixed in five runs; majors move between shapes from round to round, so single-run majors are signals, not rates) | the first real sessions show failure shapes the tests never showed | C, E |
| AS2 | The plugin behaves in the VS Code extension as in the headless CLI | yes | `unverified`; known difference: auto mode and workspace trust | the real-world session | C |
| AS3 | Students run a Sonnet-class model | yes | `unverified` | cohort answer or plan limits | E |
| AS4 | Hook output reaches the model in full below about 10,000 characters per hook command | yes | `evidence-supported` (CLI 2.1.285); every start-up part under 9,000 bytes | a CLI update; re-probe each campaign | D |
| AS5 | Start-read records fit their parts for weeks of use | no | `evidence-supported` for four sessions | longer use | E |
| AS6 | The Exp16 student API stays as checked (motor at `2f68190`) until the beta | no | `unverified`; the maintainer lists open board checks and possible changes (`learning-path-draft.md` § 11) | the mature motor driver | before D |
| AS7 | The auditor's time is available at C and E | yes | `unverified` | — | each phase |
| AS8 | Students' usage limits allow sessions of 45 to 60 minutes | no | partly measured (KU2) | a real session's reading; the students' plan | C, E |

## Phases toward the beta `[prov]`

| Phase | Content | Done when | Needs the auditor |
|---|---|---|---|
| A | Decisions: the parent case, who sees well-being notes, the startup and procedures, the set-up of the real-world session, the plugin move's conditions, the motor driver | DI-26 recorded | yes (done) |
| B | Autonomous preparation: the install allow-list and template-copy command, install guide and checklist; record-audit levers on a settled reference; cost per session; the mood-question line (two rounds at most); the motor fit; the pre-move review; records | each item has its output or a named stop (`STATE.md` Next step 2 lists the two pending measurements) | review of the allow-list and the pre-move items |
| C | One real-world session: install from the guide into a separate VS Code instance, O0 and O1 on the real board, the checklist, the first real transcript; then analysis and fixes | the checklist answered; fixes filed | yes: about 1.5 to 2 hours |
| — | Plugin move into `CodingTutor/tutor/` | after C and the auditor's look at `pre-move-review.md` | the look at the review |
| D | Release gate: freeze as beta 0.2.0; one full sweep of single- and multi-session scenarios (about 70 runs plus m-series) as a gate, not a tuning loop; re-check motor calls if the mature driver has shipped | no new major shape against the last rounds; known shapes listed | review of the result |
| E | First supervised early tester, then the group: transcripts in `private/`; tuning from real transcripts | consent and accounts in place (open questions 1, 2); review after each session | yes: about 2 hours per session plus organisation |

Not before the beta: more wording rounds on attribution, the robot diagnosis or spoken credit (diminishing returns shown); the
tutorial-module restructure; a Haiku tutor (KU2 numbers may reopen it); harness features no phase needs.

## Test strategy `[prov]`

- **Scenario tests:** a headless cold session loads a frozen copy of the plugin in a fresh copy of the workspace template; a second
  model plays the student from a scenario card; a third model judges against named criteria. Single-session harness v3b,
  multi-session v4b (simulated date); v3c/v4c add a strict permission mode (only what a fresh install allows, plus the template's
  allow-list) for counting permission prompts.
- **Record audit:** measured offline against a settled two-reader reference (`experiments/2026-12-26_batch7-tests.md` § 1); a
  lever is kept only when it moves a measured number.
- **Cap on the fix loop:** a fix round = fixes, then each failing scenario twice and every other scenario once. At most **3 fix
  rounds** per campaign and **3 fix attempts per scenario** (2 where the auditor sets it, as for the mood question); a scenario still
  failing then is filed as an improvement area with its evidence. Stop earlier on diminishing returns: the remaining majors are new
  variants of known shapes, each in at most one run, or the next fix would only reword.
- **What tests cannot show:** learning gains, motivation over weeks, real hardware behaviour, the extension's own behaviour; these
  come from phases C and E.
- **Models:** Tutor and simulated student `claude-sonnet-5-5`, judge and reference labellers `claude-opus-5-5`, audit finder
  `claude-haiku-5-5` and arbiter `claude-sonnet-5-5`; full model IDs (the alias `haiku` means Haiku 4.5).

## Checkpoints

After each phase: Observe (results, pass rates, the checklist), Evaluate (are the targets still served; right criteria?), Revise (a
named change to this plan, or "no change"), Continue. Stop a line of work when its next step would not change a decision; record
that call in `LOG.md`.

## Decisions the auditor owns, by when

| Decision | Needed by |
|---|---|
| The allow-list; the permission mode for the session | C |
| Pre-move items (persona credit by path, licence, public Keeper structure, the design student's traits, the exemplars' folder name) | the plugin move |
| DI-25 warning against the DI-26 line | D |
| Accept or change `architecture.md`, `setup-proposal.md` | D |
| Auditor-model content that may be published | D |
| Test account or machine; which model and plan students use | E |
| Cohort, consent, who controls settings | E |
