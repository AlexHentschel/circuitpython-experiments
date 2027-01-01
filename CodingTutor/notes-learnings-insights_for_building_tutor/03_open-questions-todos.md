# Open questions & TODOs — CodingTutor

Living list. Resolved items move to the session log / picture; new ones append here.

## Next steps
1. **DONE (2026-07-15)**: ingested `materials/They Talk Tech transcript.txt` → English translation
   (`..._EN.txt`) + detailed digest (`digests/scheiter-they-talk-tech_digest.md`) + high-level overview
   (`04_pre-design-considerations-and-research-agenda.md`). Short summary mirrored into persona memory.
2. **DONE (2026-07-15) — research loop iteration 1**: assembled + downloaded a 17-source corpus across all agenda cells
   (Scheiter's own AI-effects synthesis, Your Brain on ChatGPT, LLM tutoring systems, programming-ed pedagogy, SRL/teachable
   agents, productive failure, cognitive load, metacognitive laziness). Catalog + triage + ranked can't-access list:
   `05_research-corpus_iteration-1.md`. Local PDFs in `../materials/papers/`. **Scheiter's *specific* tutorial-dialogue paper
   remains unconfirmed** (not in her Potsdam list) — flagged for Alex (`05...md § B.2`).
3. **DONE (2026-12-22) — iteration 2 (the distillation run)**: per-source digests, group digests and a synthesis of the local corpus
   (local working notes; the draft persona portion is in `../tutor-build/persona-draft/`). Current state: `../tutor-build/STATE.md`.
