# Motor reads without blocking the event loop: thought-experiment and plan log

Living document. Update the status block and the decision log whenever something is learned or decided; keep older reasoning only where it still
explains a decision. A reader with no chat history should be able to continue from "How to continue".

Companion documents: `Notes/motor-zero-read-fix-plan.md` (the fix of the zero-read bug; its gate is the base of this design) and the evidence in
`Notes/hardware/EF05071_smart-brick-motor.md`, section "Board findings: the zero-read bug" (called "the hardware note" below; run IDs such as S3-16
and conclusions such as C8 are from there).

## Status

| Item | State |
|---|---|
| Last updated | 2026-12-16 |
| Reference code | git `6489c6d` (`lib/planetx/motor.py`, `lib/planetx/i2c.py`, `lib/planetx/ports.py`). Another session refactors `motor.py` in parallel; re-read the live file before using a line number from here |
| Phase | analysis finished; board evidence exists for the controller's reply buffer and for what a command does to a pending reply (section 2.4); the experiments that decide the rest (`code_stage4d.py`, M0 to M7) are revised for those findings and **have not run on the board**; no library code changed |
| Verdict | No conceptual blocker found. The case for async rests on **recovered CPU capacity**, not stop latency (section 2.3). The asynchronous read and the fix of the zero-read bug are **one mechanism** (section 4): a per-controller state with a cool-down stamp, a frame counter and a reader lock. The fix's gate with blocking reads goes first, is deployable alone, and is also the fallback if async fails. Still open on the board: U2 (what a late command does to itself and to later reads), U3, U4, U5, U6 (section 4.6) |
| Next action | Alex reviews the revised `code_stage4d.py`, copies it to the board (the AI deploys nothing; no deployment is granted), and runs the experiments in the order M0, M1, M3, M4, M5, M6, M2, M7 (section 5); Alex decides D1, D2, D3, D5, D6 (section 7) |
| Board rule | The AI never writes to the board. Experiments 2 and 7 can kill the reads (the Nezha then needs a power cycle by Alex) and run last |
| Early-exit rule | Stop and re-evaluate if a gate in section 6 fails |

## How to continue (cold start)

1. Read section 1 (the question), section 2 (facts with evidence tags, 2.4 for the zero-read findings) and section 7 (decisions).
2. Read `Notes/motor-zero-read-fix-plan.md`, sections 2 (facts F1 to F12), 3 (rules R1 to R8), 5 (design sketch) and 7 (work order). Section 4 here is
   the merge of its read mechanism with this plan's.
3. Read `lib/planetx/motor.py` (`_read_into`, `_motor_angle_tenths`, `_wait_delta`, `_wait_student`, `stop`, `_acquire`) and `lib/planetx/i2c.py`
   (`write_then_read`, `_lock` in `ports.py`).
4. Do not write asynchronous-read code into `lib/` before gates G1 and G2 are decided on board evidence and Alex agrees. The experiments need no
   library change (bare `busio` frames through `Nezha2.I2C.bus`).
5. Record every board result in sections 2.4 and 4.6 (change `unverified` to `evidence-supported` with the log excerpt) and every decision in section
   7.
6. Every script that sends raw frames must keep at least 1 ms, better 3 ms, between a command frame and the next read request (fix plan R7).

## 1. The question

`PlanetXSmartMotor` reads (`angle()`, `encoder_tenths()`, `speed()`, `angular_velocity()`) send a request frame, then **block the whole event loop
for 4 ms** (`time.sleep(0.004)` inside `I2CDevice.write_then_read`), then read the reply. Concerns raised by Alex (2026-12-15):

- 4 ms is long: other tasks could run, and a stop command cannot start during it.
- A poll, inspect, act pattern (`while motor.angle() < 90: ...`) is natural for students and would pay that cost often.
- Idea: make a read asynchronous and let it return a value plus a token (value optional); an interrupted read would show in the token.
- Questions: can four motors be read in parallel, what happens when a command arrives during a read, does a read disturb a moving motor?
- Constraints: first library version, so no backward compatibility concern. An early exit is acceptable when a major obstacle shows up.

## 2. Facts

Tags: `[code]` read from the library, `[vendor]` vendor source, `[board]` measured on the board, `[calc]` computed here, `[unverified]` open.

### 2.1 How a read works today

- `[code]` A read is one `write_then_read`: lock the bus, write the 8-byte request (`FF F9 port 00 46|47 00 F5 00`), `time.sleep(0.004)`, read 4
  (angle) or 2 (speed) bytes, unlock. No `await` inside, so no other task can send a frame between request and reply.
