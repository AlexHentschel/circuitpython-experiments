# Default packages (core): what the Tutor can expect in a Python VE

Holds: the purpose, cost, pitfalls and references of each package in `ve-core_default.txt` and `ve-core_default_no-deps.txt`.
Read when: deciding whether a tool the student needs is already there, or what a package in the VE is for. Overview and rules for
requesting more: `../PYTHON-ENVIRONMENTS_OVERVIEW.md`. Status: draft, not integrated into the Tutor (2026-12-31).

Sources: PyPI metadata of each package, read with `pip` in scratch environments on 2026-12-31; the package pages and the guides linked
per package; the Exp16 repository [Exp16] (library, host tests, scripts) and the board page [CP-BPI-Bit-S2] (keys in `CodingTutor/REFERENCES.md`).
Evidence: `evidence-supported` for installing and running on macOS 27.3 (Apple silicon) with Python 3.13.11, 3.14.7 and 3.14.10 (Miniconda 26.10.0); `unverified` for
Windows, Linux, Intel Macs and Python 3.10 to 3.12.

## At a glance

| Package (tested) | Role in one line | Used by | Size on disk | Licence |
|---|---|---|---|---|
| `circuitpython-stubs` 10.3.2 | type hints for CircuitPython's built-in modules, so the editor completes and checks `board`, `digitalio`, ... | VS Code (Pylance) | 4 MB | MIT |
| `pyserial` 3.5 | reads the board's serial console (`print` output, errors) from the computer | student (console), Tutor (read-only capture) | 0.8 MB | BSD |
| `circup` 3.2.1 | installs and updates Adafruit-bundle libraries into a project's `lib/` folder | student, Tutor | 4 MB, plus a 179 MB bundle cache | MIT |
| `pytest` 9.2.0 | runs a small test on the computer: a quick empirical check or timing of a piece of logic, to answer a student's question with a measured result | Tutor, student | about 15 MB with its dependencies | MIT |
| `pytest-asyncio` 1.5.0 | lets such a test be an `async def` (CircuitPython programs use `asyncio`) | Tutor, student | < 1 MB | Apache-2.0 |
| `adafruit-circuitpython-typing` 1.13.0 (`--no-deps`) | shared type names (`ReadableBuffer`, ...) that 70 stub files import | VS Code (Pylance) | < 0.1 MB | MIT |
| `typing_extensions` 4.16.0 (`--no-deps`) | typing helper the typing package imports | VS Code (Pylance) | < 0.1 MB | PSF-2.0 |

Whole core set: about 28 MB on top of an empty VE (measured with Python 3.14.10; `du`, so block-rounded). The VE is for the computer only: nothing in it is copied to the board.

Install, with the VE's own Python (no activation needed; a VE folder is for example `~/Development/Python/PythonVEs/CircuitPython_3.14_VsCode`):

```
<VE>/bin/python -m pip install -r ve-core_default.txt
<VE>/bin/python -m pip install --no-deps -r ve-core_default_no-deps.txt
```

`pip check` afterwards reports three missing requirements of the typing package (Blinka, bus device, requests). That is intended (see below)
and not a fault.

## circuitpython-stubs (pinned `==10.3.2`)

- **Purpose here:** PEP 561 type stubs generated for CircuitPython. Pylance reads them, so `board.`, `digitalio.` and so on complete, hover
  shows signatures, and typos in CircuitPython names are underlined. They are hints for the editor, not code that runs: `import board` on
  the computer fails (`ModuleNotFoundError`, checked), and a program only runs on the board.
- **Pinned to the firmware series.** The recommended firmware is CircuitPython 10.3.2 (released 2026-11-11); CircuitPython 11.0.1 is newer but not adopted (`tutor-build/experiments/2026-12-31_cp11-evaluation.md`). The stub version follows the firmware.
  Raise the pin together with the firmware recommendation; a student on a different firmware may see hints that differ from the board.
