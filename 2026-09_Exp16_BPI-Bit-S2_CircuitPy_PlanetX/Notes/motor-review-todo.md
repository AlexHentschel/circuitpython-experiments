# Review TODO list for `lib/planetx/motor.py`

Items from the review of `lib/planetx/motor.py` that are not done yet. Remove an item when it is done. All of them belong to the first refactoring
round; its work plan is `Notes/motor-zero-read-fix-plan.md` (sections 5 and 6), which decides the open design questions of T6 to T8.
Related: `Notes/motor-zero-read-open-items.md` (deferred options and the revisits after the board run). TODO comments already in the code:
`grep -n TODO lib/planetx/motor.py`.

**How an item points at code.** A refactoring can shift lines and rename functions, so line numbers are left out. Each item gives several
markers; if one has gone, the others still locate it:

- **Function**: where it sits now (name at the time of writing).
- **Behavior**: what the code does, in words that survive a rename. Search for the behavior, not the name.
- **Snippet**: the exact text at the time of writing, for `grep`. It may have changed; then use the behavior.
- **Touches**: the other code that changes with it, so a fix does not stop half way.

## T1. `_send` should receive the frame it sends

- **Function**: `PlanetXSmartMotor._send`, and its call in `PlanetXSmartMotor.go_to`.
- **Behavior**: the method that writes one command frame to the motor controller takes no frame argument. It reads the shared frame buffer of
  the motor object (the one `_fill` just wrote into).
- **Snippet**: `self._send(pause_ms=_LONG_PAUSE_MS, hold=True)`; inside `_send`: `self._device.command(self._buf, ...`.
- **Todo**: pass the frame explicitly, as in `self._send(self._buf, pause_ms=_LONG_PAUSE_MS, hold=True)`. Using the shared buffer is an
  optimization (no allocation per command), not a requirement of the design, and the call should show which bytes go out. The docstring of
  `_send` says "the control frame in the shared buffer"; it changes with the signature.
- **Touches**: every caller of `_send`: `stop`, `set_zero`, `go_home`, `start`, `turn` (both frames), `go_to`, `_send_limit`.
  `_read_into` already passes the buffer explicitly (`write_then_read(self._buf, dest, ...)`), which is the shape to follow.
- **Value**: clarity. The allocation stays as it is: callers keep filling and passing the pre-allocated buffer.

## T2. Fewer `%` operations on the way to the `go_to` frame

- **Function**: `PlanetXSmartMotor.go_to` (the lines that compute `target` and `wire_degrees`), `_to_motor_reference`,
  `_normalized_degrees_from_tenths`.
- **Behavior**: converting the student's angle into the whole-degree angle that the frame carries wraps into 0..3599 tenths several times in a
  row.
- **Snippet**: `target = (angle * 10) % _FULL_TURN` and
  `wire_degrees = _normalized_degrees_from_tenths(self._to_motor_reference(angle * 10))`.
- **Observation**: in the `wire_degrees` line, `_to_motor_reference` wraps (`(self._zero_offset + student) % _FULL_TURN`), and
  `_normalized_degrees_from_tenths` wraps again (`tenths = tenths % _FULL_TURN`). The second wrap changes nothing for an input already in
  0..3599.
- **Idea (Alex)**: apply the wrap once, at the end. That needs `_to_motor_reference` to be redesigned or revised (for example, no wrap in it, with
  the caller wrapping once).
- **Constraint to keep in mind**: `set_zero` also uses `_to_motor_reference` and stores the result in `_zero_offset`, which must stay in
  0..3599. A redesign has to keep that wrap or move it into `set_zero`. The same wrap pattern occurs in `_to_student_reference`,
  `_motor_angle_tenths` and `_close`; whether to include them is open.
- **Value**: `go_to` runs once per move, so this is about fewer places that can disagree and a shorter derivation, not about speed.

## T3. Explain `(tenths + 5) // 10` in a maintainer comment

- **Function**: `_normalized_degrees_from_tenths`.
- **Behavior**: turns an angle in tenths of a degree (already wrapped into 0..3599) into whole degrees 0..359, rounded to the nearest degree.
- **Snippet**: `degrees = (tenths + 5) // 10`, followed by `if degrees >= 360: return 0`.
- **Todo**: add a maintainer comment that says what the formula does. Facts it has to cover: adding 5 before the integer division by 10 rounds a
  half degree up (nearest whole degree); the largest inputs, 3595 to 3599, give 360, which the next `if` turns into 0. The comment above the
  line explains only the `%`.

