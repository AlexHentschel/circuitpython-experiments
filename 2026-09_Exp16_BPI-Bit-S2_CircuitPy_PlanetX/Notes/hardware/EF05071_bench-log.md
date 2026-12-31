# Experiment log: the Nezha V2 motor-read bench (`code_stage4d.py`)

The run-by-run record of the raw-frame bench `code_stage4d.py`: method, every run with its code version and Nezha state, the results of each
experiment, the hypotheses they support or refute, and the open questions. The digested conclusions (C1 to C20) and the earlier probe series S1 to
S3 are in `Notes/hardware/EF05071_smart-brick-motor.md`. What the results change in the library: `Notes/motor-async-read-plan.md` (section 2.4,
facts B1 to B14; gates in section 6), `Notes/motor-review-todo.md` (open motor work), and the archived `Notes/archive/motor-zero-read-open-items.md`. Raw serial logs: `Notes/hardware/logs/`.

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

**Dead reads.** After every trial of the risky experiments (M2, M7, M8, M9, M14, M18, M19) and at the end of every experiment, the bench reads both
motors; two zero angles 20 ms apart end the experiment with `ERROR the reads died ...`. Recovery: Nezha off and on, Ctrl-D in the console, select the
next experiment. An experiment that starts on dead reads fails in its set-up turn ("motor 3 did not report its 200 degree turn") and gives no result.

**Kill order and wear.** The bench's run order (M0, M1, M3, M4, M5, M6, M10, M2, M7, M8, M9) puts the experiments that cannot kill the reads first and
the killers last; M11 to M20 are selected by hand (M11 and M12 as the first experiment of a Nezha life; M14, M18 and M19 last, since they can kill).
Movements vary: directions alternate between trials, M14 adds random 90 to 270 degree moves, no series of identical small forth-and-back moves, fewer
than about 100 trials of one kind per life. M14 runs its trials in blocks of 6 per motor rather than alternating every trial, so that a state that
builds up on one motor is not hidden (Alex).

