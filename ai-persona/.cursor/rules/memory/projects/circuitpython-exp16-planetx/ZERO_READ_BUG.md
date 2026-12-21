# Zero-read bug (Nezha V2 motor controller) — digest for a cold start

Status: `evidence-supported` (one Nezha V 1.0.3, one BPI-Bit-S2; first Nezha V 1.0.2 seen twice, 2026-12-11). Nothing `verified`; only Alex elevates a technical finding. Read this file first; it says what to read next.

**One paragraph.** After certain pairs of I2C frames to the motor controller (`0x10`), every angle and speed read returns 0 while the motors still obey; only switching the Nezha off and on clears it (a restart of the MCU board does not). Trigger: a command frame for motor p (move `0x70`, stop `0x5F`, start `0x60`) followed with no pause by a read of the same motor p (3 of 3 first-pair kills); the speed-limit frame and any pair that involves a second motor were harmless in 559 + 400 pairs (rare one-off lost replies). The pause that protects is of the order of a millisecond (failure rate down a factor 10 per 120 us; 0 to 250 us failed, 500 us passed 25 rounds). Separate harmless effect: a stop frame for the other motor that reaches the controller more than about 1.5 ms after a read request wipes that one reply to 0 (other commands untested late); a second request replaces the pending reply. `lib/planetx/motor.py` triggers the bug today (`turn` reads right after the move frame); the fix is designed, not applied. Alex's name for it: the zero-read bug.

## What to read, by question

| Question | Read | Size / note |
|---|---|---|
| Facts, conclusions C1 to C16, exact reproduction, every run with its command and outcome, statistics, hypotheses, library design | repo `Notes/hardware/EF05071_smart-brick-motor.md`, section "Board findings: the zero-read bug" | authoritative, self-contained, committed (after Alex stages it) |
| The fix and the first refactoring round: facts, rules, design (motor-controller object, asynchronous reads), work order, decisions D-ZR1 to D-ZR8 | repo `Notes/motor-zero-read-fix-plan.md`; deferred options and board revisits: `Notes/motor-zero-read-open-items.md`; review items T1 to T8: `Notes/motor-review-todo.md` | rewritten 2026-12-19 as the work plan |
| Run the experiments again | repo `scripts/nezha_zero_read_probe/` (`README.md`, `pacing_probe.py`, `probe_ctl.py`, `probe_host_dry_run.py`, `pause_tools_bench.py`) | needs the board and a Nezha power cycle per kill |
| Short domain statement | `concepts/nezha.md`, sections "Back-to-back I2C frames ..." and its 2026-12-16 refinement | a summary; the repo note has the counts |
| Claims with scope and date | `CONCLUSIONS.md` rows dated 2026-12-15 and 2026-12-16 (pacing row, pair tests, waiting-tools measurements) | long rows; do not read them first |
| What was done in which order, grants, board state | `SESSION_LOG.md` bullets "Board experiments run by the AI" and "Second series, 2026-12-15" | narrative; skip unless you need the order of events |
| Async read plan that the fix must fit | repo `Notes/motor-async-read-plan.md` | settled by the board runs |
| Board runs of the raw-frame bench `code_stage4d.py` (M0 to M20): method, code versions, results, hypotheses H1 to H10, next runs | repo `Notes/hardware/EF05071_bench-log.md`; raw logs in `Notes/hardware/logs/` | runs 1 to 9 on 2026-12-19 and 2026-12-20; no further bench run planned |
| Could a micro:bit with MakeCode reproduce it? why do vendor blocks not trigger it? | repo `scripts/nezha_zero_read_probe/MAKECODE.md` and hardware note C10 | vendor `readAngle`/`readSpeed` wait 4 ms BEFORE the request; the recipe sends raw I2C frames without it; not yet run on a micro:bit |
| Original local scripts | exp16 `ai-notes/2026-12-11_bare_i2c_reference/` (gitignored) | superseded by the committed copies; the first-series scripts are covered by the probe's `sweep` command |

Not worth reading: the serial logs of series S1 to S3 (not kept; the repo note holds the digested outcome of each run).

## Working rules that applied (Alex, 2026-12-15 and 2026-12-16)

- The agent writes to the board only inside an explicit grant. The second grant was 10 deployments; 8 are used (deployments: probe, `rot`, pair kinds, bench, pair engine, transient classification, varied moves, window controls). Ctrl-D over serial is not a write. The board runs the probe as `/code.py`; Alex's active `cpfiles.txt` line was not touched.
- Alex power-cycles the Nezha (BPI-Bit-S2 kept on USB power) when a run kills the reads; check with `reset` before a run (the canary prints `DEAD` if not).
- Test hygiene: rotate both motors `rot 3 1187 1` and `rot 4 1187 1` before pair tests; vary the amount and direction of moves; no hundreds of identical small forth-and-back moves; non-killing tests first in a life.
- Diminishing returns reached for: the gap bracket (0 to 1 ms), same-motor first-pair repeats, the window-boundary delay sweep. Do not redo them.

## State at 2026-12-16 and next

State 2026-12-20 (night): on the V 1.0.2 Nezha the refactored library ran on the board (AI under Alex's grant of 10 deployments, 4 used): the first `code_stage4c.py` run found two `turn` defects (shared speed limit; early end), probes `code_stage4f.py` settled their cause (concept `nezha.md`, speed-limit section), both fixed and passed (`code_stage4c.py` run 2, two `code_stage4e.py` stress runs, no zero-read state). Record: exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md`. Open: `go_to(speed=...)` has no effect (absolute moves ignore the limit), Alex's decision; a repeat on the V 1.0.3 Nezha.

State 2026-12-20 (evening): the refactoring round is implemented and host-tested (controller object, asynchronous reads, `go_home` keeps the student zero and holds the commands of its motor for 1 s, stress script `code_stage4e.py`); plan, decisions D-ZR11 to D-ZR18 and the status are in the repo's `Notes/motor-zero-read-fix-plan.md`. Committed as `63b283f`; the plan and notes are concluded (Status says so). Next: Alex's board run (`code_stage4c.py`, then `code_stage4e.py`, on a power-cycled Nezha).

State 2026-12-19 (night): the interim fix with blocking reads plus `go_home()` (the zero command as an awaited move) is in `lib/planetx/` (host-tested, committed in `10e9140`; the run-5/6 doc updates to `go_home`, `stop` and the path byte are not committed). Board runs 1 to 6 of `code_stage4d.py` are recorded in the bench log; M13 and M14 answered every board to-do. The pause stays `ticks_ms() + 6` (M14: a kill at 2.62 ms; `+ 5` would leave 0.3 ms margin). Next: the refactoring round of `Notes/motor-zero-read-fix-plan.md` section 6; then `code_stage4c.py` on the refactored library; the readiness tests of `Notes/motor-zero-read-open-items.md` section 2 ran in run 8 (2026-12-20): moves during the drive home are lost, so the round's `go_home` holds later commands of its motor until the drive ends (fix plan 5.7, D-ZR10); a stop halts `turn`; the jump splits at about +176 degrees and its first count near half a turn is wrong. Run 9 (M20, M19) settled the rest: `go_home` holds 1 s; the jump is capped, so `go_home` keeps the student zero from the count when it already counts from home. No further bench run is planned.
