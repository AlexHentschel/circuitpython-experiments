# Experiment log: speed limit, turn end and the library re-runs (`code_stage4f.py`, then `code_stage4c.py` / `code_stage4e.py`)

Run-by-run record of the board work that follows the first library run (hardware note `Notes/hardware/EF05071_smart-brick-motor.md`, series S5,
conclusions C21 and C22). A reader with no chat history starts at "Status and how to resume".

## Status and how to resume

| Item | State |
|---|---|
| Last updated | 2026-12-20 |
| Goal | Settle the three questions of the first library run with board probes (P1 to P4 of `Notes/motor-zero-read-open-items.md`, section 2), fix the library (`turn`'s speed limit order, the end-of-turn rule), re-run `code_stage4c.py` E0 to E9 and `code_stage4e.py` |
| Who runs the board | The AI, by Alex's grant of 2026-12-20: at most 10 deployments to the BPI-Bit-S2 (ledger below). The AI writes files to the board with `scripts/sync_files_to_board.py --manifest <a temporary manifest>` (never by editing `.vscode/cpfiles.txt`) and reads the serial console with `scripts/read_serial_log.py` (read-only) |
| Zero-read state | If a run reports dead reads (every angle 0), stop and ask Alex to switch the Nezha off and on; go on only after he confirms |
| State | Done for now (2026-12-20 18:55): 4 of 10 deployments used. Probes P1 to P4 answered (run 1); fixes A and B built and passed on the board (runs 2 to 4: `code_stage4c.py` E3, E8, E9 twice each, two stress runs). Every result is `evidence-supported` on one Nezha (V 1.0.2) |
| Next step | Next test set (board disconnected since 2026-12-20): `code_stage4g.py` (section 6, item 3; run C needs Alex to power-cycle the Nezha); `code_stage4c.py` E7 and E8 for `go_to` as a relative move (item 1); the moving-start check (item 6). Alex: the remedy of item 6; the skip of item 5 after `code_stage4g.py`; the bench tests of section 5; a repeat of runs 2 and 3 on the V 1.0.3 Nezha (section 5, V4). The board is left with `code_stage4e.py` as `/code.py` and an extra `/code_stage4c.py` from deployment 2. The repository's `lib/planetx/motor.py` differs from the deployed blob `94b40f7`: `go_to` as a relative move, polls of 29 ms with a 50 ms end phase, frame docs; `code_stage4c.py` only by the E5 verdict text |

## 1. Rules of this work

- **Deployments.** One deployment = one write batch to the CIRCUITPY drive (each write reloads the board). At most 10; each is logged in section 2
  before the next one.
- **Board under test.** BPI-Bit-S2, CircuitPython 10.3.0, UID `0740D10F1BE9`; Nezha V2 with firmware V 1.0.2 (a different board from the V 1.0.3
  Nezha of series S3 and S4); smart motors on M3 and M4, no load. Library on the board identical to the repository at commit `db25d11` (checked
  file by file before deployment 1).
- **Frames.** Probe scripts keep the library's pauses: no read request less than 6 ms after a command, no frame at all less than 5 ms after an
  absolute move, nothing between a read request and its fetch. None of the probes is meant to reach the zero-read state.
- **Wear of the motors** (Alex, 2026-12-20; rolling-element and gear contacts wear most under many small repeated oscillations, because the grease is
  not spread again, a wear type called false brinelling): vary amounts, speeds and directions; no single motion repeated more than a few tens of
  times; before each block of trials a "spread" move of one turn plus 30 to 330 degrees, so that rest poses and gear contacts change; heavy blocks
  alternate between the motors (blocks of trials per motor, not trial-by-trial alternation, so that a state that builds up on one motor shows).
- **Tests that need Alex's eyes** are not run by the AI; they are listed in section 5.

## 2. Deployment ledger

| # | Date, time | Files written | Purpose | Result |
|---|---|---|---|---|
| 1 | 2026-12-20 18:21 | `code_stage4f.py` -> `/code.py` (git blob `a2368ea`, uncommitted, on library commit `db25d11`) | probes P4, P3, P1, P2, first version | run 1: all four probes ran, 142 s, reads alive; raw log `Notes/hardware/logs/2026-12-20_18-21_code_stage4f_run1.txt` |
| 2 | 2026-12-20 (after run 1) | `lib/planetx/motor.py` (blob `94b40f7`: fix A, fix B with the adaptive poll), `code_stage4c.py` -> `/code_stage4c.py` (blob `d3b8e5e`, with `AUTORUN`), `code_stage4c_autorun.py` -> `/code.py` (blob `d7ec6cd`) | `code_stage4c.py` E0 to E9, then E3, E8, E9 again, without buttons, on the fixed library | the copy (18:37) did not start the program: the board sat in its REPL since a host program had typed into the console after run 1 (CircuitPython does not auto-reload from the REPL); a 10 min capture saw nothing. Started at 18:48 with one Ctrl-D (soft reboot, one byte on the serial port, no file written; not counted as a deployment). Run 2: 13 experiments in 2.5 min, every one PASS except E6 INFO and E7 CHECK (both expected); raw log `Notes/hardware/logs/2026-12-20_18-48_code_stage4c_run2.txt` |
| 3 | 2026-12-20 18:52 | `code_stage4e.py` -> `/code.py` (blob `9b211fc`; library as deployment 2) | the stress script: two motors, a poller each, random stops, 60 turns per motor | run 3: `RESULT STRESS PASS` in 28 s; raw log `Notes/hardware/logs/2026-12-20_18-52_code_stage4e_run1.txt` |
| 4 | 2026-12-20 18:54 | `code_stage4e.py` -> `/code.py` (blob `384f353`: speeds 20, 40, 70 and 100 percent, was up to 70) | a second stress run, with another random sequence and full speed | run 4: `RESULT STRESS PASS` in 28 s; raw log `Notes/hardware/logs/2026-12-20_18-54_code_stage4e_run2.txt` |

## 3. Method

**Script.** `code_stage4f.py` (Stage 4f): raw frames through the bus of `Nezha2.I2C`, no buttons, runs once after the board starts, then ends.
Its docstring lists the probes and the output format. Host check before every deployment: `tests/test_code_stage4f.py` runs the whole probe
on the controller model of `tests/test_planetx_zero_read_gate.py` (virtual clock; the model's speed replies are 0 and its absolute move arrives at
once, so only "runs to the end and keeps the pauses" is checked), and `mpy-cross` 10.3.0 compiles it.

**Deployment and capture.** A temporary manifest with the one line `code_stage4f.py -> /code.py`, then
`scripts/sync_files_to_board.py --manifest <it>` (prints the board identity, writes only the named file); the serial console is captured from
before the write with `scripts/read_serial_log.py --duration <s>` (read-only). If the board sits in its REPL (`>>>`), a file write does not start the
program: then one Ctrl-D (byte `0x04`) on the serial port soft-reboots it; a small capture script that sends that byte and then only reads
was used for it (not in the repository: `serial.Serial(port, 115200).write(b"\x04")`, then read lines). The raw capture goes to `Notes/hardware/logs/` with a header.

**Probes** (the questions of `Notes/motor-zero-read-open-items.md`, section 2):

| Probe | Question | Trials | Measure |
|---|---|---|---|
| P4 | The signals around a turn: start-up delay, end error, readings behind the start, the speed reply (`0x47`) at the end, equal neighbour counts at low speed | per motor: 1 s at rest, then 9 turns (360, 90, 720, 20, 45, 270 degrees at 2 to 100 percent, both directions); three of them are followed at once, as soon as the count is within 3 degrees of the target, by the reverse turn (what the library does) | counts and speed replies read alternately, back to back (about 7 ms per read) |
| P3 | Does an absolute move `0x5D` follow the speed limit? | per motor: limits 20, 50, 100 percent, each an absolute move (path byte 2 or 3, about 300 degrees) and a relative move of the same size | speed over the middle half of the travel |
| P1 | When does a relative move take the limit? (and an absolute move, only if P3 says it follows the limit) | limit 30, a move, then a limit 90 sent 0, 1, 2, 4, 8, 16, 50 or 200 ms after the move frame; controls: no second limit, limit 90 before the move; 2 rounds per motor, order shuffled | speed 450 to 950 ms after the move frame (relative; the move is then stopped), classed low (30 percent) or high (90 percent) |
| P2 | Does a limit frame addressed to port 3 or 4 belong to that motor? | 5 variants (port 0 then port 3; port 0 then port 4; ports 3 and 4 with two moves, both ways; port 3 then port 0), twice | as P1 |

Every block of trials on a motor starts with a spread move (section 1); `alive` checks both motors after each block.

## 4. Runs and results

### Run 1 (deployment 1, 2026-12-20 18:21, `code_stage4f.py` blob `a2368ea`)

Nezha V 1.0.2, not power-cycled since the `code_stage4c.py` run of 17:37 (counts M3 -9661, M4 185109 at the start); the BPI-Bit-S2 reloaded by the
copy. All four probes ran to the end (142 s); `alive` passed after every block; no zero reply. 12 spread moves, 18 P4 turns, 12 P3 moves, 40 P1
trials, 10 P2 trials. After the script ended, a host program typed a line into the board's REPL (a `source .../activate` command, answered with a
`SyntaxError`); it came from outside this work (the capture script never writes) and did not touch the run.

