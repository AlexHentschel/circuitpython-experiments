# Experiment 2026-12-30: completion and documentation pop-ups for the Exp16 library in VS Code (to-do T12)

Holds: the probe that checks whether a student's VS Code shows completion lists and docstring pop-ups for the Exp16 library
while the board runs compiled `.mpy` files; set-up, criteria written before the run, results, decisions, next steps. Newest
results at the end of § 4. Read when: building the student's set-up package, or changing how the library is shipped.
To-do: `../../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` T12; set-up notes: `../setup-package-notes.md` § 4 item 7.

## 1. Question and background

- **Question:** with the `.py` sources of the library in the student's workspace as an editor reference, and the CircuitPython
  stubs in a Python environment, does VS Code (Pylance) give completion, hover docstrings, go-to-definition and error underlining
  for `planetx`, `display`, `buttons` and the CircuitPython modules?
- **Why it matters (the auditor, 2026-12-30):** students learn the library from its docstrings in the editor; the board runs
  `mpy-cross` builds, which carry no docstrings and which the editor cannot read.
- **Not in this probe:** the `.mpy` build and copy step, and what the board does when a `.py` and an `.mpy` of the same name
  are both present (a later step of T12).

## 2. Set-up (reproducibility)

- **Date:** 2026-12-30. **Host:** VS Code 1.151.1 (macOS), extensions from the shared extensions folder: Python
  (`ms-python.python`) 2026.14.0, Pylance (`ms-python.vscode-pylance`) 2026.4.1; the CircuitPython extension
  (`wmerkens.vscode-circuitpython-v2`) 0.3.4 is installed but not used by the probe's settings.
