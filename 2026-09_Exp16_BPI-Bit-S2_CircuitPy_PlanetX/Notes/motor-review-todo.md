# Review TODO list for `lib/planetx/motor.py`

The one home for open work on `lib/planetx/motor.py`: deferred design options. Remove an item when it is
done. Decisions already made live in `Notes/motor-zero-read-fix-plan.md` (D-ZR1 to D-ZR42; T1 to T8 were done in the first refactoring round, T9 to T11 are closed, see below).
Host-test coverage of `go_zero` / bad `turn` unit (tests added 2026-12-30): `Notes/test-coverage-gap-analysis.md` (tree pin in that file and in `Notes/test-redundancy-analysis.md`).
The former `motor-zero-read-open-items.md` is archived at `Notes/archive/motor-zero-read-open-items.md`. TODO comments already in the code:
`grep -n TODO lib/planetx/motor.py`.

## Status

Review closed 2026-12-31 (Alex: happy with the current `motor.py`); committed `5aa4cb3` with the turn-hang fix B plus C, host suite 1669.
The `mpy-cross -O3` fingerprint of the committed `motor.py` is `5e7d9e8`; board runs 43 to 49 tested `81db38e`, which differs only in the text
of the stall `MotorError` ("from its target" instead of "before its target"). Before the release:

1. Done (2026-12-31): `mpy-cross` 10.3.0 compiles the whole committed `lib/` and all `code_stage*.py` without error. Against the board runs 43 to 49, only the `-O3` fingerprint of `planetx/motor.py` differs (`5e7d9e8` against `81db38e`), and only through the stall-error text; the benches `code_stage4c.py`, `code_stage4e.py` and `code_stage4j.py` are identical.
2. Done (2026-12-31, run 50, deployment 50 of 58, V 1.0.2): E15 and E9 PASS on the committed tree as `.mpy`. Planned as: one short board confirmation on the committed tree: `code_stage4c.py` E15 and E9 on the rig's Nezha, as `.mpy` (deployment ledger in
   `Notes/hardware/EF05071_speed-and-arrival-log.md`). A full re-run of stress and small moves is not needed for a message-text change.
3. Done (2026-12-31): C32 (the turn-after-arrival run-out and its fix) is in `Notes/hardware/EF05071_smart-brick-motor.md`, with digest bullet and index row.
4. Done (2026-12-31, uncommitted): the `_NEAR_STOP_MS` docstring now describes 7 percent as just below the library's lowest speed (8 percent) and cites 9 ms at 7 and 17 ms at 4 percent; C25 of the hardware note carries the per-speed values; the hardware digest and the hang record no longer put the 9 ms at 8 percent. A comment-only change: the `-O3` fingerprint of `motor.py` is still `5e7d9e8`.

**How an item points at code.** A refactoring can shift lines and rename functions, so line numbers are left out. Each item gives several
markers; if one has gone, the others still locate it:

- **Function**: where it sits now (name at the time of writing).
- **Behavior**: what the code does, in words that survive a rename. Search for the behavior, not the name.
- **Snippet**: the exact text at the time of writing, for `grep`. It may have changed; then use the behavior.
- **Touches**: the other code that changes with it, so a fix does not stop half way.

## Stop before a `MotorError`

Best effort, not a guarantee: a check that raises while a move may drive the shaft sends a stop first, as the start check and the stall check
in `_wait_turned` do, so that a shaft a student held does not turn on when it is let go. It cannot be
guaranteed: during the drive home the motor ignores stops (C18; the motor then ends at home on its own, a bounded move), and after a
failed bus write no stop goes out either. No separate mechanism; a new check copies the start check's two lines.

## Considered and not done (diminishing returns)

- T9 (names of the reference-frame conversions and of `_wait_student`): the renames are done (`_wait_turned`, `_wait_ms`; the conversion helpers are gone). The leftover rule
  "only the words `motor` and `student` for the frames" is not worth a sweep over every comment (Alex, 2026-12-30).