**P3, absolute moves ignore the speed limit** (12 moves, both motors, about 300 degrees each). Speed over the middle half of the travel:

| Limit | Absolute move `0x5D` | Relative move `0x70` |
|---|---|---|
| 20 percent | 1017, 1048 deg/s (within 3 degrees after 370 to 385 ms) | 191, 191 deg/s (1562 to 1657 ms) |
| 50 percent | 1013, 1034 deg/s | 530, 535 deg/s |
| 100 percent | 1017, 1049 deg/s | 1030, 1063 deg/s |

An absolute move runs at the motor's top speed, about 1030 degrees per second, whatever the limit; a relative move follows it (about 9.6 to 10.6
degrees per second per percent). This explains `code_stage4c.py` E7 (two `go_to`s at 30 and 80 percent took 258 and 276 ms) and S4-M10 (351 degrees
in about 400 ms at 60 percent). Because of this result the script skipped the absolute-move parts of P1 and P2.

**P1, a relative move takes the limit when its frame arrives** (40 trials, 2 rounds per motor, order shuffled). A limit 90 sent 0, 1, 2, 4, 8, 16, 50
or 200 ms after a move started under limit 30 never changed it: 32 of 32 ran at 275 to 278 deg/s (30 percent); controls: no second limit 4 of 4 at
276 to 278, limit 90 before the move 4 of 4 at 875 to 880. "0 ms" means the second limit frame started right after the move frame ended (about 1.1
ms of wire time per frame).

