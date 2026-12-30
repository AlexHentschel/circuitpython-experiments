# Orchestrator overview: Exp16 pre-release (2026-12-30)

**Audience:** a cold orchestrator AI with this persona and file access. It overviews parallel chats and consolidates status. It does not execute the work unless Alex asks.
**Date:** 2026-12-30, after the host-test coverage pass, run 35, and Alex's release-gate statement.
**Say** CircuitPython, never MicroPython. Alex commits. Do not commit. Do not delete or untrack files without a per-file grant.

This note is the durable status map. Detail lives in the files named in each row. If a local gitignored working store disagrees with `Notes/` or the deployment ledger, the ledger and `Notes/` win.

## Boot (read in this order)

1. Persona `projects/circuitpython-exp16-planetx/SESSION_LOG.md`: the 2026-12-30 entries, newest first.
2. Persona `CONTEXT.md` § Resumption point (the § Headline is older than the motor work).
3. This file.
4. `Notes/hardware/EF05071_speed-and-arrival-log.md` § Status and how to resume, and the latest ledger rows.
5. `Notes/motor-review-todo.md` (open motor work) and `Notes/library-review-todo.md` (L1 to L4).
6. `Notes/test-coverage-gap-analysis.md` and `Notes/test-redundancy-analysis.md`.
7. If the task is L2 or L3: `Notes/l2-l3-execution-plan.md` (do not execute until Alex says apply). Board check after that apply: `Notes/l2-l3-board-check.md`. Later per-wire occupancy: `Notes/gpio-wire-occupancy.md`.

Verify before reporting: `git log -5`, `git status`, host suite count. Host tests: `<path-to-venv>/bin/pytest -q tests` from the experiment root. Never `python -m pytest`. Never two suite copies at once.

## Pin (verify; do not assume)

| Item | Value at writing |
|---|---|
| Branch | `alex/coding-tutor-planning` |
| HEAD | `a70e0ee22f276cdb472318c0d7f9f7130dcdbcb7` |
| `lib/` | clean; `lib/planetx/motor.py` SHA-256 `4841139cb968381e95813fb146de0d29e454248e7971035241f6023a641f70c7` |
| Host suite | **1635 passed** after the coverage-gap tests (analysis pin was 1622) |
| Board | UID `0740D10F1BE9`, CircuitPython 10.3.0; last run 35 on Nezha V 1.0.2 (`code_stage4c.py` all PASS, library as `.mpy`) |
| Deployments | 35 of 48 granted used |
| Uncommitted | notes, READMEs, four test files, persona memory. `.vscode/cpfiles.txt` is Alex's; leave it. |

## What has been done (broad strokes)

1. **Display and buttons.** Async 5×5 library and async buttons, confirmed on the board. Display review finished 2026-11-20; display audit closed 2026-11-22.
2. **PlanetX drivers.** Light, crash, button, ring, motor, ports, I2C. Hardware notes live under `Notes/hardware/`.
3. **Motor hardware study.** The Nezha controller can stick in a zero-read state unless frames are paced. Ledger runs 1 to 34. Digest: `Notes/hardware/EF05071_smart-brick-motor.md`.
4. **Library review.** Alex, 2026-12-30: he has reviewed the library code and is happy with the student-facing API and the library design; that review gate is essentially completed. `motor.py` review closed the same day. `neopixel.py` review is already done (Alex, 2026-12-30). T9 and T10 closed as diminishing returns. T11.5 (a wait has no limit) stays locked on purpose.
5. **Host-test analyses of `a70e0ee`.** Independent coverage and redundancy passes. Records rewritten. No large redundancy. Display and strip: stop, diminishing returns.
6. **Safe missing tests added** the same day, after Alex asked. `go_zero` happy path, bad `turn` unit, and the other ranked loud error paths. Mutants that previously survived now fail. Library unchanged.
7. **Pre-release board set, ongoing.** Run 34 (`code_stage4e.py`, V 1.0.2): `RESULT STRESS PASS`, **3 stray zeros**. The retry-drop gate (D-ZR37: 0 stray zeros) is not met. Run 35 (`code_stage4c.py` E0 to E10, 7, 10, 12, 14, library as `.mpy`): all PASS, including E14's new steps. Remaining: `code_stage4j.py`, the V 1.0.3 set, and a clean stress run.

## Status table

Complexity is for a cold AI with this persona. Human time is Alex's time when the point cannot be closed from files and standing instructions alone.

