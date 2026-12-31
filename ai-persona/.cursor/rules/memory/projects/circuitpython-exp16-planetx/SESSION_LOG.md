# Session Log — circuitpython-exp16-planetx

Per-project session memory for **exp16** (BPI-Bit-S2 CircuitPython + PlanetX, LightTower PoC). Behavioral/process: `../../universal/`. Domain: `../../concepts/`. Roster: `../_INDEX.md`.

**Archive**: entries older than `2026-12-20` (314 entries `2026-09-20` to `2026-12-10` moved 2026-12-16; 25 entries `2026-12-11` to `2026-12-19 (night)` plus the interleaved `2026-12-20` USB-C entry moved 2026-12-26) live verbatim, in original order, in `SESSION_LOG.archive.md`. Search there for older dates.

## 2026-12-31 — Claude Code review chat: commit mismatch found; `_wait_turned` docstring rewritten

- [project:circuitpython-exp16-planetx] Found at wake: `f88aea4` commits a partial `lib/planetx/motor.py` (reads `self._may_move`, never assigned; no stillness logic in `_wait_turned`); the index was partial too (no fix C). The working tree compiles to `81db38e`, the run 47 to 49 fingerprint; told Alex to stage the whole file before the next commit (Alex commits). Not checked by running the suite on `f88aea4`.
- Alex found the `_wait_turned` stillness paragraph unreadable; rewritten as three bullets (still, near → arrived after 40ms, far → `MotorError` after 500ms) with values in words. Text only: fingerprint still `81db38e`. Alex asked what "ends the wait" meant: now "ends this call (it returns or raises)"; name the outcome, not an implied noun. Then, at Alex's request, the terms "still" (with "quiet stretch") and "near the target" are defined first as the library's own, followed by the two rules. Fingerprint still `81db38e`. Alex then reworded the definitions himself; I fixed typos only and flagged two inaccuracies, both left to his choice: (1) "over a specified time window" implies a fixed length, but the window is open-ended and `_NEAR_STOP_MS` / `_STALL_MS` are thresholds on its age; (2) `left = abs(target - count)` makes "near" two-sided, while the intro says "stops short" and the stall `MotorError` says "before its target" (an overshoot of more than 10° held still would be misnamed; pre-existing, unlikely). (1) closed with Alex's wording "for a minimum time duration (`_NEAR_STOP_MS` or `_STALL_MS`, depending on the rule)", counted from the start read and restarted on leaving the band; fingerprint still `81db38e`. (2) still open. Alex did not understand the problem behind (2) from my first flag (it led with code and fix); re-explained as four short bullets, problem first ("near" counts both sides, the text names only "short of" / "before"). Lesson for flags to Alex: one plain sentence of what is wrong before any code or fix.
- Then (at Alex's "apply"): stall `MotorError` now says "degrees from its target", intro says "stops away from" (test pattern in `tests/test_planetx_turn_after_arrival.py` updated); `quiet_count` / `quiet_since` comment tied to the "still" definition; branch comments cite rules (i) and (ii); final typo pass (`_NEAR_STOP_MS` docstring citation fixed; "7 percent" versus the 8 percent floor flagged, left to Alex). **Alex: happy with `motor.py`; motor review closed.** Host suite 1669 passed. Committed `5aa4cb3` at Alex's request (whole `motor.py`, the test, persona memory). `-O3` fingerprint of the committed `motor.py`: `5e7d9e8` (tested on the board: `81db38e`; only the error text differs). CONCLUSIONS row written for the hang fix. Watch entry: `universal/MONITORING.md` *A maintainer docstring packed several rules into constant-name clauses*.

## 2026-12-30 (late) — review of Alex's `_at_rest_from` docstring and comment edits in `motor.py`

- [project:circuitpython-exp16-planetx] Alex polished the `_at_rest_from` attribute docstring, the `__init__` stop comment, `_finish_move` and `_halt_and_read_tenths` docstrings (uncommitted); I fixed typos only (`_at_rest_from` docstring, `__init__` comment, `_finish_move` first line). The class-level default `= None` was removed (annotation only, assigned in `__init__`): reads found only in methods of built objects; `mpy-cross` and the suite were not run after it (interrupted). Applied at Alex's "apply": the `_halt_and_read_tenths` docstring as cases (i) to (iii) with formulas (the third path, one read, was missing before); the premise comment as (a), (b) plus a per-case comment at each branch (the outer-`if` label said "case (ii)" for (ii) and (iii), now corrected). The `set_zero` maintainer comment (lines 1304 to 1305) was rewritten, then Alex restored his own text; it is inexact only for `set_zero()` without `degrees` within 300 ms of an arrival (harmless, left). The `_wait_turned` docstring rewrite (purpose and the two outcomes) was proposed, not applied. Alex ended the polishing rounds as diminishing returns ("last review of motor asap"). Board runs 45 and 46 still pending Alex's go.

## 2026-12-30 (evening) — docstring code examples fenced for VS Code pop-ups (from the CodingTutor chat, Alex's go-ahead)

- Alex: indented (RST-style) code examples in docstrings render as plain text in VS Code hovers; format them like `motor.py` (``` fences).
  Seven Haiku scans + a script cross-check (agreed). Fenced 29 blocks in `lib/buttons.py`, `leds.py`, `display/core.py`, `display/geometry.py`,
  `display/bitmap_codec.py`, `planetx/light.py`, `planetx/button.py`, `planetx/crash.py`, `planetx/direction.py` (fence at the intro text's
  indent, replacing the blank lines around the block; code unchanged). Not touched: `motor.py` (other chat's uncommitted work; already fenced),
  ASCII diagrams and the font record layout. Host suite 1668 passed; mpy-cross 10.3.0 ok for each edited file. Uncommitted.

## 2026-12-31 (two board checks prepared, note for the orchestrator)

- [project:circuitpython-exp16-planetx] At Alex's request: (1) new bench `code_gpio_adapter.py` (exp16 root) with `tests/test_code_gpio_adapter.py`: A selects S1 (`Nezha2.J4.pins[0]`, `board.IO15`), B selects S2 (`pins[1]`, `board.IO16`), C puts the selected wire high, D low, at most one wire high, display 1 or 2 (cyan low, red high); Alex measures the adapter's pads with a multimeter; result goes into `Notes/hardware/EF05052_gpio-adapter.md` (S1/S2 still `[unverified on board]`). (2) `code_stage4i.py` updated for the held-shaft check: new step 16 (hold the shaft mid-turn: expect the stall `MotorError`), step 5 and 6 texts and result rules (`_EXPECTED_ERROR`, `_V3_STEPS`), `tests/test_code_stage4i.py` extended; run 20 had judged a firm hold a risk to the gears and run only a fingertip brake. Host suite 1682 passed, `mpy-cross` compiles both. Not deployed: each needs Alex's go and hands (deployments 51 and 52 of 58). Also wrote a paste-ready note for the orchestrator persona (stale "Recommended order", "Questions still open", item 7 of "What has been done", Boot step 4, ownership table in `Notes/orchestrator-overview.md`); the overview's pin rows for the board, P1, P2 and the host suite were refreshed.

## 2026-12-31 (what is left on the board)

- [project:circuitpython-exp16-planetx] Alex closed `motor.py` and asked what board work is left. Answer: none required (runs 43 to 50 complete the set on both Nezhas and the committed tree). Open and optional: the held-shaft `MotorError` mid-`turn` has run against the host model only; `code_stage4i.py` step 6 would check it by hand (its text still says the library has no time limit for the middle of a turn, and its result rule marks a `MotorError` as failed). Stale board status corrected in the ledger status table, `Notes/orchestrator-overview.md` (pin row, P1, P2), `Notes/library-review-todo.md` (L2/L3 board check done) and `Notes/motor-review-todo.md` (retry stays for the release; board set passed). Not touched: the overview's "Recommended order" and "Questions still open" (orchestrator's).

## 2026-12-31 (analysis: "7 percent" in `_NEAR_STOP_MS` against the 8 percent floor)

- [project:circuitpython-exp16-planetx] Analysis only, nothing edited. 7 percent comes from E11 (deployment 13, 2026-12-21: speeds 1, 2, 4, 7, 11 percent; longest quiet stretch within 2 tenths 24 / 9 to 16 / 8 to 9 / 0 ms), which ran before the floor existed; 8 percent comes from E13 (deployment 17: 0 of 100 failed starts at 7 and at 8) and D-ZR34. 8 percent was never traced. Defects found: the docstrings cite C25 for "9 ms at 7 percent" but C25 only says "17 ms at 4 percent and more" (the 9 ms is in ledger section 6 item 10 and D-ZR35); the hardware digest ("valid at >= 8 %, ... <= 9 ms") and the hang record ("8 percent or more (about 9 ms)") blur 7 and 8. Applied on Alex's "apply" (uncommitted): `_NEAR_STOP_MS` docstring in `lib/planetx/motor.py` (comment only, `-O3` fingerprint `5e7d9e8` unchanged), C25 per-speed values, hardware digest bullet and hang-record row; todo item 4 closed.

## 2026-12-31 (board run 50, V 1.0.2: committed tree 5aa4cb3, E15 and E9 PASS)

- [project:circuitpython-exp16-planetx] Alex asked to check that the committed `motor.py` still has the tested behaviour: its AST without docstrings and comments differs from the run-49 source in one string only (the stall error text), so no logic or name changed. Deployment 50 of 58 (8 left, on Alex's go): `motor.mpy` of the commit plus the autorun `(15, 9)`; E15 PASS 40 of 40 by arrival (waits 48 to 182 ms, median 140; end minus target -0.3 to +0.5 degrees), E9 PASS. Ledger row 50, raw log `Notes/hardware/logs/2026-12-31_00-50_code_stage4c_run50_V102_mpy.txt`. Todo items 1 to 3 closed; item 4 (wording) is Alex's.

## 2026-12-31 (committed tree 5aa4cb3 checked against the board runs)

- [project:circuitpython-exp16-planetx] Compile check item 1 done: `mpy-cross` 10.3.0 compiles all 22 `lib/` sources and all 16 `code_stage*.py` of `5aa4cb3` without error (fingerprints in exp16 `ai-notes/2026-12-30_board-set/fingerprints_commit5aa4cb3.txt`). Only `planetx/motor.py` differs from run 49 (`5e7d9e8` against `81db38e`); changing the stall text "degrees from its target" back to "degrees before its target" in a scratch copy gives `81db38e` exactly, so the message text is the only functional difference. The benches `code_stage4c.py` (`95e77fc`), `code_stage4e.py` (`bd83170`) and `code_stage4j.py` (`aa0d3aa`) equal the tested ones. C32 written in `Notes/hardware/EF05071_smart-brick-motor.md` (conclusion, digest bullet, index row, counters C1 to C32; uncommitted). Open: board confirmation on the committed tree (deployment 50 of 58, needs Alex's go); the CONCLUSIONS row was written by the review chat.

## 2026-12-30 (board run 49, V 1.0.2: small moves PASS; board set complete)

- [project:circuitpython-exp16-planetx] Alex kept B plus C after the B-cost question (59 to 175 ms before a back-to-back move, against C alone leaving about 17% of such moves 3 to 5 degrees short) and confirmed motors C on M3 and D on M4 after the Nezha swap. Deployment 49 of 58: `motor.mpy` (comment-only change since run 48, all 22 `-O3` fingerprints equal) and `code_stage4j.py`. `RESULT SMALLTURN PASS`: 144 moves, 2 and 3 degrees 0 of 96 failed, 1 degree 0 of 48 flagged; Alex saw motor C, then D, then the green check. Board set on V 1.0.3 (runs 43 to 46) and V 1.0.2 (runs 47 to 49) is complete. Open: Alex commits, then fingerprints of the committed files are compared with the log headers; finding C32 and the persona CONCLUSIONS entry are still to write.

## 2026-12-30 (board run 48, V 1.0.2: stress PASS, 0 stray zeros)

- [project:circuitpython-exp16-planetx] Deployment 48 of 58: `motor.mpy` (comment-only change since run 47, all 22 `-O3` fingerprints equal) and `code_stage4e.py` (`TRACE = False`). `RESULT STRESS PASS` in 35 s on V 1.0.2: reads [1001, 567], turns finished [11, 9], cut short [49, 51], stops 313, retries 223, **stray zeros 0**, read errors 0. Alex applied the corrected V 1.0.2 comment in `_halt_and_read_tenths`. Next: run 49 small moves on V 1.0.2 (Alex presses A).

## 2026-12-30 (board run 47, V 1.0.2: E15 and the library checks PASS)

- [project:circuitpython-exp16-planetx] Deployment 47 of 58 (Nezha swapped to V 1.0.2 by Alex). New `motor.mpy` because Alex had removed the class-level default of `_at_rest_from` (fingerprint changed `e373e5a...` -> `81db38e...`, `__init__` still sets it). **E15 PASS 40 of 40 by arrival on V 1.0.2**, waits 63 to 174 ms (median 119): the run-out after a fast short move exists on V 1.0.2 as well; E0 to E14 all PASS (E6 INFO), E10 twice with Alex watching. The comment in `_halt_and_read_tenths` that says the count was final 20 to 50 ms after an arrival on V 1.0.2 should be corrected (proposed to Alex, not edited). Next: run 48 stress (V 1.0.2, trace off), run 49 small moves (Alex presses A). Deployments 47 of 58.

## 2026-12-30 (board run 46, V 1.0.3: small moves PASS; V 1.0.3 set complete)

- [project:circuitpython-exp16-planetx] Deployment 46 of 58: `code_stage4j.py` only (the library was byte-equal to the rebuild from the then-current `motor.py`; Alex edits it for comments and docstrings only and agreed that I test the current version). `RESULT SMALLTURN PASS` (2 and 3 degrees 0 of 96 failed, 1 degree 0 of 48 flagged); Alex watched both motors and the green check. New in the raw log headers: the `mpy-cross -O3` fingerprint (git blob of the output; no line numbers, so comment, docstring and blank-line edits do not change it) of every library source, to show later that the committed `motor.py` is functionally the tested one (`ai-notes/2026-12-30_board-set/fingerprints_run46.txt`, sources in `src46/`; runs 43 to 45 have no fingerprint). V 1.0.3 is now done: E15 (runs 43, 44), E0 to E14 (43, 44), stress (45), small moves (46). Next: V 1.0.2 (Alex swaps the Nezha): E15 and library checks, stress, small moves.

## 2026-12-30 (board run 45, V 1.0.3: stress PASS, 1 stray zero)

- [project:circuitpython-exp16-planetx] Deployment 45 of 58: `motor.mpy` (rebuilt: Alex had edited `motor.py` at 22:07, after run 44's build) and `code_stage4e.py` (`TRACE = False`). `RESULT STRESS PASS` in 36 s: reads [1001, 562], turns finished [12, 11], cut short [48, 49], stops 310, retries 236, **stray zeros 1**, read errors 0. Rule agreed with Alex (0 to 3 with PASS and 0 read errors: report, do not block): reported, not blocking. Alex asked for logs for reproducibility: the ledger's section 1 has a new rule (header names every blob, base commit, `mpy-cross` version, Nezha state; `cmp` after the write), applied to runs 43 to 45. Next: run 46 `code_stage4j.py` (Alex presses A), then V 1.0.2 (Alex swaps the Nezha).

## 2026-12-30 (board run 44, V 1.0.3: final values and the folded state variable pass)

- [project:circuitpython-exp16-planetx] Deployment 44 of 58 (6 files: `motor.mpy` with 300 ms, 40 ms, `_ARRIVED_TOLERANCE`, `_at_rest_from`; four files from Alex's edits; autorun E15 then E14). **E15 PASS 40 of 40 by arrival** (waits 57 to 172 ms, median 139; end minus target -0.5 to +0.5 degrees) and **E14 PASS** (all 5 steps; the result run 43 had lost). The write did not start the program: the board was in the REPL after my port checks, and an unbuffered capture showed nothing for 5 minutes; one Ctrl-D started it (not a deployment). Lesson: after any REPL session, expect to restart with Ctrl-D, or check the console before waiting. Next: run 45 stress with the trace off (Alex's go), run 46 `code_stage4j.py` (Alex presses A), then V 1.0.2.

## 2026-12-30 (state folded into one variable; renames; Alex's constants)

- [project:circuitpython-exp16-planetx] Alex set `_NEAR_STOP_MS` 40 and `_ARRIVAL_SETTLE_MS` 300; `_ARRIVED` renamed `_ARRIVED_TOLERANCE` (his choice). Alex found `_may_move` False after an arrival misleading (the shaft still runs on 59 to 175 ms): chose option 2, **`_may_move` and `_arrived_at` folded into `_at_rest_from`** in `motor.py` (`None`: the controller may still drive the shaft, stop first; a tick: the controller has finished, the shaft stands still from that tick on; `_finish_move` sets it `_ARRIVAL_SETTLE_MS` ahead, the stop-and-settle path and the end of `go_home` set it to now). Suite **1669 passed**, 8 of 8 scratch-copy mutants of the new logic killed, `mpy-cross` compiles. Notes: D-ZR42, `motor-review-todo.md`. Board: run 44 not yet done (waiting for Alex's go).

## 2026-12-30 (board run 43, V 1.0.3: the fix works; E14 result lost)

- [project:circuitpython-exp16-planetx] Deployment 43 of 58 (Alex granted 10 more, limit 58). **E15: 40 of 40 long turns after a short fast one ended by arrival** (run 42 without the fix: 7 of 40 hung); end minus target -0.3 to +1.1 degrees; no stillness exit; longest pause inside a move 0 ms. B cost: the start read waited **59 to 175 ms** (median 139) for the shaft to stand still, not the 20 to 60 ms estimated; `_ARRIVAL_SETTLE_MS` kept at 300 (I had set 350; Alex chose 300 and lowered `_NEAR_STOP_MS` 60 -> 40; docstrings trimmed to reference the notes). E0 to E9, E10 twice (Alex watched), E12 PASS. Port checks 1 to 7 of exp16 `Notes/l2-l3-board-check.md` pass; `average_lux(70)` 67 to 73 ms (L5 closed).
- Mistake: I ended the serial capture (SIGINT) at 20:49:10 while E14 still ran, so E14's steps 2 to 5 are not logged; I took Alex's "green check" message as the end of the program. The capture script prints through a block-buffered pipe, so progress arrived in 8 KB blocks and the end line was not visible. Next time: capture with `python -u`, and stop it only after the `AUTORUN done` line is seen.
- Decisions pending with Alex: B's real cost (up to 175 ms for a move that follows an arrival at once; Alex chose B on an estimate of 20 to 60 ms); run 44 plan (final library with T 350, E15 and E14 again on V 1.0.3).

## 2026-12-30 (turn-hang fix B plus C applied on the host; board runs 43 to 48 pending)

- [project:circuitpython-exp16-planetx] Alex said "apply". `lib/planetx/motor.py` (uncommitted, on Alex's interim commit `bfa43e4` after `f5ecc26`): **B** `_arrived_at` (set in `_finish_move`) and a wait for stillness without a stop in `_halt_and_read_tenths` when the start read comes less than `_ARRIVAL_SETTLE_MS` (300) after an arrival, falling back to stop-and-settle for a shaft turned by hand; **C** a quiet-stretch exit in `_wait_turned` (`_NEAR_STOP_TENTHS` 100, `_NEAR_STOP_MS` 60, `_STALL_MS` 500, stop then `MotorError` naming the distance). `turn` and `go_to` docstrings, D-ZR42, T11.5 closed.
- Tests: new `tests/test_planetx_turn_after_arrival.py` (12) with model options `settle_after_move`, `start_shift`, `reply_at_request`; four old tests changed (held-shaft wait-for-ever test removed, stage4i V3 test now expects `MotorError`, pause added to the "next turn does not settle" test, B off in one scripted-read driver test). Suite **1668 passed**. Mutants on a scratch copy: 12 of 12 killed after two assertions were added (`_may_move` after the settle fallback; a creeping shaft is not stalled); the `quiet_since` reset at the flip to `started` is equivalent in practice. The model could not reproduce the board's hang from the run-on alone (its reads take 14 ms, the board's 7): the hang is reproduced by `start_shift` (the shaft stands 4.5 degrees behind its start read), B by `settle_after_move`.
- Bench: E15 prints per long turn the start-read wait, arrival or stillness exit, and the longest pause inside the move; a stillness exit makes E15 FAIL. E14 pauses 400 ms after its arrived move so that its "from rest" timing is not B's wait. `code_stage4e.py` `TRACE = False`. `mpy-cross` 10.3.0 compiles the three files.
- Pending: Alex's answers (stray zero as a blocking flag; 4 more deployments, 6 left cover runs 43 to 48 exactly), then runs 43 to 48. No board was attached to this Mac at the start (no CIRCUITPY volume, no usbmodem port).

## 2026-12-30 (orchestrator overview refreshed)

- [project:circuitpython-exp16-planetx] Rewrote exp16 `Notes/orchestrator-overview.md` for a cold orchestrator: done work in broad strokes; pre-release pending P1 hang fix, P2 board set, P4 L2/L3 board check. Pin: HEAD `f5ecc26`, suite 1653, deployments 42 of 48.

## 2026-12-30 (catch-up: L2/L3 committed; board check still open)

- [project:circuitpython-exp16-planetx] Cold-AI status after commit `f5ecc26`. Host: wrong-port `ValueError`; whole-jack occupancy; deinit logs and returns. Suite **1653 passed**. Open: board check `Notes/l2-l3-board-check.md`; L5 `average_lux(70)` timing; per-wire student API; L4 token docstring; motor turn-after-arrival hang; remaining pre-release board set. This persist pass is uncommitted. CodingTutor dirty files are a different project.

## 2026-12-30 (crash `_deinit` docstring kept)

- [project:circuitpython-exp16-planetx] Alex kept the crash `_deinit` docstring “Releases the port currently occupied by this crash sensor (if any). Never raises.” He treats “port” there as covering the switch pin and the jack.

## 2026-12-30 (release_jack / button deinit never-raises docs)

- [project:circuitpython-exp16-planetx] Alex documented `Port.release_jack` and button `_release_port` / `deinit` as never raising. Fixed a double space in one comment. Claims hold: `release_wire` only masks `_claimed`.

## 2026-12-30 (`_Switch._deinit` documented as not raising)

- [project:circuitpython-exp16-planetx] Alex: document that `_Switch._deinit` does not raise. Crash `_deinit` calls `super()._deinit()` with no second catch. Host suite **1653 passed**.

## 2026-12-30 (light `deinit` drops `adc` local)

- [project:circuitpython-exp16-planetx] Alex: skip the `adc` local in light `deinit`. Firmware `deinit` runs first, then `_adc` is set to `None`. Host suite **1653 passed**.

## 2026-12-30 (light deinit frees jack; button `_deinit` drops `keys` local)

- [project:circuitpython-exp16-planetx] Alex: skip the `keys` local in `_Switch._deinit`. Light `deinit` logs `AnalogIn.deinit` errors and still releases the jack. Host suite **1653 passed**.

## 2026-12-30 (button scanner deinit logs and swallows)

- [project:circuitpython-exp16-planetx] Alex: fix button-module `deinit` so a scanner error on C does not skip D or leave the jack claimed. `_Switch._deinit` logs `Keys.deinit` errors and continues. Host suite **1652 passed**.

## 2026-12-30 (flatten deinit cleanup; motor deinit swallows)

- [project:circuitpython-exp16-planetx] Alex: drop `finally` on crash and strip `deinit` now that those methods swallow; put cleanup after `try`/`except`. Motor `deinit` now logs a failed stop and still frees the port. Host suite **1651 passed**.

## 2026-12-30 (strip and crash deinit log and swallow)

- [project:circuitpython-exp16-planetx] Alex: drop the re-raise in strip and crash `deinit`. Firmware or scanner errors are logged with `print_exception`; cleanup still runs; `deinit` returns. Motor `deinit` still re-raises after freeing the port. Host suite **1651 passed**.

## 2026-12-30 (crash deinit frees the jack if scanner deinit raises)

- [project:circuitpython-exp16-planetx] Alex: fix crash `_deinit` like the strip. Logs with `print_exception`, releases the jack in `finally`, then re-raises. Host suite **1651 passed**. Not committed.

## 2026-12-30 (crash `_port` docstring drops `_from_queue`)

- [project:circuitpython-exp16-planetx] Alex asked what `_from_queue` was, then to drop it from the `_port` docstring. The field doc now says `_port` is `None` after `deinit()` or when construction never claimed a jack.

## 2026-12-30 (crash sensor `_port` docstring)

- [project:circuitpython-exp16-planetx] Alex added `_port` on `PlanetXCrashSensor` and asked to fix the docstring. `_port` tracks the claimed jack, not deinit: Button `_state` does that, and a `_from_queue` sensor is live with `_port is None`. `deinit` must still leave `_port` as `None` so a second call does not release a jack a new sensor claimed. `_deinit` now reads `self._port` (class default makes `getattr` unnecessary). Host suite **1650 passed**.

## 2026-12-30 (strip deinit frees the jack if NeoPixel.deinit raises)

- [project:circuitpython-exp16-planetx] Alex asked whether catching `_pixels.deinit()` would free the jack, and to log the exception. `deinit` now logs with `print_exception`, clears `_pixels`, releases the jack in `finally`, then re-raises. Host suite **1650 passed**. Not committed.

## 2026-12-30 (GPIO constructors assign fields only on success)

- [project:circuitpython-exp16-planetx] Alex: drop the `None` pre-init and failure reset of `_pixels` / `_port` / `_token`. LED strip, crash sensor and button module now assign those fields inside the constructor `try`, matching the light sensor. The strip keeps a local `pixels` so a later failure can still `deinit` a created `NeoPixel`. Host suite **1649 passed**. Not committed.

## 2026-12-30 (NeoPixel init failure deinits pixels)

- [project:circuitpython-exp16-planetx] Alex asked to tidy `_init_strip` failure: if `NeoPixel(...)` succeeded and a later line raised, `except` now deinits `_pixels` before `release_jack`. Fields start as `None` so the except path is safe.

## 2026-12-30 (L5: time average_lux(70) on the board)

- [project:circuitpython-exp16-planetx] Alex: add a lower-priority TODO for the next board-run series. Measure how long `average_lux(measurements=70)` takes on the light sensor; the DarknessWatcher example now waits 300 ms before `is_dark()`. Unmeasured. Records: exp16 `Notes/library-review-todo.md` L5, `Notes/l2-l3-board-check.md`.

## 2026-12-30 (claim_wire / release_wire rename)

- [project:circuitpython-exp16-planetx] Alex: rename `claim_wires` / `release_wires` to `claim_wire` / `release_wire`. `claim_jack` / `release_jack` still claim and release both bits. Tests and hardware notes updated.

## 2026-12-30 (GPIO Adapter kept as splitter base)

- [project:circuitpython-exp16-planetx] Alex kept the `ports.py` wording that two one-wire devices can share a Nezha GPIO port via the ELECFREAKS GPIO Adapter EF05052. He treats that adapter as the technically critical part, essentially the base of a cable splitter. Hardware note updated: `Notes/hardware/EF05052_gpio-adapter.md`.

## 2026-12-30 (Alex occupancy comment: typos fixed)

- [project:circuitpython-exp16-planetx] Alex rewrote the `ports.py` occupancy comment. Fixed typos: "supports already" → "already supports"; "with of" → "of"; "techncially" → "technically"; "its" → "it's". Flagged: the GPIO Adapter is a breakout, not the splitter that puts two devices on one jack; current drivers still claim both wires.

## 2026-12-30 (ports.py occupancy comments made self-contained)

- [project:circuitpython-exp16-planetx] Alex: no lookup to Token or Notes from `ports.py` occupancy comments. Rewrote the bit-mask block and the `Port.__init__` maintainer comments so the two bits, S1/S2, and claim/release operations are stated in place.

## 2026-12-30 (S1/S2 occupancy masks and GPIO adapter note)

- [project:circuitpython-exp16-planetx] Alex: keep `claim_jack` / `release_jack`. Added Token-style `_S1_MASK` / `_S2_MASK` and `claim_wires` / `release_wires`; convenience methods claim/release both. Hardware note: exp16 `Notes/hardware/EF05052_gpio-adapter.md`. Host suite **1649 passed**. Not committed.

## 2026-12-30 (L2/L3 applied on host)

- [project:circuitpython-exp16-planetx] Alex go-ahead. Applied wrong-port `ValueError` on light, crash, button, LED; GPIO jack occupancy as packed bits on `Port._claimed` (not a `set`); crash example already J4. Host suite **1648 passed**. Not committed. Board check still open: exp16 `Notes/l2-l3-board-check.md`. Per-wire split pending: `Notes/gpio-wire-occupancy.md`.

## 2026-12-30 (L2/L3 decisions; occupancy in apply; docstring J4)

- [project:circuitpython-exp16-planetx] Alex: 2026-12-28 L2/L3 decisions stand; GPIO occupancy raises in the same apply; keep `ValueError`; real `Port` test fakes. Crash docstring example moved J3→J4. Per-wire split is pending (`Notes/gpio-wire-occupancy.md`); `Port` claims pins, not a boolean. Board check written, not run: `Notes/l2-l3-board-check.md`. Button/LED type checks recommended, not confirmed. Constructor apply still gated.

## 2026-12-30 (L2/L3 plan: two defaults confirmed)

- [project:circuitpython-exp16-planetx] Alex confirmed: keep `ValueError` for the light and crash wrong-port errors; switch the host-test fakes to real `Port` objects. He asked for a brief restatement of the 2026-12-28 decisions and of the deferred items (GPIO occupancy, button/LED type checks, crash docstring J3, board run). Execution still gated. Plan: exp16 `Notes/l2-l3-execution-plan.md`.

## 2026-12-30 (occupancy scope for ports)

- [project:circuitpython-exp16-planetx] Alex: one device per GPIO jack J1–J4 and per motor connector M1–M4; the four IIC jacks share one bus with the motor controller, so I2C has no per-jack occupancy. Matches `lib/planetx/ports.py` and `i2c.py`. Motor ports already record `in_use`; GPIO ports do not. L2/L3 type-check plan unchanged and still unexecuted. Records: exp16 `Notes/library-review-todo.md` L3, `Notes/hardware/README.md`, persona `concepts/nezha.md`.

## 2026-12-30 (L2/L3 plan drafted, not executed)

- [project:circuitpython-exp16-planetx] Drafted exp16 `Notes/l2-l3-execution-plan.md`. L2/L3 still unfixed at HEAD `960b6d4`. A strict `isinstance(..., Port)` check will reject current light-test `SimpleNamespace` fakes and the crash-test fake `_Port`; the plan switches those tests to real `Port` objects. Execution waits for Alex's explicit apply. Port-in-use, button/LED type checks, and board confirmation left out as diminishing returns for this pass.

## 2026-12-30 (release gate and neopixel review)

- [project:circuitpython-exp16-planetx] Alex: `neopixel.py` review is already done. First-release gate: (1) he has reviewed all library code and is happy with the student-facing API and the library design, essentially completed; (2) stress tests pass without flags and without additionally discovered risks. On-board testing is already ongoing. Still unanswered: the stress-script `_prepare` change, whether L2/L3 still gate release, and commit timing. Records: exp16 `Notes/orchestrator-overview.md`, `Notes/prompts.md`.

## 2026-12-30 (orchestrator overview)

- [project:circuitpython-exp16-planetx] Wrote exp16 `Notes/orchestrator-overview.md` for a cold orchestrator: done work, open items O1 to O16, priorities, whether a cold AI can close each item, complexity/risk, and Alex time when it cannot. Pointers: `README.md` § Further reading, `CONTEXT.md`. Board set still at run 34 (3 stray zeros). Suite 1635. Release gate still undefined.

## 2026-12-30 (safe coverage-gap tests added)

- [project:circuitpython-exp16-planetx] Alex asked to add the missing tests if that was low risk. Library unchanged; no commit. Added 13 collected tests (suite **1635 passed** in 50.67 s): `go_zero` happy path and default direction; bad `turn` unit; `average_lux` `pause_ms`; `lux()` after `deinit`; light sensor on J4; `I2CDevice.readinto`; `write_then_read` settle; motor speed not an integer; `PlanetXButtonSensor(port=J3)` and `deinit`. Mutants `go_zero` → `go_to(1)` and dropped `turn` unit check now fail. Left unpinned: L2/L3 constructor defects (would lock today’s wrong exceptions). Records updated: `Notes/test-coverage-gap-analysis.md`, `Notes/test-redundancy-analysis.md`, `tests/README.md`.

## 2026-12-30 (cold-AI pass on the coverage and redundancy records)

- [project:circuitpython-exp16-planetx] Alex asked that the analysis results be documented for a later session with no chat history. Tests and `lib/` unchanged. Both records now start with a re-check recipe, decoded labels, and (coverage) the per-file coverage table, unexecuted-line list, probe log, and mutant protocol. Re-checked the same day: coverage totals unchanged; `go_zero` from 100° ends at count 0 (`SHORTEST`, `COUNTERCLOCKWISE`) or 3600 (`CLOCKWISE`); surviving mutants still leave 697 library tests green (11 bench loaders fail on a scratch copy without `code_stage*.py`); speed-0 mutant still caught. Pointers: `README.md`, `tests/README.md`, `CONTEXT.md`, `CONCLUSIONS.md`. Tooling note: `concepts/tooling-host-testing.md` now records that `coverage` 7.18.1 is in the exp16 venv.

## 2026-12-30 (coverage and redundancy analyses of `a70e0ee`)

- [project:circuitpython-exp16-planetx] Independent host-test pass; tests and `lib/` unchanged; no commit; no `mpy-cross`; no board run. Suite **1622 passed** in 50.83 s. Branch coverage of `lib/`: 97% statements, 96% branches (`coverage` 7.18.1, installed by Alex). Records rewritten in place: exp16 `Notes/test-coverage-gap-analysis.md`, `Notes/test-redundancy-analysis.md`. Pointers updated in `README.md`, `tests/README.md`, both review-todo files. No large redundancy. Closed since 2026-12-27: `turn(0)`, timed turns, short moves, `start(0)`, `go_to` next to its target. Still unpinned: `go_zero()` happy path (mutant `go_to(1)` survived 697 motor tests), bad `turn` unit (dropped check survived). L2/L3 constructor errors re-probed, still the open library items. Display and strip: stop, diminishing returns. Finding row in `CONCLUSIONS.md`.

## 2026-12-30 (phase transition, about 03:45) — turn-hang fix goes to a fresh chat

- [project:circuitpython-exp16-planetx] State: HEAD `f5ecc26` (Alex: GPIO jack occupancy, wrong-port checks, safer `deinit`; host suite 1653 passed; `motor.py` hang path
  unchanged). Turn-hang fix decided (Alex): B plus C, `MotorError` beyond the tolerance; values proposed, "apply" still open. Implementation plan: exp16
  `Notes/motor-turn-hang-fix-plan.md` (code changes, 11 host tests, bench changes, board runs 43 to 48 with pass rules); decision record `Notes/motor-turn-after-arrival-hang.md`.
  Board: V 1.0.3 Nezha on the rig, our libraries on the board as `.mpy` of `a70e0ee` (not yet `f5ecc26`); 42 of 48 deployments used, 4 more asked for. Open with Alex: the 500 ms
  window before `MotorError`, T measured in run 43, whether a stray zero blocks the release, the trace switch of `code_stage4e.py`. Handoff prompt (local): exp16
  `ai-notes/2026-12-30_board-set/turn-hang-fix-handoff-prompt.md`.

## 2026-12-30 (about 01:00) — pre-release board set started: run 34 stress PASS, but 3 stray zeros

- [project:circuitpython-exp16-planetx] Alex copied the library of `a70e0ee` to the board himself (checked identical file by file), parked `code_stage0.py` as `/code.py`, power-cycled the
  Nezha (V 1.0.2). Run 34 (`code_stage4e.py`): `RESULT STRESS PASS`, **stray zeros 3**, read errors 0; ledger row 34 of exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md`, raw log
  `Notes/hardware/logs/2026-12-30_00-59_code_stage4e_run34_V102.txt`. The retry-drop gate (D-ZR37) is not met. Likely cause (`unverified`): a counter artefact, not a controller fault.
  After a power cycle motor 1 starts at exactly 0 and stays near it, so a real 0 read at rest whose repeat comes after the shaft began to move counts as stray. Stress runs that started with
  motor 1 at 0 (runs 6 and 34, both after a power cycle) gave 2 and 3; the four others gave 0. Run 6's 2 stray zeros were attributed to the short cool-down; that attribution is confounded.
  Waiting for Alex: proposed bench change (both motors turned away from 0 in `_prepare`), 5 to 6 more deployments, `mpy-cross` use. Side finding: `code_stage4c.py` `_allow_low_speeds`
  (E11, E13 only) calls the library's `_ensure_valid_speed` with a removed second argument; harmless for valid speeds, a `TypeError` instead of `ValueError` for invalid ones.
- Alex granted 10 more deployments (limit 48) and `mpy-cross`; decided the remaining runs use the library as `.mpy` (student install; `.py` sources fill most of the drive: 488 KB of own
  libraries as `.py` against 41 KB as `.mpy`). He wiped CIRCUITPY (`storage.erase_filesystem()`); run 35 (whole `lib/` as built under exp16 `ai-notes/2026-12-30_board-set/mpy/`,
  `code_stage4c.py` E0 to E10, 7, 10, 12, 14) all PASS, E14's new steps included. Lesson: Thonny leaves the board in its raw REPL; Ctrl-D alone only answers `OK`, Ctrl-B then Ctrl-D reboots.
- Applied on Alex's "apply": `code_stage4e.py` turns motor 1 away from 0 too and prints the preparation's stray zeros apart; `code_stage4c.py` low-speed helper fixed; host suite 1635 passed.
  Run 36 (V 1.0.2, power-cycled): PASS, 1 stray zero in the preparation (fits the counter explanation) and **1 real stray zero during the test** (no window held 0). The retry stays
  (D-ZR37); cause not known. Status `evidence-supported` for "real single stray zeros still occur on the final library, about 1 in 1600 angle reads in this run", one run.
- Run 37 (`code_stage4j.py`, V 1.0.2): SMALLTURN PASS, green check (Alex watched). Motors C on M3, D on M4 in every run of this set (Alex). `code_stage4e.py` got a bus trace (`_BusTrace`:
  proxy of the controller's I2C device plus a wrapped `read`; prints the last 16 frames and replies at each stray zero; host test added; suite 1636 passed). Run 38 (traced, Nezha not
  power-cycled, on 13 min): 0 stray zeros, 0 all-zero replies; the trace slows reads about 20 %. Hypothesis (`unverified`): stray zeros come in the first minutes after a Nezha power-on
  (runs 6, 34, 36 had them, all started within minutes of a power cycle; runs 11, 30, 38 did not, older libraries for 11 and 30; run 23 is the exception, 4 min after power-on, 0). Next: traced run after a power cycle.
- Run 39 (traced, right after a power cycle): 0 stray zeros in the test, so the power-on hypothesis is weakened (Alex: the trace's latency may make stray zeros rarer; a traced 0 is weaker
  evidence). Its preparation stray zero was traced: M4 at the real power-on count 0, zero replies at rest, the move frame, then `0B 00 00 00`: the counter artefact observed directly.
  Final library, test phases of runs 36, 38, 39: 1 real stray zero. Reproducibility: the compiled-library method (mpy-cross command, manifest, autorun variants) is now § 3 of exp16
  `Notes/hardware/EF05071_speed-and-arrival-log.md`; the build and variants under exp16 `ai-notes/2026-12-30_board-set/` are rebuildable from the ledger rows.
- Alex agreed: the zero retry stays for the release. Board moved to the V 1.0.3 Nezha. Run 40 (traced stress): PASS, 0 stray zeros. Run 41 (`code_stage4c.py`, V 1.0.3, in progress at
  02:47): E0 to E8 PASS, **E9 FAIL**: M4's 6th move `turn(720, CCW, 30%)`, right after an arrived `turn(45, CCW, 100%)`, did not end within 12 s; reads alive (M3 10 of 10, M4 travel
  -43 against -45 expected after that move, so the shaft likely finished). Hypothesis (`unverified`): after an arrived move the library skips the settle (`_may_move` False,
  `_finish_move`), so the next start read can be taken while the shaft still finishes a fast short move; if it moves more than 3 degrees after the read, the target is missed and the
  wait has no time limit. The settle shortcut is in the library since commit `176b2a4` (2026-12-21); E9 passed with it on V 1.0.3 once (run 22): the case is intermittent. Raw evidence: the E9 lines of run 41.
- E15 added to `code_stage4c.py` (`_TurnRecorder` wraps two methods per motor object; two host tests incl. the hang path; suite 1638 passed). Run 42 (V 1.0.3): **hypothesis
  confirmed** (`evidence-supported`, one rig): 7 of 40 `turn(720, speed=30)` right after an arrived `turn(45, speed=100)` hung, each standing still 3.1 to 5.0 degrees short of the
  target; start count -4.5 to +9.1 degrees from the arrival count; E9's lists hung again. Library bug in `_finish_move` / `_wait_turned`; fix options proposed to Alex, no edit yet.
- Decision record for this bug (finding, mechanism with line numbers, run-42 table, options A/B/C with costs and Alex's comments, proposal B (300 ms) plus C (60 ms stillness window,
  10-degree tolerance, `MotorError` beyond), open risks, plan after "apply"): exp16 `Notes/motor-turn-after-arrival-hang.md`. Alex: A too costly (applies to every move); likes C as a
  fallback with a tolerant check and asked for a window below 200 ms; likes B for its small overhead. Waiting for "apply". Resume there.
