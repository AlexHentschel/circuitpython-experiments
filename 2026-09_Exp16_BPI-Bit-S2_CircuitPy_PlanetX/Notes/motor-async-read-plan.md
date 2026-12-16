# Motor reads without blocking the event loop: thought-experiment and plan log

Living document. Update the status block and the decision log whenever something is learned or decided; keep older reasoning only where it still
explains a decision. A reader with no chat history should be able to continue from "How to continue".

## Status

| Item | State |
|---|---|
| Last updated | 2026-12-15 |
| Reference code | git `e504b06` (`lib/planetx/motor.py`, `lib/planetx/i2c.py`). Another session refactors `motor.py` in parallel; re-read the live file before using a line number from here |
| Phase | analysis finished, **no board evidence yet**, no code changed |
| Verdict | No conceptual blocker found. The case for async rests on **recovered CPU capacity**, not stop latency (section 2.3): the chip has one core, so the 4 ms sleep is time no other Python task can use. It is viable only if three unknowns on the Nezha controller turn out benign (section 4). R0 and R1 (section 3) are complementary: R1 cuts the number of reads inside `turn` and `go_to` but does not help a student's own poll loop; async helps both |
| Next action | Alex runs `code_stage4d.py` on the board (M0 to M3 first, then M4 to M6; section 5) and sends the serial log; Alex also decides D1 and D2 (section 7) |
| Early-exit rule | Stop and re-evaluate if a gate in section 6 fails |

## How to continue (cold start)

1. Read section 1 (the question), section 2 (facts with evidence tags) and section 7 (decisions).
2. Read `lib/planetx/motor.py` (`_read_into`, `_motor_angle_tenths`, `_wait_delta`, `_wait_student`, `stop`, `_acquire`) and `lib/planetx/i2c.py`
   (`write_then_read`, `_lock` in `ports.py`). The hardware facts are in `Notes/hardware/EF05071_smart-brick-motor.md`.
3. Do not edit the library until the gates in section 6 are passed and Alex agrees; the experiments need no library change (bare `busio` scripts).
4. Record every board result in section 4 (change `unverified` to `evidence-supported` with the log excerpt) and every decision in section 7.
5. Read `Notes/motor-zero-read-fix-plan.md` together with this plan. A separate defect, the zero-read bug (every angle and speed read returns 0 until the Nezha is power-cycled), has board
   evidence that binds this design (a pause after every command before a read of the controller, one reply buffer, a late command wipes a pending reply); its section 6 lists what changes here,
   including U1 and U2 and which experiments of `code_stage4d.py` would kill the reads.

## 1. The question

`PlanetXSmartMotor` reads (`angle()`, `encoder_tenths()`, `speed()`, `angular_velocity()`) send a request frame, then **block the whole event loop for 4 ms**
(`time.sleep(0.004)` inside `I2CDevice.write_then_read`), then read the reply. Concerns raised by Alex (2026-12-15):

- 4 ms is long: other tasks could run, and a stop command cannot start during it.
- A poll, inspect, act pattern (`while motor.angle() < 90: ...`) is natural for students and would pay that cost often.
- Idea: make a read asynchronous and let it return a value plus a token (value optional); an interrupted read would show in the token.
- Questions: can four motors be read in parallel, what happens when a command arrives during a read, does a read disturb a moving motor?
- Constraints: first library version, so no backward compatibility concern. An early exit is acceptable when a major obstacle shows up.

## 2. Facts

Tags: `[code]` read from the library, `[vendor]` vendor source, `[board]` measured on the board, `[calc]` computed here, `[unverified]` open.

### 2.1 How a read works today

- `[code]` A read is one `write_then_read`: lock the bus, write the 8-byte request (`FF F9 port 00 46|47 00 F5 00`), `time.sleep(0.004)`, read 4 (angle)
  or 2 (speed) bytes, unlock. No `await` inside, so no other task can send a frame between request and reply.
- `[vendor]` MakeCode `pxt-nezha2` waits 4 ms after a read request and comments that the wait "cannot be deleted, and no other tasks may be inserted, or
  there is a BUG". The vendor MicroPython `Nezha_V2.py` waits 4 ms (angle) and 3 ms (speed). The MakeCode comment does not say what the bug is.
- `[board]` A 20 ms wait between request and reply (bare I2C script, 2026-12-11) also returns correct values. So 4 ms is a minimum the vendor chose, not a
  window the reply must be read in. The reply therefore stays available for at least 20 ms after the request.