| ID | Item | State | Priority | Cold-AI autonomous? | Complexity / risk | Human time if AI cannot close it |
|---|---|---|---|---|---|---|
| O1 | Commit the uncommitted tree | Open. Alex commits. | High: work is otherwise only on disk | No | Low technical risk. Mixing unrelated dirty files (CodingTutor, hardware log) into one commit is the hazard. | 10 to 20 min to review the test and note diffs and commit in batches of his choosing. |
| O2 | Pre-release board set on the final library | Ongoing (Alex, 2026-12-30). Run 34 stress PASS with 3 stray zeros. Run 35 `code_stage4c.py` all PASS on `.mpy`. Still open: `code_stage4j.py`, V 1.0.3, a stress run without flags. | **Highest remaining release gate** | Partial. The board chat owns this. AI deploys only with a remaining grant, one board chat, and Alex present for power cycles and the Nezha swap. | High. Wrong Nezha, skipped power cycle, or a second board chat corrupts evidence. Zero-read state: stop and ask Alex to power-cycle. | Hands-on time on the remaining runs (swap, power cycle, some button presses). |
| O3 | Stress-script stray-zero artefact | Waiting for Alex. Likely cause (`unverified`): after a power cycle motor 1 starts at count 0; a real 0 whose repeat comes after the shaft moved is counted as stray. Proposed change: turn both motors away from 0 in `_prepare`. | High, blocks O4 | No. Needs Alex's decision. After that, AI can edit `code_stage4e.py` and its host test. | Medium. A wrong counter change can hide a real stray zero. | 5 to 10 min to accept or reject the `_prepare` change. |
| O4 | Drop the zero-angle retry (D-ZR37) | Not started. Gate: one stress run per Nezha with 0 stray zeros on the final library. | High, the only motor-todo item with a ship deadline | No until the gate is met **and** Alex says drop. Then AI can edit `motor.py`, tests, and the stress script. | High if dropped early: a real stray zero would reach student reads. | 5 min OK to drop; then board confirmation (part of O2). |
| O5 | L2 light sensor on I2C / motor port | Decided 2026-12-28 and reconfirmed 2026-12-30. Plan: `Notes/l2-l3-execution-plan.md`. Library apply still needs an explicit go-ahead. Today: `AttributeError`. Wanted: the same `ValueError` as J3/J4. | High among library fixes | Yes for the code and host tests, after Alex says apply. Do not pin today's `AttributeError`. | Low. Touches `light.py` and tests. A strict `isinstance(..., Port)` check requires replacing the light-test `SimpleNamespace` fakes. | 10 min review of the error text. |
| O6 | L3 crash sensor on I2C / motor port, plus GPIO occupancy | Type check decided 2026-12-28. Occupancy decided 2026-12-30: raise if J1–J4 already taken; same apply as O5. Today I2C constructs and binds SDA. Crash docstring example now uses J4. Board check: `Notes/l2-l3-board-check.md`. Later per-wire split: `Notes/gpio-wire-occupancy.md`. | High among library fixes | Yes after apply. Do not implement per-wire splitting. | Occupancy touches every GPIO driver and `deinit`. Crash inherits `Button.deinit`. | 10 min review. Board sitting after apply. |
| O7 | L1 `DarknessWatcher` docstring | Open. Example reads `is_dark()` before `run()` has awaited. | Medium | Draft yes; student wording needs Alex. | Low. Docstring only. | 5 to 10 min wording. |
| O8 | L4 LED `Token.is_expired` docstring | Open. Code expires completed tokens too. | Medium | Draft yes; wording needs Alex. | Low. Check display `Token` wording in the same pass. | 5 to 10 min. |
| O9 | `code_stage4c.py` `_allow_low_speeds` | Side finding: wrapper still passes a removed second argument. Valid speeds work; invalid speeds raise `TypeError` instead of `ValueError`. E11/E13 only. | Medium if those experiments re-run | Yes, small bench-script fix plus host smoke. | Low. Do not change library checks. | 2 min if he wants it before the next E11/E13 run. |
| O10 | `neopixel.py` review before stage 5 | **Done** (Alex, 2026-12-30). Do not reopen unless he asks. | Closed | n/a | n/a | None. |
| O11 | Stage 4 / Stage 5 scripts; switch lanes; `set_rotation` redraw | Older open threads. Stage 4 light and ring confirmed earlier; motor path moved on. Stage 5 not done. | After motor pre-release, unless Alex reorders | Partial. Scripts exist or can be drafted; board confirmation needs Alex. | Medium. Do not treat CONTEXT § Headline as current motor status. | Board watching time; Stage 5 is a separate milestone. |
| O12 | Board `deinit` check (2026-11-18) | Still open in CONTEXT. | Low unless release requires it | No. Needs the board. | Low. | One short board sitting. |
| O13 | CodingTutor T2 / T3 / T4 | T4 drafts updated 2026-12-30, no simulation run. T2/T3 not urgent. | Tutor project, not Exp16 release unless Alex says | Tutor chat, not this repo's motor chat. | Low for Exp16. | Tutor review later. |
| O14 | Deferred motor options | T11.5, pause per motor, controller gate step 2, homing state in the motor, signed speed, refuse-versus-wait during homing. | Parked | No. Do not start without a real trigger. | High if started as cleanup. | None now. |
| O15 | Housekeeping | `requirements.txt` versions do not match vendored `adafruit_ticks` / `asyncio`. Four `motor.py` comments over 160 characters: Alex accepted, no action. CONTEXT § Headline stale. Hardware-log "Next step" row still describes the pre-run-34 plan. | Low | Partial. AI can align stale status rows after Alex's OK. | Low. Do not "fix" accepted long comments. | 5 min if he wants the stale rows aligned. |
| O16 | Host-test coverage after later `lib/` edits | Current tests cover the analysis gaps except L2/L3. If O4 or O5/O6 change `lib/`, re-run the suite and add tests for the new errors. | After those edits | Yes | Low | None beyond reviewing the new tests. |

