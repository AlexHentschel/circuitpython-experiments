# Build plan: the beta layout for editor support and deployment (to-do T12, DI-32)

Holds: the step-by-step plan for building the beta version of the student's workspace layout, the package-build script, the copy
script and the proposed Tutor text changes. Read when: executing or reviewing that build. Requirements: `DESIGN-INPUTS.md` DI-32.
Design, findings and open checks: to-do T12 in `../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md`.
Evidence: `experiments/2026-12-30_completion-probe.md`. Status: planned 2026-12-31; phase A and the phase B proposal to be done
in one unattended run; Alex tests phase A afterwards.

## 1. Goal and scope

- **Phase A (build and test on the host):** the package-build script, the copy script with host tests, a workspace skeleton, and a
  probe workspace built by the package-build script, with a README of the checks for Alex.
- **Phase B (proposal only, not applied):** the Tutor text changes the layout needs, written as proposed replacement text in a
  review file. Applying them, the plugin bump and any simulation round come after Alex's review.
- **Out of scope:** any write to or read of a board drive; any change to the Exp16 experiment (its library is read from a pinned
  commit, never edited); any change to the sandbox plugin or to the auditor's test set-up (the test config folder, the test
  workspace, his VS Code profiles); commits; simulation rounds.

## 2. The layout being built (the student's Tutor workspace, beta)

```
<tutor workspace>/                  VS Code opens this folder (one root folder), as today
├── .claude/                        (exists today: the Tutor switched on, permissions; not built here)
├── .vscode/
│   ├── settings.json               editor settings for every experiment (paths into .tutor-support/)
│   └── tasks.json                  task "Copy experiment to board" (asks for the experiment's name)
├── .tutor-support/                 the one extra folder: everything the Tutor ships that the student does not edit
│   ├── board-lib/                  the shipped .mpy library (copied into each new experiment's lib/)
│   ├── editor-stubs/               CircuitPython stubs, circuitpython_typing, board/__init__.pyi of the student's board
│   ├── library-sources/            the shipped library's .py sources, for the editor only
│   ├── scripts/copy_to_board.py    the copy script
│   └── MANIFEST.json               what was built from what (commit, versions, sizes)
├── projects/
│   └── <experiment>/               self-contained: copying lib/ and code.py to the board by hand runs it
│       ├── code.py
│       ├── lib/                    the shipped .mpy files plus the experiment's own libraries (a student's own .py allowed)
│       └── .vscode/cpfiles.txt     what the copy script sends (CircuitPython Sync's manifest format)
├── records/, tutor-notes/          (exist today; not built here)
```

Naming: the one extra folder is `.tutor-support/` (not `.editor-support/` as first sketched in T12): it also holds the board
library and the copy script, which are not editor-only. Dot folders show in VS Code's Explorer; the settings hide this one folder
with `files.exclude` (to check: Pylance still reads it; if not, the probe README says so and the exclude is dropped).

Top-level `.vscode/settings.json` (beta):

```jsonc
{
  "python.languageServer": "Pylance",
  "python.analysis.stubPath": ".tutor-support/editor-stubs",
  "python.analysis.extraPaths": [".tutor-support/library-sources"],   // plus one "projects/<name>/lib" per experiment with own .py libs
  "python.analysis.ignore": [".tutor-support"],
  "python.analysis.typeCheckingMode": "basic",
  "python.analysis.diagnosticSeverityOverrides": { "reportMissingModuleSource": "none", "reportShadowedImports": "none" },
  "files.exclude": { ".tutor-support": true }
}
```

Order matters: `library-sources` comes before any experiment `lib/` in `extraPaths`, because an experiment's `lib/planetx/` holds
only `.mpy` files and could otherwise be taken as an empty namespace package (to check in the probe).

## 3. Phase A steps

