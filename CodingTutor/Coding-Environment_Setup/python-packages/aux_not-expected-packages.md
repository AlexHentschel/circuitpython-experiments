# Packages the Tutor does not expect and does not request

Holds: packages that exist in the developer's own environments or in common advice, and why none of them belongs in a student VE.
Read when: a guide, a search result or the student's own machine suggests installing one of them. Status: draft (2026-12-31).
Evidence: package metadata and one run in the developer's environment (2026-12-31) unless a line says otherwise.

| Package or group | Why not | Instead |
|---|---|---|
| `Adafruit-Blinka` and its chain (`Adafruit-PlatformDetect`, `Adafruit-PureIO`, `pyftdi`, `pyusb`, `binho-host-adapter`) | Blinka lets CircuitPython libraries run on regular Python on Linux single-board computers and USB adapters (FT232H, MCP2221). A Mac with a microcontroller board has no such pins to drive. It adds a second `board` module that competes with the editor stubs; in the developer's VE `import board` fails with `ModuleNotFoundError: pkg_resources`. | `circuitpython-stubs` for the editor; the board runs the code. |
| `adafruit-circuitpython-<library>` from PyPI (any) | installs the library for the computer, and usually requires Blinka (the ones checked do). It never reaches the board. | `circup` into the experiment's `lib/` (`aux_circup-into-project-lib.md`). |
| `adafruit-circuitpython-typing` without `--no-deps` | requires Blinka (above). | `ve-core_default_no-deps.txt`. |
| Jupyter (`jupyterlab`, `notebook`, `ipykernel`, ...) with `circuitpython_kernel` | a large dependency tree (the developer's environment holds well over a hundred packages with it); a notebook session talks to the board's REPL, while this kit's workflow is a `code.py` file copied to the board; `circuitpython_kernel` 0.3.2 is not on PyPI (0.1.0, 0.2.0 are), so it needs a GitHub install. | the editor, the copy step and the serial console. |
| `black` | two formatters fight with Ruff; the editor set-up uses Ruff. | `ruff` (`ve-optional.md` § lint-format). |
| `git-filter-repo` | rewrites repository history; a repository-maintenance tool, destructive by design. | not for students. |
| `Cython`, `h5py`, `tables` (PyTables), `hdf5plugin`, `scikit-learn`, `numexpr`, `blosc2` | the developer's general data-science set, no CircuitPython use. | `ve-optional.md` § numerics, if data analysis is the goal. |
| `sudo pip`, `pip install --user`, `--break-system-packages` | install outside the VE, or into the computer's system Python. | always `<VE>/bin/python -m pip`. |

The Code Runner extension is also not recommended (it runs a file with the computer's Python, so board code fails with import errors);
that is an editor extension, not a Python package.

Further reading: Blinka overview, e.g. https://learn.adafruit.com/circuitpython-on-raspberrypi-linux ; circup `aux_circup-into-project-lib.md`.