- T10 (motor frame, student frame and home as three separate concepts): the top comment of `lib/planetx/motor.py`, the class docstring and `motor_count_tenths` carry the three
  concepts. Further explanation belongs in the tutor's mini-lesson (tutor to-do T3) (Alex, 2026-12-30).
- A helper for the shared prologue of the commands: `_acquire()` / `wait_not_homing` / `if token.is_expired: return token` (five copies, but they
  differ in what follows, and the saving is three lines each).
- A signed variant of `speed()` and `angular_velocity()` as a plain "two count reads around the speed read" (unreliable below about 40 degrees per
  second, where 8 ms moves the count by less than its noise). Replaced by the adaptive design in the section "Deferred: a signed speed method".
  `speed()` and `angular_velocity()` stay unsigned; their docstrings say so.
- `start` returning `None` like `stop`, or a `bool`: `start` keeps returning a `Token`, which a caller can ignore. The token is the only way to
  ask whether a `start` is still the command driving the shaft (`is_expired`); a `bool` would always be true, because every failure raises.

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
`_MotorController`, one stamp per motor beside `_cooldown_expiry`, fix plan R2) only if a program with several motors shows reads waiting after other
motors' commands, and measure it then with `code_stage4e.py`.

**A shorter cool-down for plain commands: rejected on the board.** 3 ticks (more than 1.5 ms) after a plain command drove the controller into the
zero-read state in 2 of 2 runs; the library has 6 ticks after every command (fix plan D-ZR32, hardware note C24). Not worth measuring shorter
lengths (Alex, 2026-12-21): the gain is at most about 1.5 ms of latency on a read right after a command.

## Deferred: drop the zero-angle retry once the library is mature

**Question.** An angle read whose reply is all zero bytes is made once more, and the second reply is accepted (`_MotorController.read`,
`retry_zero`). Should this retry go, now that the library is hardened against the zero-read bug?

**What the retry catches.** Before the hardening, the board gave single stray zero replies (2 in 559 pairs of a command for one motor and a read
of the other; and a stop frame landing between a read request and its fetch wiped the reply). Today the pause after every command and the frame
count around every read keep both causes out: a disturbed read is discarded and made again before its bytes are looked at. So the retry guards
only against a cause that is not known yet.

**What it costs.** A count of exactly 0 is a real value: after power-on, and at the end of `go_home` (its wait polls the count down to 0). Each
such read costs one more read, about 7 to 10 ms. It also cannot tell a real 0 from the zero-read state: in that state the second reply is 0 too,
and is accepted. So it never detects the bug; at most it hides a single stray zero.

**Open before the first version ships (Alex, 2026-12-28); the only item of this file with a deadline.**

**Decision and status (fix plan D-ZR30, D-ZR37; Alex, 2026-12-21 and 2026-12-22).** Keep the retry until the library is otherwise final, then drop
it and its counter (`_MotorController.stray_zeros`, printed by `code_stage4e.py`) after one more stress run per Nezha (V 1.0.2 and V 1.0.3) with 0
stray zeros. So far: one stress run on V 1.0.2 and one on V 1.0.3 with the 6-tick cool-down, both with 0 stray zeros. If any stray zero appears in
future stress runs, keep the retry and look for the cause.

## The controller as the one gate: step 1 done, step 2 (service methods) optional

**Status (2026-12-29).** Step 1 is in the code: `_MotorController.motion_async(token, frame, speed_limit_frame=None)` takes `_io_lock`, re-checks the
token, sends the optional `0x77` frame (the target-speed frame) when `target_speed` differs, then the frame, and sets the hold in the same step for a
`0x1D` frame. `PlanetXSmartMotor` no longer touches `_io_lock`; `_send_move`, `_halt_and_read_tenths` and `go_home` call `motion_async`. Host tests:
`tests/test_planetx_motor_commands.py` (section "the gate"). The board set on the new code passed (runs 29 to 33, 2026-12-28; again on the final library, runs 43 to 50). Step 2 (the service methods, table below) is optional and undecided (Alex, 2026-12-28).

