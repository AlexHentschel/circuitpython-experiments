# Fixing the zero-read bug in `PlanetXSmartMotor`: rules, design sketch and work order

Companion of `Notes/motor-async-read-plan.md` (asynchronous reads). Written for the AI session that will refactor the motor driver for both purposes.
A reader with no chat history should be able to start from "How to use this document".

## Status

| Item | State |
|---|---|
| Last updated | 2026-12-16 |
| Phase | **proposal; no library code changed.** The bug is investigated on the board; the fix is designed here, not implemented |
| Evidence | `Notes/hardware/EF05071_smart-brick-motor.md`, section "Board findings: the zero-read bug" (conclusions C1 to C9, runs S1-n, S2-n, S3-n). Status `evidence-supported`: one Nezha (firmware V 1.0.3), one MCU board, small counts. Nothing is `verified` |
| Reference code | git `046db51` plus uncommitted edits of `lib/planetx/motor.py`; another session edits that file too, so look up functions by name, not by line number |
| Decisions open | D-ZR1 to D-ZR6 (section 8). The decisions D1 to D4 of the async plan are separate |
| Board rule | The agent writes to the board only inside an explicit grant from Alex, who also power-cycles the Nezha when a test kills the reads (section 7, board protocol) |

## How to use this document

1. Read the digest and conclusions C1 to C9 of the hardware note section named above (about 10 minutes). Without it the rules below are unmotivated.
2. Read sections 1 to 5 of this document (what must hold, where the library breaks it, the design sketch), then 7 (work order).
3. Read sections 2 to 4 and 7 of `Notes/motor-async-read-plan.md`; section 6 of this document lists what the zero-read findings change in that plan.
4. Do not trust a line number; read the live `lib/planetx/motor.py`, `lib/planetx/i2c.py` and `lib/planetx/ports.py`.
5. Host tests: run the environment's `pytest` binary on `tests` (1416 tests passed on 2026-12-16 before any change).

## 1. Goal and scope

**Goal.** No path of the library may put the Nezha motor controller into the zero-read state or silently lose a read, and if the controller ends up in
that state anyway the student gets a clear error instead of a program that waits forever. The zero-read state cannot be repaired by software (only a
Nezha power cycle clears it), so prevention and detection are the two deliverables.

**In scope.** `lib/planetx/motor.py`, `lib/planetx/i2c.py`, `lib/planetx/ports.py` (the bus object that all motors share), the host tests, the bench
scripts that send frames (`code_stage4c.py`, `code_stage4d.py`), docstrings and the hardware note.

**Out of scope.** Other PlanetX elements (their addresses are not the motor controller; no evidence that they are affected); a controller abstraction
for other boards; repairing the firmware; a hardware emergency stop (the library `stop()` is not one).

## 2. Facts that bind the design

Each fact has a short ID used in the rules; the evidence is in the hardware note (IDs in the last column).

