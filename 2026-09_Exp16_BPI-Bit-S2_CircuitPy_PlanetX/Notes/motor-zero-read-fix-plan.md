# `PlanetXSmartMotor`: the zero-read fix and asynchronous waits — work plan of the first refactoring round

Work plan for the session that refactors the motor driver. This document is concluded and holds the decisions (D-ZR1 to D-ZR42). Open motor work
(review items T9 to T11 and deferred options) lives in `Notes/motor-review-todo.md`. A reader with no chat history starts at "How to use this document".
Companions: `Notes/motor-async-read-plan.md` (the analysis of asynchronous reads: costs, options, the read algorithm with its correctness
argument, the board experiments and their gates), `Notes/motor-review-todo.md` (the one home for open motor work), the archived
`Notes/archive/motor-zero-read-open-items.md`, and the evidence in
`Notes/hardware/EF05071_smart-brick-motor.md`, section "Board findings: the zero-read bug" (called "the hardware note"; conclusions C1 to C29,
runs S1-n, S2-n, S3-n).

## Status

| Item | State |
|---|---|
| Last updated | 2026-12-26 |
| Library now | The refactored library (host-tested against a model of the controller, 1478 tests; on the board since 2026-12-20, Status "Round"): `_MotorController` in `lib/planetx/motor.py` holds the pause stamps, the frame counter, the reader lock and the hold of `go_home`; `I2CDevice` (`lib/planetx/i2c.py`) is generic again; the reads of `PlanetXSmartMotor` are coroutines; `go_home` keeps the student zero and `home_position()` exists. Tests: `tests/test_planetx_zero_read_gate.py` (the model, the rules, the stress script on a virtual clock) |
| Round | Steps 1 to 7 of the work order (section 6) are built, host-tested and committed. Step 8, the board run, is done on one Nezha (V 1.0.2, 2026-12-20): the first `code_stage4c.py` run found two defects of `turn`; probes settled their cause, both are fixed (D-ZR19 to D-ZR21), and then `code_stage4c.py` and twice `code_stage4e.py` passed (experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`). `go_to` is now a relative move at its speed (D-ZR22), host-tested, not yet run on the board. Open: a board run of `code_stage4c.py` E7 and E8 for the new `go_to`; the probe `code_stage4g.py` (the target speed after power-on); a repeat on the V 1.0.3 Nezha |
| Decisions | D-ZR1 to D-ZR9 are Alex's; D-ZR10 to D-ZR18 are details the AI decided under Alex's grant to decide details (section 7) |
| Board | The raw-frame bench `code_stage4d.py` ran nine times (experiment log `Notes/hardware/EF05071_bench-log.md`) and settled every board question of this round, the readiness tests included (archived in `Notes/archive/motor-zero-read-open-items.md`, section 2). `code_stage4c.py` ran twice on the library (hardware note, series S5 and S6), `code_stage4e.py` twice (S6); raw logs in `Notes/hardware/logs/`. Alex copies files and sends logs; the AI writes nothing to the board (section 6, step 8) |
| Evidence | `evidence-supported`: one Nezha (firmware V 1.0.3), one MCU board, small counts. Nothing is `verified` |

## How to use this document

1. Read the digest and conclusions of the hardware note section named above (about 10 minutes). Without it the rules are unmotivated.
2. Read sections 1 to 6 here, then section 4 of the async plan (the read algorithm and why it is correct).
3. Read the live `lib/planetx/motor.py`, `lib/planetx/i2c.py`, `lib/planetx/ports.py`; look functions up by name, not by line number.
4. Host tests: the virtual environment's own `pytest` binary on `tests` (`<venv>/bin/pytest -q tests`; `python -m pytest` fails because the
   repository's `code.py` shadows the standard library's `code`). 1478 passed on 2026-12-20.

## 1. Goal and scope

**Goal.** No path of the library can put the Nezha motor controller into the zero-read state or silently use a wrong reply, and no motor wait
stalls the other tasks. The zero-read state cannot be repaired by software (only a Nezha power cycle clears it), so prevention is the
deliverable. The student library does not try to detect the state (Alex, 2026-12-19): a zero angle is a legitimate reading (after power-up, after
`go_home`), and a timeout would fight other code that takes the motor. Detection stays a development tool (the probe's canary).

**Motivation for asynchronous waits.** The LightTower tutorial needs one motor, but later projects orchestrate several motors cooperatively in
parallel; every blocking wait in a motor read takes loop time from all other tasks (the async plan, section 2.3).

**In scope.** `lib/planetx/motor.py`, `lib/planetx/i2c.py`, `lib/planetx/ports.py`, the host tests, the two benches (`code_stage4c.py`,
`code_stage4d.py`), docstrings, the notes named above. **Out of scope.** Other PlanetX elements; a controller abstraction for other boards;
repairing the firmware; a hardware emergency stop (the library `stop()` is not one).

## 2. Facts that bind the design

Evidence IDs are the hardware note's.

| ID | Fact | Evidence |
|---|---|---|
| F1 | A command frame for motor p (move `0x70`, stop `0x5F`, start `0x60`) followed with no pause by a read request for the same motor p made every later angle and speed read return 0; the first pair did it in 3 of 3 runs | C1 |
| F2 | The failure rate of the full library turn pattern falls by a factor of 10 per about 120 us of pause after a command: 0 to 250 us failed, 500 us passed 25 rounds; no sharp threshold | C4, Statistics |
| F3 | A command for one motor followed directly by a read or a command for the other motor: no lasting failure in 559 pairs; 2 single zero replies in 279 checked reads right after a move of the other motor | C2, C3 |
| F4 | The speed-limit frame (`0x77`, port 0) followed directly by a read (300 pairs) or a move (100 pairs) caused nothing | C2 |
| F5 | A read followed directly by anything is harmless; a move for p followed directly by a stop for p (12 pairs) caused nothing | C5, C2 |
| F6 | A stop for the other motor whose frame starts 1 ms or more after the end of a read request, before the fetch, turns that one reply into 0 (no lasting damage); started 0.1 to 0.5 ms after the request it leaves the reply intact. The frame itself takes about 1.1 ms on the wire. Other command types and the same motor were tested only at no pause (reply intact) | C8 |
| F7 | One reply buffer for all motors: a second read request before the fetch replaces the first reply (last request wins) | C8 |
| F8 | A fetch 4 to 24 ms after the request returns the right value | C8 |
| F9 | The failed state is silent: no I2C error, the version request works, the motors move, every angle and speed read is 0 | C7 |
| F10 | A zero angle is legitimate right after a Nezha power cycle (the count starts at 0) | S1-1, S1-4b |
| F11 | 200 frames of move-and-stop for one motor with no pause and no rest were followed by the Nezha leaving the bus; not reproduced by 12 paced pairs | C9 |
| F12 | `supervisor.ticks_ms()` costs 4.5 us, allocates nothing, advances in irregular steps of 0.79 to 1.95 ms, wraps at 2**29 ms; `time.monotonic_ns()` 13.9 us and about 12 bytes per call; one `await asyncio.sleep_ms(0)` about 0.5 ms alone, 1.5 to 3.4 ms next to three busy tasks | Statistics |
| F13 | The vendor's MakeCode code busy-waits 4 ms before every angle or speed request, 4 ms between request and fetch, and 4 ms after an absolute move (`0x5D`) before any next frame, with the comment "no other task may be inserted, otherwise there is a BUG" at that last wait. Its MicroPython driver has no wait before a request | C10 |

## 3. Rules the implementation must satisfy

Each rule is testable on the host with the controller model (section 5.6).

- **R1. Pause after commands.** After every command frame (`0x70`, `0x5D`, `0x60`, `0x5F`, `0x1D`, `0x77`), no read request goes to the controller
  for about 4 ms (stamp `ticks_ms() + 6`: more than 3.9 ms; async plan S14): a command that lands inside a pending read of the same motor needs
  more than 2.6 ms before the next request (hardware note, C13). After an absolute move (`0x5D`) no frame at all goes out for
  about 4 ms (stamp `+6`: more than 3.9 ms), as in the vendor's code: two absolute moves of one motor 1 ms apart killed the reads on the board, 2 ms
  apart did not (hardware note, C14). The zero command (`0x1D`) gets the plain pause: reads 0 to 8 ms after it stayed alive (C15). A new stamp never shortens a running pause. Commands after
  commands and reads after reads need no pause (F5).
- **R2. One pause for the whole controller.** All four motors share it (F3, F7). A pause per motor is a deferred option (`Notes/motor-review-todo.md`,
  "Deferred: a pause per motor"): the controller object keeps it a local change (one stamp per motor beside the whole-controller stamp), without a general channel mechanism.
- **R3. Read exclusivity by detection.** Between a read request and its fetch another task may send a command (commands never wait, R6). The read
  counts every frame sent to the controller and compares the count before its request and before its fetch; any frame in between discards the
  reply (F6, F7). No `await` between the check and the request, nor between the check and the fetch.
- **R4. Bounded interference.** One budget of 3 interferences per read, shared by the wait for the pause (a command that moves the pause forward
  counts once per re-check) and the wait for the reply (a frame after the request counts once); the 4th raises `RuntimeError` naming the cause
  ("other code keeps sending commands"). Alex, 2026-12-19; the alternative, a time limit of about 50 ms per read, is a local change.
- **R5. Every wait yields, except in plain methods.** Waits inside a coroutine use `await asyncio.sleep_ms(...)`. Plain methods (`stop`, `start`,
  `set_zero`, `deinit`) stay plain student calls (`go_home` is an awaited move like `go_to`): a command itself never waits, except for a running hold after an absolute move,
  which a plain method waits out with a blocking sleep of at most about 5 ms. The one blocking read is private, inside `set_zero()` without an
  argument. The bus lock is never held across an `await` (convention of `ports._lock`).
- **R6. Commands never wait for reads.** `stop()` starts at once; a read that it interrupts is detected (R3) and retried after the pause (R1).
- **R7. Scripts that send raw frames** keep at least 3 ms between a command and the next read request of the same controller, about 4 ms if
  the command can land inside a pending read of the same motor (C13) (`code_stage4d.py`: class `Wire`; its experiments M7 to M9 and M14 break
  this on purpose, last in the run order). A script that wants to see a reply
  wiped by a command must start that command 1 ms or more after the end of the request (F6).
- **R8. Documents.** `I2CDevice` returns to a generic I2C device; its promise "no other task runs in the middle of an exchange" stays true there.
  The motor docstrings say which calls need `await`. The hardware note keeps the status of the fix current.

## 4. Sequences that put a read right behind a command

All covered by R1 through the controller object (section 5). Listed so that tests cover each one.

| Path in `lib/planetx/motor.py` | Sequence |
|---|---|
| `turn` (degrees, turns) | read of the start count, then speed limit and move back to back, then the first poll of `_wait_turned` |
| `turn` (seconds) | speed limit, move; no read |
| `go_to` | optional speed limit, absolute move (holds every frame about 4 ms), first poll of `_wait_student` |
| `set_zero()` without argument | stop, then the private blocking read of the angle |
| a student's `start`, `stop`, then a read | command, then `await motor.angle()` (or another read) |

## 5. Design (decided 2026-12-19; built 2026-12-20)

### 5.1 `I2CDevice` stays generic

`lib/planetx/i2c.py` returns to the committed shape: `write`, `readinto`, `write_then_read(out, into, settle_s=...)`, no pause logic, no shared
state; `I2CBus._device_states` is gone (review items T5 to T7).

### 5.2 One motor-controller object per controller, in `motor.py`

A private class (working name `_MotorController`) holds the rules of the Nezha V2 motor controller and nothing general: the read stamp (no read
request before it), the hold stamp (no frame at all before it, set by the absolute move), the frame counter, the reader lock (`asyncio.Lock`;
`lib/asyncio/lock.mpy` is present), and one `I2CDevice`. One instance per controller, found through a module-level dictionary in `motor.py`
keyed by the bus object and the address (the four motors on one Nezha share it); host tests clear that dictionary per test. Its docstring opens
with what the controller does wrong and what the object guarantees, then the rules (review item T7). Clock: `supervisor.ticks_ms()`, host
fallback `time.monotonic_ns() // 1000000`, modulo 2**29.

The class carries a maintainer comment on why the pause is for the whole controller and not per motor (Alex, 2026-12-19), with this content: the
only gain of a pause per motor is a read of one motor that comes within about 4 ms after a stop, start or relative move of another motor; it could
go at once instead of waiting up to about 4 ms. Nothing else improves: two reads of different motors still take turns (one reply buffer); the 4 ms wait
for the reply stays shared (a frame for any motor during that wait can wipe the reply); `turn` sends the speed limit first, a frame for the whole
controller; `go_to` holds every frame for 4 ms anyway. A pause per motor, if a program ever needs it, is one stamp per motor beside the
whole-controller stamp (`Notes/motor-review-todo.md`, "Deferred: a pause per motor").

Methods:

- `command(frame, *, hold=False)`: plain. Keeps a copy of a frame for a motor held by `go_home` (see 5.7); otherwise waits out a running hold
  (blocking, 6 ticks at most), writes the frame, counts it, stamps the pause (`_PAUSE_TICKS`, 6 ticks).
- `async read(frame, dest, settle_ms, retry_zero)`: the read of the async plan, section 4.2: reader lock; wait out the pause with
  `await asyncio.sleep_ms(0)` re-checks; mark the count; request; `await asyncio.sleep_ms(settle_ms)` (4 ms, async plan S13); compare the count;
  fetch; budget R4 (`retries` counts every discarded read); one retry of a zero angle (angle only, a second zero is accepted).
- `read_blocking(frame, dest, settle_ms, retry_zero)`: private use by `set_zero()` only; waits the pause and the settle with blocking sleeps, counts
  its request (an asynchronous reader in its window sees the frame and retries); also reads a zero angle once more.
- `begin_homing(motor)`, `end_homing(motor)`, `async wait_not_homing(motor)`: the hold of `go_home` (5.7).

### 5.3 Student API after the round

- Reads are coroutines: `await motor.angle()`, `await motor.motor_count_tenths()`, `await motor.speed()`, `await motor.angular_velocity()` (Alex,
  2026-12-19: tokens and values come from awaited calls in this design). One way to read; no synchronous public read.
- `turn`, `go_to`, `go_zero` stay coroutines and poll through the asynchronous read.
- `stop`, `start`, `set_zero`, `deinit` stay plain methods (R5); `go_home` is an awaited move that keeps the student zero; `home_position()` is a
  plain method (5.7).
- No new error for dead reads, no timeout in `turn` or `go_to` for a shaft that moves (section 1; a shaft that stands still, D-ZR42).

### 5.4 Commands inside a read's window: no fallback needed

Bench experiment M2 found that a command sent between a read request and its fetch always takes effect (90 of 90; async plan, gate G2), so
commands never wait for a pending read. Had it failed, a plain command would have waited (blocking) until the reader had fetched.

### 5.5 Review items folded into the round

T1 (`_send` receives the frame it sends), T2 (one wrap on the way to the `go_to` frame), T3 (comment on `(tenths + 5) // 10`), T4 (comment on the two
angle bytes; `wire_degrees` becomes `motor_target`), T5 to T8 (sections 5.1 to 5.3). Board answers that resolve TODOs in `lib/planetx/motor.py`: an
absolute move goes to the nearest pose and never unwinds (C16), so `go_to`'s within-one-turn wait stays and its multi-turn TODO closes; path byte 2
turns with the count rising and 3 with it falling (C16), so the path-byte TODOs close. The zero command is `go_home()` (Alex, 2026-12-19): an awaited
move with a token that ends when the count reaches 0 (C15); a stop expires the token but does not halt the shaft on its way home (C15, said in the
docstrings of `go_home` and `stop`); it is in the library, with host tests.

### 5.6 Host tests: the controller model

`tests/test_planetx_zero_read_gate.py` holds a model of the controller on a virtual clock (the library's tick counter, blocking sleeps and
`asyncio.sleep_ms` all advance it): one reply buffer; a command 1 ms or more after a request wipes the pending reply; a read request for motor p
less than 1 ms after a command for p kills all later reads; every frame after an absolute move is timed; the zero command loses later commands
of its motor during the drive home and until 400 ms after it. The tests check that a stop from another task during a read is detected and
retried, that the budget raises on the 4th interference, that the hold delays a plain command, that reads after reads add no wait, and the wrap
of the tick counter. The stress test runs `code_stage4e.py` on a virtual-time event loop.

### 5.7 Home and the student frame (Alex, 2026-12-20)

The motor's home is of little use as a student reference: the zero command never unwinds counted turns (a conveyor belt that needs several turns
cannot be reset by it), and the home is a fixed marked pose on every motor (thin lines on the body and red disk; hardware note, C15, C17, C28). The vendor's MakeCode blocks also reset the
student's relative zero at every "set servo to zero" and offer no block that moves to the relative zero (C19). So the library keeps the home in
the background:

