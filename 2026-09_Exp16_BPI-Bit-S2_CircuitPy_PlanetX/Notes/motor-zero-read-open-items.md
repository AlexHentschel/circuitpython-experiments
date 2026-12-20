# Motor reads: deferred options and the revisits that wait for board results

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: one deferred design option and the board tests that
must pass before the library counts as ready. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-20 |
| Board | `code_stage4d.py`: runs 1 to 8 on 2026-12-19 and 2026-12-20 (experiment log `Notes/hardware/EF05071_bench-log.md`, with the code version of each run); the read design needs no further bench run; the three readiness tests of section 2 ran in run 8 (M15 to M17); run 9 (M19, M20) settles two details of `go_home`; next on the library: `code_stage4c.py` on the refactored library (fix plan, section 6, step 8) |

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

Several motors controlled at once by concurrent tasks is a planned student use (Alex, 2026-12-20), so these had to be checked on the board before the
library is called ready. They ran as `code_stage4d.py` M15 (item 1), M16 (item 2) and M17 (item 3) in run 8 (bench log, section 3); items 1 and 3
leave one follow-up each for run 9. Each item names what the refactoring round must do with it.

1. **A command during the drive home.** A stop does not halt the drive home of the zero command (hardware note, C18). M15 (runs 7 and 8): a relative
   move and an absolute move of the same motor sent 100 ms into the drive were **lost**, 4 of 4 each; a second zero command had no visible effect; a
   start made the shaft pass home and stop 4 to 16 degrees beyond it, not turning, until a stop let the drive finish (3 of 3). The reads stayed alive
   (run 7's dead-reads report was most likely a lost move). **For the round:** `go_home` holds every later command for that motor (from any task)
   until the drive has ended, then sends it; the other motor is not held (a move of the other motor acts during the drive, M9). Open (run 9, M20): how
   long after the count reaches 0 a command still gets lost, which sets when the drive counts as ended. Until then the safe choice is to wait until
   the count has stayed within 3 degrees of 0 for about 200 ms, with a limit of about 1 s from the command (the vendor waits 1 s, hardware note C19).
   `lib/planetx/motor.py` keeps a TODO at `go_home`.

2. **A stop during a relative move** (Alex, 2026-12-20). M16 (run 8): a stop 300 ms into a relative move halted it in degrees, turns and seconds, both
   directions, at 30 and 100 percent, on both motors: **PASS, 24 of 24**. The shaft coasts on for 7 to 11 degrees at 30 percent and 23 to 41 degrees
   at 100 percent. **For the round:** the `stop` docstring states the coast; nothing else changes. Resolved.

3. **The edge of the zero command's jump at half a turn** (Alex, 2026-12-20: needed for a precise description in the hardware note and the driver).
   M17 (run 8, 18 trials): the split lies at about +176 degrees, not 180: poses from +176.1 degrees up jumped to the minus side and the shaft drove
   home clockwise, the long way (up to about 184 degrees); +175.9 still jumped to the plus side (hardware note, C17). Near half a turn the first count
   after the command was not the pose (-102, -162 or +157 degrees), so J read there is wrong and `go_home` would move the student's zero by up to
   about 80 degrees. Open (run 9, M19): whether only the first counts are wrong and the shaft still reaches home. **For the round:** the docstrings
   say "at most about half a turn; from just below half a turn, the long way"; `go_home` checks J against the next reads of the drive (a later count
   further from home than J means J was wrong) and then takes the pose as half a turn on the side the drive comes from (the error is then at most the
   pose's distance from half a turn; all 18 first reads from 176 to 184 degrees were off, M18's from 150 degrees were right, and M19 adds 170). M19
   confirms or replaces that rule.
