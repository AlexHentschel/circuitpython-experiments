# Review TODO list for `lib/planetx/motor.py`

The one home for open work on `lib/planetx/motor.py`: unresolved review items (T9 to T11) and deferred design options. Remove an item when it is
done. Decisions already made live in `Notes/motor-zero-read-fix-plan.md` (D-ZR1 to D-ZR38; T1 to T8 were done in the first refactoring round).
Host-test coverage of T11 and of untested motor paths (`SECONDS`, `go_zero`, short `turn`): `Notes/test-coverage-gap-analysis.md` (tree pin in `Notes/test-redundancy-analysis.md`).
The former `motor-zero-read-open-items.md` is archived at `Notes/archive/motor-zero-read-open-items.md`. TODO comments already in the code:
`grep -n TODO lib/planetx/motor.py`.

**How an item points at code.** A refactoring can shift lines and rename functions, so line numbers are left out. Each item gives several
markers; if one has gone, the others still locate it:

- **Function**: where it sits now (name at the time of writing).
- **Behavior**: what the code does, in words that survive a rename. Search for the behavior, not the name.
- **Snippet**: the exact text at the time of writing, for `grep`. It may have changed; then use the behavior.
- **Touches**: the other code that changes with it, so a fix does not stop half way.

## T9. Names of the reference-frame conversions and of `_wait_student`

- **Function**: `PlanetXSmartMotor._wait_student`, `_to_student_reference`, `_motor_angle_tenths`, `_close`, `_wait_delta`, and the field
  `_zero_offset`.
- **Behavior**: the motor counts angles from its power-on pose (the motor reference), the student's `angle()` counts from the zero mark that
  `set_zero()` set (the student reference). Several methods convert between the two or compare values in one of them.
- **Snippet**: `async def _wait_student(self, token: Token, target: int)` (polls until the shaft is close to `target`),
  `def _to_student_reference(self, motor: int)`, `def _to_motor_reference(self, student: int)`.
- **Why (Alex)**: `_wait_student` is ambiguous (the code does not wait for the student). The reference-frame names are confusing across the
  methods, and longer names must be avoided.
- **Proposal, to be confirmed**:
  - Name each wait by the event it waits for: `_wait_student` → `_wait_arrived(token, target)` (the shaft is at the target; the target is a
    student angle, stated in the docstring), `_wait_delta` → `_wait_turned(token, start, amount, direction)`. `_wait_seconds` stays.
  - Name the conversion by result and source, `_student_from_motor(motor)`: the order matches the formula `σ = f(α)` of the file's top comment, and
    "reference" drops out. (The opposite conversion `_to_motor_reference` is gone; `go_to` and `set_zero` add `_zero_offset` themselves.)
  - Use only the two words `motor` and `student` for the frames, in method names, parameters and comments. `_motor_angle_tenths` and
    `_zero_offset` already fit.
- **Touches**: all callers inside `lib/planetx/motor.py` (`angle`, `_wait_*`), the comments that quote the names, and tests that call the private
  names (search `tests/`).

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
  3. It sits in one bullet with the home and so blurs two different things: count 0 can be anywhere and changes, the home is a marked pose built into
     every motor (thin lines on the body and red disk) that never changes and survives power cycles (C15, C28).
  4. The diagram shows only a "motor zero point" and a "student zero point"; the home is not in it, and "zero point / zero mark / zero of
     this count" name three different things in the three places above.