**P2, a limit frame addressed to a motor is not private** (5 variants, twice). Every variant matched "one setting for the whole controller, the
last frame wins": limit 90 to port 0 then 30 to port 3, move M4: 277 (low); 30 to port 0 then 90 to port 4, move M3: 885 (high); 30 to port 3 and 90 to
port 4, moves of both: 881 to 889 (both high); 90 to port 3 and 30 to port 4: 277 to 278 (both low); 30 to port 3 then 90 to port 0, move M3: 886 to 892
(high). So the library cannot give motors private limits; it must send the limit right before the move, with nothing in between.

**P4, the signals around a turn** (18 turns, 9 per motor; counts and speed replies alternately, about every 14 ms each):

- At rest (1 s per motor): the count did not change at all (0 tenths), every speed reply 0.
- Start: the count moved from the first read (6 ms after the move frame) or from 19 to 47 ms; the speed reply was nonzero from 13 to 40 ms.
- **Readings behind the start: 7 of 18 turns**, by 3 to 11 tenths, at the first reads (6 to 33 ms): the shaft still settling from the turn before
  (the largest, 11 tenths, right after a 270 degree turn at 90 percent that was followed at once by the reverse turn, as the library does) and noise
  of about 3 tenths while a slow turn starts. With the library's sum of steps modulo one turn, each of these readings adds 359.4 to 359.7 degrees
  and ends the wait at once: the cause of `code_stage4c.py` E8 and E9 (hardware note C22).
- **End error of the turns that ran to rest: -3 to +6 tenths** (12 turns, all within 0.6 degrees); overshoot at most 6 tenths. The count is final
  20 to 50 ms after it first comes within 3 degrees of the target.
- **The speed reply lags**: it fell to 0 only 190 to 330 ms after the count was within 3 degrees, and kept decaying while the count no longer
  changed (for example: count still from 680 ms, speed reply 600 at 550 ms, 0 at 847 ms). It is not a good "arrived" signal.
- **Equal neighbour counts while moving** (reads about 14 ms apart): at 2 percent 20 of 62 and 23 of 63, at 5 percent 1 of 60 and 0 of 61, from 30
  percent 0. The count also jitters by about 3 tenths during a slow turn (a reading 3 tenths below the one before). "Two equal reads" cannot tell
  rest from a speed below about 5 percent.

