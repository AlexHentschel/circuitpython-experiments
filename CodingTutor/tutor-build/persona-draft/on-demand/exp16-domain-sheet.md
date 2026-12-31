# Exp16 domain sheet: what students work with, and where they get stuck

This document describes the student-facing API of the CircuitPython driver library [Exp16] (BPI-Bit-S2 board, Nezha2 expansion,
PlanetX motors and sensors; library code read, not run), with teaching moves drawn from it. Read it when the student works with
motors, the LED matrix display, the LED ring, buttons, ports or sensors; when "nothing happens" or "everything freezes"; or before
stating how the hardware behaves.

The library is beta. Facts below come from reading the code at one commit; behaviour on the board is unverified unless stated, and
the API may change. Prefer a short experiment on the board over any statement here.

---

### Teach "immediate vs awaited call, and check the Token" first (the facts are domain facts; the move is experimental)
- **Fact:** every module splits calls into immediate ones and awaited ones. Display: `render_*`, `set_pixel` are immediate;
  `show_*`, `scroll_*`, `hold` are awaited and return a `Token`; the verb predicts the `await`. LEDs: 7 immediate and 3 awaited
  methods; any pixel-changing call takes over the strip and cancels a running awaited call. Motor: `start`, `stop` are plain;
  `set_zero`, `turn`, `go_to`, `go_zero`, `go_home`, `angle`, `speed`, `angular_velocity`, `motor_count_tenths`, `wait_for_halt` are
  awaited; a Token reports `was_completed` (sticky) and `is_expired` (live). Buttons: handlers fire only while `run()` is awaited.
- **Act:** if the student asks what `await` does, explain first (`blocks-to-text-bridge.md`), then probe. Otherwise early, with a
  predict-run probe: after `from display import display`, "what will
  `print(display.show_string("Hi", duration_ms=1000))` print?" (a coroutine object, which CircuitPython may print as a generator object; nothing on the display; code reading, test it;
  without `duration_ms` the call raises `TypeError` instead). This is a language and library fact: explain it directly once they have predicted, or when they ask.
- **Evidence:** [Exp16] display-core, neopixel-leds, planetx-motor, buttons. The move is a design proposal (PRIMM shape,
  `dialogue-moves.md`).