What step 1 leaves on the caller: only frames of `0x5F`, `0x70` and `0x1D` go to `motion_async` (documented, not checked), and each motor owns
a second 8-byte buffer (`_speed_limit_frame`) for the `0x77` frame. The motor fills its frames before the `await`, so they must stay intact while it
waits: only a command that holds the current token writes `_async_command_buf` and `_speed_limit_frame` (`stop` and `start` use `_sync_command_buf`,
filled and sent in one step), and each checks `token.is_expired` right before it fills, with no `await` in between: `_send_move` and
`_halt_and_read_tenths` return at once with an expired token (host tests in "the gate"), `go_home` checks directly before its fill. So another writer's
`_acquire` has expired the waiting token (comments at the three call-sites). `_send_move` builds the `0x77` frame on every move, even when
`motion_async` then skips it, which costs one `_fill` call.

**Step 2: service methods of the controller (proposal).** Tokens are passed in, so the controller re-checks `token.is_expired` after the lock frees up.

| Method | Frames it owns | Replaces |
|---|---|---|
| `stop(motor)` (sync, no lock) | `0x5F` | `_send_stop` in `__init__`, `stop()`, `deinit()` |
| `start(motor, direction, speed)` (sync, no lock; raises while held) | `0x60` | `start()` |
| `async halt(token, motor) -> bool` | `0x5F` under the lock, `False` if the token expired | the lock in `_halt_and_read_tenths` |
| `async move(token, motor, direction, amount, unit, speed) -> bool` | `0x77` when `target_speed` differs, then `0x70`, one lock hold | `_send_move`, `_send_limit` |
| `async go_home(token, motor) -> bool` | `0x1D` and `begin_homing` in one lock hold | the lock in `go_home` |
| `async read_angle(motor)`, `async read_speed(motor)` | `0x46` (with the zero retry), `0x47` | `_read_into`, `_angle_request`, `_speed_request`, `_read4`, `_read2` |
| `async read_version()` | `0x88` | the manual reads in `code_stage4c.py`, `code_stage4e.py`, `code_stage4j.py` |
| `motion_now(frame)` (sync, stays; the raw tier for bench scripts calls it through `motor._controller`) | `0x5F`, `0x60` | `stop()`, `start()`, bench experiments that send unusual opcodes (`0x5D`) |

`is_homing`, `wait_not_homing`, `end_homing` stay. Consequences to settle when it is done:

- **One command buffer per controller.** Only if the service methods fill inside the lock hold (no `await` between fill and write); step 1 fills
  before the `await`, so the per-motor command buffers (`_async_command_buf`, `_sync_command_buf`) stay there. Then one 8-byte buffer serves every
  motor and both sync and async commands. Reads need a request that survives the cool-down `await`, but the lock serializes reads,
  so one read-request buffer per controller is enough; the per-motor `_angle_request` and `_speed_request` go. Document the "no `await` between
  fill and write" rule where the buffer lives.
- **Protocol knowledge moves.** `_fill`, the opcode list, `_encode_direction_to_byte`, `_encode_path_to_byte` and `_firmware_tenths_from` belong to
  the controller section; the motor keeps the student-frame conversions (`_normalized_degrees_from_tenths`, `_zero_offset`).
- **`_settle_ms` goes with it.** The settle becomes controller-internal (`_SETTLE_MS`), the scripts call `read_version()` and no longer need
  `motor._settle_ms`; tests that set `settle_s=0` patch the constant instead.
- **`_at_rest_from`** is set to `None` after a gate method returned `True`, with no `await` in between.
- **Two-frame cases.** `move` keeps the speed and the move frame in one lock hold (a relative move latches the speed current when its frame
  arrives, C23); two separate gate calls would let another task's `0x77` in between.
- **Cost.** One more coroutine allocation per gated call than a plain `async with` (a few dozen bytes, short-lived). Touches `turn`, `go_to`,
  `set_zero` and `go_home`; run the board set (`code_stage4c.py`, `code_stage4e.py`, `code_stage4j.py`) on the result.