- `go_zero()` turns to the zero of the student frame (`set_zero`), as `go_to(0)` does today: the nearest pose with student angle 0, within one
  turn (an absolute move, C16; it does not unwind counted turns either).
- `go_home()` drives the shaft home and waits as today, but **does not move the student's zero**: it shifts `_zero_offset` by d - C, where C is the
  count just before the zero command and d the shaft's signed distance from home at the command (the motor frame then counts from home: old count =
  new count + C - d). The jump J the motor shows right after the command is only about d: already about 9 degrees short at 120 degrees from home (C28), capped near
  +157 and -162 degrees, and on the minus side near half a turn first about -102 degrees (C17, C28; M18, M19). So: (1) J = the read of largest size among
  reads every few ms from the command until the count starts to move (the shaft rests about 40 ms); its sign is the side the motor takes. (2) If this
  object has already run `go_home` (the count counts from home), d = C wrapped to that side (into 0 to 3599 tenths or -3599 to 0), which is exact; if
  that d and J differ by more than about 30 degrees, the Nezha was power-cycled in between and (3) applies. (3) Otherwise (the first `go_home`, the
  count counts from the power-on pose) d = J: the student zero then moves by J's error — up to ~9 degrees already at 120 degrees, up to about 22 degrees from more than 155
  degrees away from home (recognizable: J at the cap or in the -102 phase). No read before the command can avoid this: before the first zero command
  no read tells where home is (C17). The docstring says so and gives the remedy: call `set_zero()` after the first `go_home()` when an exact zero
  matters.