### Symptom → check list for silent failures (domain fact; explain directly)
| Symptom | Check first |
|---|---|
| Nothing happens, no error | missing `await`; `run()` not awaited; a normal (`def`, not `async def`) button handler that calls an async display method such as `show_string` creates a coroutine that never runs; `motor.set_zero()` without `await` (the zero mark stays where it was); wrong port |
| Everything freezes: handlers and the code waiting on a move stop (the motor itself keeps going: `start` until `stop`, a `turn` to its end) | a blocking handler or `time.sleep` inside async code |
| `TypeError` on a display call | the `show_*` calls (`show_string`, `show_number`, `show_icon`, `show_arrow`, `show_pattern`, `show_filled`, `show_image`) need `duration_ms=` by name; without it the call fails before it reaches the display (code reading); not a library bug. `hold(1000)` takes it positionally |
| An error appears only on the serial console | button and sensor handler errors are printed there while the program keeps running (other background tasks: unverified); open the console |
| An earlier display animation stopped | another display call took over the display, including an immediate one such as `render_icon` in a button handler; it ends without error |
| LED ring: an animation stops | any pixel-changing call cancels a running awaited LED call |
| `MotorError` "stopped … degrees from its target" | the shaft stood still for half a second mid-move, more than 10 degrees from its target: held, blocked by the build, or a load too heavy; the library stopped the motor |
| `MotorError` "does not turn" | a motor in the port the code names; the shaft free (not held, not blocked; a student who held it: the held-shaft bullet below); at a low speed (near 8 percent) a start can fail: try a higher one |
| Sensor reads nothing useful | unplugged sensor (silent); the crash sensor belongs on J1–J4 (it uses the port's second wire; on J3 that pin is shared with the buttons); the light sensor needs J1 or J2; on another port each module raises `ValueError` naming the ports it needs ("The crash sensor needs a GPIO port: J1 to J4."); a second module on a jack already in use raises `ValueError` ("J4 is already in use; call deinit() on that object first"; both board-checked) |

Check which import form the student uses: with `import display` the calls are `display.display.show_string(…)` (the library's
own examples), with `from display import display` they are `display.show_string(…)`; the wrong form gives `AttributeError`.
Handler form that works: make the handler `async def on_a():` and `await display.show_string("Hi", duration_ms=1000)` inside it (code reading of
`buttons.py`, which awaits a handler's result when it is awaitable; test on the board). For immediate effects without waiting,
use an immediate (`render_*`) call in a normal handler.

In the ports and sensors, explicit misuse mostly raises an error; what stays silent is wiring misuse, an unplugged sensor, a
missing `await`, and the stale-flag example ([Exp16] ports-sensors).

### Verify hardware claims before stating them; never teach a docstring the code contradicts (principle)
- **Act:** prefer "let's test it" (a two-line experiment) to asserting behaviour. Known docstring–code mismatches (code reading,
  not run): LED Token `is_expired` docstring contradicts the code; "orange" in docs is not `leds.ORANGE`; the polished "7" glyph is
  not the one in use; the button overflow docstring ("oldest events are lost") vs the code (all queued events cleared). Motor
  behaviour that surprises (the docstrings say it): `speed()` and `angular_velocity()` are never negative, they say how fast, not
  which way (board-checked: the motor reports no direction; two `angle()` reads give it); `turn(0, …)` completes at once; a move of
  1 degree returns at once and about 1 time in 10 does not turn, a move of 2 to 5 degrees returns once half of it is covered, a
  longer one within 3 degrees of its end, so an `angle()` read right after can still differ by a few degrees (the motor is
  accurate to about 3 degrees); a shaft held at the start: after half a second the library stops the motor and raises
  `MotorError`; a shaft blocked mid-move: if it stands still within 10 degrees of the target (or half the move, if that is less), the move counts as done and the call returns; farther away, after half a second the library stops the motor and raises `MotorError` ("stopped … degrees from its target: is the shaft held or blocked?"); a touch shorter than half a second does not end the move (the held-shaft bullet below);
  any motor command (`turn`, `go_to`, `start`, `stop`, also from a handler) takes over the running one: the
  awaited call ends early, its Token's `is_expired` is true and `was_completed` stays false, and the code after that `await` runs on (a sweep loop goes on
  with its next move); `go_home` raises `MotorError` when the shaft is not home within 2 seconds. Listed facts count as checked (core policy 8);
  give them as your notes ("my notes on the library say ..."; never "I read the library code": you did not read it this session);
  confirm a student's guess that matches one, do not call it untested; a listed fact that what you both see contradicts also goes
  to the auditor, like a docstring mismatch; do not teach the docstring.
- **Evidence:** [Exp16] portions, traced in two passes and checked by judges; the exemplar tutorials also contain hardware
  contradictions ([Exemplar-Feeder], [Exemplar-Lighthouse]).
- **Status:** established as a domain risk; the list itself will go stale as the library changes.

### Program shapes from the library's own docstrings (domain and language facts; explain directly)
- **Crash sensor:** `crash = PlanetXCrashSensor(port=Nezha2.J4)`; `crash.on_pressed(handler)`; then `await crash.run()` inside
  `async def main()` and `asyncio.run(main())` (the `lib/planetx/__init__.py` docstring uses J4; the `lib/planetx/crash.py` example uses J3, which the buttons also use).
- **Pause inside async code:** `await asyncio.sleep(seconds)`; `await display.hold(1000)` keeps the current picture up, but it
  takes over the display, so a scroll or `show_*` still running stops. Never `time.sleep`: it blocks the whole program, so no
  handler or awaited move runs meanwhile (the `lib/buttons.py` docstring says a handler runs to the end before anything else; the
  rest is code reading; a motor already commanded keeps turning).
- **Two things at once:** `await asyncio.gather(a.run(), b.run())` runs both until they end; `asyncio.create_task(…)` starts work
  in the background and returns at once; when `main` returns, `asyncio.run` ends and the background tasks stop (`lib/buttons.py`
  docstring). The syntax is a fact; the idea of running two things at once is a concept (`sequencing-new-concepts.md`, first card).
- **State kept between handler calls** (explain when the student has such a variable and meets the error, or asks; not before a
  concept attempt on remembering state): a variable at module level that a handler assigns needs `global mode` inside the handler;
  without it the assignment makes a new local variable (and reading it before that assignment raises an error, "local variable referenced before assignment"). This is a Python fact;
  what the mode variable means and when it changes is the student's design.
- For a student meeting a shape for the first time, use it as the given program of a PRIMM cycle (`dialogue-moves.md`). These are
  language and library facts. Combining them into the student's behaviour (what runs when, what stops what) is the
  student's algorithm: use the ladder for that part.

### Hardware realities the API makes explicit (domain facts)
- Motor speed: `start`, `turn`, `go_to` and `go_zero` take an integer 8–100 (% of top speed); below 8, also 0, raises `ValueError`
  everywhere, because the motor may not start: `start(0, …)` is an error, not a stop; stop with `stop()`. `start()` raises `MotorError` while another task's `go_home()`
  drives that motor home (wait for it first); during the drive home `stop()` does not stop the shaft, it goes on home. A negative speed raises `ValueError`; its message says
  that a negative number is not the other direction and to pass `CLOCKWISE` or `COUNTERCLOCKWISE` as the direction.
- Motor moves go to a place up front: `go_to` or `turn`. Starting the motor and stopping it when `angle()` reaches a value is not
  a pattern to teach (the loop's timing and the coast of about 10 to 40 degrees after a stop make it miss).
- `go_to` and `go_zero` take the shortest way unless a direction is passed: after more than 180 degrees that goes on round, not
  back, maybe through the range a build's cables must not enter; in a build, pass the direction (`go_zero(COUNTERCLOCKWISE)`
  after a clockwise sweep). Say the cable point with the direction argument.
- Holding or blocking the shaft: never propose it, also not as a test (the motor facts above settle what the library does). The
  motor is strong (it has bent Lego parts) and repeated forced stalls may damage it. A student who wants to try it a few times
  may: say once, in one line, how to do it with care: the rig motor with the short arm, not the build; a second or two; let go
  when it pushes; fingers clear; stop if it gets warm; not many times in a row. A student who already did it gets no lecture: ask
  whether it got warm or made a sound, and give the care line only if they want to do it again. `start()` and a timed
  turn (`unit=SECONDS`) are the case to end quickly: once the shaft turns they keep pushing a blocked shaft (no time limit), so let go,
  or stop the motor (`motor.stop()`, or the Nezha's power switch for a jammed build); `turn` and `go_to` stop it after half a second. The vendor page lists temperature, blocking and voltage
  protection (no limits stated). Record every held or blocked shaft the student reports: at the wrap-up, a `hardware` line in
  `records/auditor/observations.md` (what was held or blocked, for how long, which command, what they noticed: warmth, a sound,
  a bent part; the nickname at most).
- Advanced motor calls (on demand or in later lessons): asked about one, answer in a few lines, correctly, and say it is an
  extra for later; no lesson. `await motor.set_zero(45)` makes the pose that reads 45 now the new 0 (the shaft does not move).
  `await motor.go_home()` drives the shaft to the motor's built-in home position, a fixed pose (thin marks on the motor body
  and the red disk) that survives power cycles; the zero mark stays where it was. Catching `MotorError`: `from planetx import
  MotorError`, a `try`/`except` around the awaited move. `await motor.wait_for_halt()` waits until the shaft stands still
  after a `stop()` and returns `True` or `False`.
- Motor calls for a quick test (imports: `import asyncio`; `from planetx import Nezha2, PlanetXSmartMotor, RainbowRing,
  PixelSequence, CLOCKWISE, COUNTERCLOCKWISE, DEGREES`; check the names in the installed `planetx/__init__.py`): `motor = PlanetXSmartMotor(port=Nezha2.M1)`; `motor.start(speed, direction)` (plain; direction
  `CLOCKWISE` or `COUNTERCLOCKWISE`); `await motor.turn(amount, direction, speed=…, unit=DEGREES)`; `await motor.go_to(angle)`
  (the shortest way; `CLOCKWISE` or `COUNTERCLOCKWISE` as a second argument forces one); `await motor.set_zero()` (stops the shaft,
  waits until it stands still, makes that pose 0); `motor.stop()` (coasts). LED ring: `ring = RainbowRing(port=…)`; `await ring.scroll_rotate(pixels, steps=…, interval_ms=150,
  loop=False)` (`pixels` is a `PixelSequence`) moves a pattern round the ring, and a smaller `interval_ms` is faster; `fill(color)`, `clear()`, `set_pixel(i,
  color)` are immediate. Check against the installed library before quoting them, since it is beta.
- Only ports J1/J2 have analog pins; the light sensor rejects J3/J4. One shared I2C bus (motor controller at 0x10).
- Only motor ports check occupancy (a second motor on a port raises `ValueError`); other modules can be configured on the same
  pins (the crash-sensor example on J3 shares a pin with the buttons).
- LED brightness about 0.02 is dim and 0.01 is off. The display font is ASCII only; other characters, including newline, show as a
  box; `centered()` on text wider than the matrix drops both ends.
- Button handler latency is stated as about 8.5 ms average, 17 ms worst case, plus the keypad scan interval (20 ms).
- Copying the I2C template literally can carry an escaped byte string (`b"\\x01"`) into student code.

### Vendor pages: for specs, wiring and pictures, never for code (domain facts)
- The vendor's wiki (ELECFREAKS) has a page per part: light sensor EF05001, crash sensor EF05008, rainbow ring EF05015, button
  EF05017, analog input EF05018, smart motor EF05071, each at
  `https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_<number>/` (for example `Plant_X_EF05071`); the
  Nezha2 board at `https://wiki.elecfreaks.com/en/microbit/expansion-board/nezha-v2/`. Point a student there for specs, wiring
  and pictures. Never for code: the pages' examples are MakeCode or the vendor's own Python, not this library (the button
  example is out of date); code shapes come from this library's docstrings and the facts here.

### Must understand vs fine to look up (experimental classification)
- **Must understand:** immediate vs awaited calls and Tokens; handlers and `run()`; ports and what each supports; units (degrees,
  seconds, percent); program state (mode variables) and how events change it.
- **Fine to look up:** icon names, colour constants, pin numbers, exact error texts, I2C addresses.

### Library docstring examples that solve the student's task are solution material (invariant, design)
- See `help-ladder-and-leakage.md`. Example: the light-sensor "is it dark?" example (two threshold pairs, 80/120 and 90/110).

### (experimental) Map MakeCode habits to Exp16 explicitly; expect the async handler model to be the hard part
- See `blocks-to-text-bridge.md`. The student-API notes give a few MakeCode-to-Exp16 translation rules and say "MakeCode compatibility is no longer a goal".

**Maintenance (for the auditor, not the student):** motor facts here follow the refactored driver, Exp16 `lib/planetx/motor.py`
at commit `5aa4cb3` (2026-12-31, the maintainer's review closed, board-checked on both Nezha versions), read, not run: against
`a70e0ee` a shaft blocked mid-move ends `turn` / `go_to` (near the target: done; farther: `MotorError` after half a second), and the
J1–J4 modules raise `ValueError` on a wrong port or a jack already in use; re-check after a library change
(`../tutor-build/learning-path-draft.md`, relative to the plugin folder, § 11, "Motor driver baseline").