4. **Awaiting Alex — obtaining sources**:
   - **Email SENT to Prof. Scheiter (2026-08-14)**: friendly German outreach referencing the podcast; asked for **non-paper
     resources** — specifically a public **GitHub repository / prompts / materials / open-source system** for the
     tutorial-dialogue system she mentioned, plus pointers to further work. No reply (Alex, 2026-12-21). `05...md § B.2` (the top
     unconfirmed lead) stays open.
   - **Prof. Biswas** (Betty's Brain access, email sent 2026-08-15): no reply (Alex, 2026-12-21).
   - **Gated publications**: 18 obtained 2026-12-22 (`../REFERENCES.md` § 2a batch 2); 4 items still missing
     (`../MISSING-RESOURCES.md` Part 1).
5. **Then**: compile a detailed, research-grounded tutor-design guidelines list; survey remaining secondary leads (`05...md § C`).

Only after the research: begin designing the tutor.

## Open questions (need Alex input or later resolution)
| # | Question | Why it matters | Status |
|---|---|---|---|
| Q1 | What is the current state of Alex's **CircuitPython Nezha2/PlanetX** support (API surface, motor + sensor coverage, event/interrupt model)? | Tutor content referencing concrete APIs can't be finalized without it; determines how close exemplar block-logic maps to real code. | answerable by reading Exp16 (libraries exist: display, buttons, PlanetX ports, motor (async, beta), LED ring, crash and light sensors) |
| Q2 | **Deployment model** of the tutor: its own Claude Code configuration (CLAUDE.md, skills, hooks) in the students' VS Code? A prompt template? A separate workspace? How is it invoked so it stays inactive here? | Shapes the whole build; also the mechanism that keeps Tutor ≠ assisting-persona. | open |
| Q3 | How should the tutor **measure & track the three prime skills** over time (i translate, ii critique, iii transfer)? What are the observable signals per skill? | The prompt says "track continuously" — needs a concrete, non-hand-wavy mechanism. | open |
| Q4 | How is **Alice simulated** during tutor development/testing (to validate anti-gaming behavior)? Real child, Alex role-play, or an AI Alice? | Determines how we can test the social-engineering-resistance. | open |
| Q5 | **Image generation**: can the tutor generate figures in its runtime, or must it emit prompts for Alex (as the exemplar prompts assumed for Copilot Chat)? | Exemplars lean heavily on figures; affects tutorial delivery. | open |
| Q6 | Where are the **tutorials/tasks authored and stored** for the CircuitPython era — new versions of feeder/lighthouse, or new problems? | Defines the problem corpus the tutor works from. | open |
| Q7 | How to **operationally classify an Alice-turn** as "understanding the problem" (help freely) vs "seeking the solution" (withhold)? | This boundary is exactly where social-engineering attacks land. Raised by the Scheiter digest. | open |
| Q8 | Which CircuitPython/hardware concepts are **must-internalize** vs **fine-to-look-up**? | Scheiter: can't reason without base knowledge in-head; needs Q1 (the actual API). | open (depends on Q1) |

## Notes to self (assisting persona)
- Keep the anti-gaming discipline (picture §3) front-of-mind in *every* future design decision — it is the single most
  emphasized, easiest-to-violate requirement.
- Ground pedagogy claims in cited research before elevating them to design guidelines (Alex is not the domain authority
  here; use the evidence-status discipline).

## TODOs: student tooling stack (editor, linter, checks)
Added 2026-10-02 (Alex). Not started.

- **T1 — Investigate a linter rule that flags an un-awaited `async def` result.** Wanted rule: the value returned by calling an `async def` function or method must be (a) preceded by `await`, or (b) passed to `asyncio.run(...)` / `asyncio.create_task(...)` / `gather(...)`, or (c) assigned to a variable (and then used). A bare call statement is the error. Motivation: S1 below, the forgotten `await` is silent on the board. Questions for the investigation:
  1. Pyright's `reportUnusedCoroutine` already flags a *call statement* whose coroutine result is unused (docs: default `"error"` in basic/standard mode, source `microsoft/pyright` `docs/configuration.md`, fetched 2026-10-02). Does it cover our case in Cursor/VS Code with the CircuitPython stubs (the `async def` methods of the matrix object (`OnboardLedMatrix()`) must resolve to real coroutine types)? Does it miss "assigned but never used" (`x = matrix.show_string(...)`)?
  2. Which other tools have a rule (Ruff, flake8-async, Pylint)? Can a custom rule be written, and how hard is a small AST check (`Expr(Call)` statement whose callee resolves to an `async def`)?
  3. Is the diagnostic visible to a 12-year-old: wording, severity (error squiggle vs hint), and does it run in the editor the student uses without setup?
  4. False positives: fire-and-forget `create_task(...)` returns a Task (not a coroutine), so it is not flagged; `lambda: matrix.show_string(...)` passed to `repeat_until_cancelled` must not be flagged.
  5. Where does the config live (per-experiment `pyrightconfig.json` or workspace settings; note VS Code does not merge arrays across settings layers)?
  Outcome wanted: a recommendation plus, if viable, the config or rule file shipped with the student project template. Related: persona concept `concepts/tooling.md` (stub completion, Pyright) and the Exp16 experiment's local (unversioned) working notes.

## TODOs: explanations the Tutor gives on demand (minor)
Added 2026-12-29 (Alex). Not started.

- **T2 — "Modulo" explained with a clock, when a student asks.** The motor library's docs say that `angle()` reads 0 to 359 because the motor's own
  count is taken *modulo* 3600 (one full turn), while `motor_count_tenths()` keeps counting past a full turn and below 0. The library docs use the
  word "modulo" (the remainder after dividing), not "wrap". Suggested picture for the Tutor, to offer only when the student asks or is puzzled:
  a clock face reads 1 to 12 (or 0 to 23 on a 24-hour clock) and starts again after the last hour, which is the modulo; the total of hours since
  the student's birthday keeps growing and is the unwrapped count. `angle()` is the clock face, `motor_count_tenths()` is the hours since birth.
  Where to put it: the domain sheet (`exp16-domain-sheet` skill) as an on-demand explanation, and a mention under M3's facts in
  `tutor-build/learning-path-draft.md` (`angle()` just below the mark reads 359, not -1). Check the picture against a simulated student before
  it ships (the Tutor explains the idea, the student does the arithmetic).

- **T3 — Mini-lesson on demand: angle, modulo and reference frames (not urgent; Alex, 2026-12-29).** A concept lesson for a student who asks
  or is puzzled (T2 is its short form: a clock picture in a few lines). It teaches ideas, not code: the Tutor provides complete starting
  programs, a set of files **verified on the physical board beforehand**, and expands them with the student on demand.
  - **Set-up:** one motor on a free port; the grey pin and a black pin (the pins go into the slots of the red disc; the disc has 4 slots, one
    taken by the grey pin at the home pose); optionally the Elecfreaks button sensor to nudge or step without typing; a photo of the home mark
    (the line on the body and the grey pin's slot at the home pose).
  - **Flow (restructured by the AI; Alex's list is the content, this is the build-up).** Principle: concrete before abstract, one new idea
    per step, and a number is always "measured from which mark": the two frames are named only at the step where two marks give two
    numbers for one pose.

    | Step | The student does | Idea |
    |---|---|---|
    | 1. Home | Finds the home mark; the grey pin goes into the slot at the home pose; runs the given program (`go_home()`, then `set_zero()`, then `angle()`). | A pose of the disc you can point at, and a number for it; the number needs a starting mark (the zero mark). |
    | 2. Round the clock | Predicts, then prints `angle()` after four turns of 90 degrees clockwise: 90, 180, 270, then **0**, not 360. | The same pose has one number (0 to 359): the angle forgets whole turns. This is the modulo, seen before it is named. |
    | 3. Modulo by clock | Two questions, answered in the head, small numbers (for example: 450 degrees, where does the disc end? -90 degrees?); then the clock picture of T2. | Modulo: the remainder after dividing by 360 (or by 12 hours). A negative angle exists (counterclockwise from the zero mark), the modulo gives it a positive twin (-90 is 270). Concept check, not arithmetic skill. |
    | 4. The count remembers | The same moves with `motor_count_tenths()` printed beside `angle()`: after four turns 3600 against 0; one turn counterclockwise: -900 against 270. Then: "from the count, can you get the angle?" | The count is in tenths of a degree, counts every whole turn, and goes negative. `angle()` is (count / 10) modulo 360 (here the two share their zero mark; true only then). Analogy: the angle is where the valve of a wheel is, the count is how far the wheel has rolled, forward and back cancelling (a wheel on the disc and a straight line is an optional experiment; the clock version: the hour hand against the hours since birth). |
    | 5. Own zero mark | Puts the black pin in a free slot, brings it to the body mark (buttons or small turns), calls `set_zero()`; predicts what `angle()` reads when the disc drives back to the grey pin (`go_home()`); checks. | The zero mark is a choice: `angle()` changes, the motor's count does not move. Two marks, two numbers for the same pose: **that is a reference frame** (a zero mark plus a direction). The home is fixed in the motor; the student's zero mark is theirs. |
    | 6. Name the frames (stage 2, later) | Shifts the zero mark again, `set_zero(degrees)`, and tells which number each mark has now. | Words: motor reference frame (the count), home position (the grey pin), student reference frame (`angle()`); one question for each reading: "measured from which mark?". |

  - **Open before it ships:**
    - Whether the disc's 4 slots are 90 degrees apart, and where the body mark is (look at a real disc; the pin positions of steps 1 and 5
      depend on it).
    - Step 1: `go_home()` keeps the student's zero mark where it was (`home_position()` then reads the home in the student's frame), so the
      lesson program calls `set_zero()` after it. The home is reached within about 4 degrees, so `(count / 10) modulo 360` and `angle()`
      can differ by that offset in step 4 (hardware note C28). Decide on the board how to present it (or say "about").
    - Use only the two frame words `motor` and `student` (as T9 and T10 of `Notes/motor-review-todo.md` in the Exp16 folder), and the home as a
      third, separate thing; `motor_count_tenths` and `angle()` docstrings use "modulo" the same way.
    - Fit with the Tutor's contract: here the Tutor supplies the code, which departs from the usual "the student writes the program"; mark it as
      a concept lesson with given programs (a lesson type), after M3 (`go_to`, `set_zero()`) in `learning-path-draft.md`.
    - Safety: pins on a turning disc: low speed (about 30 to 50 percent), fingers clear, pins seated before every run.

- **T4 (done 2026-12-30: drafts, sandbox skills and the m15 scenario updated; no simulation run) (addendum: a timed `turn` now has the start check) — the `DESIGN-INPUTS.md` DI-31 text "`unit=SECONDS` … with no start check" is out of date: `turn(..., unit=SECONDS)` raises `MotorError` after half a second when the shaft does not start (Exp16 decision D-ZR40); fix it with the items below.**
- **T4 (done 2026-12-30: drafts, sandbox skills and the m15 scenario updated; no simulation run) — `start(0)` now raises `ValueError`; bring the tutor material in line (Alex, 2026-12-29; do before the next tutor plugin version).** The motor library no longer
  accepts a speed of 0 in `start` ("to stop the shaft, call `stop()`"); the accepted range is 8 to 100 for `start`, `turn` and `go_to`. Places that still say `start(0)` stops
  or that speed 0 is allowed (search `start(0`, `speed 0 or 8`, `0 or 8`): `tutor-build/learning-path-draft.md` (the motors row of § 3, the M1 facts, and the DI-31 note on
  `start()`), `tutor-build/persona-draft/on-demand/exp16-domain-sheet.md` (the speed rule), `tutor-build/DESIGN-INPUTS.md` (DI-31 text) and the matching line of
  `tutor-build/LOG.md`; also the plugin's `learning-path` and `exp16-domain-sheet` skills, which carry copies. Then re-check M1's check question ("what happens without the
  `time.sleep`") and the simulated-student rounds that used `start(0)`.

## TODOs: the student's set-up and working habits (low priority; Alex, 2026-12-30)

Collected for the setup package and the Tutor's cards; none blocks the first real-world session. Where a rule already has a home,
the item points there instead of repeating it.

- **T5 — VS Code help for the student's set-up.**
  - Recommended extensions: the list exists in `../tutor-build/setup-package-notes.md` § 1; keep it current there.
  - Several Claude chats side by side (worked for the auditor; from a Gemini answer, not checked against the docs): Command
    Palette (Cmd+Shift+P on macOS, Ctrl+Shift+P on Windows and Linux), run "Claude Code: Open in New Tab", then drag or split the
    tabs into separate editor groups; locking an editor group keeps files from opening over the chats. References:
    https://github.com/anthropics/claude-code/issues/95906, https://code.claude.com/docs/en/vs-code-guide.
  - Less clutter in the chat (same source and status): there is no setting that collapses file-edit blocks or stops diff tabs
    from opening by default. Focus View hides or shows all tool activity, including file-edit blocks: Ctrl+Option+F (macOS),
    Ctrl+Alt+F (Windows, Linux). Ctrl+O expands or collapses all thinking blocks. Check both shortcuts against the current docs
    before shipping them.
  - A light theme with a white editor (the auditor's choice, 2026-12-30; a suggestion for a student who asks, the theme stays
    the student's choice): VS Code's built-in Quiet Light (Command Palette > "Preferences: Color Theme" > Quiet Light), plus in
    the user settings ("Preferences: Open User Settings (JSON)"):
    `"workbench.colorCustomizations": { "[Quiet Light]": { "editor.background": "#FFFFFF", "editorGutter.background": "#FFFFFF" } }`.
    Built in, so nothing to install (no safety check of a theme package needed).
- **T6 — Git for versioning, with privacy care.** Git, with Sourcetree as a graphical client. The Tutor recommends not to publish
  the repository openly on the internet, and keeps the student careful about what goes into tracked files and what into an
  unversioned folder: no private information in a repository that is or may become public (records, names, school, location).
- **T7 — Folder organisation for new (mini) projects.** Students have little practice with it; the Tutor helps avoid one large
  folder. Model: the auditor's own layout, one IDE workspace with shared Tutor and settings over many small, self-contained
  experiment folders. Encourage one self-contained folder per small project.
  Observed in the first real-world session (2026-12-30, plugin 0.1.1): asked "do I just dump my experiment files in there
  [projects folder]?", the Tutor said yes, one file per experiment side by side in `projects/`, subfolders "once you have many
  files". Wanted instead: from the first experiment, one subfolder per experiment (its code and any notes in it). To fix in the
  Tutor's set-up and onboarding text (O0/O1 in the learning path, where the first files are created), then a simulated check.
- **T8 — An untracked working-notes folder.** The `ai-notes/` pattern (local, gitignored scratch for the AI's working context,
  never committed) has proven useful in this repository; the Tutor should keep it for its own interim notes where the records
  rules allow (see `../tutor-build/DESIGN-INPUTS.md` DI-17 on where didactic material lives).
- **T9 — Installs and the Python environment.** The rules exist (DI-17: no installs without the student's explicit instruction,
  advice on how to install is fine; a dedicated Python environment for CircuitPython where the student installs tools with
  `pip`). To do: ship an updated version of the virtual-environment how-to (`../materials/mini-how-tos/PythonVirtualEnvironments.txt`)
  with the Tutor, checked against current sources.
- **T10 — No long set-up at the start.** The Tutor asks for a tool when it becomes relevant (and for a preference, which is rare),
  and remembers what is available, above all the Python environment, across chat sessions for the same student (in the learner
  model's profile or the working notes; to decide which).

- **T11 — A "purge student records" command (Alex, 2026-12-30; analysis only, not to be built without his explicit go-ahead).**
  Two confirmations with fixed words, one archive of all the student's records in a place the student chooses, then the student
  deletes their folders themselves; afterwards the Tutor is as if it had never known the student. Analysis, risks and design
  sketch: `../tutor-build/purge-student-analysis.md`. Findings: a student's data is not in one folder (two per-student folders,
  lines in three shared files, and Claude Code's own chat transcripts, audit-run transcripts and file snapshots outside the
  workspace); the start-up audit would read a purged student's chats into the next student's audit (fix needed before a second
  student uses a workspace).

- **T12 — Editor pop-ups for the library while the board runs `.mpy` builds, and the student's deployment (Alex, 2026-12-30/31;
  important, must work before beta testers start).** Requirements: `../tutor-build/DESIGN-INPUTS.md` DI-32. Evidence: the probe
  record `../tutor-build/experiments/2026-12-30_completion-probe.md` (runs 1 to 2, the reading of the CircuitPython Sync extension
  2.2.4 with its sources); the editor recipe and what ties the Tutor to a workspace: `../tutor-build/setup-package-notes.md` § 4
  items 7 and 8. Status: the editor side works (probe run 2, `evidence-supported`); the deployment is designed, not built.
  Build plan for the beta version: `../tutor-build/beta-layout-build-plan.md` (approved by Alex 2026-12-31 for an unattended
  overnight run: phase A built and host-tested, phase B as a proposal only).
  Status 2026-12-31 (overnight run): phase A built and host-tested (package-build script, copy script, new-experiment helper, workspace
  skeleton in `../tutor-build/setup-package-draft/`; 61 host tests pass); the layout's one extra folder is `.tutor-support/`. Probe
  `BetaLayoutProbe` built by the build script (outside the repo, in the auditor's `TutorTestAdditions` folder, README with the editor
  and board checks); Alex's checks are pending, so the layout is not yet `evidence-supported` on a board or in an editor. Phase B:
  proposed Tutor text changes in `../tutor-build/beta-layout-tutor-text-proposal.md`, not applied.
  - **Findings that shape the design.**
    - The editor (Pylance) cannot read `.mpy` files (no docstrings), so it needs the `.py` sources in a folder named in the
      settings (`python.analysis.extraPaths`), plus the CircuitPython stubs and the board's pin file (`stubPath`); with those inside
      the workspace no Python environment is needed for the editor (probe run 2).
    - Size (Exp16 `cecfb45`, `mpy-cross` 10.3.0 `-O3`): our library compiles to 40 KB (`planetx` 20.5, `display` 16.6, `buttons`
      2.0, `leds` 1.0), plus 10.9 KB of bundle `.mpy` (`asyncio`, `adafruit_ticks`): about 51 KB, under 6 percent of the board's free
      space; as `.py` sources 444 KB, about half.
    - The CircuitPython Sync extension: keeps the CircuitPython stubs in its own storage outside the project and writes their
      absolute path into the settings; puts bundle libraries as `.mpy` in `lib/` and as `.py` in `libArchive/libstubs/`; copies the
      `lib/...` lines of `.vscode/cpfiles.txt`, or the whole `lib/`; never compiles; works on the top-level `lib/` of the first root
      folder only (`workspaceFolders[0]`; Alex reorders his workspace file to use it). Risks for our library: "CP Select Libraries"
      deletes a `lib/` entry the student deselects; its library update treats our folders as bundle libraries (not tested).
    - No compile-and-copy step exists yet: Exp16's `scripts/sync_lib_to_board.py` copies the `.py` tree and never deletes on the
      board; Exp16's `.mpy` board runs were compiled and copied by hand.
  - **Beta version (approved 2026-12-31; phase A built, see the status line above).** VS Code opens the Tutor folder as one folder (as now; known
    to work with the Tutor). Each experiment is a self-contained subfolder `projects/<name>/` with `code.py` and `lib/`: the shipped
    `.mpy` files (compiled when the Tutor's package is built; the student never compiles) are copied in when the Tutor makes the
    folder, plus the experiment's own libraries (a student's own `.py` ones allowed). One shared support folder at the top,
    `.tutor-support/` (`board-lib/` with the shipped `.mpy` files, `editor-stubs/` with the CircuitPython stubs and the board's pin
    file, `library-sources/` with our `.py`, `scripts/`, `MANIFEST.json`), named in the top-level `.vscode/settings.json`; optionally hidden from the Explorer by a `files.exclude` entry for it alone. Our copy script, given the
    experiment's name, sends that experiment's `lib/` and `code.py` to the board, warns about a `.py` and an `.mpy` of the same name
    in `lib/` or on the board, and removes the stale one only after asking. The package build checks that each shipped library file
    is an `.mpy` with its source in `.tutor-support/library-sources/` and that their total stays under half the free space; the
    first board set-up starts from an empty board `lib/`. Known limits: no CircuitPython Sync for the experiments; no pop-ups for a
    student's own library until the Tutor adds that experiment's `lib/` to the settings; the script needs `python3`.
  - **Robust version (later).** Alex's layout: a multi-root workspace file with the Tutor folder and one root folder per
    experiment, each with its own `.vscode/` (CircuitPython Sync and circup usable per experiment); the Tutor adds a folder entry
    when it makes an experiment.
  - **Migration from beta to robust, kept trivial by the beta's design:** the experiment folders stay where they are (a workspace
    file may list `projects/<name>/` folders as root folders next to the Tutor folder); a one-time step (script or Tutor) writes
    the workspace file and gives each experiment its own `.vscode/settings.json` with relative paths to `.tutor-support/`; no
    file moves, so the records' paths stay valid. To make that so, the beta gives each experiment its own `.vscode/cpfiles.txt`
    from the start (our copy script reads it; CircuitPython Sync reads the same file later) and keeps all other per-experiment
    state inside the experiment folder; the only per-experiment line outside it is the top-level `extraPaths` entry for the
    experiment's own `lib/`. To check then: nested root folders show the experiments twice in the Explorer (under the Tutor
    folder and as their own roots; a `files.exclude` entry for `projects/` in the Tutor folder's settings would hide the first).
  - **Open checks.** On the board: CircuitPython imports a `.py` before an `.mpy` of the same name (from memory; the reason for the
    shadow warning); `mpy-cross` 10.3.0 builds run on the CircuitPython version the students' boards have. In the editor: Pylance
    still reads a folder hidden by `files.exclude`. For the robust version: which root folder Claude Code takes as its project in a
    multi-root window; whether reordering the root folders restarts the extensions and ends the Tutor chat; Pylance's relative
    paths per root folder. Who refreshes `.tutor-support/` when CircuitPython or the board changes.

- **T13 — circup, Adafruit's library updater, as background for the Tutor (Alex, 2026-12-31; low priority, later).** The Tutor
  ships with background context on circup, Adafruit's command-line tool that installs and updates CircuitPython libraries on a
  connected board: https://learn.adafruit.com/keep-your-circuitpython-libraries-on-devices-up-to-date-with-circup/overview.
  Notes to check against that page when building (from memory, not checked): installed with `pip install circup`; it finds the
  board's drive and CircuitPython version and installs the matching `.mpy` builds from the Adafruit and community bundles
  (`circup install <name>`, `circup update`, `circup list`, `circup freeze`, `install -r requirements.txt`; `--py` for `.py`
  sources). It covers bundle libraries only: the Exp16 library is in no bundle, so it still needs the T12 copy step. Questions
  for the design: whether the Tutor offers circup at all (it needs a Python install, see T9); when a student needs a bundle library
  (for example `adafruit_ticks`); how it fits the never-install-automatically rule (T9, T10).
  Decided: circup, like any library install, targets the project's own `lib/`, never the board (`../tutor-build/DESIGN-INPUTS.md`
  DI-32); to check: circup's option for a target folder (from memory: `--path`); bundle libraries kept as `.py` (pop-ups,
  compiled at packaging) or `.mpy` (no pop-ups).

