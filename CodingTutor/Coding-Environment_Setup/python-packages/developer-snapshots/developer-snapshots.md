# Developer environment snapshots (2026-12-31)

Holds: what the developer's two Python virtual environments (VEs) contained on 2026-12-31, as pip-installable lists, and which part is
relevant to the Tutor. Read when: rebuilding one of these environments, or comparing a student VE with the developer's.
These are records of one developer's machine, not what the Tutor expects: the Tutor's expectation is `../ve-core_default.md`.
Status: read-only inspection (`pip list`, `pip freeze`, `pip show`); lists checked with `pip install --dry-run` into a fresh Python 3.13
environment (`evidence-supported`). Both VEs run Python 3.13.11 from Miniconda; the VE tool is `python -m venv`.

| File | What | Install |
|---|---|---|
| `dev-ve_CircuitPython_3.13_VsCode_2026-12-31_freeze.txt` | every package of `CircuitPython_3.13_VsCode` (146), pinned | `python -m pip install -r <file>`; one line is commented out (see below) |
| `dev-ve_CircuitPython_3.13_VsCode_relevant.txt` | the CircuitPython-related subset, pinned | plus the `--no-deps` line in its header |
| `dev-ve_MicroControllers_2026-12-31_freeze.txt` | every package of `MicroControllers` (48), pinned | `python -m pip install -r <file>` |
| `dev-ve_MicroControllers_relevant.txt` | tools for chips and circuits plus the analysis stack, pinned | `python -m pip install -r <file>` |

## `CircuitPython_3.13_VsCode` (146 packages)

| Part | Packages | In the relevant file? |
|---|---|---|
| CircuitPython tools | `circuitpython-stubs` 10.3.0, `circup` 3.1.0, `pyserial` 3.5 | yes |
| host tests | `pytest` 9.1.1, `pytest-asyncio` 1.4.0, `coverage` 7.18.1 | yes (Exp16's host test suite uses `pytest` and `pytest-asyncio`; `coverage` measures which lines the tests ran) |
| editor typing | `adafruit-circuitpython-typing` 1.12.3, `typing_extensions` 4.15.0 | installed there only through the Blinka chain; the header line installs them with `--no-deps` |
| Jupyter route to a board | `jupyter`, `jupyterlab` 4.5.4, `notebook`, `ipykernel`, `circuitpython_kernel` 0.3.2, and their dependencies | no; a commented line in the relevant file. `circuitpython_kernel` 0.3.2 is not on PyPI (0.1.0, 0.2.0), so the full freeze file has it commented out; it was installed from https://github.com/adafruit/circuitpython_kernel |
| Blinka chain | `Adafruit-Blinka` 8.69.0, `Adafruit-PlatformDetect`, `Adafruit-PureIO`, `pyftdi`, `pyusb`, `binho-host-adapter`, `adafruit-circuitpython-busdevice`, `-connectionmanager`, `-requests` | no (`../aux_not-expected-packages.md`) |
| general numerics | `numpy`, `scipy`, `pandas`, `matplotlib`, `scikit-learn`, `h5py`, `tables`, `hdf5plugin`, `Cython`, `numexpr`, `blosc2` | no: the developer's general-purpose set, listed as `standard_numerics_requirements.txt` in the mini how-tos |
| repository tool | `git-filter-repo` 2.47.0 | no |

## `MicroControllers` (48 packages)

| Part | Packages | In the relevant file? |
|---|---|---|
| chip flasher | `esptool` 5.1.0 (brings `pyserial`, `cryptography`, `bitstring`, `intelhex`, `reedsolo`, `rich-click`) | yes |
| circuit drawing | `schemdraw` 0.22 | yes |
| analysis stack | `numpy` 2.4.4, `matplotlib` 3.10.9, `pandas` 3.0.2, `scipy` 1.17.1 | yes |
| general numerics | `scikit-learn`, `h5py`, `tables`, `hdf5plugin`, `Cython`, `numexpr`, `blosc2` | no |

This VE has none of the core tools (no stubs, `circup`, typing, tests). Under the proposed layout (`../../PYTHON-ENVIRONMENTS_OVERVIEW.md`)
a new `MicroControllers` VE gets `ve-core_default.txt` first, then the groups it needs.

## Differences from the proposed student lists

- `circup` here is 3.1.0 (the student list takes the newest 3.x, 3.2.1 on 2026-12-31).
- The student core list adds the typing pair with `--no-deps`; the developer VE had it by accident through Blinka.
- Nothing here is installed by the Tutor or for a student without the student's yes (DI-17).
