# Review TODO list for the non-motor libraries (`lib/planetx/`, `lib/leds.py`)

Open findings outside `lib/planetx/motor.py` (motor items: `Notes/motor-review-todo.md`). Remove an item when it is done. Found by
reading the code at commit `a00cd0d` (2026-12-22, while distilling material for the CodingTutor project) and re-checked against
the code on 2026-12-23; none was run on the board. A cold session picking up work on these modules should raise them with Alex.
L2 and L3 (wrong-port `ValueError`, GPIO jack occupancy) were applied and committed 2026-12-30 (`f5ecc26`); host suite 1653 passed after the deinit cleanup. Board check done 2026-12-30, all 7 checks passed: `Notes/l2-l3-board-check.md`. Later per-wire occupancy: `Notes/gpio-wire-occupancy.md`. Plan record: `Notes/l2-l3-execution-plan.md`.

Each item gives several markers, as in `Notes/motor-review-todo.md`: **Function** (name at the time of writing), **Behavior** (what the
code does, in words that survive a rename), **Snippet** (exact text for `grep`), **Touches**.

## L1. The `DarknessWatcher` docstring example reads its flag before the task has run

- **Function**: the module docstring of `lib/planetx/light.py` (the `DarknessWatcher` example).
- **Behavior**: the example starts `watcher.run()` with `asyncio.create_task` and reads `watcher.is_dark()` on the next line, with no
  `await` in between, so the task has not run yet and the flag still holds its initial value. A student who copies the pattern gets
  a stale reading.
- **Snippet**: `asyncio.create_task(watcher.run())` / `await asyncio.sleep_ms(300)` / `dark = watcher.is_dark()`.
- **Touches**: the docstring only. Alex added the 300 ms wait (2026-12-30). It covers the first `average_lux(measurements=70)`: on the board it took 67 to 73 ms (7 runs, `Notes/hardware/EF05001_light-sensor.md`, Verification).

## L4. The LED `Token.is_expired` docstring says "before the call completed"; the code also expires completed tokens

- **Function**: the class docstring of the LED strip in `lib/planetx/neopixel.py`; `Token._expire` (`lib/leds.py`); the strip's
  `_acquire`.
- **Behavior**: the docstring says `is_expired` is true "if a later call took over the LED strip before the call completed". The
  code expires the previous token on every new call, also when it had already completed (`_expire` keeps the completed bit and
  sets the expired bit), so a completed token can later read `is_expired` true as well.
- **Snippet**: `and ``token.is_expired`` is ``True`` if a later call took over`; `self._state |= _EXPIRED_MASK`.
- **Touches**: the module docstring of `neopixel.py` (it also describes the two token bits), the display library if it shares the
  wording.

## Not re-checked

Earlier notes from the same reading, not confirmed on 2026-12-23: a docstring promise about blank lines in `neopixel.py`; an
`AttributeError` without a driver message for an input that is not a `PixelSequence`.