- **`go_home` returns, and holds later commands for that motor, until 1 s after the zero command** (and the count within 3 degrees of 0). A move sent
  during the drive or up to 200 ms after it is lost, from 400 ms after it acts (C18; M15, M20), and the vendor waits 1 s too. Every command of that
  motor from any task (`turn`, `go_to`, `start`, `stop`, `set_zero`'s stop) waits in the controller object until then and goes out in order:
  `turn`, `go_to` and a second `go_home` of that motor wait with `await` before they send anything; a plain method (`start`, `stop`, `set_zero`'s
  stop, `deinit`'s stop) cannot wait, so the controller keeps a copy of its frame and `go_home` sends the copies in order when it returns (it also
  does when `go_home` is cancelled). `go_home`'s token still expires at the first of them, as today, and `go_home` returns 1 s after its command
  also then, because it is the one that sends the held frames. The other motor is not held (M9). A stop is held too: the motor ignores it during
  the drive anyway (C15).
- New `home_position()`: the home's angle in the student frame, in whole degrees 0 to 359 (`(-_zero_offset) % 3600` rounded, since the motor
  frame counts from home after `go_home`); `None` until `go_home()` has run on this object, because before that the motor frame counts from the
  power-on pose and no read tells where home is (C17). It sends nothing and does not wait, so it is a plain method. Caveat for the docstring: after
  a Nezha power cycle while the program runs, the motor frame counts from the new power-on pose again and the value is stale; the library cannot
  detect that (a count of 0 is a legitimate reading).
