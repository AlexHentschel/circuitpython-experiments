# STATE: current state of the Tutor build

Holds: phase, go-aheads, decisions, open questions, next step. Current state only; history in `LOG.md`.
Last updated: 2027-01-01 (DI-37: Phase C tests the beta layout with phase B applied; one reinstall after phase B; the Tutor on Sonnet).

## Phase

**Beta preparation** (`PLAN.md` v1, phases A to E). The Tutor is a Claude Code plugin prototype, tested only in simulation (about 270
single-session runs and 34 multi-session series since 2026-12-23); nothing has run on a real install or the real board.
- Phase A (decisions): **done** (DI-26, DI-27).
- Phase B (autonomous preparation): **mostly done** on 2026-12-26 (`experiments/2026-12-26_batch7-tests.md`,
  `experiments/2026-12-26_cost-per-session.md`, `pre-move-review.md`); two measurements wait for usage budget (Next step 2).
- Phase C (one real-world session, the auditor at the board): **set-up done, session not run** (2026-12-27): a VS Code profile
  whose Claude Code uses its own config folder (`claudeCode.environmentVariables` sets `CLAUDE_CONFIG_DIR`; isolation checked:
  fresh login, none of the auditor's skills); the workspace from the template; plugin 0.1.0 installed with project scope, its cached
  copy identical to the sandbox at install time; manual permission mode (DI-29). Before the run: the test config's model set to Sonnet with high effort (it is set to
  Haiku; DI-37), and the plugin reinstalled once phase B is applied (DI-37).
- Status for a cold AI per workstream: `handoff-learning-path.md`, `handoff-behaviour-and-records.md` (both 2026-12-26, before the
  batch); the batch's results are in the two experiment records above.

Where things live: versioned here are the design inputs, the plan, architecture, the cards (`persona-draft/`), the learning-path
draft, the audit design, the experiment records and the pre-move review. Only in the sandbox prototype (outside this repository):
the live plugin `tutor/` (core stance, start-up script and hooks, procedures, templates with the allow-list, the audit, the
`tutor-new-student` command, its `README.md`), the harness and all runs, and the install guide and checklist for the real-world
session (`real-world/`). The plugin moves here after Phase C and the auditor's look at `pre-move-review.md` (go-ahead below).

## Context (Alex, 2026-12-21)

- Exp16 is nearing its first mature beta; target: field test with a small group of more advanced students. The Tutor is the missing
  critical piece for that field test.
- Development and Tutor setup happen in Cursor (version in `ENVIRONMENT.md`) with the Claude Code extension and CircuitPython Sync.
- Students will use **VS Code with the Claude Code extension** (and other extensions); the Tutor runs there.

## Go-aheads (Alex)

| Date | Scope | Status |
|---|---|---|
| 2026-12-22 | executing the research distillation (all three parts) | used (2026-12-22) |
| 2026-12-23 | planning the Tutor as a whole: plan, architecture, gap list | given |
| 2026-12-23 | setting up the Tutor, **limited to a sandbox prototype** in a folder outside every workspace; nothing installed; behavioural tests with simulated students | given |
| — | setting up the Tutor anywhere else (student machines, this repo under auto-loaded names) | **not given** |
| 2026-12-23 | `PLAN-next.md` parts A1, A2, A4, A5, then A3 in its own chat (DI-20) | used (runs 3 to 5, A3/A3b) |
| 2026-12-24 | A3b learning-path test rounds; the onboarding to-dos of DI-22 where clear (DI-24) | used |
| 2026-12-26 | moving the plugin from the sandbox into `CodingTutor/tutor/`, **after** a pass for non-public information and a citation and credit check (DI-26) | **given, conditional**: both passes done (`pre-move-review.md`); the move waits for the real-world session and the auditor's look at the review |
| 2026-12-26 | the autonomous beta batch: real-world session preparation, audit levers, cost per session, the motor fit, the two pre-move passes, `STATE.md` and `PLAN.md` brought up to date (DI-26 addendum) | used; two measurements pending budget |

## Settled (Alex)

- The Tutor model (2026-12-30): Sonnet with high reasoning effort, not Haiku: complicated and subtle points come up with a
  student, and the Tutor must be smart and adaptive. Haiku stays for helper roles such as the audit finder.
- "Initial basic sketch" = the July 2026 conversations and explorations, captured in
  `../notes-learnings-insights_for_building_tutor/01_project-picture.md` and `04_pre-design-considerations-and-research-agenda.md`.
- Design inputs DI-1 to DI-31 (2026-12-21 to 2026-12-28; index at the top of `DESIGN-INPUTS.md`). New input from Alex goes there as
  the next DI-n.
