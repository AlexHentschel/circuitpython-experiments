# Optional package groups: what the Tutor may offer on demand

Holds: the optional groups (one `ve-optional_<group>.txt` file each): what a group is for, when to offer it, its cost and limits,
references. Read when: a student's goal might need a package that is not in the core set (`ve-core_default.md`). Rules for asking and
installing: `../PYTHON-ENVIRONMENTS_OVERVIEW.md` § 3. Status: draft, not integrated into the Tutor (2026-12-31).

Sources: PyPI metadata and tool output from scratch environments (2026-12-31); the linked documentation; the Exp16 repository [Exp16] (host
test set-up); the board page [CP-BPI-Bit-S2] (keys in `CodingTutor/REFERENCES.md`). Evidence: every group installed and imported or run on macOS
27.3 (Apple silicon) with Python 3.13.11 and 3.14.7 (`evidence-supported`); no board, Windows, Linux or Python below 3.13 involved
(`unverified`). "Learning path" below means the Tutor's current Exp16 learning path: none of these groups is used by it today, so each is
a response to a student's own idea or question, never a prerequisite.

## Which group where

| Group (file) | Student VE `CircuitPython_<py>_VsCode` | `MicroControllers` VE | Added size | Python |
|---|---|---|---|---|
| testing (`ve-optional_testing.txt`: `coverage`) | on request | on request | 2 MB | 3.11+ |
| lint-format (`ve-optional_lint-format.txt`) | on request | on request | 21 MB | any tested |
| plotting (`ve-optional_plotting.txt`) | on request | on request | 118 MB | 3.12+ for the newest numpy |
| numerics (`ve-optional_numerics.txt`, includes plotting) | no (use a larger VE) | on request | 298 MB | 3.12+ |
| esp-flashing (`ve-optional_esp-flashing.txt`) | no | on request | 38 MB | 3.10+ |
| circuit-drawing (`ve-optional_circuit-drawing.txt`) | no | on request | 2 MB | 3.9+ |

"On request" means the student asked for the capability or agreed to the Tutor's one-line offer; install nothing before a plain yes
(DI-17). A group may be installed into either VE; the table says where it is expected. Sizes are the measured growth over the core set
(measured 2026-12-31 against an empty VE; Ruff is a single 21 MB program).

## testing: `coverage` (on top of the core set's `pytest` and `pytest-asyncio`)