- `[vendor]` MakeCode `pxt-nezha2` waits 4 ms before every read request, 4 ms after it, and 4 ms after an absolute move (`0x5D`); the comment at the
  wait after the request says it "cannot be deleted, and no other tasks may be inserted, or there is a BUG". So no MakeCode read can follow a command
  closer than 4 ms (hardware note C10 and fix plan F13, from reading the source). The vendor MicroPython `Nezha_V2.py` waits 4 ms (angle) and 3 ms (speed) after the
  request and has no wait before it. B1 and B4 (section 2.4) are a candidate explanation of both vendor waits `[unverified]`.
- `[board]` A 20 ms wait between request and reply (bare I2C script, 2026-12-11) returns correct values; so do fetches 4, 9, 14 and 24 ms after the
  request (S3-15). The reply stays available for at least 24 ms. A wait of 20 ms is also a long cool-down (B2), so reads that used it say nothing about
  reads right behind a command (fix plan, section 6).
- `[board]` Reads during a move work: angle and speed were read in turn about every 150 to 190 ms while a motor turned 273 degrees at 30 percent;
  the angle rose smoothly, the raw speed plateaued near 300 (degrees per second), and the move ended within 0.4 degrees of the request. No sign of
  disturbance, but no control run without reads exists (M4).
- `[board]` Both motors (M3, M4) were read one after the other on one controller; each returned its own angle. Sequential, never overlapped.
- `[calc]` Cost of one read at 100 kHz: wire time of the 9-byte write about 0.85 ms plus 5-byte read about 0.45 ms, plus the 4 ms wait: **about 5.5
  ms** (not measured on the board, including the real length of `time.sleep(0.004)`; M0 measures it). An 8-byte frame alone takes about 1.09 ms
  (hardware note).
- `[code]` `turn` and `go_to` poll the angle every `_poll_ms = 23` ms; each poll is one blocking read. `stop()`, `start()`, `set_zero()` are plain
  synchronous functions that send one frame.
- `[code]` Button polling in `lib/buttons.py` runs every `_POLL_MS = 17` ms (a prime, so it does not stay in step with the 23 ms motor poll). An LED
  ring `show()` blocks about 1.95 ms (measured earlier on this board).
- `[code]` The library sends every frame with no pause, and `turn`, `go_to`, `set_zero()` without argument and a student's `start()` followed by
  `angle()` put a read right behind a command for the same motor. That is the trigger of the zero-read bug (fix plan, section 4). Reads in a loop are
  fine.

### 2.2 What a cooperative event loop can and cannot do

- A task runs until it reaches an `await`; nothing preempts it. So a stop sent from a button handler can only start after the blocking read returned.
  Added stop latency from the current read: at most about 5.5 ms (the read already running), average about 2.7 ms if the read is in progress.
- With an asynchronous gap (`await asyncio.sleep_ms(...)` between request and reply) the same stop starts within the longest other task slice (the
  ring `show()` is about 2 ms). Gain: roughly 3 to 4 ms, on a path that already contains up to 17 ms of button polling and tens of ms of motor
  mechanics.
- This library's `stop` is not a safety function (the Nezha board's own buttons and the power supply are). Latency of a few ms is not a safety
  argument.

### 2.3 The real cost is lost capacity, not latency `[calc]`, M5 measures it

(Alex, 2026-12-15.) The ESP32-S2 has one core and CircuitPython runs one Python thread, so everything the program does shares one CPU. While a read
waits, no other task runs; the chip may idle, but the program cannot use that time. Latency (how late a stop starts) and capacity (how much time is
left for all other tasks) are different costs. Section 2.2 is the latency view and is small. The capacity view is what matters for a program with
several tasks.

Time per read, split by whether an asynchronous design could give it back:

