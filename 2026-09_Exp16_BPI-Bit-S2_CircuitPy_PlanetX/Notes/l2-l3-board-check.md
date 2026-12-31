# Board check: light/crash port errors and GPIO occupancy

**Status:** library apply is done and committed (`f5ecc26`, host suite 1653 passed, 2026-12-30). The board check was run on 2026-12-30 (result at the end of this file). Host tests cover the same constructor errors; this check confirms CircuitPython raises the same way.
**Audience:** Alex, or a board-test chat pulling this into the next deploy. Not a student script.
**Find this record from:** `Notes/l2-l3-execution-plan.md`; `Notes/library-review-todo.md`; experiment `README.md` § Further reading; persona `CONTEXT.md` § Resumption point.

Do not deploy this as a replacement for the ongoing motor board set. Paste the snippets at the REPL, or drop them into a spare `code.py` for one sitting. No motor motion. Nezha powered. Library on the board must be the post-apply tree (`.py` or `.mpy`).

Say CircuitPython. Board UID `0740D10F1BE9`, CircuitPython 10.3.0, unless a later resumption note names another board.

## Pass rule

Each numbered call raises the named exception. A bare `AttributeError`, or a crash sensor that constructs on `Nezha2.I2C`, is a fail.

Happy-path constructs (light on J1, crash on J4) must succeed, then `deinit()`.

## Checks

```python
from planetx import Nezha2, PlanetXLightSensor, PlanetXCrashSensor
```

1. Light on J3 → `ValueError` naming J1 or J2.

```python
PlanetXLightSensor(port=Nezha2.J3)
```

2. Light on I2C → `ValueError` naming J1 or J2. Before the apply this was `AttributeError`.

```python
PlanetXLightSensor(port=Nezha2.I2C)
```

3. Light on M1 → `ValueError` naming J1 or J2. Before the apply this was `AttributeError`.

```python
PlanetXLightSensor(port=Nezha2.M1)
```

4. Crash on I2C → `ValueError` naming J1 to J4. Before the apply this constructed and bound SDA.

```python
PlanetXCrashSensor(port=Nezha2.I2C)
```

5. Crash on M1 → `ValueError` naming J1 to J4. Before the apply this was `AttributeError`.

```python
PlanetXCrashSensor(port=Nezha2.M1)
```

6. GPIO occupancy: second object on the same jack raises. Then `deinit` frees it.

```python
a = PlanetXCrashSensor(port=Nezha2.J4)
PlanetXCrashSensor(port=Nezha2.J4)   # expect ValueError: already in use
a.deinit()
b = PlanetXCrashSensor(port=Nezha2.J4)
b.deinit()
```

7. If the apply also added button and LED type checks: `PlanetXButtonSensor(port=Nezha2.I2C)` and `RainbowRing(port=Nezha2.I2C)` raise a clear error, not `AttributeError`.

## What to record

For each check: exception type, message, pass/fail. If a construct on I2C does not raise, stop and do not keep using that object: it may have bound SDA.

## Lower priority, same series: light `average_lux(70)` duration

Not part of the pass rule above. After the constructor checks, if time remains: time `await light.average_lux(measurements=70)` on J1 or J2, several repeats, record min/median/max. The `DarknessWatcher` docstring waits 300 ms after `create_task` before `is_dark()`. If the first average takes longer than 300 ms, that example can still read the initial `False`. Detail: `Notes/library-review-todo.md` L5.

## After the run

Append the result to this file under a dated heading. Do not treat a host-only pass as a board pass.

## Result, 2026-12-30 (board UID `0740D10F1BE9`, CircuitPython 10.3.0, library as `.mpy` of the working tree after commit `bfa43e4`, right after board run 43)

Typed at the REPL over the serial port, no file written. Transcript: `Notes/hardware/logs/2026-12-30_20-40_code_stage4c_run43_V103_mpy.txt`, last sections.

| Check | Result |
|---|---|
| 1 light on J3 | `ValueError: The light sensor needs an analog port: J1 or J2.` pass |
| 2 light on I2C | same `ValueError` pass |
| 3 light on M1 | same `ValueError` pass |
| 4 crash on I2C | `ValueError: The crash sensor needs a GPIO port: J1 to J4.` pass |
| 5 crash on M1 | same `ValueError` pass |
| 6 second crash sensor on J4 | `ValueError: J4 is already in use; call deinit() on that object first` pass; after `deinit()` a new one constructed and `deinit()` worked |
| 7 button module on I2C, rainbow ring on I2C | `ValueError: The button module needs a GPIO port: J1 to J4.` and `ValueError: RainbowRing(): needs a GPIO port: J1 to J4.` pass |

`average_lux(measurements=70)` took 67 to 73 ms (7 repeats): `Notes/hardware/EF05001_light-sensor.md`.