- **Todo (Alex)**: open the block with three independent concepts, each with a one-sentence definition, then the existing detail:
  - **Motor reference frame**: the motor's angle count. Count 0 is the pose at Nezha power-on, until `go_home()` makes it the home.
  - **Home position**: a pose fixed inside each motor, the same after a power cycle; the target of `go_home()`.
  - **Student reference frame**: the zero mark of `angle()`. Its place in the motor frame is `_zero_offset`; `set_zero()` moves it. `go_home()` keeps
    it at the same pose of the shaft (the home moves in the student's frame instead, `home_position()`).
  Put the home into the diagram. Use the three terms only in these senses in the class docstring and in `encoder_tenths`, and name the
  Nezha (not "the motor" or "the board") where a power cycle is meant.
- **Order**: comment and docstring text only. Do it together with T9, which uses the same two frame names.

## T11. Docstring and code disagree, or a wait has no limit (found by code reading, not run on the board)

Found by reading `lib/planetx/motor.py` at commit `a00cd0d` (2026-12-22, while distilling material for the CodingTutor project); none was run
on the board. Check each against the board before changing code. A cold session picking up motor work should raise these with Alex.

1. **`start(0, …)`: does it stop the shaft?**
   - **Function**: `PlanetXSmartMotor.start`.
   - **Behavior**: the docstring says speed 0 "stops the shaft", and decision D-ZR34 and the test
     `test_start_takes_0_and_the_lowest_speed_and_a_move_takes_the_lowest_but_not_0` agree; the code sends the start frame (`0x60`) with
     speed 0, not the stop frame (`0x5F`) that `stop()` sends. Whether the firmware halts on a speed-0 start is not stated anywhere.
   - **Snippet**: `_fill(self._buf, self._index, wire_direction, 0x60, speed, 0xF5, 0)`.
   - **Check**: a ten-second board test: `start(50, CLOCKWISE)`, wait, `start(0, CLOCKWISE)`, then read `speed()` or watch the shaft.
2. **A move of 3 degrees or less returns before the shaft moves.**
   - **Function**: `PlanetXSmartMotor._wait_turned` (used by `turn` and `go_to`).
   - **Behavior**: the first poll is already within `_ARRIVED` (3 degrees) of the target, so the wait returns at once; the move still
     happens afterwards. A student who reads `angle()` right after `await motor.turn(2, …)` sees the old angle.
   - **Snippet**: `if left <= _ARRIVED:` / `return`, before the `started` check.
3. **`turn(…, unit=SECONDS)` skips the stop-first and does-it-start checks** that the `turn` docstring promises.
   - **Function**: `PlanetXSmartMotor.turn`.
   - **Behavior**: the `SECONDS` branch sends the move and waits the time; it does not call `_halt_and_read_tenths` (which stops a turning shaft and
     waits for it to stand still) and does not check that the shaft starts, so no `MotorError` for an unplugged motor or a held shaft.
   - **Snippet**: `if unit == SECONDS:` / `self._send_move(wire_direction, amount, SECONDS, speed)`.
4. **A forced direction near the target turns a full turn.**
   - **Function**: `PlanetXSmartMotor.go_to`.
   - **Behavior**: the docstring says a shaft within half a degree of `angle` does not turn. With `CLOCKWISE`, a target a few tenths behind
     the shaft gives `ahead` near 3600, so the shaft turns almost 360 degrees; with `COUNTERCLOCKWISE`, a target a few tenths ahead does the
     same. Only `SHORTEST` rounds such a target to 0.
   - **Snippet**: `way = ahead` / `way = ahead - _FULL_TURN if ahead else 0`.
5. **No time limit once a move has started.**
   - **Function**: `PlanetXSmartMotor._wait_turned`; also `_wait_home` (`go_home`).
   - **Behavior**: after the start check passes, the loop runs until the shaft arrives or the token expires. A shaft that stalls mid-move
     (held, blocked) keeps the `await` hanging; `go_home` has no limit at all.
   - **Snippet**: `while not token.is_expired:`.
6. **`speed()` and `angular_velocity()` never return a negative value.**
   - **Function**: `PlanetXSmartMotor._read_speed_count`.
   - **Behavior**: the reply is decoded as unsigned, so a counter-clockwise shaft reads as a positive speed, or, if the motor sends two's
     complement for reverse, as a large number. Which one is unverified.
   - **Snippet**: `return self._read2[0] | (self._read2[1] << 8)`.

## Deferred: a pause per motor

Alex expects gains with several motors from a pause per motor. One board fact limits them: the controller has one reply buffer for all motors (a
second read request before the fetch replaces the first reply, 60 of 60), so reads of different motors cannot share their 4 ms wait for the reply,
with any pause rule.

Where a pause per motor helps, and where not (analysis from the code and the board facts; no new measurement):

| Situation | Whole-controller pause (now) | Pause per motor |
|---|---|---|
| A read of M3 right after a stop, start or relative move of M4 | waits up to about 4 ms before its request (async plan S14) | no wait: **the only gain** (a command for M4 inside M3's pending read passed at 2 ms, 20 trials) |
| Two reads of different motors | take turns (one reply buffer) | the same |
| A frame for M4 while M3's read waits for its reply (asynchronous read) | M3's reply is discarded and read again (the frame can wipe it) | the same: that wait stays per controller |
| `turn` or `go_to` of M4 when the target speed changes, then a read of M3 | waits: sends the target speed (`0x77`), a frame for the whole controller | the same |
| `turn` or `go_to` of M4 when `0x77` is skipped (same target speed), then a read of M3 | waits up to about 4 ms | no wait (same single gain as a bare relative move) |
| Commands for any motors one after another | no wait | no wait |

So reading one motor while commanding the other works in both schemes, and commands never wait. The gain is at most about 4 ms per read that
happens to follow another motor's stop, start or relative move within 4 ms. Example: one task polls M3 every 23 ms, another stops or starts M4
every 100 ms; about 1 command in 6 lands in front of a read, which costs about 0.3 ms per command on average. With blocking reads that time is lost
to the loop; with asynchronous reads it is only latency, because the wait yields.

Evidence for the safety of a pause per motor is already there: no lasting failure in 559 pairs of a command for one motor and a read or command for
the other, and 300 reads alternating with a stop for the other motor without one. A likely cost, not established: single zero replies (the next
read 20 ms later was right) appeared only next to a relative move of the other motor: 2 in 279 checked reads right after it (about 0.7 percent) and
1 in 30 reads with the move sent inside the read's window. Reads with no command before them (500), right after the speed limit (300), and the check
read after each pair of a move for one motor and a move for the other (200) gave none. Three events are thin evidence (roughly a 1 in 20 chance that
the grouping is luck), only the pause 0 was tested, and whether the whole-controller pause of about 4 ms already prevents them is unknown. With a
pause per motor such reads would go at pause 0, so this rate would apply; the zero-angle retry of the asynchronous read would catch them, a
blocking read would return them. Settling it would take about 300 checked reads of the other motor right after a move, at pause 0 and at 4 ms. No
board test is needed to decide now; the benefit is small. Recommendation: stay with the whole-controller pause; switch (a local change in
`_MotorController`, one stamp per motor beside `_read_after`, fix plan R2) only if a program with several motors shows reads waiting after other
motors' commands, and measure it then with `code_stage4e.py`.

**A shorter cool-down for plain commands: rejected on the board.** 3 ticks (more than 1.5 ms) after a plain command drove the controller into the
zero-read state in 2 of 2 runs; the library has 6 ticks after every command (fix plan D-ZR32, hardware note C24). Not worth measuring shorter
lengths (Alex, 2026-12-21): the gain is at most about 1.5 ms of latency on a read right after a command.

## Deferred: drop the zero-angle retry once the library is mature

**Question.** An angle read whose reply is all zero bytes is made once more, and the second reply is accepted (`_MotorController.read`,
`retry_zero`; `read_blocking` does the same). Should this retry go, now that the library is hardened against the zero-read bug?

**What the retry catches.** Before the hardening, the board gave single stray zero replies (2 in 559 pairs of a command for one motor and a read
of the other; and a stop frame landing between a read request and its fetch wiped the reply). Today the pause after every command and the frame
count around every read keep both causes out: a disturbed read is discarded and made again before its bytes are looked at. So the retry guards
only against a cause that is not known yet.

**What it costs.** A count of exactly 0 is a real value: after power-on, and at the end of `go_home` (its wait polls the count down to 0). Each
such read costs one more read, about 7 to 10 ms. It also cannot tell a real 0 from the zero-read state: in that state the second reply is 0 too,
and is accepted. So it never detects the bug; at most it hides a single stray zero.

**Decision and status (fix plan D-ZR30, D-ZR37; Alex, 2026-12-21 and 2026-12-22).** Keep the retry until the library is otherwise final, then drop
it and its counter (`_MotorController.stray_zeros`, printed by `code_stage4e.py`) after one more stress run per Nezha (V 1.0.2 and V 1.0.3) with 0
stray zeros. So far: one stress run on V 1.0.2 and one on V 1.0.3 with the 6-tick cool-down, both with 0 stray zeros. If any stray zero appears in
future stress runs, keep the retry and look for the cause.

## Order and dependencies

- T9 and T10 are independent of the rest; do them together, they use the same two frame names.
- T11 needs board checks first; item 1 (`start(0, …)`) is a ten-second test.
- Dropping the zero-angle retry waits until the library is otherwise final, then needs one more `code_stage4e.py` stress run per Nezha (V 1.0.2 and
  V 1.0.3) with 0 stray zeros.
- A pause per motor stays deferred unless a multi-motor program hits noticeable read latency behind another motor's commands.