| ID | Fact | Evidence |
|---|---|---|
| F1 | A command frame for motor p (move `0x70`, stop `0x5F`, start `0x60`) followed with no pause by a read of the same motor p made every later angle and speed read return 0; the first pair did it in 3 of 3 runs | C1, S3-11, S3-12, S3-19 |
| F2 | The failure rate of the full library turn pattern falls by a factor of 10 per about 120 us of pause after a command: 0 to 250 us failed (rounds 1, 1, 2, 5, 14), 500 us passed 25 rounds; there is no sharp threshold | C4, Statistics |
| F3 | A command for one motor followed directly by a read or a command for the other motor gave no sticky death in 559 pairs, but 2 transient zero replies (one reply 0, the next fine) in 319 move-then-read-other pairs | C2, C3 |
| F4 | The speed-limit frame (`0x77`, port 0) followed directly by a read (300 pairs) or a move (100 pairs) caused nothing | C2 |
| F5 | A read followed directly by anything is harmless; a move for p followed directly by a stop for p (12 pairs, with a rest after each) caused nothing | C5, C2 |
| F6 | A stop frame for the other motor that reaches the controller later than about 1.5 ms after a read request and before the fetch turns that reply into 0 (one reply, no lasting damage); arriving within 0.5 ms after the request it does nothing. Other command types and the same motor were tested only with early arrival (reply intact) | C8 |
| F7 | The controller has one reply buffer: a second read request before the fetch replaces the first reply (the last request wins) | C8 |
| F8 | A fetch 4 to 24 ms after the request returns the right value, so the wait between request and fetch may be long | C8 |
| F9 | The failed state is silent: no I2C error, the version request still works, the motors still move, every angle and speed read is 0 | C7, Digest |
| F10 | A zero angle is a legitimate reading right after a Nezha power cycle (counts start at 0), so one zero read proves nothing | S1-1, S1-4b |
| F11 | `GS` (200 frames, move 2 degrees and stop for M4, no pause, no rest) was followed by the Nezha leaving the bus; not reproduced by single pairs; cause unknown | C9 |
| F12 | Tool costs on the board: `supervisor.ticks_ms()` 4.5 us, no allocation, steps of 0.79 to 1.95 ms, wraps at 2**29 ms; `time.monotonic_ns()` 13.9 us and allocates about 12 bytes per call; `time.sleep(0.001)` 0.98 to 2.2 ms; one `await asyncio.sleep_ms(0)` about 0.5 ms alone, 1.5 to 3.4 ms with three other busy tasks | Statistics |
| F13 | The vendor's MakeCode extension waits 4 ms before every read request (`readAngle`, `readSpeed`) and 4 ms after a `0x5D` command; its MicroPython driver has no pre-wait. The library port kept only the wait after the request, which is why it triggers the bug | C10 |

## 3. Rules the implementation must satisfy

Each rule is testable on the host with the controller model of section 5.6; R7 and R8 are about scripts and documents.

- **R1. Cool-down after commands.** After a command frame, no read request goes to the controller until at least 1 ms has passed (decision D-ZR2:
  `ticks_ms() + 2`, which measured more than 0.79 ms and at most 1.95 ms). A command frame is every frame without a reply: `0x70`, `0x5D`, `0x60`,
  `0x5F`, `0x1D` and, by decision D-ZR5, `0x77`. Commands after commands and reads after reads need no pause (F5).
- **R2. Scope of the cool-down.** Per controller (all four motors share it) or per motor (D-ZR1). Recommended: per controller. Either way the state
  lives in one object that all motor objects on the same bus and address share, never on the motor object (the motors are separate objects, each with
  its own `I2CDevice`).
- **R3. Read exclusivity.** A read is a request frame, a wait of the settle time (4 ms today), then the fetch. Between the request and the fetch no
  other frame to the same controller may be sent by this library, because of F6 and F7; if one is sent anyway (a command from another task), the read
  must notice and retry. Mechanism: a frame counter per controller, compared before the request and at the fetch (section 5.3). Retries are bounded
  (D-ZR6); after that the read raises `RuntimeError`.
- **R4. No await between the check and the fetch.** After the settle wait, the counter check and the fetch run without an `await`, so nothing can slip
  in between. The request itself and the bus lock follow the existing convention: the bus is never locked across an `await`.
- **R5. Silent failure becomes an error.** A move that waits for an angle (`turn`, `go_to`) must not wait forever when the reads are dead (F9). Rule:
  after a command that must move the shaft, if the angle stays exactly 0 while the angle read before the command was not 0 (F10 excludes the case
  where the start angle was 0 as proof), raise `RuntimeError` with a plain message that names the cause and the cure ("switch the Nezha off and on").
  A generous progress timeout covers the case where the start angle was 0 (D-ZR3).
- **R6. Commands never wait for reads.** `stop()` and the other commands stay synchronous and start at once (async plan, decision S1). They only
  record the cool-down stamp and increment the frame counter.
