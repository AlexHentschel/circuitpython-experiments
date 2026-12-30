# A `turn` right after an arrived fast move can hang: finding, fix options, decision record

Record of an edge case in `lib/planetx/motor.py` (`PlanetXSmartMotor`) found on the board on 2026-12-30, with the fix options discussed with
Alex, their trade-offs, the current recommendation and the plan to check it. Written so that a later session can resume without the chat.
Run-by-run evidence: `Notes/hardware/EF05071_speed-and-arrival-log.md`, section 2, rows 41 and 42 (raw logs named there).

## Status

| Item | State (2026-12-30) |
|---|---|
| Bug | confirmed on the board (Nezha firmware V 1.0.3), `evidence-supported` on one rig; not yet measured on V 1.0.2 |
| Library | unchanged (commit `a70e0ee`); no fix applied |
| Decision | Alex (2026-12-30): B plus C, C with `MotorError` beyond the tolerance (so T11.5's held-shaft decision of 2026-12-28 is reversed: a shaft held or blocked far from its target ends the turn with `MotorError`). Open: the two refinements under "Values proposed" (a longer window before the `MotorError`; the B window measured on the board first), and Alex's "apply" |
| Board budget | 42 of 48 granted deployments used (ledger, section 2 of the speed-and-arrival log) |
| Rig | BPI-Bit-S2 (UID `0740D10F1BE9`) on the Nezha with firmware V 1.0.3; motors C on M3, D on M4; button module J3, rainbow ring J2; M1, M2, J1, J4 empty; our own libraries on the board compiled to `.mpy` (no `.py` copies) |

## Symptom

`await motor.turn(...)` never returns. The shaft has finished its move and stands still, a few degrees short of the position the library
waits for. A student's program hangs at that line for ever; nothing raises.

Seen first in `code_stage4c.py` E9 of run 41 (V 1.0.3): M4 ran `turn(45, COUNTERCLOCKWISE, speed=100)` (arrived in 108 ms) and right after
it `turn(720, COUNTERCLOCKWISE, speed=30)`, which did not end within the bench's 12 s limit. The angle reads were alive (M3 finished 10 of 10
moves at the same time; M4's travel after the timeout matched the finished move within 2 degrees).

## Mechanism (from the code, confirmed by run 42)

Line numbers are those of commit `a70e0ee`.

1. `_wait_turned` (line 1031) polls the count until it is within `_ARRIVED` (30 tenths = 3 degrees, line 156) of the target, then the move
   counts as arrived. A fast short move reaches that window while the shaft still moves.
2. `_finish_move` (line 945) then clears `_may_move`: the shaft counts as standing at its target.
3. The next `turn` or `go_to` calls `_halt_and_read_tenths` (line 978). With `_may_move` False it reads the start count once, with no stop
   and no wait for stillness (line 988), and computes its target as that start plus the amount.
4. The Nezha ends a relative move (`0x70`) at the shaft's true position when the frame arrives plus the amount. The shaft is still moving
   after the start read (usually on, sometimes back), so its true start differs from the count the library read.
5. When that difference exceeds 3 degrees against the direction of the move, the shaft stops outside the arrival window. `_wait_turned`
   has no time limit and no exit for a shaft that has stopped, so it polls for ever.

The shortcut of step 3 is in the library since commit `176b2a4` (2026-12-21, then in a method `_arrived`); it is not new with the
refactoring of 2026-12-28. With it, E9 passed on V 1.0.3 once (run 22, 2026-12-22) and on V 1.0.2 in runs 29 and 35. E9 contains one such
transition per motor list, so a pass in a single E9 run says little: the case is intermittent.

`go_home` is out of scope for this record (Alex: a rare calibration operation).

## Board evidence: run 42 (`code_stage4c.py` E15, V 1.0.3, 2026-12-30 03:02)

E15 (added for this diagnosis) runs, per motor and direction, a block of 10 transitions `turn(45, speed=100)` then at once
`turn(720, speed=30)` in the same direction, after a spread turn of one turn plus 30 to 330 degrees. `_TurnRecorder` wraps
`motor_count_tenths` and `_wait_turned` of each motor object for the experiment (the library is unchanged) and prints the short turn's
arrival count, the long turn's start count and target, and the end count read 300 ms after the long turn; a turn that has not ended after
6 s is stopped and its last counts are printed. Then E9's two move lists run once more.

| Motor | Direction | Hung | Start count minus arrival count, in the move's direction | End count minus target, in the move's direction |
|---|---|---|---|---|
| M3 (motor C) | CW | 0 of 10 | -3.4 to +9.1 degrees | -2.2 to +1.9 degrees |
| M3 (motor C) | CCW | 2 of 10 | -4.4 to +7.2 degrees | -5.0 to +2.3 degrees |
| M4 (motor D) | CW | 3 of 10 | -3.7 to +7.8 degrees | -4.1 to +2.0 degrees |
| M4 (motor D) | CCW | 2 of 10 | -4.5 to +8.6 degrees | -4.5 to +2.0 degrees |

- 7 of 40 long turns hung; each stood still 3.1 to 5.0 degrees short of its target, its last counts all equal.
- E9's lists hung again on M4 (`turn(720, CCW, 30%)`, end count 4.2 degrees short).
- No hung turn overshot: all misses are on the short side, which fits a start count read while the shaft was still ahead of where the
  controller ended its previous move.
- Raw log: `Notes/hardware/logs/2026-12-30_03-02_code_stage4c_run42_E15_V103_mpy.txt`.

## Fix options

| Option | What changes | Cost | Covers | Notes from the discussion |
|---|---|---|---|---|
| A | Stop and wait for stillness before every `turn` and `go_to`, also after an arrived move (remove the shortcut of step 3) | every move pays it: about 25 to 30 ms from a resting shaft (one 20 ms quiet stretch plus the stop and reads), probably 50 to 100 ms right after a move (estimates, not measured); E10's 89 to 184 ms is the coast after a stop from full speed | this cause | reuses the settle path that passes E10 on the board; Alex: too costly, because the library cannot tell a move that follows another from one after a pause, so the cost applies to every move |
| B | After an arrived move, wait until the shaft stands still (20 ms with at most 0.2 degrees, the library's `_read_until_still`), without a stop frame; only when the previous move arrived less than 300 ms ago | about 20 to 60 ms for a move that follows an arrived move at once (estimate); nothing for a move after a pause | this cause | Alex likes it for the short overhead. Without the 300 ms condition every move after an arrived one pays one quiet stretch (20 to 30 ms), also after a long pause. The 300 ms is a guess: on V 1.0.2 the count was final 20 to 50 ms after the arrival (hardware note C23); V 1.0.3 is not measured. Risk: at the turning point of a swing back the shaft is briefly slow and could look still for 20 ms; C catches that case |
| C | A safety exit in `_wait_turned`: once the shaft has started (moved more than 1 degree), if the count stays still for a stillness window outside the 3-degree margin, end the wait: within a tolerance of the target the turn completes normally; beyond it, `MotorError` ("stopped N degrees before its target") | nothing on the normal path; the stillness window, only in the rare case | any cause of a wrong start count, and a shaft blocked halfway (raises instead of hanging) | Alex: likes it as a fallback and asked for a tolerant check of how far the shaft ended from its target, and for a stillness window lower than the first proposal of 200 ms |

### Values proposed for B plus C

| Value | Proposal | Reasoning |
|---|---|---|
| C: stillness window | 60 ms, measured in time; reads back to back while it runs | About 6 times the longest pause of a driven shaft at 8 percent or more (about 9 ms, E11 traces of run 13, hardware note C25; the library refuses speeds below 8 percent) and 3 times the library's own 20 ms stillness rule. The window is a time span from the first of the equal reads (as in `_read_until_still`), so a late poll can only make the exit later, never earlier. At the normal poll interval (`_POLL_MS` 29 ms plus about 7 to 10 ms per read, more when the other motor's reads hold the lock; 37 ms between reads in run 42) the exit would come only at the third or fourth read, 75 to 110 ms after the shaft stopped (Alex, 2026-12-30: the interval jitters, two polls can exceed 60 ms). Refinement (Alex's suggestion, as the wait already does near the end of a move): once the shaft has started and a read finds the count within 0.2 degrees of the previous one outside the arrival margin, the next reads follow at once (about 7 to 10 ms apart); then the exit comes 60 to 70 ms after the shaft stopped, on about 7 equal reads. While driven at 8 percent or more the shaft moves about 2 degrees or more between two polls, so this fast polling starts only at a real stop (or a held shaft) and ends at the first read that moved. A too-early exit is benign: C completes only within the tolerance, and B makes the next move wait for real stillness before its start read |
| C: tolerance | 10 degrees; beyond it stop, then `MotorError` | twice the largest miss seen (5.0 degrees) |
| C: window before the `MotorError` | 500 ms (`_START_LIMIT_MS`, the start check's limit), not 60 ms | proposed 2026-12-30 after Alex chose C: with 60 ms, a student's finger touching the shaft mid-move for a moment would end the turn with an error; the start check already gives a shaft 0.5 s to move, and the same span is a consistent "the shaft does not turn" rule. The 60 ms window stays for the exit within the tolerance, where an early exit is harmless |
| B: condition | the previous move arrived less than a time T ago; T = 300 ms in the first board run, then lowered to about twice the longest wait measured | the condition only decides which moves pay the wait: a move after T pays nothing, a move within T pays at least one 20 ms quiet stretch even if the shaft already rests. A T that is too short brings back a start count read while the shaft still moves; C then ends that move after 60 ms, so too short costs a rare 60 to 70 ms, never a hang. Board data: on V 1.0.2 the count was final 20 to 50 ms after the arrival (hardware note C23); V 1.0.3 not measured. In the board run every E15 transition starts its long turn at once, so B's printed wait is the arrival-to-rest time of each fast short move: the measurement for T |

### Interaction with an earlier decision: T11.5 of `Notes/motor-review-todo.md`

T11.5 ("no time limit once a move has started", found by code reading) proposed a stall check in `_wait_turned`; Alex pulled it back on
2026-12-28 (only confirmed wins with low added complexity): a held shaft makes the wait pause, and the move finishes once the shaft is let
go; reopen if a real program shows a stall that matters. Run 42 is such a real case, of a different kind: not a held shaft but a missed
arrival. Option C as first proposed would change the held-shaft behaviour: a shaft held for more than the stillness window would end the
turn (complete within the tolerance, `MotorError` beyond it), while the controller still drives the shaft once it is let go. Variant C'
keeps the 2026-12-28 behaviour: the stillness exit applies only within the tolerance; a shaft that stands still further from the target
keeps the wait running as today. A shaft held within 10 degrees of the target then completes the turn early, and the controller still
drives the shaft to its target once it is let go.

| Variant | Shaft still within 10 degrees of the target | Shaft still further away (held, blocked) |
|---|---|---|
| C | turn completes | stop, then `MotorError` (T11.5's stall check) |
| C' | turn completes | the wait goes on, as decided on 2026-12-28 |

### B compared with A (Alex's question, 2026-12-30)

B is A restricted in two ways: (1) it runs only when the previous move arrived less than T ago (A runs before every move); (2) it sends no
stop frame: it only waits until the shaft stands still, because after an arrived move the controller is finishing its own approach to the
target and the shaft comes to rest by itself (A's stop would freeze the shaft wherever it is). If the shaft does not come to rest within
the existing 1 s limit (`_SETTLE_LIMIT_MS`; for example turned by hand), B falls back to A: stop, wait for stillness, `MotorError` as today.

## Recommendation

Chosen by Alex: B plus C. Proposed values: B with T = 300 ms for the first board run, then about twice the longest measured wait; C with a
60 ms stillness window (reads back to back) for the exit within 10 degrees, and 500 ms before stop plus `MotorError` beyond 10 degrees. B
removes the cause at a small cost for back-to-back moves only; C ends every missed arrival of the kind seen in run 42 and turns a held or
blocked shaft into a `MotorError` instead of a wait without end. Not applied: waiting for Alex's "apply".

## Open questions and risks

- Does the shaft, while finishing a fast short move, pause for 20 ms or longer and then move on (the risk of B)? E15's extension below
  measures it.
- Is 300 ms long enough on V 1.0.3? E15 measures how long B waits.
- V 1.0.2: run E15 there too (the miss may only be rarer).
- After the fix, the student docstrings of `turn` and `go_to` must describe the new behaviour: today they say that a shaft held after it
  started is not noticed and the call waits until it is let go (lines 1301 to 1302 and 1369 at `a70e0ee`); with C a shaft that stands still
  more than 10 degrees from its target for 0.5 s stops the motor and raises `MotorError`. T11.5 of `Notes/motor-review-todo.md` closes with
  the fix; the "no timeout" decision of the fix plan still holds for a shaft that moves (long moves stay unlimited).
- The C exit must not fire during the start of a move (the shaft starts 6 to 114 ms after the frame): it applies only after the start check
  has seen the shaft move more than 1 degree.

## Plan once Alex says "apply"

1. Library (the stillness exit with back-to-back reads while its window runs, see "Values proposed"): `_finish_move` notes the tick of the arrival; `_halt_and_read_tenths` with `_may_move` False waits for stillness (no stop frame,
   no 1 s error limit) when that arrival was less than 300 ms ago; `_wait_turned` gets the C exit. New constants with docstrings below them.
2. Host tests on the controller model (`tests/test_planetx_zero_read_gate.py` `NezhaModel`): reproduce the hang (a start count read while
   the shaft still moves, the move ending more than 3 degrees short), which must then end within the tolerance; a shaft stopped halfway
   raises `MotorError`; a move after a pause sends no extra reads; a back-to-back move waits for stillness; the stillness exit comes no earlier than 60 ms after the first equal read, also when reads are delayed, and the reads in its window follow each other at once. Full suite must pass.
3. `code_stage4c.py` E15 also prints, per long turn, how long B waited, whether C ended the wait, and the longest pause of unchanged counts
   that was followed by more movement.
4. Board, V 1.0.3 (1 deployment): E15, E9, E10, E14. Pass: every turn ends, end minus target within about 1 degree, C never needed.
5. Board, V 1.0.2 (1 deployment, after Alex swaps the Nezha): the same run.
6. Then the open part of the pre-release board set: `code_stage4j.py` (small moves) on V 1.0.3 (1 deployment, Alex presses A).
7. Records: ledger rows, a decision row in `Notes/motor-zero-read-fix-plan.md`, a finding in `Notes/hardware/EF05071_smart-brick-motor.md`,
   this record updated to the outcome.

## Context: the rest of the pre-release board set (2026-12-30)

- The zero-angle retry stays for the release (Alex, 2026-12-30): run 36 had one real stray zero (ledger rows 34 to 40).
- V 1.0.2: stress, library checks and small moves passed (runs 34 to 39). V 1.0.3: stress passed (run 40); library checks failed only in
  E9 (run 41, this record); small moves not yet run.
