# Session Log — circuitpython-exp16-planetx

Per-project session memory for **exp16** (BPI-Bit-S2 CircuitPython + PlanetX, LightTower PoC). Behavioral/process: `../../universal/`. Domain: `../../concepts/`. Roster: `../_INDEX.md`.

**Archive**: 314 entries dated 2026-09-20 to 2026-12-10 (all entries older than 2026-12-11) moved verbatim, in their original order, to `SESSION_LOG.archive.md` on 2026-12-16 (memory-maintenance cycle 2026-12-16), so this file reads in one call. Search there for older dates.

## 2026-12-21 — `go_to` rebuilt as a relative move; polling 29 ms / 50 ms; power-on probe written (board disconnected)

- [project:circuitpython-exp16-planetx] Alex decided (agreeing with the AI's case): `go_to` = start read, then target speed and relative move
  `0x70` at `speed` (default 100), no kept angle, no `0x5D` path (D-ZR22); `_poll_ms` 29, back to back below `_NEAR_MS` = 50 ms (D-ZR21).
  0x77/0x5D frame docs rewritten to the current state (port byte ignored; 0x5D has no speed). New probe `code_stage4g.py` (P5 target speed after
  power-on, marker 37, runs A/B/C; P6 other frames) + `tests/test_code_stage4g.py`. Tests 1489. Not on the board yet.
- Record: exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md` section 6 items 1 to 6 (item 5: Alex's "skip unchanged 0x77" outlook,
  AI recommends deciding after P5 run C; item 6: moving-start hazard, remedy is Alex's call); fix plan D-ZR21, D-ZR22, risks.
- Later the same day: `0x5D` hold logic removed from the library, its frame entry keeps a 4 ms warning; evidence refs in `motor.py` name the
  file (D-ZR24). Zero-angle retry: deferred "drop when mature" item (open items section 3). Log section 6: item 5 rewritten (Alex: build the
  0x77 skip regardless of run C; rules a to e), item 6 settle design (motion token, stop, two equal reads, superseded = expired). Tests 1488.
- Design round 2 (log section 6, items 5 to 8; V6): stop at construction, motion token starts expired; settle polls back to back, still =
  <= 2 tenths over 20 ms, ~80 ms expected (estimate from M16 coast); cut-off 1 s -> AI recommends RuntimeError; `wait_for_halt(timeout)`
  proposed, async `set_zero` and token property deferred; try/except benchmark planned; `code_stage4g.py` P6 gained a reads case.
- Built (host-tested, 1499 tests; nothing on the board; Alex committed `880150a` before): read cool-down reframed and renamed
  (`_COOLDOWN_TICKS`); stop at construction; settle (`_start_count`, `_read_until_still`); `wait_for_halt`; `MotorError`; 0x77 skip
  (`_MotorController.target_speed`); `stray_zeros`; E10 in `code_stage4c.py`; `code_bench_try.py`; `code_stage4g.py` P7 (empty ports).
  Test harness: `motor_on(at_rest=True)` and the `nezha` fixture's `construct_at_rest` hide the construction stop from older tests.
  Decisions D-ZR25 to D-ZR30. Next: four deployments (log status row).
- Board round (deployment 5, 09:57): run 5 of `code_stage4c.py`: first E0-E10 pass all PASS (E10 settle 123-180 ms); E10 repeat FAIL
  (wait_for_halt still after 44-52 ms, M4 turns time out) -> suspected dead reads; paused for Alex's power-cycle. Log ledger row 5, raw log
  `Notes/hardware/logs/2026-12-21_09-57_code_stage4c_run5.txt`. Note: a CIRCUITPY drive that does not mount needed a replug (serial worked).
- Deployment 6 (stress) PASS, stray zeros 2 (the zero retry still does work). Deployment 7 (`code_stage4g.py`) runs A, B: P6 no frame but 0x77
  changes the target speed (hardware note C23 (5)); P7 empty ports 0/0. Alex: optimize at once -> `_FORGETS_TARGET_SPEED` removed (D-ZR29),
  1500 tests. New WORKING_STYLE card: announce watched runs beforehand. Next: run C, deployment 8 (watched E10), deployment 9 (bench).
- Run C: power-on target speed = 100 percent (counts reset to 0) -> 0x77 doc entry in `motor.py`, hardware note C23 (7). Bench: button-C wait
  (`AUTORUN_WAIT_FOR`, Alex's idea) and diagnostic `LONG_COOLDOWN_ALWAYS` (monkeypatches `_MotorController._stamp`, library unchanged).
  Deployment 8: dead reads confirmed (E8 step 8, go_to = stop + back-to-back reads after a SECONDS turn); Alex watched: shafts still turn in the
  dead state. Deployment 9 (6 ticks after every command): 26/26 PASS -> [project] short 3-tick cool-down likely causes the dead state
  (evidence-supported, 1 run each way); open items defect D; D-ZR31 under review, Alex decides. 1502 tests. 9 of 10 deployments used.
- Alex: 6 ticks, no 1.5/2.5 ms probe (diminishing returns); +10 deployments (limit 20, against rapid-fire deploys). Built D-ZR32 (one
  `_COOLDOWN_TICKS` = 6, `_request_open` and bench switch removed; hardware note C24); 1500 tests. Deployments 10 (4c x2: 26/26 PASS),
  11 (stress PASS, 0 stray zeros), 12 (`try` +0.6 us, raise 1.2 ms). Coast docs: "up to about 0.2 s" (settle 91-195 ms). Open list: log
  section 6 item 9 (V1-V4, Nezha-off OSError, empty-port turn hangs = decision for Alex). 12 of 20 used.
- E11 built (low-speed traces, Alex's speeds 1/2/4/7/11) + `scripts/analysis/e11_traces.py`; deployment 13: 20-ms quiet window false-still
  at 1-2 % (6/20 driven) and 0.6 deg early once (1/20 stops) -> recommend `_STILL_MS` 50 (hardware note C25, log item 10). start(1) stalls
  M3. MakeCode waits an estimated time (no hang on empty port) -> proposed start check (no 1 deg move in 0.5 s -> MotorError). 1502 tests.
- Alex agreed the start check -> built (D-ZR33: `_STARTED_TENTHS` 10, `_START_LIMIT_MS` 500, stop then MotorError; `_wait_turned` takes
  `start`), E12 in 4c; 1507 tests, mutation-checked. Deployment 14: empty ports raise after 578-613 ms; turn(30, speed=1) completes on M3
  (0x70 at 1 % turns, start(1) did not); full order PASS. Still open with Alex: `_STILL_MS` 50 and the hands-on script. 14 of 20 used.
- Alex asked for a manual low-speed bench (5 % cut-off in view): `code_stage4h.py` (20 settings start/turn(360) x 1-10 %, A/B select, C go,
  D stop, RESULT lines) + `tests/test_code_stage4h.py`; 1509 tests. Deployment 15 failed on a nested f-string (runtime TypeError on
  CircuitPython; recorded in concepts/circuitpython-runtime-language.md), 16 runs; serial captured from 12:07 for Alex's run. 16 of 20 used.
- Run 16 (Alex by hand) analysed: start fails on M4 up to 5 % (14/21 at 1 %, 1/3 at 5 %, 0/4 at 6 %), M3 only at 1 %; turn never failed
  1-4 %, ~9 deg/s per % but jerky at 1-2 %. Hardware note C26, log item 11 (cut-off: one or two minimums, raise vs clamp = Alex).
- Alex: uniform lowest speed; E13 (50 starts/motor at 5-8 %, start delay) built + tested; motors swapped M3<->M4 by Alex. Deployment 17:
  not started 36/100 at 5 %, 3/100 at 6, 0 at 7 and 8; mostly counterclockwise; weak motor followed the swap (motor, not port; C27).
  AI recommends 8 %; value + raise-vs-clamp open for Alex. 1511 tests. 17 of 20 used.
- Alex: 8 % for now, ValueError below. Built D-ZR34 (`_MIN_SPEED` 8, `_check_speed(speed, stop_allowed)`; start(0) still stops; turn/go_to
  at 0 raise = AI detail); benches E11/E13/4h swap `motor._check_speed` for a 0..100 check (restored after); E12 checks speed 7. 1514 tests,
  mutation-checked. Deployment 18: E12 PASS on the board. 18 of 20 used.
- Alex agreed the speed-0 detail; +10 deployments (limit 30). Stillness window: with 8 % min, driven quiet stretches <= 9 ms -> AI now
  recommends keeping 20 ms (only a coast tail of 0.6 deg can be missed); log item 10 updated.
- Alex agreed: keep 20 ms -> D-ZR35; reasoning in the `_STILL_MS` comment of `motor.py`, log item 10, hardware note C25, persona
  concepts/nezha.md (low-speed refinement). 1514 tests.
- Alex asked for the hands-on tests one at a time. New `code_stage4i.py` (construction retried with A after a failure, for the Nezha-off
  test; steps 1-4 = V2 on M3, 5-6 = V3 on M4 at 20 %) + `tests/test_code_stage4i.py`; stale "speed 1" clause dropped from `turn` doc.
  1517 tests. Deployment 19 (manifest d19) waits for Alex to switch the Nezha off.
- Alex asked (his explicit grant for this file) to list every motor script in `.vscode/cpfiles.txt`: 4c, 4c_autorun (+4c pair), 4d,
  4e, 4f, 4g (+4f pair), 4h, 4i, `code_bench_try.py`, each with a 2-3 line description; only 4i active (4c commented: two active /code.py).
- Deployment 19 (17:33, `code_stage4i.py`, Nezha off): `RESULT construct attempt 1: RuntimeError: No pull up found on SDA or SCL` (not OSError:
  the library docs claim OSError -> fix pending, Alex not yet asked); Nezha on + A -> cyan 1 (construct ok, by Alex's eye; its line was lost: no
  capture ran). Lesson: serial output printed while no capture runs is lost -> keep a capture running across every human-wait step. Alex asked to
  repeat with capture: plan Ctrl-C + Ctrl-D (`scratchpad/ctrl_cd_capture.py --interrupt`, not a deployment) after his "off".
- Run 19 repeat (22:31, Ctrl-C + Ctrl-D, captured `scratchpad/run19e.txt`): Nezha off -> RuntimeError again (2 of 2); on + A -> ok.
  V2 PASS (evidence-supported, M3, V 1.0.2): 14 turns (1 turn at 30 %, 2 turns at 100 %, both directions) all within 0.5 deg by count;
  Alex by eye: flag back on the mark within a few degrees every time, no accumulating error. Notes not yet written (after V3).
- V3 gentle (deployment 20, V3 moved to M3 at Alex's request: the weaker motor): fingertip brake slowed M3 to ~15-25 deg/s for ~0.3 s,
  turn completed -0.5 deg, no catch-up (6.4 s vs 6.0). Alex: "borderline, the motor is quite strong" (vendor: stall torque >= 29 Ncm;
  heat/blocking/voltage protection claimed, no details). V1 added (deployment 21): steps 7-13 go_home/turn 170/120/-170 + dial PDF
  (`scratchpad/dial_v1.pdf`), 14-15 go_home with a 100 ms poller (host model: a concurrent reader delays `_read_jump` -> wrong jump, open).
- V1 by eye (NOT logged: capture had lapsed): count = true angle (170 -> 170 on the dial, 4x); home = fixed pose (thin marks on body and disk);
  go_home overshoots 3-4 deg arriving CCW (from +side), ~1 deg arriving CW; later turns keep the offset. Open: does the count show the
  overshoot? Repeat 7-15 requested with capture `scratchpad/run21b.txt` (50 min from 23:41).
- V1 repeat logged (2026-12-22 00:00): count true; jump short 8.4-13.1 deg; count 0.0 after each go_home while the shaft stops 0-3 deg
  from the marks (by eye); poller did not change the jump on the board (host-model artifact, cause open). Recorded: hardware note C28,
  log ledger 19-21 + status + section 5 + item 9, fix plan D-ZR36 (comment fixes: RuntimeError at bus open; jump ~9 deg short at 120),
  raw logs in `Notes/hardware/logs/`, `scripts/analysis/dial_v1.py`. 1518 tests. Board: 21 of 30 deployments.
- Alex corrected: the home is the SAME marked pose on every motor (his run-4 "different homes" were left-over poses) -> fixed in motor.py
  (go_home doc, 0x1D frame), hardware note C15/C28, bench log M12 reading + note, persona nezha.md.
- V4 (Nezha V 1.0.3, deployments 22-24): library checks all PASS (E6 INFO), stress PASS 0 stray zeros, E13 0/400 failed even at 5 %
  (V 1.0.2: 36/100 at 5 %) with the same motors -> low-speed start weakness needs motor AND V 1.0.2 controller. Hardware note C29.
  Open for Alex (log item 9): drop the zero retry? (AI: later, after one more stress run each); limit per firmware? (AI: keep uniform 8 %).
- Alex agreed both -> D-ZR37 (zero retry stays until final, then one more stress run per Nezha), D-ZR38 (uniform 8 %). Run 25 (E13 1-4 %
  on V 1.0.3, Alex's question): failures shifted, not removed (M4 17/50 at 1 %, 0 at 4 %). Recorded C29 (4), ledger 25. 25 of 30 used.
- 2026-12-22: Alex committed everything as `a00cd0d` ("tentative first stable version of asynchronous motor library; still requires human
  polishing and refactoring"): "Good work." Board disconnected, rig powered down. Resume point: Alex's review and refinement of the library;
  the zero retry goes once the library is final (D-ZR37: one more stress run per Nezha first); label the motors before any further board run.
- Phase transition (2026-12-22): Alex asked for a consolidation and cleaning round over every record of the PlanetX motor, the Nezha and
  their experiments, in a NEW chat (same persona). Handoff prompt prepared here. Scope and rules: CONTEXT.md resumption point 2026-12-22.
- Alex chose the two-length read cool-down (D-ZR31; reads are frequent, and the wait before a request is when a read can be disturbed):
  3 ticks after a plain command, 6 after a command while a read request is open (`_request_open`); built, 1500 tests; board check = stress run.

## 2026-12-20 (night) — the AI ran the board (grant: 10 deployments, 4 used); `turn` fixed; stress passes

- [project:circuitpython-exp16-planetx] Alex's first library run (`code_stage4c.py`, Nezha V 1.0.2, a different board from the V 1.0.3 one)
  failed E3, E8, E9. Probe `code_stage4f.py` (new, autonomous, P1 to P4) showed: the speed limit is one controller setting, a relative move takes it
  at its frame, an absolute move ignores it; turns start with readings up to 11 tenths behind the start. Fixes in `lib/planetx/motor.py`: `turn`
  reads first, then limit and move back to back (D-ZR19); `_wait_turned` on the cumulative count with polls back to back near the end (Alex's
  idea; D-ZR20, D-ZR21). Board: `code_stage4c.py` run 2 (new `code_stage4c_autorun.py`, `AUTORUN`) passed all but E6/E7; `code_stage4e.py`
  passed twice (second with 100 percent). Tests 1478 (`tests/test_code_stage4f.py` new; model gained `move_limits`, `behind_after_move`).
- Record: exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md` (ledger, runs, list V1 to V4 for Alex, open questions); hardware note S6, C22,
  C23; raw logs `Notes/hardware/logs/2026-12-20_*`. Open for Alex: `go_to(speed=...)` no effect (D-ZR22), D-ZR19 to D-ZR23 review.
- Board left with `code_stage4e.py` as `/code.py` and an extra `/code_stage4c.py`. A host program typed into the REPL after run 1, so the next
  copy did not start `code.py` (one Ctrl-D fixed it; `concepts/tooling-on-device.md`).

## 2026-12-20 (late) — notes consolidated after commit `63b283f`; handoff to a fresh chat (phase transition)

- [project:circuitpython-exp16-planetx] Alex committed the refactoring round as `63b283f` and deleted the two raw run-8/run-9 output files
  (content is in `Notes/hardware/logs/`). Notes consolidated: hardware note C20 (every MakeCode wait explained; vendor `Nezha_V2.py` defects,
  incl. negative angles read 169.6 degrees off; about 9 deg/s per percent from M16), bench log section 5 item 5 (four optional candidate tests,
  none needed), status lines updated. Uncommitted: those note edits plus the two deletions. Next: Alex's board run of `code_stage4c.py`, then
  `code_stage4e.py`; a fresh chat onboards from a `/handoff-exec-prompt` block.
- Fix plan concluded at Alex's request (Status "Concluded", test count 1471, open risks added: `turn` at 100 percent with many readers, first `go_home` zero error);
  open items section 2 gained item 4 and the routing of results. Files: exp16 `Notes/motor-zero-read-fix-plan.md`, `Notes/motor-zero-read-open-items.md`.

## 2026-12-20 — first refactoring round implemented (steps 1 to 7); board run (step 8) is Alex's

- [project:circuitpython-exp16-planetx] repo changes on `alex/PlanetX-motor`, uncommitted after Alex's commit `d485f8f`: `lib/planetx/motor.py`
  (`_MotorController`: pause stamps, frame counter, reader lock, hold of `go_home`; asynchronous reads; `go_home` keeps the student zero and returns
  1 s after its command; `home_position()`; review items T1 to T4), generic `i2c.py`, `ports.py`, `code_stage4e.py` (new stress script), benches
  `code_stage4.py` / `4c` / `4d` adapted to `await`, tests (1471 passed; `tests/test_planetx_zero_read_gate.py` has the controller model, a
  virtual-time loop and the stress run), notes updated (fix plan status and decisions D-ZR11 to D-ZR18, async plan, hardware note, open items,
  review todo T1 to T8 removed). Host-tested only; nothing of it has run on the board.
- Decisions by the AI under Alex's grant, all in the fix plan's decisions table: the two seam tests of a pause per motor were removed with the
  seam (D-ZR11, the one plan-adjacent test removal: check it); fixed request frames per motor (D-ZR12); a `turn` / `go_to` / `go_home` that lost the
  motor while waiting returns its token without sending (D-ZR13); held commands of `go_home` are kept as copies and sent by `go_home` (D-ZR15).
- Watch on the board: `_wait_delta` counts travel modulo one turn per poll, so a poll cycle that grows under contention (several readers share one
  reply buffer) could undercount at 100 percent speed; `code_stage4e.py` stays at 70 percent or less on purpose.
- Mutation checks of the new tests ran on a copy of `motor.py`; see `universal/MONITORING.md` (mutation loop incident).

## 2026-12-20 — refactoring round handed off to a new chat (phase transition)

- Bench work is done (runs 1 to 9); the first refactoring round of exp16 `Notes/motor-zero-read-fix-plan.md` (section 6, steps 1 to 7; step 8 is
  Alex's board run) starts in a fresh chat from a `/handoff-exec-prompt` block. Plan state at handoff: decisions D-ZR1 to D-ZR10 (D-ZR10 decided
  by the AI under Alex's details grant, open for his end review); host tests 1443 passed; the run-7 to run-9 note and comment updates were
  uncommitted at handoff (Alex commits). The planning chat does not execute the round.

## 2026-12-20 — run 9 (M19, M20): moves lost until 200-400 ms after arrival; the jump is capped, not the pose

- [project:circuitpython-exp16-planetx] `evidence-supported`, one Nezha: M20: arrival (count within 3°) 267-290 ms after `0x1D` from 150°; a move
  0-200 ms after arrival lost 16/16, from 400 ms acted 8/8, so `go_home` returns and holds later commands until 1 s after the command (D-ZR10).
  M19: shaft rests ~40 ms; value during the rest capped at +157.0..+157.2 / -162.4 (once -160.9), on the minus side near half a turn often first
  ~-102 for 17-40 ms; then the count runs right to 0; a second `0x1D` at rest finds home 24/24 (H9 reading a holds). Split per motor, not sharp
  (M3 minus from +175.9; M4 plus up to +177.7, minus from +176.7).
- Correction of the run-8 entry: the 0-6.7° M18 difference is an error of the jump, not a real frame offset (M12 by eye + M19 cap). Rule for
  `go_home` (fix plan 5.7): d = C wrapped to the jump's side when the count already counts from home (exact), else d = J (largest early read;
  error a few degrees, up to ~22° beyond 155°). MONITORING entry written.
- Updated: log `Notes/hardware/logs/2026-12-20_02-48_code_stage4d_run9.txt`, bench log (row 9, M17/M18 readings, M19/M20, H9/H10, section 5:
  no further bench run; optional dial test), hardware note digest, C15, C17, C18, consequences, not-tested, open questions; open items section 2
  (all answered, round actions); fix plan 5.7, step 3, step 8, D-ZR10, risks; async plan B14 and table; `motor.py` comments and `go_home` docstring
  (wait about 0.5 s before the next move); bench M18 comment. Tests 1443 passed. Alex's question "is go_home more restrictive": answered yes, with
  the first-read point narrowed to far from home.

## 2026-12-20 — run 8 (M15 to M18): readiness tests answered; run-7 kill was a false alarm; M19, M20 prepared

- [project:circuitpython-exp16-planetx] `evidence-supported`, one Nezha: M16 PASS 24/24 (stop halts `0x70` in degrees, turns, seconds; coast 7-11°
  at 30 %, 23-41° at 100 %, more on M3). M15: moves during the drive home lost 4/4 each over runs 7-8; start parks the shaft 4-16° past home,
  not turning, until a stop lets the drive finish; reads alive. Run 7's "dead reads" = the end-of-trial turn lost in that resumed drive (old
  `alive` saw count 0). M17: split at about +176° (+175.9 plus side, +176.1 minus); near half a turn the drive is clockwise; the first count
  after `0x1D` there is NOT the pose (-102/-162/+157° clusters, 18/18; later counts fit a drive from the pose: reading (a), unverified, H9).
  M18: reads 1-8 ms after `0x1D` alive 24/24 and constant across delays (no motion); jump vs wrapped count differs 0-6.7° (a real frame offset,
  not motion), so J - C at the normal pause is exact to <0.3° except near half a turn.