1. **Read first.** T12 and DI-32 (above); the probe record § 4 (runs 1c and 2, the CircuitPython Sync reading) and § 5; the probe
   folders built so far (named in the handoff); Exp16 `scripts/sync_files_to_board.py` and `scripts/sync_lib_to_board.py` (the
   models for the copy script: drive check by `boot_out.txt`, board identity printed first, skip unchanged files by size and mtime
   with FAT's 2 s tolerance, never delete without asking, excluded names); Exp16 `.vscode/cpfiles.txt` for the manifest format.
2. **Package-build script** `tutor-build/setup-package-draft/scripts/build_package.py` (Python 3, standard library only, plus the
   `mpy-cross` binary given on the command line). Inputs: the Exp16 repository path and a commit (default `cecfb45`); the
   `mpy-cross` path; a `site-packages` folder holding `circuitpython-stubs` and `circuitpython_typing`; the board name (default
   `bpi_bit_s2`); the output folder (must not exist, or be empty). It:
   - extracts `lib/` at the commit with `git archive` (never a checkout, never the working tree), drops `__pycache__`, `.DS_Store`,
     `README.md`;
   - compiles every `.py` with `mpy-cross -O3` into `board-lib/` (same relative paths); copies the existing bundle `.mpy` files
     (`asyncio/`, `adafruit_ticks.mpy`) as they are; copies `LICENSE` files along (licensing hygiene, as Exp16 does);
   - copies the `.py` sources into `library-sources/`;
   - fills `editor-stubs/` as probe run 2 did: every `<module>-stubs` package of `circuitpython-stubs` as `<module>/` (the generic
     `board-stubs` left out), `circuitpython_typing` without `__pycache__`, and `board_definitions/<board>/__init__.pyi` as
     `board/__init__.pyi`;
   - checks: every `.py` compiled; `board-lib/` total under a limit (default 450 KB, half of the BPI-Bit-S2's free space; print the
     total and the per-package sizes); no `.py` in `board-lib/`; every compiled `.mpy` has its source in `library-sources/`;
   - writes `MANIFEST.json`: the commit, `mpy-cross --version`, the stubs version, the board, the file list with sizes, the totals.
   Fails loudly (non-zero exit, a clear message) on any check.
3. **Copy script** `tutor-build/setup-package-draft/scripts/copy_to_board.py` (Python 3, standard library only; it must run with
   the macOS system `python3`, 3.9). Usage: `python3 .tutor-support/scripts/copy_to_board.py <experiment> [--drive PATH]
   [--dry-run]`; finds the workspace from its own location (two levels up), the experiment under `projects/`. It:
   - refuses unless the drive has `boot_out.txt` (default drive `/Volumes/CIRCUITPY`; Linux and Windows drives: accept `--drive`);
     prints the board identity (the first lines of `boot_out.txt`) and the CircuitPython version first;
   - reads the experiment's `.vscode/cpfiles.txt` (CircuitPython Sync's format: `src` or `src -> dest`, `#` comments, lines starting
     with `lib/` select library entries; no `lib/` lines means the whole `lib/`); a missing manifest means `code.py` plus the whole
     `lib/`;
   - copies only files that are missing or differ (size, or mtime beyond 2 s), keeping mtimes; never copies `__pycache__`,
     `.DS_Store`, `README.md`, `*.pyc`;
   - shadow check, before copying: for every module it is about to copy, a file of the same name with the other extension (`.py`
     vs `.mpy`) in the same board folder; also a board `lib/<name>.py` or `.mpy` next to a `lib/<name>/` package it copies, and the
     reverse. It lists them all and asks once (`y` / `N`, default no) whether to remove the stale ones (the one it is not copying);
     with no answer or `N` it copies anyway and prints a warning that the listed `.py` files will load instead of the `.mpy` files;
     with `--dry-run` it only reports;
   - never deletes anything else on the board; prints a summary (copied, unchanged, removed, warnings).
   Host tests in `tutor-build/setup-package-draft/tests/` (pytest; a fake drive in a temporary folder with a `boot_out.txt`):
   refusal without `boot_out.txt`; manifest parsing (comments, arrows, `lib/` lines, no manifest); skip unchanged; the shadow cases
   (same folder, package vs module, both directions) with answers `y`, `N` and no answer; `--dry-run` writes nothing; nothing outside
   the listed files is touched. Run with the auditor's CircuitPython venv `pytest` (named in the handoff).
4. **Workspace skeleton** `tutor-build/setup-package-draft/workspace-skeleton/`: `.vscode/settings.json` (above, without
   experiment entries), `.vscode/tasks.json` with a task "Copy experiment to board" (an `${input:experiment}` prompt; runs the copy
   script with the workspace's `python3`), and a template experiment `projects/_new-experiment/` (`code.py` with a two-line hello,
   `.vscode/cpfiles.txt` with `code.py`). The package-build script copies the skeleton into its output.
5. **Probe** `BetaLayoutProbe` (folder named in the handoff), built by running `build_package.py` (never by hand), then two
   experiments added as the Tutor would add them (a short helper in the package draft, `scripts/new_experiment.py <name>`, which
   copies the template folder and `board-lib/` into `projects/<name>/lib/`):
   - `projects/hello-motor/`: the completion-probe `code.py` (the run-2 version: `motor.trun` typo kept, `time.sleep` in async
     kept), shipped library only;
   - `projects/own-lib/`: a `code.py` that imports a student's own `lib/greeting.py` (one function with a docstring) and the shipped
     `display`; its `lib/` path added to the top-level `extraPaths` after `library-sources`.
   A `README.md` in the probe with the checks below and blank result cells.