## Tutor screening items (watch-list for Alice's code)
Items the tutor persona should screen for when reviewing Alice's programs or error reports. Added by the assisting persona. Each is a Python/CircuitPython *language* fact, so the tutor may explain it directly under the tutoring contract. The algorithmic fix stays Alice's.

### S1 — Forgotten `await` (added 2026-10-02): silent failure, no error message
- **Symptom Alice reports**: "the display does nothing", "the text never shows", "my delay is ignored", "the program just ends". No traceback.
- **Cause**: calling an `async def` function without `await` (or without `asyncio.run(...)` / `asyncio.create_task(...)` at the top level) only *creates* a coroutine object. Its body never starts. Desktop Python prints a "coroutine ... was never awaited" warning. The board is expected to print nothing (`unverified` on the board; see Exp16 persona memory `concepts/circuitpython-runtime.md`).
- **Where it bites in the Exp16 library**: every Tier 2 display call (`show_string`, `show_icon`, `show_number`, `scroll_image`, `hold`, ...) and `matrix.repeat_until_cancelled(cb)`. Each needs `await` inside a coroutine, or `asyncio.run(...)` at top level. Sync Tier 1 calls (`render_icon`, `set_pixel`, ...) must *not* be awaited. Likewise `asyncio.sleep(1)` with no `await` gives no delay, and the button `run()` methods need `await` / `gather` / `create_task`.
- **Screen for**:
  1. a bare `matrix.show_...(...)` or `asyncio.sleep(...)` statement inside a coroutine with no `await`;
  2. `async def` handlers that are registered but never reached;
  3. a script whose last line calls an async function directly instead of `asyncio.run(main())`;
  4. the opposite error, `await` on a sync call (this one does raise a `TypeError`).
- **Suggested tutor move (to be checked against the anti-gaming rules)**: do not just patch the line. Name the symptom ("nothing happened, and no error"). Ask Alice what she expects a function call to do. Let her find the missing `await` herself with a one-line experiment: `print(matrix.show_string("Hi"))` shows `<coroutine object ...>`. Reflection question: "what is the difference between *calling* a function and *running* it?" (prime goal (i): precise program steps).
- **Status**: mechanism `evidence-supported` for CPython; "silent on CircuitPython" is `unverified` until observed on the board.
- **Tooling counterpart**: TODO T1 above (a lint rule would catch this before Alice runs the code).
