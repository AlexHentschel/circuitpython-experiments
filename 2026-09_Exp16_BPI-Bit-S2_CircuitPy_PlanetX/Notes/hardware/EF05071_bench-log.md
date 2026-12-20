# Experiment log: the Nezha V2 motor-read bench (`code_stage4d.py`)

The run-by-run record of the raw-frame bench `code_stage4d.py`: method, every run with its code version and Nezha state, the results of each
experiment, the hypotheses they support or refute, and the open questions. The digested conclusions (C1 to C15) and the earlier probe series S1 to
S3 are in `Notes/hardware/EF05071_smart-brick-motor.md`. What the results change in the library: `Notes/motor-async-read-plan.md` (section 2.4,
facts B1 to B14; gates in section 6) and `Notes/motor-zero-read-open-items.md`. Raw serial logs: `Notes/hardware/logs/`.

Status of every finding here: `evidence-supported` at most (one Nezha, one MCU board, small counts). Nothing is `verified`.

| Question | Section |
|---|---|
| How do I repeat a run exactly? | 1 (method), 2 (runs, code versions) |
| What did experiment M<n> show? | 3 |
| Which explanations are in play, and what would decide them? | 4 |
| What is still open, and what runs next? | 5 |

## 1. Method

**Rig.** BPI-Bit-S2 (ESP32-S2, CircuitPython 10.3.0) in the Nezha2 expansion board; Nezha V2 motor controller at I2C `0x10`, firmware `01 00 03`
(the second Nezha of the hardware note); I2C at 100 kHz on `board.IO19`/`board.IO20` (`Nezha2.I2C`). Two EF05071 smart motors on M3 and M4, no
load, nothing on the shafts. PlanetX button module on J3 (C blue = go, D red = stop), rainbow ring on J2 (progress and verdict). The Nezha runs from
its own supply (blue LEDs); the BPI-Bit-S2 from USB.

**Power order.** Nezha on and motors connected first, then USB to the BPI-Bit-S2. After a Nezha power cycle the motor counts start at 0.

**Deployment.** `.vscode/cpfiles.txt` maps `code_stage4d.py -> /code.py`; the library (`lib/`) is synced to the board as well. The operator (Alex)
copies the files; the AI never writes to the board. Serial console: `pyserial-miniterm` at 115200 baud.

**Procedure per run.** Press C to run the shown experiment; the bench then selects the next one of its run order (B and A step through the
numbers). Each experiment prints lines tagged `[M<n>]` and ends with `RESULT M<n> <verdict>: <summary>`. Before the first experiment after a start,
each motor turns 1187 degrees (or 200 degrees later, if it reads 0), so that every angle is nonzero and a zero then means dead reads.

**Dead reads.** After every trial of the risky experiments (M2, M7, M8, M9) and at the end of every experiment, the bench reads both motors; two
zero angles 20 ms apart end the experiment with `ERROR the reads died ...`. Recovery: Nezha off and on, Ctrl-D in the console, select the next
experiment. An experiment that starts on dead reads fails in its set-up turn ("motor 3 did not report its 200 degree turn") and gives no result.

**Frames and timing.** All experiments except M5 send hard-coded 8-byte frames `FF F9 port arg opcode high mode low` through one `Wire` object.
`Wire` waits (busy) at least 3 ms after any command frame before a read request (M7 lowers this on purpose), holds every frame 5 ms after an
absolute move `0x5D`, and read requests 5 ms after a zero command `0x1D`; M8 and M9 send their frame under test without that guard. Busy waits use
`time.monotonic_ns()` (30.5 us steps) and never yield. Pauses are measured from the end of one I2C call to the start of the next. Reference reads
wait 20 ms between request and fetch.

**Known measurement artefact.** Busy waits on this board sometimes run 10 to 20 ms long: in M0 the 10 ms and 6 ms waits ran a median of 20.3 ms
with the motor at rest (not while it turned), and M7's span "request to second fetch" was 14.7 to 30 ms where about 12 ms was expected. Cause
unknown (a CircuitPython background task is a guess). Every pause in a log is therefore a lower bound unless the line prints the measured value.

## 2. Runs