## T4. `go_to`: recap the two bytes of the angle in a maintainer comment, and rename `wire_degrees` to `motor_target`

- **Function**: `PlanetXSmartMotor.go_to`, the lines that compute `wire_degrees` and fill the frame for opcode `0x5D`, then call `_send`.
- **Behavior**: the angle that goes into the absolute-move frame is a 16-bit number split into a high byte (frame byte `[5]`) and a low byte
  (frame byte `[7]`).
- **Snippet**: `(wire_degrees >> 8) & 0xFF` and `wire_degrees & 0xFF` in the `_fill(self._buf, self._index, 0, 0x5D, ...` call.
- **Todo (comment)**: a maintainer comment at that `_fill` call says that the two expressions are the high byte (`>> 8`) and the low byte
  (`& 0xFF`) of the one number. The values are 0..359, so the high byte is 0 or 1 (359 is `0x0167`). The `_fill` docstring says it for all
  opcodes; the call site should not make the reader look it up.
- **Todo (rename)**: `wire_degrees` becomes `motor_target`. Check before renaming: the same function already has `target` (the student's angle,
  in tenths of a degree, used by the wait). `motor_target` is whole degrees in the motor's reference, so the name carries the reference but not
  the unit; the comment where it is computed should state the unit. The same function and `turn` use the pattern `wire_amount` for a
  16-bit value in two bytes; whether it follows the rename is open.
- **Touches**: only local names and comments in `go_to`; search the file for other mentions of `wire_degrees` (comments, docstrings) when renaming.

## T5. The `I2CDevice.command` docstring lists details and has no message

- **Function**: `I2CDevice.command` in `lib/planetx/i2c.py`.
- **Behavior**: the docstring of the method that sends a command and starts a pause.
- **Snippet**: the docstring starts `Send the command bytes ``data`` to the device, then start the pause that the next read request has to wait out.`
  and goes on with channel, `pause_ms` in clock ticks, `hold`, and a "Why" paragraph.
- **Todo**: it is a technical enumeration (channels, ticks, margins, hold) with no higher-level picture. It needs one clear opening message:
  what a command is for this device, why a pause follows it, and what the caller has to do. The parameters come after that.
- **Keep the explanation of the clock** (Alex liked it) in the docstring of the pause logic, wherever it lands: "The waits are uneven because
  the clock they count in is coarse. The pause is counted in `supervisor.ticks_ms()` ticks, and on this board those ticks arrive at irregular
  intervals of 0.79 to 1.95 ms (measured on the BPI-Bit-S2)." Then the consequence: one extra tick is added, so the pause is never shorter than
  stated and can be up to about 2 ms longer. Why this clock: it costs 4.5 us and allocates nothing, where `time.monotonic_ns()` costs 13.9 us
  and about 12 bytes per call.
- **Order**: do this inside T6 to T8. The pause logic moves to its new home (T6), and the docstring is written there; polishing it where it
  stands now is lost work.

## T6. Move the waiting logic out of `I2CDevice` into a motor-specific wrapper

- **Function**: `I2CDevice.command`, `I2CDevice.write_then_read`, `_DeviceState` and the helpers `_remaining`, `_ticks_ms` in
  `lib/planetx/i2c.py`; `I2CBus._device_states` in `lib/planetx/ports.py`; the calls in `PlanetXSmartMotor._send` and `_read_into`.
- **Behavior**: the generic I2C device class today knows about cool-down pauses after commands, held frames, and channels. These are rules of
  the Nezha V2 motor controller, not of I2C devices in general.
- **Snippet**: `self._state.frame_wait_ms()`, `self._state.read_wait_ms(channel)`, `time.sleep(remaining / 1000)`, `port._device_states.get(address)`.
- **Why (Alex)**: (1) the abstraction is hard to hold: it pushes motor-specific concepts and edge cases into `I2CDevice`. (2) It forces
  synchronous sleeps (`time.sleep` in `command` and in `write_then_read`), which the design wanted to get rid of.
- **Todo**: go back to the earlier `I2CDevice` (the committed version: `write`, `readinto`, `write_then_read(out, into, settle_s=...)`, no
  pause logic) and put the pause rules into a motor-specific subclass or wrapper that waits asynchronously (T8).
