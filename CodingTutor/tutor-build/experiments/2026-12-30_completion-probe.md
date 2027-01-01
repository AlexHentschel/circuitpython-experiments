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

### Background: how the CircuitPython Sync extension handles stubs and libraries (read 2026-12-31)

Source: the extension's own code, `padgettholdings.circuitpythonsync` 2.2.4 (installed in the auditor's Cursor only, not in his
VS Code), `dist/extension.js` and `package.json`; read, not run.

- **CircuitPython stubs:** "CP Install or Update Libraries and Stubs" downloads the `circuitpython-stubs` release for the set
  CircuitPython version from PyPI and unpacks it into the extension's global storage, outside the project (on the auditor's
  machine: Cursor's `User/globalStorage/padgettholdings.circuitpythonsync/stubs/circuitpython_stubs-10.1.3`). It then adds that
  folder's absolute path to the workspace setting `python.analysis.extraPaths` (in Cursor `cursorpyright.analysis.extraPaths` and
  `python.autoComplete.extraPaths`; in VSCodium `basedpyright.analysis.extraPaths`), merged with the entries already there.
- **Board pins:** "CP Select Board" copies `board_definitions/<board>/__init__.pyi` to `board.pyi` in the same folder and adds
  that folder to `extraPaths`, so `import board` finds the board's pins (the same effect as the probe's `typings/board/`).
- **Bundle libraries:** it downloads both Adafruit bundles (`.py` and `<version>.x-mpy`) into a `libArchive/` folder in the
  project; the `.mpy` builds of the chosen libraries (with their dependencies) go into the project's `lib/`; their `.py` sources
  go into `libArchive/libstubs/`, which it adds to `extraPaths`. The same two-folder split as the proposal in to-do T12.
- **The lib folder** is the project's top-level folder named `lib` (any letter case); there is no setting for another name.
- **"CP Copy Libs to Board":** copies the `lib/...` entries listed in the manifest `.vscode/cpfiles.txt` (lines starting with
  `lib/`); with none listed, the whole `lib/` folder after a warning. It does not compile: the code never calls `mpy-cross`.
- **Risks for our library, to check before students use the extension:** "CP Select Libraries" lists every entry of `lib/`
  (ours as version "unknown") and deletes from `lib/` an entry the student deselects; the library update treats every entry
  of `lib/` as a bundle library, so our `planetx`, `display`, `buttons`, `leds` may give an error or be skipped (not tested).
- **Where in the code** (minified, so by string and method name): settings keys `python.analysis.extraPaths`,
  `cursorpyright.analysis.extraPaths`, `basedpyright.analysis.extraPaths`; stub download from `https://pypi.org/pypi/circuitpython-stubs/json`
  into `globalStorageUri/stubs` (method `installStubs`, folder renamed `circuitpython-stubs*` to `circuitpython_stubs*`); board file
  in method `createBoardStubExtraPath` (copies `<board>/__init__.pyi` to `<board>/board.pyi`, returns the folder); libraries in
  method `updateLibraries` (bundle name `adafruit-circuitpython-bundle`, archive folder `libArchive`, editor folder `libstubs`,
  release URL `https://github.com/adafruit/Adafruit_CircuitPython_Bundle/releases/download`); the lib folder in function `Cb`
  (top-level folder named `lib`); manifest lines in the `cpfiles.txt` parser (`startsWith("lib/")` marks a lib entry); messages
  "WARNING! Entire lib folder will be copied, continue?" and "No lib folders/files selected, entire lib folder will be copied,
  continue?". The extension's README only says Pylance is "augmented by library and board stub definitions". Repository:
  `https://github.com/padgettholdings/circuitpythonsync` (not read).
- **Why `board.pyi`:** the extension puts its stub folder on `extraPaths`, where `board_definitions/<board>/__init__.pyi` would be
  found as a module named after the board, not as `board`; a `board.pyi` file in that folder, with the folder on `extraPaths`, is
  found as `board`. The probe's `typings/board/__init__.pyi` is the same thing in package form (`typings/` is Pylance's stub
  folder): nothing is missing. Why the stubs live outside the project (inferred, not stated in the code): one download per
  CircuitPython version for all projects, and a switch of version or board only rewrites the paths.

## 5. Decisions and open points

- **Editor set-up for students:** the self-contained workspace of run 2 (the library's `.py` sources, the CircuitPython stubs and
  the board's pin file inside the workspace; no Python environment needed for the editor). The student layout, the deployment and
  the open checks: to-do T12 in `../../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md`; Alex's requirements:
  `../DESIGN-INPUTS.md` DI-32.
- VS Code replaces, not merges, a `python.analysis.extraPaths` list set at a deeper level: one settings file must list every path.
- **`Emojis` / `Arrows` completion** needed the names written out in code. Done 2026-12-31 with the auditor's go-ahead: Exp16
  `lib/display/icon_sets.py` (committed in `cecfb45`), checked against `EMOJI_NAMES` / `ARROW_NAMES` by the host test
  `test_icon_namespace_matches_the_name_list` in `tests/test_display_core_host.py`. Board cost: `core.mpy` 7625 B before, `core.mpy`
  7320 B plus `icon_sets.mpy` 1143 B after (+838 B; the names are stored there as well as in the name tuples of `icons.mpy`); a cut-down
  estimate had given +300 B. The auditor: the drive has slightly over 900 KB free, shared with student code and further libraries;
  the cost is acceptable. Considered and not taken: an editor-only `.pyi` stub listing the names (no board cost, one more file to ship).
- **Docstring code examples** are Markdown-fenced (§ 4, run 1): VS Code renders indented reStructuredText blocks as plain text.
- **Not pursued:** shipping the library as `.pyi` stubs instead of `.py` sources (signatures and docstrings only, for example from
  mypy's `stubgen --include-docstrings`). Gains: a smaller folder, no implementation in the workspace. Costs: Cmd-click opens the stub,
  so a curious student cannot see how a call works; a generator step on every library change; a stale stub shows wrong pop-ups.
- Ruff as a recommended extension for students (it flags blocking calls in async code): a candidate for the set-up help (T5).
- Status: `evidence-supported` (run 1c with the Python environment, run 2 self-contained: all checks pass on the auditor's
  machine; one machine, one VS Code and Pylance version).