- `set_zero()` is unchanged; `home_position()` follows it (the home stays where it is, its student angle changes).
- Host tests: a second `go_home` keeps `await motor.angle()` of a pose unchanged exactly, the first within the model's jump error (the model jumps the
  count with a cap and an early -102 phase, as the board does); `home_position()` is `None` before `go_home` and the student angle of the home
  afterwards, also after a `set_zero`; a stop during `go_home` still expires the token and leaves the student zero shifted correctly; a `turn` from
  another task during the drive or right after it is held and then acts (the model loses commands until 400 ms after arrival); `await go_home()` then
  `await turn(...)` turns.
- Not in this round: a move that unwinds counted turns (Alex's conveyor example). Today a `turn` by the counted amount does it.

## 6. Work order (steps 1 to 7 done, step 8 open)

1. **Controller object and generic `I2CDevice`** (sections 5.1, 5.2), with the model tests moved to it; the existing behaviour (pauses, hold) stays
   identical, so all tests keep passing. Done.
2. **Asynchronous reads** (5.2, 5.3): the public reads become coroutines; `turn` and `go_to` await them; `set_zero()` uses the private blocking read.
   Update every docstring and example that calls a read. Done.
3. **Home and the student frame** (5.7): `go_home` keeps the student zero (d from the count or from J), returns and holds later commands for its motor
   until 1 s after the command, new `home_position()`, docstrings, host tests; the controller model loses commands until 400 ms after the drive home
   and jumps with the board's cap. Done.
4. **Review items T1 to T4** (5.5). Done.
5. **Benches**: `code_stage4d.py` experiment M5 polls the library's `angle()` and must `await` it; `code_stage4c.py` calls the library throughout and
   is checked against the new API. Done (`code_stage4.py` awaits its angle read too).
6. **Stress script** (host-checked, board later): two motors, a poller task per motor, a task that sends `stop()` at random times, `turn` loops with
   varied amounts, 50 rounds or more; it counts retries and fails on a wrong-motor value or the zero-read state. Done: `code_stage4e.py`; its host
   check runs on a virtual-time event loop in `tests/test_planetx_zero_read_gate.py`.
7. **Documents**: this plan's status, the async plan's status and decisions, the hardware note's status of the fix, `motor-review-todo.md` (remove the
   done items). Done.