| Part of one read | Time | Recoverable by `await` in the gap? |
|---|---|---|
| 4 ms settle wait (`time.sleep`) | about 4 ms | **Yes**: the only part another task could use |
| I2C wire time (CircuitPython's `busio` call blocks until the transfer ends; there is no asynchronous I2C) | about 1.3 ms | No |
| Python work (frame fill, decode) | not measured, expected a few hundred µs | No |
| Cool-down after a command (new, section 4): 0.8 to 1.95 ms, only for a read that follows a command | up to 2 ms | Yes, as a yield loop; a blocking read has to sleep it |

So an asynchronous gap recovers about 4 of 5.5 ms per read (73 percent). A waiting `turn` or `go_to` loops: read, then `sleep_ms(23)` (period about
28.5 ms). Share of the loop's capacity per polling pattern:

| Concurrent polling tasks | Lost today (about) | Recoverable by async (about) | Still lost after async (about) |
|---|---|---|---|
| 1 | 19 % | 14 % | 5 % |
| 2 | 39 % | 28 % | 10 % |
| 4 | 77 % | 56 % | 20 % |

At four motors turning at once, other tasks (display scroll, button polling at 17 ms, ring animation) get little time and jitter. An asynchronous gap
alone does not remove the controller's own busy time, but it hands the waiting time to the loop. The controller has one reply buffer (B3), so four
readers still take turns on the wire; they only share the settle time with the rest of the program.

Consequence for the options: R1 reduces the number of reads (inside `turn` and `go_to` only); async reduces the cost of every read, including the
reads of a student's own poll-inspect-act loop, which R1 cannot touch. R0 shrinks the recoverable part itself. The three combine.

### 2.4 Board facts from the zero-read investigation `[board]` (one Nezha, firmware V 1.0.3, one MCU board, small counts; status evidence-supported)

| ID | Fact | Evidence (hardware note) | What it means for this design |
|---|---|---|---|
| B1 | A command frame for motor p (move `0x70`, stop `0x5F`, start `0x60`) followed with no pause by a read request for the same motor p makes every later angle and speed read return 0 until the Nezha is power-cycled (first pair, 3 of 3). The version request still works, no I2C error | C1, C7, S3-11, S3-12, S3-19 | A read must never follow a command directly, **including the retry of an interrupted read** (section 4.2) |
| B2 | A pause of about 1 ms after a command protects: the failure rate of the full turn pattern falls by a factor of 10 per about 120 µs of pause; 0 to 250 µs failed, 500 µs passed 25 rounds. No pause is needed after reads | C4, C5, Statistics, S2-6 to S2-13 | Cool-down 1 ms at least; the fix uses `ticks_ms() + 2`, which measured 0.79 to 1.95 ms. The vendor's MakeCode code has a 4 ms pre-wait before every read (C10, F13), the same thing done bluntly |
| B3 | One reply buffer for all motors: a second request before the fetch replaces the first reply (last request wins; 60 of 60) | C8, S3-13 (`WIN_R`) | Answers U1. Readers must serialize (reader lock); no overlap of two readers |
| B4 | A command sent into the window between a read request and its fetch: stop for the other motor with a pause of 100, 250 or 500 µs after the request leaves the reply intact (30 of 30 each); with 1000 µs or more the reply is 0 (30 of 30 each, up to 20000 µs). Not sticky. With no pause, a stop for the other motor and a stop for the same motor leave the reply intact (60 of 60 each) | C8, S3-13, S3-16, S3-18 | A command from another task in the gap loses the reply but not the controller. The counter check (section 4.2) catches every case; it does not rely on the boundary |
| B5 | A fetch 4 to 24 ms after the request returns the right value (30 of 30 each) | C8, S3-15 | The gap may be longer than 4 ms (other tasks run during it). 30 ms and longer is not measured (M0 adds it) |
| B6 | Different-motor pairs (command for p, then read of the other motor or a command for the other motor, 559 pairs) caused no sticky state; two one-off zero replies in the read of the other motor right after a move and one in a window test, each fine on the re-read 20 ms later | C2, C3, S3-5, S3-7, S3-17 | The cool-down is per controller, not per motor. A zero angle is retried once as a second line of defence (section 4.3, D5) |
| B7 | A speed-limit frame (`0x77`, port 0) followed by a read (300 pairs) or a move (100 pairs) caused nothing; a move then a stop for the same motor (12 pairs) caused nothing | C2, S3-9, S3-10, S3-20 | The limit frame needs no special case in the sequence; the fix still stamps it for uniformity (fix plan D-ZR5) |
| B8 | `supervisor.ticks_ms()` costs 4.5 µs, no allocation, steps of 0.79 to 1.95 ms; `time.monotonic_ns()` 13.9 µs; `await asyncio.sleep_ms(0)` about 0.5 ms alone and 1.5 to 3.4 ms next to three busy tasks (at least 6.1 ms next to a task that blocks 5 ms) | Statistics | A gap of `sleep_ms(4)` lasts 4 ms or more; the cool-down yield loop costs about 1 ms alone and nothing when other tasks run |

Timing reference of B4: the pause is measured from the end of the request write to the start of the command write, and the 8-byte command frame needs
about 1.09 ms on the wire after that. A command that "arrives" 100 to 500 µs after the request therefore ends 1.2 to 1.6 ms after it, and one with
1000 µs ends about 2.1 ms after it. The hardware note's reading "the reply is ready about 1.5 to 2 ms after the request" assumes the controller acts
at the end of the frame; if it acts at the start, the reply would be ready after 0.5 to 1.0 ms `[unverified]`. M0 (an early fetch) decides this;
until then the settle time stays 4 ms.

## 3. Options

| ID | Option | Idea | Gains | Costs and risks |
|---|---|---|---|---|
| R0 | Shorter blocking wait | Measure the smallest reliable wait (M0), maybe also a retry on read failure; keep the plain function | Simplest. If the wait is 1 ms or less the read costs about 2.3 ms and the problem is mostly gone; if the reply needs about 2 ms (B4 reading) the read costs about 3.3 ms and 40 percent of the recoverable time stays | The vendor says 4 ms; the result is firmware-specific (two Nezhas, versions 1.0.2 and 1.0.3, differ) so keep a margin. The blocking read also pays the cool-down (up to 2 ms) after a command |
| R1 | Fewer reads in waits | `turn` and `go_to` sleep until the shaft can possibly be near the target instead of polling every 23 ms (details below) | 17 reads become about 3 for a 340 degree move at full speed; cuts the duty cycle about 5 times in the case that dominates; also removes the read right behind the move frame | Needs a safe upper speed bound; slightly more logic in `_wait_delta` / `_wait_student`; stalls still need the 23 ms fallback |
| R2 | Asynchronous read, returns `int \| None` | Request, `await sleep_ms`, check that no frame was sent meanwhile, read; `None` if interrupted | Loop stays free during the wait; `stop()` stays synchronous and starts immediately | Reads must be serialized among themselves; student writes `await motor.angle()` |
| R3 | Asynchronous read, returns `(value, token)` | As R2 with Alex's token | Same pattern as `turn`; reason for failure can be extended later | Redundant with `None` today (section 4.5); heavier for students; token cannot be the motor's command token |
| R4 | Asynchronous read with internal retry | As R2, but retries up to 3 times when interrupted and returns a value (or raises) | The caller always gets a number; simplest student view | Hides interruption; a command stream faster than the gap starves the read (bounded, then raises) |
| R5 | Shared sampler | One task per controller reads motors round robin and stores the last value and its age; `angle()` returns the stored value at once | Many readers cost one read; no blocking for the caller | Always-on bus traffic or start/stop logic; stale values need an age; a new concept for students |
| R6 | Library-side waiting | `await motor.wait_until_angle(90)`, `await motor.wait_until_stopped()`; the library chooses poll times | Students stop writing poll loops; R1 applies inside | New API surface; does not cover free-form logic on the value |

R1 sketch: after a move starts, the earliest arrival is `remaining_degrees / V_max`. With `V_max` a safe upper bound (the `0x77` frame encodes 100
percent as 900; measured 298 degrees per second at a 30 percent limit; no-load specification 750), sleep in token-checking slices (no I2C) until
about that time, then read. A stalled or slower shaft only makes the sleep conservative, and the 23 ms polling resumes near the end. The same bound
works for `go_to` with the angular gap in the chosen path direction.

Combination to consider: R0 and R1 are small, local and need no new controller knowledge, so they can go first (after the gate). They do not replace
R2 to R4 for student poll loops (section 2.3); whether async is still needed is judged on the measured capacity loss (M5, G4), not on stop latency.

## 4. The asynchronous read: one design with the fix of the zero-read bug

The fix plan (`Notes/motor-zero-read-fix-plan.md`, sections 5.1 to 5.4) and this plan describe the same mechanism from two sides. This section is the
merged design; the fix plan stays the work order and the rules (R1 to R8), and is not repeated here.

### 4.1 Shared state, one object per controller

One small object per controller (bus and address), created lazily on the bus object `I2CBus` (the object all motors share: `Nezha2.I2C`) and used by
every `I2CDevice` with that bus and address. It is not a module global (host tests need a fresh state per test) and not on `I2CDevice` or the motor.

| Field | Meaning | Written by |
|---|---|---|
| `not_before` | `ticks_ms()` stamp: no read request goes out before it | every command frame: `(ticks_ms() + 2) & 0x1FFFFFFF`, taken after the write returned |
| `frames` | counts every frame sent to the controller, commands and read requests | `command()` and `request()` |
| `readers` | an `asyncio.Lock`: one asynchronous reader at a time | the reader, around request, gap and fetch |

`I2CDevice` gets the funnel of fix plan 5.2: `command(data)`, `request(data)`, `fetch(buf)`, `cooldown_ms()`. The blocking `write_then_read` stays
for the one private blocking read (decision D3) and uses the same state: a blocking cool-down before its request, and its request counts as a frame,
so an asynchronous reader that sits in its gap at that moment sees the frame and retries.

### 4.2 The read

```
async def _read(self, opcode, dest):                 # pseudo-code, not implemented
    async with gate.readers:                         # readers of one controller serialize; commands never take this lock
        for attempt in range(_READ_TRIES):           # 3, then RuntimeError (R4: the caller always gets a number or an exception)
            while gate.cooldown_ms():                # after any command, wait out the pause; re-check after every yield
                await asyncio.sleep_ms(0)
            mark = gate.frames                       # no await between this check and the request: nothing can slip in
            device.request(frame)                    # counts one frame; the bus lock is held for the write only
            await asyncio.sleep_ms(settle_ms)        # other tasks run; commands may be sent here
            if gate.frames != mark + 1:              # a command was sent in the window: the reply is lost or doubtful
                continue                             # the unread request stays behind; the next request replaces it (B3)
            device.fetch(dest)                       # no await between the check and the fetch
            if opcode == 0x46 and not any(dest) and attempt == 0:
                continue                             # second line of defence for a stray zero angle (B6); a second zero is accepted
            return
        raise RuntimeError("could not read the motor: other code keeps sending commands")
```

Correctness argument. Another frame can only be sent in the gap by a task that runs while this one waits at the `await`, and every such frame
increments `frames`. After the gap no `await` follows until the fetch has finished, so no frame can slip between the check and the fetch. A read is
therefore either a reply to exactly its own request or discarded. The cool-down loop runs before every request, so the retry after an interrupting
command waits at least 0.8 ms after that command before it asks again: without it, every `stop()` or `start()` of the polled motor during a read
would be followed by a request for the same motor, which is the pair that kills the reads (B1). The merge is therefore not optional: the
interrupted-read path needs the cool-down.

Costs. An interrupted read takes the time already spent, plus the cool-down (at most 2 ms), plus one more settle and wire time: about twice a normal
read, rare. A read that follows a command waits at most 2 ms for the cool-down; with other tasks running that wait is covered by their yields.

### 4.3 Choices in the merge

| Topic | Fix plan 5.3 | Decision and reason |
|---|---|---|
| Cool-down before the request | yes | **Yes.** The retry of an interrupted read is a command followed by a request (B1) |
| Scope of the state | per controller (D-ZR1) | **Per controller.** One reply buffer (B3), one counter and one lock are per controller anyway; per motor would add state without a measured gain, and B6 shows cross-motor zeros |
| `I2CDevice` names | `command`, `request`, `fetch` | **These names.** The funnel has to tell commands (start a cool-down) from requests |
| Counter test | `frames != mark + 1` | **Same.** Every command in the window discards the read, not only those after about 1 ms, because the boundary of B4 was measured with a stop for the other motor on one Nezha only |
| Result of an interrupted read | raise after 3 attempts (D-ZR6) | **R4 with the bound of 3** (D2): the caller never sees an interruption, only a final `RuntimeError` |
| Zero angle as a second line of defence | yes (fix plan 5.2) | **Yes, angle only, one retry** (D5). A zero speed is normal at rest, so speed is never retried; at power-up a zero angle costs one extra read |
| Clock for the stamp | `ticks_ms()` | **`ticks_ms()`** (no allocation, 4.5 µs, B8); its 0.79 to 1.95 ms steps are why the stamp is `+2` |
| Upper bound of the gap | none | **None until M0** shows how long a reply stays valid (the longest measured fetch delay is 24 ms; M0 adds 30, 50, 100 ms). If a reply expires, discard a read whose gap exceeds the measured limit minus a margin |
| Cancelled reader | not covered | The `async with` releases the lock; the request stays unread. Harmless if U3 is benign (M3, M7) |
| Settle time | 4 ms until M0 | **4 ms until M0** |

Needs Alex: D5 (zero-angle retry) and D6 (gap bound), section 7. Everything else here follows from the evidence.

### 4.4 Why commands must not wait, and why a read is not a command

- If `stop()` had to wait for a reader lock, `stop()` would become `async`, and so would every command. That removes the main benefit and changes the
  student API a lot. So commands write at once and only stamp and count (fix plan R6); the read detects them with the counter.
- Readers do need a lock among themselves: a second request from another task is also a frame in the gap and, with one reply buffer (B3), replaces
  the first reply. Without the lock, polling tasks of different motors would interrupt each other all the time.
- `_acquire()` expires the previous command token. A read must never call it (the docstrings promise a read does not stop or replace a running move).
  So the token of Alex's idea cannot be the motor's command token.

### 4.5 Token design (Alex's idea) analysed

| Aspect | Finding |
|---|---|
| What the token would say | `was_completed` true: the value is a reply to our request. `is_expired` true: a command took the controller during the gap |
| Redundancy | `value is None` already means "not valid". A token carries information only if it later explains why (command, deinit, timeout), and students cannot act on that |
| What a caller can do with "interrupted" | Read again. That is what R4 does inside the library |
| Student effort | `angle, token = await motor.read_angle()` plus a check on every call, for an event that is rare (a command in a 4 ms gap) |
| Strength | Same vocabulary as `turn`; leaves room to extend; makes interruption visible for tests and diagnostics |
| Recommendation | R4 for the public read (always a number or an exception), with the interruption counted internally and visible to tests. Choose R2 or R3 only if Alex wants interruption visible to students |

### 4.6 Unknowns on the controller

| ID | Unknown | Status | Why it matters | Test |
|---|---|---|---|---|
| U1 | One reply buffer for all motors, or one per motor? Is the reply kept after it is read? | **Answered `[board]`**: one buffer, last request wins (B3). Whether a second fetch without a new request repeats the value is still in M1(c) | Readers serialize; no overlap | M1 (c) |
| U2 | What does a command in the window do to the pending reply, and does the **command** still work? | **Partly `[board]`**: a stop for the other motor 1000 µs or later after the request turns the reply into 0, sooner leaves it (B4); the command's own effect was not checked. Other command types and the same motor are untested for late arrival | The MakeCode "BUG" comment. If a command in the window is lost or corrupted the whole idea fails (G2) | M2 (every variant at 0, 500, 1000, 2000, 3000 µs, with an effect check), M7 |
| U3 | Does a request whose reply is never read leave the controller in a state that breaks the next request? | Open (the probe kind `UNREAD` exists and was not run) | The interrupted path leaves an unread reply behind | M3, M7 |
| U4 | Smallest wait after which the reply is valid; what does an early fetch return? | **Inferred only** (B4 timing reference): the reply is ready 1.5 to 2 ms (or 0.5 to 1 ms) after the request; fetches 4 to 24 ms later are right | Decides R0 and the gap length | M0 (waits 100 ms down to 0) |
| U5 | Does polling disturb a motion in progress? | Open | Poll-inspect-act relies on it | M4 |
| U6 | After a command in the window, does a second request after a 1 to 2 ms pause, with an unread request pending, return the right value and leave the reads alive? | Open | The retry path of section 4.2 combines a command, a short pause and a request over an unread one, which no run has tried | M7 |

Parallel reading of four motors, as asked: the wire carries one transaction at a time, and the controller has one reply buffer (B3), so there is no
overlap of two reads, not even of the settle time. Four reads take four times (wire plus settle) one after the other: about 22 ms per round. The gain
of the asynchronous form is that the loop is free during each settle, not that the reads finish sooner.

## 5. Experiments (board, human-run; the AI writes the scripts and reads the logs)

**Implemented in `code_stage4d.py`** (repo root, same rig as `code_stage4c.py`: motors on M3 and M4, button module on J3, rainbow ring on J2; C blue
= go, D red = stop, A / B = previous / next experiment; matrix digit = experiment number, ring bar = progress, verdict icon at the end). Deploy: add
`code_stage4d.py -> /code.py` as the only active `-> /code.py` line in `.vscode/cpfiles.txt` (Alex does that), Copy Files to Board, open the serial
console, press C for each experiment, send the whole log. After a run the bench selects the next experiment of the run order itself.

Run order and what each can do to the controller:

| Order | ID | Kill risk | Reason |
|---|---|---|---|
| 1 | M0 | low | reads only (no command near a read); the early fetch is new |
| 2 | M1 | low | reads only; two requests in a row were tried (S3-13) |
| 3 | M3 | low to medium | unread requests (U3) |
| 4 | M4 | low | a move and polling; the bench keeps 3 ms between the move frame and the first read |
| 5 | M5 | low | the library's `angle()` only: no command is sent while it polls |
| 6 | M6 | low to medium | reads of ports without a motor |
| 7 | M2 | medium | commands inside a read's window, late arrival, other and same motor |
| 8 | M7 | highest | the interrupted read and its retry with a 1 and 2 ms pause |

Hygiene for every board run (hardware note, "Rig and procedure"; fix plan, board protocol):

- A run that kills the reads costs a Nezha power cycle by Alex (the MCU board may stay on USB power; then Ctrl-D in the serial console). Put the
  experiments that probably do not kill first and the killers last (the order above).
- Before the first experiment each motor turns 3 turns and 107 degrees once (new rest position, nonzero angle: a zero reply then means dead reads,
  not the count after a power cycle). Later a motor that reads 0 is turned again; if it still reads 0 the experiment ends with ERROR and the
  instruction to power-cycle.
- Movements vary: the direction alternates from trial to trial (M2, M7) and from repeat to repeat (M4); no series of identical small forth-and-back
  moves; fewer than 100 trials of any one kind (M2 has 90 trials in 30 variant and delay cells).
- The bench never sends a read request less than 3 ms after a command frame (`Wire`), except M7's deliberate 1 and 2 ms. After every trial of M2 and
  M7 and at the end of every experiment it checks that both motors still read a nonzero angle (`DeadReads`).
- On a zero read: stop and report the version reply, whether the motors moved, and whether the Nezha was power-cycled since the last run.

Setup: Nezha V2 powered and reading correctly, two motors on M3 and M4, `Nezha2.I2C.bus`, frames as in `_fill`, no library code except M5. Each
experiment prints one `RESULT M<n> ...` line. A host run against a fake controller that models the findings (one reply buffer; a command 1 ms or more
after a request wipes the reply; a command for motor p followed within 1 ms by a request for p kills the reads) passed for all eight experiments, and
the same bench with the cool-down switched off was killed by M4 at its first poll, so the cool-down in `Wire` is what protects it. The board has not
run it.

| ID | Procedure | Answers | Decides | Time |
|---|---|---|---|---|
| M0 | Request `0x46`, busy-wait `s` in {100, 50, 30, 10, 6, 4, 3, 2, 1.5, 1, 0.5, 0.25, 0} ms, read; 60 repeats per `s`, motor at rest and while M3 turns at 30 percent. Classify against two 20 ms reference reads (ok, error, zero, off). Time a library-style read (`time.sleep(0.004)`). Liveness check after each block | U4 (early fetch, long wait); real read cost | G1, R0, gap length, D6 | about 2 min |
| M1 | Park M3 and M4 at different angles. (a) request M3, request M4, read: whose angle? (b) angle request, speed request, read 4 bytes while M3 turns. (c) request, read, read again without a new request | U1 (a is answered by B3; b and c are new) | G3 | under 1 min |
| M3 | One unread request, 500 ms, ordinary read, 10 times; a burst of 20 unread requests of all kinds, then an ordinary read and a version read, 5 times; a read with no request in front | U3 | G2 | about 15 s |
| M4 | The same 273 degree move at 30 percent with no polling, polled every 100 ms and every 25 ms, three repeats with alternating direction; end angle and time to 2700 tenths | U5 | whether reads may be frequent | about 45 s |
| M5 | Library `angle()` polled by 0, 1, 2 and 4 tasks every 23 ms and one task every 5 ms, next to a spinner task and a 10 ms ticker; loop capacity left, ticker lateness, read cost. Sends no command, so it is safe before the gate exists | Real duty cycle and jitter (section 2.3) | G4; baseline for later comparison | about 30 s |
| M6 | Read an empty port (M1, M2) and the version | What an unplugged motor returns (zeros, error, hang); the constructor-probe question | Error handling | seconds |
| M2 | M3 turns. Per variant and per delay in {0, 0.5, 1, 2, 3} ms between the end of the request and the start of the command frame, 3 trials: request `0x46`, command, fetch 6 ms after the request. Variants (safest first): stop M4 (running), speed limit 60 percent, start M4, relative 90 degree turn of M4, stop M3, start M3 at 60 percent. Classify the reply (right, zero, other, error) and check that the command took effect (the stopped motor stopped, the started one runs, the limit changes the speed of a following turn, the turn gains about 90 degrees) | U2, with the effect check that no earlier run has | G2 | about 4 min |
| M7 | M3 turns. Request `0x46`; 2 ms later a command (stop M4, start M4, stop M3, start M3 at 60 percent); the reply is not fetched; a pause of 2 ms, then 1 ms; a second request; 4 ms; fetch. 5 trials per case and pause. The reply must be right and both motors must still read nonzero | U2, U3, U6 | G2 | about 1 min |

## 6. Gates and early exit

| Gate | Condition | If it fails or holds |
|---|---|---|
| G1 | After M0: the smallest reliable wait is 1 ms or less | Take R0 (blocking read of about 2.3 ms with margin; it still pays the cool-down after commands) and R1; stop the async work, write down the result here. B4 suggests 1.5 to 2 ms, so G1 is not expected to hold; the other reading of B4 (0.5 to 1 ms) does not exclude it. If the smallest wait is about 2 ms, R0 gives a read of about 3.3 ms and G4 is recomputed with it |
| G2 | After M3, M2, M7: (i) every command in the window takes effect at every delay, for the other and the same motor; (ii) an unread reply does not break later requests; (iii) the retry after a 1 to 2 ms pause returns the right value and the reads stay alive | If (i) fails: R2 to R4 cannot keep `stop()` synchronous; exit to the gate with blocking reads plus R0 and R1 (and R6); do not serialize commands behind reads. If (ii) or (iii) fails: try a longer cool-down once, else the same exit |
| G3 | After M1 | **Passed on existing evidence** (B3): one buffer, the reader lock is part of the design. M1 (b) and (c) only confirm |
| G4 | After M5 | Measure lost capacity for a student-style poll loop (R1 does not apply to it) and for `turn` with R0 and R1 applied. If the recoverable part (settle wait, as measured in M0) is below about 10 percent of loop capacity in the realistic worst case (the number of motors and poll rates a LightTower program uses), R2 to R4 are not needed now; keep the findings in this file |

Sequence with the fix plan (its section 7): the gate with blocking reads (shared state, `command`, `request`, `fetch`, blocking cool-down) comes
first, removes the bug alone and stays in place whatever G1 to G4 say. M0 to M7 are bare-I2C and need no library change, so they may run before,
during or after the gate. The asynchronous read (fix plan step 6, this plan section 4.2) is built on the same state after G1 and G2 passed.

## 7. Decisions

### Open (Alex)

| ID | Question | Recommendation |
|---|---|---|
| D1 | Do R0 and R1 run before any async prototype? | Yes, as measurements and cheap steps, but not as a substitute: R1 does not help student poll loops, and R0's floor is probably 1.5 to 2 ms (B4). Run M0, M1, M3 first, then M2 and M7 last; they decide whether async is possible, R0 and R1 decide how much of it is still needed |
| D2 | If async is pursued: public form R2 (`int \| None`), R3 (tuple with token) or R4 (retry inside)? | R4. Interruption is rare, and the only sensible reaction is to read again. An interruption costs a lost reply and a cool-down (about twice a read) |
| D3 | Should a synchronous public `angle()` stay besides the asynchronous one? | No: one public way to read. One private blocking read remains for `set_zero()` without argument (fix plan D-ZR4) and shares the state of section 4.1. A public blocking read stays only if G2 fails |
| D4 | Should students poll at all (R6 `wait_until_angle`)? | Offer later; a teaching-level decision, not required for this work |
| D5 | Retry a zero angle once inside the read (section 4.3)? | Yes, angle only: B6 saw one-off zero replies for different-motor pairs, the cost is one extra read only when the angle is 0, and a second zero is returned as true |
| D6 | Bound the gap between request and fetch? | Not before M0 has measured how long a reply stays valid. If it expires, discard a read whose gap exceeded the measured limit minus a margin |
| Board | May the AI deploy `code_stage4d.py` to the board itself, and how often? | No: Alex copies it (one deployment for the whole run order, one more after a fix of the script) and sends the log; the AI writes nothing to the board |

### Settled

| ID | Decision | Date | Reason |
|---|---|---|---|
| S1 | Commands never wait for a read; stop stays synchronous | 2026-12-15 | Section 4.4; the fix plan (R6) has the same rule |
| S2 | A read never calls `_acquire` | 2026-12-15 | Section 4.4; docstrings promise it |
| S3 | No asynchronous-read code in `lib/` before G1 and G2 are decided on board evidence. The gate with blocking reads does not wait for them | 2026-12-16 | Alex asked for a plan only; another session edits `motor.py`; the gate is independent and fixes the bug alone (fix plan, section 7) |
| S4 | One shared per-controller state serves the gate and the asynchronous read; scope per controller; stamp `ticks_ms() + 2`; counter `frames`; reader lock; three attempts, then `RuntimeError` | 2026-12-16 | Section 4.3; matches the fix plan's D-ZR1, D-ZR2, D-ZR6 (Alex still has to answer those there) |
| S5 | The bench never sends a read request less than 3 ms after a command, except M7's 1 and 2 ms | 2026-12-16 | Fix plan R7; section 5 hygiene |

Check of the gates and decisions against the zero-read findings (2026-12-16): G1 is expected to fail (B4). G2 covers the window delays, the
same-motor cases and M7 (U2, U6). G3 is answered. G4 is unchanged. D1 and D2 stand. D3 has one internal exception, the blocking read for `set_zero()`
without argument (D-ZR4); if G2 fails, the blocking read is the only read and the exception disappears. D5 and D6 follow from B6 and B5.

## 8. Out of scope and rejected

- Multi-controller or non-Nezha boards (a controller abstraction is deferred in the motor notes).
- A hardware emergency stop: the library `stop()` is not one.
- Rejected: reading without any wait (MakeCode warns; M0 says whether it can work); a global sampler that always runs (R5 stays an option only for the
  duty-cycle problem).
- The detection of a dead controller in `turn` and `go_to` (fix plan R5) is the fix plan's work, not this plan's.

## 9. Sources

- MakeCode `pxt-nezha2` `main.ts` (https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts): `readServoAbsolutePostion`, `readSpeed`, the 4 ms wait and its warning comment.
- Vendor MicroPython `Nezha_V2.py` (https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/Nezha_V2.py): `readServoAbsolutePostion` (4 ms), `readServoAbsoluteSpeed` (3 ms).
- Library: `lib/planetx/motor.py`, `lib/planetx/i2c.py`, `lib/planetx/ports.py`, `lib/buttons.py`; the wrap decisions and costs of the ring strip
  `Notes/modulo-and-wrap-decisions.md`.
- Board facts: `Notes/hardware/EF05071_smart-brick-motor.md` (section "Board findings: the zero-read bug", runs S1 to S3, conclusions C1 to C10); the
  probe scripts `scripts/nezha_zero_read_probe/` (`pacing_probe.py` kinds `WIN_*`, `UNREAD`, `PAIR_*`); the bare-I2C runs of 2026-12-11 (two Nezhas,
  firmware 1.0.2 and 1.0.3, motors on M3 and M4, speed limit 30 percent).
- Fix of the zero-read bug: `Notes/motor-zero-read-fix-plan.md`.