- **Board pins need one extra step.** The package ships a generic `board` stub without per-board names (`board.BUTTON_A` is flagged). The
  per-board file is `board_definitions/bpi_bit_s2/__init__.pyi` inside the stub package (644 boards in 10.3.2). The recipe checked
  in the editor probes (2026-12-31): copy that file as `board/__init__.pyi` into a folder named in `python.analysis.stubPath`, and leave
  the generic `board-stubs` out of that folder. The planned workspace layout does this once in its own `.tutor-support/editor-stubs` folder
  (built from this package), which then also works with any Python interpreter; the VE copy serves folders outside that workspace and
  anyone who builds such a folder.
- **Tutor acts:** nothing at run time. When completion or hover is missing for a CircuitPython name: first the editor's interpreter (the VE
  is selected?), then the stub folder setting, then this package's version.
- **Licence:** MIT. **Python:** no floor stated in the metadata; 3.10 or newer is set by `circup` in this VE.
- **Further reading:** PyPI page https://pypi.org/project/circuitpython-stubs/ ; CircuitPython API documentation (the same modules in
  prose) https://docs.circuitpython.org/en/latest/shared-bindings/index.html ; a competing stub bundle, `circuitpython-typeshed`
  (https://pypi.org/project/circuitpython-typeshed/), is not used here.

## pyserial

- **Purpose here:** serial-port access from Python. Gives the console tool `pyserial-miniterm` (also `python -m serial.tools.miniterm <port>
  115200`; leave with Ctrl+]) and `python -m serial.tools.list_ports` (lists ports). The board's console appears on macOS as
  `/dev/cu.usbmodem...` (also `/dev/tty.usbmodem...`).
- **Used by:** the student (miniterm in a terminal or as a VS Code task) and the Tutor's read-only, bounded console capture script in the
  Exp16 repository (`scripts/read_serial_log.py`: never writes to the port; exit code 2 means pyserial is missing) [Exp16].
- **Pitfalls:** one program at a time can hold the port. "Port busy" or a silent console means another reader (an editor extension, a
  second terminal) has it. The Tutor never opens the port while the student's console is connected (`tools-and-environment` rule in the
  Tutor's draft). 3.5 is the newest release below 4 (what the resolver chose, 2026-12-31).
- **Licence:** BSD. **Python:** works on every version tested.
- **Further reading:** documentation https://pyserial.readthedocs.io/ ; the miniterm tool https://pyserial.readthedocs.io/en/latest/tools.html ;
  repository https://github.com/pyserial/pyserial

## circup

- **Purpose here:** Adafruit's library manager. It downloads the Adafruit CircuitPython Bundle and the Community Bundle, picks the build
  that matches a CircuitPython version (`.mpy` for the version given), resolves dependencies, and installs, lists or updates libraries.
- **Hard rule: always with `--path <experiment folder>`, never against a mounted `CIRCUITPY` drive.** Libraries are installed into the
  experiment's own `lib/` on the computer and reach the board with the copy step; nothing may exist only on a board. Run without `--path`,
  circup writes straight to a connected board. Exact command forms, flags and checked behaviour: `aux_circup-into-project-lib.md`.
- **What it does not cover:** the Exp16 libraries (`planetx`, `display`, `buttons`, `leds`) are in no bundle; they come with the Tutor's
  package and its copy step. circup is for other Adafruit libraries a student's idea needs (a display text library, a sensor driver).
- **Costs and side effects:** first use downloads about 179 MB of bundles into the user's `~/Library/Application Support/circup` (network
  needed; later runs reuse it). It prints a one-line "newer version of CircuitPython is available" notice and, when it is outdated
  itself, a version notice; both are harmless.
- **Python floor:** 3.10 or newer (circup 3.2.1 metadata and its documentation; the Adafruit guide still says 3.9). The macOS Command Line Tools Python (3.9.6)
  is too old: never base a VE on it.
- **Licence:** MIT.
- **Further reading:** Adafruit guide "Use circup to easily keep your CircuitPython libraries up to date"
  https://learn.adafruit.com/keep-your-circuitpython-libraries-on-devices-up-to-date-with-circup/overview ; documentation
  https://docs.circuitpython.org/projects/circup/en/latest/ ; repository https://github.com/adafruit/circup

## pytest and pytest-asyncio