- **Decided** (fix plan, section 5.1 and 5.2): a wrapper, private to `motor.py` (working name `_MotorController`), one instance per controller
  found through a module-level dictionary keyed by bus and address (host tests clear it); `I2CDevice` returns to the committed generic version, so
  its use as a sensor template stays as it was, and `I2CBus._device_states` goes away.
- **Touches**: `tests/test_planetx_i2c.py` and `tests/test_planetx_zero_read_gate.py` (they test the pause through `I2CDevice`), the
  `I2CDevice` mentions in `lib/planetx/motor.py` comments, the decision rows in `Notes/motor-zero-read-open-items.md` section 1, the
  read pseudo-code in `Notes/motor-async-read-plan.md` and `Notes/motor-zero-read-fix-plan.md`.

## T7. Make `_DeviceState` plainly motor-specific

- **Function**: `_DeviceState` (`__init__`, `stamp`, `read_wait_ms`, `frame_wait_ms`) in `lib/planetx/i2c.py`.
- **Behavior**: the shared record of when the next read request, or the next frame of any kind, may go to the controller.
- **Snippet**: `not_before` (a list of stamps, one per channel) and `quiet_until`; the docstring that says channel 0 is the whole device, "a
  command on channel 0 stamps every channel", and "``quiet_until`` is for the whole device".
- **Why (Alex)**: the encapsulation is a good intention, but the wording is general while the behavior is not: reads and commands are treated
  differently, and `quiet_until` covers the whole device while `not_before` has channels. It is hard to see how that applies generally. A
  pattern is worth generalizing at two, better three, uses, or when it is clear, clean and self-consistent; this one is none of these.
- **Todo**: write it for the Nezha V2 motor controller only and use the specifics for clarity: say what the controller does (a read request
  too soon after a command makes every later read return 0; the vendor waits 4 ms after an absolute move before any frame), and name the two
  stamps and the rules after that. Avoid overengineering.
- **Decided** (fix plan, rule R2): no channels. One pause for the whole controller; a pause per motor, if ever needed, is a local change in the
  wrapper (one stamp per motor beside the whole-controller stamp).

## T8. Design the waits as asynchronous from the start

- **Function**: the whole path of a motor command and a motor read: `PlanetXSmartMotor._send`, `_read_into`, the `_motor_angle_tenths` callers
  (`_wait_student`, `_wait_delta`, `angle`, `encoder_tenths`, `speed`, `angular_velocity`), and the new wrapper of T6.
- **Behavior**: today a command or a read can block the whole program: the pause before a read request, the held pause before a frame, and the
  4 ms settle wait between request and reply are all `time.sleep`, inside the bus lock.
- **Snippet**: `time.sleep(remaining / 1000)`, `time.sleep(settle_s)`, and the `CAUTION BLOCKING` paragraph of `write_then_read`.
- **Why (Alex)**: the stack is asynchronous; a synchronous sleep here stalls every other task (display, buttons, ring).
- **Todo**: design the code around `await asyncio.sleep_ms(...)` for every wait inside a coroutine.
- **Decided** (fix plan, rules R3 to R6 and section 5.3): exclusivity between request and reply comes from the frame counter with retry (at most
  3 interferences per read), not from holding the bus lock. Reads become coroutines (`await motor.angle()`). `stop`, `start`, `set_zero`
  and `deinit` stay plain student calls (`go_home` is an awaited move); a command never waits, except for the hold after an absolute move, which a plain method
  waits out with a blocking sleep of at most about 5 ms; `set_zero()` without argument keeps one private blocking read.
- **Touches**: the same tests and notes as T6; `code_stage4c.py` (library bench) and the M5 experiment of `code_stage4d.py` call the library.

## T9. Names of the reference-frame conversions and of `_wait_student`

- **Function**: `PlanetXSmartMotor._wait_student`, `_to_student_reference`, `_to_motor_reference`, `_motor_angle_tenths`, `_close`,
  `_wait_delta`, and the field `_zero_offset`.
- **Behavior**: the motor counts angles from its power-on pose (the motor reference), the student's `angle()` counts from the zero mark that
  `set_zero()` set (the student reference). Several methods convert between the two or compare values in one of them.
- **Snippet**: `async def _wait_student(self, token: Token, target: int)` (polls until the shaft is close to `target`),
  `def _to_student_reference(self, motor: int)`, `def _to_motor_reference(self, student: int)`.