## Deferred: the homing state moves from `_MotorController` into `PlanetXSmartMotor`

**Status (Alex, 2026-12-28): parked, not decided whether to implement.** Recorded with its reasoning so that a later session does not redo the analysis.

**Today.** The homing state is split between two classes. `_MotorController` stores it (`_homing`, a bitmask of the motors that drive home), sets it
(`motion_async` calls `begin_homing` for a `0x1D` frame), raises `RuntimeError` for a frame of a homing motor (`_write_frame`), and offers `is_homing`
and `wait_not_homing`; `PlanetXSmartMotor` ends it (`end_homing` in the `finally` of `go_home`) and applies the policy (async commands await
`wait_not_homing`, `start` raises `MotorError`, `_send_stop` sends nothing). Hardware reason: a motor ignores or mishandles commands while it drives
home and for 0 to 200 ms after arrival (`Notes/hardware/EF05071_smart-brick-motor.md`, C17 to C19).

**Rule behind the change (Alex).** One party sets, clears and checks a flag. Where the value is stored does not matter, as long as nobody else
maintains it.

**Why that party is the motor.**
- The hold ends at arrival or after `_HOME_MIN_DURATION_MS` (1000 ms), whichever is later, and on an error or a cancel at once. Arrival is known only
  to the motor, which reads the count; the controller cannot clear the flag itself.
- The three hardware limitations differ in kind: the single reply buffer and the cool-down are shared-resource problems across M1 to M4, which the
  controller arbitrates; the homing limitation concerns one motor's own command sequence.

**Design (option A).**

| Part | Where |
|---|---|
| Set | `go_home`, right after `motion_async` returned `True`, with no `await` in between (the same guarantee as setting it inside `motion_async`) |
| Clear | the `finally` of `go_home` |
| Checks | `await self._wait_not_homing(token)` for async commands (poll every `_HOMING_POLL_MS`, or until the token expires), `start` raises `MotorError`, `_send_stop` sends nothing while homing |
| Controller | loses `_homing`, `begin_homing`, `end_homing`, `is_homing`, `wait_not_homing`, the homing-frame check and the `frame[2]` peek in `_write_frame`, the `frame[4] == 0x1D` peek in `motion_async`, defense 3 and the ordering-invariant paragraph of its docstring; the `_HOMING_POLL_MS` constant moves to the motor |

**Touches.** `tests/test_planetx_zero_read_gate.py` (`_homing` twice, `end_homing` once), `tests/test_planetx_motor_commands.py` (the `motion_async`
homing tests become tests that `go_home` sets the flag), `code_stage4c.py` E14 (it polls `controller.is_homing`), and the comments that name
`_homing`. Run the board set afterwards (`code_stage4c.py` E10 and E14 cover `go_home`).

**Known gap.** The flag is a motor attribute, so it does not survive `deinit()` during `go_home` followed by a new `PlanetXSmartMotor` on the same
port within about 1 s. The new motor's first `start()` could go out during the drive and be lost. Its first `turn` or `go_to` stops and waits until the
shaft stands still, which covers the drive (reasoning from the code, not tested). Document it at `deinit()` and `go_home()`. If a bench shows that it
bites, keep the flag on the `MotorPort` (`self._port.homing`, next to `in_use`): still maintained only by the motor, with the port as plain storage.

**Considered and rejected.**
- *A time-based homing state owned by the controller* (a deadline set by the `0x1D` frame, nobody releases): the controller would then be the only
  maintainer, but a blocked shaft would be released at the deadline while `go_home` waits for its 2000 ms timeout; with the deadline at the timeout,
  every normal `go_home` would keep the motor marked as homing a second longer than needed.
- *Waiting for the drive in the constructor:* `__init__` cannot `await`. A blocking `time.sleep` of up to about 1 s stalls every task, and an async
  factory (`await PlanetXSmartMotor.create(...)`) changes the constructor that all examples, tests and student programs use. A constructor wait would
  also need state shared between motor objects. The stop that the constructor sends is harmless when it is ignored: the drive ends at home by itself.
