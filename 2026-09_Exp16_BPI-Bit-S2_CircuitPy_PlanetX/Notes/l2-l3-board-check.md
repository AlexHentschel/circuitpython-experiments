# Board check: light/crash port errors and GPIO occupancy

**Status:** library apply is done and committed (`f5ecc26`, host suite 1653 passed, 2026-12-30). This board check is still **not run**. Pull it into the next board sitting. Host tests cover the same constructor errors; this check confirms CircuitPython raises the same way.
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