- **Python environment:** the auditor's dedicated environment for CircuitPython work (Python 3.13.11) with `circuitpython-stubs`
  10.3.0 (matches the board's CircuitPython 10.3.0).
- **Library copy:** the `.py` files of Exp16 `lib/` (22 files: `planetx/`, `display/`, `buttons.py`, `leds.py`) from the working tree
  on top of commit `bfa43e4` (`lib/planetx/motor.py` SHA-256 starts `7f85640fa299f36e`; it had uncommitted edits at copy time).
  Left out on purpose: the vendored `asyncio/` and `adafruit_ticks.mpy` (compiled; the editor cannot read them, and an `asyncio`
  package without `.py` files on the search path could hide the editor's own `asyncio` knowledge) and `__pycache__/`.
- **Probe folder** (outside every repository, on the auditor's machine, in the folder for test additions beside the Tutor test set-up): `lib/` (the copy), `projects/hello-motor/code.py` (a short
  student-style program that uses each library, with one deliberate typo `motor.trun`), `README.md` (the checks below), and
  `.vscode/settings.json`:
  - `"python.languageServer": "Pylance"`;
  - `"python.defaultInterpreterPath"`: the environment above (an absolute, machine-specific path; the student set-up needs a
    different way, see § 5);
  - `"python.analysis.extraPaths": ["lib"]` (workspace-relative);
  - `"python.analysis.typeCheckingMode": "basic"`; `reportMissingModuleSource` and `reportShadowedImports` off (as in the auditor's
    own CircuitPython workspace).
- **Predicted risk (before the run):** `display/__init__.py` re-exports `display`, `Emojis`, `Token` and others only when
  `sys.implementation.name == "circuitpython"`, held in a runtime flag `_HAS_HARDWARE`. Static analysis cannot evaluate that flag,
  so Pylance may report `display` / `Emojis` as possibly unbound or give no pop-up for `show_icon`.

## 3. Pass criteria (written before the run)

Pass: checks 1 to 8 and 10 show the expected result, and check 9 lists no unresolved import. Checks (line numbers of `code.py`):

| # | Check | Expected |
|---|---|---|
| 1 | Hover `PlanetXSmartMotor` (line 11) | the class docstring |
| 2 | Type `motor.` inside `main` | `turn`, `go_to`, `set_zero`, `start`, `stop`, `angle`, ... |
| 3 | Hover `turn` (line 19) | signature and docstring (speed 8-100, the start check) |
| 4 | Hover `was_completed` (line 20) | the Token docstring |
| 5 | Hover `show_icon` (line 18); type `Emojis.` | the docstring; the emoji names |
| 6 | Type `buttons.button_a.` | `on_pressed` and the other button calls |
| 7 | Hover `board`; type `board.` (line 25) | CircuitPython `board` names from the stubs |
| 8 | `motor.trun` (line 24) | underlined: no attribute `trun` |
| 9 | Problems panel | no unresolved imports; anything else noted |
| 10 | Cmd-click `turn` | opens `lib/planetx/motor.py` at `turn` |

## 4. Runs and results

### Run 1 (2026-12-30/31, the auditor at the keyboard): runs 1, 1b, 1c; all checks pass in 1c

- Observation (in progress): in `lib/buttons.py` line 144, `from sys import print_exception` is flagged "\"print_exception\" is
  unknown import symbol"; Cursor shows no error on the same line. Cause (checked in the files): `sys` resolves to the standard
  library stubs bundled with Pylance (CPython's `sys`, which has no `print_exception`); neither `circuitpython-stubs` 10.3.0 nor the
  CircuitPython extension's stubs define `sys` (both define only `traceback.print_exception`). The CircuitPython Sync extension
  provides no stubs, so it is not the cause. Cursor uses its own Python language server with other default diagnostics (not checked
  further). The line is valid at run time (the `try` / `except ImportError` picks the board's or CPython's version).
- Change for run 1b (applied while the auditor was testing): `"python.analysis.ignore": ["lib"]` in the probe's settings: Pylance
  still reads `lib/` for completion and pop-ups but shows no diagnostics for its files. Rationale: the student does not edit the
  library; its warnings would only confuse. To check: the error disappears, and checks 1 to 10 still pass.

Set up and handed over; results to be entered here per check (yes / no / what was shown), with the interpreter that VS Code
actually used and any step that was needed beyond the README.

- Observation (the auditor): code examples in docstrings written as indented blocks (reStructuredText style) render as plain
  text in the VS Code pop-up and break the formatting after them; Markdown fences (```) render correctly (as in `planetx/motor.py`).
  Fixed 2026-12-30 with the auditor's go-ahead: 29 examples fenced in 9 library files (`buttons.py`, `leds.py`, `display/core.py`,
  `display/geometry.py`, `display/bitmap_codec.py`, `planetx/light.py`, `planetx/button.py`, `planetx/crash.py`,
  `planetx/direction.py`); found by seven Haiku scans plus a script cross-check (both agreed); `motor.py`, `neopixel.py`,
  `ports.py`, `i2c.py`, `icons.py`, `text_layout.py` were already fenced or have none. Not fenced (not code): ASCII diagrams in
  maintainer docstrings (`display/core.py` `_render_window`, `display/geometry.py`) and the glyph record layout in the font files.
  Host suite 1668 passed; `mpy-cross` 10.3.0 compiles every edited file. The probe's `lib/` copy got the 9 files.
- Result (the auditor, run 1b, Problems panel): two Pylance errors in `code.py`, nothing else reported.
  - Line 24 `motor.trun`: "Cannot access attribute "trun" for class "PlanetXSmartMotor"". Check 8 passes; it also shows that
    Pylance resolved the class from `lib/` (check 9, no unresolved import reported).
  - Line 25 `board.BUTTON_A`: ""BUTTON_A" is not a known attribute of module "board"". Cause (checked in the files):
    `circuitpython-stubs` installs a generic `board-stubs/__init__.pyi` (only `board_id`, `I2C()`, `SPI()`, ...); the pins of each
    board ship separately under `board_definitions/<board>/__init__.pyi`, and `bpi_bit_s2` there defines `BUTTON_A` (GPIO38),
    `BUTTON_B`, `BUZZER`, `NEOPIXEL`, `LED`, ... The package's tool `circuitpython_setboard bpi_bit_s2` would copy the board's file over
    the generic one inside the shared Python environment (not done: that changes the environment for every project).
    Change for run 1c: the board file copied into the probe as `typings/board/__init__.pyi` (Pylance's default stub folder is
    `typings/` in the workspace, and it takes precedence over installed stubs). To check: the error disappears, and `board.` lists
    the BPI-Bit-S2 pins (check 7 now expects the board's pin names, not the generic ones).
  - Run 1c (the auditor, after the window reload): the `BUTTON_A` error is gone; `board.` completion lists many names and
    offers `BUTTON_A` and `BUTTON_B`: the board's pin file is used. Check 7 passes.
  - Run 1c, the other checks (the auditor): hovers on `PlanetXSmartMotor`, `turn`, `was_completed` and `show_icon` show their
    docstrings (checks 1, 3, 4, 5); `motor.` and `buttons.button_a.` list the right methods (2, 6); Cmd-click on `turn` opens
    `lib/planetx/motor.py` (10). Interpreter in the status bar: `CircuitPython_3.13_VsCode (3.13.11)`. With checks 7, 8 and 9 above:
    all 10 pass, except the second half of check 5:
  - `Emojis.` lists only the generic object members (`__class__`, ...), no emoji names. Cause (checked in the files):
    `display/core.py` builds `Emojis` and `Arrows` at import time (`_build_icon_namespace`: `type(...)` plus `setattr` per name
    from `EMOJI_NAMES` / `ARROW_NAMES` in `icons.py`), so a static analyser cannot see the names. The only such spot in the Exp16
    `lib/` (searched for `setattr(`, `= type(`, `globals()[`). Check 5 fails in part. A fix is a library change (open point below).
  - Ruff (installed by the auditor) reports line 22 `time.sleep(1)` inside `async def main`: "Async functions should not call
    `time.sleep`". Correct: it blocks every other task for a second; the probe should have used `await asyncio.sleep(1)`. Kept as is,
    as a further check that a linter catches a classic student mistake.

### Run 2 (2026-12-31, the auditor at the keyboard): self-contained workspace, all checks pass

- Question: do checks 1 to 10 pass with no Python environment holding the stubs? Folder `CompletionProbe2` next to the first probe
  (outside the repo): `lib/`, `projects/`, `typings/board/` as in run 1c; plus `typings/<module>/` for each of the 121
  `<module>-stubs` packages of `circuitpython-stubs` 10.3.0 (the generic `board-stubs` left out) and `circuitpython_typing` (from
  `adafruit-circuitpython-typing` 1.12.3, without `__pycache__`): 1.0 MB in all. Settings: no interpreter path,
  `"python.analysis.stubPath": "typings"` (the default, written out), `ignore: ["lib", "typings"]`. The auditor selects a plain
  Python without the stubs (Homebrew 3.14 or the system's 3.9).
- Result (the auditor): interpreter `/usr/bin/python3`, status bar "Python 3.9.6"; checks 1 to 10 as expected, `Emojis.` completion
  included (the written-out classes in `icon_sets.py`). No step beyond the README.
- Expected side effect: nine of the stub modules share a name with a CPython standard module (`atexit`, `codeop`, `getpass`,
  `hashlib`, `ipaddress`, `locale`, `traceback`, `warnings`, `zlib`); `typings/` takes precedence, so the editor shows the
  CircuitPython version, which is the one the board has.
- Comparison asked by the auditor (not built): shipping `.pyi` stubs of the library instead of its `.py` sources (§ 5).

- Fixed in passing: the design note dropped from the old `Emojis` / `Arrows` comment (the bulk arrays keep the slots in a fixed order,
  they do not share bytes) is back, in the `icon_sets.py` docstring.

## 5. Open points and decisions

- The student set-up cannot use an absolute interpreter path: options are the Tutor's dedicated Python environment selected once
  ("Python: Select Interpreter", remembered per workspace), or stubs placed in the workspace and listed in `extraPaths` (no
  environment needed). To decide after run 1.
- VS Code replaces, not merges, a `python.analysis.extraPaths` list set at a deeper level: the student's workspace must have one
  settings file that lists every path.
- If the predicted risk shows: an editor-only fix in `display/__init__.py` (for example a `TYPE_CHECKING` import of the same
  names), to propose to the library's maintainer; not changed here.
- `Emojis.` / `Arrows.` completion: needs the names written out in the code, for example explicit classes in `display/core.py`
  (`class Emojis:` with `HEART = ...` per name) and a host test that checks them against `EMOJI_NAMES` / `ARROW_NAMES`, so the two
  lists cannot drift. Library change: the auditor's go-ahead needed; not changed.
  Board cost, measured on a cut-down copy (scratch modules, `mpy-cross` 10.3.0 `-O3`; icon bytes and `Icon` stubbed): the loop
  version with its two name tuples 823 B, an explicit-class version without the tuples 1126 B, so about 300 B more in the `.mpy`
  file on the board; with the name tuples also kept, a little more. RAM after import: not measured; the class contents are the same
  either way, and the class-building code is discarded once the module has loaded. Editor-only alternative, with no cost on the board:
  a `.pyi` stub that lists the names, shipped in the workspace and not copied to the board (the same host-test guard).
  The auditor (2026-12-31): the board's drive has slightly over 900 KB free, to be shared by student code and further libraries;
  the 300 B extra of the explicit classes is acceptable.
  Applied 2026-12-31 (the auditor's go-ahead): `Emojis` / `Arrows` written out in Exp16 `lib/display/core.py`, host test
  `test_icon_namespace_matches_the_name_list` in `tests/test_display_core_host.py`; suite 1684 passed. Real compiled size: `core.mpy`
  7625 -> 8414 B (+789 B, more than the cut-down estimate: the names are now stored in `core.mpy` as well as in `icons.mpy`'s name
  tuples). Then moved, at the auditor's choice, into a new file `lib/display/icon_sets.py` (`core.mpy` 7320 B + `icon_sets.mpy`
  1143 B, against 7625 B before: +838 B in all). The probe's `lib/display/` got `core.py`, `icon_sets.py`, `icons.py`,
  `__init__.py`; check 5b (`Emojis.` completion) to re-run.
- The student's workspace needs the board's pin stub: a `typings/board/__init__.pyi` copied from `board_definitions/<board>/`
  for the student's board (ships with the workspace, needs no change to any Python environment). To confirm in run 1c.
- Ruff as a recommended extension for students (it flags blocking calls in async code): a candidate for the set-up help (T5).
- Library as `.pyi` stubs in `typings/` instead of `.py` sources in `lib/` (compared, not built): each module becomes signatures
  plus docstrings, no bodies (generated, for example with mypy's `stubgen --include-docstrings`, then checked). Gains: no library code
  in the workspace, a smaller folder, the student cannot open the implementation by accident. Costs: Cmd-click opens the stub, not
  the code (a curious student cannot look at how a call works); a generator step on every library change; a stub that
  drifts from the code shows wrong pop-ups; `Emojis` would still need its names written out in the stub. Not pursued unless run 2
  shows a reason.
- Status: `evidence-supported` (run 1c with the Python environment, run 2 self-contained: all checks pass on the auditor's machine;
  one machine, one VS Code and Pylance version). Decision for the student set-up: the self-contained workspace of run 2 (no Python
  environment needed for the editor). Next: the student
  set-up without machine-specific paths (first point of this section), then one probe of that set-up.
