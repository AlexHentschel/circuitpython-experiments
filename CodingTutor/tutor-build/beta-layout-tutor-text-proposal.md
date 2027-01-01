# Proposed Tutor text changes for the beta layout (proposal, not applied)

Holds: for each place in the Tutor's texts that the beta layout changes, the current text (quoted), the proposed text and the reason.
Read when: reviewing the layout's effect on the Tutor, before the texts are edited. Layout and build: `beta-layout-build-plan.md`
(to-do T12, `DESIGN-INPUTS.md` DI-32). Status: written 2026-12-31 during the unattended build; P3, P4, P5 follow Alex's answers of 2027-01-01 (DI-38: the Tutor makes the
folders, O1 does not teach `cpfiles.txt`, two copy tasks); **nothing in the drafts, the plugin or the templates has been changed**.
Applying it, the plugin bump and any simulation round wait for Alex's review.

"Draft" below is `tutor-build/learning-path-draft.md` or `tutor-build/persona-draft/`; "plugin" is the sandbox plugin's copy
(`tutor/skills/...`, `tutor/startup/...`, `tutor/templates/...`). The two copies are edited as pairs.

## What the layout changes for the Tutor, in five lines

1. The student's workspace holds one folder per experiment, `projects/<name>/`, made from a template: `code.py`, `lib/` (the shipped
   `.mpy` files plus the experiment's own libraries), `.vscode/cpfiles.txt`. Copying `lib/` and `code.py` to the board by hand runs it.
2. The shipped library arrives per experiment (a copy of `.tutor-support/board-lib/` into `projects/<name>/lib/`), not once onto the
   board. The student does not copy the library at R0 any more.
3. Files reach the board with two tasks that run the copy script: "Copy library to board" (the experiment's `lib/`; rarely: a new
   experiment or a library change) and "Copy code to board" (`code.py` and the other listed files; the everyday copy). The library task
   may ask one question (remove stale `.py` files?), so **the student runs both**, in the task's terminal.
4. The library's `.py` sources, for the Tutor to read and for the editor, are in `.tutor-support/library-sources/`; the Tutor does not
   need the Exp16 repository.
5. CircuitPython Sync keeps working on a single experiment folder opened as its own window; it is not the beta's copy tool.

## Order of the places

| # | Place | Depends on |
|---|-------|-----------|
| P1 | R0 "Ready the board" and assumption A-2 | board check 2 (the first copy replaces the `lib/` set-up) |
| P2 | Assumption A-3 and the Glob for `cpfiles.txt` | none |
| P3 | O0 "Hello, robot": where `code.py` lives and how it gets to the board | check 2 |
| P4 | O1 "My first own file": a second experiment folder instead of a second file | check 2 |
| P5 | The copy workflow facts (draft and plugin) | checks 2 and 3 |
| P6 | The wrapper line (`cpfiles.txt`, editor help) | check 1.7 and 1.8 |
| P7 | Known-slip example (a comment after an active `cpfiles.txt` line) | none: unchanged |
| P8 | `tools-and-environment`: "The libraries live in `CIRCUITPY/lib/`" | check 2 |
| P9 | Where the student's code lives: core stance, new-student, learner-model template | none |
| P10 | The domain sheet | none: one optional line |
| P11 | Install guide and set-up notes | checks 1 and 2 |

Checks are the numbered rows of the probe's README (`BetaLayoutProbe/README.md`; Alex's results go in its cells).

## P1 R0 "Ready the board" and assumption A-2

Why: R0 today ends with the Exp16 `lib/` on the board; with per-experiment libraries the board starts empty (CircuitPython and, at
most, the bundle files) and the first experiment's copy brings the library. Wrongly keeping R0's library copy would leave `.py` files
that the script's shadow check then has to clean up.

**Before** (draft, R0 goal and steps; plugin `learning-path`, R0 paragraph):

> the board runs the recommended CircuitPython version (10.3.2 today; desired, not strictly required; § 11) and has the Exp16 libraries, prepared by the student
>
> copies the Exp16 `lib/` folder from the public repository onto `CIRCUITPY/lib/` (the Exp16 script `sync_lib_to_board.py`, or a plain copy; never cancel a copy mid-flight [Exp16]).
>
> **Check:** `boot_out.txt` names the version; `CIRCUITPY/lib/` holds `display`, `planetx`, `asyncio`, `buttons.py`, `leds.py`; O0 then tests the rest.

