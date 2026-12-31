# SESSION_LOG — archive

Older entries of `SESSION_LOG.md`, moved verbatim and in their original order on 2026-12-16 (memory-maintenance cycle 2026-12-16; window rule: the live file keeps the newest entries that fit one Read call). Not a session-start read.

## Moved from SESSION_LOG.md (2026-12-31)

Moved verbatim, newest first, during the 2026-12-31 wrap-up of the turn-hang fix board work (16 entries, `2026-12-30` to `2026-12-31`); `SESSION_LOG.md` keeps one consolidated entry for them.

## 2026-12-31 (run 52: held-shaft check stopped by Alex)

- [project:circuitpython-exp16-planetx] Deployment 52 of 58 (Alex copied `code_stage4i.py` with the extension; board file equal to the snapshot). Step 6 completed in 6028 ms with no visible slow-down (Alex: the motor was too strong to brake by hand). Step 5: the shaft slipped 35 degrees through his grip, then stood still; the library raised the stall error `stopped 684.7 degrees from its target` 0.53 s after the shaft stood still (count steady at 35.3, then 31.9 after the stop frame); the bench judged it by the start-check message, so its rule is too strict for step 5. Alex reported the shaft turning about 30 degrees after he let go, which the log cannot see. Alex then declined all further holding tests because he fears damaging the motor: step 16 stays unrun, the longer trace is not built. Workflow facts of this session: a running read-only capture makes the VS Code serial monitor fail with `Errno 16 Resource busy` (share the capture with `tail -f` on its file); an extension copy by Alex re-enumerates the USB port and ends a running capture ("Device not configured"), so restart it right after the copy; a long run through the REPL needs the capture stopped (one reader) and a helper that sends Ctrl-C, Ctrl-E, the code and Ctrl-D and logs all output. Then a one-time REPL run on M3 (four sets of about 10 turns forth and back at 8, 100, 30 and 70 percent with a homing before and after each set) at Alex's request: all 8 legs ended, all 5 homings completed in 1.0 s with count 0.0, net drift of the pairs +0.5 to +2.2 degrees, 9.0 degrees per second per percent at every speed, about 83 turns; my printed speed column was 10 times too small (stated in the raw log header). Alex confirmed the pointer was back on the mark after each homing ("yes"). Records: exp16 ledger row 52, raw logs `2026-12-31_02-04_code_stage4i_run52_V102_mpy.txt` and `2026-12-31_02-16_repl_m3-endurance-and-homing_V102_mpy.txt`, hardware note C32 point (5).

## 2026-12-31 (board run 51, V 1.0.2: GPIO adapter pad check, mapping confirmed on J4)

- [project:circuitpython-exp16-planetx] Deployment 51 of 58: `code_gpio_adapter.py` as `/code.py` (the library on the board unchanged, the run 50 build). Alex first swapped the motors (D on M3, C on M4) and power-cycled the Nezha. His multimeter readings (DC volts against a G pad): S1 pad 3.30 V with S1 high, S2 pad 3.31 V with S2 high, 0 V on both in every other state, V pads 3.34 V, the two G pads joined; so on J4 the S1 pad follows `Nezha2.J4.pins[0]` (P15, IO15) and the S2 pad `pins[1]` (P16, IO16). Recorded in the raw log header `Notes/hardware/logs/2026-12-31_01-49_code_gpio_adapter_run51_V102_mpy.txt`, ledger row 51, `Notes/hardware/EF05052_gpio-adapter.md` § Measured on J4, the hardware README, CONCLUSIONS (row on the EF05052 pads) and the planetx-nezha hub. The pad order along the header was not recorded. The bench docstring was reworded afterwards (comment only, fingerprint equal to the deployed file's). Next: the held-shaft check, `code_stage4i.py` steps 6, 5 and 16 on M3 (now motor D, the one Alex suspects of an imperfection), deployment 52, snapshot and dry run prepared.

## 2026-12-31 (two board checks prepared, note for the orchestrator)

- [project:circuitpython-exp16-planetx] At Alex's request: (1) new bench `code_gpio_adapter.py` (exp16 root) with `tests/test_code_gpio_adapter.py`: A selects S1 (`Nezha2.J4.pins[0]`, `board.IO15`), B selects S2 (`pins[1]`, `board.IO16`), C puts the selected wire high, D low, at most one wire high, display 1 or 2 (cyan low, red high); Alex measures the adapter's pads with a multimeter; result goes into `Notes/hardware/EF05052_gpio-adapter.md` (S1/S2 still `[unverified on board]`). (2) `code_stage4i.py` updated for the held-shaft check: new step 16 (hold the shaft mid-turn: expect the stall `MotorError`), step 5 and 6 texts and result rules (`_EXPECTED_ERROR`, `_V3_STEPS`), `tests/test_code_stage4i.py` extended; run 20 had judged a firm hold a risk to the gears and run only a fingertip brake. Host suite 1682 passed, `mpy-cross` compiles both. Not deployed: each needs Alex's go and hands (deployments 51 and 52 of 58). Also wrote a paste-ready note for the orchestrator persona (stale "Recommended order", "Questions still open", item 7 of "What has been done", Boot step 4, ownership table in `Notes/orchestrator-overview.md`); the overview's pin rows for the board, P1, P2 and the host suite were refreshed.

## 2026-12-31 (what is left on the board)

- [project:circuitpython-exp16-planetx] Alex closed `motor.py` and asked what board work is left. Answer: none required (runs 43 to 50 complete the set on both Nezhas and the committed tree). Open and optional: the held-shaft `MotorError` mid-`turn` has run against the host model only; `code_stage4i.py` step 6 would check it by hand (its text still says the library has no time limit for the middle of a turn, and its result rule marks a `MotorError` as failed). Stale board status corrected in the ledger status table, `Notes/orchestrator-overview.md` (pin row, P1, P2), `Notes/library-review-todo.md` (L2/L3 board check done) and `Notes/motor-review-todo.md` (retry stays for the release; board set passed). Not touched: the overview's "Recommended order" and "Questions still open" (orchestrator's).

## 2026-12-31 (analysis: "7 percent" in `_NEAR_STOP_MS` against the 8 percent floor)

- [project:circuitpython-exp16-planetx] Analysis only, nothing edited. 7 percent comes from E11 (deployment 13, 2026-12-21: speeds 1, 2, 4, 7, 11 percent; longest quiet stretch within 2 tenths 24 / 9 to 16 / 8 to 9 / 0 ms), which ran before the floor existed; 8 percent comes from E13 (deployment 17: 0 of 100 failed starts at 7 and at 8) and D-ZR34. 8 percent was never traced. Defects found: the docstrings cite C25 for "9 ms at 7 percent" but C25 only says "17 ms at 4 percent and more" (the 9 ms is in ledger section 6 item 10 and D-ZR35); the hardware digest ("valid at >= 8 %, ... <= 9 ms") and the hang record ("8 percent or more (about 9 ms)") blur 7 and 8. Applied on Alex's "apply" (uncommitted): `_NEAR_STOP_MS` docstring in `lib/planetx/motor.py` (comment only, `-O3` fingerprint `5e7d9e8` unchanged), C25 per-speed values, hardware digest bullet and hang-record row; todo item 4 closed.

## 2026-12-31 (board run 50, V 1.0.2: committed tree 5aa4cb3, E15 and E9 PASS)

