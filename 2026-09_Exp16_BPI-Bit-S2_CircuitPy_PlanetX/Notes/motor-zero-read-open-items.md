# Motor reads: deferred options and the revisits that wait for board results

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: one deferred design option and the board tests that
must pass before the library counts as ready. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-20 |
| Board | `code_stage4d.py`: runs 1 to 9 on 2026-12-19 and 2026-12-20 (experiment log `Notes/hardware/EF05071_bench-log.md`, with the code version of each run); no further bench run is planned except the optional M5 comparison; next on the library: `code_stage4c.py` and `code_stage4e.py` on the refactored library (section 2) |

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

## 2. Board tests that remain before the motor library counts as ready

Several motors controlled at once by concurrent tasks is a planned student use (Alex, 2026-12-20). The readiness questions (commands during and
right after the drive home, a stop during a relative move, the zero command near half a turn) were answered by `code_stage4d.py` M15 to M20 in runs 7
to 9 (bench log, section 3), and the first refactoring round built the answers into the library (fix plan, 5.7, D-ZR9 and D-ZR10). What is left is
the board run of the refactored library, by Alex on a power-cycled Nezha (fix plan, section 6, step 8):

1. `code_stage4c.py` E0 to E9: the library itself, including motors at different speeds at the same time, the asynchronous reads, and `go_home`
   (it now takes about 1 s, keeps the student zero, and `angle()` of the shaft at home reads `home_position()`).
2. `code_stage4e.py`: the stress script (two motors, a poller each, random stops, 60 turns per motor). It fails on a wrong-motor value, a 0 from
   motor 2 (the zero-read state), a stalled turn or a read error, and it prints the retry count. The host model passes it with about 200 retries.
3. Optional: M5 of `code_stage4d.py` on the refactored library, to compare the loop capacity with the blocking baseline (async plan, G4).
4. Not covered by either script: `turn` in degrees or turns at 100 percent speed while several tasks read at once (fix plan, section 8: a poll
   cycle longer than one turn's time, about 400 ms, would undercount). Test it only if a program needs full speed with many readers.

Where a result goes: a pass or a failure of 1 and 2 into the hardware note (status of the library) and the async plan (status); a failure also
reopens the part of the design that the failing check covers (fix plan, section 6, step 8). When all of 1 and 2 pass, this file keeps only
section 1.