- *`deinit()` blocking until the quiet window ends:* closes the gap without shared state, at the price of stalling all tasks for up to about 1 s when
  `deinit()` runs during `go_home`.
- *A controller service method `go_home`* that owns the whole wait: the student-zero logic (`_read_jump`, `_keep_student_zero`) and the arrival loop
  would need a callback into the motor.

## Deferred: two invariants that hold by convention, not by the design

Alex's rule (2026-12-29): a correctness-critical invariant should hold by the design, not by a search through all call paths; an invariant that can
be checked inside one function and its few call-sites may rest on review. The frame buffers are done (two buffers, a guard in each writer). Two
others in `lib/planetx/motor.py` are still global. Neither is acute; recorded with the trigger to act.

- **`_at_rest_from` (`None`: the controller may still drive the shaft; a tick: it has finished and the shaft stands still from that tick on).** Written in
  seven places: the constructor, `_send_move`, `start` and `go_home` (`None`), `_halt_and_read_tenths`, `_finish_move` and the arrival in `go_home` (a tick;
  the stop-and-settle path of `_halt_and_read_tenths` also sets `None` when a shaft that should come to rest by itself does not). A wrong value either skips a needed stop-and-settle (the next move reads a start while the
  shaft turns, and its wait can hang, see the comment at `_finish_move`) or adds a needless wait. *Act when* a bug shows a wrong value: replace the writes
  by two small methods (the shaft may be driven, the shaft stands still from a tick) so that the rule has one home.
- **`motion_now` only for `stop` and `start`.** Documented, not checked: it would send a relative move without the lock and without the speed frame.
  Two callers today (plus the bench script `code_stage4c.py`, E5 and E6). *Act when* a third caller appears: raise for any other opcode.

## Deferred: a signed speed method (idea, Alex, 2026-12-29)

**Goal.** A method that returns the approximate speed with its direction (a signed value, for example in degrees per second), where the speed reply
`0x47` has no sign (C30) and the sign has to come from the count. Name and unit are open; `speed()` and `angular_velocity()` stay unsigned.