| Run | Date, log | Code | Nezha lives | Experiments |
|---|---|---|---|---|
| 1 | 2026-12-19 20:11, `logs/2026-12-19_20-11_code_stage4d_run1.txt` | commit `24733d4` (bench and library) | one life: power-cycled before M0; died in M7 | M0, M1, M3, M4, M5, M6, M10 (bench error), M2, M7 (died), M8 and M9 (started dead, no result) |
| 2 | 2026-12-19 20:20, `logs/2026-12-19_20-20_code_stage4d_run2.txt` (with the operator's notes on power cycles) | commit `24733d4`, same as run 1 | three lives: power cycle (with the BPI-Bit-S2 unplugged), M7 died; power cycle (BPI-Bit-S2 kept running), M8 died in its 1 ms block; power cycle (BPI-Bit-S2 unplugged), M9 | M7, M8, M9 |

| 3 | 2026-12-19 20:40, `logs/2026-12-19_20-40_code_stage4d_run3.txt` (with the operator's notes) | commit `4bf5c03` | three lives: power cycle (BPI-Bit-S2 unplugged), M11; power cycle (BPI-Bit-S2 unplugged), M11; power cycle (BPI-Bit-S2 kept running), M11, M10, M7 (died in its last row) | M11 three times, M10, revised M7 |

Bench changes between runs 2 and 3 (in commit `4bf5c03`): M7 rewritten to separate the two suspected causes of its death (section 3, M7); M10's
positioning fixed; M11 added (section 3). M0 to M6, M8 and M9 unchanged.

## 3. Results per experiment

### M0: settle sweep (run 1)

Request `0x46` for M3, busy-wait `s`, fetch; 60 fetches per wait, at rest and with M3 turning at 30 percent; each fetch classified against
reference reads before and after it (right = within 1.5 degrees at rest, 6 degrees turning; 0; "off" = wrong nonzero value; I2C error).

| Wait (ms) | 100 to 3 | 2 | 1.5 | 1 | 0.5 | 0.25 | 0 |
|---|---|---|---|---|---|---|---|
| At rest: right/0/off | 60/0/0 each | 60/0/0 | 59/0/1 | 6/21/33 | 3/57/0 | 0/60/0 | 0/60/0 |
| Turning: right/0/off | 60/0/0 each | 58/1/1 | 57/1/2 | 3/31/26 | 2/58/0 | 0/60/0 | 0/60/0 |

No I2C error; reads alive after both sweeps. While turning, the fetched angle matched the angle **at the request** (mean deviation -1.0 to +4.5
tenths at every wait up to 100 ms, while the shaft turned about 30 degrees per 100 ms). Library-style read (request, `time.sleep(0.004)`, fetch),
median of 40: request write 1.8 ms, sleep 4.06 ms, fetch 1.34 ms, total 7.2 ms (7.0 to 7.4).

Reading: the reply is ready about 2 ms after the request, 3 ms while a motor turns, and stays valid for at least 100 ms as a snapshot of the request
time. An early fetch is harmless to the controller but can return a plausible wrong angle. Hardware note C11.

### M1: reply buffer (run 1)

M3 parked at 189018 tenths, M4 at 11872. Request M3 then M4, one fetch: M4's value 20 of 20; M4 then M3: M3's value 20 of 20. Angle request then
speed request, one 4-byte fetch (M3 turning): the speed reply 20 of 20. A second fetch without a new request: 0, 20 of 20. Reading: one reply
buffer, the last request wins, and a fetch consumes the reply (C12).

### M2: a command in the window (run 1)

M3 turns. Request `0x46` for M3, a command 0, 0.5, 1, 2 or 3 ms later (end of the request to start of the command), fetch 6 ms after the request; 3
trials per variant and delay. Variants: stop M4 (running), speed limit 60 percent, start M4, relative 90 degree turn of M4, stop M3, start M3 at 60
percent.

- Every command took effect: 90 of 90.
- Reply right at 0 us: 18 of 18. Reply 0 at 500 us: 17 of 18 (one right, relative turn of M4); at 1, 2 and 3 ms: 18 of 18 each.
- Reads alive after every trial, including the same-motor variants (the next request came at least 3 ms after the command, after the fetch).

Difference from the probe series (C8, S3-18): there a stop for M4 500 us after the request left the reply intact, 30 of 30. Here M3 turned and the
fetch came 6 ms after the request; the cause of the difference is not known (H6).

### M3: unread requests (run 1)

One unread request, 500 ms, ordinary read of M3: correct 10 of 10. 20 unread requests in a row, then a read of M4: correct 5 of 5; version read
correct 5 of 5. A fetch 100 ms after a consumed reply and a fetch right after a stop: `00 00 00 00` (the last real reply was `F1 FF 02 00`).
Verdict PASS: unread requests leave no state that disturbs the next read.

### M4: polling versus a move (run 1)

The same 273 degree move at 30 percent, 3 runs each with no polling, polling every 100 ms and every 25 ms, alternating direction: moved 2728 to 2731
tenths in all 9 runs (mean 2729 at each level, spread 3 tenths; the motor's stated accuracy is 30 tenths); 2700 tenths reached after 974 to 1004
ms. Verdict PASS.

### M5: library capacity with blocking reads (run 1)

Library `angle()` (blocking, interim fix) polled by tasks next to a spinner task (counts loop turns) and a ticker that wants to wake every 10 ms.

| Load | Loop capacity left | Ticker late, mean / max | Read time |
|---|---|---|---|
| idle (spinner and ticker only) | 100 % (5708 turns) | 0.7 / 8.9 ms | none |
| 1 poller on M3 every 23 ms | 70 % | 2.7 / 20.6 ms | 7.08 ms (129 reads) |
| 2 pollers (M3, M4) every 23 ms | 39 % | 5.2 / 21.6 ms | 7.06 and 7.05 ms |
| 4 pollers (2 per motor) every 23 ms | 7 % | 11.3 / 26.7 ms | 7.00 to 7.02 ms |
| 1 poller every 5 ms (a student loop) | 25 % | 2.5 / 20.2 ms | 7.03 ms (316 reads) |

The baseline (gate G4) for the asynchronous reads.

### M6: ports without a motor (run 1)

M1 and M2 (no motor): angle `00 00 00 00` and speed `00 00`, no I2C error. Version asked with port 0 and with port 1: `01 00 03` both. A stop to M1
is accepted; M3 still answers afterwards. Reading: a missing motor looks like a motor at 0; reads cannot detect it.

### M7: interrupted read and its retry (runs 1 and 2, same code)

M3 turns at 30 percent. Request `0x46` for M3; 2 ms later a command; the reply is not fetched; `Wire` waits until 2 ms after the command; a second
request for M3; 4 ms; fetch. 5 trials per case. Cases in order: stop M4 (running), start M4 (at rest), stop M3, start M3 at 60 percent.

| Run | stop M4 | start M4 | stop M3 | start M3 |
|---|---|---|---|---|
| 1 | right 5/5 | right 5/5 | **reads died** (trial not logged) | not reached |
| 2 (fresh Nezha life) | right 5/5 | right 5/5 | **reads died** (trial not logged) | not reached |

The span from the first request to the second fetch was 14.7 ms median (max 30.0 and 30.4 ms) for stop M4 and 30.0 to 30.4 ms median for start M4,
where about 12 ms was expected; so the real pause before the second request was at least 2 ms and possibly much longer.

Reading: a request for motor p, a command for p inside its window, the reply left unfetched, then a new request for p at least 2 ms after the
command, killed the reads in 2 of 2 lives. The same with a command for the other motor did not (20 trials over 2 lives). Same-motor command-then-read
pairs with a fetched reply survived 0.5 ms (probe series S2) and 3 ms (M2, 30 trials). Hardware note C13. This is the retry path of the planned
asynchronous read, which is why the revised M7 followed.

**Revised M7 (run 3).** Cases stop M3 and start M3 at 60 percent (M3 turning at 30 percent before); rows, longest pause first; 5 trials per case
and row; the real pause is measured from the end of the command to the start of the second request (it includes the fetch in the "fetched" rows).

| Pause asked | Lost reply | stop M3 | start M3 | Real pause (min / median / max) |
|---|---|---|---|---|
| 8 ms | fetched first | right 5/5 | right 5/5 | 7.78 / 7.87 / 17.94 ms; 7.72 / 7.87 / 7.90 ms |
| 8 ms | not fetched | right 5/5 | right 5/5 | 7.84 / 7.87 / 8.00 ms; 7.78 / 7.84 / 7.90 ms |
| 4 ms | fetched first | right 5/5 | right 5/5 | 3.69 / 3.88 / 3.88 ms; 3.75 / 3.81 / 3.91 ms |
| 4 ms | not fetched | right 5/5 | right 5/5 | 3.75 / 3.81 / 3.94 ms; 3.78 / 3.81 / 3.85 ms |
| 2 ms | fetched first | **reads died at trial 1** (real pause 1.86 ms, second reply 0) | not reached | |

(The real pauses are about 0.1 to 0.3 ms shorter than asked: the guard counts from the end of the command write, the measurement starts a few
calls later.) Reading: fetching the lost reply does not matter; the pause does. After a command for p that lands inside a pending read of p, a new
request for p needs more than 1.9 ms and is safe at 3.7 ms or more (40 trials over both rows, 3 of 3 kills at 1.9 to 2 ms over three lives).
Plain command-then-read pairs need far less (0.5 ms passed 25 rounds, S2). H3b holds, H3 is refuted. Hardware note C13.

### M8: a second frame after an absolute move (run 2)

M3 rests. An absolute move `0x5D` of M3 by 120 degrees the short way (direction alternates), then after 8, 4, 2, 1 or 0 ms (end of that frame to
start of the next, busy wait, no guard) a second frame; 2 trials per cell. Second frames in order: version read, angle read of M4, stop M4, start M4
at 30 percent, absolute move of M4 by 90 degrees, absolute move of M3 to a second target, stop M3, angle read of M3. Checks: M3 arrived the short
way (or stopped short, or reached the second target), M4 still, running or at its target, the reply right, the reads alive.

- 8, 4 and 2 ms: every check ok in every cell (48 trials), including a stop, a second absolute move and an angle read of M3 itself.
- 1 ms: version read, angle read of M4, stop M4, start M4 and absolute move of M4 ok (10 trials). Then **the reads died after "absolute move of M3
  to a second target"** (first or second trial not logged). Stop M3 and the angle read of M3 at 1 ms, and the whole 0 ms block, did not run.

The bench's own frames after the second absolute move waited at least 5 ms (`Wire` holds after `0x5D`), so the killing pair is an absolute move of
M3 followed about 1 ms later by another absolute move of M3. Hardware note C14. This fits the vendor's "otherwise there is a BUG" comment at its
4 ms wait after `0x5D`. A relative move followed by a stop of the same motor with no pause did not kill (probe S3-20, 12 pairs).

### M9: the zero command (run 2)

**Part 1, what `0x1D` does.** M3 is turned to a new pose, gets the zero command, and its angle and speed are sampled (each sample: a 20 ms angle
read and a 20 ms speed read).

| Run | Count before | Samples after the command (ms: angle tenths, speed) |
|---|---|---|
| 1 | -10372 | 11: 1149, 5; 58: 979, 222; 200: 92, 570; 500: -1, 4; 999: 0, 0; 1500: 0, 0; 2500: 0, 0 |
| 2 | -2202 | 9: 1354, 21; 56: 1164, 228; 200: 192, 641; 499: -2, 4; 1000: 0, 0; 1500: 0, 0; 2501: 0, 0 |

The zero command jumps the count to a value within one turn, then **drives the shaft** at up to about 640 degrees per second (faster than the 30
percent limit) until the count is 0, within about 0.5 s; the shaft then rests. In run 2 (after run 1's zero) the jump fits the old count modulo one
turn (-2202 mod 3600 = 1398, and 1354 after 9 ms of motion). In run 1 (count counted from the power-on pose) it does not (-10372 mod 3600 = 428,
read 1149 after 11 ms). Hardware note C15; explanation H5.

**Part 2, a second frame after `0x1D`.** M3 turned 40 to 70 degrees, the zero command, then after 8, 4, 2, 1 or 0 ms an angle read of M4, a 45
degree relative move of M4, a stop of M3 or an angle read of M3; 2 trials per cell (40). Every second frame acted, every M4 reply was right, the
reads stayed alive in every trial, and M3's count was 0 after 1.5 s in every trial. The angle read of M3 right after the command returned values of
-389 to +61 tenths (the shaft on its way home), at every delay including 0 ms. Verdict INFO.

Reading: reads need no pause after `0x1D` to stay alive (10 same-motor reads at 0 to 8 ms), but a read during the first ~0.5 s returns the
moving count. The vendor's 1 s wait after `0x1D` is the time to get home.

### M11: where the zero command goes (run 3)

Run as the first experiment after each Nezha power cycle (count 0 at the power-on pose); it does not turn the motors first and is not in the run
order, so the bench stays on 11 for the next life. Per motor, M3 then M4:

1. The zero command at count 0. Power-on pose as home: nothing moves. Fixed home: the shaft drives there (count jumps, then goes to 0).
2. A relative turn of 100 degrees in direction 2 (count about -1000), then the zero command. Tests the guess from M9 that the count always jumps
   into [0, 360) degrees and the shaft drives down (that would be a jump to about 2600 and 260 degrees down, rather than back up 100).
3. A turn by Y degrees (60 to 300, from the clock), and the shaft stays there through the power cycle. A fixed home predicts that the next life's
   step 1 jumps to that count, taken the short way round (within -180 to +180 degrees).

First samples after the zero command (about 10 ms after it; the shaft has barely started) against the prediction from the previous life:

| Life | Motor | Step 1: first count (prediction) | Step 1 travel | Step 2: count before, first count after | Left at (step 3) |
|---|---|---|---|---|---|
| 1 | M3 | -1231 (no previous life) | up to 0 in 0.5 s, speed up to 607 | -997, -953, up to 0 | 1638 |
| 1 | M4 | 275 (no previous life) | down to 0, speed up to 358 | -997, -953, up to 0 | 2238 |
| 2 | M3 | 1548 (1638) | down to 0, speed up to 700 | -997, -990, up to 0 | 2352 |
| 2 | M4 | -1317 (2238, the short way -1362) | up to 0, speed up to 613 | -1000, -949, up to 0 | 2972 |
| 3 | M3 | -1218 (2352, the short way -1248) | up to 0, speed up to 594 | -997, -958, up to 0 | 2869 |
| 3 | M4 | -620 (2972, the short way -628) | up to 0, speed up to 626 | -1002, -949, up to 0 | 1188 |

- In every life, step 1 moved: home is **not** the power-on pose.
- All four predictions held, within 0.8 to 9 degrees (the 9 degrees: M3, life 1 to 2; the shaft may shift a little at power-off, or the first
  sample was late). So home is **a fixed pose of each motor that survives power cycles**.
- The shaft takes **the short way** home (jumps of -132 to +155 degrees; step 2 went back up 100 degrees, not down 260). The guess "always down"
  from M9 is refuted; M9's jumps fit the short way as well (-220 degrees became +140).
- The trip home takes about 0.5 s from up to 155 degrees, at up to about 700 degrees per second, whatever the speed limit.

Reading: the zero command drives the shaft the short way to a fixed home of the motor (presumably its own absolute encoder's zero) and sets the
count to 0 there. The count after power-on is measured from the power-on pose instead, which is arbitrary. Hardware note C15.

### M12: the zero command's home, by eye (designed after run 3, not run yet)

A visual cross-check of M11, because a MakeCode session remembered by Alex suggested the opposite (home = the power-on pose). A pointer on M3's
shaft; four rounds, each the first experiment after a Nezha power cycle, with the BPI-Bit-S2 kept on USB and no Ctrl-D (the bench keeps the round
number and the offset in memory). Round k: (1) the zero command at count 0, (2) the pointer shows HOME (marked in round 1, checked afterwards),
(3) a relative turn to HOME +135, -90 or +60 degrees (rounds 1 to 3), left there through the power cycle; round 4 only zeroes. Predictions for
rounds 2 to 4: a fixed home swings the pointer back by 135, 90 and 60 degrees onto the HOME mark; "home is the power-on pose" leaves it still. Every
movement and pose difference is 45 degrees or more. A host run against the fake controller passed.

### M10: absolute move after many turns (runs 1 and 3)

Run 1: not measured (a bench bug: it reached the start count but its last check after the loop was missing; fixed). Run 3 (life 3, after M11; the
count then counts from M11's home): M3 brought by relative moves to a start count, then an absolute move to 0 at speed limit 60 percent, followed
every 100 ms until the shaft rests.

| Start count (tenths) | Path byte | End count | Travel |
|---|---|---|---|
| 7194 (2 turns) | 1 (shortest) | 7194 | 0 (already within 0.6 degrees of a 0) |
| 18091 (5 turns + 9 degrees) | 1 | 18002 | -89 tenths, the nearest 0 |
| 18089 | 2 (MakeCode: clockwise) | 21602 | +3513 tenths: on to the next 0 with the count rising |
| 18102 | 3 (MakeCode: counterclockwise) | 18002 | -100 tenths: the nearest 0, with the count falling |
| -18100 (minus 5 turns + 10 degrees) | 1 | -18002 | +98 tenths, the nearest 0 |

Reading: an absolute move goes to the **nearest** pose with that angle within one turn (path 1), never unwinds the count. Path byte 2 turns with
the count rising (the long way here). Path byte 3 turned with the count falling, which was also the short way, so it does not yet prove that 3
forces the falling direction. Hardware note C16.

## 4. Hypotheses

| ID | Hypothesis | For | Against or open | What decides it |
|---|---|---|---|---|
| H1 | The kill is a corrupted per-motor state when a request for p arrives while the controller still handles a command for p (hardware note, hypothesis 1) | C1, C4, the per-motor pattern, M8's same-motor kill | Why M7 kills at 2 ms or more while plain pairs survive 0.5 ms | M7 revised |
| H2 | The reply is produced about 2 ms after a request into one latch; a later command clears it | M0 (ready at 2 to 3 ms), M2 (lost from 500 us), M1 (one buffer) | M2 at 500 us vs C8 at 500 us (H6) | done for the design |
| H3 (refuted by run 3) | M7's kill needs the unfetched request: a command for p that lands on a pending reply of p leaves a state in which the next request for p kills, longer than the usual ~1 ms. Alternative H3b: the pause, not the unfetched reply, matters (2 ms not enough after a command in a window) | 2 of 2 lives; other-motor cases pass | Run 3: with the lost reply fetched, 1.86 ms killed and 3.7 ms or more passed; not fetched, 3.7 ms or more passed. **H3b holds**: the pause after a command that hit a pending read of the same motor must be more than 1.9 ms; 3.7 ms passed (20 trials per row group) | done |
| H4 | Two absolute moves of the same motor closer than about 2 ms kill; the vendor's 4 ms after `0x5D` guards against this | M8 1 ms kill; 2 ms passed for every frame kind | Whether a stop or a read of p 1 ms after `0x5D` also kills (not reached); 2 trials per cell | not needed for the library (it holds every frame about 5 ms after `0x5D`) |
| H5 (supported by run 3) | `0x1D` drives the shaft the short way to a fixed home of the motor (the same pose every time, across power cycles), not to the pose it had at power-on; the count is 0 there | Run 2's jump fits "count mod one turn" after run 1 had zeroed; run 1's does not fit the power-on frame | MakeCode users report "back to the power-on pose"; no marked shaft yet | M11, run 3: step 1 moved in 6 of 6 motor-lives; 4 of 4 predictions from the previous life held within 0.8 to 9 degrees | M12 by eye (Alex remembers a MakeCode run that went to the power-on pose) |
| H6 | The reply's loss at 500 us depends on the motor turning or the fetch delay | M2 (turning, fetch at 6 ms) vs C8 (at rest, fetch at 4 ms) | not tested | not needed: the design discards any read whose window saw a command |
| H7 | The library's hold after `0x5D` (no frame for about 4 ms; `_LONG_PAUSE_MS = 5` in `lib/planetx/motor.py`, used by `go_to`) can shrink to about 2 ms | M8: at 2 ms all 8 frame kinds passed, 2 trials each (16 trials, 6 of them same-motor) | Thin: 2 trials per cell; at 1 ms only the second absolute move was reached, so a stop or read of the same motor at 1 to 2 ms is untested; the busy waits can run long, so "2 ms" may have been longer; the kill rate after a command fell smoothly with the pause in the probe series (no sharp threshold), so 2 ms may fail rarely. Gain is small: the hold applies once per `go_to` (one frame), so it saves about 2 ms per `go_to` and delays a stop right after it by that much less | 50 or more trials per frame kind at 2 and 3 ms after `0x5D`, the same-motor stop and read first, with the real gap measured (as the revised M7 does); worth it only if `go_to` latency ever matters |

## 5. Open questions and next runs

1. The board round of `code_stage4d.py` is complete for the design: every question it was built for has an answer (run 3 ended with M7's
   deliberate kill; the Nezha needs a power cycle before the next use).
2. M12 by eye (four Nezha power cycles), to rule out a counting artefact in M11.
3. Optional, small: whether path byte 3 forces the falling direction (M10 from a start where falling is the long way); a single trial would do.
4. Not planned (diminishing returns): M8's remaining 1 ms and 0 ms cells (the library holds after `0x5D` anyway); H6; H7 (an optimisation of
   about 2 ms per `go_to`).
