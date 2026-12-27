# Motor reads: deferred options and the revisits that wait for board results

> **Archived 2026-12-26.** Open motor work (including the two deferred options from sections 1 and 3) now lives in `Notes/motor-review-todo.md`;
> decisions live in `Notes/motor-zero-read-fix-plan.md`. All board-readiness tests in section 2 are complete. Retained for history.

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: two deferred design options (sections 1 and 3) and the
board tests that must pass before the library counts as ready. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-21 |
| Board | `code_stage4c.py` E0 to E9 ran once on the refactored library (2026-12-20, series S5 of the hardware note): no zero-read state, two library defects (section 2); `code_stage4d.py`: runs 1 to 9 on 2026-12-19 and 2026-12-20 (experiment log `Notes/hardware/EF05071_bench-log.md`, with the code version of each run); no further bench run is planned except the optional M5 comparison; the fixes ran in `code_stage4c.py` run 2 (all failed experiments passed); `code_stage4e.py` ran next (experiment log) |

## 1. Deferred: a pause per motor

Alex expects gains with several motors from a pause per motor. One board fact limits them: the controller has one reply buffer for all motors (a
second read request before the fetch replaces the first reply, 60 of 60), so reads of different motors cannot share their 4 ms wait for the reply,
with any pause rule.

Where a pause per motor helps, and where not (analysis from the code and the board facts; no new measurement):