- [project:circuitpython-exp16-planetx] Alex asked to check that the committed `motor.py` still has the tested behaviour: its AST without docstrings and comments differs from the run-49 source in one string only (the stall error text), so no logic or name changed. Deployment 50 of 58 (8 left, on Alex's go): `motor.mpy` of the commit plus the autorun `(15, 9)`; E15 PASS 40 of 40 by arrival (waits 48 to 182 ms, median 140; end minus target -0.3 to +0.5 degrees), E9 PASS. Ledger row 50, raw log `Notes/hardware/logs/2026-12-31_00-50_code_stage4c_run50_V102_mpy.txt`. Todo items 1 to 3 closed; item 4 (wording) is Alex's.

## 2026-12-31 (committed tree 5aa4cb3 checked against the board runs)

- [project:circuitpython-exp16-planetx] Compile check item 1 done: `mpy-cross` 10.3.0 compiles all 22 `lib/` sources and all 16 `code_stage*.py` of `5aa4cb3` without error (fingerprints kept locally). Only `planetx/motor.py` differs from run 49 (`5e7d9e8` against `81db38e`); changing the stall text "degrees from its target" back to "degrees before its target" in a scratch copy gives `81db38e` exactly, so the message text is the only functional difference. The benches `code_stage4c.py` (`95e77fc`), `code_stage4e.py` (`bd83170`) and `code_stage4j.py` (`aa0d3aa`) equal the tested ones. C32 written in `Notes/hardware/EF05071_smart-brick-motor.md` (conclusion, digest bullet, index row, counters C1 to C32; uncommitted). Open: board confirmation on the committed tree (deployment 50 of 58, needs Alex's go); the CONCLUSIONS row was written by the review chat.

## 2026-12-30 (board run 49, V 1.0.2: small moves PASS; board set complete)

- [project:circuitpython-exp16-planetx] Alex kept B plus C after the B-cost question (59 to 175 ms before a back-to-back move, against C alone leaving about 17% of such moves 3 to 5 degrees short) and confirmed motors C on M3 and D on M4 after the Nezha swap. Deployment 49 of 58: `motor.mpy` (comment-only change since run 48, all 22 `-O3` fingerprints equal) and `code_stage4j.py`. `RESULT SMALLTURN PASS`: 144 moves, 2 and 3 degrees 0 of 96 failed, 1 degree 0 of 48 flagged; Alex saw motor C, then D, then the green check. Board set on V 1.0.3 (runs 43 to 46) and V 1.0.2 (runs 47 to 49) is complete. Open: Alex commits, then fingerprints of the committed files are compared with the log headers; finding C32 and the persona CONCLUSIONS entry are still to write.

## 2026-12-30 (board run 48, V 1.0.2: stress PASS, 0 stray zeros)

- [project:circuitpython-exp16-planetx] Deployment 48 of 58: `motor.mpy` (comment-only change since run 47, all 22 `-O3` fingerprints equal) and `code_stage4e.py` (`TRACE = False`). `RESULT STRESS PASS` in 35 s on V 1.0.2: reads [1001, 567], turns finished [11, 9], cut short [49, 51], stops 313, retries 223, **stray zeros 0**, read errors 0. Alex applied the corrected V 1.0.2 comment in `_halt_and_read_tenths`. Next: run 49 small moves on V 1.0.2 (Alex presses A).

## 2026-12-30 (board run 47, V 1.0.2: E15 and the library checks PASS)

- [project:circuitpython-exp16-planetx] Deployment 47 of 58 (Nezha swapped to V 1.0.2 by Alex). New `motor.mpy` because Alex had removed the class-level default of `_at_rest_from` (fingerprint changed `e373e5a...` -> `81db38e...`, `__init__` still sets it). **E15 PASS 40 of 40 by arrival on V 1.0.2**, waits 63 to 174 ms (median 119): the run-out after a fast short move exists on V 1.0.2 as well; E0 to E14 all PASS (E6 INFO), E10 twice with Alex watching. The comment in `_halt_and_read_tenths` that says the count was final 20 to 50 ms after an arrival on V 1.0.2 should be corrected (proposed to Alex, not edited). Next: run 48 stress (V 1.0.2, trace off), run 49 small moves (Alex presses A). Deployments 47 of 58.

## 2026-12-30 (board run 46, V 1.0.3: small moves PASS; V 1.0.3 set complete)

- [project:circuitpython-exp16-planetx] Deployment 46 of 58: `code_stage4j.py` only (the library was byte-equal to the rebuild from the then-current `motor.py`; Alex edits it for comments and docstrings only and agreed that I test the current version). `RESULT SMALLTURN PASS` (2 and 3 degrees 0 of 96 failed, 1 degree 0 of 48 flagged); Alex watched both motors and the green check. New in the raw log headers: the `mpy-cross -O3` fingerprint (git blob of the output; no line numbers, so comment, docstring and blank-line edits do not change it) of every library source, to show later that the committed `motor.py` is functionally the tested one (kept locally; runs 43 to 45 have no fingerprint). V 1.0.3 is now done: E15 (runs 43, 44), E0 to E14 (43, 44), stress (45), small moves (46). Next: V 1.0.2 (Alex swaps the Nezha): E15 and library checks, stress, small moves.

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

## Moved from SESSION_LOG.md (2026-12-26)

25 entries from `2026-12-19 (night)` (including the interleaved `2026-12-20` USB-C entry) down to `2026-12-11`, moved verbatim and in their original order on 2026-12-26 to bring live `SESSION_LOG.md` back under its ~60 KB one-read window.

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

## Current state (2026-10-10)

Stale snapshot. Live resumption is `CONTEXT.md` § Resumption point. Dated entries below run newest first from 2026-12-07 down to 2026-12-02; the 2026-10 and 2026-11 entries further down are older and not in date order.

Display and button work since the 2026-09-13 on-device confirm is still not re-run on the board. Text API commits `f0612ac` and `0a14ba0` (2026-10-10, local, not pushed): sync `render_string` / `render_number`, and `show_string` / `show_number` end blank. Host `pytest -q` from the experiment root: **283 passed** (2026-10-31). Use the `pytest` entry point; `python3 -m pytest` puts the root on `sys.path`, and `code.py` there shadows the stdlib `code` that `pdb` imports (INTERNALERROR). On-device crop and blank are `unverified`. Board anchor: UID `0740D10F1BE9`, CircuitPython 10.3.0. Where to resume: `CONTEXT.md` § Resumption point.

| Work item | End state | Still open |
|-----------|-----------|------------|
| Stages 0–2 steps 1–10, original Stage 3 | Confirmed on-device 2026-09-11…13. K1/K2/K3 for that code. | — |
| Font spacing | Live `show_string` uses `SpacedGlyphColumnFeeder`. Always one spacer between characters; unknown → tofu; space = 3 columns. | Phase 5: Alex looks at `"STAGE2"` / `"42"` (scroll, end blank) and `"!!"` (fits, then blank). Stage 2 step 12 times the rotate-while-scrolling case with `_scroll_sleep_s` (feeder columns). |
| Button API | `OnboardButtons().button_a.on_pressed(...)`; `PlanetXButtonSensor(port=J3).button_c.on_released(...)` in the 2026-11-27 script (`ButtonCounter`). `ButtonPair` removed. | Confirmed on-device 2026-11-27 for `_IDLE` `"loop"` and `"repeat"`. The 2026-09-13 confirm used `Buttons` / `on_*_pressed`. The file's second `_IDLE = "repeat"` is the one a deploy runs. |
| Rotation during scroll | Stage 2 steps 12 and 13 (`show_string("ROTATE")` with `set_rotation(270)`, `scroll_image` with `set_rotation(180)`). | Not run on-device. |
| LightTower extras | Drivers in `lib/planetx/`: light (`lux`), NeoPixel ring, `PlanetXSmartMotor` (bookmark zero, `stop` returns None), crash via `buttons.Button`. | Stage 4 deployed 2026-11-27: lux and the yellow ring confirmed; motor raised `signed=True` on the board copy. Source sign-extends without `signed=` and is not re-run. `stop` still does not report whether it cut off a live motion. |

## 2026-12-10 (wrap-up) — closing the strip and ring chat

Wrap-up ran and is closed; the durable results live in these homes. Library (merged to master by Alex; motor stays on `alex/PlanetX-motor`): `scroll_rotate` with `start`, clipping once, `_write_wrapped` (contract in the docstring, algorithm and two diagrams in an implementation comment), `ring_leds`, `rotate` wraps with `%`. Measurements: `concepts/circuitpython-runtime-performance.md` § Strip, ring and wait costs (window versus rotate, `%` versus running offset, `rotate` wrap) and `CONCLUSIONS.md` rows dated 2026-12-10. Decision catalogue and new-board test plan: exp16 `Notes/modulo-and-wrap-decisions.md`. Tooling: `python -m pytest` fails where a root `code.py` shadows `code` (`concepts/tooling.md`). Directive evidence: `CODING_PRINCIPLES_EVIDENCE.md` (*Public object descriptions…* count 5, *When finishing a half-written comment…* count 2); the question-versus-edit counter-incident is in `universal/MONITORING.md`. Working scripts (gitignored, may vanish; every figure is already in memory): exp16 `ai-notes/2026-12-10_window_vs_rotate/` (`bench_window_vs_rotate.py`, `bench_offset_update.py`, `bench_rotate_wrap.py`, `RESULTS.md`).

Open: motor hang with no motor attached; Stage 4 on the board with the `Nezha2` ports and the current `_write_wrapped`; scripts for new-board tests T3 to T8; close the `raw % 3600` TODO in `motor.py`. Alex's calibrations this chat: diagrams reuse the file's symbols (`☐` is an off LED); a comment on a derived value gives the reasoning for it, kept short; a question ("can we ...?") gets an answer before any edit.

## 2026-12-10 (evening) — `code_stage4.py` loops; `scroll_rotate` copies windows and takes `start`

- `code_stage4.py` (exp16): the light / ring / motor sequence repeats every 5 s (`_CYCLE_PAUSE_S`) so the hardware can be connected late; light and ring are created once, the motor inside the loop in a `try` (error printed, retried). Not run. Open: Alex reports the motor call hangs with no motor. `PlanetXSmartMotor.__init__` does no I/O (bus opens lazily in `_ensure_bus`), so a constructor probe covers only a missing Nezha board at `0x10`; a board that answers with no motor on M4 would loop in `_wait_delta` (no timeout in `turn`). Asked Alex which case it is; nothing changed in `motor.py`.
- `RainbowRing.scroll_rotate` (`lib/planetx/neopixel.py`): Alex reverted the `_rotate_pixels` version and ruled out using `rotate` ("compute once which subsection is shown, then copy those cells into the pixels"). Now the first frame (picture clipped at the new keyword `start`, default 0, like `render_sequence`) is built once as 8 cells and doubled; each frame is `_write_cells(..., first + direction * (frame % pixel_count))`. A picture longer than the ring is truncated, no `ValueError` (Alex's call). Tests: 1385 passed (new: steps beyond one turn, clipping at `start`, bad `start`; the "9 cells raises" test removed). Not run on the board. `code_stage4b.py` unchanged (edge cases not demonstrated, Alex agreed).
- Alex asked whether `(lo + direction * frame) % pixel_count` in `scroll_rotate` should become a running offset with a wrap check. Board benchmark (`ai-notes/2026-12-10_window_vs_rotate/bench_offset_update.py`, I read the serial output): `%` costs 2.3 µs per frame net of the loop, the running offset 2.8 to 3.5, `if` / `elif` wrap 4.0 to 4.6, `while` 5.4 to 14.1. The library keeps `%`; my earlier "about 5 µs per `%`" was wrong. Figures in `concepts/circuitpython-runtime-performance.md`. Follow-up on `rotate` (`bench_rotate_wrap.py`): `%` beats compare-and-subtract by 4.7 to 11.2 µs per rotation on a list and 8.6 µs on the ring; the comment at the wrap in `rotate` ("slower on the board") was contradicted. Applied at Alex's request (`%` in `rotate`, comment replaced; 1395 tests pass). Alex also asked for a compendium of every decision driven by the cost of `%` and a test list for a future board: `Notes/modulo-and-wrap-decisions.md` (decisions D1–D10, tests T0–T8). Open: the benchmark scripts for T3 to T8 are not written; `motor.py`'s TODO on `raw % 3600` can be closed. Two edits were reverted at Alex's request: `len(pixels)` instead of the `pixel_count` parameter (applied on his "apply", then withdrawn), and the running offset (I took his question as a request to change the code).
- Window copy versus rotate-by-1 per frame, measured on the board (Alex ran `ai-notes/2026-12-10_window_vs_rotate/bench_window_vs_rotate.py`): window 244 µs and 0 B per frame, rotate 888 µs and 256 B per frame; frames equal. My earlier estimate (tens of µs) was wrong. GC cost negligible. The window copy stays. Figures in `concepts/circuitpython-runtime-performance.md` § Strip, ring and wait costs. Then at Alex's request `scroll_rotate` wrote each frame with a module function `_write_turned` (run bounds computed once per frame, no list, no per-pixel branch). Alex then asked for it to describe what it does, not the history (clip, then turn), so it became `_write_wrapped(pixels, pixel_count, cells, first, last, offset)`: copy `cells[first:last]` to LEDs `offset`, `offset + 1`, ... around the ring, rest off; the caller (`scroll_rotate`) turns `start` and the accumulated steps into `first`, `last` and `offset = (lo + direction * frame) % pixel_count` (four runs instead of five; test `test_write_wrapped_copies_the_sub_sequence_to_the_offset_around_the_ring`, 8 mutants tried, the one survivor is an equivalent condition; 1395 passed). Not timed on the board yet. Board run 2 (the `_write_turned` version): 189 to 211 µs, window 244, rotate 856, all 0 B except rotate. Reuse of `_write_turned` considered and declined (no other method has a cell tuple to turn; `rotate` could use it only with a shadow copy of the drawn frame, about 650 µs gain per call, not worth the drift risk); a `scroll_rotate` for a plain `PlanetXNeoPixel` loop could share it.

## 2026-12-10 (night) — ports moved into `Nezha2` (`Nezha2.J1`, `Nezha2.M4`, `Nezha2.I2C`)

- Alex's call: the ports are specific to the expansion board, and another board type could take PlanetX modules, so they live on the board class. `lib/planetx/ports.py` has `class Nezha2` (a namespace, never instantiated) with `J1`–`J4` (`Port`), `M1`–`M4` (`MotorPort`) and `I2C` (`I2CBus`); the flat names `J1`…`M4`, `I2C` are removed from `planetx` and `planetx.ports` (no aliases; no student code exists yet). `planetx.__all__` exports `Nezha2`, `Port`, `MotorPort`, `I2CBus`. `motor.py` opens the bus with `Nezha2.I2C.scl` / `.sda`. All docstring examples, `code_stage3/4/4b.py`, `lib/buttons.py`, README and `Notes/student-api-portability.md` use `port=Nezha2.J3` etc. Tests: imports and monkeypatches changed (`monkeypatch.setattr(Nezha2, "I2C", ...)`), new `test_the_flat_port_names_are_gone_from_the_package`; host suite 1395 passed (re-run at wrap-up; the 1386 first reported here was a miscount). Not run on the board. Not committed (staged with the earlier 2026-12-10 work).
- Answer to Alex's performance question on `scroll_rotate` with `direction` ±1 and `steps` 7 / 8 / 16 / 32: existing figures suffice for a prediction (table in `concepts/circuitpython-runtime-performance.md` § Strip, ring and wait costs, `unverified`); I recommended no new measurement and Alex did not ask for one.
- **Parked (Alex, 2026-12-10): the integer `loop` generalization is not started; `loop` is still a `bool` in `scroll_sequence` and `RainbowRing.scroll_rotate`.** Nothing is written down as a plan file. My unanswered proposal: `loops: int = 1` with `0` meaning endless, replacing `loop=True`. Open: whether trips chain at 7 steps each as `loop=True` does today (so no frame shows twice in a row), which frame stays lit at the end, and the name. Work to do when resumed: the two methods in `lib/planetx/neopixel.py`, about 20 `loop` hits in `tests/test_planetx_drivers.py`, `code_stage4b.py`, docstrings, `Notes/scroll-direction-plan.md` (superseded, still shows `loop: bool`).

## 2026-12-10 (board run, Group A) — cancellation, latency and timing pass; two host assumptions were wrong

Executed plan `ai-notes/2026-12-10_board-measurements/PLAN.md` (exp16, gitignored) in a separate chat; ring on J2. Groups A and B done. One write to the board: the new file `bench_cost.mpy` (with Alex's go; Alex first deployed the idle stub `code_idle.py` as `/code.py` so that the reload would not restart the looping ring program). Results are in `CONCLUSIONS.md` (rows dated 2026-12-10), `concepts/circuitpython-runtime-{asyncio,language,performance}.md` (four concepts, `_INDEX.md` lines) and exp16 `ai-notes/2026-12-10_board-measurements/RESULTS.md`. Summary: (1) cancellation, `wait_for` timeout and take-over behave as designed on the board's asyncio (15 of 15 cases, 33.3 ms take-over latency, hold excess 1.6 to 3.3 ms); (2) **final-pass flag 1 was wrong**: a wait of 2**28 ms or more raises `OverflowError("ticks interval overflow")` from `adafruit_ticks.ticks_add` (the host clock stub did not raise); the maintainer comments in `_sleep` (`lib/planetx/neopixel.py`) and `_sleep_pollable` (`lib/display/core.py`) said "ticks_diff could mis-read"; Alex chose a documentation-only fix and both now name the `OverflowError`; (3) **final-pass flag 5 confirmed**: the board keeps U+00A0, U+2003, U+001C in `strip()` and `split()`; (4) `show()` of the 8-pixel ring is 1943 µs, the matrix's 1950.5 µs (1954 before): the pixel count does not move it, 1 % is about 19.4 µs; (5) Group B: the `try/finally` costs 3.7 to 12.9 µs per `show_*` call (below 1 %, thread closed); `_sleep` costs about 240 µs per scroll frame over a bare sleep and a fast path (proposal V2) would save 12 to 28 µs per frame at intervals of 0 to 40 ms (about 1 %, Alex decides); `render_pattern` beats a built `PixelSequence` for one or two draws (break-even 1.75 to 3.04); scroll at interval 0 is 2172 µs per frame, no per-frame heap growth; (6) a probe suggests `show()` waits for a minimum gap since the last write (`unverified`). Alex then asked for two edits, done and host-tested (1348 passed, 1 xfailed): the two comments above, one `PixelSequence` docstring sentence (only ASCII whitespace counts on the board) and ASCII-only whitespace tests (`tests/test_planetx_drivers.py`, U+2003 replaced by a plain space); uncommitted. V2 is skipped: Alex agreed it is not worth a branch for about 0.1 % of a 20 ms frame. Alex then chose to make the host `ticks_add` fakes faithful: `tests/conftest.py` and the `host` fixture in `tests/test_display_core_host.py` raise `OverflowError("ticks interval overflow")` for a delta outside -2**28 < delta < 2**28; the strict xfail "F6" (a bug that only existed in the wrapping fake) is replaced by `test_sleep_pollable_raises_overflow_error_at_the_tick_horizon` (3 cases); host pytest 1351 passed. Nothing is open on the library. Alex also retimed `code_stage4b.py` for human viewing (waits 3 s, scroll interval 500 ms); I reviewed it: no logic change, but the header docstring and one print still say "after 0.5 s" while the wait is 1.8 s. Alex then asked for a broader demo; I edited `code_stage4b.py`: purple row via `render_pattern`, orange `start=6` via `show_sequence`, a new `show_pattern` (dict, `start=-1`), then (Alex: the teal and cyan scrolls showed nothing new) those two scrolls were removed and the rotation demo became the `scroll_sequence` docstring's example: picture `A a B b C c D d` in eight colors (red, orange, yellow, green, cyan, blue, purple, deep pink), `rotate` x8 vs `scroll_sequence` of the doubled picture, CLOCKWISE (`start=-pixel_count`) and COUNTERCLOCKWISE (`start=0`), same pace; Alex set the gold scroll wait to 4.8 s so the loop restarts; a `ring.clear()` at each cycle start (the last frame of a cycle stayed lit under cycle 2's `set_pixel`), and the 1.8 s texts. A host simulation with a time-scaled clock ran one cycle: no exception, no MISMATCH, rotate and scroll frames identical (9 each). Not run on the board. Then Alex asked for a convenience method: `RainbowRing.scroll_rotate(pixels, *, steps=None, direction=CLOCKWISE, interval_ms=150, loop=False)` in `lib/planetx/neopixel.py` (picture of up to 8 cells, shorter ones are off-padded, longer ones raise `ValueError`; default `steps` is a full turn, or 7 with `loop=True` so no frame repeats; checks name `scroll_rotate()` and run before `_acquire`). Implementation: writes the parsed cells once, then each step calls the new module function `_rotate_pixels` (the body of `rotate`, moved out, behaviour unchanged) instead of building a doubled sequence. 19 new tests in `tests/test_planetx_drivers.py` (frames equal `rotate` and a doubled `scroll_sequence`, padding, `steps=0`, loop without a repeated frame, argument checks, keyword-only); mutation-checked by flipping the direction and the loop step count; host pytest 1370 passed. Demo: `code_stage4b.py` rotation section runs `rotate_steps`, `scroll_sequence` of the doubled picture and `scroll_rotate` per direction, then `scroll_rotate(loop=True)` cut off by `clear()`; simulation frames identical. Not run on the board. The board keeps `bench_cost.mpy` (9082 bytes; its B1 display pairs hold a benchmark helper bug, rerun from text) and runs the idle stub until Alex redeploys `code_stage4b.py`. Also: while the looping `code.py` (cycle 20) ran, console input (Ctrl-C, Ctrl-D) was ignored from miniterm and pyserial; after Alex pressed the physical reset, Ctrl-C sent in the first seconds stopped the program at an import (see `universal/MONITORING.md`). Alex moved the stub `code_idle.py` into the repo root and listed it in `.vscode/cpfiles.txt` (commented line, own-line description; correct). Raw serial lines and the repeat recipe: exp16 `ai-notes/2026-12-10_board-measurements/` (`capture_A.log`, `functional.py`, `run_A.py`; local, may vanish). Alex's visual cross-check of the ring (A2): white about 3 s uncancelled, then dark, then white about 1 s when cancelled at 1 s of a 3 s hold; it agrees with the buffer reads.

## 2026-12-10 (board measurements planned) — executed in a separate chat

Alex attached the RainbowRing and asked for the owed board measurements as a plan plus a cold-AI handoff, not run in the review chat. Plan: exp16 `ai-notes/2026-12-10_board-measurements/PLAN.md` (gitignored); kickoff prompt: `KICKOFF.md` in the same folder. Group A (no board write): cancellation turns pixels off on CircuitPython's asyncio, take-over latency of `show_*` and `scroll_sequence`, hold and frame timing, the 2**28 ms limit, Unicode whitespace in `strip()`/`split()`. Group B (one new file `bench_cost.mpy` after Alex's go): `try/finally` on the happy path, `_sleep` per scroll frame (with a proposed fast path as variant V2), `render_pattern` versus `PixelSequence` break-even, scroll throughput and heap, yardsticks `show()` of the ring (to measure) and of the matrix (1954 µs). Dropped as diminishing returns: old-versus-new `scroll_sequence` per call, motor `delay_us` (no motor attached). Board lib equalled repo lib at 16:05 (sync dry run: 0 to copy). Results go to that folder's `RESULTS.md` and, at `evidence-supported`, to `CONCLUSIONS.md` and `concepts/circuitpython-runtime.md`.

## 2026-12-10 (final pass) — implementation flags; test gaps closed

Alex asked for one thorough pass over `neopixel.py` and its tests: flag implementation bugs and edge cases, fix test gaps. Implementation changed once (docstring typo "Paramter"). No logic bug found. Flags for Alex, none changed: (1) `duration_ms` of 2**28 and above is silently misread by `_sleep` (`ticks_diff` goes negative): `duration_ms=999_999_999` ends after one 47 ms piece (host run with the clock stub, `evidence-supported`) **[wrong for the real library: on the board it raises `OverflowError`; see the 2026-12-10 board-run entry]**; the public docstrings do not mention the cap. (2) Colors are not validated anywhere, so a bad color (`color="red"`) raises inside the draw, after `_acquire()` has cancelled the running animation and, for the sequence and pattern draws, after some pixels were written; the next `set_pixel` / `set_brightness` `show()` would put the partial frame on the LEDs. `PixelSequence.__init__` is the cheap place to validate. (3) `scroll_sequence` slept a whole `interval_ms` in one `asyncio.sleep_ms`, so after a take-over it returned up to `interval_ms` later; fixed at Alex's request the same day: it now waits with `_sleep(token, interval_ms)` like the `show_*` calls (pieces of at most 47 ms; tests `test_a_scroll_waits_in_pieces_of_at_most_47_ms_between_frames`, `test_a_take_over_during_a_long_interval_ends_the_scroll_within_one_piece`; the docstring-example test and the looped-rotation test moved to the fake clock / a 40 ms interval; host suite 1327 passed, 1 xfailed). (4) `task.cancel()` / `asyncio.wait_for` timeout on a `show_*` call left the picture lit and the token neither completed nor expired; fixed at Alex's request the same day (option B): the wipe after the hold sits in a `try/finally` (`show_sequence`, `show_pattern`, and `Display._hold_then_blank`, which every display `show_*` goes through, so the display had the same edge); skipped when the token is expired, so a take-over then cancel keeps the other picture. Scroll calls (strip and display) deliberately leave the current frame on cancellation; documented in the module docstrings, `scroll_sequence`, and `display/README.md`. Tests: strip `test_a_cancelled_hold_turns_the_lamps_off`, `test_a_hold_that_times_out_turns_the_lamps_off`, `test_a_cancel_after_a_take_over_leaves_the_other_picture`, `test_a_cancelled_scroll_leaves_the_frame_it_drew`; display `test_show_cancelled_during_hold_blanks_the_display`, `test_show_cancelled_after_a_takeover_keeps_the_other_frame` (all seven `show_*` nouns); 4 mutants killed on a scratch copy; host suite 1348 passed, 1 xfailed. **Board measurement (Alex's request; done 2026-12-10: +3.7 to +12.9 µs per call, see the board-run entry):** cost of the `try/finally` on the happy path. Suggested method: on the board time 200 calls of `await strip.show_sequence(seq, duration_ms=0)` (and `await display.show_filled(RED, duration_ms=0)`) with `time.monotonic_ns()`, once with the `try/finally` and once on a copy with the plain `await` + `if not token.is_expired` form. Expectation (`unverified`): a few microseconds against about a millisecond for `show()`. Exp14's `display` copy not updated. (5) The Unicode-space cases in `test_whitespace_of_any_kind_at_the_ends_is_ignored` encode CPython `strip()`; MicroPython's `strip()` / `split()` treat only ASCII as whitespace (from memory of its source; **confirmed on the board 2026-12-10**, see the board-run entry), so a U+2003 or no-break space in a pasted pattern may be an extra off cell on the board. A REPL line settles it: `print(repr(" #".strip()))`. Tests added (suite 1257 → 1324 passed, 1 xfailed; 15 new mutants on a scratch copy, all killed): `render_pattern` / `show_pattern` joined the take-over table and `show_pattern` is a running call; both pattern methods joined the bad-argument table (running hold stays untouched); the 47 ms hold-chunking and take-over tests run for `show_pattern` too; direct `_sleep` tests (0 and negative time still yield once, expired token on entry, expiry mid-wait, token never changed); empty sequence scrolls blank frames; `set_pixel` outside the strip checks the token swap; `deinit` test adds the pattern calls and `pixel_count` still readable; writers: scan stops at the first cell past the strip (`_CountingRow`), starts of ±2**30, ±2**31, ±10**9, empty color dict.

## 2026-12-10 (review close) — drawing helpers detached from the strip; direct helper tests

`neopixel.py`: `_one_row` removed and `_single_row` uses `strip()`; `_write_pattern` and `_place` (renamed `_write_cells`) are now module functions taking `(pixels, n, ...)`, so they cannot touch a token; `show()` moved to the callers (`render_sequence`, `show_sequence`, `scroll_sequence`, which hoists `strip_pixels` and `pixel_count`). New `tests/test_planetx_neopixel_writers.py` (33 tests: a pixel stand-in that has item assignment only and rejects out-of-range stores, rule-based oracle sweeps, `_single_row` table). Mutation check on a scratch copy: 17 of 17 mutants killed by the new module alone. Host suite 1250 passed, 1 xfailed. `_sleep` is also a module function now (`await _sleep(token, duration_ms)`); the `_token` docstring describes the class methods first, then the module helpers. `scroll_sequence` has no `wait` flag any more (draw first frame, then `while loop or landing != last:` sleep, check, advance, draw; applied at Alex's request; the `moves_left` counter alternative was offered, not taken). `render_sequence` / `show_sequence` / `scroll_sequence` read `pixels._cells` before `_acquire()`, and `display`'s `render_image` / `show_image` read `image._render_window` before acquiring, so a wrong object raises while a running animation is untouched (tests: `test_a_wrong_sequence_object_raises_before_it_takes_the_strip`, `test_a_wrong_image_object_raises_before_it_takes_the_display`; each fails with the read moved back). Exp14 `display` copy not updated: Alex put Exp14 out of scope for now. Colors have one home, `leds` (Alex's decision, 2026-12-10: no student code exists yet, so the API can change; examples are cheap to update): `display._constants` and `display/__init__.py` no longer carry colors, `core.py` and the host test import from `leds`, the six example programs (`code.py`, `code_stage0/1/2/3/5.py`; 63 uses) write `leds.RED` etc. with `import leds`; guards `test_display_package_does_not_re_export_colors` and `test_example_programs_get_colors_from_leds_only` in `tests/test_public_names.py`. Host suite 1257 passed, 1 xfailed. Not timed on the board. Alex's choices: detach helpers, consolidate, "cleanup and consolidation is generally a benefit".

## 2026-12-10 (scroll chat) — `rotate` exhaustive test; `scroll_sequence` as one loop; scroll tests; mutation check

Files: `lib/planetx/neopixel.py` (`PlanetXNeoPixel.rotate`, `scroll_sequence`, `_acquire`, `_place`, `_sleep`; `Token._complete_unless_expired`) and
`tests/test_planetx_drivers.py`, uncommitted. The same two files also hold the strip-pattern thread's work (the entries below, `Notes/strip-pattern-plan.md`);
it is not part of this chat.
- `rotate` is the cycle algorithm (Option 4 of the 2026-12-09 night entry, approved by Alex): `g = gcd(n, shift)` cycles, writes counted, wrap by
  compare-and-subtract. `test_rotate_covers_every_cycle_for_every_shift`: `pixel_count` 1..100 (about the most the supply can power) × positions −2n..2n.
- `scroll_sequence` is one `while True` around `for _ in trip` (`trip = range(steps + 1)`, built once) with `break`; `landing += direction`. Frame 0 draws
  with no wait; every later frame, including the first of a repeated trip, sleeps and then checks expiry. `loop=False` / `loop=True` ends as before.
  No `_run_frames` / `_scroll_starts`.
- One expiry check per frame, after the sleep (Alex's argument, derived from the suspension points before the edit): a call can take the strip only while
  the coroutine is suspended, the only suspension is `await asyncio.sleep_ms`, `_place` is synchronous, `_acquire` makes a fresh token. Maintainer
  comment at the check; `_token` attribute doc updated.
- Saving, not timed on the board: about one coroutine object, one tuple and one call per scroll call (per trip when looping), one `is_expired` read per
  frame. Cost model: extra call 9.4 µs, 25-pixel `show()` 1954 µs.
- Docstring example in `scroll_sequence`: 4-pixel strip, four colors, `PixelSequence("A B C D   A B C D")`, `steps=3`, `direction=COUNTERCLOCKWISE`,
  `loop=True` (colors move toward pixel 0). Alex: "choose one of the examples discussed in the doc". Offered to move it to the class or module docstring.
- New tests (helpers `_lit_pixels`, `_expected_scroll_frames`, `_record_sleeps`, `_scroll_docstring_program`): frame count, lit pixel and wait placement per
  frame for steps 0/1/2/3/10 × both directions × intervals 0 and 7 × nine `start` values −12..12; `_TAKE_OVER_CASES` (a take-over in the n-th wait ends the
  scroll before its next frame; fill is the newest frame; repeated trips restart at `start`); a take-over by another task during a looped scroll; the
  docstring example extracted and run as written.
- Results: full host suite 1190 passed, 1 xfailed at the end of the chat; 1209 passed, 1 xfailed at handoff (the other 19 tests are not from this chat;
  the strip entry below says 14 new tests, so the difference is not reconciled). `tests/test_display_core_host.py`: 583 passed, 1 xfailed.
- Mutation check on a scratch copy (it predates the strip thread's additions to `neopixel.py`): wait before frame 0, no check after the sleep, trip restart
  not resetting `start`, wrong step, one frame short, one frame extra, wrong docstring direction, docstring without `loop=True` all fail. Two mutants (loop
  ignores expiry; a repeated trip skips its wait) only hang at `steps=0, loop=True`: the coroutine never yields, so a timeout detects them, not a failing
  test. "Wait only on the first trip" was behaviorally equivalent and proved nothing.
- Open: nothing run or timed on the board, nothing committed; no clean failing test for the two hanging mutants; `Notes/scroll-direction-plan.md`
  (superseded) and `lib/planetx/neopixel_unfinished_scrolling.py` (untouched draft) still name `_run_frames` / `_scroll_starts`; docstring example
  placement (class or module docstring?) awaits Alex.
- Alex moved the `scroll_sequence` docstring example to the start of the docstring (most tangible content first) and judged that location good: placement
  closed. He accepted the recommended test for the hanging mutants, with minimal maintainer documentation in the test.
- `test_a_looped_scroll_that_misses_its_take_over_fails_instead_of_hanging` (`steps` 0 and 1, `loop=True`): the stand-in sleep fills the strip in wait 3; the scroll must
  end after three frames and the fill. Two caps turn a runaway into a failure: `show` raises on the 10th draw, the stand-in sleep on the 10th wait. A draw cap
  alone was not enough: "loop ignores expiry" keeps waiting without drawing (still hung); "repeated trip skips its wait" keeps drawing without waiting.
  With both caps both mutants fail in 0.1 s (scratch copy of the current tree). Host suite 1211 passed, 1 xfailed.
- Diminishing returns: further wording, mutant or micro-optimization passes on `rotate` / `scroll_sequence` change nothing; the next gain is the board run
  (Sync Lib, then `code_stage4b.py`).
- Docstring edits in `lib/planetx/neopixel.py` at Alex's direction: the `render_pattern` / `show_pattern` bullet (typos; "best for a picture you draw once"
  instead of an untimed speed claim; `show_pattern` also needs `duration_ms`); LED wording and an explicit wrap in both directions for `rotate` (module
  bullet and method docstring); `start` bullet says "the LED that gets cell 0".
- One single-row rule (Alex: "Cleanup and consolidation is generally a benefit"; the strip plan had left the two checks apart): `_single_row` uses `strip()`
  (all whitespace at the two ends), `PixelSequence` calls it and drops inner whitespace with `"".join(row.split())`, `_one_row` is gone. Equivalent to the old
  `PixelSequence` check on 597,871 strings (up to 6 characters; space, tab, CR, LF, `#`, `.`, form feed, vertical tab, a Unicode space); the narrow
  `strip(" \t\r\n")` differed on 102,468. Effect: `render_pattern` / `show_pattern` ignore odd whitespace (form feed, vertical tab, Unicode spaces) at the
  two ends of the pattern; inside the pattern the scan still skips only space, tab and CR. Two new tests (odd whitespace at the ends; odd whitespace-only line
  between two rows still raises), the narrow-strip mutant fails three cases. Docstrings and `Notes/strip-pattern-plan.md` updated. Host suite 1217 passed,
  1 xfailed; `test_display_core_host.py` 583 passed, 1 xfailed. Not on the board.

## 2026-12-10 (later) — strip `render_pattern` / `show_pattern` implemented; two host-test traps

Implemented strip `render_pattern` / `show_pattern` per `Notes/strip-pattern-plan.md` (helpers `_single_row`,
`PlanetXNeoPixel._write_pattern`; 14 new tests in `tests/test_planetx_drivers.py`; module/class docstrings updated). Full host suite:
1209 passed, 1 xfailed. Not on the board yet. Two host-test traps:
- `python -m pytest` run from the exp16 root fails with an INTERNALERROR: the project's `code.py` shadows the stdlib `code` module
  that `pdb` imports. Run the `pytest` executable instead.
- `tests/conftest.py` stubs `adafruit_ticks.ticks_ms` to a constant 0, so `_sleep` never sees time pass. A test whose hold is longer
  than 47 ms (the poll size) spins forever. Keep test holds at or below 47 ms.

## 2026-12-10 — strip `render_pattern` / `show_pattern` planned, not started

Plan: exp16 `Notes/strip-pattern-plan.md` (in the repo's `Notes/`, not gitignored). Tier 1 `render_pattern(pattern, color=WHITE, *,
start=0)`, Tier 2 `show_pattern(..., duration_ms)`: the matrix's `_write_pattern_on_the_fly` with one row and no LUT; no `scroll_pattern`.
Alex's decisions: a second line of cells raises `ValueError` before the take-over (I had recommended cutting it off, the matrix
rule; he chose consistency with `PixelSequence`); skipped characters are space/tab/CR only; `show_pattern` repeats the
`show_sequence` tail (no shared helper); default `leds.WHITE`. Single-row check: `pattern.strip(" \t\r\n")` then `"\n" in row`,
exact (host-checked on all 137257 strings ≤ 6 chars over space/tab/CR/LF/#/./FF); raising mid-scan was rejected because a later
`set_pixel` / `set_brightness` `show()` would expose the half-written buffer. Unmeasured on the board; `str.strip` returning the
same object when unchanged is unverified on CircuitPython.

## 2026-12-09 (night) — `rotate` allocation and modulo: options proposed, none applied

Alex flagged `PlanetXNeoPixel.rotate` (`lib/planetx/neopixel.py`): a fresh list of `pixels[i]` reads per call and `(index - shift) % pixel_count` per pixel. Options given in chat, awaiting his choice: (1) two loops, `for i in range(shift): pixels[i] = colors[n - shift + i]` then `for i in range(shift, n): pixels[i] = colors[i - shift]`, `pixels` bound to a local, `positions % n` kept once per call (recommended; the on-board figure for `%` against two loops is in `concepts/circuitpython-runtime.md` § On-device bytecode timings); (2) a scratch list allocated once in `_init_strip` (small gain: each `pixels[i]` read still allocates a tuple, which is the larger share); (3) slice read and write on the `NeoPixel` (`colors = pixels[:]`, two slice assignments), `unverified` on CircuitPython 10.3.0 (slice return type and list-of-tuples assignment need a board probe). Not edited. Host `pytest` from `tests/`: 1054 passed, 1 xfailed. Open: check the tests cover `rotate(0)` and the wrap loop if Option 1 is applied.

Follow-up: Alex asked for an in-place rotation without a copy (he traced the hop walk 0→3→6→1… for n=8, shift=3). Option 4 proposed in chat: cycle rotation, one saved color per cycle, wrap by compare-and-subtract, outer loop counts writes up to n, so no `gcd` call. There are `gcd(n, shift)` disjoint cycles; "[0] is written last" ends the job only when that is 1 (counterexample n=16, shift=4). Host-checked exhaustively for n 1..40 and positions -2n..2n (scratch script, not in `tests/`); not run on the board. Caveats given: each `pixels[i]` read still allocates a tuple whatever form the color was written in, and `while` with manual index updates may cost more per pixel than `for range`. `show()` dominates either way, so readability decides. Awaiting his choice; if Option 4: tests for a multi-cycle shift (16, 4) and `rotate(0)`.

## 2026-12-09 (evening) — colors in `leds.py`; one `CLOCKWISE` / `COUNTERCLOCKWISE` pair in `planetx/direction.py`

`rotate` docstrings say "color" for what moves and "pixel" for the position (strip `rotate`, module docstring line 82, ring). Ring example uses a pattern string `"##..#..."` and `color=leds.ORANGE` (`import leds`, then `leds.NAME`; Alex: people will not import colors one by one). The 23 color constants moved from `display/_constants.py` to `lib/leds.py`; `display` re-exports them. `code_stage4b.py` uses `leds.<NAME>` with a different color per portion; it needs Sync Lib first (new `leds.py`). Collision found: `from planetx import CLOCKWISE` was the motor's pair (1, 2), the strip's pair is (+1, -1). Alex chose one shared pair, defined in the PlanetX package and not in `leds` (its scope is not LED-only): `lib/planetx/direction.py`, `CLOCKWISE = 1`, `COUNTERCLOCKWISE = -1`. The motor translates in `_encode_direction_to_byte` (1, 2) and `_encode_path_to_byte` (2, 3); `turn` passes the student direction to `_wait_delta`. Two tests added (shared objects and wire bytes; a 100° turn is not finished after 90° either way, mutant caught). Host `pytest`: 1054 passed, 1 xfailed. Not on the board; the motor frames are unchanged in value but the motor is still unverified on the board. The ring class is renamed `PlanetXRainbowRing` → `RainbowRing` (the package name already says PlanetX); `PlanetXNeoPixel` keeps its name. Older log entries keep the old name. `neopixel_unfinished_scrolling.py` (untouched draft) keeps it too. Alex asked for a diminishing-returns reminder: remaining strip wording passes are past that line; the next gain is the Stage 4 board run.

## 2026-12-09 (final) — `deinit` calls the firmware `deinit` directly

`neopixel.py` `deinit`: the `getattr(pixels, "deinit", None)` fallback existed only for the test fake; now `pixels.deinit()`. `FakePixels` gained a `deinit` counter (`deinits`); the deinit test uses the plain fake. Alex's `# REQUIREMENT:` wording of the maintainer comment kept. Host `pytest`: 1051 passed, 1 xfailed. Directive recorded: `CODING_PRINCIPLES.md` *Library code carries no logic that exists only for tests*.

## 2026-12-09 (last) — `deinit` sets `_token` to `None`; strip attribute docs

Alex's design: `deinit` leaves `_pixels` and `_token` as `None`, so the next `_acquire()` raises before any pixel changes. That makes `set_pixel` outside the strip fail after `deinit`, at no cost on any normal path. `deinit` returns early when `_token is None`, so a second call stays harmless (as on `Display`). `PlanetXNeoPixel` now documents `_pixel_count`, `_pin`, `_pixels`, `_token` as class-level annotated attributes with docstrings (pattern of `lib/display/core.py` `Display`), including the `None`-after-`deinit` convention; `deinit` carries a short maintainer comment pointing there. `Pin` type-hint import guarded as in `ports.py`. Deinit test: asserts both are `None`, and `set_pixel` 4/-1, `show_sequence`, `scroll_sequence` raise afterwards; mutants (no `_token = None`, no early return) both caught. Error text is still Python's `'NoneType' object has no attribute ...`. Host `pytest`: 1051 passed, 1 xfailed. Supersedes the `elif` proposal in the entry below.

## 2026-12-09 (latest) — constructors share an unchecked `_init_strip`

Alex: a common private method without the `pixel_count` checks, so each class checks its own arguments with its own class name in the message. `PlanetXNeoPixel.__init__` checks, then calls `_init_strip(port, pixel_count, brightness)`; `PlanetXRainbowRing.__init__` calls `_init_strip(port, RAINBOW_RING_PIXELS, brightness)` directly (no `super().__init__`, commented). The ring has no argument checked today; `brightness` is unchecked in both classes (offered, not done). Host `pytest`: 1051 passed, 1 xfailed.

## 2026-12-09 (later) — `off` replaced by `clear`; `pixel_count` type check

Alex: no backward compatibility during initial development, so `clear` everywhere. `ring.off()` → `ring.clear()` in `neopixel.py` docstrings and examples, `planetx/__init__.py`, `code_stage4.py`, `code_stage4b.py` (5 calls) and the test; ``off`` dropped from the method lists. `code_stage4b.py` slips fixed on the way: header ``count`` → ``pixel_count``, print "3 count" → "3 pixel_count", the start=6 print said "wraps" (now: cell 2 past the last pixel, not shown). `lib/planetx/neopixel_unfinished_scrolling.py` (old draft, still defines `off`) left alone. `PlanetXNeoPixel.__init__`: `type(pixel_count) is not int` → `TypeError`; the `ValueError` now uses the same message format (`'pixel_count' must be >= 1, got '0'`); class docstring says so. Test parametrized over 0, -1, 4.0, 0.5, True, False, "4", None (mutants `isinstance` and no check both caught). Host `pytest`: 1051 passed, 1 xfailed. Open: Alex asked why `set_pixel` outside the strip does not raise after `deinit`. Reason: the other calls fail only because they touch `self._pixels = None`; nothing checks for deinit. Proposed an `elif self._pixels is None: raise` on the out-of-range branch (in-range path unchanged); not applied. Not on the board.

## 2026-12-09 — strip/ring test coverage completed; `off()` missing from the live file

`tests/test_planetx_drivers.py`: strip/ring/`hsl`/`PixelSequence` tests went from about 30 to 190 cases (file: 62 → 221 tests). Covered now: `hsl` all six sectors at edge and middle, hue wrap, clamps, and a `colorsys` grid within 6 counts; `PixelSequence` empty, whitespace kinds, CRLF, a second row, `len`, and the docstring example; constructor `pixel_count` 0/-1 (raises before the `NeoPixel` is built), lengths 1/24, brightness passthrough, keyword-only; `set_pixel` first/middle/last and 4/99/-1/-4; `clear`; `rotate` 0, ±`pixel_count`, ±5, -10; one-pixel strip; a take-over matrix (11 take-overs + 4 non-take-overs × show/scroll/loop; a loop is paired only with take-overs); strips do not share a token; 31 bad-argument cases raise before drawing and before cancelling a running show; hold pieces of 47 ms against a fake wrapping clock (46/47/48/94/95/1000 ms, wrap, late wake-up) and a take-over noticed within one piece; `was_completed` stays set; `steps=0`; loop restart at `start`; ring entry and exit at both ends; the 8 scroll pictures parsed from the module and `scroll_sequence` docstrings and checked cell by cell; the `ABCDABCD` rotation example against `rotate`; `loop` with `steps=3` never repeats a frame; `deinit` once, twice, and drawing after it. Mutation check (41 hand-made mutants on a scratch copy): all caught except `cells[(p - start) % len(cells)]`, which is equivalent there. Uncovered lines: the CircuitPython-only imports, `hsl` `if sector > 5` (dead: `h // 60 ≤ 5`), and the `_run_frames` top-of-loop expiry check (dead: no `await` between `_acquire` and the first frame; repeats are guarded by the `while`). Host `pytest` from `tests/`: 1044 passed, 1 xfailed, 1 failed. The failure is `test_ring_uses_second_wire_and_eight_pixels`: Alex's 2026-12-08 22:34 save removed `off()`, while docstrings, `planetx/__init__.py`, `code_stage4.py`, `code_stage4b.py` and that test still call it. Asked Alex whether to restore `off` or replace the references with `clear`. Also reported, not changed: the constructor has no exact type check on `pixel_count` (`True` makes a 1-pixel strip); after `deinit`, `set_pixel` outside the strip returns silently, although the docstring says every drawing call raises. Not on the board.

## 2026-12-08 (later) — `set_brightness` replaces the brightness setter; no take-over

`lib/planetx/neopixel.py`: `set_brightness(value)` (no `_acquire`, one `show()`), read-only `brightness`; module, strip and ring docstrings updated (Tier 1 list; cancellation: dimming leaves a running animation going). `code_stage4b.py`: uses `set_brightness`, new dim-during-scroll step. `tests/test_planetx_drivers.py`: two new tests; 886 passed, 1 xfailed. Reason: consistency with `Display.set_brightness`. `CODING_PRINCIPLES.md` row *A similar component uses the existing API shape* reinforced to 3. Not run on the board.

## 2026-12-08 — `_place` rewritten with the docstring's symbols; placement tests added

`lib/planetx/neopixel.py` `_place`: `p_min` / `p_max` computed with compares (not `min` / `max`, per `concepts/circuitpython-runtime.md` timings), three loops write every pixel once (off, cells, off), `if p_max <= p_min: p_min = p_max = 0` for the empty case; maintainer comment with a necessary-and-sufficient argument for `p_min ≥ p_max` (its corollary about `elif` was false for `start ≥ pixel_count` and is not in the code); docstring opening rewritten to match (every pixel written once); seven documented placement cases (0)–(6) in the `_place` docstring. `tests/test_planetx_drivers.py`: `FakePixels.fill` sets every pixel of its `count`, records `stores`; new parametrized `test_strip_render_places_cells_as_documented` (12 placements). Host `pytest` from `tests/`: 884 passed, 1 xfailed. Not on the board. `fill` versus three loops was Alex's call: three loops. Details: `CONTEXT.md` § Resumption point.

## 2026-12-07 — re-entry; memory brought in line with the tree (no code change)

`CONTEXT.md` § Resumption point, the project roster row and the central pointer now say that the active manifest line is `code_stage4b.py` (ring on J2) and that the strip/ring API is the clip-only `start` + `steps` form with `direction` ±1. Alex's `neopixel.py` of 2026-12-07 23:12 no longer has the typo slips or the unfinished `scroll_sequence` sentence listed on 2026-12-06; `rotate` has a docstring and `scroll_sequence` carries the rotation example. Wording items still present: "By default," before "cell 0 … lands on pixel 0", "so they are off" in the `PixelSequence` docstring. Host `pytest` from `tests/`: 872 passed, 1 xfailed. Not on the board.

## 2026-12-06 — handoff: finish the scroll pictures Alex started

No plan file. Resume from this bullet. Live file: exp16 `lib/planetx/neopixel.py`. Alex has written the module-intro and `scroll_sequence` frames: `+1` is `start` increasing each step, `-1` is `start` decreasing, including negative `start`. Marks are `▣` `☐` `▪` only. Do not number cells. Do not put the eight-row `blank_edges` gallery back. Snapshot of that API: `lib/planetx/neopixel_unfinished_scrolling.py` (do not edit).

Still open in the same file, re-read before editing: `PlanetXNeoPixel` still says `LEFT` moves toward pixel 0 (rejected — true only while the landing index is positive). `scroll_sequence` docstring ends mid-sentence at "If is possible to implement". Slips in his new text: `setps`, `Settin`, "takes the over". `rotate`'s three-line letter picture is not drawn. Behavior is clip-on-both, `rotate` turns colors already showing. Last host run before these doc edits: `pytest test_planetx_drivers.py` from `tests/`, 48 passed. Not on the board. Argument: exp16 `ai-notes/planetx-drivers/NOTES.md` § Scroll pictures.

## 2026-12-06 — strip docs slips fixed; `count` renamed `pixel_count`

`lib/planetx/neopixel.py`: `setps`/`Settin`/"takes the over" fixed; the `PlanetXNeoPixel` sentence now says `RIGHT`/`CLOCKWISE` makes `start` increase by 1 per step and `LEFT`/`COUNTERCLOCKWISE` decrease it, also below 0 (the `rotate` "toward pixel 0" wording stays; it is true there). Alex then named the strip size `pixel_count`: constructor argument (`PlanetXNeoPixel(port=J1, pixel_count=24)`; `PlanetXRainbowRing` passes it on), read-only property, `_pixel_count`, and the locals and docstring math in `_place` / `rotate`. Tests and `code_stage4b.py` follow; the fake firmware `NeoPixel` in the tests keeps its own `count`. Host `pytest` from `tests/`: 872 passed, 1 xfailed. Not on the board. Still open: `scroll_sequence` docstring ends at "If is possible to implement"; `rotate` letter picture not drawn; first line "Place … then moves" mixes mood. Older log entries below still say `count` for the old name.

## 2026-12-06 — `PixelSequence` docstring introduces "parsing" and "cell"

`lib/planetx/neopixel.py`: the `PixelSequence` class docstring now defines "parsing" the way `render_pattern` in `lib/display/core.py` does (the constructor decodes every character into an LED color; do it once, keep the object). Alex's rule: introduce the term for students, do not remove it. A "cell" paragraph and a 9-cells-on-6-pixels picture (`start=-5`) were added, with matching example code. Alex added the shared picture legend (`[…]` strip, `▣` pixel showing a cell, `☐` pixel no cell covers, `▪` cell outside the strip) to the module intro and the class docstring. Pending, Alex to choose: tighten the cell paragraph, state `start` in the picture caption, name which calls take `start`, line 191 wording, `Image` mention at module intro line 34, "Times are integers" referent, and the false clause "The method name tells you whether to `await`". Typos fixed in `neopixel.py` (double space, missing backticks, "Whitespaces", "nregative"). Alex then added `●` for a cell to the class-docstring picture (legend now consistent), named the calls that take `start`, and added the import to the example. The `start` paragraph, line 36 wording and legend are settled. Alex's directive for `PlanetXNeoPixel`: the class docstring stays high level (what you can do, concepts to watch, pointer to the module docstring), as `Display` does in `lib/display/core.py`; per-method detail (`start`, `steps`, `direction`, pictures) lives in the method docstrings. Agreed wording for its awaited-calls sentence: "These two calls give you a `Token`, an object that tells you afterwards how the call ended" (name the two calls; avoid "Each"). Alex applied that class-docstring rewrite and the awaited example. Alex's call: no blank line is needed above a ``` fence in a docstring (the doc formatter spaces it, and the fence reads as spacing in source). After Alex's third pass the class docstring is consistent: the duplicate paragraph is gone, LED/pixel indexing is stated once, and `await` is deliberately not explained (guideline in `CONTEXT.md` § Constraints). Open from the last review: name `PlanetXRainbowRing` in the class docstring instead of "the ring" (the class docstring is read alone via `help()`), drop "By default," before "cell 0 … lands on pixel 0 unless you pass `start`", change "are off" to "are not shown" at module-intro line 55, optionally drop the second "Pixel 0 is the first LED" sentence at line 24. Still open: `scroll_sequence` unfinished sentence ("If is possible to implement"), scroll pictures duplicated in module intro and method docstring.

## 2026-12-05 — `LEFT` does not always move cell 0 toward pixel 0

`-1` decreases `start`. That moves cell 0 toward pixel 0 only while the landing index is positive. At `start<=0` the next `LEFT` step moves cell 0 further left. Alex's module-intro framing (each `+1` frame is the placement at `start+1`) matches `_scroll_starts`. The destination-LED sentences are still in the module intro, the class, and `scroll_sequence`.

## 2026-12-05 — where a public scroll picture would sit

Not drawn. The eight-row `blank_edges` gallery stays out. If frames are added: one-step clip pictures (longer sequence and shorter sequence, both at `start=0`, marks `▣` `☐` `▪` only, no cell numbers or letters) in the module intro and again on `scroll_sequence`, because `help()` splits those pages. `rotate` is the picture that needs letters, on its method, because every LED stays lit. No ring-only pair. Detail: exp16 `ai-notes/planetx-drivers/NOTES.md` § Scroll pictures.

## 2026-12-05 — sequence placement clips on the ring

Alex dropped wrapping of a `PixelSequence`. `_place` has one path: a cell before pixel 0 or past the last LED is off, on the strip and on the ring. `_wraps` is gone. `rotate` still turns the colors already showing. A sequence of length `count` plus `rotate`, or a sequence of length `2 * count` slid across the window, is how a caller gets a picture to go around. Host `pytest test_planetx_drivers.py` from `tests/`: 48 passed. Detail: exp16 `ai-notes/planetx-drivers/NOTES.md` § Scroll pictures. Not copied to the board.

## 2026-12-05 — short scroll pictures do not generalize to a longer sequence

A 2-cell or 1-cell frame on 4 LEDs is a different regime from 6 cells on those same 4. Argument, both devices, one step each way: exp16 `ai-notes/planetx-drivers/NOTES.md` § Scroll pictures. Strip `RIGHT` opens a blank at pixel 0 and drops the last visible cell; ring `CLOCKWISE` rotates the first 4 cells and never draws cells 4 and 5. Not drawn into `neopixel.py`.

## 2026-12-05 — strip scroll is start + steps; rotate is one wrap of the current lamps

Alex parked the enter-and-leave scroll. Snapshot: exp16 `lib/planetx/neopixel_unfinished_scrolling.py` (the `blank_edges` version). Live `scroll_sequence` takes `start`, required `steps`, `direction` (`RIGHT`/`CLOCKWISE` = `+1`), `interval_ms`, `loop`. Placement uses `self._wraps` (ring wraps, strip clips). `rotate(positions)` is immediate, one `show`, wraps, checks the int before `_acquire`. `3 * COUNTERCLOCKWISE` is `-3`; on a 4-pixel strip that is the same move as `+1`. Host `pytest test_planetx_drivers.py` from `tests/`: 48 passed. Not copied to the board.

## 2026-12-04 — re-entry; `go_to` argument check gap found (no code change)

Alex reviews `lib/planetx/neopixel.py` and `lib/planetx/motor.py` himself and works through his planned refactors; `code_stage5.py` is the review after that. Tree: both files, `lib/leds.py` (untracked), `lib/display/core.py`, tests and notes are uncommitted. Host pytest from `tests/`: **870 passed, 1 xfailed**. Probe (host, fake bus): `go_to(90.5)` raises `TypeError` from the `>>` in the frame fill after `_acquire`, so a running `start` token is already expired; `go_to(True)` is accepted. The 2026-12-02 note says `go_to` checks the angle first; the code checks only `speed` and `direction` before `_acquire`. Not fixed: his review is open. Other candidates, unconfirmed: `_wait_seconds` uses `time.monotonic()` (float) where the strip hold uses `ticks_ms`; `_check_amount` has no 16-bit cap (`& 0xFF` truncates); `_send_limit` repeats `_check_speed`; module docstring typo "aranged" in `neopixel.py`.

## 2026-12-02 — `_fill` notes I2C to the breakout, UART on the motor jack

WRO labels M1–M4 UART to the smart motor and the blue jacks I2C. This file only sends the I2C frame at `0x10`. Elecfreaks' wiki does not say UART. Not confirmed on the wire. Detail stays in `ai-notes/digests/nezha-v2-motor-controller-identity.md`.

## 2026-12-02 — no catalog IC for the Nezha motor opcodes

Research record: exp16 `ai-notes/digests/nezha-v2-motor-controller-identity.md`. The `0xFF 0xF9` opcodes are firmware (angle, encoder, version), not a TB6612-class map. WRO labels M1–M4 UART. Wiki title SKU EF05070 vs spec-table SKU EF02055. Chip markings unverified.

## 2026-12-02 — position waits have no host deadline

`_wait_student` and `_wait_delta` return only on arrival or `is_expired`. `turn` for seconds still ends when those seconds elapse. A clock jump no longer marks a position `turn` completed. Host tests: 46 passed.

## 2026-12-02 — motor token model is in the driver notes

Alex’s two modes, the own end of each command, and the host deadlines that do not match the model: exp16 `ai-notes/planetx-drivers/NOTES.md` § Awaited return and the two modes. Code still has the deadlines in `_wait_student` and `_wait_delta`.

## 2026-12-02 — awaited motor call returns only when finished or cancelled

Alex: an awaited move returns only when it has reached its own end or another command took the motor. Right after that return, `was_completed` or `is_expired` is true. `start` returns immediately; both flags stay false while the shaft is still turning. `go_to` and `turn` by degrees or turns end when the shaft arrives. `turn` for seconds ends when those seconds elapse. The host deadlines in `_wait_student` and `_wait_delta` (about 2× estimated travel + 0.5 s) are not part of that model. They return the wait, then the token is marked completed, even if the shaft has not arrived. A stalled motor would otherwise keep the `await` running until another command cancels it.

## 2026-12-02 — class text: `go_to` angle is from the zero

`go_to` specifies the destination as an angle relative to the zero position. `turn` stays a step from the current shaft pose.

## 2026-12-02 — class zero sentence waits on the `0x1D` test

`PlanetXSmartMotor` says that until `set_zero`, zero is the power-on pose. TODO there, and on the `0x1D` opcode bullet: update that sentence after the marked-shaft test of `encoder_zero` if that command changes which pose reads 0.

## 2026-12-02 — motor constructor is `port` only

`PlanetXSmartMotor(*, port)`. The tests build the motor through the `motor_on` fixture, which sets the waits to zero on the instance. Host `test_planetx_drivers.py`: 46 passed.

## 2026-12-02 — TODO: benchmark `delay_us` for the motor I2C pauses

`_read_into` waits with `time.sleep`: 1 ms while taking the bus lock, then the reply settle (default 4 ms). `time.sleep` steps in whole milliseconds. `microcontroller.delay_us` can wait less and busy-waits. Benchmark before switching. The pauses are not an overly long I2C wait. `_send` uses the same 1 ms lock retry.

## 2026-12-02 — TODO: cheaper wrap than `%` in `_firmware_degrees_from`

`raw % 3600` folds the encoder tenths into one turn. Modulo can be expensive on a microcontroller. TODO in the function: check a lighter wrap into 0..3599. Behavior unchanged.

## 2026-12-02 — speed and amount checks return nothing

`_check_speed` and `_check_amount` returned the same object the caller passed in. Call sites no longer assign that result. A rejected value still raises before `_acquire`.

## 2026-12-02 — `_firmware_degrees_from` is private

Students read degrees through `angle()`. The helper only decodes the 4-byte `0x46` reply. Not in `planetx.__all__`. Tests import the private name. `laps_per_sec` is the same shape and is still public.

## 2026-12-02 — encode helpers and `type(x) is int` checks

`_path_byte` is `_encode_path_to_byte`. `_move_dir` is `_encode_direction_to_byte` (leading `_` so it stays private). Both return the wire byte. `_check_amount` no longer shifts: `type(amount) is int`, then `>= 0`. `_check_speed` uses the same type test, so `True` and a float no longer pass. The shift did not test a 16-bit fit. Host tests for these paths passed.

## 2026-12-02 — speed error includes the rejected value

`_check_speed` `ValueError` now says `Got {speed}` after the 0..100 rule. A non-number still fails the comparison before that message.

## 2026-12-02 — speed percent is "a percent of top speed"

No "full scale" left in `motor.py`. Command speed text now says a percent of top speed: opcode notes for `0x77` and `0x60`, the `_check_speed` error, and `start`, `turn`, and `go_to`. 100 on `0x77` is still encoded as 900. `speed()` rotations per second are unchanged.

## 2026-12-02 — speed does not carry a direction

`_check_speed` still accepts 0..100 and rejects a negative. The error tells the student a negative number is not the other direction, and to pass `CLOCKWISE` or `COUNTERCLOCKWISE`. The helper note says a signed angular velocity would use the sign, and this function does not.

## 2026-12-02 — `_path_byte` direction hint names the three constants

`_path_byte(direction: SHORTEST | CLOCKWISE | COUNTERCLOCKWISE) -> int`. The return stays `int`: the wire bytes are 1, 2, and 3, which are not the student constants (`SHORTEST` is 0).

## 2026-12-02 — `_move_dir` direction hint names the two constants

`_move_dir(direction: CLOCKWISE | COUNTERCLOCKWISE)`. `from __future__ import annotations` keeps the board from evaluating it. The constants are plain ints, so a type checker still reads the hint as `int`.

## 2026-12-02 — `_move_dir` also covers `0x5E`

`[3]` direction 1 clockwise, 2 counterclockwise is used by `0x70`, `0x60`, and `0x5E`. This file does not send `0x5E`. `_path_byte` remains the different field for `0x5D`.

## 2026-12-02 — opcode bullets name `[3]`, `[5]`, `[6]`, and `[7]`

`[2]` stays in the shared preamble: the motor port, or 0 for the whole board. Opcode bullets repeat `[2]` only when it is 0 (`0x77`, `0x88`). `0x70` names `[3]` as direction.

## 2026-12-02 — `0x5D` path: assume MicroPython `modePostion` is the bug

Same motor, so one `[6]` mapping is likely wrong. `_path_byte` and the `_fill` difference now assume `Nezha_V2.py` `modePostion` is the bug and keep MakeCode numbers. TODO remains: marked shaft, confirm the numbers.

## 2026-12-02 — `_fill` docstring last pass

Grammar only: `0x5D` path list is parallel ("for"), and "neither does our current implementation." Left as claims: the opcode list is not only current `main.ts` (`0x5E` is the older file); `0x70` seconds are how long, not how far; `0x77` is also sent before `0x5D`, not only before `0x70`.

## 2026-12-02 — `0x5D` path numbers: one motor, so one stack is likely wrong

MakeCode and `Nezha_V2.py` assign different `[6]` numbers to shortest, clockwise, and counterclockwise. Same motor and board, so the bytes for one path must match. One mapping is likely a bug. This file still follows MakeCode. Marked-shaft test still open. Digest §5.1 updated.

## 2026-12-02 — `_fill` drops the second `[5]`/`[6]`/`[7]` map

Each opcode bullet already names those bytes. Kept two facts the bullets do not state: only `0x70`, `0x77`, and `0x5D` put a 16-bit value in `[5]` and `[7]` around `[6]`, and `0xF5` in `[6]` is filler. That 16-bit value is the `0x70` amount (turns, degrees, or seconds), the `0x77` speed, or the `0x5D` angle. `0x60` speed is one byte in `[5]`. `0x77` can hold 0–900; this file still sends integer percent × 9, so `speed=` has the same 101 steps as `0x60`. Unverified whether the motor honors a non-multiple of 9.

## 2026-12-02 — no second start via `0x5E`

Hypothesis: `0x5E` might use the speed last sent as `0x77`. Not in the sources. `start` already sends `0x60` with the percent in the same frame. No student benefit unless a board test shows `0x5E` still runs and uses a speed `0x60` cannot express. Not implemented.

## 2026-12-02 — `0x1D` may drive back to the power-on pose

Alex, MakeCode: zeroing turns the shaft to the pose from power-on, then the reading is 0. That is not declaring the current pose to be 0 (`set_zero`). `Nezha_V2.py` `servoPostionReset` text says reset position to the initial state and only sends `0x1D`. Public `encoder_zero` has the caution and a marked-shaft TODO. The `_fill` `0x1D` sentence is a TODO to rewrite after that test.

## 2026-12-02 — student text for `speed` and `angular_velocity`

`speed` docstring: rotations per second (rps), one full turn each second, steps of 0.01 (3.6 degrees per second). `angular_velocity`: degrees per second, steps of 1. Example 100 → 0.27. Behavior unchanged.

## 2026-12-02 — `angular_velocity` is degrees per second

`PlanetXSmartMotor.speed` stays rotations per second (`floor(raw / 3.6) * 0.01`, steps of 0.01). `angular_velocity` returns the `0x47` count, which is degrees per second. Host test: raw 100 → 100 and 0.27. Not on the board.

## 2026-12-02 — `Nezha_V2.py` note lists differences only

`_fill` opcode bullets no longer say where `Nezha_V2.py` matches. The closing note names four differences, bytes and meaning: `0x5D` path, missing `0x77`, `0x5E` start with no speed, `0x47` reply formula.

## 2026-12-02 — opcode bullets do not repeat the opcode on later bytes

Alex's `0x70` bullet is the pattern: name the value, then which byte holds the high byte and which the low byte. Later opcode bullets no longer say "the `0x5D` angle" and the like. Behavior unchanged.

## 2026-12-02 — opcode cases are a list under `[4]`

`_fill`: ``[4]`` is the opcode, and each bullet is one value of ``[4]`` plus the other bytes of that same frame. Alex started the ``0x70`` bullet. The dash indent matches the caution list.

## 2026-12-02 — no reason given for the `0x77` layout

MakeCode writes percent × 9 in `[5]` and `[7]` of `0x77`. `0x60` puts 0..100 in `[5]` only. `[5]` plus `[7]` can hold 0..900, so "900 does not fit in one byte" is not why the layouts differ. The source does not say why. Removed that clause from `_fill`.

## 2026-12-02 — `Nezha_V2.py` confirms most motor frames

Local `EF_Produce_MicroPython/Nezha_V2.py`: header, `0x70` amount split, `0x60` percent in `[5]`, stop, angle read, speed-read request, and `0x1D` match MakeCode. Not copied: `0x5D` path bytes, no `0x77`, extra `0x5E`, `0x47` formula `raw * 0.0926`. This file follows MakeCode. Caution is on `_fill`.

## 2026-12-02 — `0x77` is the speed of a later `0x70`

Not a separate ceiling. MakeCode stores it as `servoSpeedGlobal` (`setServoSpeed`). Percent × 9 is the rate, 100 → 900 deg/s. This driver keeps the name `_send_limit` / `_limit` because the same number estimates the wait. The `_fill` sentence says speed.

## 2026-12-02 — no detailed motor stage

Stages stop at `code_stage5.py`. Stage 4 turns the motor 10° each way and prints `angle()`. Stage 5 is the font stepper. No stage covers `go_to`, `start`, `speed`, the units, or the `0x5D` path bytes. Important TODO: add that on-device stage. The marked-shaft MakeCode check is one case in it. Note: `ai-notes/planetx-drivers/NOTES.md` § Stop and tokens.

## 2026-12-02 — `0x5D` path check is an important TODO

Alex: assume MakeCode matches the motor firmware, so this file keeps shortest=1, clockwise=2, counterclockwise=3. Validate on a marked shaft before treating the assumption as confirmed. Caution sits after the frame description on `_fill`. Note: `ai-notes/planetx-drivers/NOTES.md` § Stop and tokens.

## 2026-12-02 — `_fill` source paragraph reflowed

Same sentences. Split into the two source files, the byte `[6]` numbers, and which file this driver follows. The two numberings are a list.

## 2026-12-02 — `_fill` source paragraph names the `0x5D` byte

The source paragraph no longer uses "that frame" or "there" for the path. It names the `0x5D` frame, byte `[6]`, and MakeCode versus `Nezha_V2.py`. Behavior unchanged.

## 2026-12-02 — `0x5D` path disagreement is one wrong host

The motor accepts one path numbering. MakeCode and `Nezha_V2.py` both name clockwise and send different bytes, so one host is wrong. This file follows MakeCode. Which host matches the firmware is still an on-device check.

## 2026-12-02 — `_fill` states the `0x5D` path numbers

The source paragraph now gives both files' path bytes: MakeCode shortest=1, clockwise=2, counterclockwise=3; `Nezha_V2.py` clockwise=1, counterclockwise=2, shortest=3. Behavior unchanged.

## 2026-12-02 — motor frame bytes are listed on `_fill`

`_fill` documents every index of the 8-byte frame and every opcode in current MakeCode `pxt-nezha2` `main.ts`, including `0x5E` and `0x88`, which this file does not send. `0xF5` is recorded as filler with no further meaning in the extension. Sources are the MakeCode URL and `Nezha_V2.py`. Behavior unchanged.

## 2026-12-02 — `_path_byte` states the vendor byte disagreement

MakeCode and `Nezha_V2.py` assign different bytes to opcode `0x5D`. The helper sends the MakeCode bytes. The docstring says both assignments. Which one the firmware obeys is still the open on-device check in `ai-notes/digests/nezha-v2-motor-protocol.md` § 5.1.

## 2026-12-02 — `_path_byte` names the two path enums

"MicroPython swaps those numbers" was the wrong picture. MakeCode `0x5D` is shortest=1, clockwise=2, counterclockwise=3. `Nezha_V2.py` is clockwise=1, counterclockwise=2, shortest=3. The helper follows MakeCode. Not re-checked on the motor.

## 2026-12-02 — maintainer docs on the motor frame helpers

Docstrings on `_fill`, `_path_byte`, `_move_dir`, `_check_speed`, and `_check_amount` in `lib/planetx/motor.py`. Behavior unchanged.

## 2026-12-02 — motor token, claim order, and 2-byte speed read

Built in `lib/planetx/motor.py`. Bad arguments raise before `_acquire`. Motor `Token` is its own class with the same two bits as `leds.Token`: a wait that ends on its own, including the time limit, sets `was_completed`; `start` does not; a later command does not clear it. `speed()` reads 2 bytes, `angle()` reads 4. Host `tests/test_planetx_drivers.py`: 45 passed. Not on the board.

## 2026-12-02 — claim-before-error is a TODO, not a fix

Alex: mark every motor path where a bad argument expires the token before the error. `# TODO` on `set_zero`, `start`, `turn`, and `go_to` (`go_zero` goes through `go_to`). Behavior unchanged. Note: `ai-notes/planetx-drivers/NOTES.md` § Stop and tokens.

## 2026-12-02 — session opened on motor and strip/ring polish, before Stage 5

`code_stage5.py` is the pending script review. Before that: `lib/planetx/motor.py` and `lib/planetx/neopixel.py`. No driver edit this turn. Review to carry in: a bad `start` / `turn` speed or `go_to` direction claims the motor before the error, so the previous token is already expired; the motor `Token` is still one bit (two-bit decision of 2026-11-15 is unbuilt; `ai-notes/design/token-equivalence.md` is not on disk); `speed()` passes a 2-byte length that `_read_encoder` ignores. The strip already checks, then acquires. Alex's current `PixelSequence` is one row (`_one_row`): blank lines skipped, a second row raises, same whitespace collapse as `Image`. Leave that. Detail: chat review of this date. Notes corrected: `ai-notes/planetx-drivers/NOTES.md` § Ring pattern string is built.

## 2026-11-29 — `deinit` typo

`light.py` `deinit`: "already to using" → "ready to use". No other change.

## 2026-11-29 — `deinit` acknowledgement is an already-running button

The press is not the new sensor starting itself. The program cannot see that a module was plugged in, so `PlanetXLightSensor.deinit` says: release the pin, plug the next sensor, wait for a press on a button the program is already using, and only then initialize the new sensor. A press on the sensor just plugged in cannot be that signal, because nothing is reading it until its object exists. Supersedes the earlier "construct first, then press" flag.

## 2026-11-29 — `average_lux` example uses the tighter gap

`average_lux` docstring: dark below `100-10` (90 lx), bright above `100+10` (110 lx). The single-reading example in `lux()` stays at 80 and 120. No behavior change.

## 2026-11-29 — three `light.py` docstring mismatches fixed

`lux()` wait sentence is ``await asyncio.sleep_ms(0)`` or longer (`pause_ms` is not a name in that example; 0 is enough, a longer wait is fine). `average_lux` prose limits are 80 and 120, matching the example. `deinit` says construct the new sensor first; a button press is the acknowledgement after that. No behavior change.

## 2026-11-29 — Stage 4 times `lux()` and `average_lux`

`code_stage4.py`: `time_lux` calls `lux()` 100 times with no `await`. `time_average_lux` awaits `average_lux(measurements=100, pause_ms=0)`. Ring and motor are unchanged. Not deployed. Not committed.

## 2026-11-29 — `lux()` example stays a main loop

`lib/planetx/light.py` `lux()` docstring: the two-limit snippet has no `await`. Prose says it can run in a loop, and that several readings should wait between them. Typo fix only: the `` ` `` around `asyncio.sleep_ms(pause_ms)` was unclosed, and a space sat before the comma. Flagged, not changed: that call names `pause_ms` (a parameter of `average_lux`) and omits `await`; the `average_lux` prose still says 100±10 while the example uses 80 and 120; `deinit` still puts the button press before the button is constructed. No behavior change.

## 2026-11-28 (evening) — dropped `reader` from the light sensor

Done. `PlanetXLightSensor.__init__(self, *, port)` only. `lux()` reads `AnalogIn.value`. `Callable` import removed. `test_u16_full_scale_is_1023_counts` constructs through a fake `analogio.AnalogIn` (`value` 65535 → `lux()` 14000). Map checks stay on `_u16_to_counts` / `_counts_to_lux` (0 / 100 / 200 / 1023 → 0 / 800 / 1600 / 14000); those helpers were not edited, so the anchor lux numbers did not change. Host pytest, those light tests plus the missing-fake assert: 5 passed. Not deployed. Not committed. Alex's class docstring and the ordinary-light `lux()` sentences stayed. Grant: the handoff entry below.

## 2026-11-28 (evening) — light-sensor edge tests added

Done, host only, `tests/test_planetx_drivers.py`. Literals match the helpers, so `lib/planetx/light.py` was not edited. `_u16_to_counts`: −1 → 0, 65536 → 1023, 64 → 0, 65 → 1. `_counts_to_lux`: 199 → 1592, 201 → 1615. `lux()` on one fake `AnalogIn`: raw 0 → 0, 12812 → 1592, 12813 → 1600, 32768 → 6285. Existing knots and the three `averaged_lux` tests were not repeated. No J4 case. `pytest -k "lux or light_sensor or u16"`: 10 passed. Not deployed. Not committed.

## 2026-11-28 (evening) — `lux(samples=10)` replaces `averaged_lux`

`PlanetXLightSensor.lux` takes `samples` and defaults to 10. It sums the raw readings, divides once, then converts once. `lux(1)` is a single reading. `averaged_lux` is gone. Host tests updated (default read count 10, mean-then-convert via `lux(2)`, bad `samples` on `lux`). `code_stage4.py` still times 100 calls; each call now reads 10 times. `pytest -k "lux or light_sensor or u16 or counts_to"`: 10 passed. Not on the board.

## 2026-11-28 (evening) — handoff granted: light-sensor edge tests

Executed the same evening (entry above). At grant time, still open, host tests only: clamp raw −1 and 65536; first count step raw 64 → 0 counts and raw 65 → 1; split neighbors 199 → 1592 lux and 201 → 1615 lux; `lux()` at raw 0, 12812 (1592), 12813 (1600), and 32768 (6285). No `J4` duplicate. No `lib/planetx/light.py` edit unless an assertion disagrees with the code, in which case stop. Do not deploy. Do not commit.

## 2026-11-28 (evening) — `averaged_lux` sums raw readings, then converts once

`PlanetXLightSensor.averaged_lux(samples=100)` adds `AnalogIn.value` samples, integer-divides once, then one `_u16_to_counts` and one `_counts_to_lux`. The `lux()` docstring names averaging as the second way to quiet a wobble, beside two limits. Host tests: default reads 100 times; 0 then 65535 converts the mean raw 32767, which is not the average of the two lux numbers; `samples` below 1 is `ValueError`, `True` is `TypeError`. `pytest -k "lux or light_sensor"`: 6 passed.

## 2026-11-28 (evening) — `lux()` docstring uses ordinary light levels

Student text in `lib/planetx/light.py` no longer mentions the lighthouse. 100 lux is a dim corridor (walk, not read). About 500 is a classroom or office. About 14000 is this sensor's top, full daylight out of the sun. Sources: CIBSE Guide A activity bands (100 corridor, 500 office) and the common illuminance table (full daylight not in sun 10,000–25,000; direct sun far above).

## 2026-11-28 (evening) — handoff granted: drop `reader` from the light sensor

Executed the same evening (entry above). At grant time `PlanetXLightSensor.__init__` still took `reader` (a test callable, 0..65535). The grant was: next chat removes it. `lux()` reads `AnalogIn.value` only. `tests/test_planetx_drivers.py` `test_u16_full_scale_is_1023_counts` is the call site to retarget onto a fake `analogio.AnalogIn`; `test_light_sensor_reads_the_analog_pin` already does that. Map tests stay on `_u16_to_counts` / `_counts_to_lux`. Inspiration, read-only: `lib/buttons.py` (`_from_queue` is private and not needed here; the monkeypatch of `keypad`/`board` is the pattern) and `tests/test_display_core_host.py` (fake `neopixel` before the real constructor). Student docstrings vs `#` maintainer comments: `universal/CODING_PRINCIPLES.md` row *Split docstring audiences*. Alex's class docstring (yellow ports, J3/J4 digital, `ValueError`) stays. Out of scope: `lib/display/` edits, `lib/buttons.py` edits, motor `bus` / ring `pixels` hooks, deploy, commit, Nezha rename.

## 2026-11-28 (evening) — light class docstring says why only J1 or J2

`PlanetXLightSensor` docstring: the sensor sends a voltage, so only the yellow Nezha2 ports J1 and J2 work. J3 and J4 are red (on or off) and raise `ValueError`.

## 2026-11-28 (evening) — light comments name the two ELECFREAKS repositories

`lib/planetx/light.py`: the 65535→1023 comment no longer says "Elecfreaks tree". `_counts_to_lux` cites `pxt-PlanetX` `basic.ts` `lightSensor` and `PlanetX_MicroPython` `light.py` `get_lightlevel` by repository URL, plus the product page that shows the call and not the formula.

## 2026-11-28 (evening) — light lux map cites MakeCode and the MicroPython floor

`lib/planetx/light.py`: `_u16_to_counts` is our 65535→1023 scale (both vendor trees already read 0..1023). `_counts_to_lux` follows MakeCode `lightSensor` (`pxt-PlanetX` `ba4043b`), one sample, integer. PlanetX_MicroPython `light.py` (`268740c`) subtracts a dark floor of 45 below 200 counts. The EF05001 wiki does not print either formula. Notes: exp16 `ai-notes/planetx-drivers/sources.md` § Lux. No behavior change.

## 2026-11-28 (evening) — `light.py` import comment names the missing-fake failure

`lib/planetx/light.py` import comment: a test that needs `analogio` replaces the host `None` with a fake; leaving it `None` raises `AssertionError` in `PlanetXLightSensor.__init__`. No behavior change.

## 2026-11-28 (evening) — review chat opened on Stage 4, then Stage 5

Stage 3 stays confirmed. Active deploy is `code_stage4.py`. Stage 5 (`code_stage5.py`, polished glyphs, A previous / B next) is the next script and is still a commented manifest line. No code edit this turn. Kickoff preferences restated: treat Alex's file edits as intentional and refine on the latest text; treat his wording as intent, not a paste target; spend his time only on a device step the host cannot settle. `Notes/prompts.md` kickoff line updated from Stage 3–4 to Stage 4–5. Detail: `CONTEXT.md` § Resumption point.

## 2026-11-28 — Nezha port plan is written, not started

Execution plan for a fresh chat: exp16 `ai-notes/plan/nezha2-port-namespace/plan_v1.0.md`. Rename `ports.py` → `nezha2.py`, keep the polished prose, `from planetx.nezha2 import Nezha`, no flat `J1`. Do not run it during the Stage 4 smoke test. No deploy, no commit.

## 2026-11-28 — `Nezha.J1` is a namespace proposal, not built

Alex wants `PlanetXLightSensor(port=Nezha.J1)` so the call names the box. The generation stays in the import (`from planetx.nezha2 import Nezha`); the call does not repeat the digit, because one program has one expansion board. Pre-production: do not keep flat `from planetx import J1`. The file move is a rename of `ports.py` to `nezha2.py`; keep its docstrings and maintainer comments, then add `class Nezha`. After Stage 4/5. Note: exp16 `ai-notes/planetx-drivers/NOTES.md` § Port namespace.

## 2026-11-28 — when to open the support matrix and the tricks README

Digest, not a copy. Matrix is `en/latest` (moving); BPI-Bit-S2 row that day has `ulab`, `keypad.Keys`, no user `asyncio`, frozen `neopixel`. Tricks README is the recipe index; its fade listcomp is the slow form already bounded. Home: `concepts/circuitpython-runtime.md` § *When to open the support matrix and the tricks catalog*.

## 2026-11-28 — ulab 10× does not move this 5×5; no board probe

Parallel to the Stage 4/5 review (other chat). Todbot's fade is ~40 ms → ~4 ms on 256 LEDs, RP2040, `show()` not in the timer. This board's `show()` of 25 is 1954 µs, and the blit is bit tests plus a LUT. Stock 10.3.0 `bpi_bit_s2` builds with `ulab`; `import ulab` not run here. Host CPython matched the two fade kernels; its microseconds are not a forecast. `lib/display/` and the stage scripts were not edited. Log: exp16 `ai-notes/2026-11-28_ulab-fade-bound/EXPERIMENT.md`.

## 2026-12-05 — MakeCode NeoPixel API noted

Screenshot of the MakeCode Neopixel drawer, plus `microsoft/pxt-neopixel` `neopixel.ts` at `92248f15994d` (2026-09-20). `pxt-PlanetX` 1.6.12 does not define those blocks. Spec: exp16 `ai-notes/planetx-drivers/makecode-neopixel-api.md`. `shift`/`rotate` of `+1` move colors toward pixel 0 and do not `show`. Brightness starts at 128 and does not repaint the buffer.

## 2026-12-05 — short LEFT scroll sits on the last LEDs

`blank_edges=False` and a sequence that fits: `_scroll_starts` returns pixel 0 for `+1`, and `count - length` for `-1`. The module-intro picture is `[▣▣☐☐]` for `RIGHT` / `CLOCKWISE` and `[☐☐▣▣]` for `LEFT` / `COUNTERCLOCKWISE`. Host `test_planetx_drivers.py`: 49 passed.

## 2026-12-05 — scroll picture labels name the comparison

Exp16 `lib/planetx/neopixel.py` module intro: each first-frame picture is labeled `content sequence longer than LED strip` or `content sequence shorter than LED strip`, with the direction named on that line.

## 2026-12-05 — scroll start pictures name both directions

Exp16 `lib/planetx/neopixel.py` module intro `blank_edges` text no longer says "the default direction". First-frame pictures, strip of 4: long and short, for `RIGHT`/`CLOCKWISE` and for `LEFT`/`COUNTERCLOCKWISE`. Same marks as `_place`: `[ ]` the strip, `▣` on an LED, `☐` off, `▪` off the strip.

## 2026-12-05 — cell introduced before the scroll sentences

Exp16 `lib/planetx/neopixel.py` module intro: ``PixelSequence`` now says each picture entry is a cell, cell 0 is the first entry, and it lands on pixel 0 unless ``start`` is passed. The scroll sentences still say "cell 0".

## 2026-12-05 — stage 4b task comments

`code_stage4b.py` cut-off scroll: comments on `create_task` (starts now, value is a Task) and `await scroll` (the Task's result is the Token).

## 2026-12-05 — stage 4b cuts off a looping scroll

`code_stage4b.py` starts `scroll_sequence(..., loop=True)` and `fill` yellow after 0.5 s. The log prints `OK` when `was_completed` is false and `is_expired` is true. Not redeployed.

## 2026-12-05 — stage 4b one ring, show cut off

`code_stage4b.py` builds `PlanetXRainbowRing` once. Each cycle starts `show_sequence` for 2000 ms and `fill` yellow after 0.5 s. The show token should report `was_completed` false and `is_expired` true. No `deinit`. Not redeployed.

## 2026-12-05 — scroll direction built

Alex: do the refactoring. `lib/planetx/neopixel.py`: `RIGHT = CLOCKWISE = 1`, `LEFT = COUNTERCLOCKWISE = -1`. `scroll_sequence(..., direction=RIGHT)` uses that integer as the index step of cell 0. Default `+1` enters at pixel 0 when `blank_edges` is true. Not exported from `planetx` (motor `COUNTERCLOCKWISE` stays 2). Tests: `test_planetx_drivers.py` 49 passed. `code_stage4b.py` scroll print lines match the default. Not redeployed.

## 2026-12-05 — stage 4b repeats

`code_stage4b.py` loops. Each pass prints `=== cycle N ===`, runs the ring calls, `deinit`s, and the next pass builds a new `PlanetXRainbowRing` on J2. Not redeployed.

## 2026-12-05 — scroll signs confirmed, still not built

Alex, after the ring layout check: clockwise is a right shift and counterclockwise is a left shift. Uniform assignment stands: `CLOCKWISE = RIGHT = +1`, `COUNTERCLOCKWISE = LEFT = -1`. `+1` is the next higher pixel number on both the strip and the ring. Recorded in `Notes/scroll-direction-plan.md`. Not an execution go-ahead.

## 2026-12-05 — ring confirmation left the library

The 2026-12-05 confirmation comment above `PlanetXRainbowRing` in `lib/planetx/neopixel.py` was removed. The drawing stays in the module intro and the class docstring. The confirmation and the still-open straight-strip `_place` diagram are in `ai-notes/planetx-drivers/NOTES.md` § Ring layout.

## 2026-12-05 — ring layout confirmed

Alex, after `code_stage4b.py` on the ring: the ASCII on `PlanetXRainbowRing` is the physical layout. Cable on the left, pixel 0 beside the connector, then clockwise. Pixel 2 is the top LED. Pixel 6 is the bottom LED. The class sentence that still said pixel 0 is at the top is corrected. Module intro typo "calbe" → "cable". Scroll plan updated: `+1` is still the next higher index, and that is clockwise on this ring. `_place` linear diagram still pending.

## 2026-12-05 — stage 4b deployed

Alex asked to deploy current `lib/` and `code_stage4b.py` to check which lamp is pixel 0. Manifest switched: `code_stage4.py` commented, `code_stage4b.py -> /code.py` active. `scripts/sync_lib_to_board.py` copied 7 (including `lib/leds.py` and `lib/planetx/neopixel.py`), 23 unchanged. `scripts/sync_files_to_board.py` copied `code_stage4b.py` to `/Volumes/CIRCUITPY/code.py`. Board: CircuitPython 10.3.0, BPI-Bit-S2. Ring observation not yet reported.

## 2026-12-05 — scroll direction plan revised, still not executed

Alex: the library is being designed, so scroll need not keep the frames the current code produces. `Notes/scroll-direction-plan.md` replaced. `+1` is the index step of cell 0 on both the strip and the ring. `RIGHT = CLOCKWISE = +1`, `LEFT = COUNTERCLOCKWISE = -1`. Default is `+1` (right / clockwise). No per-class sign flip, no per-class default. Constants stay in `planetx.neopixel` because the package `COUNTERCLOCKWISE` is the motor's `2`. Not approved for execution.

## 2026-12-05 — scroll direction plan, not executed

Plan: `Notes/scroll-direction-plan.md` in the Exp16 repo. Strip left/right and ring clockwise/counterclockwise share `+1`/`-1` as names, not as the raw index step. `LEFT = CLOCKWISE = +1`, `RIGHT = COUNTERCLOCKWISE = -1`. Strip maps `+1` to index step `-1` (today's scroll, toward pixel 0). Ring maps `+1` to index step `+1` (clockwise on the working picture). Default omits `direction` and keeps today's frames, so the ring default is `COUNTERCLOCKWISE`. Constants stay in `planetx.neopixel` because `from planetx import COUNTERCLOCKWISE` is the motor's `2`. Not approved for execution. Open point: ring default could instead be clockwise, which would change current ring scrolls.

## 2026-12-05 — ring pixel numbers, working picture

Exp16 `lib/planetx/neopixel.py` module intro now draws the 8-LED ring: pixel 0 at the top, then clockwise, pixel 4 at the bottom. Alex set that numbering. Not checked on the ring. `code_stage4b.py` steps 1 and 2 are the check. TODO above `PlanetXRainbowRing` says to correct the picture if those lamps are not top and bottom. The `_place` linear diagram is still pending.

## 2026-12-04 — WS2812B nutshell in the strip intro

Exp16 `lib/planetx/neopixel.py` module intro: Alex started "In a nutshell, ...". Completed for a student: one data wire, one color per LED, the first LED keeps the first color and passes the rest on, that LED is pixel 0, colors are `(red, green, blue)` 0–255. "a LED" → "an LED". No wire-order detail in that paragraph.

## 2026-12-04 — stage 4b ring check, diagram still pending

`code_stage4b.py` lights pixel 0, then the last pixel, then the other public ring calls (`count`, `fill`, `brightness`, `clear`, `off`, `hsl`, `render_sequence`, `show_sequence`, `scroll_sequence`, `deinit`). Ring on J2. Manifest line is commented. `code_stage4.py` stays the active `/code.py`. ASCII circle in `PlanetXRainbowRing` waits on watching steps 1 and 2. TODO sits above that class in `lib/planetx/neopixel.py`. Do not assign a clock position before that.

## 2026-12-04 — say GPIO interface port, not jack

Alex: Elecfreaks' name, and the clearer phrase, is "GPIO interface port" (not "jack", and not "GPIO interface" alone). Exp16 `lib/planetx/neopixel.py` module intro uses that. The pin-to-port direction from the entry below stays.

## 2026-12-04 — jack wiring reads pin → jack

Exp16 `lib/planetx/neopixel.py` module intro no longer says `J1 → P8`. The microcontroller pin is routed out to the jack: P8 to J1, P12 to J2, P14 to J3, P16 to J4. The strip uses one of the jack's two signal wires. Same arrow turned around in `lib/planetx/crash.py`. EF05052 GPIO adapter silkscreen is G, V, S1, S2, V, G; which of S1 or S2 is that signal wire is not in the photos or the pin table. Noted in `ai-notes/planetx-drivers/sources.md` § Jack wires. Not guessed into the student text.

## 2026-12-02 — ring wrap is two loops, one modulo

Exp16 `lib/planetx/neopixel.py` `_place`: the per-pixel `%` is gone. On the ring, `start` is reduced into `0 .. count-1` once, and only when it is outside that range; then two straight loops (through the last pixel, then from pixel 0). A strip still clips. Negative `start` stays legal (`start=-1` is the last lamp on the ring). The Kolibrie interval fast-forward (double the step instead of dividing, for a clock that skips many periods) is the wrong tool: a pixel index is folded once, and one `%` is cheaper than a Python doubling loop. Not used. Host `test_planetx_drivers.py`: 41 passed.

## 2026-12-02 — maintainer docs on strip private helpers

Exp16 `lib/planetx/neopixel.py` `_acquire`, `_check_int`, `_check_time`, `_place`, `_sleep`: docstrings follow the display private-helper shape (contract, who calls, error example, check-before-acquire). `#` comments carry the bool/`type is int` reason, why `_check_time` writes the type test out, one push per frame, and the ticks / final-await limits. The old "same hold as display" pointer is replaced by that full text.

## 2026-12-02 — PixelSequence third sentence

Alex simplified the cell-0 sentence in Exp16 `lib/planetx/neopixel.py` and left "unless you pass start" as a fragment. Completed as its own sentence: unless you pass ``start``, cell 0 stays on that first LED pixel. Also "pixels show" → "shows" (the subject is "string"). His "Whitespaces are for readability only." kept.

## 2026-12-02 — "worked example" dropped

`lib/leds.py` `Token` docstring now says "The example below is for the display." immediately above the ``scroll_string`` sample. "Worked example" is textbook jargon, not a student term.

## 2026-12-02 — shared LED module built

`lib/leds.py` holds `RGBcolor`, `ColorDict` (inside the `typing` guard) and the two-bit `Token`. Exp16 `lib/display/core.py` and `lib/planetx/neopixel.py` import that class. The class docstring is the display text, plus two sentences: the strip returns this same token, and the worked example is for the display. Property text is the display text, unchanged. `from planetx import Token` stays the motor's one-flag token. Host pytest from `tests/`: `test_planetx_drivers.py` and `test_display_core_host.py`, 623 passed, 1 xfailed.

## 2026-12-02 — shared LED module, not a shared device class

Alex asked whether `RGBcolor`, `ColorDict`, and `Token` should live in one module that Exp16 `lib/display/core.py` and `lib/planetx/neopixel.py` both import, on the `lib/buttons.py` pattern. Recommendation, not built: a small `lib/leds.py` (same seat as `buttons.py`) holding the two aliases inside the `typing` guard and the two-bit `Token` body. Each device keeps a thin `Token` subclass so `help()` still shows that device's example (`scroll_string` / `clear` vs `scroll_sequence` / `off`). `Display` and `PlanetXNeoPixel` stay separate classes. `planetx.Token` stays the motor's one-flag token in `motor.py`. Neither device module imports the other.

## 2026-12-02 — why the strip spells color types out

`RGBcolor` and `ColorDict` exist only in Exp16 `lib/display/core.py`, inside the `typing` import the board skips (recorded 2026-11-08: strip left inline). `planetx/neopixel.py` does not import `display`. `PixelSequence` now takes the same pair as `Image` (`tuple[int, int, int] | dict[str, tuple[int, int, int]]`). `fill` and `set_pixel` take the single tuple. Names were not copied into the strip file.

## 2026-12-02 — one row, stop at the second

`_one_row` keeps a single `row`. A blank line is skipped. The first content line is stored. The next content line raises `ValueError` and the rest of the pattern is not read. Host `test_pixel_sequence_is_one_row` passed.

## 2026-12-02 — strip tier block matches the display frame

Exp16 `lib/planetx/neopixel.py` module intro now uses the same frame as Exp16 `lib/display/core.py`: "Two kinds of methods, called tiers", Tier 1 names then the sentence, Tier 2 "inside your own code, write await before calling the following methods" then the names, then the wait and the Token. No ``async def`` in that lead-in. No ``repeat_until_cancelled`` on the strip. Setting ``brightness`` is listed with the immediate calls because it is a property, not a method name.

## 2026-12-02 — slip versus revert on the Tier 2 line

Alex's edit put the method names immediately after "write await" and removed ``async def``. "inside your own" and "before the calling the" do not parse. Restoring ``async def`` was a revert. The repair is "inside your own code, write ``await`` before calling the following methods". The strip lead-in matches. Guideline: `CODING_PRINCIPLES.md` *Fix a slip in the user's edit. Do not restore what the edit removed.*

## 2026-12-02 — do not restore a deleted phrase

Alex removed ``async def`` from the Exp16 display Tier 2 line. I put it back. That restoration is rejected. The line is his wording again: "inside your own, write ``await`` before the calling the following methods". Recorded in `CODING_PRINCIPLES.md`.

## 2026-12-02 — awaited-method intro, display and strip

Exp16 `lib/display/core.py` Tier 2 intro now says: write ``await`` inside your own ``async def``, your code stays on that line, other tasks keep running, the ``Token`` facts, and that ``repeat_until_cancelled`` does not finish. Exp16 `lib/planetx/neopixel.py` uses the same sentences for ``show_sequence`` and ``scroll_sequence``. The strip has no ``repeat_until_cancelled``.

## 2026-12-02 — strip docs carry the display explanations

Exp16 `lib/planetx/neopixel.py` module text now states the two tiers, `start`, times, and cancellation in the same kind of sentences as Exp16 `lib/display/core.py`. `render_sequence`, `show_sequence`, `scroll_sequence`, `PixelSequence`, `set_pixel`, and `deinit` restate their contracts instead of pointing at `show_image`. `set_pixel` outside the strip draws nothing and still expires a running token, as on the matrix. Host `test_planetx_drivers.py` includes that case.

## 2026-12-02 — strip Token docstring follows the display Token

Alex: Exp16 `lib/display/core.py` `Token` (about lines 572–585) is the polished student text. The strip `Token` had condensed it. Rewritten sentence by sentence with strip words (`pixels`, `scroll_sequence`, `off`). Do not shorten a reviewed display docstring when carrying it to a similar class. `CODING_PRINCIPLES.md` *A similar component uses the existing API shape* 1→2.

## 2026-12-02 — strip hold imports adafruit_ticks

`planetx/neopixel.py` no longer copies the `2**29` clock. It imports `ticks_add`, `ticks_diff`, and `ticks_ms` the way Exp16 `lib/display/core.py` does. Host tests install a stub in `tests/conftest.py` because `lib/adafruit_ticks.mpy` does not import there. `test_planetx_drivers.py` and one display host test passed (40).

## 2026-12-02 — strip API follows the display tiers

Alex: the NeoPixel strip is the display's kind of thing. Use that API and those practices. Generalize. Do not invent a parallel vocabulary. Sequence calls are `render_sequence`, `show_sequence`, `scroll_sequence`. `start` is the 1D `start_col`. The hold copies `display._sleep_pollable` (47 ms, ticks deadline). Recorded in `CODING_PRINCIPLES.md` *A similar component uses the existing API shape*.

## 2026-12-02 — strip Token matches the display Token

The strip `Token` had only `is_expired`. It now uses the display's two bits: `was_completed` and `is_expired`, set by `_expire` and `_complete_unless_expired`. `show` and `scroll` mark completion on return. Alex: keep the same design across classes unless matching it is significantly cumbersome. Recorded in `CODING_PRINCIPLES.md`. The motor `Token` is still one flag. Host `test_planetx_drivers.py`: 39 passed.

## 2026-12-02 — a strip pattern is one row

`PixelSequence` uses the `Image` row rules: split on newlines, drop whitespace inside the row, skip a blank line. A second row of marks raises `ValueError`. A newline is no longer another lamp. Host `test_pixel_sequence_is_one_row` covers it.

## 2026-12-02 — PixelSequence render, show, and scroll

`lib/planetx/neopixel.py`: one parsed object, `PixelSequence(pattern, color=WHITE)`. `PlanetXNeoPixel` and `PlanetXRainbowRing` gain `render`, `show`, and `scroll`. The old no-argument `show` is gone. Ring `start` wraps. Scroll slides on and off both. Class docstrings say which calls return immediately and which are awaited, and name the port instead of the P-number list. Host `test_planetx_drivers.py`: 39 passed. Not on the board.

## 2026-12-02 — parsed pixels are PixelSequence and PixelRing

Hardware classes stay `PlanetXNeoPixel` and `PlanetXRainbowRing`. `pattern` is the source string. A parsed line is a `PixelSequence`. A parsed circle, last cell next to the first, is a `PixelRing`. Not built. Note: exp16 `ai-notes/planetx-drivers/NOTES.md` § Ring pattern string.

## 2026-12-02 — ring pattern string, zero not yet on the hardware

A strip pattern will use the display pattern grammar. First cell is pixel 0, the first LED on the data wire. The EF05015 lamp that is pixel 0 is unset until a one-LED test. Not built. Note: exp16 `ai-notes/planetx-drivers/NOTES.md` § Ring pattern string.

## 2026-12-02 — strip docstring states the sync LED rule

`PlanetXNeoPixel` and `PlanetXRainbowRing` class docstrings: methods that change the LEDs do so before they return; they are not async. Public `show` has no caller in this repo; each mutator already calls the firmware `show`. A multi-pixel write that shows once is the open API question. Not built.

## 2026-12-02 — ring docstrings name the data wire

`lib/planetx/neopixel.py`: class docstrings state the second-pin map. `brightness` says a set lights the strip immediately. `deinit` says the strip cannot light pixels afterwards. The `0.20` comment no longer cites MakeCode's 0.5 default; that comparison is in `ai-notes/planetx-drivers/NOTES.md` § Ring versus Display.

## 2026-12-02 — ring constructors take no test double

`PlanetXNeoPixel` and `PlanetXRainbowRing` no longer take `pixels=`. Tests monkeypatch `planetx.neopixel.neopixel`, same seam as `planetx.light.analogio`. Host: the three ring tests in `test_planetx_drivers.py` passed. `PlanetXSmartMotor` still takes `bus`, `settle_s`, `poll_s`.

## 2026-11-29 — clarification belongs in the source

Alex thanked the chat explanation together with the maintainer comment on `firmware_degrees_from`. Recorded as `CODING_PRINCIPLES.md` *A chat clarification of a line also lands beside that line* (`[user]`, experimental, 1).

## 2026-11-29 — encoder sign bit follows the byte count

`firmware_degrees_from` no longer subtracts a fixed `2**32`. The modulus is `2**(8*len(word))` for `word = buf[:4]`. Same value on host and board; the 32 is the 4-byte reply, not the CPU word. Host test also passes −10 tenths in a 2-byte word. Not on the board.

## 2026-11-28 — Stage 4 motor shaft did not move

Alex: light and ring behaved; the motor looked uninvolved. Matches the board traceback. `turn` raises in `_firmware_degrees` before the 0x70 move; only the speed-limit frame is sent. Host `firmware_degrees_from` already sign-extends. Board copy still the old `signed=True` line.

## 2026-11-27 — J2 ring lit yellow for about 1 second

Alex, same Stage 4 runs: the rainbow ring on J2 lit yellow for about 1 second. Matches `fill((255, 150, 0))`, `asyncio.sleep(1)`, `off()` between the lux print and `turn`. No serial line. Motor still unconfirmed.

## 2026-11-27 — flashlight moves the J1 light reading

Alex, CTRL-D with a flashlight on the PlanetX light sensor: `lux 3001` (100 calls, 33 ms), after an ambient `lux 88` (32 ms). Same `code_stage4.py` path. Curve puts those near 11 and 293 counts (0..1023). Confirmed the sensor follows more light. Both runs still die at `signed=True` (board `motor.py` unchanged). Detail: `CONCLUSIONS.md`.

## 2026-11-27 — encoder read no longer calls `signed=True`

CTRL-D on the same board repeated the stop: `lux 88`, 100 calls in 32 ms, then the same `NotImplementedError: signed=True`. `firmware_degrees_from` now sign-extends a 4-byte little-endian word without `signed=`. Host `test_firmware_tenths_round_and_speed_formula`: 1 passed (−10 tenths → 359°). Not on the board until Sync Lib. Ring still unconfirmed.

## 2026-11-27 — Stage 4 deployed; encoder read raises on this firmware

Alex's manifest (do not revert): `.vscode/cpfiles.txt` active line is `code_stage4.py -> /code.py`. Stage 3 and Stage 5 are comments. `code_stage3.py` live idle is `_IDLE = "loop"`; `# _IDLE = "repeat"` is commented. Both idle modes already passed earlier the same night.

Serial, UID `0740D10F1BE9`, CircuitPython 10.3.0, after the Stage 3 reloads: `lux 760 100 calls ms 32`, then traceback `code.py` line 42 `main` → `motor.turn` → `_firmware_degrees` → `firmware_degrees_from` → `NotImplementedError: signed=True`. That is `int.from_bytes(buf[:4], "little", signed=True)` in `lib/planetx/motor.py`. Host tests use the same keyword (`tests/test_planetx_drivers.py`) and pass on CPython. The ring yellow fill is between the lux print and this call and was not printed. Not fixed this session. Display `Token` / `_acquire` re-read; no `lib/display/` edit.

## 2026-11-27 — Stage 3 confirmed on the board

Alex, UID `0740D10F1BE9`, CircuitPython 10.3.0: human testing shows `code_stage3.py` works. `_IDLE` was left at `"loop"`. A/B `on_pressed`, C/D `on_released`, class `ButtonCounter`. Serial log cycles 1–4 (same night): four `[OK]` 0.5000 s sleeps; counts match the code. The marquee string is the counts from before `scroll_string`, so an event during the marquee shows up in the next cycle's string. Later the same night: `_IDLE = "repeat"` is a second assignment under `"loop"` (the second wins). Alex: that mode behaves as expected. Cycle 1 sleep `[OK]`, then `repeat_until_cancelled` and no step 4, while A/B presses and C/D releases kept counting. Stage 4 and Stage 5 stay commented and unstarted. Detail: `CONCLUSIONS.md` Stage 3 row.

## 2026-11-26 — Stage 3 device test started; handoff to a fresh chat

Alex is on UID `0740D10F1BE9` testing `code_stage3.py` (CircuitPython 10.3.0). He asked for a fresh chat for refinements and questions. Not confirmed yet. Active deploy line in `.vscode/cpfiles.txt` is `code_stage3.py -> /code.py`. `_IDLE` defaults to `"loop"`. Stage 4 and Stage 5 stay commented lines. Do not redo Stage 2. Do not deploy, wipe the board, or edit `lib/display/` unless he asks. Detail: `CONTEXT.md` § Resumption point, 2026-11-26.

Same day: paragraph (a) now says a later `on_pressed` replaces that button's press handler (analogously for `on_released`). This script still does not register release handlers. The module docstring was reflowed to about 120–160 characters per line. Checklist item 1 now says both button modules, one press handler for each of A, B, C, and D, once before the cycle loop. Adopted: `sync_files_to_board.py` skips a board file whose bytes match (`filecmp.cmp`, `shallow=False`; size first, then chunks) and still uses `copyfile`. `--force` rewrites. `sync_lib_to_board.py` still skips on size plus mtime within 2 s. A hash was considered and not used. Tool map for a cold start: `concepts/tooling.md` § Where the tools live, with per-tool notes `tooling-circuitpythonsync.md`, `tooling-sync-files-to-board.md`, `tooling-sync-lib-to-board.md`. Stage 3: A and B still `on_pressed`; C and D are `on_released` with the same count-and-arrow action. The handler class is `ButtonCounter`. `time.sleep(5)` after the imports stays.

## 2026-11-23 — audit findings rechecked against `99f0697`

F1–F4 match the code. F5 stays unspecified. F6 stays the documented `2**28` ms limit, and `test_sleep_pollable_past_the_tick_horizon_waits_the_full_duration` stays `xfail(strict=True)`. No library change. The open device items are Stage 3 (then Stage 4) and what `deinit` does on UID `0740D10F1BE9`.

## 2026-11-23 — session opened on Stage 3, then Stage 4

Re-read the live `code_stage3.py`, `code_stage4.py`, `.vscode/cpfiles.txt`, and the `Token` / `_acquire` section of `lib/display/core.py`. `cpfiles.txt` still deploys `code_stage3.py` as `/code.py`. Stage 4 is still off the manifest (light J1, ring J2, motor M4). Open thread (d) in `CONTEXT.md` had still said `pause` and `show_string`; the file uses `hold(800)` and `scroll_string`. Corrected there.

Same day, before the Stage 3 review: a second font table. `polished_spaced_glyphs.py` copies `spaced_glyphs.py` except digit `7` (column x=4 was only the top pixel; length byte is now 4). `ink.py` still imports `spaced_glyphs`. `code_stage5.py` steps the polished table with onboard A/B and is a commented manifest line, not the active one. Host `tests/test_font_spacing.py`: 10 passed. License note: `../../concepts/fonts.md` § DAL pendolino3. Later the same day: the placeholder in `.vscode/cpfiles.txt` named `code_stage2.py`, which was already a commented line. The missing script was `code_stage4.py`. That line is now commented under Stage 3. The active deploy is still `code_stage3.py`.

## 2026-11-22 — paused before Stage 3

Alex will come back to review and test `code_stage3.py`, then `code_stage4.py`. Stage 2 parts A–C are done. `cpfiles.txt` active line is `code_stage3.py -> /code.py`. Stage 4 is not in that manifest.

## 2026-11-22 — Stage 2 part C confirmed on the current library

Alex, UID `0740D10F1BE9`, CircuitPython 10.3.0: `code_stage2.py` part C, cycle 5. Checks 24–26 all `[OK]`, and the display matches. The arrow stays after a `loop=True` scroll is cut. `repeat_until_cancelled` draws over that arrow and stops only on `cancel()`. Five bad calls leave a blue `scroll_string("BLUE")` running. Missing `duration_ms` prints `function missing required keyword argument '__dir__'`. Detail: `CONCLUSIONS.md` Stage 2 part C row.

## 2026-11-22 — Stage 2 part B confirmed on the current library

Alex, UID `0740D10F1BE9`, CircuitPython 10.3.0: `code_stage2.py` part B, cycle 11. Checks 18 and 22 `[OK]`; 19–21 looked right on the display. Check 23: plain `render_string("HELLO")` 378 ms, `ScreenText` 367 ms, both heap growth 22400 bytes. A plain `ScreenText` does not cache columns, so both calls allocate a reader. Part C not run. Detail: `CONCLUSIONS.md` Stage 2 part B row.

## 2026-11-22 — Stage 2 part A confirmed on the current library

Alex, UID `0740D10F1BE9`, CircuitPython 10.3.0: `code_stage2.py` part A, cycle 11, steps 1–17 all `[OK]`, and the visuals match. Draw cost on the full scrolls is about 2.4–2.5 ms/frame. Cuts landed inside the step 12 / 15 / 16 windows (1.21 s, 0.52 s, 2.63 s). `"STAGE2"` and `"42"` marquees were in that run. `"!!"` is not in this script. Parts B and C were not run. Detail: `CONCLUSIONS.md` Stage 2 part A row.

## 2026-11-22 — Stage 1 confirmed on the current library

Alex, UID `0740D10F1BE9`, CircuitPython 10.3.0: `code_stage1.py` works, including his `start_col` edits. The board `code.py` matches the editor. The only non-zero offset in that file is `render_number(42, start_col=-3)`. The other draws use `start_col=0`. Colorwheel hues 0 / 85 / 170 are in that run (red, green, blue at brightness 0.20).

## 2026-11-22 — project README status brought up to the current API

`README.md` status, host-test claim, vendored-version sentence, and the CircuitPythonSync folder index. Hardware, pin map, and the 10.3.0 deploy steps were already right. Detail is the file.

## 2026-11-22 — Stage 0 confirmed on the current library

Alex, UID `0740D10F1BE9`, CircuitPython 10.3.0: `code_stage0.py` works as expected (`render_filled`, `clear`, `set_pixel`, `render_icon`, `set_brightness`, `set_rotation`). Blue brightness sweep: 0.02 still very dim, 0.01 completely off (same floor as 2026-09-11). His note is the comment in `code_stage0.py` step 6. At the check after that message, the board `code.py` had `start_col=-2` on the unrotated heart and `start_col=2` after `set_rotation(90)`. The editor file had `start_col=0` and `start_col=1` and was not that copy.

## 2026-11-22 — wiped board, lib synced, code.py still the fresh Hello World

Alex erased the filesystem from the REPL (`storage.erase_filesystem()`). UID `0740D10F1BE9` came back on CircuitPython 10.3.0. He ran the tasks **Sync Lib to Board** then **Sync Files to Board**. Check against local `lib/`: all 28 shippable files are on the board and byte-identical. `display/README.md`, `__pycache__`, `.pyc`, and `.DS_Store` stayed off. macOS wrote 32 `._*` AppleDouble sidecars on the volume. The first files-task check found `code.py` still the fresh `print("Hello World!")` and `readme.txt` absent. Alex re-ran **Sync Files to Board** at 14:50. After that, `code.py` matches `code_stage0.py` (5039 bytes) and `readme.txt` matches (469 bytes). Vendored binaries match the board and identify themselves as `adafruit_ticks` 1.1.5 and `asyncio` 3.0.3. `requirements.txt` still says 1.1.7 and 3.1.1.

## 2026-11-22 — horizon xfail left in place

Alex, after the same-day "display audit closed" entry: the suite is in the state he wants. `test_sleep_pollable_past_the_tick_horizon_waits_the_full_duration` stays `xfail(strict=True)` and still expects a past-horizon duration to be waited out. That disagrees with "F6 is not a scheduled fix" on purpose. Do not retarget or drop the test unless he asks. Do not treat the xfail as a library work order. Host `sleep_ms` in `tests/test_display_core_host.py` adds the milliseconds to a fake clock and yields 0, so this test finishes immediately either way. The poll is `2**27` ms so a correct full wait would be a few yields. A poll of 47 ms on a duration near `2**28` ms is millions of those yields (CPU time, not a multi-hour wall wait), which is why the test uses the large poll.

## 2026-11-22 — display audit closed

Supersedes the same-day "F6 remains the bug" sentence below. F1 invalid. F2 applied (`show_*` cuts off, `scroll_*` moves). F3 removed (`centered(text)` is not on `scroll_string`). F4 applied (codec example is the 5×5 `HEART`, hex `060f1e0f06`). F5 stays unspecified, not a defect. F6 stays a maintainer comment: durations in about `[0, 2**28]` ms are waited out; the clock overflows at `2**29` ms. Not a scheduled code change. The one `xfail` still expects a past-horizon wait to finish; that is not a work order. Host pytest from `tests/`: **842 passed, 1 xfailed**. Commit `99f0697` on `display-verb-grid`. The tip later matched origin. Includes `lib/display/{core,text_layout,bitmap_codec}.py`, the three test files, and the CodingTutor await-note names. Not on the board. Remaining human item: `deinit` on the board (2026-11-18).

## 2026-11-22 — F5 declassified

Alex: non-integers on `set_pixel`, `get_pixel`, `set_rotation`, and `build_lut` are outside the specification, not a bug. Duration is type-checked because an accidental zero wait in a hot loop is the failure he cares about (integer `0` stays legal). He has no current reason for the `start_col` integer check; it stays in the code. F5 tests no longer `xfail`; they record today's `==` behaviour. F6 remains the bug. Host pytest from `tests/`: **842 passed, 1 xfailed**. `lib/` not edited. Detail: exp16 `ai-notes/2026-11-20_display-audit/findings.md` § Continuation. Same day, maintainer comments only in `lib/display/core.py`: the duration type check is there so a hot loop cannot spin on an accidental zero wait; `_sleep_pollable` notes that `ticks_diff` mis-reads a leftover of `2**28` ms or more (about 75 h). F6 not fixed.

## 2026-11-21 — audit tests committed; finding review still open

Alex committed the audit tests as `6abadca` ("pre bug-fix") on `display-verb-grid`. `lib/` unchanged. The tip matches `origin/display-verb-grid`. Still open for his review: F5 and F6 (bugs, strict xfail), F3 and F4 (docs). F2 stays the `ScreenText` sentence. F1 is invalid. C9 and the 2026-11-18 `deinit` on-device check are separate. Notes: exp16 `ai-notes/2026-11-20_display-audit/` (`findings.md` § Continuation is the cold-AI resume: test names, fix scope, and what is not a finding; `open-flags.md` is the short human list).

## 2026-11-20 — M3 committed: C7 remainder and C8

Commit `4c3d644` on `display-verb-grid` (parent `f9b9051`). Host pytest from `tests/`: **816 passed** in 1.87s (`CircuitPython_3.13_VsCode` `pytest -q -p no:cacheprovider`). Not pushed. Not copied to the board. `py_compile` of `code_stage2.py`, `code_stage3.py`, and `lib/display/core.py` succeeded.

C7: the `lib/display/core.py` module docstring states the verb-grid contract (`start_col`, `duration_ms` on `show_*`, `interval_ms` on `scroll_*`, `hold`, `was_completed`, `is_expired`). `show_string` holds and cuts off on the right. `scroll_string` moves. Two README sentences now match the code: `show_image` calls `_render_window` directly, and `render_icon` / `show_icon` use `_render_colmajor` for every `start_col`. G3 in `Notes/student-api-portability.md` is the verb grid. `Notes/exp14-divergence.md` § 2.4 records that. Exp14 was not re-read. The `ScreenText` sentence "has to scroll" is unchanged. CodingTutor name fix (Alex, 2026-11-21): `notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` S1 and T1 item 4 now say `hold` and `repeat_until_cancelled`. The await rule was already right. Not committed.

C8: `code_stage2.py` is the 25-step checklist in parts A/B/C (`_PARTS`). `code_stage3.py` idle scroll is `scroll_image(..., interval_ms=300, loop=True)` then `while token.is_expired: token = await hold(800)`. Step 4 is `scroll_string`. No `step` argument. `_IDLE = "repeat"` is the optional contrast and does not reach step 4.

C9, the device pass on UID `0740D10F1BE9`, is Alex's.

## 2026-11-20 — M3 handoff: C7 remainder and C8 granted

Plan `ai-notes/2026-10-17_display-api-uniformity/05_execution_plan_v1.1.md` § Current code is the source (wins over § 1 on `start_col` and `hold`). Execution granted for C7 (module docstring, G3, divergence note) and C8 (stage scripts). C9 is Alex's. Do not invent the `ScreenText` "has to scroll" sentence. Do not deploy `code_stage*.py`. Do not mix in `ai-notes/2026-11-20_display-audit/` (empty; that task does not edit the library). HEAD `f9b9051`, experiment code clean, branch 2 ahead of origin, not pushed. Host pytest 816 passed was recorded earlier the same day and not re-run for this handoff.

## 2026-11-20 — docstring pass closed: human review of the display library is done (memory-light)

Alex declared the human review of `lib/display/` finished; the AI logic audit runs in parallel (entry below). Done in this stretch (uncommitted, host pytest 816 passed):
- `scroll_image`: loop over `offset` with a reusable `range`, compare form (no `max`); `loop=True` caution rewritten for students with a background-task example (`asyncio.create_task`, stop with `display.clear()`); narrow content with `blank_edges=False` is one still frame, redrawn until takeover with `loop=True` (same sentence in `scroll_string`/`scroll_number`); `_scroll_text` docstring brought in line.
- `hold` docstring rewritten for students (example `render_number(7)` then `await display.hold(2000)`; token wording). `duration_ms=0` for `hold` not checked.
- Rule recorded: `universal/CODING_PRINCIPLES.md` rows *Split docstring audiences* (new) and *Runtime-validate numeric ...* (argument-first refinement).
- Open, not applied: four comment tweaks for `scroll_image` (offset-range comment, line 1466 over 160 chars, duplicate "still frame", `last_offset` comment); optional `deinit` wording; the `deinit` on-board check (see 2026-11-18 entry).

## 2026-11-20 — DISPLAY AUDIT done (library not edited)

Host pytest from `tests/`: **828 passed, 15 xfailed** (was 816 passed). The 15 xfailed are strict and name the finding. Notes (gitignored): exp16 `ai-notes/2026-11-20_display-audit/` (`findings.md` F1–F6, `open-flags.md`). `lib/` not edited. Git index not touched.

- **F5 bug:** `set_pixel` / `get_pixel` / `set_rotation` / `build_lut` do not use the strict integer check. `False` rotates as 0, `90.0` as 90, `set_pixel(True, 0)` lights column 1 and expires the token, a float coordinate expires the token then raises from the index.
- **F6 bug:** `_sleep_pollable` ends after one poll when the leftover time is at least half the 29-bit tick period. With the default poll of 47, `hold` / `show_*` of `duration_ms >= 2**28 + 47` return early, set `was_completed`, and a `show_*` wipes.
- **F1 doc, invalid:** the module-docstring claim was against the pre-M3 text. At `4c3d644` the module docstring matches the verb grid, and `set_pixel` cites `scroll_string`.
- **F2–F4 doc, open:** `ScreenText` still says text that does not fit has to scroll (left on purpose); `scroll_string` says `centered()` makes each frame the centered picture; the codec `>>>` example is 8×8 but calls the function with the 5×5 defaults (the same text with `width=8, height=8` is the printed hex).
- Checked and matching an independent placement: mono and multi-color `Image` windows, including width 0 and far offsets. `deinit` during `hold` or `scroll_image` expires the token and does not draw again (host). On-device `deinit` remains the 2026-11-18 check.

## 2026-11-20 — DISPLAY AUDIT (task definition; executed the same day, see the entry above)

**Task (Alex, 2026-11-20):** (1) full pass over the display logic (`lib/display/`) for bugs and uncovered edge cases, flagging only *significantly* incorrect
documentation; (2) exhaustive pass over all display tests to record every closable gap, without bloating business logic or growing the API; (3) write the
tests that close the gaps; (4) a very short overview of the remaining flags that need a human expert. Work notes and the todo list live in
`<Exp16>/ai-notes/2026-11-20_display-audit/` (`README.md` has the phases, rules and file roles; the cold AI keeps `log.md` current).
Library code is **not** edited in this task: bugs become findings, and a test that exposes one is `xfail(strict=True)` citing the finding id.

Carry-forward: the "argument-first refactor" (entry above) is executed on the host; its comment/docstring polish continues separately. Pending and not applied:
four comment suggestions for `scroll_image` (offset-range comment, line-length, duplicate "still frame", `last_offset` comment). Do not touch the `scroll_*`
docstrings or Alex's `Token` wording during the audit; record any problem there as a finding.

Status check later: `ls <Exp16>/ai-notes/2026-11-20_display-audit/` and read `log.md` (last line = resume point) and `open-flags.md` (exists once P4 is done).

## 2026-11-20 — Tier 2 completion call is on every return

`scroll_image` calls `_complete_unless_expired()` on the cut-short return as well as after one pass. The call leaves `was_completed` false when the token is already expired. `lib/display/README.md` § Cooperative multitasking & `Token` no longer says the call is only on a success return.

## 2026-11-20 — public method owns claim and completion

Recorded in `lib/display/README.md` § Cooperative multitasking & `Token`, and on `Display._token`. The public method that owns the operation acquires the token and calls `_complete_unless_expired()` on its success return. A composed helper (`_hold_then_blank`, `_scroll_text`, `_sleep_pollable`, private draw primitives) does neither: it may be one step of a larger operation. `render_filled` acquires because it is itself a public operation; `show_filled` keeps that token and completes it.

## 2026-11-20 — helpers do not mark a token completed

`_hold_then_blank` and `_scroll_text` no longer call `_complete_unless_expired`. The public method that owns the operation does, after the helper returns: the seven `show_*` methods, `scroll_string`, and `scroll_number`. `scroll_image` and `hold` already completed in the public method. A helper may be composed into a larger operation that has not reached its own end. Host pytest from `tests/`: **816 passed**.

## 2026-11-20 — `Token._finish` renamed `_complete_unless_expired`

The method still sets the completed bit only while the expired bit is clear. Call sites unchanged: `_hold_then_blank`, `scroll_image`, `_scroll_text`, `hold`. README cooperative-multitasking sentence uses the new name. Host pytest from `tests/`: **816 passed**.

## 2026-11-20 — acquire stays in the public method

`Display._ensure_non_negative_duration_and_acquire(method, param, duration)` checks the time, then acquires, and returns the new token. It replaces the separate `_ensure_non_negative_duration` + `_acquire` pair in `scroll_image`, `scroll_string`, `scroll_number`, and `pause`. `scroll_string` / `scroll_number` still build the reader first, then call that helper, then pass the token into `_scroll_text`. `_scroll_text` no longer acquires. If the token it is given is already expired, it `await`s `sleep_ms(0)` and returns without drawing. `show_filled` still checks, then `render_filled` acquires (one acquire, inside that public method). `repeat_until_cancelled` still only checks: it must not take over the display. Host pytest from `tests/`: **815 passed**. Not committed. Index not updated.

## 2026-11-20 — argument-first refactor executed (host only)

The object is read before the numeric check and before `_acquire` / `_ensure_integer_offset_and_acquire`. Host pytest from `tests/` with the CircuitPython 3.13 venv: **813 passed** (32 of them new). The 737 count is the 2026-11-18 baseline; later uncommitted tests were already in the tree. Not committed. Git index not updated (`lib/display/core.py` and `tests/test_display_core_host.py` stay MM). Public `scroll_*` docstrings and `lib/display/README.md` not reworded.

- `scroll_string` / `scroll_number`: `reader = _reader_for(text)` or `_reader_for(str(n))`, then the interval check, then `_scroll_text(reader, ...)`. The `isinstance(text, ScreenText)` block is gone.
- `_scroll_text`: parameter is `reader` (`_ColumnReader | _FixedColumnReader`). The inner `_reader_for` call is gone. Ring body unchanged except three comment typos ("frame, has" → "frame has"; "be be" → "be"; "run ," → "run,"). Private docstring says `reader`.
- Columns read first: `render_icon`, `render_arrow`, `show_icon`, `show_arrow`.
- Reader built first: `render_string`, `show_string`. `render_number` and `show_number` already did `s = str(n)` first; `_reader_for(s)` now also runs before the acquire.
- When the object and a number are both invalid, the object error wins (specified order). Token stays the same object and is not expired.
- Status: no `isinstance(text, ScreenText)` in `lib/display/core.py`. Both `_scroll_text(` callers pass a reader.

Tests added in `tests/test_display_core_host.py`: `test_wrong_object_does_not_take_over` (11: bare object or raising `__str__`, valid numbers, plus `scroll_image` with no `_width` — that method was not edited); `test_wrong_object_is_reported_before_a_bad_number` (14); `test_show_string_of_screen_text_matches_the_string`; `test_scroll_string_keeps_an_interior_zero_column` (columns `1, 0, 2`, both `blank_edges`); `test_number_methods_draw_str_of_negative_and_float` (`-3`, `1.5`). `test_time_must_be_an_integer` now includes `scroll_number` and checks the token, frame, and sleep log.

Left on purpose: `render_image`, `show_image`, `render_pattern`, `show_pattern` still acquire before they use the object. An object that has `_columns` but whose value fails inside `_render_colmajor` still fails after the swap. Ring-test ids still label `blank_edges=True` as `pan`. Token refactor, M3, and the board were not touched.

## 2026-11-20 — HANDOFF: "read the argument before takeover" refactor + test review (executed; spec below)

**Decided by Alex (2026-11-20). Executed the same day; see the entry above.** Goal: a wrong object argument must fail *before* the running animation is cancelled (`_acquire()` / `_ensure_integer_offset_and_acquire()` expire the previous token). Alex also wants the object-argument read placed **before** the numeric-validation call (`_ensure_non_negative_duration(...)`), e.g. `reader = _reader_for(text)` then `_ensure_non_negative_duration("scroll_string", ...)`.

Scope (all in `lib/display/core.py`, public API and business logic unchanged):
- `scroll_string` / `scroll_number`: drop the `isinstance(text, ScreenText)` block (`_reader_for` already does that dispatch); build `reader = _reader_for(...)` (for the number: `_reader_for(str(n))`) first, then pass the **reader** to `_scroll_text` (its parameter `source` becomes `reader`; the `reader = _reader_for(source)` line inside it goes away; `reader.reset()` at the top of each pass already supports reuse across loops).
- Free hoists, same idea: `render_icon`, `render_arrow`, `show_icon`, `show_arrow` (read `icon._columns` first), `render_string`, `show_string`, `show_number` (build the reader / `str(n)` first). `render_number` already hoists `s = str(n)`. `render_image`, `show_image`, `render_pattern`, `show_pattern` have no free hoist: leave as they are.
- Tests (`tests/test_display_core_host.py`): review and extend coverage of every affected method plus anything the review shows was never covered (even if unrelated to the refactor), without adding test-only hooks to the library. New test class: wrong-type argument raises and leaves `disp._token` unchanged and not expired (use an object whose `__str__` raises, or a bare object without `_columns`).
- Alex's constraints on this code base: comment budget 120-160 chars; ">="/"<=" in code and strings (the symbols only in comments and math docstrings); no `min`/`max` on hot paths; no assumed `HEIGHT`; student docstrings stay self-contained and jargon-free; destructive-ops hard gate; run host tests from `tests/` with the `CircuitPython_3.13_VsCode` venv (baseline 737 passed on 2026-11-18).
- Not part of this task: the `Token` refactor, M3 (C7/C8/C9), anything on the board.

Status check for a later session: `rg -n "isinstance\(text, ScreenText\)" lib/display/core.py` has no hit once `scroll_string` is done; `rg -n "_scroll_text\(" lib/display/core.py` shows callers passing a reader.

## 2026-11-19 — `_scroll_text2` draft reviewed, not correct, not wired

Alex's replacement for `_scroll_text` (`lib/display/core.py`, `_scroll_text2`, uncommitted). `scroll_string` / `scroll_number` still call `_scroll_text`. Host frame compare (WIDTH 5; empty, 2, 5, and 7 columns; both `blank_edges`; one pass and two loops): a version that writes `WIDTH` zeros after the reader ends matches `_scroll_text`. The saved function does not. `blank_edges=True` assigns `col` after the reader returned `None`, so `bytearray` raises `TypeError`. The old `_scroll_text` body is pasted below that and runs on an exhausted reader; with `blank_edges=False` the last frame becomes blank. Loop refill writes one slot. Content loop itself (through the last real column) matches. Token refactor still not started. **Superseded for the live file (2026-11-20 recheck):** that body is not the function on disk. The live `_scroll_text2` writes `0` in its own blank-out, wraps `read_head` before both renders, and matches `_scroll_text`. Do not patch a `TypeError` that is not in the file.

## 2026-11-20 — scroll-text ring-edge tests (host)

`_scroll_text` is Alex's hoisted-ring body (the `_scroll_text2` draft replaced the old one). Host tests in `tests/test_display_core_host.py`: `test_scroll_string_frames_at_ring_edges` and `test_scroll_string_loop_repeats_the_ring_edge_frames`. Widths `0 .. WIDTH+1`, `2*WIDTH-1`, `2*WIDTH`, `2*WIDTH+1`, 27. Both `blank_edges`. Oracle is `render_string` at the frame-law `start_col` values, on a `ScreenText` of exactly `n` distinct nonzero columns. Loop test: two passes, then `render_filled(RED)` on the next sleep; pass 2 equals pass 1 with no frame between them. A short pan (`n <= WIDTH`) does not exercise the refill (the ring is already the first frame). A pan of `2*WIDTH` does: `read_head` is 0 but the ring holds the second lap. A marquee with `n % WIDTH != 0` checks the blank-out started mid-ring and still left the ring clear. 44 passed.

## 2026-11-20 — `_scroll_text2` draft compared with `_scroll_text` (no library edit)

Alex's draft `Display._scroll_text2` (`lib/display/core.py`, beside `_scroll_text`) hoists `bytearray(WIDTH)` out of the pass loop and drops the per-column `trailing_blanks` test. A host transcription of both loops, using the current two-loop window, matched frame-for-frame for 0–14 columns, internal 0-columns, `blank_edges` true and false, one and two passes. `scroll_string` / `scroll_number` still call `_scroll_text`.

Recheck 2026-11-20, after Alex's edit: wrap is before both renders, and the prefill comment matches `if not blank_edges`. Same frame compare, now on that order: still a match, and every render has `read_head` in `0 .. WIDTH-1`. Alex then fixed the exhausted-reader comment and kept the `ring[0]` sentence as an illustration of the first shift. The content-path `if read_head == WIDTH` stays: it is the wrap, and it already runs before the render. `trailing_blanks > WIDTH` is the test that left that path. Alex asked to see the alternatives in chat (2026-11-20); not applied. Lap form: inner `while read_head < WIDTH - 1`, seam writes the last slot and sets `read_head = 0` before render; the compare moves into the loop test and the render/sleep/token block is duplicated. One-line form: `read_head = (read_head + 1) % WIDTH`, a division per column. An extra Python call was 9.4 µs (0.5% of one `show()`); the compare is less than that. Unmeasured directly.

`bytearray(WIDTH)` is one heap object. The hoist matters for `loop=True`: the old function allocates one per pass, and an asyncio wakeup does not collect (CP 10.3.0). `loop=False` allocates once in both.

## 2026-11-17 — docstring/README pass on `scroll_*` / `show_*`; PARKED, resume with scroll review (uncommitted)

**Resume here:** Alex re-reviews the `scroll_*` methods (`scroll_image` at `lib/display/core.py` ~line 1261 and following, then `scroll_string`, `scroll_number`, `_scroll_text`), because their behaviour changed since his last review. Earlier changes were already reviewed. The `Token` refactor (plan: `CONTEXT.md` § 2026-11-17 Display `Token` plan; not started) is ready to execute once that review is done. No library edit for `Token` until Alex says go. M3 still waits for his go.

Done this session (host pytest 722 passed, from `tests/`):
- Behaviour, code-verified and documented: a scroll ends on its last frame, which stays lit (blank for `blank_edges=True`); the token is not expired; clear via `if not token.is_expired: display.clear()`. Narrow content with `blank_edges=False` is one frame. `loop=True` returns only when another call takes over.
- `show_*` docstrings: "The picture stays up for the hold duration"; takeover returns early, leaving the display to the other caller; `duration_ms=0` draws, yields once, then wipes (if no takeover). README aligned; its example error ("heart stays up after the wait") fixed.
- `scroll_*` docstrings end with a pointer to the non-scrolling `render_*` / `show_*` (wide content is cut off).
- Combined check-and-acquire `_ensure_duration_and_start_col_and_acquire` used by the `show_*` methods; dead code and unreachable token checks removed; coverage gaps closed (`core.py` 99%).
- Terminology: "marquee" / "pan" are test-only (defined at the top of `tests/test_display_core_host.py`), not used in production code.
- Still open: `prioretize` typo in the `Image.__init__` comment; `bench_all.mpy` still on the board (deletion needs an explicit grant).

## 2026-11-18 — `start_col` is keyword-only, default 0 kept (uncommitted)

Alex asked to make `start_col` explicit; I first made it required and keyword-only, then analysed (bare `*` is only the keyword-only marker, not `*args`; keyword-only is common library practice, *required* is not, because omitting `start_col` is not a bug and every call would need `start_col=0`). Alex agreed with the recommendation: **final form** `render_*(…, color=WHITE, *, start_col=0)` and `show_*(…, color=WHITE, *, start_col=0, duration_ms)` for the 12 methods (`render_`/`show_` × pattern, icon, arrow, image, string, number). Positional `start_col` raises `TypeError`; omitting it means column 0 (the default was lost in the first attempt and restored). Docstrings: "defaults to 0. Always pass it by name, for example ``start_col=2``". Test `test_start_col_is_keyword_only_and_defaults_to_zero` (12 cases). Host pytest 734 passed. Test call sites and `code*.py` still carry the redundant `start_col=0` added mechanically; `code*.py` were already stale and C8 rewrites them. Lesson: a text-rewrap script over docstring paragraphs swallowed code where a docstring ended without a blank line; repaired by comparing the docstring-stripped AST against the staged copy.

## 2026-11-18 — on-board check queued: behaviour after `Display.deinit()`

The `deinit` docstring (`lib/display/core.py`) tells students "any drawing call on it raises an error". That claim is **unverified on the board** (the host mock may differ from CircuitPython's `neopixel.NeoPixel`). Alex: do it in the next on-device round. Check on the BPI-Bit-S2: (1) after `d.deinit()`, does `d.render_filled(RED)` / `d.show_icon(...)` raise (which exception) or silently do nothing; (2) do the LEDs go dark or keep their last colour at `deinit()`; (3) does a fresh `Display()` then work and re-claim the pin. Then fix the docstring to match (soften to "must not be used" if it does not raise) and add a host test if the host mock can reproduce it. Not done yet. Also pending from the same session: the `deinit` student wording (core.py ~1129-1131) is Alex's, with two open suggestions ("To use the LEDs again, create a new ``Display()``").

## 2026-11-16 late — display offset `x` renamed `start_col`; pattern-scan margins rewritten (uncommitted)

Alex's reason: `x` meant the content offset in `render_*` / `show_*` / `scroll_*` but a pixel coordinate in `set_pixel(x, y)` / `get_pixel(x, y)` and `geometry.xy_to_index`. Candidates weighed: `start_col` (chosen), `x_offset` (clashes with `Image._render_window(offset)`, which has the opposite sign), `left`, `shift`, `origin_x`, `dx`. Applied in `lib/display/core.py` (signatures, calls, docs, the `TypeError` text `display offset 'start_col' must be an integer`), `lib/display/README.md`, and `tests/test_display_core_host.py` (keyword `start_col=`; `_X_SWEEP` → `_START_COL_SWEEP`). Unchanged: coordinate `x`/`y` (`set_pixel`, `get_pixel`, `geometry.py`, `Image`/`Icon` loops, the `_render_window` derivation, `x_base`). Scan cursor names `col`/`row` in `_write_pattern_on_the_fly` still open (`cursor_x`/`cursor_y` proposed, not applied). Host pytest 543 passed. Also this session: margin blanking in `_write_pattern_on_the_fly` rewritten as two `range` loops sharing one boundary variable `b` (comments state the interval); `y` → `row`; `≥`/`≤` only in comments and math docstrings, never in code or error strings (a runtime message briefly got `≥` and broke 21 tests; restored to `>=`).

## 2026-11-16 — 1% hot-path rule

Alex: a trivial, low-risk hot-path saving of about 1% is still worth taking, because ten of them are about 10%. A tie is not. Copying a helper, or narrowing a correctness rule, is not. Applied to the bench verdicts in exp16 `ai-notes/2026-11-16_perf-benchmark/RESULTS.md`. Directive: `universal/CODING_PRINCIPLES.md`. The fast local forms in `lib/display/` already match the rule; no library edit.

## 2026-11-16 — on-board display bytecode benchmark

One run on UID `0740D10F1BE9`, CircuitPython 10.3.0. One new board file: `/Volumes/CIRCUITPY/bench_all.mpy` (left there). No other board write, no Ctrl-D, no edit to `lib/display/`. `show()` of 25 pixels at brightness 0.02: 1954 µs. The pattern scan beats the `Image` path by about one `show()`. Most other micro-opts are a few percent of that, or a tie. Platform-limited write-up: `concepts/circuitpython-runtime.md` § *On-device bytecode timings*. Repeat recipe and raw CSV: exp16 `ai-notes/2026-11-16_perf-benchmark/EXPERIMENT.md` and `RESULTS.md` (gitignored). M2 review and M3 are unchanged.

**Later, same day: bench numbers written into the code (Alex's go).** Comments only, no algorithm change, host pytest 543 passed. A maintainer note at the top of `lib/display/core.py` (after the module docstring; moved there later, since several comments in the file quote it; wording "benchmarked", Alex's preference over "measured") names the hardware and firmware (BPI-Bit-S2, CircuitPython 10.3.0, `.mpy`, 2026-11-16) and states that costs are quoted in µs and as a fraction of one `show()` (1954 µs). Cost notes now carry both: `_write_pattern_on_the_fly` (scan vs `Image`, per-cell callback, `x` support), `_render_colmajor` (clamp, three loops), `_draw_text` (`min`), `_write_column` (call cost); `bitmap_codec.py` "negligible" replaced by 1044 vs 621 µs. Alex first asked for costs relative to an icon or pattern frame, then changed it: relative to `show()` only (a fixed base cost). `RESULTS.md` § Yardstick (gitignored) and the concept section say so. Not annotated: the "addition avoids a per-column multiply" comments (Alex: not needed, under 1%).

## 2026-11-17 — native/viper is family knowledge, not an exp16 record

Alex: the native/viper findings are general CircuitPython knowledge. Canonical home is `concepts/circuitpython-runtime.md` § `@micropython.native` and `@micropython.viper`, indexed from `concepts/_INDEX.md` and `crossref/BY_TOPIC.md`. Exp16 `CONTEXT.md` and `CONCLUSIONS.md` keep a pointer and the local act (bytecode only). They are not the write-up.

Alex asked which "main". It is `adafruit/circuitpython` branch `main`. Host `mpy-cross` is built from that repo's `mpy-cross/` and shares `py/compile.c`. The two-target decorator is in tag 11.0.0-alpha.3 (2026-11-12) and absent from 10.3.2, 10.4.0-alpha.2, and 11.0.0-alpha.1. 10.4.0 was dropped; next stable is 11.0.0 with no date. Detail: `concepts/circuitpython-runtime.md` § native/viper, the `optional=True` paragraph.

## 2026-11-17 — one source cannot feed both boards; cold-start pointer

Alex confirmed the intended use: one library source, `mpy-cross` on the Mac, two deploys (BPI-Bit-S2 and RP2350). With the 10.3.x compiler that is bytecode only. A decorated source cannot produce the bytecode file. The write-up is the family section, not this log.

## 2026-11-17 — RP2350 can load a native `.mpy`; 10.3.0 `mpy-cross` will not ignore the decorator

Follow-up to the 2026-11-15 entry. 10.3.1 `ports/raspberrypi/mpconfigport.mk` sets `CIRCUITPY_LOAD_NATIVE ?= 1` for every RP2040 and RP2350 board. That loads a precompiled `.mpy` only. The on-board compiler stays off, and 10.3.1 has no `optional=True`, so a `.py` with `@micropython.native` / `.viper` is still a syntax error on the RP2350. RP2350 firmware flags are `-march=armv8-m.main+fp+dsp -mcpu=cortex-m33 -mfloat-abi=softfp`; the `mpy-cross` name that matches is `-march=armv7emsp`. RP2040 is `-march=armv6m`. One native file cannot be shared with the BPI-Bit-S2. This Mac's 10.3.0 `mpy-cross` errors with `invalid arch` if the decorator is present and no `-march` is given. Detail: `concepts/circuitpython-runtime.md` § native/viper. Not run on an RP2350.

## 2026-11-15 — `@micropython.native` / `.viper` cannot be used on stock 10.3.0

Alex asked whether exp16's library, compiled with `mpy-cross` on the M3, can use those decorators. No. Durable write-up: `concepts/circuitpython-runtime.md` § `@micropython.native` and `@micropython.viper`. This Mac's `mpy-cross-macos-10.3.0-arm64` emits `-march=xtensawin` (header byte 2 `0x2b`); `-march=host` fails (no Apple ARM64 emitter). Stock 10.3.0 `bpi_bit_s2` has `CIRCUITPY_ENABLE_MPY_NATIVE` at 0 (Thumb-only flag anyway) and no `CIRCUITPY_LOAD_NATIVE`, so a `.py` decorator is `SyntaxError: invalid micropython decorator` and a native `.mpy` is `ValueError: native code in .mpy unsupported`. One decorated function marks the whole module. `optional=True` is absent in 10.3.0 and 10.3.1. 10.3.1's release notes enable the loader for RP2xxx only. `main` on 2026-11-15 defaults the Espressif loader on; not this board. On-device import not run. Act: bytecode `mpy-cross` only. M2 review and the `Token` plan are unchanged.

## 2026-11-15 — Display `Token` three-state proposal (no code)

Alex asked for a review sketch of a three-state `Token` in Exp16 `lib/display/core.py`, and said not to implement until an explicit go-ahead. Proposal is in the chat of that date. Recommendation, not accepted: one int `_state` (`RUNNING=0`, then either `CANCELLED=1` or `REPLACED=1`, plus `FINISHED=2`); student success property `is_finished`. Alex wants the word "cancel" kept for a later display call and for `task.cancel()`, distinguished by the object (the display operation vs the task). `task.cancel()` raises and returns no token; a later display call returns the token. Name still open (`is_cancelled` with that one-line frame, or `is_replaced` / `is_cut_short`). Earlier sketch said `is_replaced` only. Hot path reads `_state` directly; `_acquire` moves only `RUNNING` → the stopped state; the success return calls `_finish()`. `is_expired` today stays live after a successful return, so a later display call flips it. Students receive a display token only when the `await` returns, so they see `RUNNING` on a display token only if a future call returns early. Alex asked (same day) for the same behavior on `lib/planetx/motor.py`. Shared contract, still not built: `start` returns while `RUNNING` and becomes cancelled when a later command claims the motor (same shape as `scroll_*(loop=True)`, except the token is handed back immediately). `turn` / `go_to` / `go_zero` call `_finish()` when the wait ends on its own, including the time limit; a later command does not flip that. `stop` / `set_zero` / `encoder_zero` stay `None` and only cancel a running token. The 2026-09-28 note ("a third token state is not; `start` must stay current") is this shape, not a ban: `start` stays `RUNNING` until a later command. Alex (same day, later): keep separate classes. Same concept and flow, same property names, device-specific docstrings. Display `Token` is the one under design now; motor `Token` follows later and is not edited yet. No shared module. Written up in exp16 `ai-notes/design/token-equivalence.md` (gitignored, may be absent) and committed `Notes/student-api-portability.md` G8. Execution plan, not started: `ai-notes/design/token-and-hold-plan.md`. Assumed public properties (not methods), locked 2026-11-16: `was_completed` and `was_cancelled`. Same plan renames `pause` to `hold`. M2 review (`2fe5e68..1416661`) is still open; this sketch does not edit `core.py` or `motor.py`.

## 2026-11-12 — `display-verb-grid` history rewritten; commit IDs changed

Alex granted a rewrite of the eight commits from the 2026-10-31 buttons refactor to the park commit (persona memory wording only; code, messages, authors and dates unchanged) and a force-push. Old to new: `707ff08`→`61ff450`, `5bd90fb`→`0cdab8b`, `16e18ce`→`b65735e`, `0310620`→`14af8fa`, `ce3ce41`→`a1d0fc7`, `520566e`→`2fe5e68`, `39990a3`→`1416661`; branch head `bd12354`. Review range `2fe5e68..1416661` has the same code diff as the old one. IDs were updated in this persona's memory and in exp16 `ai-notes/2026-10-17_display-api-uniformity/` (`INDEX.md`, `PROGRESS.md`, `05_execution_plan_v1.1.md`, `06_m2_handoff_refinements.md`). An old ID found anywhere else maps through this list.

## 2026-11-14 — M2 review started; `render_pattern` `x` paragraph

Alex is editing `lib/display/core.py` `render_pattern` in the IDE. Chat suggested a replacement for the `x` paragraph (shift example `x=2`, cutoff at column `WIDTH` and further right) and did not apply it. He also quoted the rejected `x` in `_check_x`: `got '{value}'` (so a string reads `got 'b'`). The docstring example and `test_x_must_be_an_int_and_does_not_take_over` were aligned to that; that test is 24 passed. Alex's `render_pattern` `x` paragraph (landing cutoff, `x=2` example, float/bool `TypeError`) was copied onto the other `x` parameters: `render_icon` / `render_arrow` / `render_string` / `render_image` / `render_number` and `show_pattern` / `show_icon` / `show_arrow` / `show_image` / `show_string` / `show_number`. `render_number` / `show_number` say "number's first column" (was "first digit"). `Image` and `scroll_image` got only the cutoff sentence. Scroll methods that take no `x` were left. `Display._ensure_integer_offset_and_acquire(method, offset)` inlines the `x` int check and the `_acquire` token swap, so each `render_pattern` / `render_icon` / `render_arrow` / `render_string` / `render_image` site is one call. The two token assignments are repeated in both methods. `show_*` still call `_check_x` and then `render_*`, which checks again, because calling the new method there would take the display twice. `render_number` no longer calls `_check_x`; `render_string` checks `x`, and a bad `x` is reported as `render_string`. `show_number` still checks `x` itself because it also holds. The `render_number` opening ("crops") is still the open sentence. Alex: records were still sending Exp16 display work at Exp14 `lib/display/core.py` (CONTEXT called it the style/algorithm source of truth; the "retain reviewed algorithms" note gave that absolute path as the style example). Corrected: Exp16 `lib/display/` is the file under edit; Exp14 is the 2026-09 fork origin only. A bare `lib/display/core.py` is ambiguous in the multi-root workspace. Alex flagged that `render_pattern` uses two parsers: `x == 0` is `_write_pattern_on_the_fly` (skip space/tab/CR only); any other `x` is `Image` / `_iter_pattern_rows` (all Unicode whitespace deleted). Recorded in `CONCLUSIONS.md`. The two docstring sentences in § Open Questions and the M3 go-ahead are still open. Re-read the live paragraph before the next wording pass.

## 2026-11-12 — parked; Alex reviews M2 next

Alex is leaving this for a few days. He said commit `2fe5e68` (`2fe5e68775306b1c4b0edc91ce0c3d7dd6aecb4d`, "pre-kick off Milestone M2") is largely reviewed by him. Everything after it is not. That range is one commit: `1416661` ("Display M2: place content with x, hold text, and scroll as its own verb"), parent `2fe5e68`, branch `display-verb-grid`. `64cfb9a` is the same display change and is on no branch. Host pytest 387 passed from `tests/` (recorded 2026-11-08; not re-run this session). Not on the board. Experiment `lib/` and `tests/` are clean at `1416661`.

A later session starts by asking him to review `git diff 2fe5e68..1416661` for `lib/display/core.py`, `lib/display/text_layout.py`, `tests/test_display_core_host.py`, and `tests/test_public_names.py`, then the two docstring sentences in § Open Questions. M3 does not start until he accepts the review and says to go. Same instructions: `CONTEXT.md` § Resumption point (2026-11-12).

## 2026-11-08 — M2 (C4–C6) committed, host-only

`1416661` on `display-verb-grid` (2026-11-12; replaces `64cfb9a`, same parent `2fe5e68`, display code unchanged — that older hash is on no branch). Host pytest **387 passed** from `tests/` (baseline at `2fe5e68` was 319). Not on the board.

- C4: `_check_x` (`TypeError`, names the method and `x`, rejects `bool`). `x` on `render_*` / `show_*` except filled. `x == 0` keeps the fused pattern scan and `_render_colmajor` for icon/arrow; any other `x` uses `_render_window(disp, -x)`. `render_image` added. `_draw_text` covered through `render_string` for `x` from `-(WIDTH+1)` to `WIDTH+2`, `str` and `ScreenText`, oracle = column drain.
- C5: `show_string` / `show_number` are a static hold then blank (`duration_ms` by name). `scroll_string` / `scroll_number` are the marquee (old ring) or the pan (prefill `WIDTH`, stop when the reader ends). `show_number` no longer delegates, so a negative duration names `show_number`. Stale "call show_string to scroll" lines now name `scroll_string` / `scroll_number`. `_wider_than` deleted (no caller). `_sleep_until_cancelled` deleted (no caller).
- C6: `scroll_image` walks the frame-law `x` values; negative `interval_ms` raises before takeover. `Image._scroll_image` and `step` removed.
- Left for Alex, and he confirmed on 2026-11-12 that it is worth his guidance: the two docstring sentences in § Open Questions (2026-11-12). Do not invent them. Module docstring and README are C7. Stage scripts are C8.
- Mutation check: new tests failed under one planted bug each, including a rewritten pause test after the first version stayed green when `pause` returned the current token. Restored from `/tmp`. Detail: exp16 `ai-notes/2026-10-17_display-api-uniformity/PROGRESS.md`.

## 2026-11-08 02:20 — phase transition: M2 starts in a fresh chat

M1 is done and committed; baseline for M2 is `2fe5e68` on `display-verb-grid` (tree clean, host pytest 319 passed, not on the board). Resume from exp16 `ai-notes/2026-10-17_display-api-uniformity/06_m2_handoff_refinements.md`, then `05_execution_plan_v1.1.md` (C4–C6). Alex asked for a cold-AI handoff prompt (skill `handoff-exec-prompt`); it was emitted in the re-entry chat, not stored in a file. `CONTEXT.md` § Resumption point carries the same state. Open for Alex: `render_number` / `render_pattern` docstring wording; naming `show_*`/`scroll_*` in the `ScreenText` docstring after C5.

## 2026-11-08 — M2 handoff: own recommendations merged into `06_m2_handoff_refinements.md`

Alex started Milestone M2 (C4–C6) in a separate executor session and asked for additions to the handoff file another session had already written. Drafted my own list first, then added only what was missing, as § 3 points 11–13 (describe behaviour not usage; model wording for the text methods; no speed claims without a board measurement), a new § 4d (reader contract, `_FixedColumnReader` no-copy, `_render_ring_window` `read_head` in `0..WIDTH-1`, `_draw_text` clamp, duplicated loops cost bytes not cycles, `render_arrow` kept in sync with `render_icon`), the `_draw_text` case list and mutation-check rule in § 5, and two § 6 rows (name `show_*`/`scroll_*` in the `ScreenText` docstring after C5; `.py` vs `.mpy` import timing in C9). Path: `ai-notes/2026-10-17_display-api-uniformity/06_m2_handoff_refinements.md` (gitignored). No code touched. Also this session: `ScreenText` docstring rewritten for students (committed text matches Alex's own final wording), `column_count_wider_than` docstring corrected (it uses the cached width when present and iterates only otherwise).

## 2026-10-31 — button refactor committed

The staged button API (one handler per press and per release, one scanner and `_run` per switch, overflow warned on the first queued event then `clear()` after the drain, cancel deinits) plus the persona notes for it are committed on `display-verb-grid`. Host `pytest -q` from the exp16 root: **283 passed**. On-device `unverified` (UID `0740D10F1BE9`). The 2026-10-20 entries below were written before that commit.

## 2026-10-20 — `run()` docstrings

`OnboardButtons.run` (`lib/buttons.py`) now matches `PlanetXButtonSensor.run`: `await buttons.run()` or `gather`, handlers only fire while it runs, call once, A/B independent, a handler error is printed and the buttons keep running, pins released when the task ends, and the object cannot run again. The old `display_loop()` example name is gone. `Button.run` and `PlanetXButtonSensor.run` also gained the handler-error sentence and "call once". Host `pytest -q`: **283 passed**. Not committed.

## 2026-10-20 — Nezha connector naming

Alex changed `lib/planetx/button.py` line 3 to "GPIO interface ports (J1 to J4)". The vendor diagram backs that wording; see `concepts/nezha.md` § Vendor names for the Nezha Pro connectors. WebFetch of `wiki.elecfreaks.com` fails TLS ("unable to verify the first certificate"), while `curl` works. The connector labels are only in `nezha-v2-interface-diagram.png`, which is a CMYK JPEG: convert it with `sips` to view it. With Alex's go-ahead, "jack" is replaced in `lib/` and `README.md`: J1–J4 are "GPIO interface port(s)" (or just "port" after the first mention), the I2C ones "IIC interface ports". Files: `lib/buttons.py`, `lib/planetx/{__init__,button,crash,neopixel,ports}.py`, `README.md`. Test names and test docstrings still say "jack". Host `pytest -q`: **283 passed**. Not committed.

## 2026-10-20 — `planetx/button.py` student docs

`lib/planetx/button.py`: module docstring has a complete `asyncio.run(main())` example (C press, D release, named functions). It restates the handler basics (normal vs `async def`, queue order, keep it short / `create_task`, `await` lets the other button run) and has a short A/B + C/D `gather` example, while noting that it works the same as `buttons`. `PlanetXButtonSensor` class, new `__init__` docstring (`port=` first; `c_pin`/`d_pin` are board pin objects; `ValueError` cases), `deinit`, `button_c`/`button_d`, `run` reworded for teenage learners, mirroring `OnboardButtons`. Host `pytest -q`: **283 passed**. Not committed.

## 2026-10-20 — a button is used once

Alex: buttons are throw-away objects; once cancelled they are done. `_Switch.run`'s `finally` calls `self._deinit()`, so however `run()` ends (cancelled task, deinit, unexpected error) the pin is released and the state is final (2). The "already running" and "deinitialized" checks stay before the `try`, so a refused second `run()` does not deinit the running one. Docstrings: `_Switch.run`, `OnboardButtons.run`, `PlanetXButtonSensor.run` (`lib/planetx/button.py`) say the pins are released when the task ends. New host test `test_cancelled_run_releases_the_pin_and_cannot_start_again`. Host `pytest -q`: **283 passed**. On-device `unverified`. Not committed.

## 2026-10-20 — overflow warning at first sight, `clear()` after the drain

Agreed with Alex. `Button.run` reads `overflowed` after each `get()` that returns an event, before the handler, and prints the warning once (local `warned`). The old order printed only after the drain, which re-runs the stalling handler for up to ~64 queued events (minutes late if each run takes seconds). After the drain, `clear()`, then `print` only if not yet warned, then fall through to `sleep_ms`. The extra `get()` before `clear()` and the held `event` + `continue` are gone: they only trimmed the one-event gap by microseconds. New host test `test_overflow_warns_before_queued_events_and_keeps_them` (fails on the old order). Host `pytest -q` from the exp16 root: **282 passed** (`python3 -m pytest` fails there: `code.py` shadows the stdlib `code` that `pdb` imports). Mechanism: `concepts/circuitpython-runtime.md` § Keypad scan vs `EventQueue.clear`. On-device `unverified`. Not committed.

## 2026-10-20 — `mpy-cross` and long comments

`#` comments and docstrings do not land in a CircuitPython 10.3.0 `.mpy`. Used string literals do. Exp16 `lib/**/*.py` is 163963 source bytes, 24496 compiled bytes (`-O0`, short `-s`). Mechanism: `concepts/circuitpython-runtime.md` § `#` comments and docstrings are absent from CircuitPython `.mpy` files. No sources compiled into `lib/`.

## 2026-10-20 — README "Port mapping" section

Alex found `PlanetXButtonSensor.__init__`'s P-number note (`lib/planetx/button.py`) too condensed for a human reader. Added a "Port mapping" subsection to `README.md` (after the Hardware table): embeds the existing `Notes/bpi_bit_v2_goldfinger.jpg` figure plus a small table (J1–J4, IIC → P-number → `board.IOn`), restating what `lib/planetx/ports.py` already hard-codes. `button.py`'s docstring now points there instead of just at `planetx.ports`. Not committed.

## 2026-10-18 — untrimmed `glyphs.py` removed

The live font is `FONT` in `ink.py` over `spaced_glyphs.py`. `glyphs.py` (`glyph_columns`, full 5-wide cells) had no display caller. Removed it, `tests/test_font.py` (its only tests; space-as-five-blanks and unknown-as-blank contradict the trimmed font), and the package export. `verify_dal_font_conversion.py` now diffs a fresh pack against the committed `spaced_glyphs.py`. Host pytest **240 passed**.

## 2026-10-18 — `glyph_ink` and `glyph_width` removed

The module functions only called `FONT.glyph` and `FONT.width`. Callers are the font tests and `tests/test_text_layout.py`, now using `FONT` directly. `font_makecode_5` exports `FONT` and `glyph_columns`. Host pytest **245 passed**.

## 2026-10-18 — `ch` is a string of length 1

`Font.glyph` and `Makecode5Font.glyph` say Python has no separate type for one character, so `ch` is a string of length 1, such as `"A"`. `Font.width` points at that same string.

`Font.glyph` and `Font.width` both raise `NotImplementedError`. A concrete font supplies both. `Makecode5Font.width` still reads the length byte. Stand-in fonts in `tests/test_text_layout.py` implement `width` from their stored bytes.

## 2026-10-18 — negative column limit raises

`column_count_wider_than` raises `ValueError` when `limit < 0`, before the empty-string check. `limit` of 0 stays valid: an empty string is not wider than 0. Host test: `test_column_count_wider_than_rejects_a_negative_limit`.

## 2026-10-17 — `ch` means character

Feeder `__init__` comment introduces `ch` as short for character: a `str` of one letter, digit, or similar. The shipped font reads the first character of that string.

## 2026-10-17 — feeder class docstring is for students

`SpacedGlyphColumnFeeder` class docstring leads with the character/glyph distinction in Alex's words, then what `next_column`, the blank column between characters, and the two count methods do. The one-glyph-at-a-time memory bound is a comment above the class.

## 2026-10-17 — character, glyph, ink

Alex's definitions: a character is the abstract unit; a glyph is its drawing. That matches this font, which has no shaping (one string index, one drawing). Supersedes the same-day note that treated the string unit as the glyph. Applied. In the feeder, comments say character for the string unit. `GlyphFont` is `Font`, `ink` is `glyph`, so the call is `font.glyph(ch)`; the local is stored in `_cols`. Spacer stays a spacer. `glyph_columns` stays the untrimmed 5-wide cell. `glyph_ink` wraps `FONT.glyph`. Generated `spaced_glyphs.py` was left as generated. `_TOFU_INK` kept its name.

## 2026-10-19 — centered-text write-up

Agreed design, not implemented, written for a cold session: exp16 `ai-notes/2026-10-19_centered-text-frame/NOTES.md` (intro `INDEX.md` there). Return `(feeder, ink_origin, number_columns)` with `number_columns = min(w, WIDTH)`. Icons and the scroll ring stay.

## 2026-10-12 — centered text without a column buffer: recommendation, not applied

Keep `_render_colmajor` for icons (whole window, one `show`). Text gets a column writer with no `show`, and `_center_window` returns `(feeder, ink_origin, number_columns)` after positioning the feeder. `number_columns = min(w, WIDTH)`; an exclusive `ink_end` is that origin plus the count and buys nothing. `skip_next_columns` skips glyphs that lie wholly in the left crop via `width`, and falls back to `next_column` for the glyph the window cuts. Payoff is cropped `render_string`. Fit `show_string` already holds an unconsumed feeder; reusing it saves the second feeder. Scroll stays on the ring.

## 2026-10-12 — feeder `reset` for a repeating scroll

`show_string` builds one `SpacedGlyphColumnFeeder` and, when `loop=True`, scrolls it again. `reset` puts `_next_char_idx`, the current glyph, and `_pending_spacer` back to the start. Called at the top of each scroll pass. The message named only `reset`.

## 2026-10-12 — fit-path blank does not call `clear_screen`

`show_string`'s fit path ends with `_pixels.fill(OFF)` and `show()`. `clear_screen` would `_acquire` and expire the token this call is about to return. The LUT covers every pixel, so the picture matches a frame of zero columns, without allocating one. `render_string("")` still uses `fill(OFF)` and `show()` after `_acquire`. `show_string("")` stays on `_center_window`: Alex, 2026-10-12, empty is an edge case and the column buffer is acceptable there. The scroll ring stays; it is filled with real columns. `Icon.create` / `Image.create` buffers stay; they hold the picture.

## 2026-10-12 — font object: recommendation, not applied

Applied. `GlyphFont.ink` / `GlyphFont.width` in `lib/display/font_makecode_5/ink.py`. Default `width` is `len(ink(ch))`. `Makecode5Font.width` reads the length byte and does not copy the glyph. `FONT` is the singleton. `SpacedGlyphColumnFeeder(text, font=FONT)` uses that font for `next_column`, `column_count`, and `column_count_wider_than`. `lookup=` is gone. `_length_index` stays private. No font parameter on `show_string` / `render_string`. Module `glyph_ink` / `glyph_width` delegate to `FONT`. Host pytest **242 passed**.

## 2026-10-12 — string width takes no test parameter

Public docstrings for the two count methods state the column count, the spacer, and that the cursor does not move. The length-byte read and "shipped font / `lookup` is not consulted" sit in a maintainer comment above `column_count`. Applied, then moved back onto the feeder the same night. `SpacedGlyphColumnFeeder.column_count` and `.column_count_wider_than(limit)` read `self._text` and call `glyph_width`. No `width_of=` and no `is glyph_ink` branch. They do not call `lookup` and do not move the cursor. A stand-in font's width is still `len` of a `next_column` drain. Call sites: `_center_window` (one feeder measures, then draws), the `show_string` fit check, `code_stage2.py` `_scroll_sleep_s`. Host pytest **242 passed**. Supersedes the 2026-10-11 note that the count copied ink.

## 2026-10-20 — `const()` vs a plain int name

`_STATE_DEINIT = const(2)` compiles to the same bytecode as writing `2`. `_STATE_DEINIT = 2` stays a `LOAD_GLOBAL` per compare. On `Button.run` that lookup is once per 10 ms wake, noise next to the sleep. Not timed on the board. Concept: `concepts/circuitpython-runtime.md` § `const()`.

## 2026-10-19 — empty handler stays `None`

Alex asked why `_pressed` / `_released` are not a no-op. A release often has no handler. `if handler is None: return` skips the call. A no-op would run `handler()`, then `hasattr` on `None`, on every such event. Left as `None`.

## 2026-10-19 — buttons refactor steps 2–7 done (not committed)

Single handler slot per event. One scanner, queue, and pump per `Button`. `OnboardButtons` / `PlanetXButtonSensor` are pair containers (`run` = `gather`); test seam `_from_buttons`. `PlanetXCrashSensor(Button)`. `clear*` / `PushButtonBase` / lanes gone. Host `"$VENV/bin/pytest" -q`: **278 passed** (was 240 before this rewrite; the count includes the other workstream's display tree). On-device `unverified`. Step 8 (`code_stage3.py` on UID `0740D10F1BE9`) is Alex's. No commit: staged display work must stay out. Files listed in the execution chat's proposed path-limited commit.

## 2026-10-19 — buttons refactor step 1 done (not committed)

A4 only. `lib/buttons.py` pump waits `asyncio.sleep_ms(_POLL_MS)` with `_POLL_MS = 10`, bound once outside the loop. Docstring no longer says `asyncio.sleep(0)` or `_POLL_INTERVAL_S`. Opt-in `sleep_ms_shim` in `tests/conftest.py` (not autouse). Requested by `tests/test_buttons.py` and by `test_crash_press_fires` in `tests/test_planetx_drivers.py` (that test also starts the pump). `"$VENV/bin/pytest" -q`: **240 passed**. Not committed (staged display work must stay out). On-device still `unverified`. Steps 2–7 followed the same day (entry above). Same day, later: the module docstring is written for a student. It says to pass the function name without parentheses. A handler is a normal function or an ``async def`` that uses ``await``. The return-a-coroutine cases are a comment on ``Button._deliver``, not in the student text.

## 2026-10-19 — buttons refactor handed to an execution chat (plan v3 ready, not started)

Phase transition: planning done, execution next in a separate chat. Plan: exp16 `ai-notes/2026-10-10_buttons-refactor-plan/PLAN.md` (v3; § 12 = execution conditions). Baseline 240 passed (`"$VENV/bin/pytest" -q`). Working tree carries Alex's **staged** display/font/pytest.ini work on `alex/planetX-extension` (HEAD `d8e5c8a`): the executing AI must not commit, stage or touch those files; it proposes path-limited commits for Alex. Step 1 = `sleep_ms` alone; step 8 (board) is Alex's. No button code changed yet.

## 2026-10-19 — host pytest fixed: `testpaths = tests`

Alex approved options 1 and 2 (README edits skipped). `"$VENV/bin/pytest" tests -q` from the experiment root: **240 passed** (0.24 s). Added `testpaths = tests` to `pytest.ini` (uncommitted); bare `"$VENV/bin/pytest" -q` from the root: **240 passed** too, so the vendor `ai-notes/**/hardware_test.py` is no longer collected. No install. Baseline for the buttons refactor is now 240 (was 237 on 2026-10-10; includes the working tree's display edits). Cursor test panel not checked. Closes the entry below. Buttons refactor not started.

## 2026-10-17 — host pytest: venv healthy; root collection aborts on a vendor file

Steps 1–2 of exp16 `ai-notes/2026-10-17_pytest-env/DIAGNOSIS.md`, from the experiment root. Venv `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode`: Python **3.13.11**, pytest **9.1.1**, pytest-asyncio **1.4.0** (enough for `asyncio_default_fixture_loop_scope`). No install. `"$VENV/bin/pytest" -q` exit **2**: pytest collected gitignored `ai-notes/Elecfreaks-Repos/MicroPython-Samples/11.app/hardware_test.py` (`import neopixel` → `ModuleNotFoundError`) and ran no project tests. Not an environment fault. `pytest.ini` has no `testpaths`. Last full pass remains **237** (2026-10-10, `pytest tests`). Uncommitted display edits were not touched. Buttons refactor not started. Waiting on Alex before `"$VENV/bin/pytest" tests -q` and before README edits. Lesson: `concepts/tooling.md` § Host pytest invocation. Closes the "venv unverified" sentence in the entry below.

## 2026-10-17 — host pytest "not found": wrong interpreter, venv unverified

In the buttons-planning chat the AI ran `python -m pytest` (`python: command not found`) and `python3 -m pytest` (Homebrew 3.14: `No module named pytest`). Read-only inspection: the documented venv `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode` exists with `bin/pytest`, `_pytest` and `pytest_asyncio`; base Miniconda 3.13.11 present. Most likely cause: wrong interpreter (and `README.md` shows only `<path-to-venv>`). The venv was unverified in that chat. Closed the same day by the entry above: the venv runs; a root `pytest -q` still does not run the suite. Rule for later chats: venv `bin/pytest tests`, never bare `python3`, never pytest with no path from the experiment root. Diagnosis + steps: exp16 `ai-notes/2026-10-17_pytest-env/DIAGNOSIS.md` (gitignored). Buttons refactor (plan v3) stays not started until Alex gives an explicit go-ahead.

## 2026-10-10 — buttons refactor: analysis and draft plan (no code changed)

Agreed with Alex (plan v2, `PLAN.md` § 2): single-slot `on_pressed` / `on_released` (replace; `None` clears); handler awaited inline by the pump if awaitable (no library-made tasks; docs: quick, or `create_task`); **one `keypad.Keys` scanner + pump per switch** (pairs are containers of two `Button`s; reverses the earlier "keep one scanner per module" lean — a blocking handler must not block the other button); `buttons.py` pump to `sleep_ms` (missed when display and motor moved on 2026-10-02). Also agreed (plan v3, 2026-10-17): drop all `clear*`, delete `PushButtonBase`, `Button.run()` double-run guard, deinit on partial pair construction, no library cap, optional overflow warning; **no `_ButtonPair` base** (shared `_make_buttons` helper + two parallel pair classes); `PlanetXCrashSensor` becomes a `Button` subclass; pair test hook = private `_from_buttons(Button, Button)`; later extension `value_when_pressed`/`pull` kwargs (PIR is active-high, crash is not). Chat corrections: current lanes preserve routing order but **not** cross-switch execution order (A1, A2, B1 → B1 before A2 when A1 awaits); `_dispatch` is not dead, tests call it. No cross-button order guarantee in the target (stated in the plan). Plan: exp16 `ai-notes/2026-10-10_buttons-refactor-plan/PLAN.md` (gitignored). Nothing changed in code; nothing run on the board (`unverified`).

## 2026-09-29 — typos in the `buttons.py` module docstring

Space after "contrast,", "asynchronous function", stray period before the colon on the `create_task` sentence, and double backticks on `asyncio.create_task`.

## 2026-09-29 — gather paragraph leads with the two-module case

`lib/buttons.py`: the A/B vs C/D names now follow a lead sentence — both the onboard buttons and an external module delivering presses at once, each with its own `run()`.

## 2026-09-29 — gather example is onboard A/B and PlanetX C/D

`lib/buttons.py` module docstring: `buttons_ab` is `OnboardButtons` (A/B on the board); `buttons_cd` is `PlanetXButtonSensor` (external module, C/D). Gather is `buttons_ab.run()` and `buttons_cd.run()`.

## 2026-09-29 — handlers may be registered after `run()` starts

`on_pressed` appends to the list `_handle` reads per event. `gather` in `code_stage3.py` and `create_task(run())` do not snapshot it. Docstring line "Register handlers, then run" is sequence-of-the-example, not a lock. Detail: `CONCLUSIONS.md`.

## 2026-09-29 — button module GPIO paragraph states what is

`lib/buttons.py` module docstring: pins are constructor arguments; handlers are written against the button object; events are delivered by `run()`. Dropped "never referenced", "not a hunt", and "there is no `update()`".

## 2026-09-29 — button module example is two named handlers

`lib/buttons.py` opening sample: `show_press` (prints) and `announce_and_wait` (`async def`, prints then `await asyncio.sleep(1)`), both registered on A. Prose below and `on_pressed` / `on_released` name those functions. Lambda and ``counter.on_press`` removed from that explanation. `lib/planetx/button.py` and `lib/planetx/crash.py` still open with a lambda.

## 2026-09-29 — leave rotation's 25 tuples where they are

Recommendation: keep `set_rotation` reading `pixels[i]` into `_frame`. Do not pack on the render path, and do not keep a parallel frame. The 25 tuples are the rare call's cost. Packing only inside `set_rotation` would drop the retained tuples and would still allocate them.

## 2026-09-29 — packed RGB ints are not a render speedup

Outside rotation, `pixels[i] = color` already passes one shared tuple and allocates nothing. An int only changes the C color parse (three shifts instead of three tuple slots), 25 times per frame, next to the Python loop and `show()`.

## 2026-09-29 — packed ints on the hot path, tuples only on a pixel read

Alex: do not tax render to spare `set_rotation`. A packed RGB int is a small int; `pixels[i] = n` allocates nothing. Pack once at a loop edge. `pixels[i]` still returns a new tuple, so those 25 allocations stay on rotation. No parallel frame buffer.

## 2026-09-29 — list index store vs the tuple `set_rotation` actually stores

CircuitPython 10.3.0 `mp_obj_list_store` is a pointer write: in-range `lst[i] = v` does not grow the list. `PixelBuf.get_pixel` returns `mp_obj_new_tuple`, so `set_rotation`'s `snap[i] = pixels[...]` allocates 25 new 3-tuples per call. The NeoPixel buffer holds bytes. Detail: `concepts/circuitpython-runtime.md` § Preallocate and § `neopixel.NeoPixel` allocation.

## 2026-09-29 — `set_rotation`'s frame list is heap either way

Hypothetical: `[OFF] * NUM_PIXELS` inside `set_rotation` would still be a GC-heap list (25 pointer slots). The local name is one frame reference. `self._frame` in `__init__` reuses that block. Detail: `concepts/circuitpython-runtime.md` § Preallocate.

## 2026-09-29 — zero-hold pause wording in `_sleep_pollable`

`lib/display/core.py` `_sleep_pollable` docstring, the fit-on-screen comment in `show_string`, and `lib/display/README.md` holds paragraph: a `total_ms` of 0 or less pauses once via `asyncio.sleep_ms(0)` so other ready coroutines can run, then returns. Replaced "scheduler lap" / "due task".

## 2026-09-26 — typos in `lib/display/core.py`

Spelling only: `benefical` → `beneficial`, `compltes` → `completes`, `ouside` → `outside`, `tailing newline` → `trailing` (both pattern-parser comments), and "is alias of" → "is an alias of". `show_image` / `scroll_image` docstrings still say ``img`` after the parameter rename to `image`.

## 2026-09-25 — `render_icon` / `show_icon` gained `offset` before `color`

`offset` is the source column passed to `_render_colmajor`, which indexes `data[offset + x]` for `x` in `0..WIDTH-1` with no clip. Catalog icons are `WIDTH` bytes, so only `0` is in range; a wider mono image can start later. Callers that passed a color as the second positional (`code.py`, `code_stage0.py`, `code_stage1.py`, `code_stage2.py` `show_icon`) now pass `color=`. `render_arrow` / `show_arrow` stay at source column 0. README signatures updated.

## 2026-09-25 — `scroll_image` tail frame renders the overshot `pos`

The post-loop `if pos != max_start + step` matches case (ii) (exit `pos` is `max_start + step - (max_start % step)`). It renders that `pos`, not `max_start`. For `1 <= step <= WIDTH` the last column does appear, with `step - (max_start % step)` blank columns on the right. For `step > WIDTH` the extra frame can start at `offset >= width` (all OFF) and the tail can stay unseen. No cancel check before that render, so a cancel during the preceding sleep still paints it. Flush end would be `_render_window(max_start)`.

## 2026-09-25 — `scroll_image` end bound

`while pos <= max(width - WIDTH, 0)` with `pos += step` is the right end for `step=1`: the last start is `width - WIDTH`, so the last column is in that window. Stage 2's frame count `(max_start // step) + 1` matches, including one `interval_ms` hold after the last paint. When `step` does not divide `width - WIDTH`, starts stay on multiples of `step` and the rightmost columns never enter a window. No host test calls `scroll_image`.

## 2026-09-25 — no test for `from_pattern` empty string

`Image.from_pattern` line `max(..., default=WIDTH)` is the zero-kept-rows path (`""` and whitespace-only). No test calls `from_pattern`. Host suite must not import `display.core` (`tests/test_no_board_core.py`). `glyph_columns("")` / `glyph_ink("")` are the font, not this line.

## 2026-09-25 — deinit acquire cancels the old `Display`'s coroutines

Correction to the re-init note below. `Display.show_*` checks `self._is_cancelled` on the instance that started them. `deinit`'s `self._acquire()` bumps that same `_seq`, and the check sits before the next render after each `await` (`show_string` at the `sleep` resume). A later `Display()` is a different object; the old coroutines do not need its `_seq`. A missed check that then touches `self._pixels is None` raising is acceptable. `Image.scroll_image` looks up the global name `display` on each check. Rebinding that name during its `await asyncio.sleep` points the check at the new object. `_is_cancelled` is `_seq != token`, so the old scroll resumes iff the new object's `_seq` equals the old token (exactly N `_acquire` calls, not ≥ N). Both coroutines then share one generation. `show_image` does not render again after its sleep. `Display.show_*` stays on `self` and is immune. The "first wake sees `_seq == 0`" claim is invalidated.

## 2026-09-25 — `_pixels` as a `Display` field vs re-init

Chat only (code unchanged). Re-init does not require an instance field: `NeoPixel.deinit()` releases the pin, and a later `NeoPixel(...)` can claim it again, if every render reads the current buffer at entry (they already alias `_pixels` per call). A field's cost is one attribute load per frame once cached into a local, plus a guard so a second `Display()` does not double-claim the pin. Multi-display (Image holding its own buffer, `__slots__` growth) is a larger change than same-instance `init()` after `deinit()`. README § Singleton design bundles those two. A new `NeoPixel` starts at `BRIGHTNESS` 0.20.

## 2026-09-25 — `@staticmethod` on `Display.set_brightness` / `set_rotation`

Explained in chat (code unchanged). `Display`'s only instance field is `_seq`. Those two methods write module globals (`_pixels.brightness`, in-place `_LUT`) and skip `_acquire()`, so they do not cancel a Tier 2 animation. The decorator is that fact, not a hot-path optimization — `show()` dominates, and direct `display.method()` calls do not allocate a bound method on CircuitPython's `LOAD_METHOD` path. `get_pixel` also ignores `self` and is left as a normal method. Same pattern in Exp14 `lib/display/core.py`.

## 2026-09-21 — Icons catalog: generate the class body

Follow-up on the completion research the same day. Preferred fix, not coded: a host generator writes the namespace classes into `core.py`, replacing `type()` + `setattr`. Checker and board then share one class. A `TYPE_CHECKING`-only twin is the fallback if generation is rejected; generating that twin is not. AST test; do not import `core.py` on the host. **Identifiers after 2026-09-25:** `class Emojis` / `EMOJI_NAMES` / `Icon(EMOJIS[i*WIDTH:(i+1)*WIDTH])` and `Arrows` (the 2026-09-25 entry below). Detail: `ai-persona/ai-notes/circuitpython-syntax-completion/04-experimental-guidelines.md` § Recommended shape.

## 2026-09-21 — Cursor syntax completion (research only; library unchanged)

Student member-completion is Cursor Pyright, not Tab and not Pylance. Exp16 `Icons` / `Arrows` are `type()` + `setattr` (`core.py`), so `HEART` is not a static member (40 icons, 8 arrows). `Display` methods and `button_a` are class-body and should list once `lib/` is on `cursorpyright.analysis.extraPaths` — it is not, in the open workspace. Editor stubs are **10.1.3**; board is **10.3.0**. Popup not looked at. Checks: `concepts/tooling.md` *Cursor syntax completion*; protocol in `ai-persona/ai-notes/circuitpython-syntax-completion/04-experimental-guidelines.md` (may vanish). Do not edit the workspace unless asked.

## 2026-09-20 chats reviewed 2026-09-21

Left without a closing note: [PlanetX ports + button call shape](1523f597-a613-4af8-95a8-110ab722fd63). Its result is the Button API row above (student docs on `ports.py` / `button.py` / `buttons.py`; `ButtonPair` dropped; handlers are `button_a` / `button_c`, not `on_a_pressed`).

Already reflected before this pass: [font cutover](c84a0971-ed6a-4eac-8b20-5f7cc17cfa72), [text_layout template](16d2d15b-bc9b-41da-842e-c1798c9377a8), [week-break resumption](fb52651f-626f-4197-bc94-ea557131643d). [Vendor-repo chat](f35cd208-fda8-46d5-b1d7-379393e4660f) closed 2026-09-14 (vendor block below); its last turn only explained the filename `planetx-vs-lib.md`. [Button-split chat](908cb757-dd37-4617-93da-f030849dea74) is the 2026-09-13…14 arc below; [shorter parallel](939c0867-beb0-40bf-a906-64c962757171) added no later result. Skill-catalog chat is `projects/ai-tooling/SESSION_LOG.md` (2026-09-20), not Exp16.

## Completed work — compacted 2026-09-21

Procedural session notes for finished items are collapsed to start, end, result, and the challenges that still matter. Full prose before this compaction is git-recoverable at `4a337f4`. Sessions 1–9 were already thinned 2026-09-15 (block below).

### On-device stages 0–3 (started 2026-09-11, confirmed 2026-09-13)

- **Start:** local `lib/` ready; board wiped of this project's code; K1 (bundle `asyncio` through this display API) and the async button pump unproven on hardware. K2 (PlanetX C/D via raw `keypad`) already held.
- **End:** Alex confirmed Stages 0, 1, 2 (10 steps), and 3 on UID `0740D10F1BE9`. Frozen siblings `code_stage0.py` … `code_stage2.py`. Per-stage scripts stay; `.vscode/cpfiles.txt` switches which one deploys. No unified all-stages script.
- **Result:** LUT origin top-left; Tier-1 sync path; Tier-2 `show_*` + cancellation; `Buttons.run()` concurrent with an animation, including onboard A/B. Findings in `CONCLUSIONS.md`.
- **Challenges:** a one-shot `code.py` had already fallen through to the REPL before serial capture started — scripts loop. Brightness floor measured 0.01 off / 0.02 lit (`BRIGHTNESS` default stays 0.20). `YELLOW` looks warm-orange and `ORANGE` looks red (still open). `asyncio.sleep(0)` in the button pump busy-spins when it is the only ready task — poll is 10 ms (`concepts/circuitpython-runtime.md`). `__slots__` is inert on CircuitPython. Host pytest must be run from `tests/` (`code.py` shadows stdlib `code`).

### Font spacing (started 2026-09-11, host cutover 2026-09-20)

- **Start:** `"STAGE2"` and `"42"` merged on the matrix. Every glyph was a fixed 5 columns; only some glyphs had a blank right column. Lancaster DAL inserts one spacer column; this port did not.
- **End:** Phases 1–3 (2026-09-13) built a parallel path from pinned DAL commit `b60953b…` (475/475 match to `_COLUMN_MAJOR`). Phase 4 (2026-09-20) switched live `show_string` to `SpacedGlyphColumnFeeder` and removed `_GlyphColumnFeeder`. Generator template: `scripts/templates/spaced_glyphs.py.in`.
- **Result:** always one spacer between characters; unknown glyphs draw tofu (stripped `icons.SMALL_SQUARE`, `0e 0a 0e`); space is 3 authored blank columns; `glyph_ink` returns `bytes` only. `☐` is not in ASCII 32–126. Interior `"A B"` stays a 5-column gap.
- **Challenges:** the converged design (`ai-notes/design/font-inter-glyph-spacing.md` §14: conditional spacer, `needs_spacer`, space width 4) was **not** what shipped. Alex replaced it on 2026-09-20 with tofu + an always-on spacer + space width 3. An interned `_INK` tuple built to avoid a slice was rejected (GC-managed; see `MONITORING.md`). `code_stage2.py` step 11 still times a scroll as if each glyph were `WIDTH` columns.

### Button library (started 2026-09-13, call shape closed 2026-09-20)

- **Start:** one `Buttons` class, handlers `on_a_pressed` … `on_d_pressed`, PlanetX assumed present.
- **End:** `PushButtonBase` holds handlers and has no `run()`. `Button` is one pin. `OnboardButtons` and `PlanetXButtonSensor` each own their two switches (`button_a`/`button_b`, `button_c`/`button_d`). `ButtonPair` was removed on 2026-09-20 — duplicated pair code, fewer types. PlanetX construction is `port=J3` or `c_pin`+`d_pin`. Student wording for ports: Nezha2 sockets, micro:bit edge-connector P-numbers, BananaPi "goldfinger" for this board's connector. J1–J4 are not on the BPI-Bit-S2 itself.
- **Result:** host tests cover the property API. `code_stage3.py` registers `ab.button_a.on_pressed` / `px.button_c.on_pressed`.
- **Challenges:** `keypad.Keys` must be kept alive by the owner; `EventQueue` does not (`concepts/circuitpython-runtime.md`). A no-arg `Button()` used to look constructed and fail only at `run()` — it now raises. The on-device K3 confirm predates this call shape.

### Deploy tooling (2026-09-12 … 2026-09-13) — done

- **Start:** extension "Copy Libs" copies `lib/` unfiltered; "Copy Files" only works for workspace folder 0.
- **End:** `scripts/sync_lib_to_board.py` + `scripts/sync_files_to_board.py`, Cursor tasks pinned to `python.defaultInterpreterPath`. Active workspace file is `~/Development/Cursor Workspaces/circuitpython.code-workspace`.
- **Result:** bracketed repro exonerated the toolchain after a lib-wipe (`CONCLUSIONS.md`; cause of the wipe still unproven).
- **Challenge:** a trailing `# comment` on a `cpfiles.txt` mapping became part of the board filename. Comments sit on their own line. `concepts/tooling.md`.

### Vendor sources (2026-09-14) — notes, not a port

- **Start:** ElecFreaks and BananaPi repos might carry display/button/motor logic onto this board.
- **End:** local `source.txt`-pinned trees under `ai-notes/Elecfreaks-Repos/`; schematic is BPI-STEAM `BPI-BIT-Lite-V0.2.pdf`. Durable facts in `concepts/led-driving.md`, `concepts/fonts.md`, `concepts/nezha.md`, `CONCLUSIONS.md`.
- **Result:** 5×5 strip **index** matches the original bpi:bit; GPIO does not. BananaPi `CharData` is not DAL `pendolino3`. PlanetX light is analog J1/J2 only. Do not import those trees.
- **Challenge:** the notes folder is named Elecfreaks but one tree is BPI-STEAM. Compare pinned SHA to GitHub before treating a local tree as current (`WORKING_STYLE.md`).

## Pre-execution planning + early setup — Sessions 1–9 (2026-09-03 … 2026-09-07) — thinned 2026-09-15

> **Compacted to an index.** These pre-PoC planning / handoff / early-setup sessions' durable outcomes all live in `CONTEXT.md` (§ Scope & goal / Constraints / Resumption point), `CONCLUSIONS.md`, and the `concepts/*` files; only the superseded blow-by-blow narrative was removed. Full original prose is recoverable from git history (before the 2026-09-15 lifecycle-iter4 commit).

- **Session 9 (2026-09-07) — persona-less emulation research** persisted to `ai-notes/`: no stock-CP emulator discharges on-device K1/K2; host-pytest stays the oracle. Payload `ai-notes/design/rp2350-emulation-macos.md` + `ai-notes/digests/local-mcu-emulation.md` (different chips, same answer shape). Durable: `CONCLUSIONS.md` Unverified (emulation rows). Commit `aaf38ea` / PR #2.
- **Session 8 (2026-09-04) — README interface JPEG:** added `Notes/bpi_bit_v2_interface_en.jpg` (CC BY-SA, unmodified) + `.license` sidecar; README caption uses `<sub>` fine print. Durable: `CONCLUSIONS.md` CC BY-SA row.
- **Session 7 (2026-09-04) — MakeCode icon corrections:** `GHOST` → `0x1E,0x0D,0x1F,0x0D,0x1E`, `LEFT_TRIANGLE` → `0x1F,0x12,0x14,0x18,0x10` (`TRIANGLE` left as Exp09; not in the attachments). Comment↔byte + MakeCode fixtures, 149 pytest green; grep-confirmed no absolute host paths in `lib/`/`tests`. Durable: `CONCLUSIONS.md` (Exp09 GHOST/TRIANGLE_LEFT ≠ MakeCode).
- **Session 6 (2026-09-04) — overnight P1–P6 executed, host-green (146 pytest):** `WIDTH=HEIGHT=5`; BPI-Bit-S2 LUT `py+20-px*5`; Exp09 icons → 5 column bytes; DAL `pendolino3` MIT vendored (table storage, Exp14 PCF algorithm untouched); `PIXEL_PIN=board.NEOPIXEL`, `BRIGHTNESS=0.20`; `lib/buttons.py` fake-EventQueue C/D; mpy-cross 10.3.0 → mpy v6.3. Durable: `CONTEXT.md` (P6 host-green) + `CONCLUSIONS.md`.
- **Sessions 5b–5i (2026-09-04) — plan-lock + setup increments:** font-license bar = *no copyleft combined into `lib/`* (case-by-case; DAL `pendolino3` MIT chosen; pitchfork-5x5 GPLv3 a candidate pending a written combination case); goldfinger JPEG CC BY-SA collection-item OK (sidecar); C/D-pin dispute recorded (Exp09 `IO13`/`IO14` vs official GPIO36/37) — *no silent winner*; host venv = CPython 3.13 Miniconda (Blinka `keypad` ≠ K1 evidence); mpy-cross = Adafruit CP binary, **not** the PyPI MicroPython wheel; overnight P1–P6 kickoff authorized on `alex/display-mvp_5x5`. Durable: `CONCLUSIONS.md` (K1/K2, font/pin rows), `concepts/circuitpython-runtime.md` (asyncio split, mpy-cross), `CODING_PRINCIPLES.md` (cross-runtime lift), `WORKING_STYLE.md` § Domain-Specific.
- **Session 5 (2026-09-04) — digests + plan_v1.0:** `ai-notes/digests/` (4 files) + Exp14 `lib/display/` copied in; plan-refinement converged → `ai-notes/plan/plan_v1.0.md` (+ `risk-register.md`); hard stop, PoC not started.
- **Sessions 1–4 (2026-09-03/04) — kickoff / alignment / handoff:** goal = CircuitPython stack on BPI-Bit-S2 for LightTower; first milestone = async 5×5 display (from Exp14) + async buttons, PoC with library-upgrade path; template + library source = **Exp14**, 5×5 LUT/orientation/pictograms from **Exp09**; **async** (not sync) buttons via `keypad` → dispatch → asyncio pump; hardware scope locked (square WS2812 N≤8; only 5×5/8×8; charlieplex out); 8×8 switch-back also touches font + arrows; portability target = student *operations*, not a pin-free student file; standing §4 park = `ai-notes/_parked/`; destructive-ops banners installed (Session 1 "not named" flag invalidated by Session 2). Durable: `CONTEXT.md` (§ Scope & goal / Constraints), central `SESSION_LOG.md` 2026-09-04.

## 2026-10-11 — `column_count` does not advance the feeder

`SpacedGlyphColumnFeeder.column_count` adds each glyph's ink length once, plus one spacer before every glyph after the first. It does not move the cursor, so `_center_window` measures and draws with one feeder. No cached width. `glyph_ink` still slices ink bytes during the count, because the feeder's lookup returns those bytes. Host tests: `tests/test_text_layout.py`. `test_center_window_covers_empty_through_long` pins empty, `"!"` (1 column), `"A"` (4), `"7"` (5), `"0!"` (6), `"Hallo"` (23), and `"HELLO"` (24). The module cancellation bullet for `show_string` leads with scrolling; a string short enough to fit is the convenience case.

## 2026-09-28 — PlanetX light, ring, motor, crash

Host-only. `lib/planetx/`: `PlanetXLightSensor.lux` (one sample, MakeCode integer curve), `PlanetXNeoPixel` / `PlanetXRainbowRing` (second jack wire, 8 pixels, brightness 0.20), `PlanetXSmartMotor` on `M1`–`M4` (bookmarked `angle`/`go_to`, `set_zero(45)` moves the origin to the pose that reads 45°, `stop` returns None and expires the in-flight token), `PlanetXCrashSensor` forwards to `buttons.Button` on `pins[1]`. `lib/display/` and `lib/buttons.py` unchanged. `code_stage4.py` is not in `cpfiles.txt`. Notes: `ai-notes/planetx-drivers/`. Concepts: `sensors.md` (new), `led-driving.md` ring wire, `nezha.md` driver line. Pytest `tests`: **193 passed**.

## 2026-09-25 — Cancellation semantics re-opened (design only, no code changed)

- Alex reviewed the 2026-09-25 cancellation-fix recommendation (`ai-notes/code-review-2026-09-21/02-cancellation-and-validation.md`) and asked to revisit before implementing, with two specific questions: why does `interval_ms` exist on Tier 2 holds at all, and why would early-return polling need shorter-than-`interval_ms` checks.
- **Resolution, worked through in `ai-notes/design/tier2-cancellation-semantics.md`:** Tier 2 methods split into "hold" (single render then wait — no pixel-correctness need to poll) and "animate" (repeated render — polling is load-bearing, already correct). `interval_ms` on holds is pixel-identical to Tier 1 + a bare `await asyncio.sleep(...)` today (Tier 1 already calls `_acquire()`); its value is API convenience + MakeCode parity, not cancellation. The actual gap is that nothing returns status, so chained Tier 2 calls can't cancel together regardless of polling speed.
- **Self-correction:** the earlier same-day polling recommendation, applied alone, would make the Stage 3 arrow-wipe finding worse (a chained hold would hand off to the next draw sooner, with no way for that next draw to know to skip itself). That section is now marked superseded, pointing to the new design note.
- **Also corrected:** the Stage 3 arrow's visible window was overstated as "one scheduler turn" in `ai-notes/code-review-2026-09-21/04-buttons-and-stage-scripts.md`; `asyncio.sleep` doesn't watch the cancellation token, so the real window is up to one animation frame period (~300 ms in that script). Fixed in that file.
- **Decisions pending (Q1–Q5, not yet answered):** Tier 2 returns bool; Tier 1 returns token; poll-based early return on holds (only after the bool convention lands); fix `code_stage3.py`'s `_display_loop` to use it; naming for a public cancellation-check accessor. No code changed. README gets a brief note only once these are settled (Alex's explicit instruction — ephemeral notes only for now).
- LightTower extras (servo, light sensor) — out of first milestone. Next hardware: analog light on J1/J2, then Nezha V2 motor (`concepts/nezha.md`; no driver).
- **Color constants** in `lib/display/_constants.py`: `YELLOW` has an orange tinge; `ORANGE` renders as red. Iterative visual pass, not blocking.
- `show_number` formatting (`decimals` / `scientific`; reject `bool`) — decided 2026-09-12, not implemented. `ai-notes/design/show-number-numeric-types.md`. Separate from the live function: 2026-09-27 22:01, the public docstring documents a number only, and a str or a bool is unspecified (implementation note above `str(n)`).
- Pitchfork-5x5 into `lib/` — not used (DAL MIT taken). Written GPLv3 combination case only if that path is chosen later.
- ~~Flash to CircuitPython 10.3.0; P7 `.vscode/`; P8 on-device; K2 cable; unified end-to-end script; PlanetX vendor inventory.~~ **Done** 2026-09-11…14. See the completed-work blocks and `CONCLUSIONS.md`.

## 2026-09-21 — Code review (lib/ + stage scripts; no code changes)

- **Task:** exhaustive bug / edge / performance pass over Exp16 `lib/` and stage scripts. No code changes.
- **Notes** (gitignored, may vanish): experiment `ai-notes/code-review-2026-09-21/NOTES.md`.
- **Highest finding** (cold session can act without the notes): `lib/display/core.py` `_render_ring_window` calls `pixels.show()` inside the column loop (read at line 279 on tree `4a337f4`). Scroll steps latch the strip `WIDTH` times and tear left-to-right. Fit-on-screen text uses `_render_colmajor` and is unaffected.
- **Other claims worth not losing:** ragged `create_image` (max row length, short rows pad); `scroll_image` skips the final window when `step` does not land on `max_start`; `pause` is not token-cancellable; `set_pixel` out of range and `show_string("")` cancel then draw nothing; async button handlers are dropped; Stage 2 step 11's `ROTATE` estimate is 7.2 s vs feeder 7.6 s and still passes the 0.5 s slack; Stage 3 arrow is wiped if the press hits `scroll_image`.
- **How to check:** `git rev-parse HEAD` versus `4a337f4`; re-read line 279 before editing.

## 2026-09-25 — Dedent `_render_ring_window` `show()`

- **Change:** `lib/display/core.py` `_render_ring_window`: `pixels.show()` moved from inside the column loop to after it, same shape as `_render_colmajor`. Alex asked to un-indent that line.
- **Effect:** one scroll step latches the 25-LED strip once, after all five columns are in the RAM buffer. Pre-fix behavior and the 4 ms estimate stay in `CONCLUSIONS.md` § 2026-09-21 and in experiment `ai-notes/code-review-2026-09-21/01-display-hot-path.md`.
- **Not done:** on-device look at `show_string("STAGE2")`. Other 2026-09-21 findings are unchanged.

## 2026-09-26 — Out-of-range `set_pixel` and empty `show_string` no longer cancel

- **Change:** `lib/display/core.py`. `set_pixel` returns before `_acquire()` when `(x, y)` is outside the matrix. `show_string` does `str(text)` and, if that is empty, returns `self._token` before `_acquire()`.
- **Effect:** neither call expires a running scroll's token, so the scroll keeps painting. Empty `show_string` does not clear. `show_pattern("")` still blanks, because the pattern writer fills a full OFF frame.
- **Holds already polled** (not part of this edit): `pause`, `show_pattern` / `show_icon` / `show_arrow` / `show_image`, and `show_string`'s centered hold go through `_sleep_pollable` / `_sleep_until_cancelled` (~50 ms chunks). Scroll frames still use one `asyncio.sleep(interval)` per column, checked on both sides.
- **Re-read later 2026-09-25** (question: is the per-column flush addressed?): yes in source. Line 279 `pixels.show()` is at function-body indent, after `for x`. `show_string` calls `_render_ring_window` once per step (line 935) and then sleeps. `interval_ms=0` still sleeps 0 once per column; each step is one latch of a finished frame.

## 2026-09-26 — Out-of-range `set_pixel` and empty `show_string` cancel again

- **Change:** Alex rejected the no-cancel edit above. Both calls `_acquire()` first, then write nothing when the coordinate is off the matrix or `str(text)` is empty. The previous frame stays on the LEDs. The running animation's token expires.
- **Why:** consistency — a mutating call cancels even when it does not push new pixels. `show_pattern("")` still blanks, because the pattern writer fills OFF.

## 2026-09-26 — `set_pixel` and empty `show_string` each follow one path

- **`set_pixel`:** already acquired first. On-matrix: change that pixel of the current frame and flush. Off-matrix: no write; the most recent frame stays. Tier 2 has stopped in both cases. Docstring and module policy now say that.
- **`show_string("")`:** the early return after `_acquire()` is gone. Zero columns take the fit-on-screen path, so the matrix is replaced by a blank frame and held like any other short string (`interval_ms * WIDTH`, or until cancel when `loop=True`).

## 2026-09-27 — `_scroll_sleep_s` includes the fit-on-screen hold

- `code_stage2.py`: when the feeder yields `c <= WIDTH` columns, the wait is `interval_ms * WIDTH` (centered hold, `loop=False`). Wider text stays `(1 + c + WIDTH) * interval_ms`. Step 11 still passes `"ROTATE"`, which is wider than the screen.

## 2026-09-26 — `render_pattern` docstring for a student

- Draw straight onto the LEDs for a picture shown once; `Image.create` keeps one to show again. RGB tuple lights every `#`, `.` is off, `#.#` is on, off, on. Short row fills with off on the right; rows past the screen are left out. Dict example `color["G"] = (0, 255, 0)`. Space, tab, and carriage return are skipped; any other character is a pixel, off when it is not `#` and it still takes a column.

## 2026-09-26 — `Icon.create` opening for a student

- `#` is a lit pixel, `.` is off, so `#.#` is on, off, on. The Icon stores no color; pass it to `render_icon` or `show_icon`. Rest of that docstring left as it was.

## 2026-09-26 — `Image.create` dictionary sentence in Alex's words

- His draft: characters such as `G` or `c` in the pattern, RGB tuple set in the `color` dict, example `color_dict["g"]`. Wording applied: those characters stand for colors; `color["G"] = (0, 255, 0)` makes `G` green. Case of the example key matches `G`.

## 2026-09-26 — completed Alex's `Image.create` color stubs

- His draft: RGB tuple draws the image in that color with `#` lit; dictionary branch was `then ...` / `for example ...`. Completed: each character is drawn in its own RGB tuple; example `{"R": (255, 0, 0), "B": (0, 0, 255)}` draws `R` red and `B` blue. Typos in that passage: `is is` → `is`, `dicttionary` → `dictionary`.

## 2026-09-26 — `Image.create` color lines keep the name RGB tuple

- Alex: "RGB tuple" stays because it is specific; explain it. Lines now: an RGB tuple `(red, green, blue)` is one color and lights every `#`; a dict `{character: RGB tuple}` gives each character its own color.

## 2026-09-26 — `Image.create` color and reuse lines for a student

- Replaced the `color:` / "reusable" lines: one `(red, green, blue)` lights every `#`; a `{character: color}` dict gives each character its own color; keep the Image and pass it to `show_image` or `scroll_image` again. Lines below left as they were.

## 2026-09-26 — `Image.create` whitespace sentence for a student

- Replaced "a string that `render_pattern` treats as a cell can be a gap here" with: spaces and other invisible characters are skipped, so `#` marks close up; `render_pattern` skips only space, tab, and carriage return, and anything else stays a pixel, off when it is not `#`. Surrounding lines left as Alex had them.

## 2026-09-26 — pattern and `show_number` docs applied

- `Image` class, `Image.create`, and `height`: dropped the `.height != HEIGHT` check. Pad is the contract. `Image.create` / `Icon.create`: every whitespace character is ignored; `Image.create` notes a `render_pattern` cell can be a gap here. `render_pattern`: space, tab, and CR are gaps; other characters are cells. `show_pattern`: same rules as `render_pattern`. `show_number`: a 2026-09-26 pass treated `True` and `False` as words to name in the public docstring. Superseded 2026-09-27 22:01: the public docstring documents a number only; a str or a bool is unspecified, recorded in the implementation note above `str(n)`.

## 2026-09-26 — document parser and `show_number` conventions (recommended, not applied)

- Alex accepts different rendering conventions when the public docstrings say so. Recommend: leave `Image.create` pad-short-rows and the `scroll_image` student text; drop the `.height != HEIGHT` example (height is always `HEIGHT`). Add one sentence on `render_pattern` / `show_pattern` (gaps are space, tab, CR; other characters are cells) and on `Image.create` (every whitespace character is ignored). `show_number` already says `str(n)`; add that `True`/`False` show as those words.

## 2026-09-26 — public `scroll_image` docstring fixed on Alex's edit

- On `Display.scroll_image`: ``img`` → ``image``; ``disp`` paragraph removed (that parameter is only on `Image._scroll_image`); "returns immediately" → returns after the current frame's `interval_ms` sleep. Same sleep sentence on `Image._scroll_image`. Step sentences and the one-line `Raises` left as Alex had them.

## 2026-09-26 — public `scroll_image` docstring: `disp` and "immediately"

- Alex's editor selection of `Display.scroll_image` (~1026) included `Image._scroll_image`'s ``disp`` paragraph and "returns immediately". Not edited this turn. ``disp`` is not a parameter of the public method. A cancel is noticed when the current frame's `asyncio.sleep(interval_ms)` ends. Saved file still has the older "Cancellable:" paragraph at that spot.

## 2026-09-26 — rename `end` in `_scroll_image` (recommended, not applied)

- Alex proposed `image_columns_scrolling_in` for `end = max(0, width - WIDTH)`. Applied `image_columns_to_scroll_in`: the count of image columns that start off the right edge. Comment above the binding says that. The two comment lines below it were left as they were. Same loop: `pos` renamed `columns_scrolled`. Stop when `columns_scrolled >= image_columns_to_scroll_in`.

## 2026-09-26 — keep Alex's "pad with empty columns" sentence

- Alex revised `Image._scroll_image` to "might need to padd with empthy columns after the last image column." A later edit had put the public docstring back to "scroll empty columns in." Spelling fixed in place (`pad`, `empty`). That sentence is now also on `Display.scroll_image` and the last line of the `end` comment. The two sentences above it were left as he had them.

## 2026-09-26 — scroll wording is "image columns scroll in"

- Applied on `Display.scroll_image`, `Image._scroll_image`, and the `end` comment in `lib/display/core.py`. Each frame, `step` image columns scroll in from the right, until the last image column has appeared. A `step` above 1 might also scroll empty columns in after that last column. The lattice formula is off the public docstring.

## 2026-09-26 — `scroll_image` public docstring is for a teenage learner

- Alex rejected the lattice formula in `Display.scroll_image` (lines ~1034–1041) as too intricate. Preferred shape: start at 0; every `interval_ms`, move `step` columns left until every column has been shown; negative `step` unsupported. One extra sentence allowed: `step` above 1 might scroll empty columns in from the right so the last image column still appears.
- That "every column" sentence matches the code when `step` is at most `WIDTH`. A larger `step` skips columns between windows. Proposed text not yet applied. The same lattice paragraph is still on `Image._scroll_image`.

## 2026-09-26 — `scroll_image` stays on the step lattice

- **Change:** `Image._scroll_image` in `lib/display/core.py`. The flush snap (draw `max_start` when `step` missed it) is gone. Offsets are `0, step, 2*step, …` through the first multiple of `step` that is `>= max(0, width - WIDTH)`. Past the image, `_render_window` pads OFF. Token is checked before each paint, including the last.
- **Why:** Alex rejected offsets 0, 2, 4, then 5 as an edge that is not in the common sequence. Width 10, `step` 2 is now 0, 2, 4, 6. `step > WIDTH` still leaves gaps, the same gap a large step leaves mid-image. Directive: `CODING_PRINCIPLES.md` *An edge follows the same formula as the common case*.
- **Also this read:** strict `create_image` is gone. `Image.create` documents the pad. `Image.height` is always `HEIGHT`.

## 2026-09-26 — `scroll_image` snaps to the flush end

- **Change:** `Image._scroll_image` in `lib/display/core.py`. The per-frame loop is untouched. After it, if `pos != max_start + step`, and the token is still current, draw `max_start` (not the stepped-past `pos`) and hold one interval.
- **Effect:** a step that misses the last aligned window still ends with the image's last column on the right edge. A cancel during the previous sleep is not painted over. `step` that already lands on `max_start` pays one compare and no extra frame.

## 2026-09-26 — Re-read of the original half-implemented cancellation claim

- **Verdict:** addressed in current `lib/display/core.py`. Holds (`pause`, `show_pattern` / `show_icon` / `show_arrow` / `show_image`, centered `show_string`) use `_sleep_pollable` or `_sleep_until_cancelled` and return within ~50 ms of a later `_acquire()`. `show_string("")` draws a blank fit-on-screen frame. `set_pixel` off the matrix cancels and leaves the last frame, which is the stated policy, not an accidental freeze.
- **Still true:** a scroll frame uses one `asyncio.sleep(interval_ms)` and notices a cancel at the end of that sleep, not mid-sleep.

## 2026-09-25 — `Icon` class replaces `Image` for the catalog; `ICONS`→`EMOJIS` clean rename (implemented)

Separate design thread from the cancellation-chaining brainstorm above (both touch `core.py`, different classes, no interaction). Alex: "I am slowly tending towards a more self-contained API that is clearer in itself rather than partially mirroring existing APIs," proposed three changes, evaluated in chat, then confirmed and applied same session:

- New `Icon` class (`__slots__ = ("_data",)` — WIDTH×HEIGHT monochrome, no width/multi/color fields at all; not an `Image` subclass). New `create_icon(pattern_str) -> Icon` (mono only, no `color` param; reuses `Image.from_pattern`'s parse path).
- `ICONS`/`ICON_NAMES` → `EMOJIS`/`EMOJI_NAMES` (`icons.py`); `Icons` → `Emojis` (`core.py`); clean rename, no back-compat aliases (Alex: "please apply clean rename" — no external consumers).
- `Emojis`/`Arrows` namespace classes now built as `Icon` instances (`_build_icon_namespace`, was `_build_image_namespace`).
- `render_icon`/`show_icon` lose the `offset` parameter (checked every call site across `code.py`/`code_stage0-3.py`: never passed, always `0`; `Icon`'s fixed `WIDTH` makes any nonzero value an immediate `IndexError` regardless).
- `render_arrow`/`show_arrow` kept as separate public names (not merged into `render_icon`/`show_icon` — `Notes/student-api-portability.md` § G3 locks both as distinct MakeCode-parity operations) but now one-line delegates to `render_icon`/`show_icon`.
- Confirmed multi-color WIDTH×HEIGHT patterns stay `Image` forever (Alex: "yes") — `Icon` never grows a multi-color mode.
- Bonus finding surfaced during evaluation: `.recolor()` on a catalog `Image` was already dead for every real call path (`render_icon`/`show_icon`/`render_arrow`/`show_arrow` always pass `color=` and never read the instance's stored color) — confirmed via grep that `.recolor()` is only ever called on `_big_image` (a `create_big_image` scrollable `Image`), never on a catalog entry. `Icon` having no color field makes that former footgun structurally impossible instead of merely documented (README's old "Sharing hazard" note).

**Files touched:** `lib/display/{icons.py, core.py, __init__.py, bitmap_codec.py, README.md}`, `{code.py, code_stage0-2}.py` (call sites + `code_stage1.py`'s `_ring_image`→`_ring_icon` via `create_icon`), `tests/{test_icons_data.py (~20 refs + 7 test-name renames), test_font_spacing.py, test_pattern_codec.py}`. `code_stage3.py` untouched (only uses `Arrows`, name unchanged). Verified: host `tests/` 178 passed (venv `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode`), `py_compile` clean on every touched file. **Not yet done:** on-device run — `code_stage1.py` step 5 (`create_icon`) has no prior host-test coverage of that specific new function (thin wrapper over the already-tested `Image.from_pattern` mono path, but still first-run-on-hardware).

Supersedes the naming used in the 2026-09-21 "Icons catalog: generate the class body" entry below (`class Icons`/`ICON_NAMES` → would now be `class Emojis`/`EMOJI_NAMES`) — that entry's core recommendation (generate the namespace class body for completion, replacing `type()`+`setattr`) is otherwise unaffected and still open.

Full reasoning + before/after table: `ai-notes/design/icon-class-and-emoji-rename.md`.

## 2026-09-25 — Cancellation-fix recommendation (not applied)

- Alex asked to see the half-implemented cancellation rule and a recommended fix. No code change.
- **Fix, two parts:** (1) `Display._sleep_unless_cancelled(token, total_s, poll_s=0.05)` because `asyncio.sleep` does not watch `_seq`; use it for `pause`, `show_leds` / `show_icon` / `show_arrow` / `show_image` holds, and the non-loop centered `show_string` hold. Capture the token after `render_*`, which already `_acquire()`. (2) `set_pixel` returns before `_acquire` when `(x, y)` is off-matrix; `show_string` does `str(text)` and the empty return before `_acquire`.
- Detail: experiment `ai-notes/code-review-2026-09-21/02-cancellation-and-validation.md` § Recommended fix.

## 2026-09-26 — `Token` cancellation implemented; `Display` instance-ownership; `show_leds`→`show_pattern`

Resolves the Q1–Q5 cancellation-chaining design thread opened 2026-09-25 above, and the separately-tracked "Second `Display()`" review finding.

- **`show_leds` renamed `show_pattern`** (symmetry with `render_pattern`), across `core.py`/README/`code_stage2.py`.
- **`Token` class** (`__slots__ = ("_is_expired",)`, private `_is_expired` + read-only `is_expired` property). `Display._acquire()` expires the previous token in place, mints+stores+returns a new one; `_is_cancelled`/`_seq` removed entirely. Alex's design, chosen over a threaded-continuation alternative (explicit "bare check-after-the-fact" pick) — decision table in `ai-notes/design/tier2-cancellation-semantics.md` §8. Two follow-up refinements same session, both Alex-directed: `is_expired` made externally read-only (property over a public bool), and Tier 1 methods (+ `deinit`) reverted to returning `None` — only Tier 2 methods return `Token`. `show_pattern`/`show_icon` recover the token their internal Tier-1 call's `_acquire()` minted by reading `self._token` immediately after.
- **`Display` instance-ownership** (Alex: "the ability to instantiate a new Display if I called `display.deinit`... without reliance on the static `display` variable"): `Display.__init__` now constructs its own `self._pixels`/`self._lut`/`self._token` instead of reading module globals; constructing `Display()` claims the NeoPixel pin, so a second live instance now raises at construction (hardware-enforced) instead of silently sharing state — this is the fix for the 2026-09-21-review "Second `Display()`" finding, marked resolved in that file. `deinit()` frees the pin so a *new* `Display()` can be constructed independently. `Image._show_image`/`_scroll_image`/`_render_window` take the acting `Display` as an explicit `disp` param (passed as `self` by `Display.show_image`/`scroll_image`) instead of reaching for the module-level `display` name; `_render_colmajor`/`_render_ring_window` take `pixels`/`lut` as explicit params. New design note: `ai-notes/design/display-instance-ownership.md`.
- **Wording correction (Alex, applies going forward — see `CODING_PRINCIPLES.md` new row):** "Avoid wording such as 'this is not X but Y'. Just state what is." Swept every "rather than"/negation-first instance I had introduced *this session* (`core.py`, `README.md`, `geometry.py`, `ai-notes/design/display-instance-ownership.md`) to state the affirmative fact directly. Did not sweep pre-existing prose predating this session, nor `tier2-cancellation-semantics.md`'s alternative-comparison sections (contrast is that document's actual content). **First pass was incomplete**: Alex caught a 4th instance the same shape ("passed in by ... (self), not read from a module global") in `_show_image`'s docstring right after; grepping again with a wider pattern (`not read from`, not just `rather than`) found 2 more siblings I'd missed in `_scroll_image` and `_render_window` — same negation-tail phrasing, same authorship (all three written in the `Image`→`disp`-parameter refactor earlier this session). All 3 fixed same turn. Gap: my grep pattern the first time didn't include "passed in by X, not Y"'s specific phrasing, and I didn't re-check every sibling of an instance I *did* find (`_show_image`/`_scroll_image`/`_render_window` are near-identical triplets — fixing one should have prompted checking its two twins immediately).
- **Verified:** `py_compile` clean; host `tests/` 178 passed throughout (run from `tests/`, not repo root — `code.py` shadows stdlib `code`, breaks `pytest --pdb` import machinery from repo root). Not yet run on-device.

**Follow-up same session — hold-style Tier 2 waits are now cancellation-pollable:** Alex quoted an older code-review finding — `pause`, the single-render holds after `show_pattern`/`show_icon`/`show_arrow`/`show_image`, and `show_string`'s fit-on-screen hold each did one bare `await asyncio.sleep(...)`, so a superseding display operation wasn't noticed until the *full* wait elapsed (only scroll loops already polled per-frame) — and asked for a performance-grounded recommendation, flagging three specific engineering constraints himself: splitting long sleeps into checkable chunks, computing *remaining* time correctly (no naive per-chunk countdown drift), and avoiding pointlessly-frequent short sleeps. Researched against already-verified facts in `concepts/circuitpython-runtime.md` (bundled `asyncio`'s `sleep(t>0)` genuinely blocks via `_io_queue.wait_io_event`, no busy-spin; `sleep()` never allocates per call) — concluded per-wake overhead is negligible on this hardware, so the real question was granularity, not safety; recommended reusing the file's own pre-existing 50 ms precedent (already used in `show_string`'s `loop=True` fit-hold) rather than inventing a new constant. Initial design was one `_sleep_pollable(token, total_s: float | None, poll_s=0.05)` handling both the bounded and "sleep forever" cases via a `None` sentinel. Alex pushed back: split into two functions instead, to avoid the `None` checks. Agreed and implemented `Display._sleep_pollable(token, total_s)` (wall-clock-deadline chunked sleep, converges exactly to `total_s` when not cancelled) and `Display._sleep_until_cancelled(token)` (unbounded poll loop, no deadline math at all) — the split also simplified the unbounded case on its own merits (no `None`-branch inside the loop, no deadline math it never needed). Wired into `pause`, `show_pattern`, `show_icon` (covers `show_arrow`), `Image._show_image` (covers `show_image`), and both branches of `show_string`'s fit-on-screen hold (loop and non-loop); scroll paths untouched (already correct). Docstrings + `README.md` updated to say "waits up to X, returns early if superseded" instead of "waits X". Verified: `py_compile` + `tests/` 178 passed + no lints. **Not yet applied** (explicitly kept separate, per Alex): the `set_pixel`-out-of-range / `show_string("")` bug where `_acquire()` fires before the early-return guard, cancelling a running animation and then drawing nothing — still open, logged 2026-09-25.

**Immediate follow-up, same turn:** Alex caught that `_sleep_pollable`/`_sleep_until_cancelled` were attached to `Display` as methods despite neither body ever touching `self` — inconsistent with the reasoning that justified moving the *render* helpers into `Display` earlier this session (those had a real `self._pixels`/`self._lut` dependency; these have none, they operate only on the `Token` passed in). Moved both to module-level free functions next to the `Token` class; call sites (`pause`, `show_pattern`, `show_icon`, `show_string`×2, `Image._show_image`) changed from `self._method(...)`/`disp._method(...)` to plain `_method(...)`. README updated to match. Verified: `py_compile` + `tests/` 178 passed + no lints. **Pattern worth remembering**: when attaching a helper to a class, check it actually reads that instance's state — don't default to "method" just because a sibling helper in the same refactor pass needed to be one.

**Follow-up same session — redundant `interval_ms > 0` guards removed:** Alex asked to check for redundant range checks on `interval_ms`. Found: `_sleep_pollable(token, total_s)` already no-ops for `total_s <= 0` (returns before any `await asyncio.sleep(...)`, so no event-loop-yield difference either), yet 4 call sites (`_show_image`, `show_pattern`, `show_icon`, `show_string`'s fit-hold branch) wrapped the call in `if interval_ms > 0:` anyway — duplicating a boundary check the callee already made safe. `pause` already had the minimal, non-redundant form (validate sign once, call `_sleep_pollable` unconditionally). Removed the 4 redundant guards to match `pause`'s pattern; also rewrote a stale comment in `show_string` that had justified its guard via "`asyncio.sleep(0)` yields once" — true of a *direct* `asyncio.sleep()` call, no longer true once the call goes through `_sleep_pollable`. No double-`raise ValueError` existed anywhere (each Tier 2 entry point validates the sign exactly once; `show_arrow`/`show_number` delegate to `show_icon`/`show_string` without re-validating, correctly). Verified: `py_compile` + `tests/` 178 passed + no lints.

**Flagged, then closed 2026-09-27:** `show_image` / `scroll_image` do not raise on `interval_ms < 0`. Alex: a negative value is the same as 0. Both methods clamp before the wait. `show_pattern` / `show_icon` / `show_string` / `pause` still raise `ValueError`.

## 2026-09-26 — Stage 2 step 11 estimate and Stage 3 arrow hold (recommended, not applied)

Alex asked whether to fix two script findings from the 2026-09-21 review. Recommendation presented in chat, no file edit.

- **Stage 2 step 11 — applied** in `code_stage2.py` as `_scroll_sleep_s`. Alex's three frame groups (1 empty screen, then `c` text columns, then `WIDTH` empty columns) sum to `(1 + c + WIDTH) × interval_ms`. The message wrote that product as `(1 + c × WIDTH)`; the function uses the sum, which is the sleep count in `show_string`. `"ROTATE"` is 32 feeder columns → 38 frames → 7.6 s at 200 ms. The 0.5 s slack is unchanged. The helper describes the scroll path only; fit-on-screen text holds `interval_ms * WIDTH`.
- **Stage 3 (recommendation only):** `scroll_image` returns a `Token`. The suggested patch was: when `is_expired`, `await asyncio.sleep(0.8)` on the display task before `show_string`. **Not in `code_stage3.py` at `ec5a780` (checked 2026-09-27).** The arrow is still overwritten by the next `show_string`.

**Follow-up same session — render helpers moved into `Display`:** `_write_pattern_on_the_fly`/`_render_colmajor`/`_render_ring_window` were module-level free functions taking `pixels`/`lut`/`off` as parameters (decoupled from any specific `Display`, mirroring `Image`'s `disp`-parameter pattern). Grepped all call sites: all four (in `render_pattern`/`render_icon`/`show_string`×2) are `Display`-internal, always passing `self._pixels`/`self._lut` — no second beneficiary of the decoupling exists (`Image` doesn't call these). Alex: "I would be inclined to move those methods to Display" — advised first (confirmed via grep the decoupling had no live consumer, confirmed the LOAD_FAST-caching discipline survives the move if `self._pixels`/`self._lut`/`OFF` are still cached to locals at the top of each method body), then implemented on "please proceed": all three are now private `Display` methods; `_write_pattern_on_the_fly` also dropped its `width`/`height` params (always called with `WIDTH`/`HEIGHT` — same no-real-degree-of-freedom pattern as its `off` param). One test broke and was fixed: `test_public_names.py::test_fused_scan_is_wired_in_render_pattern` AST-walked for a bare-`Name` call, now checks the `self._write_pattern_on_the_fly` `Attribute` call. README's "Rotation during an in-flight Tier 2 animation" section updated (no longer describes a `lut` parameter that no longer exists). Verified: `py_compile` + `tests/` 178 passed + no lints.

**Follow-up same session — `show_string` fit-on-screen hold factor changed from arbitrary `5` to `WIDTH`:** Alex asked whether the docstring's "not derived from `WIDTH`" claim was accurate; confirmed via git archaeology (exp14 `9ef8ac6`, `WIDTH=8` there vs. `5`, so the claim held at introduction — exp16's `WIDTH` happens to also be `5`, a coincidence). Alex then judged the fixed `5` inconsistent with the scroll path (whose duration already scales with column count) and asked to make the hold `interval_ms * WIDTH` instead. Changed the one `asyncio.sleep(interval_ms * 5 / 1000)` call site to `* WIDTH`, and rewrote the surrounding docstring + inline comment (deleted the now-false "arbitrary, not derived from WIDTH" language, replaced with "same per-column time unit the scroll case steps by, applied across one full screen-width"). **Numerically identical today** (`WIDTH == 5` on this board) — this is a derivation/portability change, not a behavior change; on a future non-5-wide geometry (e.g. an exp14-style 8×8 fork) the hold duration would now scale with that board's `WIDTH` instead of staying at a stale `5`. Verified: `py_compile` + `tests/` 178 passed + no lints. `CODING_PRINCIPLES.md`'s "Document magic constants honestly" entry got a follow-up note (constant went from honestly-arbitrary to honestly-derived).

## 2026-09-27 — recap of the review against `ec5a780`

Clock at the file listing: 2026-09-27 09:50 PDT. Review chat birth: 2026-09-21 19:01 PDT (5 days 15 hours earlier). Composer 2.5 readers read the Exp16 transcripts in full; prompts and digests: exp16 `ai-notes/2026-09-27_review-followup/`. Chats from unrelated projects in that window were skipped (roster in that folder).

Score, checked against source the same morning: scroll flush is once per frame; holds poll a `Token`; `pause` is cancellable; empty `show_string` draws a blank; out-of-range `set_pixel` cancels and leaves the frame (Alex's rule); scroll stays on the step lattice; fit hold is `interval_ms * WIDTH`; `_scroll_sleep_s` includes that fit case (Alex, chat `fb400144`, last turn 2026-09-27 09:35, commit `ec5a780` 09:37). Still open after that recap: Stage 3 arrow hold, async button handlers, `show_number` docstring vs `bool`. **Same day, 10:52 PDT:** Alex closed the negative-interval question for the image methods — `show_image` and `scroll_image` treat `interval_ms < 0` as 0. Not run on UID `0740D10F1BE9`.

## 2026-09-27 11:27 PDT — proposed, not applied

Alex asked for in-code proposals for the Stage 3 arrow wipe and for async button handlers. Nothing edited in `code_stage3.py` or `lib/buttons.py`.

- Stage 3: after `scroll_image`, `while token.is_expired: token = await d.pause(800)`. `pause` leaves the arrow on the matrix and returns early when a later press acquires the display, so the hold restarts. 800 ms is the 2026-09-26 recommendation, not a measured value. A bare `asyncio.sleep(0.8)` does not restart.
- Alex, 2026-09-27 19:24 PDT: a press also cancels step 4 `show_string`. Confirmed from source. After that return the arrow stays through the trailing `asyncio.sleep(1)` and is cleared by the next cycle's `clear_screen`. The proposed hold covers only the scroll → `show_string` wipe.
- Buttons: proposal awaited the handler before the next event. Alex, 2026-09-27 19:28 PDT, asked why `_handle` itself must be `async`. Answer: it need not. `await` is only legal in `async def`, and that `async def` can be `_dispatch` or `_pump`. `_handle` can stay sync and return each `handler()` result for the caller to await. `asyncio.create_task` from the sync `_handle` would also run the body, and would not wait before the next event.
- Alex, 2026-09-27 19:38 PDT: why is a button-library change necessary? Answer: it is not, for Stage 3 or for any current caller. Registered handlers are sync. `async def` is dropped silently; that is the only behavior an extension would change. Left open.
- Alex, 2026-09-27 20:35 PDT: could a sync handler call `asyncio.run(d.show_string("A"))`? Answer: no. Bundle `asyncio.run` raises `RuntimeError` when `cur_task` is already set, which it is inside `asyncio.run(main())`. Source: Adafruit asyncio `core.py` `run()`, fetched that evening. Not run on the board.
- Alex, 2026-09-27 20:40 PDT: is there no way to run a coroutine from a normal function? Answer: `asyncio.run` does that when no loop is running. Inside the running loop, `create_task` from the sync handler schedules it and returns immediately. Waiting for the result requires `await`.
- Alex, 2026-09-27 20:47 PDT: check async-vs-sync once at `on_pressed` / `on_released` and store a wrapper, instead of `hasattr` on every event. Agreed as the shape if this is built. Wrapper for an `async def`: a sync callable that `create_task`s it. Sync handlers stored unchanged. `_handle` stays `handler()`. Device-side detection of `async def` at registration is unverified (`__code__.co_flags` is the CPython mechanism). Not implemented.
- Alex, 2026-09-27 20:52 PDT: run a button's handlers with `await`, in list order, instead of `create_task`. Shape: registration wraps a sync handler in `async def` so every stored callable is awaitable; `_pump` awaits each handler before the next. That await is on the module's `run()` task, so the display loop and the other button module still run while a handler is suspended. Sync presses would allocate one coroutine per call. Not implemented.
- Alex, 2026-09-27 21:02 PDT: a list of sync handlers, awaited via the registration wrapper, runs one after another with no scheduler turn between them. Confirmed from the await-entry rule: a coroutine with no suspending `await` finishes inside the current `send()`. Other tasks run at the pump's next `asyncio.sleep`, after that list.
- Alex, 2026-09-28 00:52 PDT: async bound methods are required (e.g. a display method). Registration-time detection is not sufficient on CircuitPython 10.3.0: a bound method's type name is `bound_method` and the wrapped function is not visible. The check has to be on the object returned when the handler is called.

## 2026-09-27 21:14 PDT — Stage 3 arrow hold applied

Alex asked to apply the arrow portion only. `code_stage3.py` now does `token = await d.scroll_image(...)` then `while token.is_expired: token = await d.pause(800)`. Button handlers unchanged. Not run on UID `0740D10F1BE9`.

## 2026-09-27 21:37 PDT — status of the three leftover review lines

Alex asked whether lines 1 and 3 are addressed (line 2 is a parallel chat). Source check: (1) yes in `code_stage3.py`, not on the board. (3) negative `interval_ms` on `show_image` / `scroll_image` is clamped to 0, which is the 10:52 ruling. `show_number(True)` still calls `show_string(str(n))` and the docstring still does not mention `bool`.

**Same evening, 22:01 PDT:** Alex: document only the specified `show_number` behavior. A str or a bool is unspecified. Implementation note added above the `str(n)` call. Public docstring unchanged.

## 2026-09-27 21:20 PDT — scroll columns stay one sleep

Alex asked whether scroll `interval_ms` should be sliced into ~50 ms cancel checks, for consistency with holds and to ease heap fragmentation, against the cost of extra suspensions. Recommendation, no code change: leave `_scroll_image` and the `show_string` scroll loop on one `asyncio.sleep` per column.

A wakeup does not collect (CP 10.3.0 `MICROPY_GC_ALLOC_THRESHOLD` is 0; the select hook runs background callbacks). The collector does not compact. Stage-script column times are 150–400 ms, so cancel is already noticed before the next column. Holds stay sliced. A later long column (around 500 ms or more) can use an inlined `sleep_ms` loop; `interval_ms == 0` must still yield via `asyncio.sleep(0)`. `_sleep_pollable` once per column would allocate a coroutine per column. Detail: exp16 `ai-notes/2026-09-27_scroll-sleep-chunking/NOTES.md` (may vanish). Domain line: `concepts/circuitpython-runtime.md` *A wakeup does not collect*. Not run on UID `0740D10F1BE9`.

**Same evening, sketch only:** Alex asked for the inlined `sleep_ms` loop in chat. Not applied. The block lives in the chat; a pointer is in `ai-notes/2026-09-27_scroll-sleep-chunking/NOTES.md` § Sketch.

## 2026-09-27 22:17 PDT — `_sleep_pollable` takes milliseconds

Applied the integer-ms form. `_sleep_pollable(token, total_ms)` uses `ticks_add` / `ticks_diff` / `asyncio.sleep_ms`. `total_ms <= 0` and a remainder `<= 0` return with no await. Call sites pass `interval_ms`, `interval_ms * WIDTH`, or `pause`'s `ms`. `import time` dropped from `core.py`. README deadline sentence updated. Not run on UID `0740D10F1BE9`.

## 2026-09-27 22:06 PDT — `asyncio.sleep` of ≤ 0

Alex asked whether `asyncio.sleep` of a non-positive value is an immediate yield. Yes, when awaited: bundle `sleep_ms` clamps with `max(0, t)` to a deadline of now, and the scheduler does not block. `sleep(seconds)` also truncates sub-millisecond positives to that path. CPython 3.13 yields on `delay <= 0` and keeps a real timer for a positive fraction of a millisecond. `_sleep_pollable` still returns without awaiting when `total_s <= 0`. Detail: `concepts/circuitpython-runtime.md` § `asyncio.sleep(0)`.

## 2026-09-28 — call-time await for button handlers

Alex: use the handler-call-time check consistently. `PushButtonBase._handle` calls each handler and awaits the result when it has `__await__`. `Button._dispatch`, `OnboardButtons._dispatch`, and `PlanetXButtonSensor._dispatch` are async and await `_handle`. `_pump` awaits `dispatch(event)`. A sync handler still finishes inside the current turn. An async handler, including a bound method, runs to completion before the next handler on that switch. No registration wrapper, no `create_task`, no `asyncio.sleep(0)` after each handler. Host `tests/test_buttons.py`: 17 passed. Not run on UID `0740D10F1BE9`. Cost note for the rejected wrap: exp16 `ai-notes/2026-09-27_handler-await-cost/NOTES.md`.

**Same night, 01:03 PDT:** Alex: the `_pump` comment should describe the code as it is. The 2026-09-20 rejection of a yield between sync events in a burst moved to that cost note. Comment now states that `await dispatch` runs each handler before the next event, and a sync handler returns `None` so a sync burst finishes inside the turn.

**12:01 PDT, memory-light:** that 2026-09-20 paragraph is back in `_pump`, under the behavior comment. Left in place. Handler behavior is unchanged.

**12:04 PDT:** Alex asked the cost of `hasattr(result, "__await__")` in `_handle`. Miss path (a sync handler's `None`) does not allocate an `AttributeError`. Once per handler per event. Not timed. Detail: `concepts/circuitpython-runtime.md` § `hasattr` on a missing name does not allocate.

## 2026-09-28 — display and buttons audit (no code change)

Fresh pass over `lib/display/` and `lib/buttons.py` (+ `lib/planetx/button.py`) at git `ffd9cb5`. No edits to that tree. Notes: exp16 `ai-notes/2026-09-28_display-buttons-audit/` (gitignored; map is `NOTES.md`). Host `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/pytest tests`: **195 passed**. That suite does not import `display.core`. A stubbed import of `core.py` (fake NeoPixel, 29-bit ticks) plus CPython probes of `buttons.py` executed the paths below. Not run on UID `0740D10F1BE9`.

**Stall.** `PushButtonBase._handle` awaits a result that has `__await__`, and `_pump` does not `queue.get()` the next event until that returns. `OnboardButtons` A and B share one pump; one `PlanetXButtonSensor`'s C and D share one pump. Probe: A awaiting `sleep(0)`, B already queued → log was `A-start` until A finished, then `B`. Other tasks (the display loop, the other module) still run at the handler's await. A program whose only task is that `run()`, with A awaiting `show_string(..., loop=True)` and B the only caller that would expire the token, does not finish. `code_stage3.py` handlers are sync `render_arrow` and do not take this path. Events that arrive during the await sit in the keypad queue and are then dispatched back to back. The pump never reads `overflowed`. Prior note of max 64 assumed a 10 ms poll; this pass did not re-read the firmware.

**Exception.** A handler `ZeroDivisionError` skipped the rest of that event's handlers and ended the `run()` task with that exception. No restart.

**Zero hold.** `_sleep_pollable` returns with no `await` when `total_ms <= 0`. Probe: `await pause(0)` and `await show_icon(..., interval_ms=0)` did not let a sibling task run; a later real `asyncio.sleep(0)` did. A loop of those awaits starves the button pump. Scroll with `interval_ms=0` is the other shape: `show_string("HELLO", interval_ms=0)` recorded 30 `sleep(0)` calls. On the bundle scheduler that is the busy-spin while the scroll task is the only one due (`concepts/circuitpython-runtime.md`). The 2026-09-27 "do not slice column sleeps" decision still stands for a positive interval.

**Redraw.** `set_rotation(90)` and `Image.recolor` changed LUT / color and did not call `show` again. A held frame stays visually as it was until the next render. `set_brightness` does call `show` and does not cancel.

**Also recorded, narrower:** `clear()` swaps in a new list, so handlers already on this event still run. `on_pressed` during an awaited handler appends onto the list being iterated and runs on this same press. A sync handler that returns a coroutine is awaited; an `async def` that returns a coroutine drops the inner one. `Icon(b"\xff")` raises `IndexError` inside `_render_colmajor` after partial buffer writes and before `show()`. Window bounds for widths 0..12 and offsets −8..15 matched the half-open interval, no out-of-range index. `"HI"` scrolled 14 frames (8 columns; first and last blank), matching `_scroll_sleep_s`. PlanetX pin pairs and active-low match the ElecFreaks snapshot; both-low fires both handlers, and the vendor poll API reports a chord instead. `Display.forever` treats any object with `.send` as awaitable (a generator raises `TypeError`) and then `sleep(0)`.

**Reconfirmed, not reopened:** one `show()` per frame; step lattice (width 10, step 6 → offsets 0 then 6, column 5 skipped); negative interval raises before acquire on `show_string` / `show_pattern` / `pause` and clamps on `show_image`; empty `show_string` draws blank; out-of-range `set_pixel` cancels and does not write. Full table: the notes file `04-reconfirmed.md`.

## 2026-09-28 evening — address the audit's three items next

Alex, after the audit summary. Not built. Recorded in exp16 `ai-notes/2026-09-28_display-buttons-audit/NOTES.md` § Decided 2026-09-28 evening, and in `CONTEXT.md` open thread (e).

- Same switch: handlers stay in order, each awaited before the next on that switch. Different switch on the same module (`A`/`B`, `C`/`D`): cooperative concurrency. Shape: one long-lived worker task per switch, pump enqueues and does not await the other switch. The 2026-09-27 rejection of `create_task` per handler still stands; this is one task per switch for the life of `run()`.
- `_sleep_pollable(total_ms <= 0)` should `await asyncio.sleep_ms(0)` once. Tier 1 sync methods stay the no-yield API. A tight `interval_ms=0` loop becomes the busy-spin and does service other due tasks. That yield alone does not unblock the other switch; the pump is still inside the handler until item 1 lands.
- `set_rotation`: snapshot logical pixels, rebuild the LUT in place, write them back, `show()`, do not `_acquire`. Reuse a buffer on the `Display`. `Image.recolor` stays next-render. Alex will also accept rotation-as-next-render if the snapshot is awkward; on 5×5 it is a straight copy.

## 2026-09-29 — three audit follow-ups implemented

Alex: implement the evening decisions. Not run on UID `0740D10F1BE9`.

- `lib/buttons.py`: `_SwitchLane` + `_serve`. `run()` on `Button`, `OnboardButtons`, and `PlanetXButtonSensor` starts one lane task per switch. The pump only `offer`s (cap `_LANE_MAX` 64; further events dropped). Handlers on one lane stay in order. The other switch's lane runs at an `await`. `asyncio.CancelledError` is re-raised; other exceptions go through `sys.print_exception` (host: `traceback.print_exception`) and the lane continues. Direct `_dispatch` / `_handle` still await on the caller's task (tests). `PlanetXCrashSensor` picks this up through `Button.run`.
- `lib/display/core.py`: `_sleep_pollable` awaits `asyncio.sleep_ms(0)` when `total_ms <= 0`. `set_rotation` copies logical colors into `self._frame` (allocated in `__init__`), rebuilds the LUT, writes them back, `show()`s, does not `_acquire`. A rejected angle raises from `build_lut` before the write. `Image.recolor` unchanged.
- Host `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/pytest tests`: **199 passed**. New button tests: other switch runs during an await; same switch stays sequential; an error on A leaves B running; the lane cap drops. Stub probe: rotation 0→90 keeps logical (0,0) red at a new strip index and calls `show` once; `set_rotation(45)` raises and does not `show`; a 0 ms hold let a sibling task run.

**Same night, Alex:** why not two independent dispatchers and leave scheduling to the firmware? Answer, not a code change: `keypad.Keys` already scans in the background; handlers run only when Python calls them. A and B are one `keypad.Keys` and one queue (`key_number` 0/1), so `_SwitchLane` is the Python split onto two tasks. Two `keypad.Keys`, one pin each, each with the old pump that awaits that switch's handlers, would let asyncio do that split and the native queue (cap 64) would be the buffer. A one-pin `Button.run` does not need a lane. `gather` of the two pumps still has to catch a handler error inside each pump, or one exception cancels the other task.

## 2026-09-30 — doc fixes on Alex's uncommitted edits

Alex's working-tree doc edits (`buttons.py` module docstring with `log_button_press` / `announce_and_wait`, `core.py` comments, display README) reviewed. Applied on request: `_sleep_pollable` docstring "asynchronous Tier 1" → "a synchronous Tier 1"; `__init__` typo "allocateing"; `buttons.py` repeated "during"; the `create_task` follow-up paragraph re-indented 4 → 3 spaces so it continues list item 2 (renders as prose, not a code block). Wrapping untouched. Host `pytest tests`: 221 passed. Open, not acted on: tracked stray `lib/display/Untitled` (deployed by `sync_lib_to_board.py`); docstring says background `run()` tasks "stop" when `main` returns. Checked 2026-09-30 against bundle source: they stop because `run_until_complete` returns, and their `finally` does not run. Concept: `concepts/circuitpython-runtime.md` § `asyncio.run` returns when its coroutine returns.

**Same night, 22:22 PDT:** Alex deleted `lib/asyncio/` and circup-installed `adafruit_ticks` plus `asyncio` into the experiment (`--path`, not the board). `lib/asyncio/core.mpy` is 3434 bytes and contains `asyncio.run() cannot be called from a running event loop`. That matches a local `mpy-cross` 10.3.0 of tag 3.1.1. `circup freeze -r` at 22:25 PDT, with `--path . --board-id bpi_bit_s2 --cpy-version 10.3.0`, rewrote `requirements.txt` to the same two lines (`adafruit_ticks==1.1.7`, `asyncio==3.1.1`). Bundle in use: `adafruit/Adafruit_CircuitPython_Bundle` tag `20260930`. Board not synced.

**Same evening:** Alex deleted `lib/display/Untitled` locally (uncommitted `D`); `sync_lib_to_board.py` never prunes, so a board copy, if any, stays until removed by hand. Practical reading of abandon-not-cancel: it does not change whether the program ends ("Code done running" either way); it only decides whether a background task's `finally` runs (host yes, board no). After that message, CP 10.3.0 and 10.3.1 `main.c` waits; a CIRCUITPY content write (autoreload on) or CTRL-D reloads. Source check 2026-09-30: `concepts/circuitpython-runtime.md` § `asyncio.run` returns when its coroutine returns. No exp16 shutdown action depends on it today. Recommended: student docstring unchanged; one maintainer comment at `_serve`'s `finally`. Future shutdown actions (motor/LED off at exit) belong in the main coroutine's `try/finally` or after `asyncio.run`. Not applied yet.

## 2026-09-30 22:40 PDT — `Display.forever` as `async def` (recommended, not applied)

Alex: sync `forever` (`core.py` ~L1229) cannot run inside a coroutine; `async def` is acceptable; analyze and recommend. Cause: it calls `asyncio.run`, which raises `RuntimeError` when `cur_task` is set (asyncio 3.1.1; `concepts/circuitpython-runtime.md`). No caller in `lib/`, `code*.py`, `tests/`; docs only (`lib/display/README.md` L61, `tests/test_display_core_host.py` docstring L9).

Recommendation: `@staticmethod async def forever(callback) -> NoReturn`; body `while True: result = callback(); if hasattr(result, "__await__"): await result; await asyncio.sleep(0)` (unconditional yield per lap, so a callback whose coroutine never suspends cannot starve siblings). Drop the `send` clause (match `buttons._handle`). Entry: `asyncio.run(display.forever(cb))` at top level, `await display.forever(cb)` inside a coroutine. Add `NoReturn` to the typing-guarded import. Update README + test docstring. Host-testable once async (sibling-task cancel). Surfaced: `__await__` is CP-specific to coroutine objects (concept added). Hazard: a forgotten `await` on a never-started coroutine is silent on CP (same as every Tier 2 method).


**2026-10-02 19:55 PDT, Alex: remember the forgotten-`await` risk.** Recorded in `CONCLUSIONS.md` § Unverified (standing risk), in `concepts/circuitpython-runtime.md` (risk concept plus a verification step: omit an `await` on the board), and as tutor watch-list item S1 in `CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (plus the `00_INDEX.md` row). When `forever` is implemented: the docstring says "must be awaited or passed to `asyncio.run`". Not built.

## 2026-10-02 — `Display.forever` implemented (approved by Alex)

Applied the 2026-09-30 recommendation plus Alex's caveats. `core.py`: `@staticmethod async def forever(callback, sleep_between_ms=10) -> NoReturn`; `NoReturn` added to the typing-guarded import; negative rest raises `ValueError`; `rest_ms = int(sleep_between_ms)` and `sleep_ms = asyncio.sleep_ms` bound once before the loop; loop awaits the result only when `hasattr(result, "__await__")`, then `await sleep_ms(rest_ms)` (replaces the unconditional `sleep(0)`; `0` still yields one lap). Docstring and `lib/display/README.md` rewritten for teenage students. Alex asked whether to move the loop into its own internal function: **no** — with `async def` the nested `_loop` is gone, and a module-level helper would only add one more coroutine per call with no per-lap gain; the real per-lap savings (singleton `sleep_ms`, no float, no attribute lookup) are in the body. Host: 4 new tests in `tests/test_display_core_host.py`, `pytest tests` **225 passed**. Not run on the board. Stage scripts and `code.py` do not call `forever`.

## 2026-10-02 20:30 PDT — scheduler fairness vs the `forever` docstring

Alex questioned "Other tasks still get a turn each round" in `Display.forever`. Research (concept *Scheduler ordering and fairness*, `concepts/circuitpython-runtime.md`): deadline-ordered, FIFO on ties, non-preemptive; no starvation among tasks that suspend, but no promptness guarantee, and not-yet-due tasks do not run each lap. The sentence is imprecise; replacement wording proposed to Alex, not yet applied. Also corrected our own 2026-09-13 note that `wait_io_event` is skipped at `dt == 0` (it is a non-blocking poll).

**2026-10-02 20:45 PDT:** `Display.forever` docstring closed. Alex revised the rest paragraph on top of the suggested wording (dropped "other tasks get a turn each round", added "only one task runs at a time, until its next `await`"); typos fixed (double space, "by default the rest", "a very fast repeat"). `pytest tests` 225 passed.

## 2026-10-02 — display and PlanetX waits call `asyncio.sleep_ms`

Alex asked whether teaching libraries should prefer `sleep_ms` because it is marginally faster. It is: bundle `sleep(t)` is `sleep_ms(int(t * 1000))` (asyncio 3.1.1 / `main`), one heap float per call, then the same singleton generator. The sleep length does not change. Float32 round-trip is exact for the usual teaching intervals; off-by-1 ms starts at 251. Detail: `concepts/circuitpython-runtime.md` § `sleep` vs `sleep_ms` cost.

Changed: `lib/display/core.py` scroll and `show_string` frame waits, `_sleep_until_cancelled` (51 ms), `lib/planetx/motor.py` poll (seconds stored once as ms), `lib/planetx/light.py` example (`sleep_ms(100)`). Student text: a negative count waits 0 ms, and other ready tasks still get a chance to run. Motor `time.sleep` under the I2C lock stays blocking. `lib/buttons.py` unchanged. Host `pytest tests`: **225 passed**. Not run on UID `0740D10F1BE9`.

**Same night:** `sleep_ms` already does `max(0, t)`, so the `if interval_ms < 0: interval_ms = 0` branches in `_scroll_image` / `_show_image` (and the poll clamp in `_sleep_until_cancelled` and the motor) were redundant for the wait. `int()` is the other job: a positive float stays a float deadline, and CP 10.3.0 `task_queue_push` asserts a small int. `int()` once at `_sleep_pollable`, `_sleep_until_cancelled`, `show_string`, `_scroll_image`, `forever`, and the motor poll. `forever`'s maintainer comment cut to two lines. APIs that raise on a negative count still raise. Host `pytest tests`: 225 passed.

**2026-10-02 21:00 PDT:** `Display.forever` `int(sleep_between_ms)` explained and commented for maintainers (float input; C task queue expects an int wake-up time). Alex had already removed the `sleep_ms = asyncio.sleep_ms` local binding (marginal gain); the stale "lookup done once" comment was replaced. Open: whether scroll columns also move from `asyncio.sleep(float)` to `sleep_ms(int)`.

**2026-10-02 21:10 PDT:** `Display.forever` docstring examples now use a named `async def say_hello()` (no `lambda`), plus the "pass the name, not the call" note and the `create_task` / `cancel()` variant. Directive recorded in `CODING_PRINCIPLES.md`. Remaining `lambda` examples in student-facing docstrings: `lib/planetx/button.py` L8, `lib/planetx/crash.py` L11.

**2026-10-02 21:20 PDT:** Alex caught that the `forever` docstring implied code after `await display.forever(...)` still runs. It does not: `forever` never returns, so both `asyncio.run(...)` and `await ...` end the surrounding flow (the rest of that function never runs; other tasks keep running). Only the `create_task` form lets the caller continue. Docstring examples renumbered 1-3 with that consequence stated per form.

## 2026-10-10 — re-entry; button-queue redesign parked

Alex returned to review the smaller library edits and asked for the stakes first. No code change. Parked intent (Open Questions): one pending event per switch; a new event drops the previous pending invocation; docs say a handler returns quickly or long work (display scroll) runs in its own task. Review surface named in chat: commit `e661bf4` (2026-10-05) plus the uncommitted `forever` comment in `lib/display/core.py`.

**Same evening:** Alex asked whether `Display.forever` should accept a negative `sleep_between_ms` (README lines 66–68 raise `ValueError`). Recommendation in chat, not applied: keep the raise. It matches `pause` / `show_string` / `show_icon` / `show_pattern`. `show_image` / `scroll_image` and `asyncio.sleep_ms` clamp a negative to a 0 ms yield. On `forever` that clamp is an infinite `sleep_ms(0)` loop. The check runs once before the loop (cold call site). Waiting on Alex. Same session: `show_string` docstring — the fit-on-screen "hold indefinitely" aside left the scrolling paragraph. Alex had already deleted the inter-glyph blank sentence; that edit wrote it back. Removed again on correction. Fit-on-screen paragraph already stated the hold. `lib/display/README.md` dependency diagram: the two-picture split was reverted. Alex keeps the compact `flowchart LR` from `e928436` because GitHub routes those edges around the boxes; Cursor's preview draws them through the boxes.

## 2026-10-16 — display repeat API, evaluation only

Alex asked why negative `interval_ms` has two behaviors, and whether to drop `loop`, drop `forever`, add `repeat_until_cancelled`, and accept negatives on one-shot methods. No code change. Recommendation recorded under Open Questions. The 2026-09-27 image-method clamp stays until Alex accepts retiring it.

**Same day, later:** Alex restated that recommendation as a small set and added a Tier 1 / Tier 2 rename proposal (`scroll_string`, a clearing `show_image`, `render_image`, `render_filled`, `render_pixel`, Tier 0). Notes: exp16 `ai-notes/2026-10-16_display-api-symmetry/NOTES.md`. Recommendation: build only the small set, and only when he asks; `0` stays legal; skip the rename. G3 still locks `show_string`.

## 2026-10-17 — display API verb grid: analysis and recommendation (no code change)

Alex proposed making Tier 1 / Tier 2 symmetric (P1–P10: `scroll_string/number`, freed `show_string/number` as cropping twins of `render_*`, `render_image`, `render_filled` + `show_filled`, `render_pixel`, Tier 0 incl. `clear_screen`, `forever` → `repeat_until_cancelled`, raise on negatives). He did not follow the 2026-10-16 analysis and asked for a fresh one in a new notes folder, MakeCode compatibility explicitly secondary to a cohesive API. Artifacts: exp16 `ai-notes/2026-10-17_display-api-uniformity/` (`INDEX.md`, `00_proposal_verbatim.md`, `01_current_api_inventory.md`, `02_analysis.md`, `03_recommendation.md`, three host probes + outputs; gitignored). Findings in `CONCLUSIONS.archive.md` § 2026-10-17. Recommendation: verb grid (`render_` stays, `show_` = render + hold `duration_ms` + blank, `scroll_` = marquee `interval_ms`), decisions D1–D6 (all `show_*` blank after hold; `scroll_image` marquee and `step` dropped; `repeat_until_cancelled` task-cancel only; keep `set_pixel`; Tier 0 = 3 never-interrupting methods; naming taste calls). Disagreements with the proposal: P1's flicker reason does not hold (probe), P7's "`scroll_image` already equals the scroll twins" is false today, P9 (`render_pixel`) hides that `set_pixel` patches rather than replaces, `clear_screen` interrupts so it breaks the Tier 0 rule. Process note: pytest must run from `tests/` — `code.py` in the exp16 root shadows stdlib `code` (breaks `pdb` import in `python -m pytest` from the root). Nothing run on the board; no `lib/`, README, or spec edit. Waiting on Alex (Open Questions).

**Same evening — Alex's review → plan.** Accepted D1–D5; `clear()` replaces `clear_screen` (reverses my D6 default); keep `*_arrow`; `render_filled`; G3 rewrite authorized; asked three design questions. My answers (recorded in plan §§ 1.1–1.3): (1) required `duration_ms` — adopt as keyword-only, because a required parameter cannot follow `color=WHITE` and putting it before `color` breaks positional parity with `render_*`; bonus: every old `show_*` call now fails loudly, so name reuse cannot change meaning silently. (2) `blank_edges: bool = True` (marquee; `False` = pan from offset 0), one flag. (3) uniform `offset` on pattern/icon/arrow/string/number/image, `None` = centered (≡ 0 for 5-wide), existing "content column at display column 0" sign kept; fast paths untouched, explicit offsets wrap content in a temporary `Image` for the reviewed `_render_window`. Test strategy: every scroll test uses `render_*(offset=k)` frames as the oracle (public API only); `test_fused_scan_is_wired_in_render_pattern` constrains `render_pattern`. Stage plan: revised Stage 2 + new Stage 2b + Stage 3 `loop=True` idle scroll. Plan: `04_execution_plan_v1.0.md`.

**2026-10-18 — decisions baked into the plan (still no code).** Alex: keyword-only `duration_ms` final; `blank_edges` name final; Stage 2 extended in place (no Stage 2b — my 2b was for script length, not because the logic fit elsewhere); Phase 0 "who commits" left blank (default: Alex; `git status` shows the tree staged, not committed). Clarified `blank_edges`: True = starts empty, content enters at the right LED (Alex's "right-aligned" reading was off); False = starts with content's first column on the left-most LED, narrow content left-aligned. Analysis recommended renaming the position parameter to `x` (content position, positive = right; `offset = −x` internally) because `offset=-2` moving content right reads backwards for placement; `shift` rejected (direction-ambiguous, or needs the centering formula). Alex also proposed renaming `SpacedGlyphColumnFeeder` → `ScreenText` and accepting it in string methods; recommendation: rename + export regardless, accept in `*_string` only (not `*_number`), display methods must use a private copy of the reading position, gate on an on-device overhead measurement (plan § 13). Awaiting Alex on P1 (`x` vs `offset`), P2, pan alignment.

**2026-10-19 — left-aligned default + split text object: analysis, no code.** Alex asked whether text should default to left-aligned (`x=0`) and whether the prepared text should be a standalone object with a separate reader. Host evidence (shipped font widths): centered start column is 0 for every glyph of width ≥ 4, so left-aligned changes only single narrow glyphs (`1 I j l !`, punctuation, space; widths 1–3) and wide text (centered shows the middle, left shows the beginning). Recommended yes: one `x=0` rule, no `None` sentinel, no measuring on default paths, deletes `_center_window` and the pinned centered-origin table; it reverses Alex's 2026-10-10/11 centered-text design and makes the separate agreed-not-implemented note `ai-notes/2026-10-19_centered-text-frame/` mostly moot (only direct column drawing + `skip_next_columns` survive). Object model: `ScreenText` (prepared, `.width`) + internal per-call reader. Plan § 14. Alex's `ScreenText` rename proposal originated in this chat (2026-10-17, plan § 13). Waiting on Alex.

**2026-10-19 later — plan consolidated as v1.1, no code.** Alex agreed: left-aligned default (`x=0`), `ScreenText` + separate reader, and asked for opt-in centering by functional composition. Recommendation adopted in plan: `centered(str | number | ScreenText) -> ScreenText` that materializes a literal `WIDTH`-column text (≤ 5 bytes) — rejected a pure `center_x()` helper (no help for `scroll_*`, no composition) and a lazy restricted reader (branching cost per column for ≤ 5 bytes saved). Existing pinned centered windows carry over as `centered()` tests. `x` treated as accepted (Alex did not object). Plan `05_execution_plan_v1.1.md` supersedes `04`: commits C1 renames, C2 text layer (`ScreenText`, `_ColumnReader` + `skip`, `centered`, direct `_draw_text`, `_center_window` removed), C3 `show_*`, C4 `x` + `render_image`, C5 text split, C6 `scroll_image`, C7 docs/G3, C8 stage scripts (Stage 2 extended to ≈ 25 steps), C9 device pass. The separate note `ai-notes/2026-10-19_centered-text-frame/` is superseded in effect (only `skip` + buffer-free drawing survive); asked Alex to mark it. Open: confirm `x`, `column_count_wider_than` fate, `centered` as function vs method, Phase 0 commit.

**2026-10-19 later still — Alex settled the five open items (plan 05 now D1–D19, no code yet).** `x` confirmed (D12); `column_count_wider_than` **kept** as student-facing "does it fit?" probe to choose `show_*` vs `scroll_*` (D17); `centered` free function only (D18); `centered-text-frame` note marked superseded (D19; only `skip` + `_draw_text` survive, folded into plan §§ 2.6–2.7; INDEX.md files updated); **git (D16): the agent commits in coarse milestones** — M0 baseline (staged display work only; unrelated files listed first), M1 = C1–C3, M2 = C4–C6, M3 = C7–C8; never push / rewrite / `git add -A`. His message is not an explicit execution go-ahead → waiting for it. Directive recorded: coarse commits at milestones `[project:circuitpython-exp16-planetx]`, goal = reviewable history without per-step noise; first reinforcement = 0 (experimental).

execution authorized 2026-10-19 by Alex

**2026-10-19 — M1 committed `415340a` on `display-verb-grid` (C1–C3). Host pytest 275 passed (baseline on `894a733` was 240; no M0 commit).** C1 renames. C2 `ScreenText` / `centered()` / left-aligned text; `code_stage2.py` feeder call sites retargeted so the deleted class is not imported. C3 keyword-only `duration_ms` + blank for pattern/icon/arrow/image/filled. `x` and the text `scroll_*` split are M2. Stage scripts still pass `interval_ms` until C8. Not on UID `0740D10F1BE9`. Unverified: narrow-glyph look, marquee vs pan, `centered` / explicit-`x` cost, keyword-only error wording on CP 10.3.0. Progress: `ai-notes/2026-10-17_display-api-uniformity/PROGRESS.md`. `lib/buttons.py` left uncommitted.


## 2026-10-20 — per-switch `run` made private (Alex's call)

`_Switch.run` → `_Switch._run`; public `Button.run()` wraps it (same pattern as `deinit` / `_deinit`). `OnboardButtons.run` and `PlanetXButtonSensor.run` gather `_run()`. Reason: `_run`'s `finally` deinitializes its switch, so `buttons.button_a.run()` alone could leave a pair half deinitialized, and running a switch twice would raise inside the pair's `gather`. Docstrings: A/B and C/D now "no `run` or `deinit`". `tests/test_public_names.py` asserts `_Switch` has `_run` and no `run`. Host pytest 283 passed (from `tests/`). Uncommitted, not on the board. Files: exp16 `lib/buttons.py`, `lib/planetx/button.py`, `tests/test_public_names.py`.

**Same day — `event_queue=` off the public signatures.** `_Switch.__init__(pin)` (pin required); test seam is `_Switch._from_queue(queue)` (`cls.__new__` + `_init_state`, so a subclass `__init__` is skipped), matching `_from_buttons` on the pairs. `PlanetXCrashSensor.__init__(*, port: Port)` (required; was `ValueError("port= is required")`, now Python's `TypeError`). Tests: call sites → `._from_queue(...)`; `test_button_requires_pin` expects `TypeError` and that `Button(event_queue=…)` is rejected. Host pytest 283 passed. Applies CODING_PRINCIPLES *A test substitution stays off the user-facing signature* (2nd application). Flagged to Alex, not changed: `Button.deinit` docstring says "Both pins … `buttons.deinit()`" (pair wording on a single button).

## 2026-11-06 — re-entry catch-up; host-testability of `keypad` / `board` imports surveyed (no code change)

**State found:** branch `display-verb-grid` equals `origin/display-verb-grid`; Exp16 tree clean; host pytest **283 passed** (from `tests/`); buttons refactor committed `61ff450` (2026-10-31); display API verb grid at M1 (`415340a`), M2 (C4–C6) and M3 (C7–C9) not started; nothing run on the board since 2026-09-13. **Risk noted:** `code_stage2.py` still calls `show_pattern` / `show_icon` / `show_arrow` / `show_string` / `show_image` with `interval_ms=`; M1 made keyword-only `duration_ms` required for the non-text `show_*` calls, so the script should fail until C8 (not run, from grep).

**Discussion (Alex asked, no action taken):** why `buttons.py` line 130 `import asyncio` is module-level (hot-path `_on_event`), and whether the call-time imports of `keypad` (line 168) and `board` (line 399) are a testability hack. Options examined: lazy import (current), conftest stub, inject the scanner into `_Switch`, split `_Switch` into a hardware-free module, `MagicMock`. Pros/cons, this venv's Blinka facts and prior art: `concepts/tooling.md` § *Host-testing code that imports board-only modules*. **Decision:** not worth the time; leave as is.

**Corrections (mine):** I first said `_bind_scanner` and the `board` branch were never exercised on the host and that wrappers were untested; `tests/test_buttons.py` (≈ lines 525–800) already stubs `keypad` per test via `sys.modules` and covers rollback, single pin release and `Keys` wiring (also `PlanetXCrashSensor`). Only the default `board.BUTTON_A/B` branch is untested. The `_bind_scanner` docstring ("tests … never call `_bind_scanner`") is stale; not edited.

## 2026-11-06 evening — `buttons.py` module-level `board` / `keypad`; tests updated (uncommitted, not on the board)

**Change (Alex approved option F after the survey):** `lib/buttons.py` has no function-level imports left. Header: `import sys`; `board` and `keypad` are imported when `sys.implementation.name == "circuitpython"`, else both are `None`; `_print_exception` is `sys.print_exception` on the board and `traceback.print_exception` in the test environment (`ImportError` fallback). `_bind_scanner` and `OnboardButtons.__init__` (default-pin branch) start with `assert <name> is not None, "... tests must replace buttons.<name>"`, so a test that forgets its fake gets a clear message. No `type: ignore` comments (the assert narrows the type for Pylance, Cursor's Pyright and mypy; chosen because Alex plans to try VS Code). Terminology in the file: "test environment" (not "host"/"build environment"); the stale `_bind_scanner` docstring was rewritten. Not yet verified: `sys.implementation.name == "circuitpython"` on UID `0740D10F1BE9`, that CP 10.3.0 resolves the new top-level imports (built-in `board` / `keypad`), and the `from sys import print_exception` path on the board.

**Tests:** `tests/test_buttons.py` swaps `monkeypatch.setitem(sys.modules, "keypad", …)` for `monkeypatch.setattr(buttons, "keypad", types.SimpleNamespace(Keys=Keys))` (helper `_install_fake_keypad`, also used by the crash-sensor wiring test); module-level `import buttons`; docstring updated. Two new tests: `test_onboard_default_pins_come_from_board` (default and mixed explicit pins) and `test_unreplaced_keypad_and_board_fail_with_a_clear_message`. `tests/README.md` gained a short note on the seam. Host pytest **285 passed** (283 before; +2). Files: `lib/buttons.py`, `tests/test_buttons.py`, `tests/README.md`.

**Process note:** between the first edit and the test update, 5 tests failed on purpose (they used the old `sys.modules` fake); Alex wanted the business-logic diff first to judge blast radius. Not committed.

**Same evening — pattern F extended to `lib/planetx/` (business logic only; uncommitted, not on the board).** `button.py` (`import asyncio` to module level), `motor.py` (`asyncio` x3 to module level; `busio` as `None`-off-device with an assert in `_ensure_bus`; `from .ports import I2C` to the top), `light.py` (`analogio`), `neopixel.py` (`neopixel`, the firmware driver, not the module itself), `ports.py` (`board` as `None`-off-device; the constructors now `if board is None: return` instead of relying on Blinka's `board` raising `ImportError`). No function-level imports remain in `lib/` except docstring examples. Host pytest **285 passed** with no test change (planetx tests use hooks `reader=`, `pixels=`, `bus=` and never touch these names). Not changed, same fragility: `lib/display/__init__.py` line ~51 `import board  # presence check` still relies on Blinka's `board` failing in this venv (`_HAS_HARDWARE`). Unverified on the board: `import neopixel` at import time inside `planetx/neopixel.py` resolves to the firmware module (call-time form behaved the same way); `sys.implementation.name == "circuitpython"`.

**Same evening — downstream tests for the `lib/planetx/` seams (Alex: "apply all downstream updates").** `tests/test_planetx_drivers.py`: `test_light_sensor_reads_the_analog_pin` (fake `analogio`; also `deinit`), `test_ring_builds_the_firmware_neopixel_on_the_second_wire` (fake `neopixel`; args `("digital", 8, 0.20, False)`), `test_motor_opens_the_shared_i2c_bus_once` (fake `busio` + fake `motor.I2C` pins; 100 kHz; one bus, two frames), `test_unreplaced_hardware_modules_fail_with_a_clear_message` (assert text per module). `tests/test_planetx_ports.py`: `test_ports_without_board_are_pinless`, `test_ports_bind_the_board_pins_when_board_is_present` (fake `board`; `Port` and `I2CBus` binding, previously untested). Targets are patched by string, e.g. `monkeypatch.setattr("planetx.light.analogio", fake)`. `tests/README.md` seam paragraph now covers `lib/planetx/`. Host pytest **291 passed** (285 + 6). The old hook-only routes (`reader=`, `pixels=`, `bus=`) are unchanged. Still uncommitted, not on the board.

**Same evening — `lib/display/__init__.py` hardware gate no longer imports `board`.** `_HAS_HARDWARE = sys.implementation.name == "circuitpython"` replaces `try: import board / except ImportError`. Reason: the gate decides whether `from .core import …` runs, and the old check was only correct while Blinka's `board` failed in this venv; with a working Blinka the test environment would have looked like hardware and broken `import display`. `tests/conftest.py` docstring updated; no test change (`test_no_board_core.py` still asserts `_HAS_HARDWARE is False` and `board` not in `sys.modules`). Host pytest **291 passed**. Unverified on the board (same `sys.implementation.name` assumption). Exp14's `lib/display/__init__.py` has the same old pattern (line ~48), not touched. No function-level imports or `board`-presence checks remain in Exp16 `lib/`.

## 2026-11-06 late — docstring review of `planetx/button.py`; `from __future__ import annotations` removed (uncommitted)

**Docs:** `button.py` module/class/`__init__`/`deinit` docstrings: typos and wording fixed ("keep running" instead of "in the background"; queue-overflow note; "releases the two GPIO pins", not "the port"; pin wording "pass `board.IO13`, not the integer 13"). `ports.py` `Port` docstring typos fixed.

**Finding `[project:circuitpython-exp16-planetx]` (evidence-supported, host pytest):** `from __future__ import annotations` is not needed on CircuitPython (annotations are ignored) but IS needed on host CPython ≤3.13 for self-referencing return types; removing it gave `NameError` at collection. Fix applied: removed from `buttons.py` and `planetx/{button,ports,motor,light,neopixel,crash}.py`, quoted the two forward refs (`-> "PlanetXButtonSensor"`, `-> "OnboardButtons"`). Host pytest 291 passed on 3.13 (3.14 hides this via lazy annotations). `lib/display/core.py` still has the import (not touched). My earlier "isn't needed" claim was incomplete (tests run on CPython).

**Decision (Alex agreed):** off-device `Port.pins` `AttributeError` stays undocumented in student docstrings; `tests/README.md` already covers pin-less ports.

## 2026-11-06 — `_draw_text` micro-optimizations; branch-coverage test queued for C4

Re-entry session. `lib/display/core.py` `_draw_text`: per-column `if col < start` replaced by two stepped `range` loops (`split = start * HEIGHT`; `x_base` is the loop variable); `None` column handled as `col_byte = reader.next_column(); if col_byte is None: col_byte = 0`; `WIDTH if x > WIDTH else x` kept (comment: not `min`, builtin call costs more on the MCU VM). Host pytest 291 passed. Uncommitted; not on the board; no timing measured. **Gap found:** both callers pass `x=0`, so the `x < 0`, `0 < x < WIDTH` and `x > WIDTH` branches have no test (a one-off /tmp comparison showed 0 mismatches over 276 combinations, not in repo). Queued in exp16 `ai-notes/2026-10-17_display-api-uniformity/05_execution_plan_v1.1.md` § 6.3 and the C4 done-when; also § 2.7 notes the as-built loops. Stage scripts still call `interval_ms=` on `show_*` (broken until C8).

**Same evening — `_render_ring_window` split + code-size research.** Ring window now two loops (`range(read_head, WIDTH)` then `range(read_head)`), inner pixel loop duplicated on purpose; docstring updated; host pytest 291 passed; uncommitted, not on the board. Alex asked whether longer specialized code costs flash or interpretation time. Researched and measured; result recorded in `concepts/circuitpython-runtime.md` § *Cost of extra (duplicated / specialized) code: bytes, not cycles* (+61 bytes of `.mpy` for both edits; `.mpy` is copied to RAM at import; no per-iteration cost for unexecuted code). Open: time `import display` as `.py` vs `.mpy` on the board.

## 2026-11-07 — re-entry catch-up; display type hints (uncommitted, not on the board)

Catch-up after a break: tree clean at `61ff450` (buttons refactor), branch `display-verb-grid` == origin; M1 (`415340a`) done, **M2 (C4–C6) and M3 not started**. Stage scripts still pass `interval_ms` to `show_*` and will fail until C8. Host pytest 283 at start.

Edits (host pytest **309 passed**): `text_layout.py` `centered`, `_reader_for`, `_wider_than` typed `str | int | float | ScreenText`; `centered` drops `src` (reuses `content`). `core.py`: `render_number` / `show_number` `n: int | float`; `render_string` docstring lists only `str | ScreenText`; `_draw_text(reader: _ColumnReader | _FixedColumnReader, …)` (types imported under the `try/except ImportError` block); `repeat_until_cancelled(callback: Callable[[], Awaitable[None] | None], …)`. New test `test_str_of_a_number_has_no_tofu_in_the_shipped_font` (`tests/test_text_layout.py`): `0, -7, 3.14, -0.5, 1e-05, 1.5e20, 1e16, nan, ±inf, True` produce no tofu glyph. Alex: `nan` / `inf` drawn as text is fine, not documented in the API; `bool` stays accepted and unspecified.

Plan `05_execution_plan_v1.1.md` (gitignored): C5 row gained "fix `render_number` docstring (→ `scroll_number`)" and "delete `_wider_than` if no caller"; new § Cleanup options: removing `_reader_for` / `_wider_than` (inline `ScreenText(str(text))`, one extra object per plain-`str` call) **parked — keep, watch call sites**. Directive recorded: `CODING_PRINCIPLES.md` *Type hints name the accepted types* (experimental, 0 reinforcements).

## 2026-11-07 — `Image` / `Icon` constructors take the pattern (option B, Alex)

`Image(pattern, color=WHITE)` and `Icon(pattern)` replace `Image.create` / `Icon.create` (removed). Raw form is private: `Image._from_encoded(data, width, multi, color)`, `Icon._from_columns(data)` (same convention as `ScreenText._from_columns`, `_from_buttons`, `_from_queue`). `clone`, `Emojis`/`Arrows`, tests and stage scripts retargeted; docstrings updated. New test `test_image_and_icon_are_built_from_a_pattern_only`. Host pytest 311 passed (from `tests/`). Not on the board. Not changed: `color` still accepts a dict or a tuple (possible `palette=` split, offered). Working tree also holds Alex's own uncommitted edits (`__init__.py`, `geometry.py`, `text_layout.py`, three test files) — not part of this change.

**Same night — `columns` made private (Alex).** `Image.columns` deleted (tests read `_data`); `Icon.columns` → `Icon._columns` (read by `Display.render_icon` / `render_arrow`). `Image.width` / `height` kept. `_from_encoded` / `_from_columns` names kept (Alex: no rename). Host pytest 311 passed.

## 2026-11-08 — type-hint pass over `lib/` (Alex)

Policy applied: a parameter that the code deliberately truncates with `int()` is hinted `int | float` (all `*_ms` / `sleep_between_ms` on `Display` methods, `_check_ms`, `_sleep_pollable`, `Image._scroll_image`); `int` stays where a float is not meant (`step`, `offset`, `x`, `poll_ms`). Added: `_iter_pattern_rows -> Iterator[str]`, `_write_column` param types, `Image._from_encoded` data type, buttons (`Pin`, `keypad.EventQueue`, `Self`, `_make_buttons -> tuple[_Switch, _Switch]`), planetx (`Port.p_numbers: tuple[int, int]`, `I2CBus.pins`, `hsl -> tuple[int, int, int]`, `fill`/`set_pixel` colors, `reader: Callable[[], int] | None`, `_fill` / `firmware_degrees_from` buffers, `bus: Any` test hook). `from __future__ import annotations` + a typing-guarded `microcontroller.Pin` import added to `buttons.py`, `planetx/{ports,button,neopixel,light,motor}.py` (same mechanism `core.py` / `text_layout.py` already use on the board; **not run on the board**). Checked with mypy 2.4.1 + `circuitpython-stubs` in the gitignored `ai-notes/2026-11-08_type-hints/` (baseline 57 findings, now 42; zero untyped defs left). Remaining findings: CircuitPython-only names (`asyncio.sleep_ms`, `board.NEOPIXEL`, `sys.print_exception`), attributes initialised to `None` (`_queue`, `_keys`, `_pressed`, `_released`, `ScreenText._columns` / `_width`, `light._adc`), `Image._data` bytes-or-tuple selected by `_multi`, `centered` reading `next_column()` (documented fail-loud). Not applied: class-level attribute annotations (no on-device precedent) and an `RGB` alias (must live in the typing guard). Host pytest 311 passed.

**2026-11-08 later — `_check_ms(method, param, value)` (Alex).** Message format `show_image(): duration_ms must be >= 0, got -5`; Alex's one-string `name` argument split into `method` + `param` (they are methods of `Display`; `_check_ms` itself is a module function). `show_string` and `repeat_until_cancelled` now use it (negative check first, then one `int()`); `pause` keeps its inline check on purpose (a developer comment says why: `_sleep_pollable` already truncates, so `_check_ms` would convert twice) and uses the same message format. Delegating methods name the inner method (`show_arrow` → `show_icon`, `show_number` → `show_string`). New parametrized test `test_negative_time_error_names_method_and_parameter`. Host pytest 318 passed. `scroll_image` still clamps a negative (C6).

**2026-11-08 later — color type aliases in `core.py` (Alex).** `RGBcolor = tuple[int, int, int]` and `ColorDict = dict[str, RGBcolor]` (CapWords per PEP 8; first built lowercase, renamed same night) defined inside the typing-guarded `try` block (never run on CircuitPython). The two-option form is spelled `RGBcolor | ColorDict` (`Image`, `render_pattern`, `show_pattern`, `_write_pattern_on_the_fly`). 25 occurrences replaced; `planetx/neopixel.py` left inline. Host pytest 318 passed; mypy unchanged (42, no alias findings). Not on the board.

**2026-11-08 later — `_write_column` used at the remaining byte-driven sites (Alex, option A).** `_render_ring_window` (two loops) and the mono branch of `Image._render_window` now call `_write_column`, so the bit-0-is-top mapping is written once. Multi-colour per-pixel loop and the blank-column loops stay inline (no bit test). Cost is one call per column (5 per frame), **unmeasured on the board**; a board benchmark of helper vs inline is the tie-breaker if it ever matters. Host pytest 318 passed.

**2026-11-08 later — `show_arrow` inlined (Alex).** `show_arrow` no longer delegates to `show_icon`; it calls `_check_ms("show_arrow", …)`, `render_arrow`, `_hold_then_blank` itself, so a negative duration names `show_arrow()` (supersedes the "show_arrow → show_icon" note above). Test case `show_arrow` added to the negative-time parametrization. Host pytest 319 passed. `show_number` still delegates to `show_string` (error names `show_string`). Also: `_hold_then_blank` name kept (Alex); its docstring rewrite proposed, not yet applied.

**2026-11-08 later — no "same as X" docstring pointers (Alex).** `show_arrow` and `show_pattern` docstrings now restate their contract (duration rules, ValueError, pattern/color rules) instead of pointing to `show_icon` / `render_pattern`. Reinforces `CODING_PRINCIPLES.md` *docstrings self-contained* (2→3). Host pytest 319 passed.

## 2026-11-08 — records closed for M1 handover (no code change)

Alex judged M1 final ("happy with status and polishings") and asked for the records before M2 starts in another chat. Verified: tree clean at `14af8fa`, host pytest 319 passed (from `tests/`). Updated: `CONTEXT.md` § Resumption point (new top entry: public API now, carried-into-M2 items, hazards, unverified list) + headline test count; roster row in `projects/_INDEX.md`; central `SESSION_LOG.md` status pointer; exp16 `ai-notes/.../PROGRESS.md`. Also this session: removed an AI "visibility test" comment from the end of `lib/display/core.py` (Alex's request). M2 not engaged.

**2026-11-08 later — M2 handoff written (Alex).** `ai-notes/2026-10-17_display-api-uniformity/06_m2_handoff_refinements.md` (Exp16 repo, gitignored): tree state (clean-up uncommitted; commit separately before M2), renamed constructors/accessors, error-naming rule (no delegation that changes the method named in the error; `show_number` and `scroll_image` to fix in C5/C6), docstring conventions (self-contained, no "keyword-only", hold sentences, 110–130 cols pending Alex's confirmation), type-hint rules, test notes, open items. No M2 work started. Also this session: `deinit` docstring reflowed; `_hold_then_blank` docstring rewrite proposed, not applied; test renamed `test_show_requires_duration_by_name`; README signatures lost the bare `*`.

**2026-11-08 later — `_hold_then_blank` docstring rewrite applied (Alex).** Token-based wording; says the caller already took over. Host pytest 319 passed.

## 2026-11-07/08 — late refinements and M2 handoff (no M2 code)

Alex's refinements after the type-hint pass (all host-green, later committed by Alex as `14af8fa` / `a1d0fc7`): `repeat_until_cancelled` docstring reworked (opening says "the task executing ``repeat_until_cancelled``"; display takeover does not stop it; code-first `say_hello` sample, no wrong-form sample; rest paragraph states start-to-start time = callback time + rest, and that `0` still gives other ready tasks one turn). `centered()` lost its two `None` guards (a width/glyph mismatch now raises `TypeError` instead of a quietly shortened picture); new `test_every_character_has_width_equal_to_its_glyph_length` pins `FONT.width == len(FONT.glyph)` over the whole ASCII table. `geometry.xy_to_index` documented as tests/reference only; hot paths inline `lut[x_base + y]`, compute `x * HEIGHT` once per column, and use a running `x_base += HEIGHT` over columns. Findings: `ScreenText._from_columns` is production code (only caller `centered`); `xy_to_index` has no `lib/` caller (kept, Exp14 parity); the three `_ColumnReader | _FixedColumnReader` annotations stay unaliased (alias must live in the guarded `try:` block).

Alex authorized starting M2 in a new session and asked me to merge my recommendations into `ai-notes/2026-10-17_display-api-uniformity/06_m2_handoff_refinements.md` (written by another session). Merged: corrected its § 0 (clean-up now committed; host baseline 319 verified), added audience/sample/annotation rules (§ 3 points 8–10), annotation bullet (§ 4), hot-path conventions (§ 4a), decisions to preserve (§ 4b), stale-wording table for C5 (§ 4c), extra "do not" items, provenance. No M2 work started in this session.