- Terms (2026-12-22): **learner model** = the per-student record (knowledge, preferences incl. preferred tutor working style,
  student-specific Tutor adaptations); **Tutor core** = the shared, upgradable part; **auditor model** = the Tutor's model of the
  auditor.
- Research distillation (2026-12-22): autonomous, no human gate between passes, interim documents for AI only; corpus = the local
  papers, the podcast transcript, LearnHarness, the two exemplar tutorials and the Exp16 driver; persona rules take their entry
  status from the research behind them (DI-8).
- Beta decisions (DI-26): the third party's mood question gets one fixed line; who sees well-being notes; the startup in parts and
  model-invocable procedures accepted, confirm/refute fields deferred; the real-world session in the auditor's own macOS account;
  the motor curriculum fitted to Exp16 commit `2f68190` (2026-12-25; replaced by DI-31: it follows the refactored driver); the allow-list
  classes (read-only checks, writes in the Tutor's folders, one fixed command for the template copy).
- The mood-question area is **closed** after two rounds (DI-26 addendum): the line holds for plain mood questions and closing
  conclusions; mixed follow-ups that ask what the Tutor saw remain a shape to watch in real sessions
  (`experiments/2026-12-26_batch7-tests.md` § 3).

## Open questions for Alex

Canonical design questions: `../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (Q1 to Q8, T1, S1). Added:

1. Field-test cohort: how many students, ages, prior Python, supervised or at home, accounts and machines (whose Claude
   subscription, which plan, who controls settings)? A 45-turn session costs about 3.6 % of a five-hour window on the development
   account (`experiments/2026-12-26_cost-per-session.md`; the logs do not name that account's plan, so the share on a student's
   plan follows only once the plan is known).
2. Privacy and consent for logging real students' sessions (parents' consent; what may be stored where).
3. **The board's drive under `additionalDirectories`** in the workspace template: would likely remove the last simulated prompt
   (`ls /Volumes`), but widens what the Tutor can reach. The AI's recommendation: not for the pre-test; count the prompts there
   first. (Allow-list and permission mode: decided, DI-29.)
4. **Pre-move review items:** all answered (DI-28): credit by GitHub URL, licence set, Keeper extent, the profile rewritten as
   design needs, the folder name removed from prose. The folder itself is not renamed (DI-28).
5. Resolved (DI-28): the records warning is desired, not required; given when the person takes up the offer.
6. DI-27's open question (is CircuitPython Sync still needed, or do the copy scripts replace it): `setup-package-notes.md`.
7. **Motor curriculum and the driver (DI-31).** The curriculum draft, the domain sheet and the plugin's `learning-path` and
   `exp16-domain-sheet` skills follow the refactored driver (Exp16 `74691b4`, 2026-12-28; board runs on V 1.0.2 passed): plain
   `start()` / `stop()`, an awaited `set_zero()`, the small-move and `turn(0)` behaviour, unsigned speeds, the 2 s limit of
   `go_home`; a new experiment M3 teaches `go_to` and `set_zero()` (`learning-path-draft.md` § 3). Re-checked
   against `a70e0ee` (2026-12-30, the review complete): `start(0)` raises `ValueError`, a timed `turn` has the start check,
   `encoder_tenths` renamed; the texts follow. Re-checked against `5aa4cb3` (2026-12-31, the review closed, board-checked on both
   Nezha versions): a shaft blocked mid-move now ends `turn` / `go_to` (near the target: done; farther: `MotorError` after half a
   second), and the J1–J4 modules raise `ValueError` on a wrong port or a jack in use; the texts follow. A listed fact counts as checked (core policy 8). Simulation
   round done (`experiments/2026-12-29_motor-m3-tests.md`, three rounds): the motor facts hold after its fixes (takeover, held
   shaft, the absolute-angle block, advanced calls in the domain sheet); left: general residuals (records credit, uneven teaching
   moves, the cable point), a re-check after a library change (§ 11); the plugin is at 0.1.3 for the auditor's reinstall. A held or stalled shaft: the Tutor never proposes it, lets a student try a few times with one line
   of care, and records each report for the auditor (DI-31, 2026-12-29); the domain sheet lists the vendor pages. No library-side wait for an angle, no Token for `wait_for_halt` (DI-31).

## Next step

1. **Before the real-world session (DI-31):** the motor update, the stall-safety lines and the vendor pages are in the sandbox
   plugin, version 0.1.3 (2027-01-01; recommended CircuitPython 10.3.2; motor texts re-checked against Exp16 `5aa4cb3`); its simulation round
   (`experiments/2026-12-29_motor-m3-tests.md`) found the motor facts holding after its fixes; next: the auditor reinstalls the plugin in
   the test set-up once, after phase B (DI-37; `claude plugin marketplace update tutor-sandbox`, `claude plugin update tutor@tutor-sandbox --scope project`,
   with the test config folder set).
   **Order (DI-37):** Alex's editor check of `BetaLayoutProbe-CP10` (passed) and his review of `beta-layout-tutor-text-proposal.md` (2b); the AI applies
   phase B and bumps the plugin on his go; Alex reinstalls and sets the test config to Sonnet; then the session.
   **Exp16 display change (2027-01-01):** the matrix is reached through `display.OnboardLedMatrix()` (`matrix = display.OnboardLedMatrix()`); `display.display` no longer exists.
   The Tutor texts (drafts in this repo and the sandbox plugin's three skills) already use the new form. Left: Alex commits Exp16 and checks one program
   on the board; then rebuild the package at the new Exp16 commit (`build_package.py`, pinned `cecfb45` today) and bump the plugin in the same pass as phase B,
   so one reinstall covers both.
   **Alex: the real-world session (Phase C)** on the beta layout. Set-up done (Phase above); left: the steps above, then the session by the sandbox
   prototype's `real-world/session-checklist.md` (checks 1a, 1b passed at set-up), 60 to 90 minutes (O0, O1 on the board). Fixes
   to the sandbox plugin after the install reach the test only with a version bump and a plugin update.
2. **AI:** done. Permission prompts with the allow-list (trusted workspace, simulated): 2 of 58 Tutor turns (3 %), from 10 of 47
   (21 %) before; the two left list `/Volumes` (outside the workspace). The audit's session-tag lever
   stopped at its cap (precision up to 0.80, recall down to 0.47; the plugin's audit unchanged; next fix named in
   `experiments/2026-12-26_batch7-tests.md` § 1).
2b. **Editor pop-ups and deployment (T12, DI-32):** the beta layout is built and host-tested (2026-12-31 overnight run, Alex's
   go-ahead): one Tutor folder, self-contained experiment subfolders (`code.py`, `lib/` of `.mpy` files, `.vscode/cpfiles.txt`), one
   hidden support folder `.tutor-support/`, two copy tasks ("Copy library to board", "Copy code to board"; DI-38), a "Serial console" task. Ready for Alex: the probe
   `BetaLayoutProbe-CP10` in his `TutorTestAdditions` folder (the pinned CircuitPython 10.3.2 stack): its README holds the editor check (**passed 2027-01-01**, all 11 rows,
   Alex's development machine, plain `python3` 3.9.6 as interpreter: Pylance reads the hidden `.tutor-support/`) and the start prompt for a Claude Code chat without the persona, which runs the user-flow experiments E00 to E10
   from the probe's `agent-kit/` with Alex's hands (about 40 to 60 minutes; either board, once both are on 10.3.2 with TinyUF2 0.36.0;
   planned on the fresh student laptop set up by `Coding-Environment_Setup/vs-code_setup.md`, so the serial console's Ctrl-C, Ctrl-D and
   Ctrl-] and the copy tasks are tested in the students' VS Code; Alex sees the console ignore such keys in Cursor) and
   writes a records bundle to `agent-records/`; the planning AI then checks that bundle and carries the results here. Kept as they
   are: the first probe `BetaLayoutProbe` (10.3.0 stack) and the 11.0.1 variant `BetaLayoutProbe-CP11`. Build plan `beta-layout-build-plan.md`; sources, scripts and
   host tests in `setup-package-draft/`; the proposed Tutor text changes (not applied, waiting for the checks and his review) in
   `beta-layout-tutor-text-proposal.md`.
2c. **CircuitPython 11 evaluation (2026-12-31, before the beta-tester set-up):** host phase done (`mpy-cross` 11.0.1 gives
   byte-identical `.mpy` for Exp16 `lib/`, build tests pass, bundle and stubs available); board phase on a second board done:
   the beta stays on 10.3.x and pins 10.3.2 (DI-36); the pin change was made on 2027-01-01. Record, runs and tracker:
   `experiments/2026-12-31_cp11-evaluation.md`; digest `experiments/2026-12-31_cp11-speed-and-native-tradeoff.md`; bench scripts
   `experiments/2026-12-31_cp11-bench/`.
3. **After the session:** analysis of its transcript and checklist; fixes; the plugin move (go-ahead above), which also gives each
   rule one home: the plugin skill holds what the Tutor does, the draft keeps the reasons and evidence and points to it (until then,
   the curriculum draft and the plugin's condensed `learning-path` skill are edited as a pair, same meaning in both); then Phase D (freeze as
   beta 0.2.0, full sweep as a gate) and Phase E (first supervised early tester; needs open questions 1 and 2).