(plugin: "Then copy the Exp16 `lib/` onto `CIRCUITPY/lib/` (never cancel a copy mid-flight)." and "Check: `boot_out.txt` names the version; `lib/` holds `display`, `planetx`, `asyncio`, `buttons.py`, `leds.py`.")

**After:**

> the board runs the recommended CircuitPython version (10.3.2 today; desired, not strictly required; § 11); the library is not copied here: each experiment brings its own copy of the shipped library, and the copy script puts it on the board (O0)
>
> (the library step is removed; the student's steps end with the version check and, when needed, the flash)
>
> **Check:** `boot_out.txt` names the version. O0 then tests the rest, including the first copy of the library. Never cancel a copy mid-flight.

Assumption A-2, **before** (draft l. 65-67): "...the recommended CircuitPython version (10.3.2 today, set in one place, § 11) and the Exp16 `lib/` with the vendored `asyncio` on the CIRCUITPY drive."
**After:** "...the recommended CircuitPython version (10.3.2 today, set in one place, § 11). The library (with the vendored `asyncio`) comes with each experiment folder and is copied to the drive by the copy script."
Also the A-2 table row (draft l. 672): "the Exp16 `lib/` is available from the public checkout" → "the shipped library is in the workspace's `.tutor-support/`".

## P2 Assumption A-3 and the Glob for `cpfiles.txt`

Why: the beta fixes where the file is: `projects/<name>/.vscode/cpfiles.txt`, one per experiment. The Tutor no longer has to search.

**Before** (draft l. 67-70 and table row l. 673; plugin "look for it with Glob; do not assume the path"):

> [A-3] the student copies files with a tool that reads a file list `cpfiles.txt` (the CircuitPython Sync extension's manifest, `.vscode/cpfiles.txt`, as in Exp16); where that file lives in the student's workspace is part of the install (M5): the Tutor looks for it (Glob) rather than assuming a path.
>
> | A-3 | Files reach the board through a `cpfiles.txt` manifest tool (CircuitPython Sync extension), as in Exp16 | the students' VS Code set-up (M5) |

**After:**

> [A-3] the student copies an experiment to the board with the two tasks "Copy library to board" and "Copy code to board" (they run the Tutor's copy script). The script reads the experiment's `.vscode/cpfiles.txt` (CircuitPython Sync's manifest format, so the extension can read the same file in a single-folder window).
>
> | A-3 | An experiment reaches the board through the copy script, which reads `projects/<name>/.vscode/cpfiles.txt` | the workspace set-up (M5), board check 2 |

Plugin line in `learning-path` (R-section header): "Files reach the board through the file list `cpfiles.txt` of the student's sync tool (look for it with Glob; do not assume the path)." → "An experiment reaches the board through the copy script, which reads that experiment's `.vscode/cpfiles.txt`."

## P3 O0 "Hello, robot": the experiment folder and the first copy

Why: today the student writes `hello.py -> /code.py` into one shared `cpfiles.txt`. In the beta each experiment has its own `code.py`, so there is nothing to map; the Tutor makes the folder (one step, after the student's yes, inside `projects/`, which the core stance allows) and the student runs the copy.

**Before** (draft O0 "The student does"; plugin O0 paragraph):

> makes `hello.py -> /code.py` the one active line of `cpfiles.txt` (the Tutor shows the line, as its own step), copies to the board, and reports what the display shows.
>
> (plugin) Teach the file-list step explicitly, as its own message: the student opens `cpfiles.txt` and writes the one active line `hello.py -> /code.py` (show the line), then copies to the board. ... Check, one question per message: which file the board runs (`code.py` on the drive); where their own copy lives.

**After:**

> The Tutor makes the experiment folder `projects/hello/` with `python3 .tutor-support/scripts/new_experiment.py hello` (after the student's yes; it holds `code.py`, `lib/` with the shipped library and `.vscode/cpfiles.txt`) and writes the demo into `projects/hello/code.py`. The Tutor shows the student the folder in the Explorer: `projects/hello/code.py` is their program, `lib/` next to it is the library (like the packages of a Python project). The student opens `code.py`. Then the pipeline, in broad strokes, one step per message: the library and the program are on the computer; the task "Copy library to board" (name `hello`) puts the library on the board, the task "Copy code to board" puts `code.py` there; CircuitPython looks for `code.py` on the board and runs it. The student runs both tasks in that order, types `y` if the library task asks about stale `.py` files, and reports what the display shows.
>
> Check, one question per message: which file the board runs (`code.py` on the drive, the copy of `projects/hello/code.py`); where their own copy lives (`projects/hello/`); which task they run after changing `code.py` (only "Copy code to board").

Decided (DI-38): the Tutor runs `new_experiment.py` itself after the student's yes (allow-list entry in the workspace's `.claude/settings.json`, P9), and makes sure the student can find the files they edit: at first `code.py`, later the files next to it.

## P4 O1 "My first own file": a second experiment folder

Why: "first.py next to hello.py, switch the active `-> /code.py` line" was a workaround for one shared manifest. With one folder per experiment the student copies the folder; the "exactly one `-> /code.py`" fact only matters for the optional switch mechanism.

**Before** (draft O1; plugin O1):

> creates `first.py` next to `hello.py` (copying `hello.py` is fine: that is the "modify" step), changes the icon, the colour and the printed text; in `cpfiles.txt` comments out the `hello.py -> /code.py` line and adds `first.py -> /code.py`; copies; reports.
>
> **Facts to give when needed (directly):** exactly one active `… -> /code.py` line; never a comment after an active line (a trailing `# note` becomes part of the file name on the board, so the old `code.py` keeps running); icons are `Emojis.<NAME>` ...

**After:**

> asks the Tutor to make a new experiment folder `projects/first/` (the Tutor runs `new_experiment.py first`), copies the code of `projects/hello/code.py` into `projects/first/code.py` (copying it is fine: that is the "modify" step), changes the icon, the colour and the printed text; copies `first` to the board: "Copy library to board" once for the new folder, then "Copy code to board" (again after each change); reports. `projects/hello/` stays as it was.
>
> **Facts to give when needed (directly):** each experiment folder has its own `code.py` and `lib/`, and the board runs the `code.py` copied last; after a change to `code.py` only "Copy code to board" is needed; "Copy code to board" says so when the experiment's library is not on the board yet; never a comment after an entry in `cpfiles.txt` (the copy script refuses it with a message; CircuitPython Sync would take it as part of the file name); icons are `Emojis.<NAME>` ...

Note: the O1 plugin text asks to give the `cpfiles.txt` step "as an explicit step before the copy, not only after a problem"; that step disappears. Decided (DI-38): O1 does not teach `cpfiles.txt`; editing it is taught later, when the student first uses more than one file (a later step of the learning path, to be placed when phase B is applied).

## P5 The copy workflow facts

Why: the facts name the Exp16 scripts and the CircuitPython Sync extension as the copy tools; the beta has its own script and a task.

**Before** (draft, W-section facts l. 192-195; plugin l. 83-86):

> **The copy workflow, facts:** the file list `cpfiles.txt` says which file becomes which board file; the CircuitPython Sync extension copies files and libraries from it; the Exp16 scripts `sync_files_to_board.py` (copies only the files the list names, skips unchanged ones, refuses a drive without `boot_out.txt`) and `sync_lib_to_board.py` (the `lib/` tree, without host-only files) need only a plain `python3` [Exp16]. Every copy is the student's action or has their go-ahead (§ 2).

**After:**

> **The copy workflow, facts:** the experiment's `cpfiles.txt` lists what is sent (`code.py`, and the library entries; with no `lib/` line the whole `lib/`). The copy script `.tutor-support/scripts/copy_to_board.py` (run by the tasks "Copy library to board", `--part lib`, and "Copy code to board", `--part code`) needs only a plain `python3`; it refuses a drive without `boot_out.txt`, prints the board's identity first, sends only new or changed files, and never deletes anything except the stale files the student agrees to remove. If the board still holds a `.py` file of a module the experiment ships as `.mpy` (the old Exp16 library), the script lists them and asks once whether to remove them; with "no" the old `.py` files can load instead of the new code. The stale-file question comes only from the library task. The copy is the student's action: the script's question needs their answer. [`unverified` until board check 3 shows which file CircuitPython loads.]
> CircuitPython Sync serves one experiment when that folder is opened as its own window; it is not part of the beta's workflow.

## P6 The wrapper line

Why: "the wrapper's file goes into `cpfiles.txt` too" is still true, but a wrapper in `lib/` also needs an editor path to get hover help, and the earlier `unverified` is now probed.

**Before** (draft l. 333-336; plugin l. 183-185):

> the editor's help then shows the wrapper's names and docstrings, not the library's (`unverified` in the students' VS Code set-up); the wrapper's file goes into `cpfiles.txt` too, so it reaches the board.

**After:**

> the editor's help then shows the wrapper's names and docstrings, not the library's. The wrapper is a file in the experiment's `lib/` (or next to `code.py`, listed in `cpfiles.txt`) so it reaches the board; for hover help the Tutor adds `projects/<name>/lib` to `python.analysis.extraPaths` in the workspace's `.vscode/settings.json`, after the `library-sources` entry [`unverified` until editor checks 1.7 and 1.8 pass].

## P7 Known-slip example (comment after an active `cpfiles.txt` line)

Places: draft `dialogue-moves.md` (l. 134), plugin `dialogue-moves` (l. 140), plugin `learning-path` "Known facts" (l. 106), draft l. 463.
**Proposed change: none.** The slip stays real (the copy script now refuses it with a message instead of writing a wrongly named file, which makes it an even better "known fact, pointed prompt" example).

## P8 `tools-and-environment`: "The libraries live in `CIRCUITPY/lib/`"

Why: still true on the board, incomplete for the student's computer.

**Before** (draft `tools-and-environment.md` l. 30-37; plugin `tools-and-environment` l. 34-40):

> The libraries live in `CIRCUITPY/lib/`. ... The student's own code stays in their agreed code folder; the drive is a copy target, not the place where work is kept.

**After:**

> The libraries live in `CIRCUITPY/lib/` on the board, as compiled `.mpy` files; on the computer each experiment folder holds its own copy in `projects/<name>/lib/` (the shipped library, plus any small `.py` libraries of the student's own), and the copy script sends it. The library's readable `.py` sources are in `.tutor-support/library-sources/`; the Tutor reads them from there. The student's own code stays in the experiment folder under `projects/`; the drive is a copy target, not the place where work is kept.

## P9 Where the student's code lives: one folder per experiment

Why: the earlier test showed the Tutor telling a student to put files straight into `projects/` (to-do T7's observation). The beta makes the rule explicit and gives the Tutor a tool for it.

**Before:**

> plugin `startup/core-stance.md` l. 78: "- `projects/`: the student's code, unless `profile.md` records other agreed folders."
>
> plugin `skills/new-student` l. 51: "where their code should go (default `projects/`). Record the answers in `profile.md` (preferences; agreed folders)."
>
> plugin `templates/learner-model/profile.md` l. 16: "- Code: `projects/`"

**After:**

> core stance: "- `projects/<experiment>/`: the student's code, one folder per experiment (`code.py`, `lib/`, `.vscode/cpfiles.txt`), made with `python3 .tutor-support/scripts/new_experiment.py <name>`; never files directly in `projects/`. `projects/_new-experiment/` is the template: do not edit or run it. Unless `profile.md` records other agreed folders."
>
> new-student: "where their code should go (default `projects/<experiment>/`, one folder per experiment)."
>
> profile template: "- Code: `projects/<experiment>/`"

Related: the workspace template (`ws-template/`, `tutor/templates/workspace/`) gains the skeleton: `.vscode/`, `projects/_new-experiment/`, and the built `.tutor-support/`; the workspace's allow-list gains `python3 .tutor-support/scripts/new_experiment.py *` (the Tutor does not run the copy script: it asks a question and writes to the board).

## P10 The domain sheet

The domain sheet (draft `on-demand/exp16-domain-sheet.md` and the plugin's `exp16-domain-sheet`) has **no lines on copying files or on the board's `lib/`**; the "Check: `lib/` holds ..." line named in the plan is the R0 check in the learning path (P1). One optional addition: its remarks cite library files by Exp16 paths (for example "the `lib/planetx/__init__.py` docstring uses J4", "the `lib/buttons.py` docstring says a handler runs to the end"); in a student's workspace the Tutor reads those files at `.tutor-support/library-sources/planetx/__init__.py` and `.tutor-support/library-sources/buttons.py`.

**Proposed addition** (one line at the top of the sheet's maintenance note, both copies): "Library paths cited here (`lib/planetx/...`) are Exp16 paths; in a student's workspace the same files are under `.tutor-support/library-sources/`."

## P11 Install guide and set-up notes

| File and place | Current | Proposed |
|---|---|---|
| `setup-proposal.md`, Install step 2 | workspace "from the workspace template (`CodingTutor/tutor/templates/workspace/`: `.claude/settings.json` with auto memory off, empty `records/other/` index and README, empty `records/auditor/` ...)" | add: "plus the beta layout: `.vscode/settings.json` and `tasks.json`, `projects/_new-experiment/`, and `.tutor-support/` built by `tutor-build/setup-package-draft/scripts/build_package.py`" |
| `setup-proposal.md`, Install step 4 (Check) | the Tutor greets | add a second check: the Explorer shows `projects/` (the top-level `.vscode/` and `.tutor-support/` are hidden), the tasks "Copy library to board" and "Copy code to board" are listed under Terminal > Run Task |
| `setup-package-notes.md` § 2.2, scripts and `tasks.json` | "`scripts/sync_files_to_board.py` ... `scripts/sync_lib_to_board.py` ... `.vscode/tasks.json`: the console, a disconnect task, and dry-run and real tasks for both sync scripts" and "Proposed split: the student copies with CircuitPython Sync's buttons or the tasks; the Tutor uses the scripts" | the student's copy tool is `copy_to_board.py` and its task; the Exp16 sync scripts remain Exp16's own tools; the Tutor does not run `copy_to_board.py` (it asks a question and writes to the board) |
| `setup-package-notes.md` § 1, extension table, CircuitPython Sync row | "recommended, see § 2.2" | "optional; serves one experiment folder opened as its own window (the beta copies with its own script)"; also note its "Select Libraries" deletes deselected `lib/` entries |
| `setup-package-notes.md` § 2.3, Python support | stubs "in the project's Python environment ... or the board stubs of a CircuitPython extension. To decide which" | decided: the stubs are inside the workspace (`.tutor-support/editor-stubs/`), no Python environment needed for the editor; `pyserial` is still needed for the console |
| `setup-package-notes.md` § 4 item 7 | "`lib/` ... `typings/` ... `extraPaths: [\"lib\"]`, `stubPath: \"typings\"` and `ignore: [\"lib\", \"typings\"]`" | the beta's names: `.tutor-support/library-sources/`, `.tutor-support/editor-stubs/`; settings in `.vscode/settings.json` of the skeleton; "who refreshes the stubs": whoever builds the package (`MANIFEST.json` records the versions) |
| student install guide (to be written from § 1, § 3) | not yet written | state that the copy script needs `python3`; on a Mac without developer tools, typing `python3` may start the installer for Apple's command line tools (from memory, not checked on a clean Mac): a point for the first supervised install |

## Not proposed

- No change to the pedagogy of O0 and O1 beyond the mechanics above (what the student predicts, reports and is asked stays).
- No change to `learner-model-recording` (records live outside `projects/`).
- Nothing for the robust version (multi-root workspace): it comes after the beta's checks.

## After Alex's review

Apply P1 to P11 as pairs (draft and plugin) in one pass; bump the plugin to 0.1.3 with a snapshot; re-read the learning path's step
list for any step that still mentions the shared `cpfiles.txt` or the R0 library copy (a search for `cpfiles`, `sync_lib_to_board`,
`CIRCUITPY/lib`); run the probe's checks first, since P1, P3, P4 and P5 depend on check 2 passing. A simulation round for O0/O1 is
advisable only after that and needs Alex's go-ahead (cost).