- **R7. Scripts that send frames.** Every bench or test script that sends raw frames must wait at least 2 ms after a command before it reads the same
  controller. In `code_stage4d.py` (experiments M0 to M6, not yet run on the board) experiment M4 breaks this: it sends the move frame for M3 and
  calls `w.ask(_M3, 0x46)` at once in its polling levels; M5 uses the library, whose `turn` breaks it until the fix exists. M0, M1, M3 and M6 only
  read after reads or after a pause of hundreds of milliseconds. Scripts that deliberately test a command inside a read's window must send the command
  later than 1.5 ms after the request, or they will not see the wipe (F6).
- **R8. Documents.** The `I2CDevice` docstring promises "no other task runs in the middle of an exchange", which stops being true for asynchronous
  reads; the hardware note gets the status of the fix; the module and class docstrings of `planetx.motor` get the error text of R5 without jargon.

## 4. Where the current library breaks the rules

The library sends every frame without a pause (`I2CDevice.write`, `I2CDevice.write_then_read`). The sequences that put a read of the same motor right
behind a command (all in synchronous blocks, so no other code can run in between):

| Function in `lib/planetx/motor.py` | Sequence | Rule |
|---|---|---|
| `turn` (units degrees, turns) | `_send_limit` then `_motor_angle_tenths` (limit then read: harmless, F4); the move `_send` then `_wait_delta`, whose first iteration calls `_motor_angle_tenths` at once | **R1 broken (F1)** |
| `turn` (unit seconds) | the move `_send` then `_wait_seconds`, which reads nothing | fine |
| `go_to` | optional `_send_limit`, then the `0x5D` frame by `_send`, then `_wait_student`, whose first iteration reads the angle at once | **R1 broken** |
| `set_zero()` without argument | stop frame by `_send`, then `_motor_angle_tenths` | **R1 broken** |
| `stop`, `start`, `encoder_zero`, `deinit` | one command frame each | fine alone; a student's `motor.start(...)` followed by `motor.angle()` breaks R1 |
| `angle`, `encoder_tenths`, `speed`, `angular_velocity` (synchronous today) | request, `time.sleep(0.004)`, fetch | R3 holds today only because nothing can run between request and fetch; it stops holding once the wait becomes an `await` |

Also relevant: the loop in `_wait_delta` and `_wait_student` has no timeout, so dead reads make it wait forever (R5); a `turn` with no motor attached
already hangs for the same reason (see the async plan, section 8, and the motor notes).

## 5. Design sketch

### 5.1 Shared state per controller

One small object per controller (bus and address), created lazily and shared by all `I2CDevice` instances with the same bus and address. It holds:
`not_before` (the cool-down stamp), `frames` (the frame counter) and, once reads are asynchronous, the reader lock (`asyncio.Lock`;
`lib/asyncio/lock.mpy` is present). The bus object `I2CBus` (`ports.py`) already is the one object all motors share (`Nezha2.I2C`); a dictionary on it
from address to this object is the least invasive place. The state must not be a module global (host tests need a fresh state per test) and not on
`I2CDevice` or the motor.

### 5.2 `I2CDevice` interface

Today there are `write`, `readinto` and the blocking `write_then_read`. The fix needs the funnel to tell commands from read requests, because only
commands start a cool-down:

- `command(data)`: write the frame, increment `frames`, set `not_before = (ticks_ms() + 2) & 0x1FFFFFFF`.
- `request(data)`: write a read request, increment `frames`, do not touch `not_before`.
- `fetch(buf)`: read the reply (no counter change).
- `cooldown_ms()`: 0 when nothing is due, else the remaining milliseconds: `remaining = (not_before - ticks_ms()) & 0x1FFFFFFF`; a wait is due only
  when `0 < remaining <= 2`. A stamp is never more than 2 ms ahead, so the masked difference is wrap-proof and a stale stamp costs at most one extra
  wait after about 6 days of uptime.
- Keep the blocking `write_then_read` while synchronous reads exist, extended with a blocking cool-down (`time.sleep` for the remainder) before the
  request.

Constants: an underscore-prefixed `const()` name is dropped from the compiled module and cannot be imported by another module. Define the constants
(`_COOLDOWN_TICKS`, `_TICKS_MASK`, retry count) in the module that uses them, or leave them plain. `ticks_ms()` is used instead of
`time.monotonic_ns()` (no allocation, 4.5 us against 13.9 us; F12) and instead of `time.monotonic()` (a float loses sub-millisecond resolution after
hours of uptime).

