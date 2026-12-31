# Implementation plan: the turn-hang fix (B plus C) in `lib/planetx/motor.py`

Plan for an executing session. The finding, the options and Alex's decisions are in `Notes/motor-turn-after-arrival-hang.md` (read it first:
sections Status, Mechanism, Board evidence, Fix options, Values, B compared with A). This file says what to change, in which order, how to
test it, and when to stop. It describes the state at commit `f5ecc26` (2026-12-30); line numbers below are at that commit and shift with edits.

**Status 2026-12-31: done.** Code, host tests, bench changes, board runs 43 to 52 and records are complete; committed as `5aa4cb3`. This file stays as the record of the plan.

## Decided (Alex, 2026-12-30)

- Fix the hang with **B plus C**:
  - **B**: after a move that arrived less than T ago, the next `turn`, `go_to` or `set_zero` waits until the shaft stands still (no stop frame)
    before it reads its start count.
  - **C**: a safety exit in the arrival wait: a shaft that has started and then stands still close to its target ends the wait (the move
    completes); a shaft that stands still far from its target is stopped and the call raises `MotorError`.
- A shaft held or blocked far from its target ends the turn with `MotorError` (this reverses the held-shaft decision of 2026-12-28, item T11.5
  of `Notes/motor-review-todo.md`; Alex: "that is fine").
- The zero-angle retry and the rest of the zero-read rules stay as they are.
- `go_home` is out of scope (a rare calibration operation).

## Values (proposed; applied with two changes by Alex: `_NEAR_STOP_MS` 40, `_ARRIVAL_SETTLE_MS` 300 after run 43; current values: D-ZR42)

| Name (proposal) | Value | Meaning |
|---|---|---|
| `_ARRIVAL_SETTLE_MS` | 300 ms first, then about twice the longest settle measured in board run 43 | B: a start read within this time after an arrival waits for stillness first |
| `_NEAR_STOP_TENTHS` | 100 (10 degrees), capped at half the move's amount | C: a shaft standing still at most this far from its target completes the move |
| `_NEAR_STOP_MS` | 60 ms | C: how long the shaft must stand still (within `_STILL_TENTHS`) near its target; reads back to back while this window runs |
| `_STALL_MS` | 500 ms (the same span as `_START_LIMIT_MS`) | C: how long a shaft that has started may stand still farther from its target before the stop and `MotorError` |

Reasoning for each value: `Notes/motor-turn-after-arrival-hang.md`, section "Values proposed for B plus C". Names are proposals; Alex reviews
names. Each new constant gets a docstring on the line below it (house rule of this file), self-contained, describing the current state only.

## Code changes

### 1. B: wait for stillness after a recent arrival

