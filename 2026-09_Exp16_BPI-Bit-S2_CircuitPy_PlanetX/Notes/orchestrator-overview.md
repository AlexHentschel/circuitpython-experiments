# Orchestrator overview: Exp16 pre-release (2026-12-30)

**Audience:** a cold orchestrator AI with this persona and file access. It overviews parallel chats and consolidates status. It does not execute the work unless Alex asks.
**Date:** 2026-12-30, after commit `f5ecc26`, board runs 34 to 42, and Alex's release-gate statement.
**Say** CircuitPython, never MicroPython. Alex commits. Do not commit. Do not delete or untrack files without a per-file grant.

This note is the durable status map. Detail lives in the files named below. If a local gitignored working store disagrees with `Notes/` or the deployment ledger, the ledger and `Notes/` win.

## Boot (read in this order)

1. Persona `projects/circuitpython-exp16-planetx/SESSION_LOG.md`: the 2026-12-30 entries, newest first.
2. Persona `CONTEXT.md` § Resumption point (the § Headline is older than the motor work).
3. This file.
4. `Notes/hardware/EF05071_speed-and-arrival-log.md` § Status and how to resume, and ledger rows 34 to 42.
5. `Notes/motor-turn-after-arrival-hang.md` if the task is the hang bug.
6. `Notes/motor-review-todo.md` and `Notes/library-review-todo.md`.
7. `Notes/l2-l3-execution-plan.md`, `Notes/l2-l3-board-check.md`, `Notes/gpio-wire-occupancy.md`.
8. `Notes/test-coverage-gap-analysis.md` and `Notes/test-redundancy-analysis.md`.

Verify before reporting: `git log -5`, `git status`, host suite count. Host tests: `<path-to-venv>/bin/pytest` from the experiment root. Never `python -m pytest`. Never two suite copies at once.

## Pin (verify; do not assume)

| Item | Value at writing |
|---|---|
| Branch | `alex/coding-tutor-planning` |
| HEAD | `5aa4cb3` (2026-12-31: motor review closed, turn-hang fix committed) |
| Host suite | **1682 passed** (2026-12-31; the 13 newest tests, for `code_stage4i.py` and `code_gpio_adapter.py`, are uncommitted) |
| Board | UID `0740D10F1BE9`, CircuitPython 10.3.0. Last motor set: runs 43 to 50 (the turn-hang fix). Rig now on Nezha V 1.0.2 (V 1.0.3 in runs 43 to 46). Library on the board: the `.mpy` tree of `5aa4cb3` (run 50); later changes to `motor.py` are comments only. |
| Deployments | 52 of 58 granted used (Alex granted 10 more on 2026-12-30) |
| Uncommitted | persist-pass notes and persona memory after `f5ecc26`. CodingTutor dirty files are a different project. `.vscode/cpfiles.txt` is Alex's; leave it. |

## What has been done (broad strokes)

1. **Display and buttons.** Async 5×5 library and async buttons, confirmed on the board. Display review finished 2026-11-20; display audit closed 2026-11-22.
2. **PlanetX drivers.** Light, crash, button, ring, motor, ports, I2C. Hardware notes: `Notes/hardware/`.
3. **Motor hardware study.** Zero-read bug, pacing, speed limit, arrival. Digest: `Notes/hardware/EF05071_smart-brick-motor.md`. Ledger: `Notes/hardware/EF05071_speed-and-arrival-log.md`.
4. **Library review.** Alex, 2026-12-30: library review essentially completed, including `motor.py` and `neopixel.py`. Do not reopen those reviews unless he asks.
5. **Host tests.** Coverage and redundancy analyses; safe missing tests added; L2/L3 wrong-port and occupancy tests added. Suite 1653.
6. **L2/L3 and deinit, committed `f5ecc26`.** GPIO drivers refuse a non-`Port` and a second object on the same J1–J4 jack. Occupancy is packed S1/S2 bits. `deinit` logs a hardware error, finishes cleanup, and returns.
7. **Pre-release board set, in progress.** V 1.0.2: runs 34 to 39. Stress can still show a real stray zero; the zero-angle retry stays (Alex). V 1.0.3: run 40 stress PASS, 0 stray zeros; run 41 E9 FAIL; run 42 reproduced a `turn` hang after an arrived fast short move (7 of 40). Hang record: `Notes/motor-turn-after-arrival-hang.md`.

