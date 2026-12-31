# Host tests

**Analysis records (2026-12-30):** redundancy `Notes/test-redundancy-analysis.md` (whether the suite has large overlapping bloat); functional coverage gaps `Notes/test-coverage-gap-analysis.md` (missing tests and edge cases). The analysis pinned HEAD `a70e0ee`. Later the same day, safe missing tests were added (suite 1635). After the L2/L3 apply the same day, the suite is **1648**. After the S1/S2 occupancy-mask test, **1649**. After the strip `deinit` jack-release test, **1650**. After the crash `deinit` jack-release test, **1651**. After the button-module `deinit` jack-release test, **1652**. After the light `deinit` jack-release test, **1653**. After the turn-after-arrival fix (wait for stillness after an arrival, stillness exit; `tests/test_planetx_turn_after_arrival.py`), **1669**. After the three V3 steps of `code_stage4i.py` (`tests/test_code_stage4i.py`) and the GPIO adapter bench (`tests/test_code_gpio_adapter.py`), **1682**. Both records start with a re-check recipe. Read those before shortening the suite or adding coverage.

Run from the experiment root, on any desktop CPython with `pytest` and `pytest-asyncio`:

```bash
<path-to-venv>/bin/pytest
```

The suite does not import `board` or `display.core`. Do not pip-install `neopixel` or `adafruit_bitmap_font` into that venv.

In `lib/buttons.py` and `lib/planetx/`, the CircuitPython-only modules (`board`, `keypad`, `busio`, `analogio`, `neopixel`) are module-level names that are `None` outside CircuitPython. A test that needs one replaces it with a fake: `monkeypatch.setattr(buttons, "keypad", fake)` or `monkeypatch.setattr("planetx.light.analogio", fake)`. Forgetting the fake fails with an `AssertionError` that names the missing replacement; `planetx.ports` instead builds pin-less `J1`–`J4` / `I2C` objects (wiring data only).

## `<path-to-venv>` is machine-specific

Each **experiment checkout** chooses its own CPython virtual environment. Experiments under this workspace are reasonably self-contained; a clone of Exp16 need not share another experiment’s interpreter.

The path below is **only an example** from one development machine, to make `<path-to-venv>` tangible. It is not a requirement of this experiment. Another checkout may use a different location, OS, or Python minor version.

Example (this machine): Cursor on macOS 26, CPython 3.13 Miniconda at

`/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode`

(The folder name is not the language. Blinka `board`/`keypad` in that venv is not CircuitPython.)

```bash
/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/pytest
```
