# Review TODO list for the non-motor libraries (`lib/planetx/`, `lib/leds.py`)

Open findings outside `lib/planetx/motor.py` (motor items: `Notes/motor-review-todo.md`). Remove an item when it is done. Found by
reading the code at commit `a00cd0d` (2026-12-22, while distilling material for the CodingTutor project) and re-checked against
the code on 2026-12-23; none was run on the board. A cold session picking up work on these modules should raise them with Alex.
Host-test coverage of L2/L3 (still unpinned library defects) and of related sensor edges (J4, `pause_ms`, `lux()` after `deinit`, button `port=`): `Notes/test-coverage-gap-analysis.md` (2026-12-30). Execution plan for L2/L3 (library apply not approved): `Notes/l2-l3-execution-plan.md`. Board check after that apply: `Notes/l2-l3-board-check.md`. Later per-wire occupancy: `Notes/gpio-wire-occupancy.md`.

Each item gives several markers, as in `Notes/motor-review-todo.md`: **Function** (name at the time of writing), **Behavior** (what the
code does, in words that survive a rename), **Snippet** (exact text for `grep`), **Touches**.

## L1. The `DarknessWatcher` docstring example reads its flag before the task has run

- **Function**: the module docstring of `lib/planetx/light.py` (the `DarknessWatcher` example).
- **Behavior**: the example starts `watcher.run()` with `asyncio.create_task` and reads `watcher.is_dark()` on the next line, with no
  `await` in between, so the task has not run yet and the flag still holds its initial value. A student who copies the pattern gets
  a stale reading.
- **Snippet**: `asyncio.create_task(watcher.run())` / `dark = watcher.is_dark()`.
- **Touches**: the docstring only (e.g. an `await asyncio.sleep_ms(…)` before the read, or reading inside an awaited loop).

## L2. The light sensor on a non-GPIO port raises `AttributeError`, not the documented `ValueError`

- **Function**: `PlanetXLightSensor.__init__` (`lib/planetx/light.py`).
- **Behavior**: the check reads `port.analog_pin`, which only GPIO ports have; `Nezha2.I2C` and the motor ports have no such
  attribute, so the call fails with a bare `AttributeError` before the clear `ValueError` (which covers J3 and J4). `I2CDevice`
  checks its port type and raises a clear `TypeError`; the light and crash sensors do not.
- **Snippet**: `if port.analog_pin is None:`.
- **Touches**: `PlanetXCrashSensor.__init__` (same missing type check), tests of the port errors.
- **Decided (Alex, 2026-12-28), not yet done**: fix in the driver. On `Nezha2.I2C` and the motor ports the light sensor raises the
  same clear `ValueError` as on J3 and J4 (it needs J1 or J2), not a bare `AttributeError`. The host tests then cover J3, J4, the
  I2C port and one motor port.

## L3. The crash sensor accepts the I2C port, and no module checks whether a port is already in use

- **Function**: `PlanetXCrashSensor.__init__` (`lib/planetx/crash.py`); the port classes in `lib/planetx/ports.py`.
- **Behavior**: on `Nezha2.I2C` the crash sensor binds `pins[1]`, the SDA pin, without an error; what the board then does is not
  known (it may refuse the pin while the bus is open). Only motor ports record `in_use`; two modules can be configured on the same
  pins. The `crash.py` docstring example uses `Nezha2.J3`, whose second pin (`board.IO14`) is also button D of the push-button module
  (README hardware table).
- **Snippet**: `super().__init__(port.pins[1])`.
- **Touches**: the `crash.py` and `planetx/__init__.py` docstring examples (J3 vs J4), `ports.py`, `lib/planetx/button.py`.
- **Decided (Alex, 2026-12-28), not yet done**: a port check in `PlanetXCrashSensor.__init__`, before the pin is bound: anything that
  is not a `Port` (J1 to J4), i.e. `Nezha2.I2C` or a motor port, raises a clear `ValueError` that names J1 to J4. One `isinstance`
  test against `Port` from `ports.py` (`I2CBus` and `MotorPort` are separate classes); L2's light-sensor fix can use the same test
  before its `analog_pin` check. Host tests: I2C port and one motor port raise; J1 to J4 construct. The port-in-use part of L3 stays
  open.
- **Occupancy scope (Alex, 2026-12-30):** one device per GPIO jack J1–J4 and per motor connector M1–M4, so those eight ports are the
  ones that need an "already taken" check. The four IIC jacks are one shared bus, and the motor controller sits on that same bus, so
  I2C has no per-jack occupancy. Two I2C devices with the same address still collide; that is a different check. Motor ports already
  record `in_use`. GPIO ports do not.
- **Decided (Alex, 2026-12-30):** GPIO occupancy is checked and raises, in the same apply as the L2/L3 type checks. Whole jack for now.
  Store claimed pins, not a boolean, so a later splitter can claim one wire: `Notes/gpio-wire-occupancy.md`. Library apply still
  needs an explicit go-ahead. The `crash.py` docstring example now uses `Nezha2.J4` (was J3, which shares button D).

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