- **Why (Alex)**: `_wait_student` is ambiguous (the code does not wait for the student). The reference-frame names are confusing across the
  methods, and longer names must be avoided.
- **Proposal, to be confirmed**:
  - Name each wait by the event it waits for: `_wait_student` → `_wait_arrived(token, target)` (the shaft is at the target; the target is a
    student angle, stated in the docstring), `_wait_delta` → `_wait_turned(token, start, amount, direction)`. `_wait_seconds` stays.
  - Name each conversion by result and source, `_student_from_motor(motor)` and `_motor_from_student(student)`: the order matches the formula
    `σ = f(α)` of the file's top comment, and "reference" drops out.
  - Use only the two words `motor` and `student` for the frames, in method names, parameters and comments. `_motor_angle_tenths` and
    `_zero_offset` already fit.
- **Order**: decide together with T2 (it redesigns `_to_motor_reference`), so the conversion is renamed once.
- **Touches**: all callers inside `lib/planetx/motor.py` (`angle`, `go_to`, `set_zero`, `_wait_*`), the comments that quote the names (the top
  comment block and the `set_zero` comment mention `_to_motor_reference`), and tests that call the private names (search `tests/`).

## T10. Introduce "motor reference frame", "student reference frame" and "home" as three separate concepts

- **Function**: the comment block at the top of `lib/planetx/motor.py` that starts `Internally we work in UNITS of TENTHS of a DEGREE`; also
  the class docstring of `PlanetXSmartMotor` and `PlanetXSmartMotor.encoder_tenths`.
- **Behavior**: the block explains how the motor's own angle count relates to the student's angle, and where `go_home()` fits.
- **Snippet**: `The motor has its own zero point (count 0). After power-on it is the position the shaft had then.` followed in the same
  bullet by the sentence on `go_home()` and the home. Similar wording: `The zero mark is initially the position the shaft has when the motor is
  powered on` (class docstring) and `The zero of this count is the pose the shaft had when the motor was powered on` (`encoder_tenths`).
- **Check (Alex's question)**: is "After power-on it is the position the shaft had then" correct? Facts, from the board runs the comment itself
  cites (hardware note C15): the count is 0 at the pose the shaft had when the Nezha was switched on, whatever that pose, and this holds until the
  first zero command (`go_home`). So the sentence is right for that case, but it is misleading in four ways:
  1. "power-on" means a power cycle of the Nezha. A restart of only the BPI-Bit-S2 keeps the count (said further down in the same block, not here).
  2. "until the first `go_home()`" is missing. After it, count 0 is the home, so the motor's "own zero point" is not a fixed place; it
     moves with that command.
  3. It sits in one bullet with the home and so blurs two different things: count 0 can be anywhere and changes, the home is a pose built into
     the motor that never changes and survives power cycles (different for each motor).
  4. The diagram shows only a "motor zero point" and a "student zero point"; the home is not in it, and "zero point / zero mark / zero of
     this count" name three different things in the three places above.
- **Todo (Alex)**: open the block with three independent concepts, each with a one-sentence definition, then the existing detail:
  - **Motor reference frame**: the motor's angle count. Count 0 is the pose at Nezha power-on, until `go_home()` makes it the home.
  - **Home position**: a pose fixed inside each motor, the same after a power cycle; the target of `go_home()`.
  - **Student reference frame**: the zero mark of `angle()`. Its place in the motor frame is `_zero_offset`; `set_zero()` moves it and
    `go_home()` puts it on the home.
  Put the home into the diagram. Use the three terms only in these senses in the class docstring and in `encoder_tenths`, and name the
  Nezha (not "the motor" or "the board") where a power cycle is meant.
- **Order**: comment and docstring text only. Do it together with T9, which uses the same two frame names.

## Order and dependencies

- T1, T2, T3, T4 are independent of each other and of the rest; each is small and local.
- T6, T7, T8 are one refactoring (T8 decides the shape of T6, and T7 is a part of it). T5 is part of it.
- The board run of `code_stage4d.py` does not depend on this refactoring: its experiments M0 to M14 send raw frames, except M5, which uses
  the library. `code_stage4c.py` (E0 to E9) tests the library itself, so it is worth running once on the refactored design; the pause lengths
  it tests do not change.
