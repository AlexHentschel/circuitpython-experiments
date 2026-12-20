# Motor reads: deferred options and the revisits that wait for board results

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: one deferred design option and the decisions
that wait for a board result. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-19 |
| Board | `code_stage4d.py` (M0 to M10) has not run; Alex copies it, then `code_stage4c.py` on the refactored library (fix plan, section 6, step 7) |

## 1. Deferred: a pause per motor

Alex expects gains with several motors from a pause per motor. One board fact limits them: the controller has one reply buffer for all motors (a
second read request before the fetch replaces the first reply, 60 of 60), so reads of different motors cannot share their 4 ms wait for the reply,
with any pause rule.

Where a pause per motor helps, and where not (analysis from the code and the board facts; no new measurement):

| Situation | Whole-controller pause (now) | Pause per motor |
|---|---|---|
| A read of M3 right after a stop, start or relative move of M4 | waits up to about 2 ms before its request | no wait: **the only gain** |
| Two reads of different motors | take turns (one reply buffer) | the same |
| A frame for M4 while M3's read waits for its reply (asynchronous read) | M3's reply is discarded and read again (the frame can wipe it) | the same: that wait stays per controller |
| `turn` of M4, then a read of M3 | waits: `turn` sends the speed limit, a frame for the whole controller | the same |
| `go_to` of M4, then any frame | held about 4 ms (absolute move) | the same |
| Commands for any motors one after another | no wait | no wait |

So reading one motor while commanding the other works in both schemes, and commands never wait (except after an absolute move). The gain is at most
about 2 ms per read that happens to follow another motor's stop, start or relative move within 2 ms. Example: one task polls M3 every 23 ms, another
stops or starts M4 every 100 ms; about 1 command in 12 lands in front of a read, which costs about 0.1 ms per command on average. With blocking reads
that time is lost to the loop; with asynchronous reads it is only latency, because the wait yields.

Evidence for the safety of a pause per motor is already there: no lasting failure in 559 pairs of a command for one motor and a read or command for
the other, and 300 reads alternating with a stop for the other motor without one. A likely cost, not established: single zero replies (the next
read 20 ms later was right) appeared only next to a relative move of the other motor: 2 in 279 checked reads right after it (about 0.7 percent) and
1 in 30 reads with the move sent inside the read's window. Reads with no command before them (500), right after the speed limit (300), and the check
read after each pair of a move for one motor and a move for the other (200) gave none. Three events are thin evidence (roughly a 1 in 20 chance that
the grouping is luck), only the pause 0 was tested, and whether the whole-controller pause of 1 to 2 ms already prevents them is unknown. With a pause per motor such reads would go
at pause 0, so this rate would apply; the zero-angle retry of the asynchronous read would catch them, a blocking read would return them. Settling it
would take about 300 checked reads of the other motor right after a move, at pause 0 and at 1 to 2 ms. No board test is needed to decide now; the
benefit is small. Recommendation: stay with the whole-controller pause; switch (a local change in the motor-controller object, fix plan R2) only if
a program with several motors shows reads waiting after other motors' commands, and measure it then with the stress script of the fix plan.

## 2. Revisits after the board run of `code_stage4d.py`

From the comparison with the vendor's MakeCode code (`pxt-nezha2` `main.ts`) and from questions no source answers:

1. **After an absolute move (`0x5D`)** the vendor busy-waits 4 ms before any next frame, commands included, with the comment "the wait cannot be
   deleted, and no other task may be inserted, otherwise there is a BUG". Decided (Alex, 2026-12-18): the library holds every frame about 4 ms after
   `0x5D` (`go_to`; a stop right after it waits up to about 5 ms), and the bench tests what the bug could be: `code_stage4d.py` experiment 8 sends
   a second frame 8, 4, 2, 1 or 0 ms after the absolute move (version, reads, stop, start, absolute moves; other motor and same motor) and checks
   both commands, the reply and the reads. **To do: revisit the 4 ms when experiment 8 reports.**
2. **After the zero command (`0x1D`)** the vendor waits 1 s (a yielding wait, probably until the shaft is back at its power-on pose). Decided (Alex,
   2026-12-18): reads wait about 4 ms after it (`encoder_zero`; commands do not wait), and the bench tests what happens without that wait:
   experiment 9 first records what the command does to the shaft and the count, then sends a second frame 8, 4, 2, 1 or 0 ms after it. **To do:
   revisit the 4 ms when experiment 9 reports.**
3. **An absolute move when the count has grown over several turns.** The absolute move carries an angle of 0 to 359, the count keeps every turn.
   No source says whether the firmware goes to the nearest pose with that angle (from 1810 degrees, `go_zero` turns 10 degrees) or unwinds the
   whole count (it turns back 5 turns and 10 degrees); the vendor's frame layout with a shortest path suggests the first, and the vendor wiki lists
   travel "360° * N". It matters for `go_to`: its wait compares the angle within one turn, so with unwinding it would report arrival at the first
   pass while the shaft still turns. Test: `code_stage4d.py` experiment 10 (from 2 turns, from 5 turns and 10 degrees with each path byte, and from
   minus 5 turns and 10 degrees; it also shows which way each path byte turns). **To do: adjust `go_to` and its docstring if the result is
   "unwind".**
4. **Settle time and gap bound** (async plan, gate G1 and decision D6): M0 measures the shortest reliable wait between request and reply and how long
   a reply stays valid. **To do: set the read's settle time (4 ms until then) and decide the gap bound.**
5. **Commands inside a read's window** (async plan, gate G2): M2 checks that such a command still acts. **To do: if it does not, switch to the
   fallback of the fix plan's section 5.4.**

Settled by evidence, no revisit: the vendor also waits 4 ms between two reads, but on the board reads with no gap were harmless (hundreds, idle and
with a motor turning); the vendor reads the firmware version with no wait at all, and the library never sends that request.
