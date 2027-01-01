# Tested versions: what the unpinned lists resolved to (information, not enforced)

Holds: the release of every listed package that `pip` chose when all lists were installed together into a fresh virtual environment.
Read when: a tool behaves differently from its digest and the question is whether a newer release changed it. Policy (Alex, 2026-12-31):
only `circuitpython-stubs` is pinned, because it follows the CircuitPython version; every other package takes the newest release, so the
software under CircuitPython stays the student's to maintain and one Python environment can serve many CircuitPython versions. Nothing in the
`ve-*.txt` files enforces the versions below.

Run: 2026-12-31, macOS 27.3 (Apple silicon), Python 3.14.10 from Miniconda 26.10.0, fresh `venv`, all lists installed in one VE (core, then
`--no-deps` typing file, then the six optional groups); all imports ran, `ruff --version` and `esptool version` ran, `pip check` reported only
the three expected requirements of `adafruit-circuitpython-typing` (Blinka and two Adafruit libraries, kept out on purpose). `evidence-supported`.

| Group | Package | Resolved to |
|---|---|---|
| core (pinned) | `circuitpython-stubs` | 10.3.2 (`==`, follows CircuitPython) |
| core | `pyserial` | 3.5 |
| core | `circup` | 3.2.1 |
| core | `pytest` | 9.2.0 |
| core | `pytest-asyncio` | 1.5.0 |
| core (`--no-deps`) | `adafruit-circuitpython-typing` | 1.13.0 |
| core (`--no-deps`) | `typing_extensions` | 4.16.0 |
| testing | `coverage` | 7.18.1 |
| lint-format | `ruff` | 0.17.8 |
| plotting | `numpy` | 2.6.0 |
| plotting | `matplotlib` | 3.11.2 |
| numerics | `pandas` | 3.1.2 |
| numerics | `scipy` | 1.18.1 |
| esp-flashing | `esptool` | 5.7.0 |
| circuit-drawing | `schemdraw` | 0.23 |

Watch when a major version changes (the digests name the behaviour that depends on it): `circup` (the `--path`, `--board-id`,
`--cpy-version` recipe, `aux_circup-into-project-lib.md`), `esptool` (hyphenated command names, `ve-optional.md`), `pytest-asyncio` (the
`asyncio_default_fixture_loop_scope` setting, `ve-core_default.md`), `pyserial` (miniterm, port listing).
