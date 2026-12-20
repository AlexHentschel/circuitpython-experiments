# Motor reads: deferred options and the revisits that wait for board results

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: one deferred design option and the board tests that
must pass before the library counts as ready. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-20 |
| Board | `code_stage4d.py`: runs 1 to 6 on 2026-12-19 (experiment log `Notes/hardware/EF05071_bench-log.md`, with the code version of each run); the read design needs no further bench run; next: `code_stage4c.py` on the refactored library (fix plan, section 6, step 8); the readiness tests of section 2 are implemented as `code_stage4d.py` M15 to M17 (with M18 for the fix plan's section 5.7), not run yet |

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

## 2. Board tests needed before the motor library counts as ready

Several motors controlled at once by concurrent tasks is a planned student use (Alex, 2026-12-20), so these must be checked on the board before the
library is called ready. They are implemented in `code_stage4d.py` as M15 (item 1), M16 (item 2) and M17 (item 3), with raw frames and no risk to
the reads; not run yet.

1. **A command during the drive home.** A stop does not halt the drive home of the zero command (hardware note, C18), so `go_home()`'s token
   expires while the shaft goes on home. Not known: whether a relative move, an absolute move, a start or a second zero command of the same motor
   acts during the drive, or is ignored like the stop. It decides what `go_home`, `turn`, `go_to` and `start` must promise when another task
   commands the motor while `go_home` waits; `lib/planetx/motor.py` keeps a TODO at `go_home`. M15: from +150 or -150 degrees the zero
   command, 100 ms later a 90 degree relative move, an absolute move to 90, a start or a second zero command (and a control without), then
   the count every 100 ms for 2.5 s; 2 trials each (M3, M4). Run 7 (bench log, M15): a relative move and an absolute move during the drive were
   **lost** (2 of 2 each); a start ended the drive 3.6 degrees past home without turning the shaft, and the reads were (most likely) dead right
   after (1 of 1). The second zero command was not reached. If this holds, the library must not send any command for a motor while its drive
   home runs: `go_home` would hold every later command for that motor until the drive ends (at most about 0.5 s), or the commands would be lost.
2. **A stop during a relative move.** A stop halts a running `start` and an absolute move (C18), but was never checked during a relative move
   `0x70`, which is the library's `turn` in degrees, turns and seconds. A stop is the student's way to end a move early, so it must work there
   (Alex, 2026-12-20: to be measured). M16: for each unit (720 degrees, 3 turns, 3 s), both directions, at 30 and 100 percent, on M3 and on M4
   (24 trials), a relative move, a stop about 300 ms in, then the count every 50 ms for 1 s. Halted: the count changed by at most 1 degree over
   the last 150 ms and the shaft turned less than half of the move. PASS only if every move was halted.
3. **The edge of the zero command's jump at exactly half a turn** (Alex, 2026-12-20: needed for a precise description in the hardware note and
   the driver). The count jumps into -180 to +180 degrees (C17), but which side a pose exactly 180 degrees from home lands on, and so which way
   the shaft then turns, was never measured. M17: from home (after a zero command, so the count is measured from home) one relative move of
   176 to 184 degrees, count rising or falling (18 trials, M3 and M4 alternating); the count actually reached, then the zero command, its first
   count and the direction of the drive. The motor's stated accuracy is 3 degrees, so the reached counts scatter around each target and the
   reached count, not the target, is what each trial is judged by.