## Pre-release pending work

Release gate (Alex, 2026-12-30): (1) library review essentially completed; (2) stress tests pass without flags and without additionally discovered risks.

| ID | Item | State | Priority | Who |
|---|---|---|---|---|
| P1 | Turn-after-arrival hang | Closed: B plus C passed board runs 43 to 50 on both Nezhas (run 50: the committed tree `5aa4cb3`, E15 and E9 PASS on V 1.0.2); committed 2026-12-31. Detail: `Notes/motor-turn-after-arrival-hang.md`. | Closed | None |
| P2 | Pre-release board set | Done (runs 34 to 50). After the hang fix: V 1.0.3 runs 43 to 46 (E15 40 of 40, library checks, stress with 1 stray zero, small moves PASS); V 1.0.2 runs 47 to 49 (E15 40 of 40, library checks, stress with 0 stray zeros, small moves PASS); run 50 the committed tree; run 51 the pad check of the GPIO adapter; run 52 the held-shaft steps (stopped by Alex). 6 deployments left. | Closed | None |
| P3 | Zero-angle retry | Stays for the release (Alex, 2026-12-30). Drop only after a clean stress gate and his OK. | Closed for this release | Do not drop |
| P4 | L2/L3 board check | Done 2026-12-30 (board run 43 sitting): all 7 checks pass. `Notes/l2-l3-board-check.md`. | Closed | None |
| P5 | L5 `average_lux(70)` timing | Done 2026-12-30: 67 to 73 ms (`Notes/hardware/EF05001_light-sensor.md`). | Closed | None |
| P6 | L4 `Token.is_expired` docstring | Open wording. Code expires completed tokens too. | Medium | Alex reviews wording |
| P7 | Persist-pass notes | Status files updated after `f5ecc26`, not committed. | Medium | Alex commits |
| P8 | Stage 5; switch lanes; `set_rotation` redraw | Later milestone unless Alex reorders. | After motor pre-release | Board watching |
| P9 | Per-wire student API | Occupancy bits exist; drivers still claim the whole jack. | Later | Not this release unless asked |
| P10 | Parked motor options | The wait-without-limit item (T11.5) is closed by the hang fix (P1, D-ZR42). Other deferred options stay parked. | Only P1 | Do not start the rest |

## Recommended order

1. **P1** hang fix, after Alex says apply. Do not start a second board chat.
2. **P2** re-run the board set on the fixed library, both Nezhas.
3. **P4** L2/L3 board check on a sitting that deploys `f5ecc26` (can share a sitting with P2 if the library is already that tree).
4. **P6** wording, and **P5** if the board sitting has time.
5. **P7** commit when Alex asks.
6. Leave P3 closed, P8 later, P9 later, P10 parked except the hang.

## Parallel chats and file ownership

| Chat | Owns | Must not |
|---|---|---|
| Board-set executor | Board, `code_stage4c.py` / `4e.py` / `4j.py`, hardware ledger and logs | Edit coverage records; run a second board session |
| Hang-fix library chat | `motor.py` hang fix after Alex's apply; matching tests | Deploy without a grant; start while the board chat is writing `motor.py` |
| Library L1 to L5 | `light.py`, `crash.py`, `neopixel.py` / `leds.py` docstrings, matching tests | Start while another chat is editing those tests |
| Orchestrator | This overview, status consolidation, conflict flags | Edit library or tests; touch the board; commit |
| CodingTutor | Tutor drafts and skills | Edit Exp16 `lib/` |

Shared files: `Notes/motor-review-todo.md`, `Notes/library-review-todo.md`, persona `SESSION_LOG.md`. Re-read before editing. Add an entry; do not rewrite another chat's entry.

## Questions still open

1. Apply the hang fix (B plus C), and which of the two refinements?
2. Does the first release wait for the L2/L3 board check?
3. Commit the persist-pass notes now, or after the board set?

## Cross-references

- Hang bug: `Notes/motor-turn-after-arrival-hang.md`
- Motor open work: `Notes/motor-review-todo.md`
- Other libraries: `Notes/library-review-todo.md`
- L2/L3: `Notes/l2-l3-execution-plan.md`, `Notes/l2-l3-board-check.md`, `Notes/gpio-wire-occupancy.md`
- Board ledger: `Notes/hardware/EF05071_speed-and-arrival-log.md`
- Persona resumption: `CONTEXT.md` § Resumption point
