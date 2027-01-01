# Python environments for the Tutor: overview and index

Holds: the two Python virtual environments (VEs) the Tutor works with, the pip-installable package lists for them, the rules for
requesting and installing packages, and an index of the files that explain each package. Audience: the Tutor and AI agents building
it (not for humans: the short human note is `PYTHON-ENVIRONMENT_auditor-note.md`, the step-by-step set-up `vs-code_setup.md`, both in this folder). Read when: a student's goal might need a Python tool, the
student asks what is installed, or the Tutor considers requesting a package. Status: draft, **not integrated into the Tutor**
(2026-12-31). Evidence: lists installed and run in scratch VEs on macOS 27.3 (Apple silicon), Python 3.13.11, 3.14.7 and, for the student beta, 3.14.10 from Miniconda 26.10.0
(core and testing lists; `evidence-supported`); Windows, Linux, Intel Macs, Python 3.10 to 3.12 and any board run are `unverified`.

## 1. The two VEs

**Why Miniconda is the base interpreter (design decision of the developer, DI-33, 2026-12-31).** Miniconda is used as a small, portable,
stand-alone Python interpreter that stays fixed and sits outside the system-managed tools. That is deliberate: Python versions stay clearly
pinned and are not updated automatically, because automatic updates are a frequent source of breakage and new incompatibilities. Read it
as a decision, not as something to modernize. Consequences: the VEs are plain `python -m venv` environments made from that interpreter
(`conda` environments and `conda update` are not used); Apple's Command Line Tools Python and any package manager's Python are not a VE
base; a new Python version means a new Miniconda folder and a new VE named with that version.