(As planned, with the pair `_may_move` and `_arrived_at`. Implemented as one variable, `_at_rest_from`: `None` where `_may_move` was True, a tick where it was False; Alex's choice, 2026-12-30. Current rules: D-ZR42.)

- `PlanetXSmartMotor.__init__` (around line 887, next to `self._may_move = True`): add `self._arrived_at`, the tick of the last arrival,
  initialised to a tick `_ARRIVAL_SETTLE_MS` in the past (so a first move does not wait). Tick arithmetic modulo `_TICKS_MASK`; a stale tick
  that looks recent after the 6.2-day wrap costs one extra wait, harmless (same note as `_MAX_COOLDOWN_TICKS`).
- `_finish_move` (line 950): where it clears `_may_move` (a completed move of more than `_ARRIVED_TOLERANCE`), also set `self._arrived_at = _ticks_ms()`.
  Update its docstring.
- `_halt_and_read_tenths` (line 983), branch `if not self._may_move:` (line 993): if fewer than `_ARRIVAL_SETTLE_MS` have passed since
  `_arrived_at`, call `_read_until_still(token, _SETTLE_LIMIT_MS)` without a stop frame; if `token` expired, return `None`; if still, return the
  count; if not still within the limit (a shaft turned by hand), fall back to the existing stop-and-settle path below (set `_may_move = True`
  and go on into it, so its stop, settle and `MotorError` apply unchanged). Otherwise (arrival long ago) read once, as today.
  Keep the invariant of its docstring: `None` if and only if `token` expired; no `await` between the final `token.is_expired` check and the return.
- Callers that pass through it and get B for free: `turn` (line 1328), `go_to` (line 1394), `set_zero` (lines 1251 and 1257: with
  `degrees is None` the zero mark is then taken from a settled shaft). Small moves of 2 to 5 degrees keep `_may_move` True (they arrive at half
  their amount), so the next move still stops and settles first, as today: no change there.

### 2. C: the stillness exit in `_wait_turned` (line 1036)

Inside the loop, after the start check has set `started`:
- Track a quiet stretch like `_read_until_still`: `quiet_count`, `quiet_since`; a read more than `_STILL_TENTHS` from `quiet_count` starts a
  new stretch.
- Near limit: `near = min(_NEAR_STOP_TENTHS, amount // 2)`.
- If `left <= near` and the stretch has lasted `_NEAR_STOP_MS`: return (the caller's `_finish_move` completes the token; B then makes the next
  move wait for real stillness).
- If `left > near` and the stretch has lasted `_STALL_MS`: `self.stop()`, then raise `MotorError` naming the motor and how far the shaft stands
  from its target, for example `motor M4 stopped 4.5 degrees before its target: is the shaft held or blocked?` (copy the start check's two
  lines: stop first, so that a held shaft does not turn on when let go).
- Polling: while a quiet stretch runs and `left <= near`, the next read follows at once (`wait = 0`), as the near-end rule already does;
  farther out keep `_POLL_MS`. The window is measured in ticks from the stretch's first read, so a late read can only make the exit later.
- The normal arrival (`left <= arrived`) stays first and unchanged; the start check stays unchanged.
- Update the docstring of `_wait_turned`, the maintainer comment above its body, and the docstring of `_STARTED_TENTHS` (its last sentence
  "A shaft that stops later, in the middle of a move, is waited for without limit" is no longer true).

### 3. Student docstrings (`turn` line 1295 onward, `go_to` line 1360 onward)

Replace the paragraph "Nothing more is checked: a shaft that is held after it has started to turn is not noticed ..." with the new behaviour,
in student wording, self-contained: once the shaft turns, the call waits until the shaft is close to its target; if the shaft stops close to
its target, the call returns; if it stops farther away for half a second (held or blocked), the motor is stopped and the call raises
`MotorError`. `SECONDS` (timed turn) is not affected: it has no target. Typical case first. Keep the existing "Raises" sentences consistent.

### 4. Notes to update in the same pass (sweep after the change)

- `Notes/motor-zero-read-fix-plan.md`: new decision row D-ZR42 (B plus C, the values, the T11.5 reversal, the tests).
- `Notes/motor-review-todo.md`: close T11.5 (remove the item, as the file's rule says).
- `Notes/motor-turn-after-arrival-hang.md`: Status row "Library" and "Decision" to the new state.
- `grep -rn "waited for without limit\|not noticed\|let go" lib/ Notes/ code_stage4*.py` for other statements of the old behaviour.

## Host tests (`tests/`, run with `pytest -q tests` from the exp16 root, using the project's virtual environment)

Model: `NezhaModel` in `tests/test_planetx_zero_read_gate.py` (fixture `nezha`, virtual clock).

1. **Model feature: settling after a move.** Add an option (for example `settle_after_move[port] = (overshoot_tenths, duration_ms)`): when a
   timed relative move reaches its end, the reported count runs on by `overshoot_tenths` and back to the end over `duration_ms`; a new relative
   move starts from the controller's end position, not from the momentary count (as on the board: a relative move ends at the true position
   plus the amount). Default off, so existing tests are unchanged.
2. **The hang, reproduced:** with an overshoot of 50 tenths, `turn(45, speed=100)` then at once `turn(720, speed=30)` in the same direction.
   Check first that the current code hangs (bounded with `asyncio.wait_for`, expect `TimeoutError`), then that the fixed code completes, ends
   within 1 degree of the requested position, and that B's wait happened (extra reads before the move frame).
3. **C alone:** monkeypatch `_ARRIVAL_SETTLE_MS` to 0 (B off): the same transition completes through the stillness exit, 60 to 70 ms of model
   time after the shaft stopped, and the reads in that window follow each other at once.
4. **Late reads do not shorten the window:** delay the reads (model option or a slow read stub) and check the exit comes no earlier than
   `_NEAR_STOP_MS` after the first equal read.
5. **Held far from the target:** freeze the shaft mid-move (model option, or `lost_until` after the start): after `_STALL_MS` of stillness the
   motor gets a stop frame and the call raises `MotorError` with the distance in the message; the token is not completed.
6. **No extra cost after a pause:** a move started more than `_ARRIVAL_SETTLE_MS` after the previous arrival reads its start once (count the
   angle requests before the move frame), as today.
7. **Back-to-back move:** started within `_ARRIVAL_SETTLE_MS`, it waits for stillness without a stop frame (no `0x5F` between the two moves).
8. **Hand-turned shaft during B:** the shaft keeps moving (`hand_turned`): B falls back to the stop-and-settle path and raises `MotorError`
   after `_SETTLE_LIMIT_MS`, as today.
9. **Small moves unchanged:** a 3-degree move still arrives at half its amount, and the following move still stops and settles first.
10. **`set_zero()` after an arrived move** takes the zero mark from the settled count.
11. Existing tests that state the old held-shaft behaviour: find and invert them (`grep -n "let go\|held" tests/*.py`); the full suite must pass.

Then compile check: `mpy-cross` 10.3.0 of the venv on `lib/planetx/motor.py` and the changed bench scripts.

## Bench changes

- `code_stage4c.py` E15 (`_TurnRecorder`): also print per long turn how long its start read waited (time spent in `_halt_and_read_tenths`,
  wrap it on the motor object like the other two methods), whether the wait ended by the stillness exit (the turn returned with the shaft
  more than `_ARRIVED_TOLERANCE` from the target), and the longest stretch of unchanged counts that was followed by more movement. Host test: extend
  `test_bench_experiment_15_records_every_transition_and_restores_the_motors`.
- `code_stage4e.py`: a module switch for the bus trace (`TRACE = False` default; the trace stays in the file for later hunts), so the clean
  stress runs carry the real load. Host test: the stress script on the model with the trace off and on.

## Board plan (Alex's per-batch go; ledger rows in `Notes/hardware/EF05071_speed-and-arrival-log.md` section 2)

Board: BPI-Bit-S2 UID `0740D10F1BE9`, CircuitPython 10.3.0. Deploy with `scripts/sync_files_to_board.py --manifest <temporary manifest>`
(dry run first), capture with `scripts/read_serial_log.py` started before the write. Our libraries go to the board as `.mpy` (method:
section 3 of the speed-and-arrival log, "Compiled library"). 6 of 48 granted deployments remain at the start (42 used); Alex was asked for 4 more.

| Run | Nezha | Content | Pass |
|---|---|---|---|
| 43 | V 1.0.3 (on the rig) | whole `lib/` as `.mpy` from the fixed tree; `code_stage4c.py`; autorun with E15 first, then E0 to E10, 7, 10, 12, 14 (button C before each E10) | E15: every turn ends, end minus target within about 1 degree, the stillness exit not needed; the printed settle waits give T; all library checks PASS (E6 INFO) |
| REPL | V 1.0.3 | right after run 43, the port checks of `Notes/l2-l3-board-check.md` typed at the REPL over the serial port (no file write, no deployment); then `average_lux(70)` timing if time remains | as that note says |
| T | none | set `_ARRIVAL_SETTLE_MS` to about twice the longest settle wait of run 43; host suite | |
| 44 | V 1.0.3 | `motor.mpy` with the final T, `code_stage4e.py` with the trace off | `RESULT STRESS PASS`, read errors 0, stray zeros reported (whether a stray zero blocks the release is open with Alex) |
| 45 | V 1.0.3 | `code_stage4j.py` (Alex presses A) | `RESULT SMALLTURN PASS` |
| 46 | V 1.0.2 (Alex swaps the Nezha) | as run 43 with the final T | as run 43 |
| 47 | V 1.0.2 | stress, trace off | as run 44 |
| 48 | V 1.0.2 | small moves | as run 45 (needs a deployment beyond the current 48 unless Alex drops it) |

If a run fails: stop, analyse the raw log, report to Alex; no blind repeat. A zero-read state (every angle 0): ask Alex to switch the Nezha
off and on.

## Records after the work

Raw logs and ledger rows per run; a finding (C32) in `Notes/hardware/EF05071_smart-brick-motor.md` with its digest bullet, index row and
counters (the board set of 2026-12-30: stray zeros, the hang and its fix); D-ZR42; this plan and the decision record updated to the outcome;
persona session log and conclusions (`evidence-supported`, never `verified`).