- Recorded: log `Notes/hardware/logs/2026-12-20_01-48_code_stage4d_run8.txt`; bench log (runs table reordered, M15-M20 results, H9, H10,
  run 9 plan); hardware note digest, C15, C17, C18 (rewritten), C19 (1 s explained), not-tested and open questions; open items section 2
  (all three answered, round actions); fix plan 5.7 (hold later commands of the motor until the drive ends; J fallback near half a turn),
  D-ZR10 (AI, under the details grant); async plan B14 and table; `motor.py` comments/docstrings (stop coast, go_home loses moves, split);
  test model loses commands during the drive and splits at +1760 (1443 passed).
- Bench `code_stage4d.py` (uncommitted): M19 (dense trace near half a turn + second zero at rest) and M20 (move 0-800 ms after arrival);
  host smoke `scratchpad/smoke/smoke_m19.py` with a post-arrival tail passes both ways. The final `RESULTS` line's `M15=ERROR` came from bus
  errors while the Nezha was off (Alex did not copy them); the bench did not restart across that power cycle (prepare turned 200°, not 3 turns).

## 2026-12-20 — run 7 (M15 partial): commands during the drive home are lost; start then likely killed the reads

- Hypothesis (unverified, told Alex): MakeCode's 1 s pause after "set servo to zero" exists because commands during the drive home are lost;
  its `basic.pause` still lets other fibers send. A session-only local job (05:00 2026-12-20, Alex chose local over cloud: GitHub not connected,
  branch unpushed) investigates every unexplained MakeCode wait into `ai-notes/2026-12-20_makecode-oddities/NOTES.md`; if the session ended, redo
  it on request.