**Design idea (Alex).** Let the first speed read decide how long to look, instead of a fixed pair of count reads:
1. Read the count, then the speed `s` (degrees per second). If `s` is 0, return 0 at once (early exit; a standing shaft has no direction).
2. Wait until the shaft has covered at least a minimum angle (about 1 degree, to be tuned: it must exceed the count's noise), that is about
   `1000 / s` ms, then read the count again. The sign of the difference is the direction.
3. If that wait is long (a slow shaft), do not sleep it in one piece: read the count at intervals (every 79 ms, a prime, so that the reads do not
   line up with the 20 ms window or other periodic work) and return as soon as the direction is clear; give up at a cap.
4. Return `s` with the sign.

**Notes from the hardware facts (estimates, not measured for this purpose).**
- The slowest shaft the library itself drives (8 percent, `_MIN_SPEED`) turns at about 75 to 90 degrees per second (relative moves about 9 to 10.6,
  `start` about 11.3 degrees per second per percent, C21, C23), so 1 degree takes about 11 to 14 ms there: the long-wait branch matters for a shaft
  that is slower than the library can drive it, in practice the tail of a coasting stop or a shaft turned by hand.
- Count noise: about 3 tenths at low speed, steps of 2 to 3 and 5 to 6 tenths at 1 to 4 percent (`Notes/hardware/EF05071_smart-brick-motor.md`, C25), so a minimum angle of 1 degree has
  margin there; the earlier estimate "unreliable below about 40 degrees per second" was for a window of 8 ms and is what this design replaces.
- The speed reply lags the count by about 200 to 300 ms at the end of a move (it is filtered, same file, C23): right after a stop the reply is still above 0 while the
  count no longer moves. The method must then return 0, not a made-up direction.
- Reads of different motors take turns (one reply buffer), and a read right after a command waits about 4 ms (the cool-down); the cost of a call is
  two count reads plus the wait, about 15 ms or more.

**To settle by experiment before any code.** Reliability per speed (8 to 100 percent, both directions, both firmware versions V 1.0.2 and V 1.0.3):
the share of calls with the right sign; the best minimum angle and interval; the behaviour during acceleration, deceleration and a reversal inside
one call; the cap. Bench script: a new experiment in `code_stage4j.py` or a script of its own. *Act when* a program needs the direction of a running
shaft and the two-reads recipe in `speed()`'s docstring ("read `motor_count_tenths()` twice") is too clumsy.

## Open question: commands during the homing hold expire at once instead of waiting (idea, Alex, 2026-12-29)

**Question.** While `go_home` drives and during the hold after it (up to about 1 s), other commands on the motor behave in three ways: `turn`, `go_to`,
`go_zero`, `go_home` and `set_zero` (default mode) wait in `wait_not_homing` and then run; `start` raises `MotorError`; `stop` sends nothing. Should
they all be refused at once instead, so that a command returns an expired token and nothing waits ("the motor refuses to be taken while it homes")?
The student would use `wait_for_halt` to wait.

**Gains.** One rule instead of three. `wait_not_homing`, `_HOMING_POLL_MS` and the ordering reasoning around the `begin_homing` invariant (the comments
in `go_home`) go. No command fires up to 1 s after it was issued. A second `go_home` becomes a no-op. It matches the hardware, where the motor ignores
commands during the drive anyway. Refused commands would no longer expire `go_home`'s own token (today every `_acquire` does).

**Objections and Alex's answers (2026-12-29).**
- **Silent loss of a button press during the first second.** Handling input before all components are ready is the student's job anyway; the wait is a
  small convenience, not a requirement. It also protects little: several presses in that second expire each other (each `_acquire` expires the waiting
  command before it), so only the last one runs. Weak objection.
- **`is_expired` would mean two things** (replaced by a new command, refused by the old one). From the student's side the question is "was my command
  accepted and executed?", and both cases answer it the same way. Not an objection.
- **Order of checks.** A refused command tests the homing flag before `_acquire()` and returns a token that was never acquired (as `set_zero` does in
  expert mode: `Token()`, `_expire()`); `stop` during homing leaves `go_home`'s token alone. The code has been reorganized since this was first judged
  awkward: the four wait sites (`set_zero`, `turn`, `go_to`, `go_home`) share the same two lines (`await wait_not_homing(...)`, then
  `if token.is_expired: return token`), so the change is now mechanical. Re-check when it is done.
- **"The latest command wins".** Waiting keeps it (the newest command runs, after the hold); refusing makes the first command win for this one case,
  because `go_home` cannot be taken over. Accepted as honest, since the motor really does refuse.

**One real requirement left: the student needs a way to wait for the end of the hold.** `wait_for_halt` does not cover it: the shaft stands still at
arrival, about 0.5 s after the frame, but the hold lasts to about 1 s, so a command sent right after `wait_for_halt` would be refused for up to about half
a second more. Either `wait_for_halt` also waits until the motor accepts commands again, or a separate wait does.

**Status.** Implementation left for later (Alex). The case for refusing is stronger than first written: only the missing wait and the inversion of "latest
wins" remain. If it is done, do it together with "Deferred: the homing state moves from `_MotorController` into `PlanetXSmartMotor`" (same code), refuse
silently, and document the rule at `go_home`, `stop` and `start`.

## Order and dependencies

- **The zero-angle retry stays for the first version** (Alex, 2026-12-30: stray zeros still occur, 1 each in ledger rows 36 and 45). Drop it only after a clean
  `code_stage4e.py` stress gate per Nezha (V 1.0.2 and V 1.0.3, 0 stray zeros) and his OK (section above).
- **Deferred with no date (Alex, 2026-12-28 and 2026-12-29):** the pause per motor, step 2 of the controller as the one gate, the homing
  hold in the motor, the two invariants that hold by convention, the signed speed method and the question of refusing instead of waiting during the homing hold (sections above). A pause per motor needs a multi-motor program that
  hits noticeable read latency behind another motor's commands.