**Host check.** Before each board run, the bench ran on the host against a fake controller that models the findings so far (one reply buffer; a
command 1 ms or more after a request wipes the reply; a same-motor request too soon after a command kills the reads). With `Wire`'s pause switched
off, the fake was killed by M4 at its first poll, so that pause is what protects the bench.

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
| 4 | 2026-12-19 21:24, `logs/2026-12-19_21-24_code_stage4d_run4.txt` (with the operator's notes; the note naming commit `4bf5c03` is carried over from run 3) | commit `7fe38c2` (the first with M12) | five lives with valid M12 rounds, plus attempts while the Nezha was off (I2C errors) | M12 |
| 5 | 2026-12-19 23:04, `logs/2026-12-19_23-04_code_stage4d_run5.txt` (with the operator's notes) | commit `10e9140` (the first with M13 and M14) | one life: power cycle (BPI-Bit-S2 kept running), M13, M14 (died in its 2.5 ms row) | M13, M14 (seed 38417) |
| 6 | 2026-12-19 23:12, `logs/2026-12-19_23-12_code_stage4d_run6.txt` (with the operator's notes; the first `RESULTS` line still shows run 5's `M14=ERROR`, since the BPI-Bit-S2 kept running) | commit `10e9140`, same as run 5 | two lives: power cycle (BPI-Bit-S2 kept running), M13; power cycle (BPI-Bit-S2 kept running), M14 | M13, M14 (seed 23, every row passed) |
| 7 | 2026-12-20 01:43, `logs/2026-12-20_01-43_code_stage4d_run7.txt` (with the operator's notes) | commit `489529c` (the first with M15 to M18) | one life: power cycle (BPI-Bit-S2 kept running), M15 (ended after its 7th trial with a dead-reads report, most likely a false alarm: section 3, M15) | M15 (incomplete) |
| 8 | 2026-12-20 01:48, `logs/2026-12-20_01-48_code_stage4d_run8.txt` (with the operator's notes; the bench kept running across the power cycle, so the last `RESULTS` line still lists M15 to M17, and its `M15=ERROR` comes from bus errors while the Nezha was off, not copied into the log) | commit `fc4df6e` | two lives: power cycle (BPI-Bit-S2 kept running), M16, M17, M15; power cycle (BPI-Bit-S2 kept running), M18 | M16 (PASS), M17, M15, M18; reads alive throughout |
| 9 | 2026-12-20 02:48, `logs/2026-12-20_02-48_code_stage4d_run9.txt` (with the operator's notes) | commit `a9c25fa` (the first with M19 and M20) | one life: power cycle with the BPI-Bit-S2 unplugged, M20, M19 | M20, M19; reads alive throughout |

Bench changes between runs 2 and 3 (in commit `4bf5c03`): M7 rewritten to separate the two suspected causes of its death (section 3, M7); M10's
positioning fixed; M11 added (section 3). M0 to M6, M8 and M9 unchanged. Between runs 3 and 4 (commit `7fe38c2`): M12 added. Between runs 4 and 5
(commit `10e9140`): M12 counts a round only when its first read worked; M13 and M14 added. After run 6 (commit `489529c`): M15 to M18 added. After run
7 (commit `fc4df6e`): `alive` reports both motors, their speeds and the version reply when it finds a zero; M15 runs the start case last and probes
every step after each trial. After run 8 (commit `a9c25fa`): M19 and M20 added.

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

### M7: interrupted read and its retry (runs 1 and 2 with the first version, run 3 revised)

M3 turns at 30 percent. Request `0x46` for M3; 2 ms later a command; the reply is not fetched; `Wire` waits until 2 ms after the command; a second
request for M3; 4 ms; fetch. 5 trials per case. Cases in order: stop M4 (running), start M4 (at rest), stop M3, start M3 at 60 percent.

| Run | stop M4 | start M4 | stop M3 | start M3 |
|---|---|---|---|---|
| 1 | right 5/5 | right 5/5 | **reads died** (trial not logged) | not reached |
| 2 (fresh Nezha life) | right 5/5 | right 5/5 | **reads died** (trial not logged) | not reached |

The span from the first request to the second fetch was 14.7 ms median (max 30.0 and 30.4 ms) for stop M4 and 30.0 to 30.4 ms median for start M4,
where about 12 ms was expected; so the real pause before the second request was at least 2 ms and possibly much longer.

Reading (refined by the revised M7 and by M14): a same-motor command inside a pending read, then a new request for that motor at least 2 ms
later, killed the reads in 2 of 2 lives; the same with a command for the other motor did not (20 trials over 2 lives). Hardware note C13.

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
Plain command-then-read pairs need far less (0.5 ms passed 25 rounds, S2). H3 is refuted: the pause decides. Hardware note C13.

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

The zero command jumps the count to a value within half a turn, then **drives the shaft** at up to about 640 degrees per second (faster than the
30 percent limit) until the count is 0, within about 0.5 s; the shaft then rests. In run 2 (after run 1's zero, so the count counted from home)
the jump is the old count's distance from home (-2202 tenths is 1398 past the whole turn at -3600; 1354 after 9 ms of motion). In run 1 the count
counted from the power-on pose, so the jump (1149) is the distance from home, not from that pose: M11 and M12 showed home is a fixed pose of the
motor. Hardware note C15.

**Part 2, a second frame after `0x1D`.** M3 turned 40 to 70 degrees, the zero command, then after 8, 4, 2, 1 or 0 ms an angle read of M4, a 45
degree relative move of M4, a stop of M3 or an angle read of M3; 2 trials per cell (40). Every M4 frame acted, every M4 reply was right, the
reads stayed alive in every trial, and M3's count was 0 after 1.5 s in every trial, also after the stop of M3: the stop did not halt the drive
home (M13 confirmed it 100 ms into the drive). The angle read of M3 right after the command returned values of
-389 to +61 tenths (the shaft on its way home), at every delay including 0 ms. Verdict INFO.

Reading: reads need no pause after `0x1D` to stay alive (10 same-motor reads at 0 to 8 ms), but a read during the first ~0.5 s returns the
moving count. The vendor's 1 s wait after `0x1D` is the time to get home.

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
the count rising (the long way here). Path byte 3 turned with the count falling, here also the short way; M13 showed that it forces the falling
direction also the long way. Hardware note C16.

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

### M12: the zero command's home, by eye (run 4)

A visual cross-check of M11, because a MakeCode session remembered by Alex suggested the opposite (home = the power-on pose). A pointer on M3's
shaft; rounds, each the first experiment after a Nezha power cycle, with the BPI-Bit-S2 kept on USB and no Ctrl-D (the bench keeps the round number
and the offset in memory). Round k: (1) the zero command at count 0, (2) the pointer shows HOME (marked in round 1, checked afterwards), (3) a
relative turn to HOME +135, -90 or +60 degrees (rounds 1 to 3), left there through the power cycle; round 4 only zeroes. Predictions: a fixed home
swings the pointer back by the offset onto the HOME mark; "home is the power-on pose" leaves it still.

Run 4 did not follow the planned rounds: pressing C while the Nezha was off gave I2C errors, and those attempts still advanced the round counter
(fixed since: a round counts only once its first read worked). The valid rounds, in order:

| Valid round | Left before the power cycle | Zero command after the power cycle (first count, after about 10 ms) | Then |
|---|---|---|---|
| 1 | unknown (end of run 3) | 1272, then down to 0 in 0.5 s: moved | turned to HOME +135 |
| 2 | HOME +135 | 1240 (prediction: about 1350, minus the first 10 ms of motion), down to 0: swung back | stayed at HOME (counted as the last round) |
| 3 | HOME (count 0) | -1 and 0: stayed (it was at home already) | turned to HOME +135 |
| 4 | HOME +135 | 1241, down to 0: swung back | turned to HOME +60 |
| 5 | HOME +60 | 542, down to 0: swung back | stayed at HOME |

Alex's observations (operator notes of run 4): the pointer always returned to the HOME mark; to rule out power through other paths, the motors were
unplugged and the still powered BPI-Bit-S2 was pulled out of the Nezha during power cycles; with the two motors swapped between ports, each motor
kept its home, so the home lives in the motor, not in the controller. The notes also said the two homes differ; Alex corrected that on 2026-12-22:
the home is the same marked pose on every motor (a thin line on the body and one on the red disk), and what differed were the poses the motors
had been left in. Switching the Nezha off also reads as a press
of the stop button D (the PlanetX button module on J3 is powered by the Nezha).

Reading: confirmed by eye. Home is a fixed pose stored in each motor (the same marked pose on every motor) that survives power cycles and moves with the motor to another port; the zero command
drives there the short way and sets the count to 0. Hardware note C15.

### M13: zero-command details and path byte 3 (runs 5 and 6)

No risk to the reads (every frame keeps the bench's guards). M3 is first sent home with the zero command, so the counts below are measured from home.
Each run is one Nezha life.

**(a) The zero command after 5.2 turns.** From home, +1872 degrees (5 turns and 72 degrees), then the zero command: does the count end at 0 (turns
dropped, the shaft turns 72 degrees back) or at 18000 (turns kept)? The same from -1872.

| Run | Start count | First samples (ms: count tenths, speed degrees per second) | End count |
|---|---|---|---|
| 5 | 18722 | 10: 696, 23; 58: 534, 180; 199: 3, 312 | 0 |
| 5 | -18722 | 10: -702, 1; 57: -553, 195; 200: 0, 341 | 0 |
| 6 | 18722 | 9: 668, 6; 57: 516, 213; 201: 5, 303 | 0 |
| 6 | -18722 | 9: -713, 11; 57: -558, 168; 201: 0, 329 | 0 |

The count jumped at once to the 72 degrees beyond the last whole turn (722 tenths, 668 to 713 after about 10 ms of motion) and ran down to 0 in
about 0.2 s: **the turns are dropped**, in both directions (4 of 4; with run 1's M9 from -10372: 5 of 5).

**(b) Path byte 3 where falling is the long way** (speed limit 60 percent).

| Run | Start count | Target angle | Shortest path would end at | Path 3 ended at (range seen) |
|---|---|---|---|---|
| 5 | 897 | 180 degrees | 1800 (90 degrees up) | -1802 (-1802 to 863): 270 degrees down |
| 5 | 300 | 90 degrees | 900 (60 degrees up) | -2700 (-2700 to 300): 300 degrees down |
| 6 | 900 | 180 degrees | 1800 | -1802 (-1805 to 900): 270 degrees down |
| 6 | 302 | 90 degrees | 900 | -2700 (-2700 to 302): 300 degrees down |

**Path byte 3 forces the falling direction** (MakeCode: counterclockwise), also the long way, 4 of 4; the count follows the shaft below 0.

**(c) A stop on the way home.** From +150 degrees the zero command, a stop of M3 100 ms later, then the count every 100 ms for 1 s: run 5: 248, -1,
-1, 0, 0, 0, 0, 0, 0, 0; run 6: 253, -1, -1, 0, ... 0. **The stop did not halt the drive home** (2 of 2): 100 ms after the stop the shaft was
25 degrees from home and still moving; it arrived. This fits M9 part 2, where a stop of M3 0 to 8 ms after the zero command left M3 at 0 after
1.5 s in 10 of 10 trials. Not tested: whether a move (rather than a stop) of the same motor during the drive home acts.

Reading: hardware note C15 (turns dropped, a stop ignored during the drive home) and C16 (path byte 3).

### M14: the pause after a command, about 3 ms (runs 5 and 6)

Tests H8 (Alex, 2026-12-19). Per trial, as the revised M7: request for motor p (turning at 30 percent), 2 ms, a stop or start of p (alternating),
the pause under test (busy wait, measured from the end of the command to the start of the request), request, 4 ms, fetch, then the alive check.
Rows, longest first: 3.5 ms (30 trials), 3.0 ms (60), 2.5 ms (30); the experiment ends at the first kill. A trial counts for its row only if the
measured pause is within 0.2 ms of the target (longer ones are reported apart). Load and wear: blocks of 6 trials on M3, then 6 on M4, and so on
(Alex: switching the motor every trial could hide a state that builds up on one motor); at each switch both motors turn a pseudo-random 90 to
270 degrees in a random direction (the seed is printed; setting `_M14_SEED` in `code_stage4d.py` repeats a run). Decision rule set before the
runs: only if all three rows pass may the library's stamp go from `ticks_ms() + 6` (more than 3.9 ms) to `+ 5` (more than about 2.9 ms). Each
run is one Nezha life.

| Run (seed) | Row | Counted (too long) | Right / zero / other / error | Measured pause, min / median / max |
|---|---|---|---|---|
| 5 (38417) | 3.5 ms | 30 of 30 (0) | 30 / 0 / 0 / 0 | 3.57 / 3.57 / 3.69 ms |
| 5 | 3.0 ms | 57 of 60 (3) | 57 / 0 / 0 / 0 | 3.05 / 3.08 / 3.17 ms |
| 5 | 2.5 ms | **reads died at trial 11** (motor 4, stop, measured 2.62 ms; the second reply was 0) | 10 passed before (6 on M3, 4 on M4) | |
| 6 (23) | 3.5 ms | 30 of 30 (0) | 30 / 0 / 0 / 0 | 3.54 / 3.57 / 3.69 ms |
| 6 | 3.0 ms | 57 of 60 (3) | 57 / 0 / 0 / 0 | 3.05 / 3.08 / 3.17 ms |
| 6 | 2.5 ms | 30 of 30 (0) | 30 / 0 / 0 / 0 | 2.53 / 2.56 / 2.66 ms |

After run 5's kill both motors read 0 (the alive check reads motor 3 first), as in every earlier kill.

Reading: the danger after a command that hit a pending read of the same motor reaches at least 2.6 ms and is rare there: 1 kill in 41 trials at
2.53 to 2.66 ms. 3.05 ms and more passed 174 of 174 here (214 of 214 with M7's 3.7 ms and more); with 0 kills in 114 trials at about 3.1 ms the
kill rate there is below about 2.6 percent per trial (95 percent confidence). The kill rate falls smoothly with the pause, without a sharp edge.
Decision rule (above): it asked for all rows to pass; run 6 passed them, run 5 did not. A stamp of `ticks_ms() + 5` guarantees more
than about 2.9 ms, 0.3 ms above the seen kill and in the unmeasured span from 2.66 to 3.05 ms; `+ 6` guarantees more than 3.9 ms, 1.3 ms above
it. The gain of `+ 5` is at most about 1 ms of latency on a read that follows a command, no loop time; a kill is silent to the program and costs a
power cycle. The library keeps `+ 6`. Hardware note C13.

### M15 to M20 (M15 to M18 designed after run 6, run in runs 7 and 8; M19 and M20 designed after run 8, run in run 9)

Shared rules: a trial that needs a count from home starts with a zero command; the motor under test alternates between M3 and M4 (M19 and M20 run each
case on both); every trial ends with the motor turned about 90 degrees away from home, so `alive` can tell dead reads from a count of 0. Host runs
against a fake controller (the drive home ignoring a stop; other commands either ignored or acting; for M20 also a drive that ignores commands for a
while after arrival) gave the expected reading in every case.

- **M15, a command during the drive home** (open items 2.1). From +150 or -150 degrees the zero command; 100 ms later a 90 degree relative move, an
  absolute move to the angle 90, a second zero command, a start at 30 percent, or nothing (control); then the count every 100 ms for 2.5 s; 10 trials.
  Reading per trial: never home = took over during the drive; home, then away = acted after the drive; home and staying = ignored. After each trial
  (run 8) a probe: the count and speed, then after a stop, then after a 90 degree turn, with the version reply.


  | Case | Run 7 (first counts every 100 ms) | Run 8 (first counts every 100 ms) | Reading |
  |---|---|---|---|
  | control | M3 from 1500: 221, 1, -1, -1, 0; M4 from -1497: -248, -1, 0 | M3: 241, 3, -1, -1, 0; M4: -282, -9, 0 | home after about 0.2 s, 4 of 4 |
  | relative move of 90 degrees | M3: 231, 2, -1, -1, 0; M4: -268, -4, -1, -1, 0 | M3: 235, 1, -2, -3, 0; M4: -263, -1, 3, 3, 0 | home and stayed: **the move was lost** (not queued), 4 of 4 |
  | absolute move to 90 | M3: 236, 3, -1, -1, 0; M4: -269, -5, -1, 0 | M3: 235, 2, -1, -1, 0; M4: -263, -2, 2, 2, 0 | **lost**, 4 of 4 |
  | second zero command | not run | M3: 230, 2, -1, -1, 0; M4: -266, -1, 1, 0 | no visible effect, 2 of 2 (lost and "restarted" look the same) |
  | start at 30 percent, count rising | M3 from 1497: 200, -34, -37, -36 ... -36 | M3 from 1502: 188, -92, -105 ... -105; M4 from -1500: -209, 115, 156 ... 156 | the shaft passed home in the drive's direction and **stopped 3.6 to 15.6 degrees beyond it, not turning**, 3 of 3 |

  Run 8 probes: after every case but the start, count 0 and speed 0, the same after a stop, and the 90 degree turn moved 897 to 900 tenths; version
  reply `01 00 03` every time. After the start case the count stood at -105 (M3) and 156 (M4) with a speed reading of 5 and 6 degrees per second; 300
  ms after a stop the count was 0 with the speed still 68 and 99 degrees per second, so the stop most likely let the drive home finish; the 90 degree
  turn after it moved 897 and 900. The reads stayed alive on both motors.

  Run 7's dead-reads report after the start case was most likely a false alarm: the trial's end sent a stop (which lets the drive home finish, as the
  run-8 probe shows) and 100 ms later the 90 degree turn, which fell into that drive and was lost; the count then stayed 0 at home, and the `alive` of
  that version, which read only motor 3 and no version reply, took 0 twice for dead reads. So the start during the drive home is no new kill trigger.

- **M16, a stop during a relative move** (open items 2.2). 720 degrees, 3 turns or 3 s; 30 and 100 percent; both directions; M3 and M4 (24 trials).
  Stop 300 ms after the move frame, then the count every 50 ms for 1 s. PASS only if every move was halted. **Run 8: PASS, 24 of 24**, the same in
  every unit and both directions. The shaft coasts on after the stop:


  | Speed | Turned in the 300 ms before the stop | Coast after the stop, M3 | Coast after the stop, M4 |
  |---|---|---|---|
  | 30 percent | 77.8 to 81.4 degrees | 10.8 to 11.4 degrees | 6.6 to 7.5 degrees |
  | 100 percent | 258.6 to 283.1 degrees | 37.8 to 41.1 degrees | 22.8 to 28.3 degrees |

- **M17, the half-turn edge** (open items 2.3). From home one relative move of 176 to 184 degrees (M3 always with the count rising, M4 always falling;
  18 trials); the count reached, the zero command, the first count after it (a reference read: request about 5 ms after the command, fetch 20 ms
  later; the value is the count at the request) and the counts every 100 ms for 0.6 s. Run 8:


  | Motor | Reached (tenths) | Wrapped into -1800 to 1799 | First count | Count about 125 ms after the command | Drive |
  |---|---|---|---|---|---|
  | M3 | 1761, 1772, 1777, 1791 | 1761 to 1791 | -1023 to -1029 | -721 to -813 | count rising (clockwise), the long way |
  | M3 | 1802, 1811 | -1798, -1789 | -1027, -1025 | -808, -802 | count rising, the short way |
  | M3 | 1822, 1827, 1838 | -1778 to -1762 | -1624 (3 of 3) | -915 to -929 | count rising, the short way |
  | M4 | -1761 | -1761 | -1624 | -948 | count rising, the short way |
  | M4 | -1772, -1777, -1788, -1797 | -1772 to -1797 | -1021 to -1023 | -745 to -884 | count rising, the short way |
  | M4 | -1811, -1822, -1833 | 1789, 1778, 1767 | -1022, -1022, -1026 | -789, -755, -801 | count rising (clockwise), the long way |
  | M4 | -1841 | 1759 | +1570 | +792 | count falling, the short way |

  Two findings. (1) **The split is not at 180 degrees.** Every pose from a wrapped +176.1 degrees up and every pose from -180 degrees on jumped to the
  minus side, and the shaft then drove home with the count rising (clockwise); from +176 to +180 degrees that is the long way, up to about 184
  degrees. Only +175.9 degrees (M4) jumped to the plus side. M19 refines this: M3 took the minus side already from +175.9, while M4 took the plus side
  at +175.9, +176.1 and +177.7 and the minus side at +176.7 and +177.8, so the split lies a few degrees below +180, differs per motor and is not
  sharp. (2) **Near half a turn the first count is not the pose.** It took one of three values, -102.1 to -102.9 degrees (13 trials), -162.4 (4) or
  +157.0 (1), nearly the same whatever the pose. M19 shows why: the jump is capped near +157 and -162 degrees, and on the minus side a first phase
  near -102 can come before the cap (bench log, M19).

- **M18, a read right after the zero command** (fix plan 5.7: how precisely `go_home` can keep the student zero). From home a count of 600, -600,
  1500, -1500, 7800 or -8100 tenths (always M3, M4, M3, M4, M3, M4); the zero command; one read request 8, 4, 2 or 1 ms later without the guard,
  fetched 4 ms after the request (24 trials, longest delay first). Can kill the reads; alive check after every trial. **Run 8: the reads stayed alive
  in 24 of 24.**


  | Count before (tenths) | Motor | Expected jump (wrapped) | Read 8, 4, 2 and 1 ms after the command |
  |---|---|---|---|
  | about 600 | M3 | 597 to 602 | 581, 588, 589, 590 |
  | -600 | M4 | -600 | -580, -613, -585, -587 |
  | about 1500 | M3 | 1500 to 1502 | 1437, 1436, 1436, 1435 |
  | about -1500 | M4 | -1500 to -1502 | -1445, -1477, -1477, -1445 |
  | about 7800 | M3 | 600 to 602 | 584, 584, 584, 584 |
  | -8100 | M4 | -900 | -867, -868, -899, -900 |

  The read does not change from 1 to 8 ms (M3 from 150 degrees: 143.7, 143.6, 143.6, 143.5): the shaft has not moved yet (M19: it rests for about 40
  ms). The difference to the wrapped count, 0 to 6.7 degrees (median 1.6 to 3.3 per delay), mostly towards home and on M4 in two values about 3.2
  degrees apart, is therefore an error of the jump itself, not motion and not a shift of home: in M12 the jump fell 11 degrees short of the count
  (about 124 instead of 135 degrees) while the pointer returned onto the home mark by eye, and M19 shows the jump capped near +157 and -162 degrees.
  So J, the first read after the command, tells the shaft's distance from home only to within a few degrees (11 seen), and not at all beyond the cap;
  the count before the command, wrapped, is the better value whenever it already counts from home. M11's "0.7 to 5 degrees short" was this error too.
  The whole turns were dropped again (7800 and -8100).

- **M19, the zero command near half a turn, read densely** (H9). From home one relative move of 170 (control), 176, 178, 180, 182 or 184 degrees,
  count rising or falling, on M3 and on M4 (24 trials); the zero command; a read 2 ms later without the guard, then reads back to back for 200 ms
  (fetch 4 ms after each request, about 7 ms apart); when the shaft rests, a second zero command and one read 2 ms after it, then the count every 100
  ms. Alive check after every trial. **Run 9: the reads stayed alive in 24 of 24.** Every trace has the same three parts:

  | Part | Run 9 |
  |---|---|
  | Rest | The count does not move for the first 40 to 55 ms after the command: the shaft waits before it drives |
  | Value during the rest | Capped: +157.0 to +157.2 degrees on the plus side (6 trials, also from +170), -162.4 on the minus side (17 trials, also M4 from -170), -160.9 once (M3 from -170). Never the pose: 7 to 13 degrees short from 170, 14 to 22 short from 176 to 184 |
  | Early phase on the minus side | In 12 of the 18 minus-side trials, all from 176 degrees or more, the first 17 to 40 ms read about -102 degrees (-102.0 to -102.9, single values from -106.6 to -126.3), then the cap -162.4 |
  | Drive | Then the count runs smoothly to 0, with the count rising on the minus side and falling on the plus side |
  | Second zero command at rest | -0.1 to +0.4 degrees after 2 ms, 24 of 24, and the shaft stays: the drive ended where the motor's own angle says home |

  Sides: M3 took the minus side from +175.9 degrees up (the long way), and the plus side from +170.2; M4 the plus side at +175.9, +176.1 and +177.7,
  the minus side from -176.1 and at the wrapped -180 and -177.8. Reading: H9 (a) holds: only the first values are wrong, the count is right once the
  shaft drives, and the shaft reaches home. The first read after the command is not the pose beyond about 155 degrees from home, and near half a turn
  it can be 80 degrees off.

- **M20, a move right after the drive home** (H10). From +150 or -150 degrees, on M3 and M4, the zero command, then the count about every 7 ms until
  it is within 3 degrees of 0 (where the library's `go_home` stops waiting), then a pause of 0, 50, 100, 200, 400 or 800 ms and a 90 degree relative
  move at 30 percent; the count 1.2 s later. Acted: the count rose by 60 degrees or more. 24 trials. **Run 9:** the count came within 3 degrees of 0
  after 267 to 290 ms. A move 0, 50, 100 or 200 ms later was **lost** (16 of 16: the count went on to 0 and stayed); 400 or 800 ms later it **acted**
  (8 of 8). So the motor ignores moves for 200 to 400 ms after it arrives, that is until between about 0.5 and 0.7 s after the command (from 150
  degrees). The vendor's 1 s wait after the zero command covers that.

## 4. Hypotheses

Every hypothesis the bench tested is settled; what remains open is explanation only.

| ID | Hypothesis | Outcome |
|---|---|---|
| H1 (open, explanation only) | The kill is a corrupted per-motor state when a request for p arrives while the controller still handles a command for p (hardware note, hypothesis 1) | Fits C1, C4, M8's same-motor kill and M7/M14: a command that lands inside a pending read of p keeps the controller busy far longer (kills up to 2.62 ms) than a plain command (0.5 ms survived). Not needed for the design |
| H2 (holds) | The reply is produced about 2 ms after a request into one latch; a later command clears it | M0 (ready at 2 to 3 ms), M1 (one buffer, last request wins), M2 (lost from 500 us) |
| H3 (refuted, run 3) | M7's kill needs the unfetched reply | With the lost reply fetched first, 1.86 ms killed as well; the pause decides (H3b), see M7 and M14 |
| H4 (holds, not tested further) | Two absolute moves of the same motor closer than about 2 ms kill; the vendor's 4 ms after `0x5D` guards against this | M8: 1 ms killed, 2 ms passed every frame kind (2 trials per cell). The library holds every frame about 4 ms after `0x5D`, so the untested 1 ms cells do not matter |
| H5 (confirmed by eye, run 4) | `0x1D` drives the shaft the short way to a fixed home of each motor, not to the power-on pose | M11 (6 of 6 motor-lives moved, 4 of 4 predictions held), M12 (pointer back on the mark every round; swapped motors keep their own homes), M13 (turns dropped) |
| H6 (not needed) | The reply's loss at 500 us depends on the motor turning or the fetch delay | M2 (turning, fetch at 6 ms) against C8 (at rest, fetch at 4 ms); untested, because the design discards any reply whose window saw a frame |
| H7 (not planned) | The hold after `0x5D` (`_LONG_PAUSE_MS = 5` in `lib/planetx/motor.py`, used by `go_to`) can shrink to about 2 ms | M8: 2 ms passed, 2 trials per frame kind; a stop or read of the same motor at 1 to 2 ms untested. Would save about 2 ms per `go_to`; deciding it needs 50 or more trials per frame kind at 2 and 3 ms |
| H8 (not adopted, runs 5 and 6) | The pause after a command that hit a pending read of the same motor can be about 3 ms instead of about 4 ms | M14: 3 ms passed 114 of 114, but 2.62 ms killed once; `+ 5` would sit 0.3 ms above that kill, `+ 6` sits 1.3 ms above it, for at most 1 ms of latency |
| H9 (holds, run 9) | Near half a turn the first counts after the zero command are wrong and the count is right a few ms later, so the shaft still drives home from its pose (reading a), rather than the counts being right and the shaft ending away from home (reading b) | M19: the shaft rests about 40 ms with a capped value (+157 or -162 degrees, on the minus side often after a phase near -102), then the count runs to 0; a second zero command at rest finds the shaft at home in 24 of 24. Consequence: `go_home` cannot take J from the first read beyond about 155 degrees |
| H10 (holds, run 9) | A command sent as soon as the count is within 3 degrees of 0 after the zero command (where `go_home` stops waiting) is lost like one sent during the drive | M20: lost 0 to 200 ms after arrival (16 of 16), acted from 400 ms (8 of 8); arrival 267 to 290 ms after the command. `go_home` holds later commands until 1 s after the command |

## 5. Open questions and next runs

1. Runs 1 to 6 answered every question of the read design, and runs 7 to 9 every question about the motor commands that the library depends on; no
   further run of this bench is planned. The library is refactored (commit `63b283f`); its board runs, and the probe `code_stage4f.py` on the speed limit and the end of a turn, are in
   the experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`.
2. **Board tests needed before the motor library counts as ready** (Alex, 2026-12-20: several motors controlled at once by concurrent tasks is a
   planned student use), archived in `Notes/archive/motor-zero-read-open-items.md`, section 2. All answered: moves during the drive home and up to 200 ms after
   it are lost, and a start parks the shaft just past home until a stop (M15, M20); a stop halts a relative move in every unit (M16, PASS); the split
   of the jump lies a few degrees below +180, per motor and not sharp, and the first counts after the command are not the pose beyond about 155
   degrees (M17, M19).
3. Optional, by eye, only if an exact description of the jump's error is wanted: a pointer on M3 and a printed dial; from home a turn of +170 degrees
   by the count, a reading of the dial (is the count the true angle?), then the zero command (does the pointer return onto the home mark?). M12
   already saw the pointer return while the jump was 11 degrees short; this would confirm it at 170 degrees. Not needed for the library.
4. Not planned (diminishing returns): closing the gap between the 2.62 ms kill and the 3.05 ms passes (each kill costs a power cycle, the gain is
   below 1 ms of latency); M8's remaining 1 ms and 0 ms cells; H6; H7; the cause of the jump's error and of the early phase near -102 degrees; the
   exact end of the ignored time after the drive home (between 200 and 400 ms after arrival).
5. Candidates from the comparison with the vendor drivers (hardware note C20), none needed for the library ((a) and (d) are answered by the probe
   `code_stage4f.py`, hardware note C23: a limit does not change a running move, and an absolute move ignores the limit): (a) only if `code_stage4c.py` shows
   both motors at one speed, whether a speed limit sent for one motor changes the other one while it moves (no risk); (b) M20 from +180 and -180
   degrees, moves 400 to 700 ms after arrival, for the margin of the 1 s hold at the worst start pose (no risk); (c) only if `code_stage4e.py`
   shows trouble, two commands of the same motor with no pause (start then start, relative move then start, stop then relative move), about 50
   pairs each (can kill the reads); (d) the power-on speed limit, from an absolute move as the first command of a Nezha life (no risk).