- [project:circuitpython-exp16-planetx] `evidence-supported`, small n: relative and absolute moves 100 ms into the drive home were lost (2/2
  each); a start ended the drive 3.6° past home without turning, then reads at 0 (1/1, dead vs motor-at-0 not separable: old `alive` stopped at
  motor 3). Library consequence pending: `go_home` must hold later commands until the drive ends, or they are lost.
- Bench patched (uncommitted): `alive` reports both motors, speeds, version; M15 start case last, step probes after each trial. Log copied as
  `Notes/hardware/logs/2026-12-20_01-43_code_stage4d_run7.txt`. Next: run 8 = M16, M17, M15, power cycle, M18.

## 2026-12-20 — home kept in the background (plan); bench M15 to M18 prepared

- Alex decided (D-ZR9, fix plan 5.7): `go_zero` = student zero; `go_home` keeps the student zero (shift `_zero_offset` by J - C); new
  `home_position()` (student angle of home, `None` before `go_home`; stale after a Nezha power cycle). Reason: home never unwinds turns and differs
  per motor; MakeCode's reset of the relative zero is unintuitive. Told Alex: `go_zero` does not unwind turns either (nearest pose).
- `code_stage4d.py` M15 (command during drive home), M16 (stop during `turn`, PASS/FAIL), M17 (±180 edge), M18 (jump read at 1 to 8 ms, can
  kill; precision of keeping the student zero). Host smoke: `scratchpad/smoke/smoke_m15.py` (fake with drive home, TURNS/SECONDS modes). Bench log,
  open items, async plan, `motor.py` TODO updated. Awaiting run 7 from Alex.

## 2026-12-20 — motor notes consolidated; angle-count maintainer comment; readiness tests recorded

- Later the same day: readiness tests gained (c) the ±180° edge of the zero-command jump and a design for (b) stop during `turn` (open items
  section 2). Alex's "only two origins" claim checked: holds for the raw count (power-on pose, then home; no other known opcode sets it), but
  the power-on pose is recoverable in software (old = new + C − J, error = degrees turned before the read). Hardware note C17 extended, new C19:
  MakeCode (`pxt-nezha2` `1f37a92026cc`) exposes both frames unannounced via "absolute angular value"/"rotate at angle"; "set servo to zero"
  also zeroes the relative offset; no block moves to the relative zero. `motor.py` maintainer comment gained the two-origins bullet.

- Alex: consolidate findings so nothing must be re-derived from logs; add a maintainer comment on the motor's count; record "a command during
  the drive home" as a must-test before the library is ready (several motors under concurrent tasks is a planned student use).
- Verified against the board data and told Alex: two parts of their remembered count description were reversed or imprecise. The count grows
  CLOCKWISE (not counterclockwise), and before the first `0x1D` it counts from the Nezha power-on pose (not from home). The normalization edge
  at exactly ±180 is unmeasured.
