# Motor reads: deferred options and the revisits that wait for board results

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: one deferred design option and the board to-dos. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-19 |
| Board | `code_stage4d.py`: runs 1 to 4 on 2026-12-19 (experiment log `Notes/hardware/EF05071_bench-log.md`, with the code version of each run); pending: M13 and M14 in one copy; then `code_stage4c.py` on the refactored library (fix plan, section 6, step 7) |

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

## 2. Board to-dos

1. **Path byte 3 of the absolute move** (`COUNTERCLOCKWISE` in `go_to`): it turned with the count falling once, but that was also the short way
   (hardware note, C16). `code_stage4d.py` M13 (b) tries two cases where falling is the long way. **To do: correct `_encode_path_to_byte` and its
   TODO if 3 does not force the direction.**
2. **A stop during `go_home`** (M13 (c)): the token expires either way; whether the shaft stops on its way is not known. **To do: say it in the
   `go_home` docstring once known.**
3. **The zero command after several turns** (M13 (a)): one board run says the turns are dropped (count 0, not a multiple of 3600; hardware note
   C15). M13 confirms it from 5.2 turns in both directions. **To do: if the turns are kept, correct `_wait_home` and the docstrings.**
4. **The pause after a command** (async plan S14, bench log H8): M14 tests 3.5, 3.0 and 2.5 ms after a command that lands inside a pending read of
   the same motor. **To do: if all three rows pass, the round uses `ticks_ms() + 5` instead of `+ 6`; otherwise `+ 6` stays.**