### 5.3 The read (asynchronous form, pseudo-code)

```
async def _read(self, opcode, dest):                 # one reader at a time per controller
    async with gate.readers:
        for attempt in range(_READ_TRIES):
            while gate.cooldown_ms():                # R1: wait for the cool-down, re-check after every yield
                await asyncio.sleep_ms(0)
            mark = gate.frames
            device.request(frame)                    # counts one frame
            await asyncio.sleep_ms(settle_ms)        # other tasks run; a stop may be sent here
            if gate.frames != mark + 1:              # R3: another frame slipped in
                continue
            device.fetch(dest)                       # R4: no await between the check and the fetch
            return
        raise RuntimeError("could not read the motor: other code keeps sending commands")
```

A yield by `sleep_ms(0)` returns early when no other task is ready, so the loop re-checks the deadline (it never returns early). With other tasks
running, one yield lasts 1.5 to 3.4 ms, so the cool-down is absorbed at no cost; alone it costs about 1 ms. The settle wait must not be shorter than 4
ms until the async plan's experiment M0 has measured it (the reply seems ready about 1.5 to 2 ms after the request; C8). The reader lock keeps two
readers from clobbering each other's reply (F7). Commands never take it (R6), they only increment the counter.

### 5.4 Commands, and the synchronous paths

`stop`, `start`, `encoder_zero`, `deinit`, `set_zero(degrees)` and the frames inside `turn` and `go_to` call `device.command`. `set_zero()` without
argument needs the angle after the stop: either it stays synchronous with a private blocking read (the blocking cool-down is at most 2 ms plus the 5
ms read) or it becomes `async` (a student-visible change; D-ZR4). The async plan's decision D3 ("one way to read") then has one internal exception.

### 5.5 `turn` and `go_to`: waiting and detection

With the gate, the first poll after the move frame simply waits out the cool-down; no reorder is needed (the plan's R1 option, sleeping until the
shaft can be near the target, removes that poll as well). Add the detection of R5 to `_wait_delta` and `_wait_student`: remember the angle read before
the command; count polls whose angle is exactly 0 while that start angle was not 0; after a few (D-ZR3) raise the error. For a start angle of exactly
0 use a progress timeout derived from the amount and the speed limit. Do not make a stalled shaft look like the bug: a stalled shaft reports a
constant nonzero angle.

### 5.6 The controller model for host tests

Extend the host fake bus (`FakeBus` in `tests/test_planetx_drivers.py`, with the `asyncio.sleep_ms` fake clock the tests already use) into a
controller model with a virtual clock. It implements exactly the observed rules, so a test fails when the library breaks one:

- One reply buffer; a request replaces the pending reply (F7).
- A command that arrives more than 1.5 ms (virtual) after a request and before its fetch sets the pending reply to 0 once (F6).
- A command for motor p followed by a read request for motor p within less than 1 ms (virtual) puts the model in the zero-read state: every later
  angle and speed read returns 0 until `power_cycle()`; the version request keeps working (F1, F9). Optional: the same for the other motor with a
  small probability, to exercise the retry.
- Record every violation as data (`model.violations`), so tests assert it stays empty.

Tests to write first (they fail on the current library): `turn`, `go_to` and `set_zero()` leave the model healthy; a student sequence `start` then
`angle` leaves it healthy; a `stop` from another task during a read makes the read retry and still return the right value; wrap of the stamp at the
top of the tick range; the retry bound raises; the R5 error appears when the model is dead; the blocking path sleeps exactly the remainder (fake
clock).

## 6. What the zero-read findings change in the async-read plan

For the owner of `Notes/motor-async-read-plan.md` (do not treat it as already applied there):