- Repo: hardware note gains C17 (count) and C18 (what a stop halts: `0x60` run and `0x5D` move yes, drive home no, `0x70` unchecked), digest
  and C15 corrected (M9's stop "acted" was wrong), hypotheses and open questions cleaned; bench log hypotheses collapsed to outcomes, method gains
  kill-order/wear/host-check, next runs = readiness tests; async plan section 5 replaced by a decisions table pointing to the bench log, stale
  U1/B2/B14/status fixed; fix plan status, R7, 5.4 (no fallback), D-ZR7, risks, step 7; open items section 2 now = two readiness tests.
  `motor.py`: maintainer comment on the count (reference-frame block), TODOs at `go_home` and `stop`. Tests 1443 passed.

## 2026-12-19 (night) — board runs 5 and 6 (M13, M14) recorded

- Logs copied to exp16 `Notes/hardware/logs/2026-12-19_23-04_code_stage4d_run5.txt` and `..._23-12_..._run6.txt` (verified identical to Alex's).
- [project:circuitpython-exp16-planetx] `evidence-supported`: `0x1D` drops counted turns (5/5), ignores a stop during the drive home (2/2 at
  100 ms, plus M9's 10); path byte 3 forces falling (4/4). M14: 3.5 ms 60/60, 3.0 ms 114/114, 2.5 ms 40/41 (kill at 2.62 ms, run 5, seed 38417;
  run 6 seed 23 all pass). Decision (mine, autonomy on details; Alex may overrule): keep `ticks_ms() + 6`; `+ 5` is 0.3 ms above a seen kill
  for at most 1 ms latency. Further narrowing flagged as diminishing returns.
- Repo: bench log (runs 5/6, M13/M14 sections, H8 not adopted, next runs), hardware note C13/C15/C16 and digest, async plan B11/S14/U6/G2,
  fix plan R1/5.5/step 7/D-ZR2 (stale "interim still 4 ms after 0x1D" removed), open items section 2 answered. `lib/planetx/motor.py`:
  path-byte TODOs closed, `go_home`/`stop` docstrings say a stop does not halt the drive home, new TODO (a move during the drive home).
  Test model: a stop leaves the drive home running; stop test asserts the shaft still arrives. Host tests 1443 passed.

## 2026-12-20 — Nezha V2 internals via its USB-C port: R1 nothing enumerates; vendor pin diagram found (no board change)

- Notes (gitignored): exp16 `ai-notes/2026-12-20_nezha-internals-usb/INDEX.md` (setup with versions, run log R1/R2, findings, watcher
  `scripts/usb_watch.py`). Alex's rule: the AI installs nothing; it proposes trustworthy tools with install lines (SETUP § Tools on demand).
- R1 (read-only: ioreg, system_profiler, pyusb, dfu-util, kernel log): no Nezha USB device. Vendor wiki: "Type-C charging port"; pin diagram:
  motor jacks RX/TX/VCC/GND (recorded in `concepts/nezha.md`). `PythonVEs/circuitpython-firmware` is a firmware folder, not a venv; esptool 5.1.0
  lives in `PythonVEs/MicroControllers`. MCU identity open (ESP unlikely, reasoning only). R2 (known data cable, switch, button-held power-up)
  waits for Alex.
- R2/R3 done same day: C-to-C gives no power (Type-C attach not implemented); USB-A powered + switch on + charging → nothing enumerates. Alex:
  "the USB-C does not seem to reach any MCU". USB route closed; next options: case photos, or the motor-UART sniffing plan.

## 2026-12-19 — motor-port link reverse engineering: evidence, research, plan (no hardware touched)

- Alex asked whether the Nezha ↔ PlanetX motor link (WRO: UART on M1–M4) can be sniffed and decoded. Notes (gitignored): exp16
  `ai-notes/2026-12-19_motor-uart-sniffing/INDEX.md` (evidence E1–E11, hypotheses H-U1–H-U5, web digest, plan v1.0 with gates and estimates).
- Findings: no published motor-side protocol, teardown or chip (EN + CN searches); breakout motor output 6.4–8.4 V (WRO spec) → a jack conductor
  likely carries battery voltage. **Safety rule (Alex): he meters every jack conductor before any MCU pin is connected.**
- Recommended: Phase 0 meter → Pico/Pico 2 as logic analyzer (μLA + PulseView) with I2C + motor lines captured together, stimuli from the
  BPI-Bit-S2 → one capture session answers whether the zero-read bug sits in the breakout firmware; go/no-go before direct drive. Awaiting Alex.

## 2026-12-19 — records synced (Alex: "make sure all records are up to date")

- Repo: async plan status/S14 note, fix plan step 7, open items (board status + to-do 4: M14 decides +5 vs +6), hardware note S4 range, bench
  log (intro C1–C16, section order, M14 stub, next-run item), bench header pointer. Persona: `ZERO_READ_BUG.md` read table + state, `CONTEXT.md`
  resumption point. Uncommitted since `7fe38c2`.

## 2026-12-19 — bench M14 (pause of ~3 ms) added; `go_home` name confirmed by Alex

- `code_stage4d.py` M14: rows 3.5/3.0/2.5 ms (30/60/30 trials), blocks of 6 trials per motor (Alex: alternating every trial could hide a
  build-up), stop/start alternate, random 90–270° wear moves at each motor switch (seed printed, `_M14_SEED`). Smoke: safe fake passes; a
  fake killing below 2.8 ms reports row 2500, trial 1. Plan + decision rule in bench log next-runs item 3. Next: Alex runs M13 then M14.

## 2026-12-19 — run 4 (M12) confirms the fixed home; `encoder_zero` → awaited `go_home()`; M13 added

- M12 log (commit `7fe38c2`): pointer returned home every round; Alex: motors swapped keep their own homes (home stored in the motor); Nezha
  power-off reads as stop button D. Bench bug fixed: M12 counted rounds on I2C errors.
- Alex decided: zero command = move with token, ends when count reaches 0. Implemented `go_home()` in `lib/planetx/motor.py` (`_wait_home` on
  the unwrapped count; plain pause after 0x1D; `_zero_offset` = 0), docstrings/TODOs updated (0x1D, path bytes 1/2, multi-turn), tests: model
  drives home at 7 tenths/ms, 4 new tests (1443 pass), `code_stage4c.py` E8 uses go_home. Name proposals given; `go_home` used pending Alex.
- M13 (no risk): 0x1D after ±5.2 turns (count 0 vs 18000), path byte 3 long-way cases, stop during homing. H8 (3 ms pause, M2 12 trials) logged.
- Notes: bench log run 4 + M12/M13/H8; hardware note C15; open items section 2 = board to-dos; fix plan, review todo, async plan names.

## 2026-12-19 — bench M12 (zero command by eye) added at Alex's request

- Alex remembers MakeCode's zero going to the power-on pose, against M11. `code_stage4d.py` M12: pointer on M3, 4 rounds over Nezha power cycles
  (BPI stays on USB, no Ctrl-D; module-level `_m12_state`), offsets +135/-90/+60 deg; end-of-experiment alive check skipped for M11/M12 (may end at
  count 0). Host smoke passed. Bench log: M12 section, H5 row, next runs.

## 2026-12-19 — board run 3 (commit `4bf5c03`): board round of `code_stage4d.py` complete

- M11 ×3 lives: 0x1D homes the shaft the short way to a FIXED home (not power-on pose); 4/4 next-life predictions within 0.8–9°. M10: absolute
  move = nearest, never unwinds; path 2 = count rising. Revised M7: pause decides, not the fetch — 1.86 ms killed, ≥3.7 ms passed 40/40.
- Decided (my call, recorded as async plan S14): pause after every command `ticks_ms()+6` (~4 ms, vendor value) in the async round; interim keeps +2.
- Recorded: bench log (run 3 row, M7/M10/M11 tables, H3 refuted, H5 supported), hardware note C13/C15/C16 + digest + consequences, async plan,
  fix plan R1/D-ZR2/5.5 (TODOs to close), open items (only encoder_zero decision left), log copy `Notes/hardware/logs/…_run3.txt`.

## 2026-12-19 — bench M11 (zero command's home) added; H7 (shorter 0x5D hold) logged

- `code_stage4d.py` M11: first experiment after each Nezha power cycle, no `prepare`, not in the run order (bench stays on 11). Per motor: zero at
  count 0 (fixed home ⇒ moves), 100° dir 2 then zero ([0,360) rule), turn Y and leave; next life's step-1 jump must ≈ the left count under a
  fixed home. Host smoke passed. Bench log: M11 section, H5 decider, H7 thesis, run-3 plan.

## 2026-12-19 — board run 2 (M7, M8, M9) recorded; experiment log created

- New: exp16 `Notes/hardware/EF05071_bench-log.md` (method, runs, per-experiment results, H1–H6, next runs) and `Notes/hardware/logs/` (both raw
  logs, local paths stripped); hardware note S4 table replaced by a pointer; C13 (2 of 2 lives), C14 (0x5D→0x5D same motor 1 ms kills, 2 ms ok),
  C15 (0x1D drives the shaft home ~0.5 s, reads alive at 0 ms). Fix plan R1/D-ZR2: hold after 0x5D confirmed, 0x1D gets the plain pause. Open
  items: new item 1 (encoder_zero semantics, Alex decides). Run 3 pending: M10 + revised M7 (needs a commit, then one copy).

## 2026-12-19 — board: first full `code_stage4d.py` run; retry path killed the reads; M7 revised, M10 fixed

- Log: exp16 `Notes/2026-12-19_20-11_code_stage4d_output.md` (Alex's file, untracked). G2 (i) and (ii) passed (M2: every command in the window
  acts; M3: unread requests harmless); **G2 (iii) failed**: M7 "stop M3" — request M3, 2 ms, stop M3, no fetch, ≥2 ms, request M3 → dead
  reads. M8/M9 started dead (no result). M10 bench bug (missing final tolerance check after 3 moves from count ~204800). M5 baseline recorded.
- Recorded: hardware note C12, C13, S4-M1..M7/M10 rows, digest bullet; async plan B10–B12, U2/U3/U5/U6, G2, G4, 4.2 note; open-items item 4.
- `code_stage4d.py`: M7 rewritten (stop/start M3 × pause 8/4/2 ms × lost reply fetched or not; logs real pause; skips the known killer row),
  M10 `_m10_move_to_count` fixed (4 moves, follow time from distance, final tolerance check). Host smoke (scratch fake) passed; 1444 tests pass.
- Slip: a splice anchor removed M8/M9; restored from HEAD (file was unmodified since `24733d4`) — and one `git show ... > file` with a wrong
  path truncated the file before the correct restore. Lesson: check function list after any range splice; run `git show` to a temp file first.

## 2026-12-19 — board: `code_stage4d.py` M0 ran (settle sweep); results recorded

- Reply ready ~2 ms after the request (3 ms while turning), valid ≥100 ms, holds the angle at request time; early fetch → 0 or a wrong
  nonzero value, no lasting harm. Blocking read costs 7.2 ms (wire ~3.1 ms, not 1.3). Recorded: hardware note C11 + S4-M0; async plan B5, B9,
  S12 (no gap bound), S13 (settle 4 ms); open-items revisit removed. Unexplained: busy-wait of 10/6 ms ran ~20.3 ms at rest only. Next: M1 onward.

## 2026-12-19 — committed as `24733d4` (Alex); `code_stage4d.py` board run next

- Alex committed the interim fix, bench, tests and notes as `24733d4`: the code version of the coming `code_stage4d.py` run (recorded in the
  open-items status). Fix plan 5.2 now specifies the maintainer comment on whole-controller vs per-motor pause (Alex's wording; uncommitted).

## 2026-12-19 — first refactoring round fully decided; notes consolidated (no code changed)

- Alex: async reads decided (later projects orchestrate several motors); students write `await motor.angle()` (tokens imply awaited calls; "should
  have been clear from my initial task"); no dead-reads detection in the student library (a zero is legitimate, timeouts fight other code);
  3 interferences per read; I may correct the other session's notes and should keep notes correct, consolidated, low in bloat.
- His parallel session's `Notes/motor-review-todo.md` (T1–T8): T6–T8 reverse my interim design: pause logic out of `I2CDevice` into a
  motor-specific object, every wait in a coroutine yields. Decided autonomously: wrapper `_MotorController` in `motor.py`, module dict keyed by
  bus and address; no channels; plain methods stay plain (hold after `0x5D` waited out blocking, at most about 5 ms); fallback if commands in a read
  window do not act (bench M2): plain commands wait for the pending fetch.
- `Notes/motor-zero-read-fix-plan.md` rewritten as the round's work plan (facts F1–F13 with F6 timing fixed, rules R1–R8, design, work order,
  decisions D-ZR1–D-ZR8); async plan status/4.1/4.3/gates/decisions updated; open-items cut to the deferred per-motor pause and the board
  revisits; hardware note's library status and consequences updated; todo T6–T8 carry the decisions.

## 2026-12-19 — second board copy agreed (`code_stage4c.py` after `code_stage4d.py`)

- Alex agreed: after the `code_stage4d.py` run he power-cycles the Nezha, copies `code_stage4c.py` (library bench, E0–E9) and sends its log; the
  check of the fix. Its raw frames use `PlanetXSmartMotor._send`, so the fix covers them. Recorded in `Notes/motor-zero-read-open-items.md`
  (sections 1 and 6) and the async plan's board row. Still open for Alex: LightTower motor usage (decides async), `await motor.angle()` for
  students, editing the other session's fix plan / hardware note.

## 2026-12-18 — per-motor pause analysed; experiment M10 (absolute move after many turns) added (host only, uncommitted)

- Per-motor pause: only gain is the up-to-2 ms wait of a read right after another motor's stop / start / relative move; reply wait, `turn`
  (sends the global speed limit) and `go_to` (4 ms hold) gain nothing; safety evidence already sufficient (559 cross-motor pairs, RW 300); likely cost,
  not established: single zeros only next to the other motor's relative move (2/279 right after, 1/30 inside the window; 0 in ~1000 controls; ~1-in-20 luck; pause 0 only). Recommended: stay whole-controller; no board test needed. In `Notes/motor-zero-read-open-items.md` section 2.
- Alex's question: does `go_zero` from 1810 degrees unwind 5 turns or turn 10 degrees? No source settles it (web search: vendor wiki only says
  travel "360° * N"; frame carries 0..359 plus a path byte, which suggests nearest). New `code_stage4d.py` M10 (run order after M6; also shows the
  path-byte directions); TODO beside `_wait_student` (its within-one-turn compare would end early if the firmware unwinds).

## 2026-12-18 — long pauses after `0x5D` / `0x1D`, bench experiments M8 / M9, read bound decided (host only, uncommitted)

- Alex: add the vendor's 4 ms after the absolute move and after the zero command, but test both and keep a revisit to-do. Library: `command(...,
  pause_ms, hold)`; `_DeviceState.quiet_until` holds every frame (`go_to`: `pause_ms=5, hold=True`); `encoder_zero` `pause_ms=5`; a new stamp never
  shortens a running pause; stamps start "passed" (fixes a false wait near the counter wrap). Tests 1444 passed.
- `code_stage4d.py`: `Wire.write(guard=False)` for the frame under test; M8 (second frame 8..0 ms after `0x5D`, 8 kinds, checks both effects) and
  M9 (what `0x1D` does, then second frames); run order 0 1 3 4 5 6 2 7 8 9. Host fake (scratch, motor sign bug of the fake fixed) ran every cell up
  to the deliberate last kill; M0–M7 regression unchanged.
- Read bound (Alex): no endless retries; 3 interferences shared by both phases, or about 50 ms per read; chosen when the asynchronous read is
  written. Recorded in the open-items file, the async plan section 4.3, and a maintainer comment in `PlanetXSmartMotor._read_into`.

## 2026-12-18 — zero-read fix with blocking reads implemented in `lib/planetx/` (host only, uncommitted); open-items file

- Alex: fix the blocking reads now; start with one pause per controller but make per-motor simple; he copies the bench once (plus one fix copy).
- `lib/planetx/i2c.py`: `I2CDevice.command(data, channel=0)` stamps a `_DeviceState` shared per address on the `I2CBus`
  (`ports.py` `_device_states`); `write_then_read` sleeps the rest of the pause first. Clock `supervisor.ticks_ms`, host fallback
  `time.monotonic_ns`; stamp `+2` ticks, mask 2**29. Channel 0 = whole device; a new channel inherits the whole-device stamp.
  `motor.py`: every frame via `command`; `_channel = 0` (set `port.index` for per-motor; the speed limit always uses 0).
- Tests `tests/test_planetx_zero_read_gate.py` (25, a `NezhaModel` on a virtual clock): on the unfixed library 19 fail and `turn` / `go_to`
  hang (dead reads); suite 1441 passed. Not run on the board; dead-read detection (fix plan step 5) not built.
- New repo file `Notes/motor-zero-read-open-items.md`: decisions, open questions (per-motor pause, async questions, the unbounded cool-down wait,
  `0x5D` / `0x1D` from the vendor comparison), the known errors in the fix plan and hardware note, next steps. Fixed the misattributed vendor
  BUG comment in the hardware note's hypotheses and in `../../concepts/nezha.md` (Alex asked).
- Told Alex (open): one reply buffer means reads cannot share their 4 ms reply wait; a per-motor pause saves only the up-to-2 ms wait.

## 2026-12-18 — read design explained to Alex: retry vs fail; gap found in the cool-down wait (nothing edited)

- Explained: before the request a command only extends the cool-down wait (never a failure); after the request any frame on the controller
  discards that attempt (retry, cool-down first); `RuntimeError` after 3 interrupted attempts; all scoped per controller, readers serialized.
- Gap (`[project:circuitpython-exp16-planetx]`, design finding, unverified until implemented): the cool-down loop in the async plan's read
  pseudo-code (`Notes/motor-async-read-plan.md` section 4.2, same in the fix plan 5.3) has no bound, so commands more often than every ~2 ms
  starve a read forever instead of raising. Proposed to Alex: a time bound (e.g. 50 ms) with the same error; awaiting his answer.

## 2026-12-18 — vendor MakeCode waits compared with our plan as sets of frame pairs (analysis only; board not touched)

- Alex: assume the MakeCode blocks are debugged; compare where the vendor waits (M_E) with where our plan waits (M_cp). Notes, pinned vendor
  source and script: exp16 `ai-notes/2026-12-18_makecode-wait-sets/`. Domain summary: `../../concepts/nezha.md` "Vendor wait map".
- Result: agreement on command-then-read (per controller, any motor) and the 4 ms settle; vendor-only: 4 ms after `0x5D` before any frame (its BUG
  comment; no board data, recommended to adopt and test) and read-after-read (over-cautious, board evidence); async-only: frames in the read window
  (decided by the board run); ours-only: the version read. Lengths: ours about 1 ms vs vendor 4 ms, board-backed only for `0x70`/`0x5F`/`0x60`.
- Fixed in `Notes/motor-async-read-plan.md` section 2.1: it placed the vendor's BUG comment at the read wait; it is at the `0x5D` wait. The hardware
  note's hypotheses paragraph has the same misattribution (other session's file; reported).

## 2026-12-18 — async-read merge verified; bench `code_stage4d.py` repaired (no `lib/` change, board not touched, uncommitted)

- The 2026-12-16 merge (plan, bench) was already committed in `a43a148`; this session's edits on top are uncommitted. Host pytest 1416 passed.
- `code_stage4d.py`: the stop button during M5 left its spinner, ticker and library pollers running for the rest of the session (host check: 3
  tasks alive after stop) and could let a library read follow the stop frame; now `Bench.tasks`, cancelled by `Rig.on_stop` before the stop frames
  and in M5's `finally`. M7 runs every case at 2 ms before any at 1 ms (killers last). Two wrong texts fixed (M0 "10 ms", `_MIN_COOLDOWN_US`
  comment). Host fake-controller smoke (scratch, not kept): all eight pass; cool-down off still kills M4.
- New finding about the other session's documents (reported, not edited): the hardware note's "Consequences for the library" still says per-motor
  cool-down, speed-limit frame exempt, wait also before commands; the fix plan says per controller, limit frame included, reads only. Its host model
  wipes a reply only for a command later than 1.5 ms after the request, while the board wiped at 1 ms (start of frame).

## 2026-12-18 — BPI-Bit-S2 pin table checked; board knowledge moved to concepts (no code changed, board not touched)

- The pin table in `lib/planetx/ports.py` (comment block "Pin names used in this file") checked against CircuitPython's
  `bpi_bit_s2/pins.c` (main = tag 10.3.0) and `Notes/bpi_bit_v2_goldfinger.jpg`: all ten rows correct. The full board pin map now lives
  in `../../concepts/bpi-bit-s2.md` (Alex: the three-way `Pn` / `board.IOn` / GPIO naming "has caught me a few times already too").
  The `Pn` standard is `../../concepts/microbit-compat.md`; the PlanetX / Nezha V2 map is `../../concepts/planetx-nezha.md`.

## 2026-12-16 — async-read plan merged with the zero-read fix plan; bench `code_stage4d.py` revised (no `lib/` change, board not touched, uncommitted)

- `Notes/motor-async-read-plan.md` rewritten: board facts B1–B8 from the zero-read runs, one merged read design with the fix plan (per-controller cool-down stamp, frame counter, reader lock; the retry of an interrupted read needs the cool-down), gates and decisions re-checked (open: D1–D3, D5, D6).
- `code_stage4d.py` (M0–M7, run order 0 1 3 4 5 6 2 7): `Wire` keeps 3 ms between a command and the next read request; `prepare()` and `alive()` guard against dead reads; M2 rewritten (delays 0–3 ms, effect checks); M7 new (interrupted read and retry). Host-smoked against a fake controller that models the bug; never run on the board.
- Findings about the other session's fix plan (not edited, reported to Alex): it says M5 runs `turn` (it only polls `angle()`); M0 and M6 are not "fine" (command then read without a pause); its "later than 1.5 ms" timing is ambiguous (start vs end of the command frame); the zero-angle retry is missing from its pseudo-code; old M0–M6 numbering.
- Alex asked for a handoff prompt for a cold session; Alex does not read the plan: replies to them must not cite plan sections or IDs, stay minimal, and flag diminishing returns.

## 2026-12-15 — motor reads: analysis of an asynchronous read (plan only, no code changed, board not touched)

- Alex's question: the 4 ms blocking settle in `I2CDevice.write_then_read` blocks the loop and any stop; would a read that returns value plus token fix it; can reads overlap across motors, with commands, with motion.
- Result: `Notes/motor-async-read-plan.md` (exp16 repo, untracked, self-contained plan log with status block, options R0–R6, experiments M0–M6, gates G1–G4, decisions D1–D4). Reference commit `e504b06`; a parallel chat refactors `motor.py`.
- Main findings (all `[calc]`/`unverified` until M0–M5): one read costs about 5.5 ms; the real cost is duty cycle (`turn` polls every 20 ms: 22 % blocked per motor, 86 % at four); stop-latency gain of async is only about 3–4 ms next to the 10 ms button poll; commands must not wait for reads (else `stop()` becomes async), so a read must detect a frame sent in its gap via a per-controller write counter, and readers need a lock among themselves; a read must not call `_acquire`; the token is redundant with `None`, so the plan recommends internal retry (R4).
- Alex's correction (same day): the cost to weigh is lost capacity on a single-core, single-thread CPU, not stop latency. The plan now splits a read into recoverable settle wait (about 4 ms, 73 %) and unrecoverable wire and Python time, with capacity tables for 1, 2 and 4 polling tasks (section 2.3).
- Cheaper alternatives to try first: shorter measured settle (R0) and adaptive polling in `turn`/`go_to` (R1: sleep until arrival is possible). Known board fact: a 20 ms settle also reads correctly, and reads during a move worked.
- Open: D1–D4 for Alex; next is board experiments M0–M3 (settle sweep, reply buffer, command in the gap, unread reply).

## 2026-12-11 — motor test bench, shared Nezha2 I2C bus, hardware notes (all uncommitted; nothing run on the board)

State at the end of the session. Repo: exp16, branch `alex/PlanetX-motor`. Host tests 1407 pass; a host simulator of the motor bus runs `code_stage4c.py` cleanly. Nothing was deployed.

- **Alex's requirement: different motors must turn at different speeds at the same time; test it early.** Risk: `turn` and `go_to` send the speed limit with opcode `0x77` to port 0, which is a global setting in the MakeCode source (`pxt-nezha2` `main.ts`, read 2026-12-11), then `0x70` / `0x5D`; `start` carries its own speed in `0x60` and is not affected. Unknown: whether a later `0x77` changes a move already running, and whether the firmware accepts port 0 or a motor number in these frames. MakeCode `nezhaV2.move` returns without sending when `speed <= 0` or `value <= 0`, otherwise sends `0x77`, `0x70`, then waits an estimated time on the host (turns `value × 360000 / (speed × 9) + 500` ms, degrees `value × 1000 / (speed × 9) + 500` ms, seconds `value × 1000` ms); our `turn` polls the encoder instead. Claims are in `CONCLUSIONS.md` (rows dated 2026-12-11).
- **`code_stage4c.py` (exp16, untracked): motor test bench, two motors on M3 and M4, experiments E0 to E9** (rest readings; `start` calibration giving k in deg/s per percent; two `start` speeds; two `turn` speeds with `gather`; a staggered leak test; raw per-motor `0x77`; raw port-0 start and stop; stop one motor while the other runs plus `go_to`; one-motor `go_to` path byte, TURNS, SECONDS and `encoder_zero`; independent `turn` sequences). Controls: C (blue) runs the shown experiment, D (red) stops everything and ends it, A / B select previous / next. The matrix shows the experiment digit and then a verdict icon, the ring shows a progress bar; each experiment prints `RESULT E<n> <verdict>: ...`. At start it prints the I2C scan (`0x10` expected). Choices to keep: `encoder_zero` is judged on the firmware angle (`_firmware_degrees()`), because the library clears its zero mark in the same call; the stop button cancels the experiment task and stops every motor. **Next step: Alex runs it with two motors and sends the serial log.** `.vscode/cpfiles.txt` now has `code_stage4c.py -> /code.py` (Alex's edit) while the `code_stage4b.py -> /code.py` line is still active.
- **Hardware fact (Alex, 2026-12-11): on the PlanetX button module red is D and blue is C.** The wiki text does not state it. `lib/planetx/button.py` docstrings and the README name C blue / D red.
- **`Notes/hardware/` (exp16 repo): AI-targeted hardware notes**, `README.md` (index, source tags, Nezha2 port table) plus `EF05017_push-button.md`, `EF05001_light-sensor.md`, `EF05015_rainbow-ring.md`, `EF05071_smart-brick-motor.md`. Sources: the ElecFreaks wiki pages and the vendor `PlanetX_MicroPython` files. Found while writing: the vendor MicroPython lux formula differs from the MakeCode one below raw 200 (our library follows MakeCode); 100 % in the `0x77` frame encodes 900 while the wiki's no-load speed is 750 deg/s (E1 measures it). Tooling: the subagent web-fetch failed on the wiki's TLS chain; plain `curl` worked, as did `raw.githubusercontent.com`.
- **Shared Nezha2 I2C bus: implemented (design agreed with Alex).**
  - `Nezha2.I2C` (`I2CBus(scl, sda, frequency=100000)`, `lib/planetx/ports.py`; the board passes its wiring, `Nezha2` passes `board.IO19` and `board.IO20` with the source comment; Alex's design) is a low-level service object with an explicit two-step lifecycle (also Alex's design): creating it records the pins only, `init()` opens the one `busio.I2C` (100 kHz; idempotent), `deinit()` closes it, and `bus` is `None` while closed. `scan()` needs an open bus and raises `RuntimeError` otherwise. Importing `planetx` opens nothing. Students do not touch it: creating an `I2CDevice` (so every motor and sensor) calls `init()`, which makes a pin problem fail at construction; devices created earlier raise `RuntimeError` after `deinit()` until `init()` is called again.
  - New `lib/planetx/i2c.py`: `I2CDevice(address, *, port)`. `port` is required (Alex: a sensor is built as `SomeSensor(port=Nezha2.I2C)`), `TypeError` for a non-I2C port, `write` / `readinto` / `write_then_read(out, into, settle_s=...)` each hold the bus lock for the whole exchange with no `await` inside (the motor depends on this for reads). The `SomeSensor` template is in the module docstring. Exported from `planetx`.
  - `MotorPort(name, index, i2c, motor_controller_address)`: the port carries its controller's bus and address (Alex's design: a different board may ship the same controller at another address); `Nezha2` defines `0x10` once. `PlanetXSmartMotor` holds no address or bus code, builds `I2CDevice(port.motor_controller_address, port=port.i2c)`, and raises `TypeError` for a non-motor port.
  - One motor object per port (Alex asked for the guard): `MotorPort.in_use` is set last in the constructor; a second motor raises `ValueError` naming the port and `deinit`; `PlanetXSmartMotor.deinit()` stops the shaft, frees the port and retires the object (`RuntimeError` on later use). Motor tests build a real motor through the `motor_on` fixture in `test_planetx_drivers.py` (a fake `busio.I2C` behind `Nezha2.I2C`); `tests/conftest.py` frees the four ports around each test. `I2CDevice` and `PlanetXSmartMotor` carry no test-only path (Alex's principle: library code carries no logic that exists only for tests). Known drawback accepted by Alex: a discarded object cannot be deinitialised, so a REPL user must reset.
  - E8 ends with a sign check of the raw angle count (Alex asked for it): after `encoder_zero`, `turn(30, COUNTERCLOCKWISE)`, then the 4 raw reply bytes are read; expected `D4 FE FF FF` = -300 tenths (32-bit two's complement) and the library reads 330 deg. It answers which direction lowers the count (`motor.py` assumes CLOCKWISE raises it) and how the firmware encodes a negative count. The host simulator now sends the unwrapped count as two's complement and E8 passes there. Not yet run on the board.
  - Encoder count (Alex's call: no normalizing at the raw level; parked: moving the motor internals to tenths, until a feature needs it): `_firmware_tenths_from(buf)` is the pure signed 32-bit decode (fixed 4-byte constants); `_normalized_degrees_from_tenths(tenths)` wraps and rounds to whole degrees 0..359 for the internals; new public `PlanetXSmartMotor.encoder_tenths()` returns the signed, unwrapped count (set_zero/go_zero do not change it; CLOCKWISE-raises and keeps-counting-past-one-turn unverified on the board). `laps_per_sec` docstring cites MakeCode `readSpeed`, and its maintainer comment says why `speed()` stays floored to hundredths (Alex's reasoning: a short printed number, e.g. 0.08; MakeCode has no decimal formatting, so `floor(x)*0.01` is probably the vendor's idiom for it, an inference, no vendor statement found). The vendor MicroPython `readServoAbsoluteSpeed` returns `raw * 0.0926` unrounded, about 33 times MakeCode's `raw / 360`: the two vendor libraries disagree in unit, not only in rounding; E1 (raw count versus measured deg/s) settles which unit the reply has. Not yet run on the board.
  - Tests: new `tests/test_planetx_i2c.py` (one bus for two motors plus a device, per-port bus and address, scan, deinit and `init`, lock held across a read, unlock after an error, port-type errors, guard and `deinit`). `code_stage4c.py` no longer shares the bus by hand.
  - **Open question:** whether `busio.I2C` on this board refuses to open when no pull-ups are found, which would make creating a motor with no Nezha attached fail at construction (the retry loop in `code_stage4.py` would print it each cycle).
  - **`Port` and `I2CBus` take board pin objects (Alex's call, after I had argued for P-numbers):** `Port(name, pins, analog_pin=None)` and `I2CBus(scl, sda, frequency=100000)`; `Nezha2` writes `Port("J1", (board.IO1, board.IO8), analog_pin=board.IO1)` and `I2CBus(board.IO19, board.IO20)` with the P-numbers in comments. Reason: the board must provide these pins anyway, and the constructors no longer need a test-only early return. On the host `ports.py` uses a stand-in `board` whose `IOn` is the string `"IOn"` (in the import guard), so host tests assert wiring by pin name. `Port.p_numbers`, `analog_p_number` and `I2CBus.p_number_*` are gone; `light.py` tests `port.analog_pin`. Cost accepted: importing `planetx` fails at once on a board without `IO19` / `IO20` etc. Deferred: a second MCU board with different pin names (the pin choice then moves into `Nezha2`'s definitions).
  - Bus lock (Alex agreed): `busio.I2C` requires the lock for every transfer; the library takes it with one `try_lock()` and raises `RuntimeError` if it fails (no spin: nothing else runs while a plain function waits, so a holder across an `await` would freeze the loop). The no-`await`-inside-a-transaction rule is what keeps `write_then_read` atomic between tasks; convention documented in `_lock`. `_lock` and `I2CDevice` carry no test-only branches; host tests use a `busio.I2C`-like fake.
  - Maintainer docs in `lib/planetx/motor.py` (Alex's request): every internal method has a one-line docstring; `_acquire` carries a comment that the previous token expires before the frame is sent, so a failed send can leave the old move running with an expired token (accepted: it needs a failing bus mid-run; reordering `_acquire` after the last send was offered and not taken). The reply reader is `_read_into(opcode, dest)` (Alex's idea: the caller supplies the buffer, so no `nbytes`; reply length is `len(dest)`; valid pairs `0x46` with `_read4`, `0x47` with `_read2`, documented, not checked); E8 step 9 in `code_stage4c.py` uses it. Host suite 1410 passed; simulator E0, E1, E8 PASS. Not on the board.
  - Angle vocabulary and units in `lib/planetx/motor.py` (Alex's naming and call): `_zero_offset` (tenths, 0..3599) is the motor angle that is 0 for the student; two references, the motor reference (controller's own zero) and the student reference (the zero mark); helpers `_to_student_reference(motor)` = `(motor - zero_offset) % 3600` and `_to_motor_reference(student)` = `(zero_offset + student) % 3600`; `_motor_angle_tenths()` reads the angle wrapped into 0..3599. All internal angles are tenths of a degree (`_FULL_TURN`, `_HALF_TURN`, `_ARRIVED` = 30); whole degrees appear only in `angle()` (`((t + 5) // 10) % 360` via `_normalized_degrees_from_tenths`), in the `go_to` frame (`wire_degrees`) and in the arguments of `go_to`, `set_zero`, `turn`. The block comment at the top of `motor.py` (Alex's) defines both references and the formulas; it carries a TODO that `encoder_zero()` might change the motor's zero (E8 measures it) and a positive-direction diagram that currently shows counterclockwise-positive while the library assumes CLOCKWISE raises the count (open: the picture or the assumption changes after E0/E1). Commands carry whole numbers only (MakeCode `moveToAbsAngle` `0x5D`, `angle.max=359`; `__move` `0x70`; `evidence-supported`, not tested on the board); only the `0x46` read returns tenths. Tests: 3 new (zero offset kept to the tenth, `go_to` frame rounds and arrival in tenths, `turn` sums 0.4-degree steps) plus the 3594/3595/3599 wrap assertion; each new test kills a mutant. Host suite 1413 passed; simulator E0 to E9 as before. Not on the board.
  - **`set_zero` stops a running move (Alex's call, 2026-12-11, uncommitted):** `set_zero()` and `set_zero(angle)` in `lib/planetx/motor.py` send `0x5F` and expire the current token, so a running `start`, `turn` or `go_to` ends, then change the zero offset; `go_to` waits in the student frame, which is why the stop is needed (a new zero would move the target). The `set_zero` docstring, the `Token` docstring and the class docstring say so, and the code comment gives the reason. Tests: `test_set_zero_stops_a_running_move_and_expires_its_token` (new), `test_set_zero_raises_after_deinit` (new), the old stop-frame test kept (1416 passed). The AI first read Alex's "neither affects already ongoing rotations" as the opposite, implemented that, and reverted it the same day.
  - **`PlanetXSmartMotor.turn` amount limit (2026-12-11, uncommitted):** `_check_amount` in `lib/planetx/motor.py` now rejects an amount above 65535 (`_MAX_AMOUNT`, the two bytes of the frame) with `ValueError`; before, a larger amount was sent as a different number than the wait expected, so the wait would not end until another command took the motor. Tests: new `test_turn_amount_must_fit_the_two_bytes_of_the_frame` and a line in `test_bad_argument_does_not_take_the_motor` in `tests/test_planetx_drivers.py` (both fail without the check; 1414 passed). Alex also asked for typo fixes in `motor.py` (done) and said the E1 results will be folded into the `_read_speed_count` docstring later.
  - **Turning direction documented (2026-12-11, uncommitted):** `lib/planetx/motor.py` (module docstring, class docstring, `angle()`, `encoder_tenths` caution, maintainer block comment with Alex's diagram of both turning directions and a note on IEC 60034-8; `zero_offset` appears only in maintainer comments, not in student-facing docs) and `lib/planetx/direction.py` now say: `CLOCKWISE` is the way a clock hand turns when you look at the end of the shaft (the PlanetX motor's red disk, shaft toward you), and `angle()` grows in that direction. Decisions and evidence in `CONCLUSIONS.md` (rows dated 2026-12-11). Host tests: 1413 passed.
  - **`const()` constants (2026-12-12, uncommitted):** at Alex's request `lib/planetx/motor.py` has `_FULL_TURN`, `_HALF_TURN`, `_MAX_AMOUNT`, `_ARRIVED`, `_EXPIRED_MASK`, `_COMPLETED_MASK` as `const(...)` (import with host fallback, same shape as `lib/leds.py`); Alex did the same for `_POLL_MS` in `lib/buttons.py`. Checked with `mpy-cross` 10.3.0: the underscore names are absent from the `.mpy`, public names stay; 1416 passed. Survey of `lib/`: a `const()` name is inlined only inside its own module, and an underscore one cannot be imported, so `_MAX_HEIGHT_PER_COLUMN_BYTE` (`display/_constants.py`) and `_ASCII_START`, `_ASCII_END`, `_RECORD_STRIDE` (`display/font_makecode_5/spaced_glyphs.py`, `polished_spaced_glyphs.py`, imported by `ink.py`) must stay plain: `const()` would pass the host tests (the fallback returns the value) and raise `ImportError` on the board. Not converted, offered and unanswered: public `SHORTEST`, `DEGREES`, `TURNS`, `SECONDS` in `motor.py`. No timing was run on the board.
  - **Library E0 to E4 on the board, 2026-12-15 (Alex ran it and left; `unverified` diagnosis):** E0 run 1 started with angle 0 on both motors (a fresh Nezha count, so probably power-cycled), M3 passed `turn(20)` out and back (111 ms, 51 ms), then M4 and every later step read angle 0 and speed 0 and every `turn` timed out; E1 to E4 failed the same way. The log cannot tell whether the shafts moved (the same signature as the first-Nezha episode of 2026-12-11, which `CONCLUSIONS.md` records as open). New fact: all zero-read episodes involved library traffic (4 ms settle, no gap between frames, a monitor reading both motors every 100 ms), and every bare-script run, with 20 ms gaps, read correctly on two Nezhas; the zeros also reached a bare run made before a power cycle, so the failed state sticks in the Nezha until it is power-cycled. Working hypothesis: the library's traffic pattern puts the Nezha into that state. Candidates to separate: settle 4 ms vs 20 ms, no gap after writes, the concurrent monitor, port 4 after port 0 limit frames. Prepared for Alex (nothing run): `ai-notes/2026-12-11_bare_i2c_reference/bare_i2c_library_pattern.py` replays E0 with bare I2C and library frames (host dry run: frames equal `_fill`), with `SETTLE_S` and `GAP_S` knobs. Asked Alex: was the Nezha power-cycled before the run, did the shafts move in E1 and E2.
  - **Board experiments run by the AI, 2026-12-15 (Alex granted 10 writes to the board; 5 used; the grant is for this series only):** writes 1 to 5 deployed `bare_i2c_library_pattern.py` (reference timing, library timing, reference timing on the damaged Nezha, 4 ms wait with 20 ms gaps) and `bare_i2c_gap_sweep.py` to `/code.py`; serial logs captured with pyserial (a soft reload was triggered by Ctrl-D over serial, which writes no file). Result and evidence are in `CONCLUSIONS.md` (rows dated 2026-12-15): frames sent back to back damage the Nezha's reads until it is power-cycled, a gap of 1 ms or more did not. The board now runs the sweep script and the Nezha is in the zero-read state. Next step proposed to Alex: a minimum gap between bus transactions in `I2CDevice` (sleep only the remainder since the last transaction), then E0 to E9 on a power-cycled Nezha.
  - **Second series, 2026-12-15 (Alex granted 10 more board deployments, 6 used: probe, `rot` command, `PAIR_*` patterns, `bench_pause_tools.py`, the pair-family engine (death index) and its transient-versus-sticky classification (no bus traffic: costs of ticks_ms, monotonic_ns, sleep and asyncio yields, row in `CONCLUSIONS.md`); he asked for gaps below 1 ms and for tests of whether commands alone, such as go and stop, cause the state):** deployed `ai-notes/2026-12-11_bare_i2c_reference/bare_i2c_pacing_probe.py` as `/code.py`. It is serial-driven (commands such as `pat RR 0 20000 200 0`, `sweep 500 500 5`, `reset`, `canary`), so one deployment serves the whole series and no further writes are needed per experiment; separate gaps after reads (`gr`) and after writes (`gw`) isolate which pair of consecutive transactions matters (write-write, read-read, read-write, write-read), and the patterns also cover commands only, "go and stop", a command inside the request-to-reply window (the MakeCode "BUG" comment) and requests whose reply is never read. Host harness: `scratchpad/probe/ctl.py` (sends one command, logs to `probe.log`). Board calibration (measured): clock step 30.5 us; `microcontroller.delay_us(N)` waits N + about 19 us; `time.sleep(0.001)` waits 1.017 ms (so the earlier 1 ms gaps were true 1 ms gaps). First `reset` canary: Nezha DEAD (state left by the sweep); after Alex's power cycle the canary passed. Results so far (Nezha V 1.0.3, one run each, `evidence-supported` at best): `pat WW 0 0 300 0` (limit and stop frames, 300 frames back to back, 1.09 ms per frame, motors idle) SURVIVED, canary after ok, so back-to-back WRITES of those frames did not cause the zero-read state. `pat GS 0 0 200 0` (M4 "move 2 degrees clockwise" and "stop" alternating, 200 frames, no gap, no reads) was followed by `OSError 5` on the next canary and then `No pull up found on SDA or SCL` on `reset`: a different failure from the zero-read state (the Nezha vanished from the bus, apparently off or crashed; cause unknown: power dip from 100 start commands in 0.2 s, or controller crash). Alex: blue LEDs on, motors twitched, a reboot not excluded; after his power cycle (script unchanged, still deployment 1): `pat RR 0 0 200 0` SURVIVED (100 of 100 angle reads valid), `pat RR 0 0 300 1` SURVIVED, `pat RW 0 0 150 0` and `... 1` SURVIVED, `sweep 0 20000 3` (full library pattern, gap 0 after reads, 20 ms after writes) SURVIVED, `sweep 20000 0 3` FAILED in round 1 at M3 direction 2 (zero reads); so the trigger is a write followed directly by the next transaction. The Nezha is in the zero-read state again; next planned: `sweep 0 500 5` then 250, 100, 50 us after writes (needs a power cycle per failing gap), then isolate the move frame `0x70` from the limit frame `0x77` (needs a new kind in the probe, deployment 2). Refinement is recorded in `CONCLUSIONS.md` (row dated 2026-12-15). After the next power cycle: `sweep 0 500 5` and `sweep 0 250 5` SURVIVED, `sweep 0 100 5` FAILED in round 1 at M4 out (Nezha in the zero-read state again; board still runs deployment 1, no further write used). After the following power cycle: `sweep 0 500 20` SURVIVED (80 turns, canary ok after); the Nezha is alive. Then Alex asked for a log-space search between 100 and 250 us: `sweep 0 158 10` FAILED in round 2 (then `sweep 0 199 10` FAILED in round 5; bracket now 199 fail, 250 pass; the Nezha needs a power cycle). Alex chose `sweep 0 250 20`; before it Alex asked for a few full turns first so repeated 20-degree moves do not wear one shaft position, so deployment 2 added a `rot P DEG DIR` command to `bare_i2c_pacing_probe.py` (both motors turned 1170 degrees, safe pacing, arrived) and then `sweep 0 250 20` FAILED in round 14 at M4 back. Test hygiene for later board runs: rotate each motor a few full turns plus an odd angle before a long series of small moves. Alex later asked (2026-12-16) that tests not repeat the same movement hundreds of times (the 200-pair runs were accepted once, not to be repeated): vary the amount and direction of every move (the probe's pair kinds now use 15 to 60 degrees and mixed directions) and keep move counts low, rarely above 100. Alex then named the preferred pause range 500 us to 1 ms (decision not final), asked that the initial rotation be 1170 + 17 = 1187 degrees per motor (3 turns plus 107 degrees; repeated initial rotations do not return to the same position quickly) and asked whether the bug also appears for commands without gaps for different motors; the bug got the short name "zombie" (reads dead, motors still obey) by the AI. Deployment 3 added `pat PAIR_RS|PAIR_RO|PAIR_MO`; results in `CONCLUSIONS.md` (different motors survived, the same-motor control killed the reads; Nezha in the zombie state). Alex asked about handing the pause to a coroutine and storing a per-motor not-before time with `ticks_ms() + 2`; analysis (not applied): the library's reads, `stop`, `set_zero` and `deinit` are synchronous, so only a blocking wait fits them; in async `turn` two frames follow a command with no await (`_send_limit` then the start-angle read, the move frame then the first poll in `_wait_delta`, the latter being the same-motor killer pair); a yield costs about 0.5 ms scheduler overhead so a coroutine wait does not beat 1 ms. Proposed two layers: reorder `turn` (read start angle before the limit, sleep one poll interval before the first poll) and a controller-wide blocking gate (stamp `ticks_ms() + 2` after each command frame, wait only when `0 < (stamp - now) & 0x1FFFFFFF <= 2`) in the shared I2C device, then E0 to E9. Documentation for a cold AI (2026-12-16, Alex's request; all uncommitted): the repo note `Notes/hardware/EF05071_smart-brick-motor.md` section "Board findings: the zero-read bug" is rewritten as the authoritative, self-contained record (digest, question-to-section table, glossary, conclusions C1 to C9, exact procedure, run catalogue S1 to S3 with the command of every run, statistics and extrapolation, hypotheses, library design, uncertainty, next steps); new folder `scripts/nezha_zero_read_probe/` (`pacing_probe.py`, `pause_tools_bench.py`, `probe_ctl.py`, `probe_host_dry_run.py`, `README.md`; the code of `pacing_probe.py` equals the deployed `ai-notes` copy, only the docstring differs); new memory digest `ZERO_READ_BUG.md` (what to read for which question), registered in `projects/_INDEX.md` and `concepts/nezha.md`; backlog entry for the over-budget `CONTEXT.md`. Count correction: different-motor pairs are 559 (319 move-then-read-other, 240 move-then-move), not 519. Host tests 1416 passed. Alex asked (2026-12-16) for a detailed proposal of the fix part, to be combined with the async-read plan and executed by a separate session: written as repo `Notes/motor-zero-read-fix-plan.md` (status, binding facts F1 to F12, rules R1 to R8, the places where `turn`, `go_to`, `set_zero()` break them, design sketch with the shared per-controller gate, the async read pseudo-code and the host controller model, what changes in the async plan, work order, decisions D-ZR1 to D-ZR6, risks); one pointer bullet added to `Notes/motor-async-read-plan.md` (How to continue, item 5); read `code_stage4d.py` for the plan: M4 sends the move frame for M3 then `w.ask(_M3, 0x46)` at once (kills the reads), M5 uses the library `turn` (same), M2 sends the gap command immediately after the request (harmless, does not cover a late command), M0, M1, M3, M6 are fine; the late-command wipe was only tested with a stop for the other motor, qualified in the notes. Alex was told he can unplug the Nezha and the board. Alex asked (2026-12-16) whether a micro:bit with MakeCode should reproduce the bug and for a short trigger program plus notes: downloaded the vendor `main.ts` (scratchpad only, not committed) and found that `readAngle`/`readSpeed` wait 4 ms before the request (and `moveToAbsAngle` 4 ms after its command), which the library port and the `ai-notes` digest had missed; wrote repo `scripts/nezha_zero_read_probe/MAKECODE.md` (why vendor blocks cannot trigger it, a JavaScript program and a hand-translated Python variant, the block order, procedure, expected result, gap scan; not run, Python names unconfirmed), added C10 and next step 4 to the hardware note, F13 and a D-ZR2 reference to `Notes/motor-zero-read-fix-plan.md`, a row in `CONCLUSIONS.md`, lines in `ZERO_READ_BUG.md` and `concepts/nezha.md`; uncommitted. Alex asked (2026-12-16) whether the proposed fix is more defensive than the vendor's MakeCode; answer, nothing edited: ours detects interference (frame counter, retry) and a dead Nezha (clear error), which the vendor has not (it returns 0.0; its timer-based moves never poll), while the vendor has the bigger margin (4 ms before every read, always, on every unit it was tried on; ours is 0.79 to 1.95 ms, from one Nezha) and waits 1 s after `0x1D` (`reset`), a command we never tested; our polling design (`go_to` and `turn` read right after the command) is why the gate is needed. Recommended, awaiting Alex (would be decision D-ZR7 and a risk row in `Notes/motor-zero-read-fix-plan.md`): start with `+3` ticks or the vendor's 4 ms pre-wait until a second Nezha or firmware is tested, and a 1 s (or at least much longer) pause after `encoder_zero`. Alex then said reads are to become asynchronous (plan `Notes/motor-async-read-plan.md`, work in progress) with many coroutines in parallel, so a yield loop (`while 0 < (stamp - ticks_ms()) & MASK <= 2: await asyncio.sleep_ms(0)`) is preferred over a blocking 1 ms, ideally per motor; the AI agreed (the earlier comparison assumed synchronous reads) and proposed tests, in order: (2) 200-pair different-motor runs, (3) limit frame (port 0) followed by a read, (1) per-pair kill rate for the same motor with the death index logged (3 lives), (4) stop and start followed by a same-motor read, (5) cool-down length at 250, 500, 1000 us, (6) frames of a second motor inside a pending read's settle window (async reads yield there; overlaps U1 and U2 of the plan), (7) same-motor move then stop (the bus loss of `GS`); needs a probe update (deployment 5); hedge: per-motor stamp, limit frames stamp all motors, one constant switches to a controller-wide stamp. Alex chose tests 2, 3, 1, 4, then 6 and 7; run 2026-12-16 (results in `CONCLUSIONS.md`, row dated 2026-12-16): different-motor pairs are mostly clean with rare transient zero replies, the speed-limit frame is harmless, the first same-motor pair killed the reads, and a command frame inside a read's settle window zeroes that reply (test 6 partly seen). Design consequences (not applied): a cool-down is needed after a MOVE command for the same motor (the limit frame needs none, so the proposed reorder of the start-angle read is unnecessary), and async reads need protection from commands to any motor inside their settle window. Done since: `STOP_R` died at pair 1 (deployment 7 varies move amounts and directions at Alex's request: no hundreds of identical small forth-and-back moves). Test 6 done in deployments 7 and 8 (the first reading, that a command in the window destroys the reply, was corrected: only a command arriving later than about 1.5 ms after the request wipes it; details in `CONCLUSIONS.md`). `START_R` died at pair 1 (test 4 done: move, stop and start all kill at pair 1). Test 7 `PAIR_MS` (12 pairs) clean: no kill, no bus loss; the `GS` bus loss stays unexplained. All planned tests done; 8 of 10 deployments used; the board runs the probe, the Nezha is alive. Next: Alex decides the library change (per-motor gate with `ticks_ms() + 2`, read exclusivity via a counter and retry), then E0 to E9 (deployment 9). Test 1 repeats unnecessary (two same-motor first pairs both died at pair 1), test 6 (`WIN_S`, `WIN_M`, `WIN_R`, `WIN_SS`), test 7 (`PAIR_MS`); the Nezha needs a power cycle first. Earlier proposal: a pause after every command frame in `I2CDevice.write` (2 ms or 1 ms, Alex to choose), a host test, then `code_stage4c.py` E0 to E9 on a power-cycled Nezha (deployment 3). Proposed fix (not applied, awaiting Alex): pause of about 1 ms after every command frame in `I2CDevice.write`, then E0 to E9 on a power-cycled Nezha.
  - `code_stage4c.py`: A and B refuse to change the selection while an experiment runs (`Rig.switch_experiment` prints the busy line; `main()` calls `switch_experiment(0)` once after the list, so the log ends with `selected E0: ...`); a matrix pulse and a red flash for refused presses were tried and removed at Alex's call (testing code stays simple). Board runs (Alex, E0 only): run 1 M3 passed its small turns (CLOCKWISE +20, COUNTERCLOCKWISE back to 0) and M4 read 0; after Alex swapped the motors and reloaded, both ports read 0 although both motors moved, so E0 failed on both ('turn did not end within 4 s'); cause open: the first Nezha (firmware V 1.0.2) read zeros in the early runs, then read correctly after a power cycle and again with motors plugged in after power-up; the second Nezha (V 1.0.3) read correctly throughout, so neither hot-plugging nor the version explains the zeros (`CONCLUSIONS.md`, rows dated 2026-12-11); next: E0 to E9 of `code_stage4c.py` on a Nezha that reads correctly. Artifact: `ai-notes/2026-12-11_bare_i2c_reference/bare_i2c_motor.py` (local, gitignored; independent bare-I2C reference that waits for onboard button A before the scan and before each motor; frames checked against the library's `_fill` on the host; active line in `.vscode/cpfiles.txt`). Preliminary board run, as planned: lib sync, `code_stage4c.py` as `/code.py` (the only active manifest line), two motors on M3 and M4, button module on J3, E0 to E9 in order; Alex runs it, I read the log.
  - **Not decided / deferred:** a controller abstraction (wait for a second board; the ElecFreaks Nezha ESP32 wiki page was only an index, subpages unread). Whether CircuitPython really rejects a second `busio.I2C` on the same pins was never tried.
- **Pin-mapping comment (end of `lib/planetx/ports.py`) rewritten and checked 2026-12-11:** it maps goldfinger Pn (micro:bit edge-connector numbering) to `board.IOn` to ESP32-S2 GPIO on the BPI-Bit-S2 and is labelled board-specific. Every used pin agrees between `Notes/bpi_bit_v2_goldfinger.jpg` and CircuitPython's `ports/espressif/boards/bpi_bit_s2/pins.c` (P12 is GPIO21, P13 to P16 are GPIO36, 37, 35, 34, P19 / P20 are GPIO16 / GPIO15 = `board.SCL` / `board.SDA`). The J1 to J4 wiring (J1 pin1/pin8, J2 pin2/pin12, J3 pin13/pin14, J4 pin15/pin16) is confirmed by the vendor `PlanetX_MicroPython` drivers (`button.py`, `light.py`, `enum.py`); the Nezha V2 wiki's "Introduction to interface pins" image shows the same mapping (Alex; I did not find that image myself). The comment now states the mapping with the wiki as source and the vendor drivers as agreement; the unverifiable commit hash was dropped. Alex has not answered whether this block moves into the maintainer notes at the top of the file.
- **`lib/planetx/motor.py` docstring edits earlier in the session:** student comments on the two example lines of the module docstring; `Token` completion wording; typos. Open: the class docstring example lacks the same two comments (asked, no answer); Alex's line 42 comment ("so with a different convention..") does not parse and is true only for relative moves (flagged, unchanged); his "the seconds to ``turn`` have elapsed" on line 61 versus "passed to" (unchanged); his `MotorPort` docstring contains "only fort the PlanetX Smart Motors" (flagged, unchanged).
- **Working-style request (Alex, in `Notes/prompts.md`): tell him when work enters diminishing returns.** Assessment at the end of the session: the bus and port design is settled; the valuable next step is the board run; parked as low value: refining the hardware notes, settling the light-sensor formula (needs a lux meter), the deferred items above.

## Open Questions

- **2026-11-20 — Display `Token` two-bit model built.** `was_completed` and `is_expired` are read-only properties on one small int (`_EXPIRED = const(1)`, `_COMPLETED = const(2)`). `pause` renamed to `hold`. Motor unchanged. Host pytest from `tests/`: 816 passed. Not on the board. Detail: exp16 `lib/display/core.py` `Token`; plan banner `ai-notes/design/token-and-hold-plan.md`.
- **2026-11-17 — Token facts may be independent. Superseded 2026-11-20 by the build above.** `scroll_image` (`core.py`, `blank_edges=False`) tells the student to `clear()` only when `not token.is_expired`, so a later picture is kept. That live bit must stay true after `was_completed`. Recommendation: both read-only properties, not methods — `was_completed` (sticky) and `is_expired` (live). Drop public `was_cancelled`. Storage: one small int, bits 1 and 2, `|=` to set, `&` then nonzero to read. Masks stay inside the small-int range already recorded for packed RGB (`concepts/circuitpython-runtime.md`). Cold-AI entry: `CONTEXT.md` § Resumption point (2026-11-17) and the banner on exp16 `ai-notes/design/token-and-hold-plan.md`. Do not implement until Alex accepts it.
- **2026-11-12 — superseded 2026-11-22.** M2 was reviewed and M3 landed (`4c3d644`). The gate below is the text as it stood. He said `2fe5e68` (`2fe5e68775306b1c4b0edc91ce0c3d7dd6aecb4d`) is largely reviewed. The unreviewed range is `git diff 2fe5e68..1416661` on `display-verb-grid`: `lib/display/core.py`, `lib/display/text_layout.py`, `tests/test_display_core_host.py`, `tests/test_public_names.py`. On return, walk that diff with him. Do not start C7, edit those files, or deploy stage scripts until he says the review is done. The two docstring sentences below are the next input after that, and they can come up during the review. M3 waits for a separate go-ahead.
- **2026-11-12 — superseded 2026-11-22.** The `ScreenText` sentence is in `text_layout.py` (F2). `render_number` no longer says "crops". The request below is the original ask. Behavior is already committed (M2, `1416661` on `display-verb-grid`; host 387 passed; not on the board). This is docstring text only. Re-read the lines with `rg` before editing; numbers below are from that commit. Rules while rewriting: `ai-notes/2026-10-17_display-api-uniformity/06_m2_handoff_refinements.md` § 3 (self-contained, name the behavior, "cut off" for columns past the right edge, no "keyword-only", no new speed claim, about 110–130 characters). Model paragraph is `render_string` in `lib/display/core.py`: "Draw ``text`` left-aligned and leave it lit until some other call overwrites the display. Text hanging over the display on the right is cut off. To scroll longer text, call ``scroll_string``." After Alex's sentences land, host pytest from `tests/` should stay 387 passed. Do not fold this into C7/C8 unless he says so.
  1. **`ScreenText` class docstring**, `lib/display/text_layout.py` (the line "Use these to decide whether the text fits on the display or has to scroll."). `width` and `column_count_wider_than` are the student's probe (plan D17). Since C5, `show_string` / `show_number` hold and cut off the right edge; they do not scroll. `scroll_string` / `scroll_number` move the text. The sentence must name `show_*` and `scroll_*` so a student knows which call to make. "Has to scroll" is now false. Leave the existing "more efficient" sentence as it is (no "faster", no numbers). Ask Alex for the replacement sentence; do not apply a draft he has not approved.
  2. **`render_number` docstring**, `lib/display/core.py`. Still says "starting at the left-most LED" and "shows its first columns and crops the rest." The scroll pointer on the next line already says `scroll_number` (fixed in M2). A later paragraph already says ``x`` is the left-most LED at `0`. Align the opening with `render_string`: "left-aligned", "cut off" (not "crops"), "leave it lit", and keep `scroll_number`. `render_pattern` already says a character missing from the color dict is off; that one is not waiting.

- ~~**Parked 2026-11-06:** make `buttons.py` host-testing cleaner.~~ **Resolved same evening (Alex: "apply") with option F** (module-level `board`/`keypad`, `None` in the test environment; see the 2026-11-06 evening entry below and `concepts/tooling.md`). Injection, conftest stub and the `_Switch` module split were not pursued. Still open and separate: `lib/planetx/ports.py` has the older call-time `import board` in `try/except ImportError` (lines ~70, ~136) and relies on Blinka's `board` failing on this venv — not touched, Alex has not decided. `code_stage2.py` still passes `interval_ms=` to `show_*` calls that now need `duration_ms` (fixed by C8).
- **2026-10-17 — verb-grid design decided, execution plan v1.0 written, awaiting Alex's go-ahead** (exp16 `ai-notes/2026-10-17_display-api-uniformity/04_execution_plan_v1.0.md`; start at `INDEX.md`). Alex accepted D1–D5, G3 rewrite authorized, and added: required keyword-only `show_*` `duration_ms`, `blank_edges` on `scroll_*` (`step` dropped), uniform `offset` on `render_*`/`show_*`, `clear()` kept and `clear_screen` dropped. Open (plan § 12): keyword-only vs positional `duration_ms` (needs a board check of CircuitPython's error text), `blank_edges` name, offset sign convention, Stage 2b as a new file, who commits the Phase 0 baseline. No `lib/` edit until Alex says go.
- **Evaluated 2026-10-16 — superseded by the 2026-10-17 analysis above, not built.** Small display-API set, if Alex asks to build: keep `loop` on `show_string` / `show_number`; replace `forever` with `repeat_until_cancelled` (stops on an expired callback token or a display op during the rest; raise on a negative rest; `0` stays legal; do not `_acquire` before the callback); `show_image` / `scroll_image` raise on a negative `interval_ms` before `_acquire`. Symmetry rename (`scroll_string`, clearing `show_image`, `render_filled`, `render_pixel`, a Tier 0 that includes `clear_screen`) recommended against. G3 keeps `show_string`. Notes: exp16 `ai-notes/2026-10-16_display-api-symmetry/NOTES.md`. Waiting on Alex.
- **Parked 2026-10-10 (do not build until Alex asks):** replace `_SwitchLane`'s bounded queue (`_LANE_MAX` 64, handlers on one switch stay sequential) with **one pending event per switch**. A new event drops the previous pending invocation and takes its place. Student docs must say the handler returns quickly, or long work runs in its own task — example: a display scroll. The other switch must still run during an `await`. Alex's words: "one event that by re-setting, we just drop the old handler and set the new." Confirm at build time whether "handler" means the queued invocation or the registered `on_pressed` callback.
- **Built 2026-10-10 (host only; on-device `unverified`).** Sync `Display.render_string` / `render_number` draw centered text and leave it lit. Wider text uses `start = -((w - WIDTH) // 2)`, so an odd overflow drops the extra column on the right (corrected 2026-10-11; the first build used `(WIDTH - w) // 2`, which drops that extra column on the left). Text that fits still uses `start = (WIDTH - w) // 2`, spare blank on the right. `"HELLO"` shows a dark column, then the first L. `show_string` / `show_number` block, take time, and end blank. A preempted call, or `loop=True`, does not clear afterwards, and the blank does not call `_acquire` (the returned token stays current). Image `show_*` are unchanged. Host `pytest tests`: 237 passed. Commits `f0612ac`, `0a14ba0` (local, not pushed). On-device: Stage 1 steps 7–11 and Stage 2 steps 5, 8, 14–16. Matrix: exp16 `ai-notes/plan/render-vs-show-text/verification-matrix.md`. MakeCode `basic.showString` of one character is still unchecked and does not change this contract.
- **Execution plan v1.1 executed 2026-10-10** (exp16 `ai-notes/plan/render-vs-show-text/plan_v1.0.md`, gitignored). D1–D6 held. C3 revision: a test assert that the final source column always stays visible was wrong for widths that still drop a column on the right (width 7 drops one each side; width 8 drops two on the left and one on the right). The crop formula was not changed. Alex's pre-plan docstring edits were already in `d07a439`, so there was no separate baseline commit. Button redesign stayed parked. `code_stage3.py` was touched only so its status-line comment and the Stage 2 step pointer stay true.
- **Phase 5:** on-device re-confirm of spaced text. `"STAGE2"` and `"42"` scroll and end blank; `"!!"` fits, holds for `interval_ms * WIDTH`, then blanks. Stage 2 step 12 compares elapsed time with `_scroll_sleep_s` (feeder column count).
- **Re-run `code_stage3.py`** on the `button_a` / `button_c` API. K3's 2026-09-13 confirm does not cover this call shape.
- **`code_stage2.py` steps 11/12** (rotate while a Tier-2 animation is in flight) — drafted, not run.
- ~~**Tier 2 cancellation redesign (Q1–Q5, opened 2026-09-25):** should `Display` Tier 1/Tier 2 methods return status (token / completed-vs-superseded bool) so calling code can chain display operations that cancel together?~~ **Resolved 2026-09-26** — `Token` class implemented, Tier 2 only. See 2026-09-26 entry below + `ai-notes/design/tier2-cancellation-semantics.md` §8/§8.5. New open item from that same work: on-device re-run of any Tier 2 cancellation path (never run on hardware under the `Token` design).
- **New (2026-09-26):** `Display` instance-ownership + `Image`/renderer decoupling from the module-level `display` singleton — implemented, host-verified only. Needs an on-device pass exercising a real second `Display()` after `deinit()`.
- **Deferred (2026-09-27):** slice scroll-frame sleeps. One awaited scroll is one sleeper; polling it faster only returns that one sooner. Do it if un-awaited scrolls overlap, or if a column of ~500 ms or more must be cut short inside the column. Trigger and the inlined `sleep_ms` shape: `universal/MONITORING.md` § *Slice scroll-frame sleeps only if abandoned scrolls pile up*.
- **Deferred (2026-09-28):** `PlanetXSmartMotor.stop` reporting whether it cut off a motion that was still running. Needs an in-progress versus finished fact (a busy flag is enough; a third token state is not). `start` must stay current after it returns. Notes: exp16 `ai-notes/planetx-drivers/NOTES.md`.

