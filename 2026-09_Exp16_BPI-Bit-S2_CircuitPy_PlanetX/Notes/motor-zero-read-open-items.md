# Motor reads: deferred options and the revisits that wait for board results

Companion of `Notes/motor-zero-read-fix-plan.md` (work plan of the first refactoring round, with its decisions) and `Notes/motor-async-read-plan.md`
(analysis and board experiments, with its decisions). This file keeps only what is still open: one deferred design option and the decisions
that wait for a board result. Remove an item when it is resolved and record the resolution in the plan it belongs to.

| Item | State |
|---|---|
| Last updated | 2026-12-19 |
| Board | `code_stage4d.py`: runs 1 and 2 on 2026-12-19 (experiment log `Notes/hardware/EF05071_bench-log.md`); pending (run 3): M10 and the revised M7; then Alex copies `code_stage4c.py` on the refactored library (fix plan, section 6, step 7). Code version of the `code_stage4d.py` run: commit `24733d4` (bench and library) |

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

1. **What the zero command (`0x1D`, `encoder_zero`) should be in the library.** On the board it drives the shaft home at up to about 640 degrees
   per second and the count ends at 0 after about 0.5 s (hardware note, C15); the vendor waits 1 s after it. Today `encoder_zero` returns at once
   and a read soon after it sees the moving count. Whether home is the power-on pose or a fixed pose of the motor is open (bench experiment
   M11, experiment log H5). **To do, Alex decides: keep it a plain command with a docstring that says it moves the shaft, or make it a move with a
   token like `go_to` (its wait: the count reaches 0); and its name.** The pause after an absolute move (`0x5D`) is settled (C14; fix plan R1).
2. **An absolute move when the count has grown over several turns.** The absolute move carries an angle of 0 to 359, the count keeps every turn.
   No source says whether the firmware goes to the nearest pose with that angle (from 1810 degrees, `go_zero` turns 10 degrees) or unwinds the
   whole count (it turns back 5 turns and 10 degrees); the vendor's frame layout with a shortest path suggests the first, and the vendor wiki lists
   travel "360° * N". It matters for `go_to`: its wait compares the angle within one turn, so with unwinding it would report arrival at the first
   pass while the shaft still turns. Test: `code_stage4d.py` experiment 10 (from 2 turns, from 5 turns and 10 degrees with each path byte, and from
   minus 5 turns and 10 degrees; it also shows which way each path byte turns). **To do: adjust `go_to` and its docstring if the result is
   "unwind".**
3. **The retry of an interrupted read** (async plan, B11 and gate G2 (iii)). On the board a retry 2 ms after a stop of the read motor, with the
   lost reply not fetched, killed the reads. The revised experiment 7 tries pauses of 8, 4 and 2 ms, with the lost reply fetched first or not.
   **To do: set the pause before a retry (and whether the read fetches the lost reply first) from its result; if no row is safe, a read whose
   window saw a command for its own motor waits the vendor's 4 ms or more, or switches to the fallback of the fix plan's section 5.4 (commands
   wait for a pending read; M2 showed they act anyway).**

Settled by evidence, no revisit: the vendor also waits 4 ms between two reads, but on the board reads with no gap were harmless (hundreds, idle and
with a motor turning); the vendor reads the firmware version with no wait at all, and the library never sends that request.