| Item of that plan | Change |
|---|---|
| U1 (one reply buffer?) | Answered `[board]`: one buffer, the last request wins (hardware note C8). The reader lock of section 4.2 is required |
| U2 (a command frame in the gap) | Partly answered: a command arriving within about 0.5 ms after the request does nothing; arriving later than about 1.5 ms it turned the pending reply into 0 (tested with a stop for the other motor only) without lasting damage. **Not yet checked: that the command itself takes effect** (a stop for a turning motor sent in the window must stop it); keep that in M2. This is consistent with the counter check of section 4.1 (`frames != mark + 1`) |
| U3 (unread requests) | Still open; the probe kind `UNREAD` of `scripts/nezha_zero_read_probe/pacing_probe.py` exists and was not run |
| U4 (smallest wait) | Only inferred: the reply is ready about 1.5 to 2 ms after the request (from the wipe boundary). An early fetch is not measured; M0 still decides. Keep 4 ms until then |
| Section 4.1 mechanism | Add the cool-down loop in front of the request (this document, 5.3). The counter and the reader lock belong in the same per-controller object as the cool-down stamp |
| Experiments M0 to M6 (`code_stage4d.py`, not yet run on the board) | Read in the script itself: **M4 sends the move frame for M3 and then calls `w.ask(_M3, 0x46)` at once in its two polling levels, which kills the reads at the first poll (R7); M5 runs the library `turn` and does the same until the fix exists.** Give M4 a pause of at least 2 ms after the move frame (or run M5 after the gate). **M2 sends the command in the gap immediately after the request** (`w.write(f_read(...))` then `w.write(gap_frame)`), which the hardware note shows is harmless (reply intact, S3-13): it does not cover the case an asynchronous gap produces, a command arriving later than 1.5 ms after the request, which turns the reply into 0. Add delays of 0, 0.5, 1, 2 and 3 ms between request and command (the probe kind `WIN_S` of `scripts/nezha_zero_read_probe/pacing_probe.py` does this with `gw`); keep the effect check (the command must still work). M0, M1, M3 and M6 have no command followed by a read; M1(a) is answered (last request wins) |
| Gate G1 (R0: shorter blocking wait) | Unchanged, but R1 of this document applies to any blocking variant too (the cool-down blocks up to 2 ms) |
| Decision D3 (no synchronous read) | One internal exception: `set_zero()` without argument (D-ZR4) |
| Decision S1 (commands never wait for reads) | Holds; commands only stamp and count |
| Section 2.1 `[board]` facts | Unchanged. Note that the earlier 20 ms-wait reads were fine because 20 ms is also a long cool-down |

## 7. Work order

Order matters: the gate is small, independent of asynchronous reads, and fixes the bug on its own; asynchronous reads then reuse the same state.

1. **Decisions.** Alex answers D-ZR1 to D-ZR6 (section 8) and the async decisions D1 and D2.
2. **Model and failing tests** (5.6): the controller model, then tests that fail on the current library (`turn`, `go_to`, `set_zero()`, `start` then
   `angle`).
3. **The gate with blocking reads.** Shared state, `command`, `request`, `fetch`, blocking cool-down inside the blocking read, all command call sites
   switched. All old and new tests pass. This step alone removes the bug; it is deployable.
4. **Board check of step 3** (protocol below): `code_stage4c.py` E0 to E9 on a power-cycled Nezha, then the stress script. Also the first run of E3
   and E4 (motors at different speeds), which never got that far.
5. **Detection** (R5, 5.5): tests, then the board check with a deliberately killed Nezha (kill the reads with
   `scripts/nezha_zero_read_probe/pacing_probe.py`, `pat PAIR_RS 0 0 5 0`; then run a library `turn` and expect the clear error, not a hang).
6. **Asynchronous reads** per the async plan, on the same state (5.3); remove the blocking reads except the one decided in D-ZR4; update the benches
   (R7) and rerun.
7. **Documents** (R8) and a final board pass, including a second Nezha if one is available.

