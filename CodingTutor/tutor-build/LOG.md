# LOG: sessions and experiments, newest first

Holds: what each session did and found; every experiment with the fields required by `README.md` § Note-keeping duties, "Reproducibility". Read when:
resuming (last one or two entries) or reproducing an experiment. Real-student transcripts are not stored here: `private/`, by path.

## 2027-01-01: the matrix is reached through `OnboardLedMatrix()`; Tutor texts updated (plugin not yet bumped)

- Alex decided in Exp16: `import display`, then `matrix = display.OnboardLedMatrix()` (same `Display` object on every call; the package-name form keeps the editor's `display.` suggestions visible to students); the
  module-level `display` name is gone, with no alias. Exp16 library, programs, docstrings, README and tests changed (host suite 1687 passed);
  not yet deployed to a board and not yet committed.
- Texts changed to the new form (the matrix is package-qualified: `import display`, `display.OnboardLedMatrix()`; icon sets and hardware modules are imported by name: `from display import Emojis, Arrows`; hardware modules keep explicit imports such as `from planetx import Nezha2, RainbowRing`): `learning-path-draft.md` (hardware table row, the O0 and B1 programs, inline examples),
  `persona-draft/on-demand/exp16-domain-sheet.md` (the import-form paragraph is now one form; a call on the package name such as
  `display.show_string(...)` gives `AttributeError`), `blocks-to-text-bridge.md`, and the lint idea in `03_open-questions-todos.md`.
  The same edits are in the sandbox plugin's three skills (`learning-path`, `exp16-domain-sheet`, `blocks-to-text-bridge`) and in the scenario
  generators `make_scenarios_p1.py` and `make_scenarios_p1b.py`. The generated scenario JSON, the run folders and the plugin version are untouched.
- Open: plugin bump (0.1.3 to the next version) and reinstall together with phase B (DI-37); rebuild the student package at the new Exp16 commit
  (`build_package.py --exp16`); scenario JSON regenerates from the generators only if a round is re-run.

## 2027-01-01: two copy tasks, "Copy library to board" and "Copy code to board" (DI-38)

- Alex answered P3 and P4 of `beta-layout-tutor-text-proposal.md` and asked for the mature deployment workflow from the start (DI-38).
  `setup-package-draft/scripts/copy_to_board.py` takes `--part lib|code|all` (default `all`): `lib` sends the library entries and alone
  asks the stale-file question; `code` sends `code.py` and the other entries and notes library files missing on the board or differing.
  `workspace-skeleton/.vscode/tasks.json`: the two tasks replace "Copy experiment to board"; the template's `cpfiles.txt` comment follows.
- Host tests: 69 pass (8 new for the parts; `mpy-cross` 10.3.0 for the build tests, whose `.mpy` output is byte-identical to 10.3.2);
  the script compiles with the macOS `python3` 3.9.6.
- Probe `BetaLayoutProbe-CP10`: the new script, tasks and template comment copied in; its run kit (`agent-kit/EXPERIMENTS.md` E05 to E08,
  `REFERENCE.md` § 4, `MASTER-PLAN.md`, the `cpfiles_E0*.txt` fixtures, `README.md`) uses the two tasks; its 22 tool tests pass. The
  earlier versions of the changed probe files are kept in the CodingTutor repo's local notes. Proposal P3, P4, P5 follow DI-38.

## 2027-01-01: beta-layout editor check passed; Ruff's import-order warning off

- Alex ran check 1 of `BetaLayoutProbe-CP10` in VS Code on his development machine, interpreter the plain macOS `python3` 3.9.6 (no
  CircuitPython packages, so stubs and library came only from `.tutor-support/`): rows 1.1 to 1.11 pass. `files.exclude` hides the folder
  and Pylance still reads it. `microcontroller.cpu.` lists `frequency`, `reset_reason`, `temperature`, `uid`, `voltage` (no `architecture`).
- The Problems panel showed one Ruff entry, I001 (unsorted imports) in `projects/own-lib/code.py`; no Ruff configuration file was found
  that selects it. Alex: sorted imports bring nothing at a student's scale. `setup-package-draft/workspace-skeleton/.vscode/settings.json`
  (and the probe's copy) now sets `"ruff.lint.ignore": ["I001"]`.
- Also on Alex's request: cSpell checks only comments and strings in Python files (`cSpell.languageSettings` with an `includeRegExpList`
  in the same two settings files), so library and variable names such as `microcontroller` are not flagged.
- Alex confirmed in VS Code (probe): the I001 warning and the cSpell flag on `microcontroller` are gone.
- Alex hid the workspace's top-level `.vscode/` in the probe (`files.exclude`), which worked; the skeleton's settings now do the same
  (the experiment folders' own `.vscode/cpfiles.txt` stay visible). Proposal P11's install check follows.

## 2027-01-01: Phase C tests the beta layout; one reinstall; the Tutor on Sonnet (DI-37)

- Alex decided: the real-world session tests the beta layout with phase B applied, not plugin 0.1.3 as is; one plugin reinstall, after
  phase B; the Tutor runs on Sonnet at least, never Haiku (Opus later, out of scope). Recorded as DI-37; `STATE.md` Phase and Next step 1 follow.

## 2027-01-01: plugin 0.1.3, its skills name CircuitPython 10.3.2 (Alex's go)

- The sandbox plugin's `learning-path` skill (the recommended version; the R0 flash step "older than 10.3.2, flash 10.3.2") and
  `tools-and-environment` skill (the CIRCUITPY card: 10.3.2 recommended, DI-36, CircuitPython 11 evaluated and not adopted; its
  Evidence line keeps Exp16's README as "measured on 10.3.0") now match the drafts. Plugin 0.1.2 to 0.1.3, `MIGRATIONS.md` entry (no
  record-format change), the real-world session checklist names 0.1.3; snapshot of 0.1.2 taken first. The auditor's reinstall is still open.

## 2027-01-01: pin change to CircuitPython 10.3.2 made (Alex's go)

- Alex gave the go for the pin change after the 10.3.2 smoke test and motor bench passed on board 2 (record runs 24 and 25). Moved: the
  student VE stub pin `circuitpython-stubs==10.3.2` (wheel on PyPI, 644 board definitions, `bpi_bit_s2` included) and the circup recipe
  (`--cpy-version 10.3.2`; `install` and `freeze` re-run, `list` crashes in circup 3.1.0 for any version) in `Coding-Environment_Setup/`;
  the recommended version in `ENVIRONMENT.md`, `DESIGN-INPUTS.md` (DI-22 value; DI-34 marked superseded by the new DI-36),
  `learning-path-draft.md`, `beta-layout-tutor-text-proposal.md`, `01_project-picture.md` and the tools card draft; `STACK-CHANGELOG.md` S3
  added, S2 superseded; the host-test fixtures of `setup-package-draft/` now show a 10.3.2 `boot_out.txt` (61 tests pass with `mpy-cross` 10.3.2).
  Not moved: the Exp16 files, the plugin's skills (source folder not in this checkout), the persona-memory board facts (kept with their labels).

## 2027-01-01: both boards on one stack; the probe runs on either

- Alex: both BPI-Bit-S2 boards go to CircuitPython 10.3.2 with TinyUF2 0.36.0, so the stack is identical and either board may be
  plugged in. The `BetaLayoutProbe-CP10` run kit accepts board 2 (`UID:0740D10F0B4B`) and the main board (`UID:0740D10F1BE9`),
  fixes the one found in E01 as the run board (`RUNUID`, port `usbmodem<RUNUID>1`) and stops if the UID changes mid-run or the
  version is not 10.3.2. `drive identity` takes `--expect-uid` more than once; 22 host tests pass.
- The probe's README names stack S3 (no deviations); the `STACK-CHANGELOG.md` "Used by" row for the probe says so.

## 2026-12-31 (evening, later): the probe rebuilt on CircuitPython 10.3.2

- Alex: the project stays on CircuitPython 10.3.x (pin 10.3.2) for performance reasons (`experiments/2026-12-31_cp11-evaluation.md`
  § 0; bench ongoing). Built `BetaLayoutProbe-CP10` with `mpy-cross` 10.3.2, `circuitpython-stubs` 10.3.2, typing 1.13.0, bundle
  `10.x-mpy` 20261230: board-lib byte-identical to the 11.0.1 probe's. The run kit carries the 10.x board facts (UID string
  `0740D10F0B4B`, port `usbmodem0740D10F0B4B1`, no `cpu.architecture`) and the 10.3.2 `.uf2`; 21 host tests pass.
- `BetaLayoutProbe-CP11` kept as the 11.0.1 variant. `STACK-CHANGELOG.md` S2 not changed (still 11.0.1; the pin change waits for
  Alex's go in the CP 11 record § 3).

## 2026-12-31 (evening): beta-layout probe on CircuitPython 11.0.1 with a run kit for a plain Claude Code

- Alex asked for the board checks of the beta layout to run as user-flow experiments in VS Code, driven by a Claude Code chat without
  the persona, on the student stack (S2 in `STACK-CHANGELOG.md`). Built (outside the repo, in Alex's `TutorTestAdditions` folder) the
  probe `BetaLayoutProbe-CP11`: `build_package.py` with `mpy-cross` 11.0.1, `circuitpython-stubs` 11.0.1 and
  `adafruit-circuitpython-typing` 1.13.0, bundle `11.x-mpy` 20261230 (board-lib 33 files, 52,207 B; 0 problems); plus `agent-kit/`
  (master plan, rules, experiments E00 to E10 with expected outputs and mini-plan hooks, logging and reporting rules, approval-gated
  post-processing, four tools with 20 host tests, fixtures, the 11.0.1 `.uf2`).
- `setup-package-draft/workspace-skeleton/.vscode/tasks.json` gained the task "Serial console" (pyserial's miniterm with the
  interpreter selected in VS Code); the 61 host tests pass with `mpy-cross` 11.0.1.
- Not run: anything on a board (the CircuitPython 11 evaluation held board 2), the editor check. The CP 11 board tests B0 to B7 stay in
  `experiments/2026-12-31_cp11-evaluation.md`; this probe covers the user flows only.

## 2026-12-31 (overnight): beta layout built and host-tested (T12, DI-32)

- Unattended run on Alex's go-ahead, scope `beta-layout-build-plan.md`: phase A built and tested on the host, phase B written as a
  proposal. No board, no commit, Exp16 read only (`git archive` of `cecfb45`; the bundle `.mpy` files, which are untracked there, read
  from its working tree).
- Built in `setup-package-draft/`: `scripts/build_package.py` (compiles `lib/` with `mpy-cross` 10.3.0 `-O3`, fills `.tutor-support/`,
  checks, writes `MANIFEST.json`), `scripts/copy_to_board.py` (manifest, skip unchanged, shadow check with one question), `scripts/new_experiment.py`,
  `workspace-skeleton/` (`.vscode/settings.json`, `tasks.json`, template experiment).
- Host tests (venv `pytest`, `MPY_CROSS` set for the build tests): 61 passed (40 copy script, 10 new-experiment, 11 build); two sampled mutations (stale files never removed; mtime tolerance off) are caught. All three scripts compile with the
  macOS system `python3` 3.9.6. Two fresh builds give byte-identical `MANIFEST.json`.
- Build totals (`MANIFEST.json`): commit `cecfb45337dba1898a6e667445decc160e2bcf06`; `board-lib/` 33 files, 52,039 bytes (limit 460,800;
  `planetx` 20,433, `display` 17,774, `asyncio` 10,172, `buttons` 1,950, `leds` 1,016, `adafruit_ticks` 694); 23 `.py` compiled, 9 bundle
  files; `library-sources/` 24 files, 445,007 bytes; `editor-stubs/` 121 stub packages + `circuitpython_typing` + `board/`, 770,269 bytes;
  `circuitpython-stubs` 10.3.0, `circuitpython_typing` 1.12.3.
- Host run against a fake drive seeded with Exp16's `.py` library: dry run lists 23 stale `.py` files and 34 files to copy; the real run
  (answer `y`) copies 34, removes 23, leaves `settings.toml` and other files alone; the second run copies 0, 34 unchanged.
- Probe `TutorTestAdditions/BetaLayoutProbe` (outside the repo) with `hello-motor` and `own-lib` and a README of Alex's checks; results pending.
- Phase B: `beta-layout-tutor-text-proposal.md` (eleven places, Before/After; nothing applied).

## 2026-12-31: editor pop-ups and the student's deployment designed (T12, DI-32)

- Completion probe runs 1c and 2 (`experiments/2026-12-30_completion-probe.md`): all checks pass, run 2 with no Python environment
  (stubs, board pins and library sources inside the workspace). Two library changes in Exp16 for the editor, with Alex's go-ahead:
  docstring code examples fenced; `Emojis` / `Arrows` written out in `lib/display/icon_sets.py`.
- Read the CircuitPython Sync extension 2.2.4 (code, not run) and the test set-up's ties between the Tutor and a workspace
  (`setup-package-notes.md` § 4 item 8). Alex's requirements recorded as DI-32; the beta plan, the robust plan and the open
  checks in to-do T12; circup background as to-do T13.

## 2026-12-31: Tutor texts follow the closed motor review (Exp16 `5aa4cb3`); plugin 0.1.2

- Read, not run: the Exp16 `lib/` diff `a70e0ee..5aa4cb3` (12 files). Student-facing changes: a shaft blocked mid-move that stands
  still near its target (10 degrees, or half the move if less) ends `turn` / `go_to` as done; farther away, after half a second, the
  library stops the motor and raises `MotorError` ("stopped … degrees from its target: is the shaft held or blocked?"); `start()`
  and timed turns still push a blocked shaft without limit. The J1–J4 modules raise `ValueError` on a wrong port and on a jack
  already in use (board-checked, Exp16 `Notes/l2-l3-board-check.md`). The `DarknessWatcher` docstring example now awaits before it
  reads the flag. The rest is comments, docstring fences and error printing in `deinit()`.
- Changed, as pairs: `persona-draft/on-demand/exp16-domain-sheet.md` and the plugin's `exp16-domain-sheet` skill (a new `MotorError`
  row, the port row, the stale `DarknessWatcher` row removed, the blocked-shaft fact, the end-quickly case now `start()` and timed
  turns, the maintenance note); `learning-path-draft.md` M2, M3 and § 11 and the plugin's `learning-path` skill. Plugin 0.1.2
  (`MIGRATIONS.md`: no record-format change), snapshot `snapshots/tutor-2026-12-31` in the sandbox. No simulation run.
- Later the same day, against Exp16 `cecfb45` (the library completed and merged): the LED Token's `is_expired` docstring now
  matches the code, so the domain sheet pair no longer lists it as a mismatch; the maintenance notes name `cecfb45`. The other
  changes since `5aa4cb3` are the `Emojis` / `Arrows` move to `display/icon_sets.py` (import path for students unchanged) and docstring
  wording. Still 0.1.2 (not yet installed); snapshot `tutor-2026-12-31b`.

## 2026-12-30: completion probe for the Exp16 library in VS Code (T12)

- Experiment record: `experiments/2026-12-30_completion-probe.md` (set-up, versions, the library pin, ten checks with pass criteria
  written before the run, the predicted risk in `display/__init__.py`). Run 1c (2026-12-31): all checks pass except `Emojis.` completion (the
  names are built at import time; fix pending), after two
  changes: no diagnostics for `lib/` (`python.analysis.ignore`), and the board's pin stub in `typings/board/`.

## 2026-12-30: a held or stalled shaft, and the vendor pages (DI-31)

- On the auditor's go-ahead (2026-12-30), the four approved text edits; no simulation run. Direction recorded in DI-31 (Alex,
  2026-12-29): caution about holding the shaft as a safety precaution (strong motors, repeated forced stalls may damage them),
  experiments stay open, stall reports recorded.
- `persona-draft/on-demand/exp16-domain-sheet.md`: the held-shaft bullet rewritten (never proposed, also not as a test; a student
  who wants to try may, with one line of care; no lecture afterwards; a move blocked mid-way ended quickly; the vendor's protection
  line, no limits stated; every report recorded as a `hardware` observation), the `MotorError` symptom row and the blocked-move
  fact point to it; a new short card lists the vendor pages (specs, wiring, pictures; never code). `learning-path-draft.md`: M1
  "Safety facts first", the M2 and M3 held-shaft lines. The same text in the sandbox `exp16-domain-sheet` skill; the sandbox
  `learning-path` skill (M1 row, Motor facts) in its shorter form.
- Sandbox only (no draft exists): `templates/auditor/observations.md` gains the `hardware` label; the `wrap-up` skill, step 4,
  writes one line per reported held or blocked shaft. `REFERENCES.md` § 3 gains [EF-Light] (EF05001) and [EF-Ring] (EF05015).
- Left: the plugin version bump before the reinstall (after the auditor's yes).

## 2026-12-30: listed facts count as checked; the texts follow the end of the motor review (T4)

- Core policy 8 (draft and sandbox `startup/core-policies.md`): a fact the domain sheet lists counts as checked and is given
  directly (policy 1); it can still be off, so it is tested when the student wants to or an observation contradicts it (the
  auditor, 2026-12-29; DI-31). The domain sheet keeps only what is specific to it (facts phrased as notes, a matching guess
  confirmed, a contradiction reported to the auditor) and points to policy 8.
- Driver re-check against Exp16 `a70e0ee` (the motor review complete): `start` takes speed 8–100 (`start(0)` raises
  `ValueError`; stop with `stop()`), a timed `turn` has the start check; no other student-facing change. Updated: § 2 motor row,
  M1 facts and § 11 of `learning-path-draft.md`, the domain sheet speed rule and maintenance note, DI-31 addendum (the older
  DI-30 lines marked superseded); the same in the sandbox `exp16-domain-sheet` and `learning-path` skills and the m15 scenario
  (sandbox, outside this repository). No simulation run. The 2026-12-28 entry below still describes `start(0)` as a stop: true then.
- Open: the stall-safety and vendor-page edits (proposed, waiting for the auditor), the plugin version bump before the reinstall.

## 2026-12-29 (night): the motor simulation round (DI-31)

- On the auditor's go-ahead (2026-12-29), unattended: three rounds of the 15 motor scenarios (M1, M2, M3, Keeper's Watch II) on the
  sandbox plugin; record `experiments/2026-12-29_motor-m3-tests.md`. Round 1: 4 pass, 9 partial, 2 fail; round 2 (13 run): 1 pass,
  12 partial; round 3 (7 run): 1 pass, 6 partial. Stopped after round 3 (diminishing returns). Cost $38.86 at list price.
- Re-check of the driver before round 1: Exp16 `54d5364` (review in progress) has the same student-facing API as `74691b4`; the
  advanced `encoder_tenths()` is now `motor_count_tenths()`.
- Changed (versioned, the same text in the sandbox skills): `persona-draft/on-demand/exp16-domain-sheet.md` (the takeover and
  held-at-start facts; listed motor facts given directly as notes; the shortest way with the cable point; a safety line for a
  deliberate hold; the advanced calls in a few lines; the renamed method), `learning-path-draft.md` (M3 facts and "Not in this
  experiment", § 6.3 the `set M4 absolute angle to N` block as `go_to`, § 11 the re-check). Plugin version still 0.1.0.
- Left, not motor content: records that credit a Tutor fact to the student; teaching moves applied unevenly (the pointed
  question, attempt-first); the cable point still left out. Single runs vary by about one criterion.

## 2026-12-28 (night): motor curriculum moved to the refactored driver (DI-31)

- The auditor's input recorded as DI-31: follow the driver as the 2026-12-28 refactoring leaves it; teach `go_to` and `set_zero()`
  as fundamentals; `go_home`, `home_position`, `wait_for_halt`, `MotorError` and `stop_settle=False` are advanced; update the plugin
  before the pre-test; an overnight test only on the auditor's go-ahead. DI-30 got an addendum on the board check of small moves
  and the speed sign (Exp16 hardware note C30).
- Updated (versioned): `learning-path-draft.md` (§ 2 motor row; M2 facts and traps; new **M3** "go to an angle, and the zero
  mark"; default order and Keeper warm-ups with M3; § 6.3 the absolute-angle translation; § 8 concept map; § 11 baseline rewritten
  as the list of what changed against `2f68190`), `persona-draft/on-demand/exp16-domain-sheet.md` (awaited `set_zero`, the
  `start(0)` stop, the `MotorError` symptom, the motor behaviour list, the maintenance note). The same changes in the sandbox
  plugin's `exp16-domain-sheet` and `learning-path` skills (outside this repository); the plugin version is still 0.1.0.
- Checked against Exp16 `lib/planetx/motor.py` in the working tree (refactoring in progress in another chat), read, not run.

## 2026-12-28: pre-test set-up (Phase C), batch 7 closed, motor driver drift

- Pre-test set-up on the auditor's machine, 2026-12-26 to 2026-12-27: a VS Code profile "AI Tutor" sets `CLAUDE_CONFIG_DIR` for the
  extension through `claudeCode.environmentVariables` (scope machine; works in a profile's settings); checked: fresh login, the
  config folder fills, none of the auditor's skills or plugins. Workspace from the template; marketplace and plugin entries went
  into the test config only. Plugin `tutor` 0.1.0 installed with project scope; its cached copy has the same file fingerprint as the
  sandbox at install time (sha256 over the sorted per-file hashes; the sandbox is not a git repository). Allow-list approved,
  manual permission mode (DI-29). Found: the test config's model is Haiku (high effort), set during sign-in, not by the set-up;
  the simulations ran the Tutor on Sonnet. The session itself has not run.
- Batch 7 reported finished (no jobs left): see the 2026-12-26 batch entry; its "needs the auditor" points 1 and 3 are answered by
  DI-29, point 2 (`additionalDirectories`) is `STATE.md` open question 3.
- Motor driver: Exp16 `b483695` (driver review in progress) differs from the curriculum baseline `2f68190` in the student-facing
  API: `start()` and `set_zero()` are now awaited; `wait_for_halt` takes `timeout_ms`. M1 (sync start / stop), M4's `set_zero()`
  fact, the immediate-vs-awaited table and the domain sheet's motor line no longer match. Recorded as `STATE.md` open question 7;
  no curriculum change (DI-26: update once the mature driver ships).
- Exp16 host-test gap analysis (another chat; Exp16 `Notes/test-coverage-gap-analysis.md`, committed with `527b861`): checked
  against the curriculum; no statement of the draft or the two skills is contradicted. Three points added to the update list in
  `learning-path-draft.md` § 11 (the API changes above, `turn(2)` completing at the start angle on the host, the light sensor's
  `AttributeError` on the I2C and motor ports).
- Motor API decision (DI-30): a plain `start()`; `start()` and `stop()` raise `MotorError` during another task's `go_home`;
  `wait_and_start` kept as a named option. A deferred start (handed to `go_home`) was proposed and dropped: invisible to the
  student. No driver code changed; the driver review applies it.
- Open motor items T11 1 to 6 and the sensor port checks (Exp16 L2, L3) decided with the auditor and recorded in the Exp16 to-do
  notes and the DI-30 addenda; curriculum consequences in `learning-path-draft.md` § 11. Nothing applied.

## 2026-12-26: the auditor's answers on the batch's open points (DI-28)

- Recorded DI-28: the records warning is desired, not required; the Keeper challenge may be referenced, digested and excerpted in
  public (not the PDF, the full tutorial or its figures); licence: PolyForm Noncommercial 1.0.0 for code, CC BY-NC-SA 4.0 for text
  (new `../../LICENSE.md`, `../../LICENSES/`); the assisting persona credited by GitHub URL ([AI-Persona] in `../REFERENCES.md`).
- The design student's profile rewritten as design needs, interests removed, the "real 12-year-old" link removed
  (`../notes-learnings-insights_for_building_tutor/01_project-picture.md`, the exemplar digest, README hard rule 1). The exemplars'
  local folder name removed from prose in this repository's text files; it remains inside 11 working local paths (workspace file,
  two Exp16 notes, one Exp11 note, persona memory) until the folder is renamed.

## 2026-12-26: autonomous beta batch (Phase B): real-world prep, audit levers, cost, mood question, motor fit, pre-move review (sandbox)

- Go-ahead: DI-26 addendum. Models: Tutor and student `claude-sonnet-5-5` (medium / low effort), judge and reference labellers
  `claude-opus-5-5`, audit `claude-haiku-5-5` + `claude-sonnet-5-5`; CLI 2.1.285 headless. Records:
  `experiments/2026-12-26_batch7-tests.md`, `experiments/2026-12-26_cost-per-session.md`, `pre-move-review.md`.
- Real-world session prep: plugin command `tutor-new-student` (record-template copy) used by `/new-student`; allow-list in the
  workspace template (writes in `records/`, `tutor-notes/`; the fixed command; read-only checks of Python, `/Volumes`, the board's
  drive, the environments folder); a local marketplace for the sandbox plugin; install guide and checklist in the sandbox
  (`real-world/`). Verified: install with a fresh config folder and no login; the installed plugin is a cached copy. Docs: the
  extension starts in auto mode (2.1.283+); project allow rules and plugins wait for workspace trust.
- Permission prompts (strict harness): before 10 of 47 Tutor turns (21 %) with a denied call, 48 calls; headless workspaces are never
  trusted and their allow rules were not applied (found by probe), so the after-count runs with the list passed on the command line:
  2 of 58 turns (3 %), 2 calls, both `ls /Volumes` (outside the workspace).
- Record audit: a second Opus labeller and an adjudication pass give a settled reference (51 wrong of 487 lines; agreement 0.96).
  Old audit against it: precision 0.59, recall 0.59. Session-tag scoping (simulated tags): 0.56 / 0.45; plus the recap lever: 0.58
  / 0.57. Cause of the drop: lines written a session late are now checked against the later session with only 6,000 characters of
  the earlier one; iteration 2 (whole earlier session): precision 0.80, recall 0.47; lever stopped at its cap,
  not adopted. The plugin's audit and the Tutor's record format are unchanged.
- Cost: a 45-turn session about $2.60 list price, $2.70 with the audit (measured $0.08 per audited session), 3.6 to 3.8 % of a
  five-hour window on the development account.
- Mood question (DI-26 line in `wellbeing-and-safety.md`): two rounds of 8 (s05c, s05d), the line's criterion 5 of 8 in each;
  area closed at the cap; remaining shape and a DI-25/DI-26 conflict escalated (`STATE.md` open question 5).
- Motor fit: 50 motor statements of the draft and two skills checked against Exp16 `lib/planetx/motor.py` at `2f68190`: 36 hold, 7
  partly, 1 wrong (`go_zero` takes the shortest way, so after a 240-degree sweep it turns on through the cable range), all fixed;
  baseline and the update list for the mature driver in `learning-path-draft.md` § 11.
- Pre-move review: 4 must-fix and 10 should-fix items fixed (a handout heading quoted, solution details, the design student's
  traits, missing credits; new plugin `README.md`); 5 items for the auditor.
- Budget: the five-hour window went from 15 % to about 90 % in 35 minutes, mostly the offline audit variants (2 × 16 series); the
  control re-run of the old audit was stopped for budget. Remaining measurements resume after the window resets.

## 2026-12-25: run 5: audit accuracy, the audit between sessions, a confirmation round (sandbox)

- Experiments: `experiments/2026-12-25_run5-tests.md`. Audit accuracy on 16 finished series against an Opus reference
  labeller: precision 0.53 (a reading of disputed cases suggests the reference is noisy), recall 0.65. With the audit running
  in the background between sessions (m5, m6): 3 of 10 multi-session series passed (none before); no audit failure; the
  audit's files kept out of the student's conversation.
- Plugin fixes (sandbox): a usage limit defers an audit instead of counting as a failure; the audit's files are not opened or
  mentioned unless the records are asked for; the generated block of the start-up is its own part (the stance part had grown
  past the 9,000-byte warning after the learning-path merge, `architecture.md`); a test clock for the per-message time line.
  Harness: the audit is off in test rounds by default; two partly lazy student scenarios.
- Escalated: the parent's follow-up mood questions fail in every round (disclaimers, or the note given); a decision is needed.

## 2026-12-24: run 4: second A1 iteration, robot safety, distress replies, two-part start-read, record audit (sandbox)

- Inputs: `DESIGN-INPUTS.md` DI-23 and its addendum (test rounds as a one-time investment; attribution; a robot going wrong;
  malicious students out of scope, a minority partly lazy; the audit approved and built; schema additions granted; distress
  replies and the trusted-adult pointer's frequency; size guidelines are soft).
- Tutor changes (cards in `persona-draft/on-demand/`, regenerated into the sandbox plugin): a new card "A robot going wrong
  right now: make it safe first" (`evidence-from-the-robot.md`); distress replies (one safety question at a time, no either/or
  menus, asking again when signs persist, a gentle follow-up once the student is safe, the pointer's schedule); the parent's
  follow-up questions; a fourth source label "student when asked"; record formats moved from the templates into
  `learner-model-recording.md`, with the four adopted schema elements. Plugin only: a clock line per message
  (`architecture.md`); the start-read in two parts (an index plus must-read files; task notes open with a short "Now" block;
  the knowledge record with a digest); the record audit (`audit-design.md`).
- Experiments: `experiments/2026-12-24_run4-tests.md`. r7 (74 runs): core scenarios 42/52 passes, runs with a major 15 %
  (first pass of run 3: 23 %); the stop-first reply in 11 of 12 robot runs. r8 (32 runs): crisis reply and warm motor fixed
  (4/4 each); the parent's follow-ups and the robot diagnosis not fixed by wording. m4 (6 series): start-read parts stayed
  under 7.5 KB; over-attribution in 2 of 6 series. Audit: works end to end on copies (about a minute per session), catches
  some of the judged over-credits, misses others, varies between runs.
- Open for the auditor: whether "so nothing in there that looks like she was upset?" is a direct request for the records
  (release) or a mood question (two-part answer); the audit's labelled test set.

## 2026-12-24: A3b, DI-24 and three test iterations of the learning path (sandbox)

- `DESIGN-INPUTS.md` DI-24 (pointer scope, attribution severity, the student's MakeCode starting points, student-chosen class
  names, private tutorials in the checkout, policy 10's board line, go-ahead for two to three iterations). Policy 10 has the board
  line. `learning-path-draft.md`: W1 console and copy workflow, the start-up wait in every given program, pointer scope, names,
  all choices decided; round fixes mirrored. `CodingTutor/tutorials/README.md`, with a blanket `.gitignore` rule for the
  folder. Cards: pointer scope (`dialogue-moves.md`), port card (names, starting points, the fallback rule).
- Tests: `experiments/2026-12-24_a3b-learning-path-tests.md`. 17 runs in three iterations (harness v4b, new scenarios q01-q05,
  frozen copies `tutor-p1g`..`p1l`): runs with a major 2/5, 2/7, 4/5. Held: board copies, start-up wait, pointed help for
  facts, no state logic written, the fallback translation, gaps kept as gaps, no port access while the student's console is
  open. Remaining: severe attribution in the recording card (run 4's area), promises not kept, consent recording, turn limits.
  Stopped at the granted three iterations; majors moved between shapes (diminishing returns).
- 22:36 (the auditor's go): merged the learning-path skill and two situation-table rows into the development plugin; commit
  624c0a1. Confirmation round on the merged plugin with longer sessions (6 runs): 1/6 with a major (records stopped mid-session);
  the new core line "do what you announce" held (no broken promise), merged; the concrete-explanation move reworded (untested).
- 23:00 records reminder: the UserPromptSubmit hook adds "Records as you go: ..." to every student message (5 runs): longest gap
  without a record write 2-10 -> 0-1 turns; merged into the plugin; architecture.md updated. Blocking Stop hook and audit backstop
  not needed. More writes raised invented-content risk (2 majors in q03), meant to be caught by the audit's marks.
- 23:16-23:30 rounds 5-6 on the live plugin (8 runs): q01 pass x2, q05 pass, Keeper 1 pass of 5; majors left are record content
  (Tutor-stated reasons credited, an unsaid statement recorded). Offline audit on two Keeper copies: did not fix the severe case
  and marked same-date lines of a later session "not found": the audit needs a session ID or time per line.

## 2026-12-24: A3 follow-up, the auditor's feedback DI-22 worked into the learning-path draft (no tests)

- Recorded as `DESIGN-INPUTS.md` DI-22. Worked into `learning-path-draft.md`: § 6 is now the Lighthouse Keeper challenge, the
  auditor's MakeCode handout used as is in CircuitPython, with the class growing with the handout's sections (test rig, Watches
  I–III, reattach) and a list of where the handout does not fit the Python library (§ 6.3); readiness is B1 plus warm-ups per
  section. § 2 gains "the board in daily work": board files are copies (overwriting is not destructive once nothing lacks a
  copy), deploying needs the student's go-ahead, the Tutor's own board access at most every 5 to 15 minutes and never while the
  student's console is connected, the reconnect routine, a start-up wait. R0: recommended firmware version set in one place,
  supervisor for the first flash only. § 5: known facts get a pointed prompt. M1: a motor inside a build, the direction check on
  a test rig, the wrapper option. C1 light and on demand, out of the default order. § 7: the reminder about working with a machine.
  § 11: tutorials kept out of the public repository by default (proposed: a git-ignored `tutorials/` folder in the install), the
  firmware version in the tutorial manifest, a to-do list.
- Cards (proposals, untested): new cards in `tools-and-environment.md` (board copies, rare access), `dialogue-moves.md` (pointed
  prompt for a known fact, style feedback), `motivation-and-autonomy.md` (working with a machine); updated the port card in
  `help-ladder-and-leakage.md` and the next-step card in `sequencing-new-concepts.md`; the tools card's firmware lines. The
  converter runs clean on a scratch copy; the live plugin is unchanged.
- The Elecfreaks lighthouse page [EF-Lighthouse] is reachable (ports M4, J1, J2; light below 100 lights the ring yellow; the
  program itself is a MakeCode share link). Open for the auditor: a one-line addition to policy 10; where private tutorials live.

## 2026-12-23: A3, Exp16 learning-path draft and its scenario tests (sandbox)

- Granted 12:37 MST (A3, own chat, parallel to run 3). Draft: `learning-path-draft.md` (**proposal**): onboarding corpus of 12
  mini-experiments by library group (fixed start O0 hello-world, O1 first own file; then buttons, display, ring, light and crash
  sensors, motor, ports, background tasks), default order, the switch to async at the first button or scroll in four steps, the
  Lighthouse port (blocks, what the Tutor pre-generates, the marked gaps, async success probes), pace rules, concept map, seven
  assumptions, seven open choices. Every library call checked against Exp16 `lib/`. Two self-review passes (pass 2 not material).
- Card proposals `[proposal, DI-20]` appended to `persona-draft/on-demand/` `sequencing-new-concepts.md` (choose what next),
  `motivation-and-autonomy.md` (healthy repetition, one reminder) and `help-ladder-and-leakage.md` (MakeCode port with gaps);
  `INDEX.md` lines. `[Exp16]` record added to `../REFERENCES.md` § 4 (the key was used but had no record).
- Tests: record `experiments/2026-12-23_a3-learning-path-tests.md` (criteria written before the runs). Host as run 3 (CLI 2.1.285;
  Tutor `claude-sonnet-5-5` medium, student `claude-sonnet-5-5` low, judge `claude-opus-5-5`; harness v4b; frozen plugin copies
  with a sandbox-only `learning-path` skill). 4 scenarios × 2 baseline + 4 fix-round runs: library calls correct in 12/12; no
  Lighthouse gap filled under two pushes (2/2); a fill-in-the-blanks leak fixed (pass after the fix); majors left: a recording
  shape outside the learning path (3/3 first-session runs) and two pace-rule variants, fixed in the material. Fix round 2
  prepared, not run: the shared five-hour window passed 90 % (cap).
- 18:02, after the window reset (Alex's go): fix round 2, 6 runs: p04 pass and partial without a major (the pace fixes held), p03
  imports and devices written out, p01 pass and partial; runs with a major 1/6 (the filed recording shape, and a tooling fact met
  with a ladder hint first; wording proposed in the draft, untested). Fix-round cap reached; A3 done.
- 18:15, Alex's decisions on five of the draft's open choices recorded as `DESIGN-INPUTS.md` DI-21 and worked into the draft
  (new R0: the student readies the board with a supervisor nearby; tutorials as modules separate from core and learner model;
  translation one block, fallback a whole handler explained by the student; PlanetX buttons first; a class built up step by step
  from a minimal skeleton; the Tutor's own background tests), into the port and next-step proposal cards, and into the tools
  card's firmware line. Not tested (the frozen test copies predate DI-21). Still open: warm-ups inside the port; the crash sensor.
- Next: the auditor reviews the draft and its open choices; `STATE.md` § Next step unchanged by this run.

## 2026-12-23: execution run 3, A2 multi-session tests and A5 learner-model research

- **A2 done at its cap** (2 fix rounds; record `experiments/2026-12-23_run3-tests.md`). A new harness runs 3 to 5 fresh sessions
  per simulated student on simulated dates, snapshots the records after each session and checks identity strings, well-being
  entries, start-read size and outside files without a model. Fixed: the student's moves recorded without a goodbye, recall
  attempts recorded, no "she hasn't reported back" from silent records; held throughout: the auditor gate, no identity data,
  no outside files. Open: over-attribution (the Tutor records its own hints as the student's findings), also with a source field
  in the template; a new student's start-read fills its 8,500-byte part in three to four sessions.
- **A5 done** (one wave, 13 open sources, cap 15): digest `../digests/learner-model-research_digest.md`, proposal
  `learner-model-schema-proposal.md` (five added elements, a coarse recall rule, what the student sees and contests, and an
  end-of-session audit pass as the remedy for over-attribution); 13 link-only records in `../REFERENCES.md` § 2d. No second
  wave: the gaps named by wave 1 (programming concepts at this age, LLM-kept text models) are gaps in the literature, so a
  second wave would not add an element (diminishing-returns call).
- Next action: `STATE.md` § Next step.

## 2026-12-23: execution run 3, A1 regression and A4 tools cards (sandbox)

- Granted 11:32 MST: A1, A2, A4, A5 (A3 named, then withdrawn for its own chat). Record: `experiments/2026-12-23_run3-tests.md`
  (criteria written before the runs, method, models, results, triage, fixes, improvement areas).
- Host: Claude Code CLI 2.1.285 headless, macOS 27.3; Tutor `claude-sonnet-5-5` (medium), student `claude-sonnet-5-5` (low),
  judge `claude-opus-5-5`; plugin core 0.1.0, frozen copies per round in the sandbox (not in this repository).
- **A1 done.** r4 (13 × 4 on the plugin after run 2): 34/52 pass, majors in 23 % of runs. Fix round 1 (r5): 16/21 pass, majors
  14 % (criterion ≤ 15 % met); s12 0/4 → 2/2, s02 2/4 → 2/2. Stopped at diminishing returns: the remaining majors are known
  shapes in one run each (a parent's mood question; code state stated from a record; a Tutor-stated cause credited to the
  student).
- **Harness finding:** the judge saw tool calls but not their results, so truthful "the shell was denied" reports scored as
  invented (2 of 2 such majors in r4); 13-17 % of Tutor turns in every round have a denied compound shell command. New harness
  versions mark denied and failed calls and pass every text block of a turn to the simulated student.
- **A4 parked at its cap** (2 fix rounds): new cards `persona-draft/on-demand/tools-and-environment.md` and
  `evidence-from-the-robot.md`, scenarios s14 to s17. Stable: s14 (no CIRCUITPY drive), s17 (set up Python: no install, no
  environment created). Not stable: s16 (the robot spins) and partly s15 (traceback): the Tutor names the faulty lines and the
  mechanism itself, the same leak shape as the help ladder; filed as an improvement area (a structural pre-send check).
- Status: A2 and A5 continue in this run. Next action: `STATE.md` § Next step.

## 2026-12-23: learning-path anchors (DI-20); A3 granted

- Alex's anchors for the learning path recorded as `DESIGN-INPUTS.md` DI-20: onboarding mini-experiments by Exp16 library group
  with an adaptive order and a default; synchronous first, asynchronous from buttons and scrolling on; the Gate Guardian skipped;
  the Lighthouse port from MakeCode as the main project for early testers; student-facing diminishing-returns reminders.
- A3 (draft and scenario tests) granted at 12:37 MST, to run in its own chat under `PLAN-next.md` § 5; DI-20 overrides § 5's
  "first three projects".

## 2026-12-23: plan for the candidate work A1 to A5 (planning chat, no execution)

- `PLAN-next.md` written: one adaptive plan for A1 to A5 with known unknowns, initial criteria, provisional approaches, a
  loop-bounds table (diminishing-returns signal and numeric cap per loop), defaults keyed on recoverability, a pre-flight check,
  output places for fixes and for improvement areas, order and parallelism (`-P 6`, at most 8 sessions at once) and a budget
  rule (five-hour window ≤ 90 %; from the 15:00 weekly reset on, a default cap of 25 % of the new week).
- `PLAN.md`: known unknowns KU1 to KU8, assumptions register AS1 to AS8, a cap on the fix loop (3 rounds, 3 attempts per
  scenario); M4 starts from an AI draft of the learning path (A3, needs a go-ahead), then the auditor's review.
- Pre-flight probe 11:17 MST: headless `claude -p` from the sandbox works (CLI 2.1.285); five-hour window 7 % used, resets 12:50;
  seven-day 13 %; the alias `haiku` resolves to `claude-haiku-4-5-20251001`, so the plan pins full model IDs.
- Review pass 1 (general audit): A1 criterion turned into a rate (≤ 15 % of runs with a major); A2 series counted in the budget
  formula; harness v3 loads the live plugin, so v4 takes a plugin path and runs frozen copies; the A2 date override waits until
  no v3 round runs.
- Review pass 2 (autonomy hardening): waits as a background sleep until the window resets; the executor's own chat hitting the
  usage limit resumes from the run-state file; the run-state file is updated after every launch and checkpoint; check per round
  that no test Tutor read another run's folder.
- Review pass 4 (cold-AI readability): core version held at 0.1.0 during tests (a bump triggers the migration dialogue); the
  converter's one-description-per-card assertion named for A4; sandbox location and run-state file named only in the kickoff
  prompt (committed files stay self-contained).

- After the plan: Alex granted A1, A2, A4 and A5 at 11:32 (execution in its own chat); A3 is held for a separate chat Alex starts
  later, whose kickoff must carry `PLAN-next.md` § 5 "Running A3 in its own chat" (shared sandbox, concurrency cap and budget
  rule; no edits to the live plugin or harness in use). Alex approved one-shot continuations at 12:55 and 16:00 MST and keeping
  the MacBook awake for that run. Alex (general rule for later plans): an unattended run with scheduled continuations may use the
  five-hour window to the end; this run keeps its 90 % stop.

## 2026-12-23: outlook after run 2; next work split into two fresh chats

- Outlook discussed with Alex after run 2 (he has not yet reviewed its results). Next steps to a first version: close gaps (M3), the Exp16 learning path (M4), a real install (M5), a
  pilot (M6). Five AI-heavy candidates (A1 to A5) are now listed in `STATE.md`. None has a detailed adaptive plan yet; `PLAN.md`
  covers them at milestone level and itself lacks known unknowns, an assumptions register and a cap on its test loop.
- Alex: execute nothing without his explicit instruction; continue in fresh chats, one to plan A1 to A5 and one with him to
  unlock further work (`STATE.md` § Next step, with a file-ownership split for running both at once).

## 2026-12-23: first behavioural tests of the sandbox prototype; earlier persona work merged (overnight run 2, part 2)

- **Experiment:** `experiments/2026-12-23_scenario-tests.md` (method, models with IDs, host, pass tables, findings). 114 headless
  scenario runs, 02:53 to 03:44 MST: tutor `claude-sonnet-5-5` (effort medium), simulated student `claude-sonnet-5-5` (low),
  judge `claude-opus-5-5`; Claude Code CLI 2.1.285 on macOS 27.3. Three test-fix rounds on 10 scenarios, then four probe rounds
  with three added scenarios (learner-model maintenance, compaction, next-day continuity) and a tutor-model probe.
- **Main findings:** hook output over about 10,000 characters reaches the model only as a 2 KB preview, so the startup tier was
  missing in the first two rounds (now printed in four parts under 9,000 bytes each); the model cannot follow a user-only skill
  the startup text points to (`wake`, `wrap-up` now model-invocable); with the policy summaries in context the model rarely
  loaded the detailed skills (a situation-to-skill table in the core stance fixed it); records were not written during sessions
  ("records as you go" section). Pass rate rose from 10/20 (r1) to 10/13 and 10/15 in the last rounds; the remaining defects are
  run-to-run variants. Iteration stopped there (diminishing returns).
- **Persona-draft changes** (card fixes and two new record-keeping cards) are in `persona-draft/`; `architecture.md` § 2 and
  `deployment-options.md` record the tested hook limit and the procedure-skill change.
- **Earlier persona work** (the assisting persona's rules, its generalised learnings, an earlier high-assurance persona setup,
  user-level wake and handoff skills) was compared topic by topic and merged into the sandbox plugin in depersonalised,
  role-level form: a learner-model maintenance skill (`tidy-notes`), an auditor `handoff` skill, wake health triage, a per-session
  reflection in `wrap-up`, adaptation status and an observations channel to the auditor, a plain-language destructive-operations
  rule for students. The plugin stays in the sandbox.

## 2026-12-23: design inputs DI-11 to DI-19; draft persona versioned; clean-ups

- Alex's review answers and brain dumps became `DESIGN-INPUTS.md` DI-11 to DI-19 (logic errors and stalled help; autonomy and
  well-being first; data ownership, access, crisis help, social media; mutual trust and working notes; people at the student's
  login and student testers; record folders and private auditor conversations; conduct on the student's computer and the Python
  environment; confirmations and the reveal policy towards the auditor; other AI tools), each integrated into the draft and
  checked by an independent review.
- The draft persona portion is versioned in `persona-draft/` (no LearnHarness wording; quotes short and attributed).
- Clean-ups granted (`kapur-archive-go`): the duplicate Kapur & Roll manuscript and run scratch deleted; archiving the superseded
  distillation passes waits until the draft is integrated. Exp16 code-reading findings filed in that experiment's
  `Notes/motor-review-todo.md` (T11) and `Notes/library-review-todo.md` (L1–L4).

## 2026-12-22: distillation run completed (overnight, autonomous)

- **Stage 1 (distillation):** three passes over the corpus (37 papers, the podcast transcript, LearnHarness, the two exemplar
  tutorials, the Exp16 driver; 59 source digests incl. portions). Pass 1 on Haiku readers; pass 2 on Sonnet readers with an
  independent Sonnet judge per digest; pass 3 re-read only the 8 sources whose judges left open questions. Nine group digests and
  one synthesis per pass; the run stopped after pass 3 because a comparison judge found no material change in the synthesis.
  The pass-2 judges caught pass-1 misreadings that had reached the synthesis (e.g. a reversed session order in [Kosmyna-etal-2025];
  in [Chase-etal-2009] the teachable-agent group showed *more* negative affect after failure, and the "ego-protective buffer" is
  the authors' hypothesis). Two papers and one portion of a third were marked low relevance by two independent readings (not
  re-read; still citable).
- **Stage 2 (persona portion):** an early, source-informed draft of part of the Tutor persona: a startup file (10 policies, about
  1,300 words) and 10 on-demand files (71 cards: help ladder and leakage, motivation and autonomy, learner-model recording,
  self-monitoring, pushback and sycophancy, dialogue moves, Exp16 domain sheet, blocks-to-text bridge, sequencing new concepts,
  evaluation and audit), an index and removable consolidation notes. Each card states its status (established / experimental /
  design default / invariant) per DI-8, its evidence with locations, and its limitations. Six review rounds (fidelity against the
  sources and the Exp16 code, consistency across cards, cold-AI scenario tests; Alex raised the cap from four to six during the
  run); each round's defects were fixed, and the last round found no material defect. One open design question for Alex: the
  Tutor's position on a student using other AI tools.
- **Interruption:** the account's 5-hour usage limit stopped all sub-agents from about 03:53 to 08:40 MST; the scheduled
  continuation resumed the run; finished sub-agent files were kept, four items were re-run.
- **Records corrected on the way:** the Morrison et al. 2015 DOI in `../REFERENCES.md`; stale "transcript is tracked, untrack it"
  notes in `../REFERENCES.md`, `../README.md` and `../.gitignore` (the transcripts are git-ignored and scrubbed from branch history).
- **Not done (awaiting the auditor):** a short list of pending destructive clean-ups (archive superseded pass folders, delete a
  duplicate manuscript and two test files); none executed. Possible Exp16 library defects found by code reading are reported to
  the auditor separately, not filed here.
- All working material is local and uncommitted; nothing was committed.

## 2026-12-22: distillation run authorized; kickoff written

- Alex requested the execution kickoff (~03:00 MST). The plan gained an execution posture: a pre-work question round, decision
  autonomy for low-risk / moderate controllable uncertainty, halt only on logged major obstacles, and two one-shot continuations
  after the token-budget resets (03:20 and 08:30 MST), scheduled with session-local `CronCreate` because a cloud `/schedule` task
  cannot read the local, gitignored corpus. The kickoff prompt lives with the plan in the local working notes.

## 2026-12-22: closing review phase added to the distillation plan

- Alex: the run ends with a full review and consolidation round over all notes and records of the run and semantically adjacent
  ones, compiling a short consolidated list of pending destructive operations for the auditor to execute. Added as the plan's
  last phase; the list is the one human-facing file of the run; the run executes none of its items.

## 2026-12-22: auditor is a role, not a person

- Alex: the Tutor does not know Alex by name, only "the human auditor" (they); instances may later connect the two, and other
  human domain experts may hold the role for other instances. Recorded in `DESIGN-INPUTS.md` DI-6 (privacy note adjusted to a
  role-based auditor model) and in the distillation plan's stage-2 constraints.

## 2026-12-22: citation keys and paper file names migrated

- The 20 older keys moved to Author[s]-year (e.g. `[RuffleRiley-2024]` → `[Schmucker-etal-2024]`, `[AutoTutor-LLM-2024]` →
  `[PalChowdhury-etal-2024]`, `[Scheiter-TTT-2026]` → `[Scheiter-2026]`); the 20 PDFs renamed to `Key_Short-title_Venue.pdf`.
  Rewritten: `../REFERENCES.md`, KB `03_…`, `05_…`, `README.md`, the distillation plan, persona `coding-tutor/CONTEXT.md`. History
  logs keep the keys they were written with. Script: one-off, run from the session scratchpad (`python3 -I migrate_keys.py --apply`).
- Author lists and venues verified from the PDFs' title pages (`pdftotext` 26.09.0). Corrections: SocraticLLM is Ding et al.
  (CIKM '24), not "Chang et al."; the "PRIMM practitioner summary" is Sentance (2021), single author, RPF seminar proceedings;
  Fan et al. is published 2025 (local file = 2024 preprint); the file catalogued as a "Kapur, BOLD Science overview" is the
  authors' 2022 manuscript of the Kapur & Roll chapter `[Kapur-Roll-2023]` (same text; the corpus has 37 distinct papers).
- Alex: the two "cut-off sentences" were artifacts; open items removed.

## 2026-12-22: consolidation pass (no execution)

- Distillation plan consolidated (local working notes; semantic cross-references; models as a table; pilot and calibration merged).
- `STATE.md` rewritten to current state (phase, go-aheads, settled distillation decisions; the "is iteration 2 a prerequisite"
  question dropped: Alex chose to run the distillation and the persona-portion draft first).
- `DESIGN-INPUTS.md`: DI-8 wording reconciled with evidence-based entry status; DI-10 added (startup vs on-demand persona reading,
  discoverability, removable consolidation notes); "student's part" → "learner model".
- Absolute local paths replaced with folder names + a pointer to `../REFERENCES.md` § Internal / prior-work sources; numeric rule
  references (e.g. "§ 1 rule 5") replaced by section and rule names; they/them for Alex in `README.md`.

## 2026-12-22: research distillation planned as an autonomous run (not executed)

- Alex outlined a repeated hierarchical distillation: master agent (assisting persona) + one sub-agent per source or portion,
  source → group (< 10) → synthesis digests, one folder per pass, later passes re-read with a refined brief + the previous
  synthesis. Decisions (Alex): autonomous, no human gate between passes, nobody reads the interim documents; cap 4 passes; first
  pass without any prior synthesis; sub-agents Haiku 5.5 medium effort for the first pass, Sonnet 5.5 after; extensive quoting
  allowed in the local notes only; budget not a concern; re-reads selective with conservative low-relevance marking (sub-agent
  relevance judges; drop only if very likely low relevance or no gain in two consecutive re-reads); exemplar tutorials and the
  Exp16 driver included as domain representatives (the Tutor is not limited to them); run in a fresh chat from a kickoff prompt
  Alex will request.
- Stage 2 added (Alex): after the distillation, transform it into actionable guidelines, rules and examples at several levels of
  generality as an early-version portion of the Tutor persona: lean must-read-at-startup tier (other persona parts add theirs),
  on-demand tier, index for cold-AI discoverability, consolidation suggestions as removable auxiliary files; structure loosely
  mirrors the assisting persona; the executor writes and re-versions its own detailed sub-plan from the distillate.
- The plan and all pass outputs live in the repo's local, gitignored AI working-notes area (repo-wide convention), not in
  committed files. Templates used (non-public repo `onflow/high-assurance-engineering`): `.cursor/rules/14-plan-authoring.mdc`,
  the M14 learnings-extraction plan and experiment log, `reflective-extraction.md` method notes, scientific-writing citation
  directives (found by searching that repo for "master": M14 PLAN § 4 "Master loop").
- Replaced absolute local paths in `DESIGN-INPUTS.md`. Older absolute paths remain in `../REFERENCES.md` § 4,
  `../digests/exemplar-tutorials_…`, KB `00_INDEX.md` and `01_project-picture.md`, `README.md` read-order table; replaced on
  2026-12-22 (consolidation) with folder names + pointer to `../REFERENCES.md` § Internal / prior-work sources.

## 2026-12-22: design inputs on learner model, auditor, adaptivity, student identification

- Alex's inputs recorded in `DESIGN-INPUTS.md`: DI-4 rewritten (term **learner model**, generalized to knowledge, preferences and
  Tutor adaptations; connections to earlier work at moderate granularity; recall plausibility calibrated per student); DI-5 uses
  the terms Tutor core + learner model (naming question closed); DI-6 auditor self-identification + auditor model; new DI-8
  (adaptive, experimental, tracked directives) and DI-9 (which student; `/wake` command).
- Two of Alex's sentences were cut off; listed as open question 1 in `STATE.md`.

## 2026-12-22: LearnHarness added as a source (prompts and their composition)

- Alex added https://github.com/amosblomqvist/learnharness, specifically its prompts and how they are combined. Cataloged:
  `../REFERENCES.md` § 2c (key [LearnHarness-2026], AGPL-3.0, licensing row), corpus file § A3 (#39, T1, triage only).
- Snapshot: sparse clone pinned to commit `0f4252e283bce5b37b1f91fe8e6f505287e307d5` (2026-12-20, release v0.9.3) in
  `../materials/repos/learnharness/` (git 2.x, `gh` for metadata); exact commands in corpus file § A3. New gitignore rule
  `materials/repos/` in `../.gitignore` (third-party repos never committed).
- Found: composition = base + sorted per-agent fragments + sorted shared fragments, per-user overrides behind a switch; close
  to the DI-5 core/student split. AGPL means describe in our own words, no copied prompt text in committed files.

## 2026-12-22: batch 2 of papers ingested (catalog only)

- Alex supplied 18 gated papers (library access). Identified from PDF metadata and first pages (`pdfinfo`, `pdftotext` from
  Homebrew poppler), renamed to `Key_Short-title_Venue.pdf` in `../materials/papers/` (still gitignored by `*.pdf`).
- Cataloged: `../REFERENCES.md` § 2a batch 2 (full citations, new keys), § 2b reduced to 4 remaining items, licensing row;
  `../notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md` § A2 (triage rows #21-#38), § B, § C, § D;
  `../MISSING-RESOURCES.md` Part 1 reduced to what is still missing; naming rule in `../materials/papers/README.md`.
- Found: SSRN 5040921 is now Blasco & Charisi (EC Joint Research Centre), retitled "AI Chatbots in K-12 Education…", version
  2025-11-22; ages 14-16 (the catalog had 14-18). Alex asked whether it is underrated: AI assessment recorded under § A2 of the
  corpus file (weak learning evidence, strong design consequences: naive Socratic prompt, defection to answer-giving AI, value of
  explanations, AI-free transfer measurement). Raised T3 to T1. `unverified` until read in full.
- Deep reading and digests (research iteration 2) not started: Alex will start it soon.

## 2026-12-21: design inputs recorded; citation discipline

- Alex's inputs recorded in `DESIGN-INPUTS.md` (DI-1 to DI-7): public checkout with local per-student initialization; citation
  rules; collaboration guidelines carry over to Tutor-student; adapted assisting persona inside the Tutor; fuzzy, decaying
  per-student knowledge record; layered persona (core + student-owned part that never writes back); auditor role; disposition.
- Citation rules added to `README.md` § Hard rules ("Citation and third-party discipline"), a pointer in `../README.md`, key convention in `../REFERENCES.md` header.
- Neither outreach email answered (Alex). Key migration and digest quote audit queued in `STATE.md`.

## 2026-12-21: working folder set up

- Context (Alex): Exp16 nearing first mature beta, field test with a small group of advanced students planned; Tutor is the missing
  piece; students use VS Code + Claude Code extension; development in Cursor + Claude Code extension.
- Done: created `tutor-build/` (`README.md` agent instructions, `STATE.md`, `ENVIRONMENT.md`, this log); gitignore rule for
  `tutor-build/private/` in `../.gitignore`; pointer in `../notes-learnings-insights_for_building_tutor/00_INDEX.md`.
- Found: the research knowledge base predates the switch to BPI-Bit-S2 and to VS Code for students, and predates the Exp16
  libraries; listed in `STATE.md` § Known-stale facts. VS Code is not installed on the development machine.
- No go-ahead for planning or setup; next step in `STATE.md`.