8. **Board, by Alex** (open): no further `code_stage4d.py` run is planned (runs 1 to 9 done); on a power-cycled Nezha `code_stage4c.py` E0 to E9
   on the refactored library, then the stress script `code_stage4e.py` (Alex adds its line to `.vscode/cpfiles.txt`). Results go into the hardware
   note and the async plan; a failure reopens the part of the design that the failing check covers.

## 7. Decisions

| ID | Decision | Date |
|---|---|---|
| D-ZR1 | One pause for the whole controller; a pause per motor stays a local change (R2) | Alex, 2026-12-18 |
| D-ZR2 | Pause `ticks_ms() + 6` after commands (async plan S14); about 4 ms after `0x5D` (all frames), confirmed by M8 (C14); after `0x1D` the plain pause, since M9 found the 4 ms not needed (C15) | Alex, 2026-12-18 and 2026-12-19; board 2026-12-19 |
| D-ZR3 | No detection of the zero-read state in the student library (section 1) | Alex, 2026-12-19 |
| D-ZR4 | `set_zero()` without argument stays plain, with a private blocking read | Alex, 2026-12-19 |
| D-ZR5 | The speed-limit frame starts a pause like every command | 2026-12-16 |
| D-ZR6 | 3 interferences per read, shared by both waits, then `RuntimeError` (R4) | Alex, 2026-12-19 |
| D-ZR7 | Asynchronous reads are built in this round, before the board run; M2 found that every command acts inside a read's window, so the fallback of 5.4 is not needed | Alex, 2026-12-19; board 2026-12-19 |
| D-ZR8 | Pause rules live in a motor-specific object, `I2CDevice` stays generic; every wait in a coroutine yields | Alex (review T6 to T8), 2026-12-19 |
| D-ZR9 | The home stays in the background: `go_zero` uses the student frame, `go_home` does not move the student zero, `home_position()` gives the home in the student frame (5.7) | Alex, 2026-12-20 |
| D-ZR10 | `go_home` returns and holds every later command for its motor until 1 s after the zero command; it keeps the student zero with d from the count when the count already counts from home, else from the jump J (5.7); board runs 7 to 9 (M15, M17 to M20) | AI, 2026-12-20, under Alex's grant to decide details |
| D-ZR11 | The two tests of the per-motor pause seam (`test_with_a_channel_per_motor_*`) are removed with the seam: the controller object has no channels (R2: a pause per motor is a local change when needed, without a general channel mechanism) | AI, 2026-12-20 |
| D-ZR12 | A read sends one of two request frames that belong to the motor object and never change (`_angle_request`, `_speed_request`): a read waits at an `await` (the lock, the pause, the gap) while other code of the same motor refills a command buffer (`_async_command_buf`) | AI, 2026-12-20 |
| D-ZR13 | `turn`, `go_to` and `go_home` return their token without sending their move when another task took the motor while they waited (for the first read, or for the hold of `go_home`); a stop from another task thus wins | AI, 2026-12-20 |
| D-ZR14 | The blocking read of `set_zero()` also reads a zero angle once more (a stray zero would silently become the new zero mark); its docstring says it blocks the loop for about 10 to 20 ms | AI, 2026-12-20 |
| D-ZR15 | Held commands (5.7): plain methods keep a copy of the frame in the controller and `go_home` sends the copies in order when it returns (also when cancelled); `turn`, `go_to` and a second `go_home` wait with `await`. `go_home` returns 1 s after its command also when its token expired, because it sends the copies. The wait is a poll of 10 ms | AI, 2026-12-20 |
| D-ZR16 | `go_home` reads the count once before the command (the count C of 5.7) and then reads the jump for at most 80 ms, stopping when a read is smaller than the largest by more than 5 degrees (the count runs down); the side test of 5.7 (2) uses 30 degrees | AI, 2026-12-20 |
| D-ZR17 | Review item T2: `_to_motor_reference` is removed; `go_to` wraps once, in `_normalized_degrees_from_tenths`; `set_zero(degrees)` wraps its own offset. `go_to`'s `target` is not wrapped, because `_close` wraps the difference | AI, 2026-12-20 |
| D-ZR18 | The controller counts discarded reads in `retries` (for tests and the stress script). The stress script is `code_stage4e.py`; it is not in `.vscode/cpfiles.txt` (Alex adds the line) | AI, 2026-12-20 |
| D-ZR19 | `turn` reads the start count first and then sends the speed limit and the move back to back, with no `await` between them (board: the limit is one setting for all motors, also when a frame names a motor, and a relative move takes the limit current at its frame; hardware note C21, C23) | AI, 2026-12-20, under Alex's grant to run the experiment |
| D-ZR20 | `turn` in degrees or turns waits on the motor's own count, not wrapped: until it is within 3 degrees of start plus or minus the amount (`_wait_turned`, replacing the sum of steps modulo one turn; board: C22, C23). No speed reply and no "two equal reads" in the rule: the speed reply lags the count by 200 to 300 ms, and equal reads happen while turning at 2 percent | AI, 2026-12-20 |
| D-ZR21 | The poll of `_wait_turned` follows Alex's proposal: every `_poll_ms` = 29 ms while the move is far from its end, at once when the time to the end, estimated from the last two reads, is below `_NEAR_MS` = 50 ms, a constant of its own that does not depend on `_poll_ms` | Alex (idea, 29 ms and 50 ms on 2026-12-21), AI, 2026-12-20 |
| D-ZR22 | `go_to` is a relative move `0x70` by the distance from the angle read first (the short way, or the forced direction), at its `speed`, default 100 percent (no longer "the previous speed"); the absolute move `0x5D` ignores the speed (C23). One path for every speed; no angle kept in the object (a read costs about 10 ms; a kept angle goes stale without notice). A shaft within half a degree of the angle gets a stop and the call completes. The hold logic for `0x5D` is removed (D-ZR24) (experiment log section 6, item 1) | Alex, 2026-12-21 (AI's details) |
| D-ZR23 | Board probes without buttons: `code_stage4f.py` (probe P1 to P4) and `code_stage4c_autorun.py` (runs `code_stage4c.py`'s experiments in a given order, via `code_stage4c.AUTORUN`; `code_stage4c.py` then runs its `main` only as `/code.py`) | AI, 2026-12-20 |
| D-ZR24 | The hold logic for the absolute move `0x5D` is removed from `_MotorController` (`_hold_until`, `command(hold=...)`), since nothing sends `0x5D`; its frame entry in `lib/planetx/motor.py` keeps a warning: no frame of any kind for at least 4 ms after it (vendor; board C14). Evidence references in `motor.py` name the file (`Notes/hardware/EF05071_smart-brick-motor.md`, C<n>), not only the conclusion number | Alex, 2026-12-21 |
| D-ZR25 | A new motor object sends a stop at construction (the first write to the controller, so a missing Nezha raises `OSError` there and the port stays free); the controller then counts as possibly driving the shaft (`_at_rest_from` is `None`; named `_may_move` until 2026-12-30) | Alex, 2026-12-21 |
| D-ZR26 | Before its start read, a `turn` (degrees, turns) or `go_to` whose shaft may still move sends a stop and reads the count back to back until it changed by at most 2 tenths over 20 ms (`_read_until_still`); the last read is the start. Superseded during the settle: returns expired. Not still within 1 s: `MotorError`. After a move that arrived: no settle. Stillness from the count, not the speed reply (it lags 0.2 to 0.3 s). `go_to` with the shaft standing within half a degree sends nothing | Alex and AI, 2026-12-21 |
| D-ZR27 | `MotorError(RuntimeError)`, exported by `planetx`: raised by the settle cut-off and by a read that other code keeps disturbing | Alex, 2026-12-21 |
| D-ZR28 | `async wait_for_halt(timeout_ms: int = 1000) -> bool` (renamed from `timeout=1.0` on 2026-12-27 to match `duration_ms`/`interval_ms`/`pause_ms` across `display`, `neopixel`, `light`): same stillness rule, sends nothing, takes no token, leaves `_may_move` as it is. A property for the current token: future extension | Alex, 2026-12-21 / 2026-12-27 |
| D-ZR29 | The target speed frame `0x77` is skipped when `_MotorController.target_speed` holds the same value; it starts `None` and is forgotten only after a failed write: `code_stage4g.py` P6 (log deployment 7) found that no other frame the library sends changes the setting. A Nezha power cycle while the board runs is not worked around | Alex, 2026-12-21 |
| D-ZR30 | `_MotorController.stray_zeros` counts angle reads whose first reply was 0 and the repeat not; `code_stage4e.py` prints it. The zero retry is dropped once several stress runs on both Nezhas show 0 (`Notes/motor-review-todo.md`, "Deferred: drop the zero-angle retry once the library is mature") | Alex, 2026-12-21 |
| D-ZR31 | Superseded by D-ZR32. It set two read cool-downs: 3 ticks (more than 1.5 ms) after a plain command, 6 ticks after a command sent while a read request waited for its fetch | Alex, 2026-12-21 |
| D-ZR32 | One read cool-down: `_COOLDOWN_TICKS` = 6 (more than 3.9 ms) after every command; `_request_open` removed. The short one of D-ZR31 let the controller go into the zero-read state in 2 of 2 board runs, 6 ticks passed (hardware note C24; archived `Notes/archive/motor-zero-read-open-items.md`, defect D). Alex: a check of 1.5 and 2.5 ms is not worth it (the gain is at most about 1.5 ms of latency on a read right after a command) | Alex, 2026-12-21 |
| D-ZR33 | Start check in the end-of-turn wait of `turn` and `go_to`: a shaft that has not moved by more than 1 degree (`_STARTED_TENTHS`) within 0.5 s (`_START_LIMIT_MS`) of the move frame gets a stop and `MotorError` (no motor in the port, a held shaft, a speed too low, dead reads), instead of a wait for ever; a stall in the middle of a turn still waits without limit. Board: E12, run 14 (empty ports raised after 578 to 613 ms) | Alex, 2026-12-21 |
| D-ZR34 | One lowest speed for `start`, `turn`, `go_to` and `go_zero`: 8 percent (`_MIN_SPEED`, "for now"); a speed from 1 to 7 raises `ValueError` before anything is sent; a speed of 0 raises as well: in `start` (D-ZR39), and in `turn` and `go_to` (a move at 0 could never arrive; AI detail, Alex agreed). Data: `start` did not move the shaft in 36 of 100 starts at 5 percent, 3 of 100 at 6, 0 of 100 at 7 and 8 (hardware note C27). The low-speed benches (`code_stage4c.py` E11, E13; `code_stage4h.py`) replace the check for themselves. Board: run 18 | Alex, 2026-12-21 |
| D-ZR35 | The stillness rule keeps its quiet window `_STILL_MS` = 20 ms (2 tenths). With 20 ms it took a shaft driven at 1 or 2 percent for still (6 of 20 traces, up to 24 ms within 2 tenths); since D-ZR34 no command drives a shaft below 8 percent, and at 7 percent the longest such stretch was 9 ms. Left: in 1 of 20 stops the rule missed the last 0.6 degrees of a coast (harmless for `turn` and `go_to`, small for `set_zero`); 50 ms would catch it at about 30 ms more per wait after a stop (hardware note C25; experiment log section 6, item 10) | Alex, 2026-12-21 |
| D-ZR36 | The library's comments follow the hands-on checks (hardware note C28): a switched-off Nezha fails when the bus is opened, with `RuntimeError` from `busio` (no pull-ups), not with `OSError` at the first stop; the jump after the zero command is short by about 9 degrees already at 120 degrees from home (the comments said "a few degrees"); `go_home` stops within about 4 degrees of the home marks and the count reads 0 there. No code change: construction raises either way and leaves the port free | AI detail, 2026-12-22 |
| D-ZR37 | Keep the zero retry (a read of all zero bytes is read once more) until the library is otherwise final; then drop it after one more stress run per Nezha with 0 stray zeros (so far one run each on V 1.0.2 and V 1.0.3, 0 stray zeros; `Notes/motor-review-todo.md`, "Deferred: drop the zero-angle retry once the library is mature") | Alex agreed, 2026-12-22 |
| D-ZR38 | One lowest speed of 8 percent for every Nezha, not a limit per firmware: on V 1.0.3 starts failed only up to 3 percent (V 1.0.2: up to 6), but students meet both boards, and a limit that changes with the board is hard to explain (hardware note C29) | Alex agreed, 2026-12-22 |
| D-ZR39 | `start(0)` raises `ValueError` ("to stop the shaft, call stop()") instead of stopping the shaft. The accepted speeds are one closed range, 8 to 100 (`_MIN_SPEED`), for `start`, `turn` and `go_to`; the `stop_allowed` parameter of `_ensure_valid_speed` and the `speed == 0` branch of `start` are gone, and so is the odd return value of `start(0)` (a token that `stop()` had created and nothing would complete). Reverses the decision of 2026-12-28 that `start(0)` sends the stop frame. Tests: `test_start_0_raises_and_sends_nothing_and_leaves_the_running_start_alone`, `test_start_and_the_moves_take_the_lowest_speed_but_not_0`; the bench experiment E14 of `code_stage4c.py` calls `stop()` instead (not yet run on the board). The tutor material that quotes `start(0)` is a to-do (`CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md`, T4) | Alex, 2026-12-29 |
| D-ZR40 | A timed `turn` (`unit=SECONDS`) gets the start check of the other units: half a second (`_START_LIMIT_MS`) after the move frame it reads the count; if the shaft has not moved more than `_STARTED_TENTHS` (1°), the motor is stopped and `MotorError` is raised (the same stop and error as in `_wait_turned`); otherwise the turn waits out the remainder of its seconds. A timed turn has no target count, so it has no arrival check; `amount` is at least 1 second, so the check window always fits. A command that takes the motor during the wait ends the turn with the expired token and no error. Reverses the earlier decision that a timed turn has no start check. Tests: `test_a_timed_turn_whose_shaft_does_not_start_stops_the_motor_and_raises`, `test_a_timed_turn_whose_shaft_starts_runs_for_its_seconds_and_completes`, `test_another_command_during_the_start_check_of_a_timed_turn_ends_it_without_an_error`; bench E14 step 4 of `code_stage4c.py` expects the `MotorError` on the empty port M1 (not yet run on the board) | Alex, 2026-12-29 |
| D-ZR41 | `MotorPort.index` is renamed `MotorPort.number` (`Nezha2.M4.number == 4`): the value is the 1-based port number on the Nezha V2 board, and "index" suggests a zero-based position. Changed in `lib/planetx/ports.py` (parameter, attribute, class docstring), `lib/planetx/motor.py` (`PlanetXSmartMotor.__init__` and the comments "motor number in 1..4"), `code_stage4i.py` and `tests/test_planetx_drivers.py` (`test_motor_ports_carry_their_numbers`). No tutor material quoted the attribute. Done before the first release because a rename afterwards would break student code that reads it | Alex, 2026-12-30 |
| D-ZR42 | The turn that hung after an arrived fast short move (board run 42, V 1.0.3; `Notes/motor-turn-after-arrival-hang.md`) is fixed by two rules in `lib/planetx/motor.py`. **B:** a `turn`, `go_to` or `set_zero` whose start read comes less than `_ARRIVAL_SETTLE_MS` (300 ms, about twice the longest settle, 175 ms, measured in board run 43 on V 1.0.3; Alex) after an arrived move (`_finish_move` sets the tick `_ARRIVAL_SETTLE_MS` ahead in `_at_rest_from`, which replaces the pair `_may_move` and `_arrived_at`: `None` means the controller may still drive the shaft, a tick means it has finished and the shaft stands still from that tick on; Alex, 2026-12-30) reads back to back until the shaft stands still (the 20 ms rule of `_read_until_still`), with no stop frame; a shaft that does not stand still within `_SETTLE_LIMIT_MS` (turned by hand) falls back to the stop-and-settle path. A move that starts later reads once, as before. **C:** in `_wait_turned`, after the start check has seen the shaft move, a quiet stretch (reads within `_STILL_TENTHS` of the stretch's first read) ends the wait: within `_NEAR_STOP_TENTHS` (10°, at most half of the move) of the target after `_NEAR_STOP_MS` (40 ms, about 4 times the longest pause of a driven shaft; Alex; the reads follow each other at once while the stretch runs) the move counts as arrived; farther away after `_STALL_MS` (500 ms) the motor is stopped and `MotorError` raised naming the distance. This reverses the held-shaft decision of 2026-12-28 (a held or blocked shaft far from its target is no longer waited for without end); a shaft that keeps moving is still waited for without limit, so the "no timeout in `turn` or `go_to`" decision holds for moving shafts. The zero-angle retry and `go_home` are unchanged. Tests: `tests/test_planetx_turn_after_arrival.py` (model options `settle_after_move`, `start_shift`, `reply_at_request`), E15 and E14 of `code_stage4c.py`, the `TRACE` switch of `code_stage4e.py`. Board check: runs 43 to 48 of `Notes/motor-turn-hang-fix-plan.md` | Alex, 2026-12-30 |

## 8. Risks and unknowns

- One Nezha and one MCU board carry every count; a second Nezha would make the evidence much stronger.
- Not tested on the board: a speed read (`0x47`) right after a command; 400 kHz; load on the shaft (beyond gentle fingertip braking, C28); long idle periods; a stream of commands faster
  than the pause (F11).
- A task that commands a motor every few milliseconds exhausts the read budget of every motor (R2, R4): the read raises instead of hanging.
- A `turn` or `go_to` on a port with no motor raises `MotorError` after about 0.5 s (D-ZR33; board run 14); the empty port reads 0 for angle
  and speed after a move (`code_stage4g.py` P7). A shaft that does not stand still within 1 s after a stop makes `turn` and `go_to` raise `MotorError`.
- `turn` ends when the count is within 3 degrees of its target, and the board ended relative moves within 0.6 degrees of it; a load that stops the
  shaft short after it started (untested) makes `turn` wait for ever, as there is no timeout by decision (section 1); a shaft that does not
  start at all raises (D-ZR33).
- The student zero after the first `go_home` is off by the error of the jump: up to ~9 degrees already at 120 degrees from home (C28), up to about 22 degrees from more than 155 degrees
  away from home (5.7). Later `go_home` calls keep it exact. The docstring of `go_home` names the remedy (`set_zero()` afterwards).

## 9. Evidence index

Hardware note, section "Board findings: the zero-read bug": digest, conclusions C1 to C20, run catalogue S1-1 to S1-5, S2-1 to S2-13, S3-1 to S3-20,
series S4 (the bench log), statistics, hypotheses (`unverified`). Tools: `scripts/nezha_zero_read_probe/` (`pacing_probe.py`, `pause_tools_bench.py`,
`probe_ctl.py`, `probe_host_dry_run.py`, `README.md`, `MAKECODE.md`). Vendor sources: the async plan, section 9.