| Situation | Whole-controller pause (now) | Pause per motor |
|---|---|---|
| A read of M3 right after a stop, start or relative move of M4 | waits up to about 4 ms before its request (async plan S14) | no wait: **the only gain** (a command for M4 inside M3's pending read passed at 2 ms, 20 trials) |
| Two reads of different motors | take turns (one reply buffer) | the same |
| A frame for M4 while M3's read waits for its reply (asynchronous read) | M3's reply is discarded and read again (the frame can wipe it) | the same: that wait stays per controller |
| `turn` of M4, then a read of M3 | waits: `turn` sends the speed limit, a frame for the whole controller | the same |
| `go_to` of M4, then any frame | held about 4 ms (absolute move) | the same |
| Commands for any motors one after another | no wait | no wait |

So reading one motor while commanding the other works in both schemes, and commands never wait (except after an absolute move). The gain is at most
about 4 ms per read that happens to follow another motor's stop, start or relative move within 4 ms. Example: one task polls M3 every 23 ms, another
stops or starts M4 every 100 ms; about 1 command in 6 lands in front of a read, which costs about 0.3 ms per command on average. With blocking reads
that time is lost to the loop; with asynchronous reads it is only latency, because the wait yields.

Evidence for the safety of a pause per motor is already there: no lasting failure in 559 pairs of a command for one motor and a read or command for
the other, and 300 reads alternating with a stop for the other motor without one. A likely cost, not established: single zero replies (the next
read 20 ms later was right) appeared only next to a relative move of the other motor: 2 in 279 checked reads right after it (about 0.7 percent) and
1 in 30 reads with the move sent inside the read's window. Reads with no command before them (500), right after the speed limit (300), and the check
read after each pair of a move for one motor and a move for the other (200) gave none. Three events are thin evidence (roughly a 1 in 20 chance that
the grouping is luck), only the pause 0 was tested, and whether the whole-controller pause of about 4 ms already prevents them is unknown. With a pause per motor such reads would go
at pause 0, so this rate would apply; the zero-angle retry of the asynchronous read would catch them, a blocking read would return them. Settling it
would take about 300 checked reads of the other motor right after a move, at pause 0 and at 4 ms. No board test is needed to decide now; the
benefit is small. Recommendation: stay with the whole-controller pause; switch (a local change in the motor-controller object, fix plan R2) only if
a program with several motors shows reads waiting after other motors' commands, and measure it then with the stress script of the fix plan.

**A shorter cool-down for plain commands: rejected on the board.** 3 ticks (more than 1.5 ms) after a plain command drove the controller into
the zero-read state in 2 of 2 runs; the library has 6 ticks after every command (fix plan D-ZR32, hardware note C24). Not worth measuring
shorter lengths (Alex, 2026-12-21): the gain is at most about 1.5 ms of latency on a read right after a command.

## 2. Board tests that remain before the motor library counts as ready

Several motors controlled at once by concurrent tasks is a planned student use (Alex, 2026-12-20). The readiness questions (commands during and
right after the drive home, a stop during a relative move, the zero command near half a turn) were answered by `code_stage4d.py` M15 to M20 in runs 7
to 9 (bench log, section 3), and the first refactoring round built the answers into the library (fix plan, 5.7, D-ZR9 and D-ZR10). What is left is
the board run of the refactored library, by Alex on a power-cycled Nezha (fix plan, section 6, step 8):

1. `code_stage4c.py` E0 to E9: the library itself, including motors at different speeds at the same time, the asynchronous reads, and `go_home`
   (it now takes about 1 s, keeps the student zero, and `angle()` of the shaft at home reads `home_position()`). **Run once (2026-12-20, hardware
   note series S5): E0, E1, E2, E4, E5 pass, E6 and E7 are informative, E3, E8 and E9 failed twice, for two library defects (below). `go_home` passed
   (1.01 s, count 0, student zero consistent), the reads stayed right throughout. After the two fixes (below) it passed every experiment except E6
   (informative) and E7 (`go_to`'s speed, defect C), E3, E8 and E9 twice each.**
2. `code_stage4e.py`: the stress script (two motors, a poller each, random stops, 60 turns per motor). It fails on a wrong-motor value, a 0 from
   motor 2 (the zero-read state), a stalled turn or a read error, and it prints the retry count. The host model passes it with about 200 retries.
   **Passed twice on the board (2026-12-20, about 300 stops and about 220 retries each, speeds up to 100 percent in the second run).**
3. Optional: M5 of `code_stage4d.py` on the refactored library, to compare the loop capacity with the blocking baseline (async plan, G4).
4. Not needed any more: `turn` no longer depends on the poll interval (it compares the motor's own count with its target; host test with polls
   700 ms apart), and the second stress run included 100 percent.
5. Before "ready": a repeat of items 1 and 2 on the V 1.0.3 Nezha (everything so far ran on the V 1.0.2 board). Done on V 1.0.2 (2026-12-21,
   experiment log runs 10 and 11, with the library of 2026-12-21): `code_stage4c.py` E0 to E10 with E7 and E10 again, twice, all passing, and
   the stress script with 0 stray zeros; the probe `code_stage4g.py` answered the target speed questions (run 7).

### Defects found by the first run, and their state

The probes P1 to P4 (`code_stage4f.py`) and a second library run settled them on 2026-12-20 (experiment log
`Notes/hardware/EF05071_speed-and-arrival-log.md`, runs 1 and 2; hardware note C21 to C23).

| Defect | Cause on the board | State |
|---|---|---|
| A. Two `turn`s started together shared the last speed limit (E3) | The limit is one setting for the whole controller, also when a frame names a motor (P2), and a relative move takes the limit current at its frame and keeps it (P1); `turn` read its start angle between its limit and its move | **Fixed** (fix plan D-ZR19): read first, then limit and move back to back. Board: E3 passed twice |
| B. A `turn` could end before the shaft moved (E8, E9) | The first reads of a turn lay 3 to 11 tenths behind the start in 7 of 18 turns (P4); the sum of steps modulo one turn counted each as almost a full turn | **Fixed** (D-ZR20, D-ZR21): wait on the raw count, within 3 degrees of start plus the amount (end error on the board 0.6 degrees at most), polls back to back near the end. Board: E8 and E9 passed twice |
| D. The library of 2026-12-21 drove the controller into the zero-read state (runs 5 and 8 of the experiment log, about 2 minutes into `code_stage4c.py`) | A read cool-down of 3 ticks (more than 1.5 ms) after a plain command is too short after a stop of a turning shaft (hardware note C24) | **Fixed in code** (D-ZR32): 6 ticks after every command; the same order passed twice with it through a bench switch (deployment 9) and with the library itself (deployment 10, 26 of 26), and the stress script passed with 0 stray zeros (deployment 11) |
| C. Two `go_to`s at 30 and 80 percent ran at one speed (E7) | An absolute move ignores the speed limit and runs at about 1030 degrees per second (P3) | **Fixed** (D-ZR22): `go_to` is a relative move at its speed; `code_stage4c.py` E7 and E8 passed four times each (experiment log, runs 9 and 10) |

Where a result goes: a pass or a failure of 1 and 2 into the hardware note (status of the library) and the async plan (status); a failure also
reopens the part of the design that the failing check covers (fix plan, section 6, step 8). When all of 1 and 2 pass, this file keeps only
section 1.

## 3. Deferred: drop the zero-angle retry once the library is mature (Alex, 2026-12-21)

**Question.** An angle read whose reply is all zero bytes is made once more, and the second reply is accepted (`_MotorController.read`,
`retry_zero`; `read_blocking` does the same). Should this retry go, now that the library is hardened against the zero-read bug?

**What the retry catches.** Before the hardening, the board gave single stray zero replies (2 in 559 pairs of a command for one motor and a read
of the other; and a stop frame landing between a read request and its fetch wiped the reply). Today the pause after every command and the frame
count around every read keep both causes out: a disturbed read is discarded and made again before its bytes are looked at. So the retry guards
only against a cause that is not known yet.

**What it costs.** A count of exactly 0 is a real value: after power-on, and at the end of `go_home` (its wait polls the count down to 0). Each such
read costs one more read, about 7 to 10 ms. It also cannot tell a real 0 from the zero-read state: in that state the second reply is 0 too, and is
accepted. So it never detects the bug; at most it hides a single stray zero.

**Decision (for later).** Keep the retry until the library is mature; then drop it if the evidence allows. Evidence to collect first: a counter
of "first reply zero, second reply not zero" (a stray zero that the retry caught), printed by `code_stage4e.py` beside `retries`. If several
stress runs on both Nezhas show 0 such events, drop the retry and its counter (simpler code, and a real 0 costs one read). If any appear, keep it
and look for the cause.