## Release gate (Alex, 2026-12-30)

The first release is gated by two things:

1. Alex has reviewed all library code and is happy with the student-facing API and the library design. He said this is essentially completed.
2. Stress tests pass without flags, and without additionally discovered risks.

On-board testing is already ongoing. Stage 5, CodingTutor T2/T3, and the parked motor options were not named as release gates. L2/L3 remain decided driver fixes; he did not say whether they still sit inside "happy with the design".

## Recommended order

1. **O2** continues in the board chat. One board chat only. Do not start a second board session.
2. **O3 then O4:** the 3 stray zeros of run 34 are a flag under the release gate. Decide the stress-script counter, re-run stress without flags, then drop the retry only with Alex's OK.
3. **O1** when Alex is ready: commit in his batches. He did not say whether to commit now or after the board set.
4. **O5 and O6** if they still count as unfinished design. A library chat may do them while the board chat is idle on those files. Do not edit `tests/` from two chats at once.
5. **O7, O8, O9** after that, or in the same library pass if Alex wants one wording review.
6. Leave O10 closed. Leave O11 as a later milestone unless Alex reorders. Leave O13 to the CodingTutor project. Leave O14 parked.

## Parallel chats and file ownership

| Chat | Owns | Must not |
|---|---|---|
| Board-set executor | Board, `code_stage4c.py` / `4e.py` / `4j.py`, hardware ledger and logs, later the retry drop in `motor.py` after Alex's OK | Edit coverage records; run a second board session |
| Coverage / tests (this line of work) | Host tests added 2026-12-30; `Notes/test-coverage-gap-analysis.md`; `Notes/test-redundancy-analysis.md` | Edit `lib/`; drop the retry |
| Library L1 to L4 | `light.py`, `crash.py`, `neopixel.py` / `leds.py` docstrings, matching tests | Start while another chat is editing those tests |
| Orchestrator | This overview, status consolidation, conflict flags | Edit library or tests; touch the board; commit |
| CodingTutor | Tutor drafts and skills | Edit Exp16 `lib/` |

Shared files: `Notes/motor-review-todo.md`, `Notes/library-review-todo.md`, persona `SESSION_LOG.md`. Re-read before editing. Add an entry; do not rewrite another chat's entry.

If O4 changes `motor.py` after the coverage pin, the coverage record needs a short addendum, not a silent reuse of the old hashes.

## Questions still open

1. Accept the stress-script change that keeps both counts away from 0 (O3)? Run 34's 3 stray zeros are a flag under the release gate.
2. Do L2/L3 still sit inside "happy with the design", or can they wait until after the first release?
3. Commit the current uncommitted tests and notes now, or after the board set?

## Cross-references

- Motor open work: `Notes/motor-review-todo.md`
- Other libraries: `Notes/library-review-todo.md`
- L2/L3 plan, board check, later per-wire occupancy: `Notes/l2-l3-execution-plan.md`, `Notes/l2-l3-board-check.md`, `Notes/gpio-wire-occupancy.md`
- Motor decisions: `Notes/motor-zero-read-fix-plan.md`
- Board ledger: `Notes/hardware/EF05071_speed-and-arrival-log.md`
- Coverage and redundancy: `Notes/test-coverage-gap-analysis.md`, `Notes/test-redundancy-analysis.md`
- How to run tests: `tests/README.md`
- Persona resumption: `CONTEXT.md` § Resumption point