6. **Host verification before handing over:** the tests pass; `build_package.py` runs clean twice into fresh folders and gives
   identical `MANIFEST.json` file lists; `copy_to_board.py hello-motor --drive <fake drive> --dry-run` and a real run against a fake
   drive seeded with Exp16-style `.py` files (the shadow prompt answered `y` by the test harness) behave as specified; the probe's
   `board-lib/` total is printed; `python3 -m py_compile` on both scripts with the system `python3` (3.9).

## 4. Alex's check in the morning (written into the probe README)

1. **Editor (about 5 minutes):** open `BetaLayoutProbe` in VS Code (the auditor's normal profile is fine), pick `/usr/bin/python3`
   as interpreter, open `projects/hello-motor/code.py`: `motor.` lists the methods; hovering `turn` shows its docstring;
   `Emojis.` lists the emojis; `board.` lists `BUTTON_A`; `motor.trun` is underlined; Cmd-click on `turn` opens
   `.tutor-support/library-sources/planetx/motor.py`. Open `projects/own-lib/code.py`: hovering `greeting.hello` shows its
   docstring. The Explorer shows `.vscode/` and hides `.tutor-support/`. The Problems panel shows only the deliberate errors.
2. **Board (about 5 minutes; a board whose `lib/` may be replaced):** run the task "Copy experiment to board" with `hello-motor`
   (or the command line in the README); the board identity is printed; the shadow list names the old `.py` files (if the board
   has Exp16's `.py` library); answer `y`; the board's `lib/` then holds `.mpy` files only, `code.py` is the experiment's, and
   the program runs (it shows an icon; the motor turns: the probe `code.py` may need its typo line commented out to run, the README
   says how). Run the task again: everything reported unchanged.
3. **Optional, two minutes:** put a `.py` and an `.mpy` of one small module on the board, each printing a different line on
   import, to confirm which one CircuitPython loads (the README gives the two files).

## 5. Phase B proposal (not applied)

A review file `tutor-build/beta-layout-tutor-text-proposal.md`: for each place, the current text (quoted), the proposed text, and
why. Places to cover (find them by search in the repo drafts and the sandbox plugin; quote both copies where they differ):
- the learning path's board set-up step R0 ("copy the Exp16 `lib/` onto `CIRCUITPY/lib/`"): the library now comes per
  experiment, through the copy script;
- the onboarding steps O0 / O1 and wherever the Tutor creates files in `projects/`: one subfolder per experiment, made with the
  template (to-do T7's observation: the Tutor told a student to put files straight into `projects/`);
- the copy and tool lines (CircuitPython Sync reads `cpfiles.txt`; the Exp16 scripts): the copy script and the task, the shadow
  warning, CircuitPython Sync only for a single-folder window;
- the domain sheet's lines on copying and on `lib/` (the "Check: `lib/` holds ..." line);
- the auditor install guide and set-up notes, where they describe the workspace template.
Mark each proposal with what it depends on (the probe check passing). Do not edit the drafts, the plugin or the templates.

## 6. Rules for the run

- No board access of any kind (no read, no write, no listing of `/Volumes`).
- The Exp16 experiment is read only, and its library only at the pinned commit through `git archive` / `git show`.
- New files only in `tutor-build/setup-package-draft/`, the review file of § 5, the probe folder and the run's notes folder named
  in the handoff; plus the records listed in § 7. Committed files hold no absolute machine paths (the scripts take paths as
  arguments; machine paths appear only in the handoff and in the probe's README).
- Build output (compiled `.mpy`, stubs, bundle files) never goes into the repo: third-party files and build artefacts stay in the
  probe folder.
- No deletes; to replace an earlier attempt, build into a new folder name.
- No commits; no change to the sandbox plugin, the test config folder, the test workspace or any VS Code settings.
- Code style: Python 3.9-compatible; comments and docstrings in plain English, current state only, lines up to about 150
  characters; docstring code examples between Markdown fences.

## 7. Records to update at the end

- T12: a status line (phase A built, the probe's place, the checks pending); the layout name `.tutor-support/`.
- `LOG.md`: an entry (newest first) with what was built, the test results, the build's `MANIFEST.json` totals.
- `STATE.md` next step 2b: what is ready for Alex.
- A short report for Alex in the run's notes folder: what was built, what passed, what could not be done and why, what he should
  check first.