Consequences (proposals in `Notes/motor-zero-read-open-items.md`, section 2): fix A (send the limit right before the move) is enough for
relative moves; fix B uses the raw count (end error 0.6 degrees, well inside the 3 degree margin), not the speed reply and not "two equal reads";
`go_to`'s speed argument has no effect on the board (absolute moves ignore the limit), which is a question for Alex (section 6).

### Run 2 (deployment 2, 2026-12-20 18:48, `code_stage4c.py` through `code_stage4c_autorun.py`, library with fixes A and B)

Same Nezha (V 1.0.2, not power-cycled since 17:37), same motors. Experiments E0 to E9, then E3, E8 and E9 again (the three that failed in the first
library run, hardware note series S5). Reads alive throughout; no read error.

| Experiment | Run 2 | First library run (S5) |
|---|---|---|
| E0 rest, small turns | PASS | PASS |
| E1 `start` speeds | PASS, 11.28 deg/s per percent | PASS, 11.34 |
| E2 two `start`s at different speeds | PASS | PASS |
| E3 two `turn`s at 30 and 80 percent with `gather` | **PASS twice**: +276.4 to +277.0 and +756.0 to +764.9 deg/s, the slow one unchanged after the fast one ended | FAIL twice (both at the last limit) |
| E4 later `turn` does not change a running one | PASS (274.5 kept, other 860.4) | PASS |
| E5 limit frame with a motor number | PASS (accepted; the bench's verdict text calls it "private", which P2 refutes: the running move keeps its limit, a later move of any motor takes the last limit) | PASS |
| E6 port 0 for start and stop | INFO: 1 of 2 motors, as before | INFO |
| E7 stop one motor, `go_to` on both | CHECK: `go_to` at 30 and 80 percent took 226 and 244 ms; expected, absolute moves ignore the limit (P3); the stop and the tokens were independent | CHECK |
| E8 one motor | **PASS twice**: `turn(1, TURNS)` +360 degrees both times; `go_to` path bytes; `turn` in SECONDS 2.02 s (+468, +470 degrees at 30 percent); `go_home` 1.01 to 1.02 s, count 0, `angle()` = `home_position()` (219, then 359) | FAIL twice (one turn travelled 116 and 174 degrees) |
| E9 independent turn sequences | **PASS twice**: M3 -359 and -358 (expected -360), M4 +1356 and +1353 (expected +1350); no turn ended early (shortest: 45 degrees at 100 percent in 91 to 155 ms) | FAIL twice |

So fix A (limit and move back to back) and fix B (the raw count) work on the board in the experiments that failed. A side observation, not a
defect: `turn` in SECONDS at 30 percent covers 468 to 561 degrees in 2 s (this run and S5), less than a 30 percent `turn` in degrees covers in 2 s
(about 550 after start-up), so the seconds mode may run a little slower; not needed by the library.

### Run 3 (deployment 3, 2026-12-20 18:52, `code_stage4e.py`, library with fixes A and B)

Same Nezha and motors. `RESULT STRESS PASS: no wrong value, no stalled turn, no read error`: reads 1061 (motor 1, poll 7 ms) and 583 (motor 2,
poll 23 ms), turns that ended on their own 20 and 13, turns cut short by a stop 40 and 47 (of 60 each), 312 stops in 28 s, 221 reads disturbed and
made again (`retries`), 0 read errors. Motor 2 stood at count 386861 (107 turns) during the run, so a 0 from it would have shown the zero-read
state: none. This is the first board run of the asynchronous reads under contention (two pollers, two drivers, a stopper).

### Run 4 (deployment 4, 2026-12-20 18:54, `code_stage4e.py` with speeds up to 100 percent)

`RESULT STRESS PASS`: reads 1050 and 576, turns that ended on their own 18 and 19, cut short 42 and 41, 302 stops in 28 s, 215 retries, 0 read
errors; motor 2 at count 423333. The stress script had kept to 70 percent because the old end-of-turn rule could lose a turn when a poll cycle grew
longer than one turn's time; the raw-count rule has no such limit (host test with polls 700 ms apart), so 100 percent is now in the mix.

## 5. Tests that need Alex's visual inspection or hands (not run)

The AI measures only what the controller reports (counts and speed replies). These questions need a person at the bench:

| # | Question | How | Why it matters |
|---|---|---|---|
| V1 | Is the count the true shaft angle? (the jump after the zero command was up to 22 degrees short near half a turn; M12 by eye favoured the count) | A pointer on M3 and a printed dial; a relative move of +170 degrees by the count, read the dial; then the zero command: does the pointer return onto the home mark? (bench log section 5, item 3) | Only for an exact description of the jump's error; not needed by the library |
| V2 | Does the pointer come back to the same mark after a relative move of exactly one or two turns, out and back? | Pointer and a mark; `turn(1, TURNS)` and `turn(2, TURNS)` clockwise, then the same counterclockwise, at 30 and 100 percent | Checks that the count's end error (P4) is the shaft's error too |
| V3 | What does a `turn` do when the shaft is held or braked? | Hold the shaft lightly with a finger during a slow `turn` (20 percent) and let go | Decides how the end-of-turn rule behaves with load (the library has no timeout, by decision) |
| V4 | Do the fixed library and the stress script pass on the other Nezha (V 1.0.3, the board of the zero-read experiments)? | Swap the Nezha, switch it off and on; then runs 2 and 3 again (`code_stage4c_autorun.py` with `code_stage4c.py`, then `code_stage4e.py`); the AI can run them once the board is in place | All runs of this log used the V 1.0.2 board |
| V5 | What is the target speed setting after power-on, and does it survive a power cycle? | `code_stage4g.py` runs A and B by the AI; for run C Alex switches the Nezha off for about 10 s and on again (section 6, item 3) | Only for a complete description of `0x77`; the library sends it before every relative move |


## 6. Open questions


1. **`go_to` is a relative move now** (decided by Alex, 2026-12-21; host-tested, not yet on the board). An absolute move has no speed (P3), so
   `go_to` reads the count, computes the distance to the angle (the short way, or the forced direction) and sends a relative move at its speed,
   default 100 percent. Agreed with Alex: no angle kept in the object (a read costs about 10 ms; a kept angle goes stale without notice: a
   hand-turned shaft, a stall, a stopped or cancelled move, `go_home`, `start`, a controller power cycle; and a stale start can make the wait hang,
   since the motor ends at the true start plus the distance); one path for every speed (a relative move at 100 percent is as fast as the absolute
   move, and it needs no 4 ms hold). Board check: `code_stage4c.py` E7 (two `go_to`s at 30 and 80 percent) and E8.
2. **A host program typed into the board's REPL** after run 1 (a `source .../activate` line, 18:24:28), which left the board in the REPL so that
   the next copy did not start the program. Nothing of this work writes to the console except the one Ctrl-D of run 2. If a serial terminal of an
   editor is attached to the board, its shell start-up may be the source. Watch for it in later runs.
3. **Properties of the target speed setting not tested**: its value after power-on, whether it survives a power cycle of the controller, and
   whether `start` `0x60` (which carries its own speed) or `go_home` changes it. The library does not depend on them: `turn` sends the setting right
   before every relative move. **Planned for the next test set** (Alex, 2026-12-20; board disconnected): `code_stage4g.py`, host-checked by
   `tests/test_code_stage4g.py`, not yet run on the board. P5 measures the setting the controller holds at start (relative moves with no `0x77`
   before them) and leaves it at 37 percent; P6 measures whether `start`, a stop, `go_home` or an absolute move changes it. One deployment
   (`code_stage4g.py` as `/code.py`, `code_stage4f.py` as `/code_stage4f.py`), three runs: A after the copy (informative), B after Ctrl-D with
   the Nezha on (must read 37: checks the method), C after Alex switches the Nezha off for about 10 s and on (37 = the setting survives a power
   cycle; any other value is the power-on value). Run C needs Alex's hands. After the measurement, the `0x70` entry of the frame list in
   `lib/planetx/motor.py` gets a sentence on the value after power-on (Alex, 2026-12-21).
4. **Poll interval** (Alex, 2026-12-21): `_poll_ms` = 29 ms while the end is far; back to back once the estimated time to the end is below
   `_NEAR_MS` = 50 ms, a constant of its own. 29 is prime and apart from the button poll (17 ms) and the strip and display waits (47 ms); the real
   period is 29 ms plus one read (about 7 ms, more when another motor's read goes first), so it jitters anyway.
5. **Skip the target speed frame when it has not changed** (Alex's outlook, 2026-12-21; direction agreed, details to discuss; not built). Students
   mostly keep one speed, or a few speeds over short runs of commands. A `0x77` frame blocks the CPU for about 1.1 ms (I2C writes are synchronous
   on CircuitPython), which matters even though the start read of a move takes about 10 ms (that read is mostly asynchronous waiting).
   - Remembered value "unknown" (`None`) after every start of the program: the first move always sends. A soft reboot of the board (after a file
     copy) is then safe without knowing the power-on value. A program has to cope with motors in any pose and state at its start anyway; Alex
     leaves that to the student.
   - A power cycle of the Nezha while the board keeps running is not worked around (Alex): it resets the motors' counts inside the hardware, so
     the system is not usable afterwards anyway, and a wrong speed is less harmful than a wrong pose. So the outcome of `code_stage4g.py` run C
     does not decide the skip.
   - Rules (AI): (a) one remembered value per controller, in `_MotorController`, not per motor: the setting is one for the controller, so with
     a value per motor, M3 would skip its unchanged 30 percent after M4 had sent 80, and run at 80 (the per-motor field `_limit` moves there);
     (b) forget it (`None`) when a write fails: `command` raises `OSError`, and part of the frame may or may not have reached the controller;
     (c) forget it after every frame that changes the setting: until `code_stage4g.py` P6 says which ones, after `start` `0x60` and `go_home`
     `0x1D` (and after a stop, if P6 shows that a stop changes it); (d) the check and the move go out with no `await` between them, as now;
     (e) code that writes raw frames to the bus past the library (the probes) is outside the rule; the docstring says so.
6. **A move sent while the shaft still moves** (found by the AI in the timing, 2026-12-21; untested on the board). `turn` and `go_to` read the
   start count, then send the target speed and the move: the move frame arrives about 4 to 6 ms after the count was taken. If the shaft is still
   moving then (right after a `stop`, which coasts 7 to 11 degrees at 30 percent and 23 to 41 at 100 percent; or replacing a running move), it
   moves on by up to about 6 degrees at top speed in that time. The move ends at the true start plus the amount, the wait waits for the read start
   plus the amount, and when the two differ by more than 3 degrees the wait never ends (no timeout, by decision). Board check: `turn(90)` right
   after a `stop` at 100 percent, and a `turn` sent 300 ms into a long `turn` at 100 percent.
   **Remedy, designed with Alex (2026-12-21; not built):** settle before the start read.
   - Each motor keeps the token of its last motion command (`start`, `turn`, `go_to`, `go_home`), not of a stop: `stop` blocks, needs no token
     of its own, and only expires the motion token. "The shaft may still move" = that motion token is not completed: still running, cut short
     by a stop (coasting), or replaced. At program start the motion token is a fresh, uncompleted one, so the first move settles once (a soft
     reboot of the board does not stop a motor that the old program left running).
   - `turn` (degrees, turns) and `go_to`, after taking the motor: if the shaft may still move, send a stop (so that the old move does not go on,
     also if this command is taken over during its settle), then read the count every `_poll_ms` until two reads in a row differ by 2 tenths or
     less (slower than about 5 degrees per second). The last read is the start count, so no extra start read. After every read: if this
     command's own token has expired, a newer command took the motor, and this one returns expired (it was superseded; it does not cancel the
     newer one). A shaft that never settles (turned by hand) ends the settle after about 1 s, and the move goes on from the last read.
   - Cost: none in the usual chain of awaited moves (each completes). After an interrupted move: the stop, the coast (up to a few hundred ms)
     and at least two reads. An interrupting move then starts after the coast, not at once.
   - At 2 percent neighbouring counts are often equal (C23), so a slow creep can look settled; the error is then a few tenths, harmless.
   - With the settle, `go_to` with the shaft already within half a degree of the angle sends nothing at all and completes (the stop it sends now
     covers a `start` that is still running, which the settle then handles).
   - `turn` in SECONDS has no start read and needs no settle. `go_home` waits for the count 0 itself and needs none.
   - Related, not covered: `set_zero()` sends a stop and reads at once (a blocking read); during a coast the new zero is off by the rest of the
     coast. A blocking settle would block the CPU up to a few hundred ms; the AI recommends documenting "call `set_zero()` with the shaft at rest".
   - Board check after the build: the two cases above, as `code_stage4c.py` E10, each bounded by a time limit.