- **Purpose here:** `coverage` shows which lines of a program a test run never executed. `pytest` and `pytest-asyncio` are in the core set
  (`ve-core_default.md`, Alex's decision 2026-12-31: the Tutor can run a quick test or timing to answer a question). Maintaining a test suite
  for the student's code is out of scope for the Tutor, so `coverage`, which only pays off with a suite, stays optional.
- **When to offer:** a student who has their own tests and asks which parts of their logic they never exercise. Not for first sessions.
- **Use:** with the logic in a subfolder such as `src/` (see the `code.py` pitfall in `ve-core_default.md`): `coverage run --source=src
  <VE>/bin/pytest`, then `coverage report -m` (checked: 6 statements, 83 %, the untested line listed). `coverage run -m pytest` fails in a
  folder whose root holds a `code.py`.
- **Size:** about 2 MB. **Python:** 3.11 or newer.
- **Licence:** Apache-2.0. **Further reading:** https://coverage.readthedocs.io/

## lint-format: `ruff`

- **Purpose here:** the Ruff command line (`ruff check`, `ruff format`): finds mistakes (unused names, a blocking `time.sleep` inside an
  `async def`: seen in the editor probe) and formats code. The VS Code Ruff extension already runs Ruff in the editor; its default
  setting `ruff.importStrategy` is `fromEnvironment`, which uses a `ruff` installed in the selected VE and falls back to the extension's bundled
  copy. So pip-installing Ruff is only needed for a command-line check the Tutor or the student runs, or to make the editor use the VE's
  version.
- **When to offer:** the Tutor wants to run a read-only `ruff check` on the student's file, or the student asks how to check from a terminal.
  The Tutor does not format files without being asked (`ruff format` writes).
- **Pitfall:** two formatters fight (Black and Ruff): offer only one.
- **Licence:** MIT.
- **Further reading:** https://docs.astral.sh/ruff/ ; editor set-up https://docs.astral.sh/ruff/editors/setup/ ; extension
  https://github.com/astral-sh/ruff-vscode

## plotting: `numpy`, `matplotlib`

- **Purpose here:** turn logged sensor readings (light level over time, motor angle against time) into a graph, to see what a threshold or a
  filter does. `numpy` holds the numbers; `matplotlib` draws the graph (it needs `numpy`, `pillow`, `fonttools`, `kiwisolver`, `cycler`,
  `contourpy`, `pyparsing`, `python-dateutil`: all installed with it).
- **When to offer:** a student's own question that a plot answers ("how noisy is my sensor?"). The data reaches the computer through the
  console (pyserial) or a log file; plotting is not part of the board program.
- **Cost:** 118 MB, and the first import of `matplotlib` builds a font cache (a few seconds, once). Saving a graph to a file works without a
  window (checked with the `Agg` backend: `plt.savefig("plot.png")`); `plt.show()` needs a graphical backend, not checked here.
- **Licences:** numpy BSD-3-Clause (with bundled MIT, 0BSD, CC0 parts), matplotlib PSF-based licence.
- **Further reading:** https://matplotlib.org/stable/users/getting_started/ ; https://numpy.org/doc/stable/user/absolute_beginners.html

## numerics: plotting plus `pandas`, `scipy` (MicroControllers VE)

- **Purpose here:** analysis of logged data beyond a plot: tables and time series (`pandas`), filters, curve fits and statistics (`scipy`).
  Includes the plotting group (`-r ve-optional_plotting.txt`).
- **When to offer:** only a project that really analyses data (calibrating a sensor curve, comparing two filters). Prefer a separate
  larger VE over growing the student VE: 298 MB, and every package here updates often.
- **The developer's own larger numerics set** (Cython, h5py, PyTables, hdf5plugin, scikit-learn, numexpr, blosc2, seaborn) is not part of
  this group: it is general-purpose data science, not a CircuitPython need (`developer-snapshots/developer-snapshots.md`).
- **Licences:** pandas BSD-3-Clause, scipy BSD.
- **Further reading:** https://pandas.pydata.org/docs/getting_started/ ; https://docs.scipy.org/doc/scipy/tutorial/

## esp-flashing: `esptool` (MicroControllers VE)

- **Purpose here:** Espressif's tool for talking to the ESP32-S2 chip on the BPI-Bit-S2 below CircuitPython: read the chip and flash
  identity, back up the flash, and write or erase firmware. The usual firmware update needs no esptool: with the TinyUF2 bootloader the
  board shows a `BOOT` drive and a `.uf2` file is copied onto it (how to enter it: [CP-BPI-Bit-S2]). esptool is the fallback when the
  bootloader itself must be replaced or the board does not enumerate.
- **When to offer:** the student's board does not show a `BOOT` drive and the supervisor agrees that flashing is the way; or a bootloader update that the board page or the supervisor calls for. Flashing the firmware is the student's step (first time with the supervisor).
- **Rules (destructive operations, DI-17):** the Tutor never runs a command that writes or erases (`write-flash`, `erase-flash`,
  `erase-region`, `write-flash-status`, `write-mem`) without the student's explicit go-ahead for that exact command, after saying what
  it overwrites; before it, every file on the board has a copy on the computer. Read-only commands (`version`, `chip-id`, `flash-id`,
  `read-mac`, `image-info`) are the safe way to look; they still need the board reachable on its port with the port free, and may need the chip's download mode (not tried here).
- **Pitfalls:** esptool 5 spells commands with hyphens (`write-flash`); older guides use underscores. The port must not be held by a
  console. Wrong firmware for the board (this board: `bpi_bit_s2`) can leave it without CircuitPython.
- **Licence:** GPL-2.0-or-later. It is installed from PyPI by the student's own pip; never copy esptool into the Tutor's package.
- **Further reading:** https://docs.espressif.com/projects/esptool/ ; https://github.com/espressif/esptool ; board page and firmware
  https://circuitpython.org/board/bpi_bit_s2/ [CP-BPI-Bit-S2]

## circuit-drawing: `schemdraw` (MicroControllers VE)

- **Purpose here:** draw a circuit or wiring diagram by writing Python (a resistor, an LED, labels), saved as SVG or PNG. Useful for
  documenting how a student's project is wired.
- **When to offer:** the student wants a clean diagram of their own project for a report or the supervisor. The diagram is documentation,
  not part of the learning path.
- **Cost and limits:** 2 MB, no further packages needed for SVG output (checked: a two-element drawing saved as SVG with only schemdraw
  installed). PNG output uses `matplotlib` (install the plotting group).
- **Licence:** MIT.
- **Further reading:** https://schemdraw.readthedocs.io/ ; https://github.com/cdelker/schemdraw

## Seen elsewhere, deliberately not offered

Jupyter with the CircuitPython kernel, Black, the Blinka chain and others: `aux_not-expected-packages.md`.