- `[board]` Reads during a move work: angle and speed were read in turn about every 150 to 190 ms while a motor turned 273 degrees at 30 percent;
  the angle rose smoothly, the raw speed plateaued near 300 (degrees per second), and the move ended within 0.4 degrees of the request. No sign of
  disturbance, but no control run without reads exists (M4).
- `[board]` Both motors (M3, M4) were read one after the other on one controller; each returned its own angle. This was sequential, never overlapped.
- `[calc]` Cost of one read at 100 kHz: wire time of the 9-byte write about 0.85 ms plus 5-byte read about 0.45 ms, plus the 4 ms wait: **about 5.5 ms**
  (not measured on the board, including the real length of `time.sleep(0.004)`; M0 measures it).
- `[code]` `turn` and `go_to` poll the angle every `_poll_ms = 23` ms; each poll is one blocking read. `stop()`, `start()`, `set_zero()` are plain
  synchronous functions that send one frame.
- `[code]` Button polling in `lib/buttons.py` runs every `_POLL_MS = 17` ms (a prime, so it does not stay in step with the 23 ms motor poll). An LED ring `show()` blocks about 1.95 ms (measured earlier on this board).

### 2.2 What a cooperative event loop can and cannot do

- A task runs until it reaches an `await`; nothing preempts it. So a stop sent from a button handler can only start after the blocking read returned.
  Added stop latency from the current read: at most about 5.5 ms (the read already running), average about 2.7 ms if the read is in progress.
- With an asynchronous gap (`await asyncio.sleep_ms(...)` between request and reply) the same stop starts within the longest other task slice (the ring
  `show()` is about 2 ms). Gain: roughly 3 to 4 ms, on a path that already contains up to 17 ms of button polling and tens of ms of motor mechanics.
- This library's `stop` is not a safety function (the Nezha board's own buttons and the power supply are). Latency of a few ms is not a safety argument.

### 2.3 The real cost is lost capacity, not latency `[calc]`, M5 measures it

(Alex, 2026-12-15.) The ESP32-S2 has one core and CircuitPython runs one Python thread, so everything the program does shares one CPU. While a read
waits, no other task runs; the chip may idle, but the program cannot use that time. Latency (how late a stop starts) and capacity (how much time is left
for all other tasks) are different costs. Section 2.2 is the latency view and is small. The capacity view is what matters for a program with several tasks.

Time per read, split by whether an asynchronous design could give it back:

| Part of one read | Time | Recoverable by `await` in the gap? |
|---|---|---|
| 4 ms settle wait (`time.sleep`) | about 4 ms | **Yes**: the only part another task could use |
| I2C wire time (CircuitPython's `busio` call blocks until the transfer ends; there is no asynchronous I2C) | about 1.3 ms | No |
| Python work (frame fill, decode) | not measured, expected a few hundred µs | No |

So an asynchronous gap recovers about 4 of 5.5 ms per read (73 percent). A waiting `turn` or `go_to` loops: read, then `sleep_ms(23)` (period about 28.5 ms).
Share of the loop's capacity per polling pattern:

| Concurrent polling tasks | Lost today (about) | Recoverable by async (about) | Still lost after async (about) |
|---|---|---|---|
| 1 | 19 % | 14 % | 5 % |
| 2 | 39 % | 28 % | 10 % |
| 4 | 77 % | 56 % | 20 % |

At four motors turning at once, other tasks (display scroll, button polling at 17 ms, ring animation) get little time and jitter. An asynchronous gap alone
does not remove the controller's own busy time (section 4, U1: the controller serves one read at a time), but it hands the waiting time to the loop.

Consequence for the options: R1 reduces the number of reads (inside `turn` and `go_to` only); async reduces the cost of every read, including the
reads of a student's own poll-inspect-act loop, which R1 cannot touch. R0 shrinks the recoverable part itself. The three combine.

## 3. Options

| ID | Option | Idea | Gains | Costs and risks |
|---|---|---|---|---|
| R0 | Shorter blocking wait | Measure the smallest reliable wait (M0), maybe also a retry on read failure; keep the plain function | Simplest. If the wait is 1 ms or less the read costs about 2.3 ms and the problem is mostly gone | The vendor says 4 ms; the result is firmware-specific (two Nezhas, versions 1.0.2 and 1.0.3, differ) so keep a margin |
| R1 | Fewer reads in waits | `turn` and `go_to` sleep until the shaft can possibly be near the target instead of polling every 23 ms (details below) | 17 reads become about 3 for a 340 degree move at full speed; cuts the duty cycle about 5 times in the case that dominates | Needs a safe upper speed bound; slightly more logic in `_wait_delta` / `_wait_student`; stalls still need the 23 ms fallback |
| R2 | Asynchronous read, returns `int \| None` | Request, `await sleep_ms`, check that no frame was sent meanwhile, read; `None` if interrupted | Loop stays free during the wait; `stop()` stays synchronous and starts immediately | Needs U2 and U3 benign; reads must be serialized among themselves; student writes `await motor.angle()` |
| R3 | Asynchronous read, returns `(value, token)` | As R2 with Alex's token | Same pattern as `turn`; reason for failure can be extended later | Redundant with `None` today (section 4.4); heavier for students; token cannot be the motor's command token |
| R4 | Asynchronous read with internal retry | As R2, but retries up to 3 times when interrupted and returns a value (or raises) | The caller always gets a number; simplest student view | Hides interruption; a command stream faster than the gap starves the read (bounded, then raises) |
| R5 | Shared sampler | One task per controller reads motors round robin and stores the last value and its age; `angle()` returns the stored value at once | Many readers cost one read; no blocking for the caller | Always-on bus traffic or start/stop logic; stale values need an age; a new concept for students |
| R6 | Library-side waiting | `await motor.wait_until_angle(90)`, `await motor.wait_until_stopped()`; the library chooses poll times | Students stop writing poll loops; R1 applies inside | New API surface; does not cover free-form logic on the value |

R1 sketch: after a move starts, the earliest arrival is `remaining_degrees / V_max`. With `V_max` a safe upper bound (the `0x77` frame encodes 100 percent as
900; measured 298 degrees per second at a 30 percent limit; no-load specification 750), sleep in token-checking slices (no I2C) until about that time,
then read. A stalled or slower shaft only makes the sleep conservative, and the 23 ms polling resumes near the end. The same bound works for `go_to`
with the angular gap in the chosen path direction.

Combination to consider: R0 and R1 are small, local and need no new controller knowledge, so they can go first. They do not replace R2 to R4 for
student poll loops (section 2.3); whether async is still needed is judged on the measured capacity loss (M5, G4), not on stop latency.

## 4. The asynchronous read in detail (R2 to R4)

### 4.1 Mechanism

```
async def _read(self, opcode, dest):          # pseudo-code, not implemented
    async with read_lock:                      # readers of one controller serialize; commands do not take this lock
        for attempt in range(3):               # R2: one attempt, return None. R4: retry
            mark = controller.write_count      # counts every frame written to this controller address
            device.write(request)              # bus lock held for the write only
            await asyncio.sleep_ms(settle_ms)  # other tasks run, a stop may be sent here
            if controller.write_count != mark + 1:   # anything else was written in the gap
                continue
            device.readinto(dest)              # no await between the check and the read: atomic
            return True
        return False
```

Correctness argument: another frame can only be sent in the gap by a task that runs while this one waits at the `await`. Each such frame increments
`write_count`. After the gap no `await` follows until the read finishes, so no frame can slip between the check and the read. A read is therefore either
a reply to exactly its own request, or discarded. The counter has to be per controller address (shared by the four motor objects, which each hold their
own `I2CDevice`), so it belongs on the bus or port object, not on `I2CDevice` or the motor.

### 4.2 Why a plain lock is not enough, and why commands must not wait

- If `stop()` had to wait for a reader lock, `stop()` would become `async`, and so would every command. That removes the main benefit and changes
  the student API a lot. So commands must write immediately and the read must detect them (the counter above).
- Readers do need a lock among themselves: a second read request from another task is also a frame in the gap and would, if the controller keeps one reply
  buffer (U1), clobber the first. Without the lock, polling tasks of different motors would interrupt each other all the time.

### 4.3 Reads are not commands

`_acquire()` expires the previous command token. A read must never call it (the docstrings promise a read does not stop or replace a running move).
So the token of Alex's idea cannot be the motor's command token. It would be a separate, short-lived object, or no object at all (the counter above
already decides validity).

### 4.4 Token design (Alex's idea) analysed

| Aspect | Finding |
|---|---|
| What the token would say | `was_completed` true: the value is a reply to our request. `is_expired` true: a command took the controller during the gap |
| Redundancy | `value is None` already means "not valid". A token carries information only if it later explains why (command, deinit, timeout), and students cannot act on that |
| What a caller can do with "interrupted" | Read again. That is what R4 does inside the library |
| Student effort | `angle, token = await motor.read_angle()` plus a check on every call, for an event that is rare (a command in a 4 ms gap) |
| Strength | Same vocabulary as `turn`; leaves room to extend; makes interruption visible for tests and diagnostics |
| Recommendation | R4 for the public read (always a number or an exception), with the interruption counted internally and visible to tests. Choose R2 or R3 only if Alex wants interruption visible to students |

### 4.5 Unknowns on the controller (decide whether R2 to R4 are possible)

| ID | Unknown | Why it matters | Test |
|---|---|---|---|
| U1 | Does the controller keep one reply buffer for all motors, or one per motor? Is the reply kept after it is read? | One buffer: overlapped requests for several motors are impossible, reads must be serialized (still fine). Per motor: overlap might pay off (but I2C itself is one wire, so only the settle wait overlaps) | M1 |
| U2 | What does a command frame in the gap do to the pending reply (kept, replaced, garbage) and does the **command** still work? | The MakeCode "BUG" comment. If the command itself is lost or corrupted the whole idea fails (G2) | M2 |
| U3 | Does a request whose reply is never read leave the controller in a state that breaks the next request? | The interrupted path leaves an unread reply | M3 |
| U4 | Smallest wait after which the reply is valid; what does an early read return (error, old value, zeros)? | Decides R0 and the gap length | M0 |
| U5 | Does polling disturb a motion in progress? | Poll-inspect-act relies on it | M4 |

Parallel reading of four motors, as asked: the wire carries one transaction at a time, so true parallelism does not exist. The question is whether requests
may overlap (U1). Only the 4 ms settle can overlap; the wire time (1.3 ms) cannot. Best case with per-motor buffers: four reads cost about `4 x 1.3 + 4`
ms = 9 ms instead of 22 ms, and the loop is free during the 4 ms. Worst case (one buffer): 22 ms per round, serialized, loop free in the gaps.

## 5. Experiments (board, human-run; the AI writes the scripts and reads the logs)

**Implemented in `code_stage4d.py`** (repo root, same rig as `code_stage4c.py`: motors on M3 and M4, button module on J3, rainbow ring on J2; C blue = go, D red = stop,
A / B = previous / next experiment; matrix digit = experiment number, ring bar = progress, verdict icon at the end). One experiment per digit, M0 to M6.
Deploy: add `code_stage4d.py -> /code.py` as the only active `-> /code.py` line in `.vscode/cpfiles.txt` (not done by the AI), Copy Files to Board, open the serial
console, press C for each experiment in order, and send the whole log. Experiments M0 to M4 and M6 use hard-coded raw frames on the bus of `Nezha2.I2C`; M5 uses
the library's `angle()`. Host smoke run against a fake controller (single reply latch) passed for all seven experiments; the board has not run it.
Run time on the board, estimated: M0 about 2 min, M1 under 1 min, M2 about 3 min, M3 about 15 s, M4 about 40 s, M5 about 25 s, M6 a few seconds.

Setup: Nezha V2 powered and reading correctly (power-cycle first if it reads zeros), two motors on M3 and M4, bare `busio.I2C(board.IO19, board.IO20)`,
frames as in `_fill`, no library code, `time.monotonic_ns` for timing. Each experiment prints one `RESULT M<n> ...` line.

| ID | Procedure | Answers | Decides |
|---|---|---|---|
| M0 | Request `0x46`, busy-wait `s` in {0, 0.5, 1, 2, 3, 4, 6, 10} ms, read; 200 repeats per `s`, motor at rest and during a 30 percent move. Compare with a 20 ms reference read. Record errors (`OSError`), wrong values, zeros. Also time a full `write_then_read` with `time.sleep(0.004)`; optionally repeat at 400 kHz | U4; real read cost | G1, R0, gap length |
| M1 | Park M3 and M4 at different angles. (a) request M3 angle, request M4 angle, read 4 bytes: whose angle? (b) request angle, request speed, read 2 bytes and read 4 bytes. (c) request, read, read again without a new request: same value, zeros, error? | U1 | G3, need for a reader lock |
| M2 | Motor turning. Repeat 50 times: request `0x46`, write a command in the gap (variants: stop of the same motor; stop of the other motor; `0x77` limit on port 0; `0x60` start of the other motor), wait 20 ms, read 4 bytes. Then check the command took effect (angle stops or other motor starts, speed read) and that the next ordinary read is correct | U2 | G2 |
| M3 | 20 times: request without reading, wait 1 s, ordinary request and read; then a burst of 20 unread requests followed by an ordinary read | U3 | G2 |
| M4 | Two identical 273 degree moves at 30 percent, one without reads, one with a read pair every 25 ms; compare final angle, time to reach 2700 tenths, speed trace | U5 | whether reads may be frequent |
| M5 | Library, current blocking reads: 1, 2, then 2 motors plus a 10 ms ticker task that records its worst lateness; each motor in a `turn(340)` loop and a plain `while motor.angle()` poll loop | Real duty cycle and jitter (section 2.3) | whether R1 or R2 is needed, baseline for later comparison |
| M6 | Read an empty port (M1, M2) | What an unplugged motor returns (zeros, error, hang); needed for the constructor-probe question | Error handling |

## 6. Gates and early exit

| Gate | Condition | If it fails or holds |
|---|---|---|
| G1 | After M0: smallest reliable wait is 1 ms or less | Take R0 (blocking read of about 2.3 ms with margin) and R1; stop the async work, write down the result here |
| G2 | After M2 and M3: a command in the gap is executed correctly, and an unread reply does not break later requests | If it fails: R2 to R4 cannot keep `stop()` synchronous. Exit to R0 plus R1 (and R6). Do not serialize commands behind reads |
| G3 | After M1 | One buffer: continue with the reader lock (already in the design). Per motor buffers: record the possible overlap as an optimization, not a requirement |
| G4 | After M5 | Measure lost capacity for a student-style poll loop (R1 does not apply to it) and for `turn` with R0 and R1 applied. If the recoverable part (settle wait, as measured in M0) is below about 10 percent of loop capacity in the realistic worst case (the number of motors and poll rates a LightTower program uses), R2 to R4 are not needed now; keep the findings in this file |

## 7. Decisions

### Open (Alex)

| ID | Question | Recommendation |
|---|---|---|
| D1 | Do R0 and R1 run before any async prototype? | Yes, as measurements and cheap steps, but not as a substitute: R1 does not help student poll loops. Run M0 to M3 first; they decide whether async is possible, R0 and R1 decide how much of it is still needed |
| D2 | If async is pursued: public form R2 (`int \| None`), R3 (tuple with token) or R4 (retry inside)? | R4. Interruption is rare, and the only sensible reaction is to read again |
| D3 | Should the synchronous `angle()` stay besides an async one? | No: one way to read. Decide after G2; a blocking read stays only if async fails |
| D4 | Should students poll at all (R6 `wait_until_angle`)? | Offer later; a teaching-level decision, not required for this work |

### Settled

| ID | Decision | Date | Reason |
|---|---|---|---|
| S1 | Commands never wait for a read; stop stays synchronous | 2026-12-15 | Section 4.2 (analysis; Alex to confirm with D2) |
| S2 | A read never calls `_acquire` | 2026-12-15 | Section 4.3; docstrings promise it |
| S3 | No library change until G1 and G2 are decided on board evidence | 2026-12-15 | Alex asked for a plan only; another session edits `motor.py` |

## 8. Out of scope and rejected

- Multi-controller or non-Nezha boards (a controller abstraction is deferred in the motor notes).
- A hardware emergency stop: the library `stop()` is not one.
- Rejected: reading without any wait (MakeCode warns; M0 will say whether it can work); a global sampler that always runs (R5 stays an option only for the duty-cycle problem).

## 9. Sources

- MakeCode `pxt-nezha2` `main.ts` (https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts): `readServoAbsolutePostion`, `readSpeed`, the 4 ms wait and its warning comment.
- Vendor MicroPython `Nezha_V2.py` (https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/Nezha_V2.py): `readServoAbsolutePostion` (4 ms), `readServoAbsoluteSpeed` (3 ms).
- Library: `lib/planetx/motor.py`, `lib/planetx/i2c.py`, `lib/planetx/ports.py`, `lib/buttons.py`; hardware notes `Notes/hardware/EF05071_smart-brick-motor.md`; the wrap decisions
  and costs of the ring strip `Notes/modulo-and-wrap-decisions.md`.
- Board facts in section 2.1 come from the bare-I2C runs of 2026-12-11 (two Nezhas, firmware 1.0.2 and 1.0.3, motors on M3 and M4, speed limit 30 percent).