**Board protocol** (from the experience of the investigation). The agent writes files to the board only with Alex's explicit grant (a number of
deployments); Ctrl-D over serial is not a write. A run that kills the reads needs Alex to switch the Nezha off and on (the BPI-Bit-S2 may stay on USB
power); check with the probe's `reset` or a canary before any run. Put tests that probably do not kill first in a life, the killer last. Rotate both
motors (for example 1187 degrees, which does not return to the same position soon), vary the amount and direction of every move and do not repeat the
same small movement hundreds of times. Stop and report when a library run reads zeros: record the version reply, whether the motors moved, and whether
the Nezha was power-cycled since the last run. A bare script with 20 ms pauses is the control for "library or Nezha". Tools:
`scripts/nezha_zero_read_probe/`.

**Stress script for step 4 (to be written by the implementing session).** Two motors, a ticker task, a poller task per motor calling the read, a task
that sends `stop()` at random times, and the `turn` loops with varied amounts; 50 or more rounds; log counts of retries; success means no zero-read
state, no wrong-motor value, and a turn time within a few milliseconds of the unfixed library's.

## 8. Decisions for Alex

| ID | Question | Recommendation and reason |
|---|---|---|
| D-ZR1 | Cool-down per controller or per motor? | Per controller first. Per-motor is supported by the data (the sticky state appeared only for the same motor, 3 of 3 against 0 of 559) but two transient zeros appeared across motors, the limit-frame case is a global frame, and a per-controller stamp costs readers of other motors at most 2 ms of yielding. Per motor remains a later optimisation if a measurement shows a need |
| D-ZR2 | How long? | `ticks_ms() + 2` (more than 0.79 ms, at most 1.95 ms measured; 500 us passed 25 rounds, 1 ms is far above the failing region). `+3` doubles the margin at the cost of at most 1 more ms. Reference point: the vendor's MakeCode code waits 4 ms before every read (F13); adopting that as an interim blocking pre-wait is the simplest possible fix (about 4 ms more per read, roughly 80 percent more than today) if the gate is not ready |
| D-ZR3 | Detection thresholds and the timeout for a start angle of 0 | 3 consecutive exact-zero polls after a nonzero start angle; for a start angle of 0 a progress timeout of about twice the expected duration plus 1 s. Needs a decision because it adds a timeout to a library that has none today |
| D-ZR4 | `set_zero()` without argument: synchronous with a private blocking read, or `async`? | Synchronous with a private blocking read: it keeps the student call unchanged and the cost is at most 7 ms once |
| D-ZR5 | Does the speed-limit frame also start a cool-down? | Yes (uniform: every command frame). It costs nothing and does not rely on the 400-pair result |
| D-ZR6 | Retry count and the final error | Three attempts, then `RuntimeError` naming the cause |

## 9. Risks and unknowns

- One Nezha and one MCU board carry every count; the first Nezha (V 1.0.2) showed the effect but was not re-run; a second Nezha of V 1.0.3 would make
  the fix evidence much stronger.
- Not tested: a speed read (`0x47`) as the read after a command (all same-motor pairs used the angle read); the encoder-zero frame (`0x1D`) as the
  command; 400 kHz; load on the shaft; long idle periods; a stream of commands faster than the cool-down (F11).
- A student loop that commands and reads in a tight loop pays about 1 to 2 ms per command through the cool-down; acceptable, but measure with the
  stress script.
- A read that is retried three times because another task keeps sending commands raises; a task that commands a motor every few milliseconds would
  starve the reads of every motor under D-ZR1.
- A zero angle is legitimate at power-up (F10), so the library cannot call a single zero "the bug"; only a move that never changes the angle can.
- Do not redo: the pause bracket (0 to 1 ms), the first-pair control, the window-boundary sweep, or long series of identical small movements.

## 10. Evidence index

Hardware note `Notes/hardware/EF05071_smart-brick-motor.md`, section "Board findings: the zero-read bug": digest and conclusions C1 to C9; run
catalogue S1-1 to S1-5 (first series), S2-1 to S2-13 (sweeps and early kinds), S3-1 to S3-20 (pair kinds and window tests); statistics and
extrapolation; hypotheses (`unverified`). Tools: `scripts/nezha_zero_read_probe/` (`pacing_probe.py`, `pause_tools_bench.py`, `probe_ctl.py`,
`probe_host_dry_run.py`, `README.md`). Sources for the vendor behaviour: the async plan, section 9.
