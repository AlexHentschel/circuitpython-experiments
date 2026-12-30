# Experiment log: speed limit, turn end and the library re-runs (`code_stage4f.py`, then `code_stage4c.py` / `code_stage4e.py`)

Run-by-run record of the board work that follows the first library run (hardware note `Notes/hardware/EF05071_smart-brick-motor.md`, series S5,
conclusions C21 and C22). A reader with no chat history starts at "Status and how to resume".

## Status and how to resume

| Item | State | Refactored library checked on the board (2026-12-28 16:39, runs 29 to 33, V 1.0.2): `code_stage4c.py` all PASS, the stress script PASS with 0 stray zeros, the small-move bench PASS, and E14 (the command paths of the refactoring: start during `go_home`, `start(0)`, `turn(0)`, timed turn, `go_to` next to its target) PASS; 33 of 38 deployments used. Earlier (2026-12-28 15:10): 28 of 30 deployments used. T11 item 2 (moves of 1 to 3 degrees) is checked on both Nezha firmware versions (runs 26 to 28, hardware note C30): 2 and 3 degrees always turned the shaft, 1 degree did not in 9 of 96 trials, and the speed reply carries no sign. Earlier: V4 done (runs 22 to 25, hardware note C29): on the Nezha with firmware V 1.0.3 the library checks and the stress script pass (0 stray zeros); no start failed at 4 to 8 percent, but some did at 1 to 3 percent. The hands-on checks are done (runs 19 to 21, hardware note C28): a switched-off Nezha raises `RuntimeError` (no pull-ups) when the first motor is created; the count is the true shaft angle and the jump after the zero command is short (by about 9 degrees already at 120 degrees from home); `go_home` stops within about 4 degrees of the home marks; V2 back to the mark PASS; a braked turn completes. Earlier: the lowest speed of 8 percent is built and checked (runs 17 and 18); run 16 (Alex, by hand) answered which low speeds `start` and `turn` turn the shaft at (section 6, item 11); run 14 checked the start check (empty ports raise `MotorError`); run 13 (E11, low speeds) is the data for the stillness rule (section 6, item 10). The library of 2026-12-21 with one read cool-down of 6 ticks (D-ZR32) passed `code_stage4c.py` (26 experiments, run 10) and the stress script (run 11, 0 stray zeros). Runs 5 and 8 found the zero-read state with the short cool-down of D-ZR31 (fixed; hardware note C24). The probes P5 to P7 and the `try` benchmark are answered. Every result is `evidence-supported` on one Nezha (V 1.0.2) |
|---|---|
| Pre-release set on the final library (commit `a70e0ee`, 2026-12-30) | Library as `.mpy` from run 35 on (Alex, 2026-12-30: as a student would install it). V 1.0.2: run 34 stress PASS but with 3 stray zeros, so the retry-drop gate is not met; the likely cause is the counter (row 34), a stress script that keeps both counts away from 0 is proposed; run 35 library checks all PASS. 35 of 48 deployments used. `mpy-cross` 10.3.0 compiles the three bench scripts and `lib/planetx/` (2026-12-30) |
| Last updated | 2026-12-30 |
| Goal | Settle the three questions of the first library run with board probes (P1 to P4, archived in `Notes/archive/motor-zero-read-open-items.md`, section 2), fix the library (`turn`'s speed limit order, the end-of-turn rule), re-run `code_stage4c.py` E0 to E9 and `code_stage4e.py` |
| Who runs the board | The AI, by Alex's grants of 2026-12-20 (10 deployments to the BPI-Bit-S2) and 2026-12-21 (10 more, then another 10; a limit against hundreds of deployments in a few hours): at most 30 (ledger below); Alex granted 10 more on 2026-12-28 for the board checks after the refactoring of `lib/planetx/motor.py` (deployments 29 to 38), and 10 more on 2026-12-30 for the pre-release set on the final library and the retry drop (deployments 39 to 48). The AI writes files to the board with `scripts/sync_files_to_board.py --manifest <a temporary manifest>` (never by editing `.vscode/cpfiles.txt`) and reads the serial console with `scripts/read_serial_log.py` (read-only) |
| Zero-read state | If a run reports dead reads (every angle 0), stop and ask Alex to switch the Nezha off and on; go on only after he confirms |
| State | In progress (2026-12-21): 9 of 10 deployments used; runs 5 and 8 died (zero-read state), run 9 with the long cool-down passed; run 5 (library of 2026-12-21) passed E0 to E10 once, then failed the E10 repeat (ledger row 5). Probes P1 to P4 answered (run 1); fixes A and B built and passed on the board (runs 2 to 4: `code_stage4c.py` E3, E8, E9 twice each, two stress runs). Every result is `evidence-supported` on one Nezha (V 1.0.2) |
| Next step | The zero retry goes once the library is otherwise final (D-ZR37, open before the first version ships): after Alex's review one more `code_stage4e.py` stress run on V 1.0.3 (the V 1.0.2 run is run 30, 0 stray zeros) and, if the review changes the library, again on V 1.0.2. The board holds the E14-only autorun as `/code.py`, `/code_stage4c.py` and the library as in the repository; the final set after Alex's review is `code_stage4c.py` (E0 to E10, 7, 10, 12 and 14) on both Nezhas, `code_stage4e.py` and `code_stage4j.py`; the Nezha on the rig is V 1.0.2 |

## 1. Rules of this work

- **Deployments.** One deployment = one write batch to the CIRCUITPY drive (each write reloads the board). Only within Alex's grants (status table, "Who runs the board");
  each is logged in section 2 before the next one.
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
| 5 | 2026-12-21 09:57 | `lib/planetx/motor.py` (blob `38814f5`), `lib/planetx/__init__.py` (blob `7ddad75`), `code_stage4c.py` -> `/code_stage4c.py` (blob `7c93dd0`), `code_stage4c_autorun.py` -> `/code.py` (blob `fc10471`); library of 2026-12-21, uncommitted, on commit `880150a` | E0 to E10, then E7 and E10 again: `go_to` as a relative move, the settle, `wait_for_halt`; the whole rig was off overnight and on since about 09:49 | run 5: the first pass of E0 to E10 all PASS (E6 INFO, as expected); E7 repeat PASS; the E10 repeat FAILED: in its second half (M3 at 100 percent, then all of M4) `wait_for_halt` reported still after 44 to 52 ms (the first pass: 123 to 180 ms) and both 90 degree turns of M4 hit their 4.6 s time limit. Suspected: the Nezha's reads went dead (constant count) during the E10 repeat, about 11 minutes after power-on; not confirmed (nobody watched the motors). Alex power-cycled the Nezha before deployment 6; a repeat of E10 with Alex watching is planned. Raw log `Notes/hardware/logs/2026-12-21_09-57_code_stage4c_run5.txt` |
| 6 | 2026-12-21 10:13 | `code_stage4e.py` -> `/code.py` (blob `a210bdc`; library as deployment 5), right after Alex power-cycled the Nezha | stress run on the library of 2026-12-21: the first board check of the short read cool-down (3 ticks, D-ZR31), and the `stray zeros` count | run 6: `RESULT STRESS PASS` in 29 s: reads [1072, 595], turns finished [18, 13], cut short [42, 47], stops 314, retries 307, stray zeros 2, read errors 0. Two replies of all zeros were followed by a nonzero reply on the retry, so the zero retry still does work. Raw log `Notes/hardware/logs/2026-12-21_10-13_code_stage4e_run3.txt` |
| 7 | 2026-12-21 10:15 | `code_stage4f.py` -> `/code_stage4f.py` (blob `a2368ea`), `code_stage4g.py` -> `/code.py` (blob `9430aa1`); library as deployment 5 | probes P5 to P7: target speed `0x77` after power-on, other frames that might change it, empty ports | run A (by the write): P5 100/103 percent (the setting the stress run 6 left; informative); P6: after target speed 30, every case (none, start, stop, home, absolute, reads) still ran at 29 percent, on both motors: none of these frames changes the setting; P7: M1 and M2 read 0/0 before and after a stop and a 90 degree move, no error. Run B (one Ctrl-D, Nezha on): P5 36/36 percent, the marker 37 (calibration 9.75 deg/s per percent): the method works; P6 and P7 as run A. Run C (10:32: Alex switched the Nezha off for about 10 s and on, the board stayed on USB; one Ctrl-D): the counts started at 0 on both motors, P5 99/101 percent (964 and 978 deg/s): **after power-on the setting is 100 percent**, and the marker 37 did not survive; P6 and P7 as run A. Raw log `Notes/hardware/logs/2026-12-21_10-15_code_stage4g_run1.txt` |
| 8 | 2026-12-21 10:36 | `lib/planetx/motor.py` (blob `813f153`), `code_stage4c.py` -> `/code_stage4c.py` (blob `3e46784`), `code_stage4c_autorun.py` -> `/code.py` (blob `ff9f9ea`); Nezha power-cycled at 10:31 | the run order of run 5; before each E10 the run waits for button C so that Alex can watch | run 8: E0 to E7 PASS (E6 INFO). **Dead reads confirmed** in E8 (10:38:41 to 10:38:48, about 7 minutes after power-on): step 7 (`turn` for 2 SECONDS at 30 percent) passed; step 8 (`go_to(120)` right after it: the library sends a stop, then reads back to back until the shaft is still) timed out, and from then on every angle reply was `00 00 00 00`; E9 FAIL as a result. Alex then pressed C and watched E10: **both motors turned** although every read was 0, so in the dead state the controller still acts on commands and only its replies are dead. Both E10 runs and the E7 repeat FAILED with the signature of the E10 repeat of run 5 (`wait_for_halt` still after 44 to 58 ms, turns time out), which makes dead reads the likely cause there too. Raw log `Notes/hardware/logs/2026-12-21_10-36_code_stage4c_run8.txt`. Suspects (open items section 1): the short read cool-down of 3 ticks after a plain command (D-ZR31; the library of runs 1 to 4, 6 ticks after every command, never died), or the new stop-then-read-back-to-back pattern (both deaths followed a stop of a turning shaft and reads right after it) |
| 9 | 2026-12-21 10:45 | `code_stage4c.py` -> `/code_stage4c.py` (blob `08eb4e1`: `LONG_COOLDOWN_ALWAYS`), `code_stage4c_autorun.py` -> `/code.py` (blob `fcd1771`: the order of runs 5 and 8 twice, `LONG_COOLDOWN_ALWAYS = True`); library as deployment 8; Nezha power-cycled at about 10:44 | the diagnostic for the dead reads of runs 5 and 8: the same library, but 6 ticks of read cool-down after every command (as runs 1 to 4) | run 9: all 26 experiments PASS (E6 INFO twice) in 4.5 min, reads alive throughout; E10 settle after a stop 91 to 195 ms. With the short cool-down the same order died within one pass in 2 of 2 runs. The short cool-down (3 ticks after a plain command, D-ZR31) is the likely cause (`evidence-supported`, one run each way). Raw log `Notes/hardware/logs/2026-12-21_10-45_code_stage4c_run9.txt` |
| 10 | 2026-12-21 11:08 | `lib/planetx/motor.py` (blob `8aabe0c`: one read cool-down of 6 ticks after every command, D-ZR32), `code_stage4c.py` -> `/code_stage4c.py` (blob `3e46784`), `code_stage4c_autorun.py` -> `/code.py` (blob `49844c3`: the order twice); Nezha on since 10:44 | the board check of the library with the fix of the zero-read state, with no bench switch | run 10: all 26 experiments PASS (E6 INFO twice), reads alive; E10 settle after a stop 96 to 185 ms; `go_to` (E7, E8) and the settle (E10) pass four times each. E6: a start frame for port 0 moved one motor (M4, then M3), a stop frame for port 0 halted none, then one: port 0 is not "all motors", and which motor it reaches varies (the library never sends it for start or stop). Raw log `Notes/hardware/logs/2026-12-21_11-08_code_stage4c_run10.txt` |
| 11 | 2026-12-21 11:15 | `code_stage4e.py` -> `/code.py` (blob `a210bdc`; library as deployment 10) | the stress run on the library with the one cool-down of 6 ticks | run 11: `RESULT STRESS PASS` in 29 s: reads [1047, 584], turns finished [17, 18], cut short [43, 42], stops 312, retries 292, **stray zeros 0**, read errors 0 (run 6, with the short cool-down: 2 stray zeros). Raw log `Notes/hardware/logs/2026-12-21_11-15_code_stage4e_run4.txt` |
| 12 | 2026-12-21 11:17 | `code_bench_try.py` -> `/code.py` (blob `081bf28`) | what a `try` costs on CircuitPython (section 6, item 8) | run 12: a call 4.58 us; inside `try` / `except OSError` 5.16 us (+0.58 us), `try` / `finally` +0.46 us; a guarded method 13.50 against 12.94 us (+0.56 us); a raise and catch of a ready `OSError` 1168 us. So the `try` around the I2C write of `command` costs about 0.6 us against about 1100 us for the frame; a raise costs about a millisecond, only on a failure. Raw log `Notes/hardware/logs/2026-12-21_11-17_code_bench_try_run1.txt` |
| 13 | 2026-12-21 11:46 | `lib/planetx/motor.py` (blob `7adf355`, docs only changed), `code_stage4c.py` -> `/code_stage4c.py` (blob `7932e74`, with E11), `code_stage4c_autorun.py` -> `/code.py` (blob `24a4db3`: E11 twice) | E11: the count at 1, 2, 4, 7 and 11 percent, read back to back for 1 s while driven and 1 s after a stop, both motors, twice (Alex asked, to choose how the library sees that a coast has ended) | run 13: 40 traces, analysed with `scripts/analysis/e11_traces.py`; hardware note C25. With the quiet window of 20 ms the stillness rule took a driven shaft at 1 or 2 percent for still in 6 of 20 driven traces, and in 1 of 20 stops it said still 0.6 degrees early. Raw log `Notes/hardware/logs/2026-12-21_11-46_code_stage4c_run13_E11.txt` |
| 14 | 2026-12-21 11:58 | `lib/planetx/motor.py` (blob `22c95ff`: the start check of `turn` and `go_to`, D-ZR33), `code_stage4c.py` -> `/code_stage4c.py` (blob `e8b3455`, with E12), `code_stage4c_autorun.py` -> `/code.py` (blob `f524d4f`: E12, then the order E0 to E10, E7, E10) | the start check on the board, and the library checks again since the end-of-turn wait changed | run 14: E12 PASS: `turn` and `go_to` on the empty ports M1 and M2 stopped and raised `MotorError` after 578 to 613 ms (4 of 4); `turn(30, speed=1)` completed on both motors in 2.86 s (about 10.5 degrees per second: a relative move at target speed 1 percent turns M3, which `start(1)` did not, C25). Then all 13 experiments PASS (E6 INFO); E10 settle 93 to 182 ms. Raw log `Notes/hardware/logs/2026-12-21_11-58_code_stage4c_run14.txt` |
| 15 | 2026-12-21 12:07 | `code_stage4h.py` -> `/code.py` (blob `f2bd35c`; library as deployment 14) | the manual low-speed bench for Alex: `start` and `turn(360)` at 1 to 10 percent on both motors, by buttons (Alex asked, for a lowest allowed speed of about 5 percent) | did not start: `TypeError: 'str' object isn't callable` at the f-string nested in an f-string of `step` (CircuitPython 10.3.0 compiles it but fails at run time; host tests passed). No motor moved |
| 16 | 2026-12-21 12:07 | `code_stage4h.py` -> `/code.py` (blob `013bbe8`: the inner text built first) | as deployment 15 | run 16, Alex at the bench, 12:08 to 12:22: 66 `start` runs and 19 `turn(360)` runs per motor, each stopped with D (hardware note C26). `start` left M4 still in 14 of 21 runs at 1 percent, 8 of 13 at 2, 7 of 13 at 3, 2 of 11 at 4, 1 of 3 at 5, 0 of 4 at 6; M3 only at 1 percent (5 of 21). Every `turn` turned both shafts (1 to 4 and 10 percent); by eye, at 1 and 2 percent in small jumps with short pauses. Raw log with Alex's notes `Notes/hardware/logs/2026-12-21_12-07_code_stage4h_run16_manual.txt` |
| 17 | 2026-12-21 12:44 | `code_stage4c.py` -> `/code_stage4c.py` (blob `702583e`, with E13), `code_stage4c_autorun.py` -> `/code.py` (blob `89bfa8b`: E13); library as deployment 14. Alex swapped the motors between M3 and M4 before it | E13: 50 starts per motor at 5, 6, 7 and 8 percent, the time until the shaft moved 1 degree (Alex: a uniform lowest speed; 50 starts; 4 percent skipped) | run 17 (hardware note C27): not started within 2 s, M3 / M4: 5 percent 28 / 8 of 50, 6 percent 3 / 0, 7 percent 0 / 0, 8 percent 0 / 0; almost all failures counterclockwise (M3 at 5 percent: 25 of 25 counterclockwise, 3 of 25 clockwise). The weak motor moved with the swap (now on M3). Started shafts moved 1 degree after 36 to 114 ms (one at 5 percent after 1.8 s). Raw log `Notes/hardware/logs/2026-12-21_12-44_code_stage4c_run17_E13.txt` |
| 18 | 2026-12-21 13:01 | `lib/planetx/motor.py` (blob `ac693c1`: lowest speed 8 percent, D-ZR34), `code_stage4c.py` -> `/code_stage4c.py` (blob `b8f460e`: E12 checks speed 7; E11 and E13 lift the limit for themselves), `code_stage4c_autorun.py` -> `/code.py` (blob `bafdb69`: E12) | the lowest speed on the board | run 18: E12 PASS: the empty ports raised `MotorError` after 581 to 615 ms (4 of 4); `start(7)` and `turn(30, speed=7)` raised `ValueError` on both motors. Raw log `Notes/hardware/logs/2026-12-21_13-01_code_stage4c_run18_E12.txt` |
| 19 | 2026-12-21 17:33 | `code_stage4i.py` -> `/code.py` (the hands-on bench, uncommitted; library as on the board, comment changes only) | the Nezha switched off at the start, then V2 | run 19: with the Nezha off, creating the first motor raised `RuntimeError: No pull up found on SDA or SCL` (2 of 2; the second time after a restart with Ctrl-C and Ctrl-D, two bytes, not counted as a deployment); after Alex switched the Nezha on and pressed A, both motors were created. V2 PASS: 14 turns within 0.5 degrees by the count, the pointer back on its mark by eye every time (hardware note C28). Raw logs `Notes/hardware/logs/2026-12-21_17-33_code_stage4i_run19_nezha-off.txt` and `2026-12-21_22-31_code_stage4i_run19_repeat_V2.txt` (the first construct-ok line and a first pass of V2 were not captured: no capture ran) |
| 20 | 2026-12-21 22:47 | `code_stage4i.py` -> `/code.py` (the V3 steps on M3 instead of M4: Alex chose the motor that was weaker at low-speed starts, as the one to risk) | V3, gentle: a fingertip brake (Alex judged a firm hold a risk to the gears) | run 20: the brake slowed the shaft to about 15 to 25 degrees per second for about 0.3 s; the turn of 1080 degrees completed 0.5 degrees from its target, in 6.4 s (about 6.0 unbraked). Step 5 (shaft held before the start) not run. Raw log `Notes/hardware/logs/2026-12-21_22-47_code_stage4i_run20_V3.txt` |
| 21 | 2026-12-21 22:58 | `code_stage4i.py` -> `/code.py` (V1 steps 7 to 15 added; dial `scripts/analysis/dial_v1.py`) | V1: the count against a printed dial; `go_home` with and without a second task reading | run 21 (2026-12-22 00:00, the second series; the first series by eye only, its capture had ended): the count is the true angle (moves of 170 and 120 degrees by the count landed on the dial as expected); the jump is short by 8.4 to 13.1 degrees; `go_home` stops within about 4 degrees of the home marks and the count reads 0.0 there; a second task reading every 100 ms did not change the jump (hardware note C28). Raw log `Notes/hardware/logs/2026-12-22_00-00_code_stage4i_run21_V1.txt` |
| 22 | 2026-12-22 00:17 | `lib/planetx/motor.py` (comment changes since blob `70ae796`: C28), `code_stage4c.py` -> `/code_stage4c.py` (blob `b8f460e`; the file was no longer on the board), `code_stage4c_autorun.py` -> `/code.py` (EXPERIMENTS 0 to 10, 7, 10, 12) | V4 on the **Nezha with firmware V 1.0.3** (Alex swapped it in, freshly on): the library checks | run 22: every experiment PASS, E6 INFO (as expected); no dead reads (hardware note C29) |
| 23 | 2026-12-22 00:21 | `code_stage4e.py` -> `/code.py` | V4: the stress script on V 1.0.3 | run 23: `RESULT STRESS PASS` in 29 s, 0 stray zeros, 0 read errors. Raw log of runs 22 and 23: `Notes/hardware/logs/2026-12-22_00-17_code_stage4c_4e_run22-23_V4.txt` |
| 24 | 2026-12-22 00:21 | `code_stage4c_autorun.py` -> `/code.py` (EXPERIMENTS `(13,)`) | V4: E13, the start delay at 5 to 8 percent, on V 1.0.3 | run 24: 0 of 400 starts failed (V 1.0.2, run 17: 39 of 400, 36 of them at 5 percent); median delay 37 to 44 ms. Raw log `Notes/hardware/logs/2026-12-22_00-21_code_stage4c_run24_E13_V103.txt` |
| 25 | 2026-12-22 00:41 | `code_stage4c_autorun.py` -> `/code.py` (E13 at 1 to 4 percent: `E13_SPEEDS`) | does V 1.0.3 remove the low-speed start failures or only shift them? (Alex) | run 25: shifted: M3 / M4 not started 1 / 17 of 50 at 1 percent, 0 / 5 at 2, 0 / 3 at 3, 0 / 0 at 4 (hardware note C29 (4)). Raw log `Notes/hardware/logs/2026-12-22_00-41_code_stage4c_run25_E13_1-4pct_V103.txt` |
| 26 | 2026-12-28 14:28 | `code_stage4j.py` -> `/code.py` (starts by itself, speeds 8, 10, 50, 100 percent, a line with the motor labels, no display cue, prints `rule` and `at` per move instead of `half`; this exact blob was not kept: commit `5d0437a` holds the earlier first version, blob `57e1f6130fef2ac22097991d5d835330da3b6659`, with speeds 10, 50, 100 and no labels line), library `lib/planetx/motor.py` as in the working tree during Alex's review (md5 `e85c8039b26ffacb52f6340219ee425f`, uncommitted); **Nezha V 1.0.3, not power-cycled before**; motors C on M3, D on M4 | T11 item 2 of `Notes/motor-review-todo.md`: `turn` of 1, 2, 3 degrees at 8, 10, 50, 100 percent, both directions, 3 repetitions, 72 moves per motor, then the speed-sign check (T11 item 6) | run 26: 144 moves in about 2 min, reads alive; `RESULT SMALLTURN FAIL` (the first verdict rule counted 1 degree): 2 and 3 degrees 0 of 96 failed, 1 degree 8 of 48 did not turn the shaft (M3 2, M4 6; speeds 8, 10, 50, 100 percent: 1, 5, 2, 0); speed reply 469 to 471 both ways (hardware note C30). Raw log `Notes/hardware/logs/2026-12-28_14-28_code_stage4j_run26_V103.txt` |
| 27 | 2026-12-28 about 14:51 | `code_stage4j.py` -> `/code.py` (uncommitted; starts by itself; display cue; prints `half`, the time to half the amount; the verdict counts 2 and 3 degrees only; blob not kept); library as run 26; Nezha V 1.0.2, power cycle before the run not confirmed | the same check on the Nezha V 1.0.2 | run 27: the display showed the green check (PASS: 2 and 3 degrees 0 failed). **The capture started late and was stopped early:** only the first 95 lines were kept (M3 complete, M4 12 moves; no tables, no speed sign for M4, no result line). The partial log still agrees: 2 and 3 degrees 0 of 56 failed, 1 degree 2 of 28. Raw log (partial) `Notes/hardware/logs/2026-12-28_14-51_code_stage4j_run27_V102_partial.txt` |
| 28 | 2026-12-28 14:56 | `code_stage4j.py` -> `/code.py` (blob `aaf69aedd24bd2605d1d3efb6d0eeb1acdd52f61`: waits for button A with a scrolling `PRESS A`, then runs; display cue; prints `half`); library as run 26; **Nezha V 1.0.2, power-cycled before**; serial capture started before the write | the run from scratch with a complete capture; Alex pressed A at 14:57:02 (before the AI had confirmed the header lines: harmless, they were already in the capture) | run 28: `RESULT SMALLTURN PASS` (verdict: 2 and 3 degrees), 144 moves in 2 min 5 s: 2 and 3 degrees 0 of 96 failed (half of the amount in 25 to 53 ms), 1 degree 1 of 48 did not turn the shaft (M4 counterclockwise, 100 percent); speed reply 467 to 471 both ways; display showed the green check, and the `PRESS A` scroll, the press and the end cue worked as intended (Alex). Raw log `Notes/hardware/logs/2026-12-28_14-56_code_stage4j_run28_V102.txt`; analysis `scripts/analysis/small_moves_4j.py` |
| 29 | 2026-12-28 16:31 | `lib/planetx/motor.py` (blob `78fb6ce`, already on the board from Alex's lib sync), `code_stage4c.py` -> `/code_stage4c.py` (blob `e6d168c`: `await` removed before `start`), autorun variant -> `/code.py` (blob `c06487c`, kept outside the repository; EXPERIMENTS 0 to 10, 7, 10, 12; waits for button C before E10); Nezha V 1.0.2 online, a power cycle before the run not confirmed; motors C on M3, D on M4 | the library of the refactoring of `PlanetXSmartMotor` (plain `start`, `start(0)` as stop, `turn(0)`, `turn` in `SECONDS` stops first, `go_to` next to its target, the small-move wait) on the board | run 29: E0 to E5, E7 to E10 and E12 PASS, E6 INFO (as before); reads alive; both E10 runs watched by Alex (both shafts turned, counts moved); settle after a stop 109 to 184 ms; E8 `go_home` 1.01 s, SECONDS turn completed. Raw log `Notes/hardware/logs/2026-12-28_16-31_code_stage4c_run29_V102.txt` |
| 30 | 2026-12-28 16:35 | `code_stage4e.py` -> `/code.py` (blob `ab08ef0`); library as run 29 | the stress script on the refactored library | run 30: `RESULT STRESS PASS` in 29 s: reads [1032, 582], turns finished [13, 9], cut short [47, 51], stops 307, retries 230, **stray zeros 0**, read errors 0. Raw log `Notes/hardware/logs/2026-12-28_16-35_code_stage4e_run30_V102.txt` |
| 31 | 2026-12-28 16:36 | `code_stage4j.py` -> `/code.py` (blob `188d856`: only docstring pointers changed since run 28); library as run 29 | the small moves with the new wait (`_SENT_ONLY`, half of the move for 2 to 5 degrees): the same bench as runs 26 to 28 | run 31: `RESULT SMALLTURN PASS`, 144 moves in 2 min 5 s: 2 and 3 degrees 0 of 96 failed (half of the amount in 52 to 56 ms), 1 degree 0 of 48 flagged (run 28: 1 of 48, run 26 V 1.0.3: 8 of 48), speed reply 467 to 471 both ways. Alex pressed A. Raw log `Notes/hardware/logs/2026-12-28_16-36_code_stage4j_run31_V102.txt` |
| 32 | 2026-12-28 16:59 | `code_stage4c.py` -> `/code_stage4c.py` (blob `65bd6a0`, with the new E14), E14-only autorun variant -> `/code.py` (blob `ab7a49e`, kept outside the repository); library as run 29 | the first run of E14, the bench for the command paths that runs 29 to 31 did not reach | run 32: did not start: `ImportError: can't import name _FULL_TURN` (a `const` with a leading underscore of `planetx.motor` is not importable on the board; the host test imported it). No motor moved. Raw log `Notes/hardware/logs/2026-12-28_16-59_code_stage4c_run32_E14_import-error.txt` |
| 33 | 2026-12-28 17:00 | `code_stage4c.py` -> `/code_stage4c.py` (blob `8da0bc7`: the literal 3600 instead of the import); autorun variant as run 32 | E14 | run 33: `RESULT E14 PASS` in 9 s, no hands needed. `start` of M3 during its own `go_home` raised `MotorError`, `start` of M4 meanwhile moved it 903 tenths, `go_home` completed and unexpired, `start` of M3 after it moved 944 tenths; `start(0)` stopped both motors after 2698 and 2667 tenths in 0.5 s (still, no drift: **the stop frame stops the shaft**); `turn(0)` in the three units completed in 0 ms and a turning shaft kept turning (730 and 712 tenths in 0.2 s); a timed turn took 1027 ms from rest and 1155 ms after a running start (stop first, +128 ms), and 1070 ms on the empty port M1 without `MotorError`; `go_to(0)` with the target 0.2 degrees to either side, in all three directions, on both motors: completed in 7 to 9 ms, the count moved 0 tenths (12 of 12). Raw log `Notes/hardware/logs/2026-12-28_17-00_code_stage4c_run33_E14_V102.txt` |
| 34 | 2026-12-30 00:59 | `code_stage4e.py` -> `/code.py` (blob `935183c`); library of commit `a70e0ee` (`motor.py` blob `7f3d22b`, `ports.py` blob `e76177a`), copied by Alex before the run, all of `lib/` checked identical to the repository; **Nezha V 1.0.2, switched off and on by Alex before the run**; motors as runs 29 to 33 | the stress run on the final library; the gate for dropping the zero retry (D-ZR37: 0 stray zeros) | run 34: `RESULT STRESS PASS` in 29 s: reads [1076, 598], turns finished [17, 9], cut short [43, 51], stops 317, retries 237, **stray zeros 3**, read errors 0; starting counts motor 1 (M3) 0, motor 2 (M4) 36003. The gate is not met. Likely cause (`unverified`): the counter, not the controller. After a power cycle motor 1's count is exactly 0 and the stress script keeps it near 0, so a read of a real 0 at rest whose repeat comes after the shaft began to move counts as a stray zero. Across the six stress runs, the two that started with motor 1 at 0 (runs 6 and 34, both right after a power cycle) gave 2 and 3 stray zeros, the four that did not gave 0. Raw log `Notes/hardware/logs/2026-12-30_00-59_code_stage4e_run34_V102.txt` |
| 35 | 2026-12-30 01:49 | after Alex wiped the CIRCUITPY drive (`storage.erase_filesystem()`): the whole `lib/` tree with our own libraries compiled by `mpy-cross` 10.3.0 from commit `a70e0ee` (`lib/planetx/`, `lib/display/`, `buttons`, `leds` as `.mpy`, 41 KB against 488 KB as `.py`; `motor.mpy` blob `60e0286`; no `.py` copy on the board), `lib/asyncio/` and `adafruit_ticks.mpy` as in the repository; `code_stage4c.py` -> `/code_stage4c.py` (blob `ff89d8c`), autorun variant -> `/code.py` (blob `e8ebf52`, kept outside the repository: E0 to E10, 7, 10, 12, 14; waits for button C before E10); Nezha V 1.0.2, on since run 34 | the library checks on the final library, compiled as a student would install it; first board run of E14 step 2 with `stop()` and step 4 (`MotorError` from a timed turn on the empty port M1) | run 35: **every experiment PASS** (E6 INFO, as always). The write did not start the program (Thonny had left the board in its raw REPL); started at 01:52 by Ctrl-D, Ctrl-B, Ctrl-D (three bytes, no file written). E10 twice, Alex pressed C and watched: both shafts moved; settle after a stop 105 to 184 and 110 to 183 ms. E14: `stop()` stopped both motors (2667 tenths in 0.5 s, drift -2 and 0 tenths); the timed turn on the empty port M1 raised `MotorError` after 597 ms (window 400 to 1500 ms); start during `go_home` raised, `turn(0)` did nothing in 0 ms, `go_to` next to its target moved 0 tenths (12 of 12). E12: empty ports raised `MotorError` after about 600 ms, speed 7 `ValueError`. Raw log `Notes/hardware/logs/2026-12-30_01-49_code_stage4c_run35_V102_mpy.txt` |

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

**Probes** (the questions archived in `Notes/archive/motor-zero-read-open-items.md`, section 2):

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

Consequences (proposals archived in `Notes/archive/motor-zero-read-open-items.md`, section 2): fix A (send the limit right before the move) is enough for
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

## 5. Tests that need Alex's visual inspection or hands

The AI measures only what the controller reports (counts and speed replies). These questions need a person at the bench. V1 to V3 are
answered (deployments 19 to 21, `code_stage4i.py`; results in hardware note C28): V1 the count is the true angle and the jump is short; V2 PASS;
V3 a lightly braked turn completes (a firm hold was not run: a risk to the gears).

| # | Question | How | Why it matters |
|---|---|---|---|
| V1 | Is the count the true shaft angle? (the jump after the zero command was up to 22 degrees short near half a turn; M12 by eye favoured the count) | A pointer on M3 and a printed dial; a relative move of +170 degrees by the count, read the dial; then the zero command: does the pointer return onto the home mark? (bench log section 5, item 3) | Only for an exact description of the jump's error; not needed by the library |
| V2 | Does the pointer come back to the same mark after a relative move of exactly one or two turns, out and back? | Pointer and a mark; `turn(1, TURNS)` and `turn(2, TURNS)` clockwise, then the same counterclockwise, at 30 and 100 percent | Checks that the count's end error (P4) is the shaft's error too |
| V3 | What does a `turn` do when the shaft is held or braked? | Hold the shaft lightly with a finger during a slow `turn` (20 percent) and let go | Decides how the end-of-turn rule behaves with load (the library has no timeout, by decision) |
| V4 | Do the fixed library and the stress script pass on the other Nezha (V 1.0.3, the board of the zero-read experiments)? | Swap the Nezha, switch it off and on; then runs 2 and 3 again (`code_stage4c_autorun.py` with `code_stage4c.py`, then `code_stage4e.py`); the AI can run them once the board is in place | All runs of this log used the V 1.0.2 board |
| V5 | What is the target speed setting after power-on, and does it survive a power cycle? | `code_stage4g.py` runs A and B by the AI; for run C Alex switches the Nezha off for about 10 s and on again (section 6, item 3) | Only for a complete description of `0x77`; the library sends it before every relative move |
| V6 | What does the library see when a motor is not plugged into its port? | Not Alex's: M1 and M2 are empty on the rig (Alex, 2026-12-21). The hardware note (C12) found reads of 0, no error, and a stop accepted; `code_stage4g.py` P7 repeats it with a relative move | A `turn` on an empty port would wait for ever if the count stays 0 (no timeout, by decision); construction cannot tell (0 is a normal count) |


## 6. Open questions


1. **`go_to` is a relative move now** (decided by Alex, 2026-12-21; built; on the board `code_stage4c.py` E7 and E8 passed four times each in runs 9 and 10). An absolute move has no speed (P3), so
   `go_to` reads the count, computes the distance to the angle (the short way, or the forced direction) and sends a relative move at its speed,
   default 100 percent. Agreed with Alex: no angle kept in the object (a read costs about 10 ms; a kept angle goes stale without notice: a
   hand-turned shaft, a stall, a stopped or cancelled move, `go_home`, `start`, a controller power cycle; and a stale start can make the wait hang,
   since the motor ends at the true start plus the distance); one path for every speed (a relative move at 100 percent is as fast as the absolute
   move, and it needs no 4 ms hold). Board check: `code_stage4c.py` E7 (two `go_to`s at 30 and 80 percent) and E8.
2. **A host program typed into the board's REPL** after run 1 (a `source .../activate` line, 18:24:28), which left the board in the REPL so that
   the next copy did not start the program. Nothing of this work writes to the console except the one Ctrl-D of run 2. If a serial terminal of an
   editor is attached to the board, its shell start-up may be the source. Watch for it in later runs.
3. **Properties of the target speed setting: answered** by `code_stage4g.py` (deployment 7, runs A to C; hardware note C23 (5) to (7)): after a
   power cycle it is 100 percent, a restart of the program keeps it, and no other frame the library sends changes it. The `0x77` entry of the
   frame list in `lib/planetx/motor.py` states the power-on value. Record of the method: The library does not depend on them: `turn` sends the setting right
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
5. **Skip the target speed frame when it has not changed** (Alex's outlook, 2026-12-21; agreed; built 2026-12-21; on the board in runs 8 to 11; the
   remembered value is forgotten only after a failed write, by P6 and Alex's choice to use the result at once). Students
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
     (b) forget it (`None`) when a write fails: `command` raises `OSError`, and part of the frame may or may not have reached the controller
     (`command` already has a `try`/`except OSError` around the write, so the forget costs nothing when the write succeeds; Alex asked for a
     separate board benchmark of what a `try` block costs on CircuitPython, item 8);
     (c) forget it after every frame that changes the setting: until `code_stage4g.py` P6 says which ones, after `start` `0x60` and `go_home`
     `0x1D` (and after a stop, if P6 shows that a stop changes it). P6 observes this directly for every frame kind the library sends (start,
     stop, `go_home`, absolute move, angle, speed and version reads; port-addressed `0x77` frames were P2), so the rule becomes exact after
     that run; (d) the check and the move go out with no `await` between them, as now;
     (e) code that writes raw frames to the bus past the library (the probes) is outside the rule; the docstring says so.
6. **A move sent while the shaft still moves** (found by the AI in the timing, 2026-12-21; untested on the board). `turn` and `go_to` read the
   start count, then send the target speed and the move: the move frame arrives about 4 to 6 ms after the count was taken. If the shaft is still
   moving then (right after a `stop`, which coasts 7 to 11 degrees at 30 percent and 23 to 41 at 100 percent; or replacing a running move), it
   moves on by up to about 6 degrees at top speed in that time. The move ends at the true start plus the amount, the wait waits for the read start
   plus the amount, and when the two differ by more than 3 degrees the wait never ends (no timeout, by decision). Board check: `turn(90)` right
   after a `stop` at 100 percent, and a `turn` sent 300 ms into a long `turn` at 100 percent.
   **Remedy, designed with Alex (2026-12-21; built 2026-12-21; on the board `code_stage4c.py` E10 passed in runs 5 (first pass), 9 and 10,
   six times):** settle
   before the start read.
   - Each motor keeps the token of its last motion command (`start`, `turn`, `go_to`, `go_home`), not of a stop: `stop` blocks, needs no token
     of its own, and only expires the motion token. "The shaft may still move" = that motion token is not completed: still running, cut short
     by a stop (coasting), or replaced.
   - At construction the motor object sends a stop (Alex, 2026-12-21), and its motion token starts expired and not completed. So a motor that the
     old program left running stops at once when the new program starts (a soft reboot of the board does not stop it), not only at the first
     move, which may come much later (a button press); and the first move settles once. Side benefit: a missing or unpowered Nezha raises
     `OSError` at construction, because the stop is the first write to the controller. A motor that is not plugged into its port is not
     detected this way: the controller answers for every port (what it then replies for that port is not known; section 5, V6). The maintainer
     comment at the construction explains why the token starts expired.
   - `turn` (degrees, turns) and `go_to`, after taking the motor: if the shaft may still move, send a stop (so that the old move does not go on,
     also if this command is taken over during its settle), then read the count back to back (Alex: like the end of a move; an interrupted move
     is rare enough not to need a slower poll), about every 7 ms, until the count has changed by 2 tenths or less over at least 20 ms (one pair of
     neighbour reads is not enough: at low speed neighbour counts are often equal, C23). The last read is the start count, so no extra start
     read. After every read: if this command's own token has expired, a newer command took the motor, and this one returns expired (it was
     superseded; it does not cancel the newer one).
   - Settle time measured by E10: 91 to 195 ms after a stop at 30 or 100 percent, the 20 ms quiet window included (runs 9 and 10; 123 to 180
     ms in run 5); the student docs say "up to about 0.2 seconds". The estimate before it: the coast after a stop is 7 to 11 degrees at 30 percent and 23 to 41 degrees at 100 percent
     (`code_stage4d.py` M16, bench log); with an even slow-down that takes about 2 x distance / speed, about 80 ms at both speeds, plus the 20 ms
     quiet window. E10 prints the measured settle time; the student docs then state it.
   - Cut-off: a shaft that is not still after about 1 s (held or turned by hand, a load that drives it) raises `MotorError` (Alex agreed,
     2026-12-21): going on could hang the wait, and "superseded" would be untrue (nothing took over); the stop has gone out, so the shaft is not
     driven. `MotorError` is a subclass of `RuntimeError`, exported by `planetx`, so student code can catch exactly it; the read that other code
     keeps disturbing raises it too (Alex, 2026-12-21).
   - Stillness from the count, not from the speed reply `0x47` (Alex asked, 2026-12-21). Speed reply: one read says "moving or not" with no
     window, and it shows a slow creep (unsigned degrees per second); but it is filtered and lags: it fell to 0 only 190 to 330 ms after the
     count had stopped (P4), so every settle would take about 0.3 s longer, and the same read costs the same 7 ms. Count: still after 20 ms of
     at most 2 tenths of change, so the settle is about the coast plus 20 ms. Chosen: the count (the speed reply errs only on the slow side, so
     it would be safe, just slow).
   - Cost: none in the usual chain of awaited moves (each completes). After an interrupted move: the stop, the coast (about 0.1 s) and the
     reads during it. An interrupting move then starts after the coast, not at once.
   - With the settle, `go_to` with the shaft already within half a degree of the angle sends nothing at all and completes.
   - `turn` in SECONDS has no start read and needs no settle. `go_home` waits for the count 0 itself and needs none.
   - `set_zero()` sends a stop and reads at once (a blocking read); during a coast the new zero is off by the rest of the coast. Its docstring
     says: call it with the shaft at rest; after a stop, `await motor.wait_for_halt()` first (item 7).
   - Board check after the build: the two cases above, as `code_stage4c.py` E10, each bounded by a time limit, printing the settle time.
7. **Public helpers around stopping** (Alex, 2026-12-21; (a) built; on the board through E10, runs 9 and 10). (a) `async wait_for_halt(timeout=1.0)` (name kept by Alex; reads the count back to back,
   with the same rule as the settle of item 6, until the shaft is still or `timeout` is over; returns `True` when still, `False` after the
   timeout (a student's program decides what a timeout means). It sends nothing and takes no token, like `angle()`. It shares one internal
   helper with the settle. AI recommendation: build it with item 6. (b) An asynchronous `set_zero` that stops and settles: not needed, since
   `stop()`, `await wait_for_halt()`, `set_zero()` does it in three lines; the docstrings of `stop` and `set_zero` show that snippet. (c) A
   property that returns the motor's current token: **future extension** (Alex, 2026-12-21: students ignore what they do not need, but it may
   bring edge cases; not built now). `wait_for_halt` takes no token and returns a bool (Alex asked whether it should use a token like the
   commands): a token marks which command owns the motor, and taking one would expire the command that is running (a task that only watches
   the shaft would cancel another task's move); `angle()` takes none for the same reason. It does not change `_may_move` either: a move sent
   just before may not have started yet (6 to 47 ms), so a still shaft does not prove that nothing drives it. Other names considered:
   `wait_until_still`, `wait_for_rest`.
8. **Benchmark: the cost of `try`/`except` on CircuitPython: answered** (run 12): a `try` costs about 0.6 us, against about 1100 us for the I2C
   frame it guards; a raise and catch costs about 1.2 ms, only on a failure. (`code_bench_try.py`, host-checked by `tests/test_code_bench_try.py`.) A separate script on the board, no motors needed:
   a tight loop with and without a `try`/`except` around a trivial call, and with an I2C-like call; time per iteration from `time.monotonic_ns`.
   Expected (from how the VM works, not measured): entering a `try` block is cheap, the cost comes when an exception is raised. One extra file
   in a deployment of the next round.
9. **What is still open on the live rig** (2026-12-21, after run 12; recommendation of the AI in each item).
   - By the AI, no hands needed: none required. Optional: (a) a repeat of the run order of run 10 and the stress script on another day (one more
     Nezha life each), for confidence in the cool-down fix (one run each so far); (b) why the stress script survived the short cool-down (not
     worth a probe: the fix holds either way).
   - Done by hand (runs 19 to 21, hardware note C28): V1 (the count is the true angle; the jump is short), V2 (PASS), V3 (a lightly braked
     turn completes), and a Nezha switched off at the start (creating the first motor raises `RuntimeError` from `busio`: no pull-ups, not
     the `OSError` a failed write would raise; the library comment says so). V4 done (runs 22 to 24, hardware note C29): the library checks,
     the stress script and E13 on the V 1.0.3 Nezha all pass.
   - **Decided** (Alex agreed, 2026-12-22; D-ZR37, D-ZR38). (a) The zero retry (a read of all zero bytes is read once more): stress runs on both Nezhas now
     show 0 stray zeros (one run each), against the condition "several stress runs on both Nezhas" (`Notes/motor-review-todo.md`, "Deferred: drop the zero-angle retry once the library is mature"). AI recommendation:
     keep it until the library is otherwise final, then drop it after one more stress run per Nezha; it costs one extra read (7 to 10 ms) only
     when a real angle is exactly 0, and guards only against a cause not yet known. (b) The lowest speed: on V 1.0.3 no
     start failed at 5 percent (0 of 100) where V 1.0.2 failed 36 of 100. The library reads the firmware version, so the limit could depend on
     it. AI recommendation: keep one limit of 8 percent: students meet both boards, and a limit that changes with the board is hard to explain.
     Run 25 (Alex asked whether V 1.0.3 removes the failures or only shifts them): shifted, failures at 1 to 3 percent (C29 (4)).
   - Host model, not the board: in `tests/test_planetx_zero_read_gate.py` a second task that reads the count every 29 to 100 ms during
     `go_home` delays the library's read of the jump, so the jump comes out wrong (for example -392 instead of -910 tenths); on the board
     (run 21, step 15) the jump was unchanged. Cause in the model not found; not worth more time unless a board run shows it.
   - Done (Alex agreed 2026-12-21; D-ZR33; board run 14): a `turn` or `go_to` whose shaft has not moved by more than 1 degree within 0.5 s of
     the move frame stops the motor and raises `MotorError` (no motor in the port, a held shaft, a speed too low, dead reads). MakeCode does
     not hang there either: its blocks wait a time estimated from the amount and the speed. A stall in the middle of a turn still waits.
   - Deferred by decision: drop the zero retry once stress runs on both Nezhas show 0 stray zeros (run 11: 0 on V 1.0.2); a cool-down per motor;
     an asynchronous `set_zero`; a property for the current token.
10. **The stillness rule at low speed** (Alex asked, 2026-12-21; data: run 13, E11; hardware note C25). The rule: still when every read
    stays within 2 tenths of the first read of a quiet stretch for at least `_STILL_MS`; a read further away starts a new stretch at itself
    (an anchored window, not a sliding one; a sliding window of "largest minus smallest count over the last `_STILL_MS`" behaves about the
    same on these data). Findings: the count moves in steps of 2 to 3 and 5 to 6 tenths, with noise of 2 to 3 tenths, so while a shaft is
    driven at 1 or 2 percent (23 to 34 degrees per second) it can stay within 2 tenths for up to 24 ms (32 ms within 3 tenths); at 4 percent and
    more for at most 17 ms. After a stop at 11 percent or less the coast is 1.1 degrees or less, and its last step came up to 61 ms after the
    trace began, once after 31 ms with no change. With the lowest speed of 8 percent (D-ZR34) a driven shaft no longer comes near the window: at 7 percent the longest quiet stretch was
    8 to 9 ms, at 11 percent 0. What is left is the tail of a coast: one of 20 stops (from 4 percent) had a flat stretch of more than 20 ms
    before its last step of 0.6 degrees, which the rule then missed; harmless for `turn` and `go_to` (3 degrees of tolerance) and small for
    `set_zero`. **Decided** (Alex, 2026-12-21; D-ZR35): keep `_STILL_MS` = 20 ms; 50 ms would have caught that tail in all 40 traces, at about
    30 ms more per wait after a stop. The reasoning is in the comment at `_STILL_MS` in `lib/planetx/motor.py`. `start(1)` did not turn M3 at all (2 of 2) while M4 turned at 23 to 25 degrees per second: 1 percent is below what the
    motor reliably turns at.
11. **A lowest allowed speed** (2026-12-21; data: runs 16 and 17, hardware note C26 and C27). Alex decided: one lowest speed for `start` and
    `turn` alike (uniform). `start` (`0x60`) is the binding command: a relative move turned both shafts in every run down to 1 percent (by eye
    in small jumps at 1 and 2 percent), while `start` failed to move a shaft within 2 s in 36 of 100 starts at 5 percent, 3 of 100 at 6, and
    0 of 100 each at 7 and 8 (run 17, both motors, both directions); the failure rate falls about tenfold per percent. Failures come mostly
    counterclockwise and mostly from one motor; that motor's weakness moved with it when Alex swapped the motors between the ports, so the
    motor (or its cable), not the port of the controller, is the likely cause (`evidence-supported`, one swap). A `start` that does not
    turn is silent; a `turn` that does not start raises `MotorError` (D-ZR33). AI recommendation: lowest speed 8 percent (0 of 200 at 7 and 8;
    by the tenfold trend about 1 in 300 starts would fail at 7 and about 1 in 3000 at 8; the speed difference is small). **Decided** (Alex,
    2026-12-21; D-ZR34; board run 18): 8 percent for now; a lower nonzero speed raises `ValueError`; `start(0)` still stops the shaft.
    `start` minimum in one deployment; run 16 shows only whether a shaft turned before D, so it misses late starts (C26 (3)).