- **Purpose here (decided, Alex 2026-12-31):** the Tutor can answer a student's question by checking it: write a small test or timing
  snippet, run it on the computer, and report the measured result ("let me quickly check that"). This is the ability to run a test, not a
  task: **maintaining a test suite for the student's code is out of scope** for the Tutor. `coverage` is therefore not in the core set
  (optional group `testing`, `ve-optional.md`).
- **What it can check:** logic that needs no hardware: a function that turns a reading into a decision, a state machine, the order of
  events in an `async` program. Host timing is not board timing: a host benchmark compares two ways of writing the same logic, and any
  number is reported as "on the computer". `time.perf_counter()` inside a test is enough for a benchmark (checked: a `sum(range(100000))` test
  printed 0.83 ms); no benchmark plugin is installed.
- **Limits:** CircuitPython-only modules (`board`, `digitalio`, `busio`, the Exp16 hardware classes) cannot be imported on the computer;
  the code under test has to be separable from hardware access, or a fake stands in for it.
- **Pitfalls:** run the `pytest` command, not `python -m pytest`, and keep the code under test out of the experiment root when that folder
  holds a `code.py`: `import code` (used by `pytest` through `pdb`) would run the student's `code.py`. Checked 2026-12-31 (scratch VE): it fails
  whenever the experiment root is on `sys.path` (`python -m pytest`, or `pythonpath = .`); it works with the logic in a subfolder such as `src/`,
  `pythonpath = src` in `pytest.ini` and the `pytest` command. A throw-away test belongs outside the student's experiment folder (the Tutor's
  own working folder), so nothing is left behind in the student's files. With `pytest-asyncio`, set `asyncio_mode = auto` and
  `asyncio_default_fixture_loop_scope = function` in `pytest.ini` (the Exp16 host suite sets the first [Exp16]); without the second, pytest-asyncio
  1.5 prints a deprecation warning.
- **Licence:** MIT (pytest), Apache-2.0 (pytest-asyncio). **Python:** pytest 9 needs 3.10 or newer.
- **Further reading:** https://docs.pytest.org/ ; https://pytest-asyncio.readthedocs.io/

## adafruit-circuitpython-typing and typing_extensions (installed with `--no-deps`)

- **Purpose here:** the stubs refer to shared names such as `ReadableBuffer` and `WriteableBuffer` from the module `circuitpython_typing`
  (70 stub files import it). Without it, hover on many functions shows unresolved types. `typing_extensions` is a requirement of the
  typing package that is not otherwise in the VE.
- **Why `--no-deps`:** the typing package lists Adafruit-Blinka as a requirement. Blinka is the compatibility layer that lets CircuitPython
  libraries drive hardware from regular Python on Linux single-board computers and USB adapters; it brings `pyftdi`, `pyusb`,
  `binho-host-adapter`, `Adafruit-PlatformDetect` and `Adafruit-PureIO` and provides its own `board` module, which competes with the stubs.
  It has no role with a microcontroller board on a Mac. Installing the two packages with `--no-deps` was checked: `import circuitpython_typing`
  works, nothing else arrives.
- **Pitfall:** a later plain `pip install adafruit-circuitpython-typing` (or any `adafruit-circuitpython-<library>` package, which all
  require Blinka) pulls Blinka in. Do not run it. See `aux_not-expected-packages.md`.
- **Licence:** MIT (typing), PSF-2.0 (typing_extensions).
- **Further reading:** https://pypi.org/project/adafruit-circuitpython-typing/ ; https://github.com/adafruit/Adafruit_CircuitPython_Typing ;
  https://typing-extensions.readthedocs.io/

## Version policy

Only `circuitpython-stubs` is pinned (`==10.3.2`, it follows the CircuitPython version). Every other package takes the newest release
(Alex, 2026-12-31): the software under CircuitPython, where an experiment begins, is the student's to keep current, so that one Python
environment can serve many CircuitPython versions and no one fights about a version of `pytest` or `circup`. The versions in the tables and
in `tested-versions.md` are the ones last tested; they are information, not a constraint. If a newer release changes a flag that this folder
relies on (for example circup's `--path` recipe in `aux_circup-into-project-lib.md`, or esptool's command names), that file is corrected
when the change is seen; nothing is pinned to avoid it.