| VE (folder name) | Purpose | Created | Packages |
|---|---|---|---|
| `CircuitPython_<python version>_VsCode`, for example `CircuitPython_3.14_VsCode` (the number is the Python version, not CircuitPython's) | everything the student's CircuitPython work needs on the computer: editor stubs, serial console, library installer | at set-up, after the student's yes | core list; optional groups `testing`, `lint-format`, `plotting` on request |
| `MicroControllers` | tools that are large or for chips and circuits, kept apart from the student VE | on demand only, after a yes | core list, then the groups it needs: `esp-flashing`, `circuit-drawing`, `numerics` (and any student group) |

- Folders live in `~/Development/Python/PythonVEs/`; Miniconda (the source of the Python interpreter) in `~/Development/Python/PythonDistros/<name>`.
  Creation steps: `vs-code_setup.md`.
- The VE belongs to the computer: nothing in it is copied to the board. The board's libraries live in each experiment's `lib/` folder.
- Python floor: **3.10** (`circup` needs it); **3.12 or newer recommended** (the newest numpy and scipy need it). The Python that Apple's
  Command Line Tools provide (3.9.6 on the developer's Mac) is too old: never base a VE on it.
- A VE is disposable and reproducible: when the Python version changes, create a new VE and install the lists again; keep the old VE
  until the student agrees to remove it (removing a VE is a destructive step: a specific yes for that folder).
- One interpreter per VS Code window: select the student VE for the CircuitPython experiments. The `MicroControllers` tools are run
  from a terminal by their full path (`~/Development/Python/PythonVEs/MicroControllers/bin/python -m ...`); the editor need not select it.

## 2. Package lists (in `python-packages/`)

All files are plain `pip` requirement files: install with `<VE>/bin/python -m pip install -r <file>`.

| File | Contents | Goes into | Digest |
|---|---|---|---|
| `ve-core_default.txt` | `circuitpython-stubs==10.3.2`, `pyserial`, `circup`, `pytest`, `pytest-asyncio` | both VEs | `ve-core_default.md` |
| `ve-core_default_no-deps.txt` | `adafruit-circuitpython-typing`, `typing_extensions`: install with `--no-deps` (the typing package requires Blinka, which must stay out) | both VEs, after the line above | `ve-core_default.md` |
| `ve-optional_testing.txt` | `coverage` | student VE or `MicroControllers`, on request | `ve-optional.md` |
| `ve-optional_lint-format.txt` | `ruff` (command line) | either, on request | `ve-optional.md` |
| `ve-optional_plotting.txt` | `numpy`, `matplotlib` (118 MB) | either, on request | `ve-optional.md` |
| `ve-optional_numerics.txt` | plotting, `pandas`, `scipy` (298 MB) | `MicroControllers`, on request | `ve-optional.md` |
| `ve-optional_esp-flashing.txt` | `esptool` (38 MB, GPL-2.0-or-later) | `MicroControllers`, on request | `ve-optional.md` |
| `ve-optional_circuit-drawing.txt` | `schemdraw` (2 MB) | `MicroControllers`, on request | `ve-optional.md` |
| `tested-versions.md` | the release each unpinned package resolved to on 2026-12-31 (information, not enforced) | read when a tool behaves differently from its digest | |
| `aux_circup-into-project-lib.md` | checked recipe: `circup` into an experiment's own `lib/` folder, never onto a board | read when a library outside the shipped set is needed | |
| `aux_not-expected-packages.md` | what is not installed and why (Blinka chain, Jupyter, Black, ...) | read when a guide suggests one of them | |
| `developer-snapshots/` | the developer's two VEs as they were on 2026-12-31 (full and curated lists) | rebuilding them; not the Tutor's expectation | `developer-snapshots/developer-snapshots.md` |

Measured size of the core set: about 28 MB on top of an empty VE. Install the core set in this order:

```
<VE>/bin/python -m pip install -r ve-core_default.txt
<VE>/bin/python -m pip install --no-deps -r ve-core_default_no-deps.txt
```

`pip check` then lists three unmet requirements of the typing package: expected.

## 3. Rules for the Tutor

Derived from the design input on installs (DI-17: ask first, install nothing unasked, no destructive step without a specific grant).

1. **The VE exists only if the student said yes to one.** Do not assume the core set is installed: look first. The Tutor's pre-approved
   read-only check is a plain `ls` of the environments folder; to see the packages, ask the student to run
   `<VE>/bin/python -m pip list` and paste the output, or ask permission to run it (it is not among the pre-approved command forms).
2. **Before any install**, say in one line what it adds, into which VE, and about how large it is; wait for a plain yes. "Maybe", "idk"
   or silence is not a yes; a yes to one package is not a yes to the next. A yes to the VE is not a yes to its packages.
3. **Reach for a listed group first.** If a student's goal fits one of the optional groups, offer that group (`ve-optional.md` says when
   and what it cannot do). The learning path uses none of them: each is a response to the student's own idea.
4. **For a package on no list:** read its current PyPI page and documentation (tools change; this folder is a starting point, not the
   last word): what it does, the licence, the Python versions, the maintainers' activity, the size. Look at the dependency list
   before installing: `<VE>/bin/python -m pip install --dry-run <package>` prints what would be installed and changes nothing. Refuse
   anything that brings a package on `aux_not-expected-packages.md`.
5. **Install with the VE's own Python only:** `<VE>/bin/python -m pip install ...`. Never `sudo`, never `--user`, never
   `--break-system-packages`, never into the Miniconda base or the system Python, never on another account's behalf.
6. **Libraries for the board are not Python packages.** They are installed with `circup` into the experiment's `lib/` folder with
   `--path` (`python-packages/aux_circup-into-project-lib.md`); `pip install adafruit-circuitpython-<name>` is never the way.
7. **Commands that write or erase on the board's chip** (everything in `esp-flashing` that flashes or erases) need a specific go-ahead for
   that exact command, after saying what it overwrites (`ve-optional.md` § esp-flashing).
8. **After an install**, note the package, version, date and the student's reason where the Tutor keeps notes on the student's computer.
   Removing a package or a VE needs a yes as well.

## 4. Reading order

| Need | Read |
|---|---|
| what is normally installed and what each package does | `python-packages/ve-core_default.md` |
| a student's idea needs more (testing, plots, flashing, diagrams) | `python-packages/ve-optional.md` |
| a library for the board, outside the shipped set | `python-packages/aux_circup-into-project-lib.md` |
| a guide or search result says "pip install ..." and the name is unfamiliar | `python-packages/aux_not-expected-packages.md`, then rule 4 above |
| creating the VE, the editor interpreter, the Miniconda location | `vs-code_setup.md` |
| the developer's own environments, or rebuilding them | `python-packages/developer-snapshots/developer-snapshots.md` |

## 5. Keeping the lists true

- `circuitpython-stubs` is the only pinned package (10.3.2 today, following the CircuitPython version); raise the pin together with the recommended
  CircuitPython version. All other packages take the newest release (Alex, 2026-12-31); their last tested versions are in `python-packages/tested-versions.md`.
- Versions named in the digests are the ones tested on 2026-12-31 (information, not enforced). After raising the pin, or when a tool's flags matter (circup's `--path`
  recipe, esptool command names), repeat the check: a fresh VE from a supported Python, `pip install` of the lists, one import each,
  `circup --path <empty folder> --board-id bpi_bit_s2 --cpy-version <version> install adafruit_ticks`, sizes with `du`.
- A package on an optional list is checked for its Python floor and licence before it is offered; a GPL-licensed tool is installed by the
  student's own pip and never copied into a Tutor package.

## 6. Decisions (made and open)

1. **Decided (Alex, 2026-12-31):** `circup` is in the core set (small, the standard Adafruit tool, and a student's first Adafruit library
   otherwise costs a round trip; the risk of writing to a board is handled by rule 6 and the `--path` recipe).
   **Decided (Alex, 2026-12-31):** `pytest` and `pytest-asyncio` are in the core set, so the Tutor can answer a question with a quick test or
   timing and report the measured result. Maintaining a test suite for the student's code is out of scope for the Tutor; `coverage`
   (useful only with a suite) stays in the optional testing group. See `python-packages/ve-core_default.md` for the limits and the
   `code.py` pitfall.
2. **Decided (Alex, 2026-12-31):** the student beta uses the newest Miniconda of that day, Python 3.14.10 (Miniconda 26.10.0, folder
   `Miniconda_python3.14_26.10.0`, VE `CircuitPython_3.14_VsCode`). Students on 3.10 to 3.12 should work but were not run.
3. `numerics` (298 MB) is assigned to `MicroControllers` only; `plotting` (118 MB) may go into the student VE.
4. How the Tutor ships this later (an on-demand card, the skill set, `REFERENCES.md` entries for the package pages) is not decided; the
   files here are written to be read as they are.