- Alex chose B plus C (`MotorError` beyond the 10-degree tolerance: T11.5's held-shaft decision of 2026-12-28 reversed). Refinements proposed and recorded in the same note:
  back-to-back reads during the 60 ms stillness window (Alex: poll jitter), 500 ms before the `MotorError` (a brief touch must not raise), B's T = 300 ms for the first board run
  and then about twice the measured arrival-to-rest time. Still waiting for "apply".

## 2026-12-30 (phase transition) — `motor.py` review complete; the pre-release board set is next (fresh chat)

- [project:circuitpython-exp16-planetx] State at handoff: commit `a70e0ee` on `alex/coding-tutor-planning`; `lib/planetx/motor.py` reviewed and final (Alex), host suite 1622 passed, no board run since run 33 (2026-12-28, V 1.0.2, 33 of 38 granted
  deployments used). Library changes the board has not seen: `start(0)` raises `ValueError` (D-ZR39), a timed `turn` has the start check (D-ZR40), `MotorPort.index` is `MotorPort.number` (D-ZR41),
  `PlanetXSmartMotor._index` is `_motor_number`, `laps_per_sec` prints `/ 100`, `!=` chains for `unit` and `direction`, docstrings. Next: the board set on both Nezhas (`code_stage4e.py` stress with
  0 stray zeros as the gate for dropping the zero-angle retry, `code_stage4c.py` E0 to E10, 7, 10, 12, 14, `code_stage4j.py`), then the retry drop with Alex's OK and one stress run per Nezha.
  Records added at the close of the motor-driver work: tuple-in-membership-test note in `concepts/circuitpython-runtime-memory.md`, `CONTEXT.md` deploy row corrected (the agent writes under Alex's grants), a `MONITORING.md` watch on failure causes that do not trigger the listed check.
  `Notes/test-coverage-gap-analysis.md` is marked OUTDATED (pinned to `f14014f`, 1521 tests; pointers in `README.md`, `tests/README.md`, both review lists marked); a new analysis of `a70e0ee` is handed off in
  `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/ai-notes/test-coverage-analysis-handoff-prompt.md` (analysis only, replaces the file in place).
  **Superseded later on 2026-12-30:** that analysis is written. Current records: exp16 `Notes/test-coverage-gap-analysis.md` and `Notes/test-redundancy-analysis.md` (HEAD `a70e0ee`, 1622 tests). See the coverage-analysis entry of the same date.
  Orchestrator overview of the pre-release work (done, pending P1 to P8, chat ownership of files): `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/ai-notes/orchestrator-overview.md` (local, gitignored).
  The handoff prompt for that chat is `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/ai-notes/board-set-handoff-prompt.md` (local, gitignored).

## 2026-12-29 (latest) — `start(0)` raises, `_motor_number` rename, timed `turn` start check

- [project:circuitpython-exp16-planetx] Applied on Alex's "apply" / "please implement (incl. tests)"; host suite 1622 passed; no `mpy-cross`; no deployment. `lib/planetx/motor.py`: `start(0)` raises
  `ValueError` (D-ZR39; `stop_allowed` removed; docstring lists the four exception types); `PlanetXSmartMotor._index` renamed `_motor_number` (L5 in `Notes/library-review-todo.md`: `MotorPort.index` to follow
  before release); `turn(unit=SECONDS)` now has the start check (D-ZR40: read after `_START_LIMIT_MS`, the same stop-and-raise inlined at both sites, an expired token returns without error).
  Tests: `NezhaModel` handles unit byte 3; the old "no start check" test is inverted and two tests added. Bench `code_stage4c.py` E14 expects `MotorError` on the empty port M1 (not run on the board).
  Tutor: T4 in `03_open-questions-todos.md` also covers the stale DI-31 "no start check" text.
- [project:circuitpython-exp16-planetx] 2026-12-30: `lib/planetx/motor.py` review finished to the end of the file (Alex: auditor review and manual polishing complete; the library is ready for beta testing
  except the scheduled, largely mechanical pre-release updates in `Notes/motor-review-todo.md` and `Notes/library-review-todo.md` L5). Host suite 1622 passed; no board run since the changes above.
  - Docstrings: `turn` and `go_to` restructured the same way (stop and "does not come to rest within 1 second of that stop ... sends no movement command", then the start check and the held-shaft note,
    then `Raises` for `TypeError`, `ValueError`, `RuntimeError`); student wording "close to its target", "(this rarely matters in practice)", `go_to` explains modulo 360 and `SHORTEST`, `CLOCKWISE`,
    `COUNTERCLOCKWISE` without "forced"; a held shaft stands still, so only "turned by hand" fails the rest check.
  - Code: `unit` and `direction` checks are `!=` chains (no tuple built per call); `_raise_not_turning` inlined at both sites (stop, then `MotorError`); `count is None` message in
    `_halt_and_read_tenths` is "motor M<n>: internal error: the shaft stands still but no count was read"; comments in `go_to` and the `SECONDS` branch of `turn` reflowed to 160.
  - Tests: `test_bench_experiment_14_passes_on_the_model` loses every command for M1 and expects two `MotorError` lines.
  - Checked, no change: every write to `_zero_offset` ends in `% _FULL_TURN` (6 writes in `lib/`, 4 outside it, all in range); `turn(0)` expires the earlier token but sends nothing.
  - `MotorPort.index` renamed `MotorPort.number` (D-ZR41; `ports.py`, `PlanetXSmartMotor.__init__` and two docstring phrases in `motor.py`, `code_stage4i.py`, `test_motor_ports_carry_their_numbers`);
    L5 removed from `Notes/library-review-todo.md`. T9 and T10 of `Notes/motor-review-todo.md` closed as diminishing returns (renames done, top comment and docstrings carry the concepts).
  - Open, not applied: four comments over 160 characters at `motor.py` lines 512, 513, 919 and 1519 (from earlier sessions); the optional "1/10th degree" wording at `go_to`'s `d`.

## 2026-12-29 (later) — review of `motor.py` from `motor_count_tenths` to `set_zero`: student-facing docstrings, tutor to-dos, board float check

- [project:circuitpython-exp16-planetx] Applied on Alex's "apply" / "fix typos"; host suite 1620 passed after each batch; no `mpy-cross`; no deployment. `lib/planetx/motor.py`:
  `motor_count_tenths` (wheel / odometer picture, "rotation" not "turn" or "wrap", comment naming `Notes/hardware/EF05071_smart-brick-motor.md` C16, C17; the stale "not yet checked: COUNTERCLOCKWISE"
  paragraph removed), `_read_speed_count` (unit and sign evidence comment), `speed` / `angular_velocity` (direction recipe now two reads of `motor_count_tenths()` with a 100 ms wait and the
  jitter warning; `await` rule restored), `stop` and `deinit` (token and `go_home` behaviour, "do not use `await`", "repeated `deinit` does no harm"), `set_zero` (integer `degrees`, `TypeError`).
  Wrong statements found and fixed: "currently 2s" at the `_halt_and_read_tenths` stop check (the constant is 1000 ms), "within a few milliseconds" for a stopped wait (the poll is 29 ms).
- Tutor to-dos added to `CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md`: T2 (explain modulo with a clock on demand) and T3 (on-demand mini-lesson on angle, modulo and
  reference frames, six steps, code supplied by the Tutor and verified on the board beforehand). `Notes/motor-review-todo.md` (exp16): new section "Deferred: a signed speed method" (Alex's adaptive
  design: speed read sets the wait, early exit at speed 0, reads every 79 ms, to be settled by experiment).
- Finding (REPL on the board, see `CONCLUSIONS.md`): `n * 0.01` prints noise for 1553 of 18205 hundredths, `n / 100` for none. Applied: `laps_per_sec` divides by 100, its comment points to C31 of exp16 `Notes/hardware/EF05071_smart-brick-motor.md` (new entry, raw log `Notes/hardware/logs/2026-12-29_repl_float-print_BPI-Bit-S2.txt`), host test `test_laps_per_sec_prints_as_plain_hundredths_for_every_raw_reply` in `tests/test_planetx_drivers.py` (fails with the multiplication, checked); suite 1621 passed. MakeCode's number printing was looked up in source by a Haiku subagent and re-read by the AI; report with references and a re-read column: exp16 `Notes/MakeCode/number-to-text.md` (the empty directory `Notes/MakeCode-libraries` (git tracks no empty directory; nothing referenced it), was renamed `Notes/MakeCode` at Alex's suggestion; linked from the `laps_per_sec` comment and from C31); no code change followed. Method note: the board check was a serial REPL session driven from the host with pyserial (Ctrl-C, one-line statements, no file written, no deployment used); a host emulation of 32-bit floats had understated the board's noise.
- Observations from Alex this session, one incident each, `[user]` scope, to promote if they recur: (1) a student docstring says what the thing is, not how it differs from a sibling method;
  (2) step sizes and similar mechanism stay out of student text; (3) a source reference names the file, not only a note number (C16); (4) a comment is labelled "Maintainer" only when it carries
  important context for the maintainer; (5) a proposed code comment (a line starting with `#`) goes in a fenced code block, not a quote block, which renders it as a heading.
- Open: items of the 2026-12-29 entry below still stand (board set on the current library, drop the zero-angle retry before shipping, 13 lines of `motor.py` over 160 characters, T9, T10). Next method
  to review: `start`.

## 2026-12-29 — further review rounds on `motor.py`: the lock moved into the controller, renames, two command buffers (same chat, after the first round)

- [project:circuitpython-exp16-planetx] Applied on Alex's "apply" / decisions; host suite 1617 passed after each batch; `mpy-cross` skipped as agreed; **no board run on the current
  library yet**. `_fill` returns `buf`; `_poll_ms` became the module constant `_POLL_MS`; `_read_count` and `_motor_angle_tenths` inlined; `encoder_tenths` became `motor_count_tenths`;
  `_arrived` became `_finish_move`; `_check_*` became `_ensure_*`; `_stamp` / `_read_after` became `_restart_cooldown` / `_cooldown_expiry`; `_send` inlined into its two callers.
- The lock is owned by `_MotorController`: entry points `read`, `motion_async(token, frame, speed_limit_frame=None) -> bool` (lock, token re-check, optional `0x77` frame, frame, `begin_homing`
  for `0x1D`; raises `RuntimeError` for a homing motor) and `motion_now(frame)` (sync, for `stop` / `start`); `_write_frame` and `_io_lock` are private. The homing family is `_homing`,
  `is_homing`, `begin_homing`, `end_homing`, `wait_not_homing`. Motor policy while homing: async commands await `wait_not_homing`, `start` raises `MotorError`, `_send_stop` sends nothing.
- Two command buffers instead of one: `_sync_command_buf` (`stop`, `start`, constructor: filled and sent in one synchronous step) and `_async_command_buf` (commands that hold a token). The
  remaining rule is local and documented at `_send_move`: fill right after a `token.is_expired` check, with no `await` in between. Origin: Alex rejected "every writer of `_buf` calls
  `_acquire` first" as hard to verify; his two-buffer proposal beat the copy at entry of `motion_async` that the AI had proposed (no per-command allocation).
- Principle recorded: card *A correctness-critical invariant is held by the design, not by an exhaustive search of call paths…* (`universal/CODING_PRINCIPLES.md`, 1 reinforcement, `established` on Alex's word). The duplicate Claude auto-memory file `feedback_say-circuitpython-not-micropython.md` was removed with Alex's OK.
- Parked (in `Notes/motor-review-todo.md`): the homing state moving into `PlanetXSmartMotor`, step 2 service methods, T9, T10, T11.5. Rejected: an async latch instead of polling in
  `wait_not_homing`. Global invariants that remain by convention: `_may_move` (written in 7 places), `motion_now` only for `stop` and `start`.
- Also applied (same chat, host suite 1620 passed): a token guard before the buffer fills in `_send_move` and `_halt_and_read_tenths` (two host tests, mutation-checked); **a race found by Alex's question "do we know the token is not yet expired here?"**: `_wait_turned` called `self.stop()` after an `await` without a token check, so a command that took the motor during that read would have been stopped and its replaced task would have raised `MotorError`; fixed with a check right after each read (test: `test_wait_turned_does_not_stop_a_motor_that_another_command_took_during_a_read`). `_wait_seconds` became `_wait_ms(token, duration_ms)` on `_ticks_ms()` (no `time.monotonic`); `_wait_turned` first poll estimates from `start` and the start of the wait (no `None` branch; one host test hook changed to `not bus.reads`); no tuple per poll (`last_ticks`, `last_count`; also in `_read_until_still`); `_send` inlined; `_arrived` became `_finish_move`. Trap for tests: the `nezha` fixture sets `_may_move = False` on every new motor, so a test that needs the stop branch must set it True.
- Open: board set on the current library (`code_stage4c.py`, `code_stage4e.py`, `code_stage4j.py`; 33 of 38 granted deployments used, ask for about 2 more); drop the zero-angle retry before
  shipping, then one stress run per Nezha firmware; 22 lines of `motor.py` are over 160 characters (not listed yet).

## 2026-12-28 (evening) — Alex's review of the refactored `motor.py` band, first round (same chat, after the 17:05 entry)

- [project:circuitpython-exp16-planetx] Applied on Alex's "apply": the `_ARRIVED` / `_SENT_ONLY` docstring split (the 2 to 5 degree half rule and the C30 evidence now sit in
  `_ARRIVED`, `_SENT_ONLY` keeps the 1-degree rule), one typo fix and a comment rewrite at the read-request buffers in `PlanetXSmartMotor.__init__`. Alex applied three further
  docstring edits himself (the cool-down wording, the `set_zero` sentence, the `start` token note). Host suite 1610 passed after each; no board run needed (docstrings and comments only).
  Checked without change: the controller summary of the sync commands (`_MotorController` docstring) against `start`, `send_frame` and `is_held`.
- Decision (Alex): `start` keeps returning a `Token`, which a caller can ignore (the token is the only way to ask whether a `start` is still the current command; a `bool` would always be
  true). Recorded in `Notes/motor-review-todo.md` § *Considered and not done*.
- Open (Alex's decision): `_fill` returning `buf` so the five fill-then-send pairs become `self._send(_fill(...))`. Checked on a scratch copy with Alex's OK for one `mpy-cross` use: the
  nesting raises `n_state` by 2 in `_send_stop`, `_send_limit`, `start` (plain functions: frames come from the pystack in CircuitPython 10.3.0, no GC heap) and in `_send_move`, `go_home`
  (coroutines: +8 bytes per instance, 0 or 16 after block rounding); the `.mpy` shrinks by 23 bytes. Cost is negligible, the gain is five lines. Concept note updated:
  `concepts/circuitpython-runtime-performance.md` § *A Python function or method call is never inlined*. Nothing applied to `motor.py`.
- For the duration of the refactoring Alex asked to skip the `mpy-cross` size check; the host suite still runs after each edit.
- Correction: the AI wrote "MicroPython bytecode"; Alex: this is CircuitPython. Counted on the card *Before stating how the board behaves ... say "CircuitPython"* (1 reinforcement).

## 2026-12-28 (about 17:05) — refactoring of the unreviewed `motor.py` band applied and checked on the board (from the refactoring chat's summary)

- [project:circuitpython-exp16-planetx] Handoff steps 1 to 5 applied under Alex's "just apply all, I'll review after"; Alex committed them as `74691b4`: helpers `_check_open`,
  `_send_stop`, `_read_count`; `_to_student_reference` inlined; plain `start()` with `MotorError` while another task's `go_home` holds the motor (`_MotorController.is_held()`);
  `start(0)` = stop frame (also dropped silently during homing); `turn(0)` a no-op for every unit (takes the motor, completed token, no frame, does not stop a turning shaft);
  `SECONDS` stops first; `go_to` within 0.5 degrees completes at once; the small-move wait (`_SENT_ONLY`, `_arrived(token, tenths)`); unsigned-speed docstrings. Host suite 1610
  passed (new `tests/test_planetx_motor_commands.py`, `tests/test_planetx_small_moves.py`). The AI's judgement calls and all student docstring wordings await Alex's review
  (`git diff b1e9c68 74691b4 -- lib/planetx/motor.py`); Alex is reviewing and lightly refactoring in parallel.
- Board runs 29 to 33 on Nezha V 1.0.2 (motors C on M3, D on M4): `code_stage4c.py` E0 to E10, 7, 10, 12 all PASS (Alex watched E10); `code_stage4e.py` stress PASS, 0 stray
  zeros; `code_stage4j.py` PASS, 1-degree moves 0 of 48 failed; E14 (new: `start` during `go_home` raises, `start(0)` stops, `turn(0)` no-op, timed turn stops first, `go_to`
  next to its target does not turn) failed once on an `ImportError` (an underscore `const` is not importable on the board: `concepts/circuitpython-runtime-memory.md` § `const()`),
  then PASS. 33 of 38 granted deployments used. Uncommitted after `74691b4`: E14 in `code_stage4c.py`, the `start_moves` test-model flag and the E14 host test, ledger rows 29
  to 33, raw logs `Notes/hardware/logs/2026-12-28_16-*` and `17-00`, `Notes/motor-review-todo.md` reduced to T9, T10, T11.5 and the deferred items.
- Open: Alex's review; then the final board set (`code_stage4c.py` with E14, `code_stage4e.py`, `code_stage4j.py`) on V 1.0.3, and on V 1.0.2 again if the review changes the
  library (up to 6 deployments against 5 left; the V 1.0.3 stress run doubles as the retry-removal check); before the first version ships, drop the zero-angle retry.

## 2026-12-28 (late night) — catch-up chat: CodingTutor motor records brought in line with the exp16 decisions

- [project:coding-tutor] [cross-experiment] With Alex's yes, updated (uncommitted) CodingTutor `tutor-build/DESIGN-INPUTS.md` (DI-30: new small-move and
  speed-sign addendum; the earlier addenda point to it) and `tutor-build/learning-path-draft.md` § 11 (motor update list): moves of 2 to 5 degrees awaited until
  half covered, 1 degree sent only, `turn(0)` no-op for every unit; `speed()` / `angular_velocity()` stay unsigned (C30); `go_home` raises `MotorError` 2 s after
  the zero command (`_HOME_TIMEOUT_MS`, since exp16 `b483695`). Left for the curriculum update after the driver settles: the M2 trap line in the draft and the
  domain sheet `persona-draft/on-demand/exp16-domain-sheet.md` ("`go_home` has no time limit", small moves).
- [project:circuitpython-exp16-planetx] Stale, not fixed (refactoring chat's area): exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md` section 6 items 6 and 7
  still describe `set_zero()` as plain with a blocking read and an awaited `set_zero` as "not needed"; the driver since `b1e9c68` has `async set_zero(degrees=None, *, stop_settle=True)`.

## 2026-12-28 (night) — phase transition: refactoring of the unreviewed `motor.py` band goes to a fresh chat (no-plan handoff)

- [project:circuitpython-exp16-planetx] Alex decided to run the refactoring (T12 B1 to B6, T11 items 1 to 4 and 6, the small-move change) in a different, cold-AI chat. State for it:
  exp16 `ai-notes/2026-12-28_motor-refactoring-handoff/HANDOFF.md` (decisions, order of 5 steps, rules, board routine) beside exp16 `Notes/motor-review-todo.md` T12. Decided
  that day: `turn(0)` no-op for every unit; the whole exp16 folder is the AI's during the refactoring; 10 more deployments granted (29 to 38). Nothing in the band edited yet; the tree was
  clean; baseline 1534 passed. The `motor.py` "apply" rule still holds.

## 2026-12-28 (evening) — constant comments in `motor.py` converted to docstrings (standalone step, Alex's request)

- [project:circuitpython-exp16-planetx] exp16 `lib/planetx/motor.py`, constants `_MIN_SPEED` to `_COMPLETED_MASK`: each `#` comment block or inline comment above or
  beside a constant is now a docstring below it (IDE hover text). Wording unchanged; four constants that shared a comment and `_HALF_TURN` got a one-line
  docstring. Suite 1534 passed, `mpy-cross` ok (29 bytes smaller). Alex was editing the `_MIN_SPEED` docstring himself (my proposed wording: V 1.0.2
  counts, V 1.0.3 clause; not applied). The small-move patch is unaffected except its `_SENT_ONLY` comment block, to be rewritten as a docstring on "apply".

## 2026-12-28 (afternoon) — board check of moves of 1 to 3 degrees (T11 item 2): bench built, two Nezha boards run

- [project:circuitpython-exp16-planetx] Artifacts (uncommitted): exp16 `code_stage4j.py` (bench: `turn` of 1, 2, 3 degrees at 8, 10, 50, 100 percent, both
  directions, 3 repetitions, M3 then M4; per move delay, time to half the amount, end, stillness; speed-sign check; display cue; waits for button A),
  `tests/test_code_stage4j.py` (9 tests), `.vscode/cpfiles.txt` entry, raw log `Notes/hardware/logs/2026-12-28_14-28_code_stage4j_run26_V103.txt`.
  `lib/planetx/motor.py` not edited. Written later the same day with Alex's yes: ledger rows 26 to 28 (`Notes/hardware/EF05071_speed-and-arrival-log.md`, 28 of 30
  deployments used), hardware note C30, `scripts/analysis/small_moves_4j.py`, raw logs of runs 26, 27 (partial) and 28 in `Notes/hardware/logs/`, T11 items 2 and 6 and the T12
  line in `Notes/motor-review-todo.md`. Proposal for `motor.py` (patch, 42 tests, maintainer comment on `_arrived`) is in the exp16 `ai-notes/2026-12-28_small-moves-proposal/`; waits for Alex's `apply`.
- Findings, `evidence-supported`, [domain:nezha-smart-motor]: on V 1.0.3 moves of 2 and 3 degrees: 0 failures in 96 moves (each covered half its amount),
  1 degree failed 8 of 48 (no movement above count noise; 6 of 8 counterclockwise, 6 of 8 on motor D). V 1.0.2 (partial log, then a green check on
  the full run): 2 and 3 degrees 0 failures in 56 logged moves; 1 degree 2 of 28. The speed reply `0x47` carries the magnitude only (469 to 471
  both ways at 50 percent; the count falls or rises by about 21 degrees). Decision (Alex): moves of 2 and 3 degrees are awaited until half the amount
  is covered (tolerance `min(_ARRIVED, tenths // 2)`, written as an `if`); a 1 degree move is sent and not awaited, docstring says it may not turn;
  `speed()` stays unsigned (a signed velocity would be a separate method). Not yet applied to `motor.py`.
- Process lessons: (a) start the serial capture before the human deploys, and never kill a capture whose stdout is redirected to a file (the
  buffered tail is lost: run 27's M4 results and speed-sign lines are gone; a redeploy with the capture running is deployment 28); (b) a bench that
  starts by itself is hard to coordinate: a display message and a button press (`PRESS A`) give the human the start; (c) a verdict rule written
  before the data (all of 1 to 3 degrees on both boards) was split by amount once the data came: re-read the rule against the data.

## 2026-12-28 — motor and sensor decisions recorded (from a CodingTutor chat; no code changed)

- [project:circuitpython-exp16-planetx] Decisions with Alex, recorded only: exp16 `Notes/motor-review-todo.md` T11 (decided / pulled
  back / open per item), new T12 (refactorings before the human review of the `PlanetXSmartMotor` band), and
  `Notes/library-review-todo.md` L2, L3 (light and crash sensors raise a clear `ValueError` on non-J ports). Key: `start()` plain
  again, `MotorError` during another task's `go_home`; `stop()` stays a silent drop there; stall check pulled back; small-move wait
  only after a board check on both Nezha boards (V 1.0.2, V 1.0.3; handed to a parallel chat); `unit=SECONDS` stops first like the
  other units, no start check, docstring in a student's words (decided later the same day). Cross-ref: CodingTutor `tutor-build/DESIGN-INPUTS.md` DI-30 and addenda.

## 2026-12-27 (evening, documentation) — pin the analysed tree; make the test analyses findable

- [project:circuitpython-exp16-planetx] Alex: document the version the two host-test analyses used, and make a cold AI find them from
  records and logs. Tests and `lib/` not edited.
- Pin: branch `alex/coding-tutor-planning`, HEAD `f14014fdae5cc7b7094e4a2c4c7d3f47c2305311`, dirty `lib/planetx/motor.py` (SHA-256
  `7cb449b9…0c96`) and motor tests; full table in exp16 `Notes/test-redundancy-analysis.md` § Analysed tree. Suite still 1521 collected.
- Find paths added: exp16 `README.md` § Further reading; `tests/README.md`; `Notes/motor-review-todo.md`; `Notes/library-review-todo.md`;
  this log; `CONTEXT.md` § Resumption point.

## 2026-12-27 (evening) — host-test functional coverage gaps; tests not changed

- [project:circuitpython-exp16-planetx] Alex asked for functional coverage / edge-case gaps, consulting decided coverage and agreed
  logic vs bugs. Record: exp16 `Notes/test-coverage-gap-analysis.md`. Tests and `lib/` not edited by this pass. Suite still 1521 passed
  (43.90 s) on the working tree (uncommitted motor edits).
- Main gaps: no host test of `turn(..., unit=SECONDS)`, `go_zero` happy path, `turn` of ≤3°, or `go_to` forced direction at the target
  (T11.2–T11.4 confirmed by host probe). Light on I2C/motor port raises `AttributeError` (L2); crash on I2C binds SDA (L3).
- Do not reopen decided non-coverage: F5, F6 (audit xfail is gone; current tests expect `OverflowError`), Unicode whitespace,
  brightness/color checks, display pin lock.
- Pointer added on the redundancy record. Motor review remains Alex's next thread.

## 2026-12-27 — host-test redundancy analysis; tests not changed

- [project:circuitpython-exp16-planetx] Alex asked for a pragmatic analysis of host-test redundancies: only large bloat from a large
  cross-section of overlapping tests; do not consolidate; do not change tests. Record: exp16 `Notes/test-redundancy-analysis.md`.
- Measured: 1521 passed in 43.57 s; 0 identical test bodies; 4 short near-duplicate pairs. Two files hold 1118/1521 collected tests
  (`test_display_core_host.py` 602, `test_planetx_drivers.py` 516). Verdict: size is coverage breadth (noun matrices, layered oracles,
  FakeBus vs `NezhaModel`, display vs strip), not copy-paste. Do not start a consolidation pass unless Alex asks.
- Thin spot noted, not a redundancy: `go_zero` is only hit in driver argument checks (`go_zero` = `go_to(0)`).
- Session-start health: `universal/MONITORING.md` still 32,341 B (> 30 KB); already on `MAINTENANCE_BACKLOG.md`. `CONTEXT.md` 17,547 B
  before this resumption edit. Tests and `lib/` untouched. Motor review remains Alex's next thread.

## 2026-12-26 — motor notes: review list is the one home for open work; open-items note archived

- [project:circuitpython-exp16-planetx] Alex approved making `Notes/motor-review-todo.md` the single home for open motor work (review items
  T9–T11 plus the two deferred options: a pause per motor, and dropping the zero-angle retry once the library is otherwise final), keeping
  `Notes/motor-zero-read-fix-plan.md` as the decisions record (D-ZR1 to D-ZR38), and moving `Notes/motor-zero-read-open-items.md` to
  `Notes/archive/motor-zero-read-open-items.md` (with an archive banner).
- Updated comment/docstring pointers only (no code behaviour change) in `lib/planetx/motor.py`, `code_stage4d.py`, `code_stage4e.py`,
  `code_stage4f.py`, and cross-references in `Notes/motor-zero-read-fix-plan.md`, `Notes/motor-async-read-plan.md`,
  `Notes/hardware/EF05071_speed-and-arrival-log.md`, `Notes/hardware/EF05071_bench-log.md`, and persona `ZERO_READ_BUG.md`. Host pytest suite
  verified green after the comment edits. Uncommitted.
- Executed consolidation items 2, 4, 5, 6, 7 (Alex approved): aligned C17, digest, uncertainty, and `Notes/motor-zero-read-fix-plan.md` to
  the C28 dial check (count = true shaft angle; fixed marked home shared by every motor; jump ~9° short already at 120°); shrunk persona
  `ZERO_READ_BUG.md` (`7,096 → 1,830 B`); refactored `CONCLUSIONS.md` motor rows (`87,960 → 68,785 B`); rewrote `concepts/nezha.md` as
  current-state claims (`21,076 → 11,018 B`) and updated `concepts/_INDEX.md` (`20,460 → 20,276 B`); moved older `CONTEXT.md` (`21,964 → 17,593 B`)
  and `SESSION_LOG.md` (`91,725 → 36,711 B`, 25 entries) verbatim to `CONTEXT.history.md` and `SESSION_LOG.archive.md`; logged in
  `universal/CHANGELOG.md` and updated `MAINTENANCE_BACKLOG.md`.
- Item 3 (Alex approved): kept `Notes/hardware/EF05071_smart-brick-motor.md` as one cohesive file instead of splitting; added top-of-file
  `## Index — read selectively` (stable heading/C-anchor map with role & size cues), condensed & updated `### Digest: read this first` through
  C29 (Index + Spec + Wiring + Digest + Glossary now fit in the first 82 lines), grouped `### Conclusions` under 5 `####` topic headings
  preserving C1–C29 numbering, expanded the board-findings heading without breaking the `"Board findings: the zero-read bug"` prefix used by
  8 inbound references, and updated 3 stale V 1.0.3 / `go_to` lines at the bottom.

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
