# Host-test functional coverage and edge-case analysis (Exp16)

**Audience:** a later AI session. Not a student document.
**Date:** 2026-12-27 (evening). Tests were **not** changed by this analysis.
**Question asked:** gaps in **functional** coverage or edge cases. Consult records of what was already decided to cover or not, and agreed business logic versus potential behavioural bugs or gaps in that logic.
**Companion:** `Notes/test-redundancy-analysis.md` (same day, morning): no large redundancy-driven bloat. This file is the gap side.
**Status of claims:** host probes and greps this evening are `evidence-supported`. Whether a missing test is worth adding is engineering judgement. Board-only behaviour stays `unverified` unless a CONCLUSIONS row already says otherwise.
**Find this record from:** experiment `README.md` § Further reading; `tests/README.md` § Analysis records; persona `CONTEXT.md` § Resumption point and entry-points table; persona `SESSION_LOG.md` entries dated 2026-12-27; `Notes/motor-review-todo.md` and `Notes/library-review-todo.md` (one-line pointers).

## Analysed tree (pin)

Same pin as the redundancy record. The analysis is of the **working tree**, not of commit `f14014f` alone. After these notes are committed, HEAD moves; the analysed library and tests are still the hashes in the redundancy record. Full hash table: `Notes/test-redundancy-analysis.md` § Analysed tree (pin). Summary:

| Item | Value |
|---|---|
| Branch | `alex/coding-tutor-planning` |
| HEAD | `f14014fdae5cc7b7094e4a2c4c7d3f47c2305311` (`f14014f`) |
| Dirty for this analysis | `lib/planetx/motor.py` SHA-256 `7cb449b97268a2228fe5249615df876df1914bbe31a7bce90c26314201680c96`; motor tests `tests/test_planetx_drivers.py`, `tests/test_planetx_i2c.py`, `tests/test_planetx_zero_read_gate.py` (hashes in the redundancy record) |
| Host | CPython 3.13.11, pytest 9.1.1, pytest-asyncio 1.4.0 |
| Suite | **1521 passed** in 43.90 s on this tree |
| Stale if | HEAD moves, or any hash in the redundancy record differs |

T11 / L2 / L3 were re-read against this dirty `motor.py` and the live `light.py` / `crash.py`, not against `a00cd0d` alone.

## Verdict

The host suite is dense on the contracts it already names (display verbs, strip tokens, motor pause rules, `go_home`). It is **not** missing a second copy of those matrices.

The real gaps are smaller and sharper:

1. **Public motor paths with no host test of the happy path:** `turn(..., unit=SECONDS)`, `go_zero()` as a move, `turn` of 3° or less, `go_to` with a forced direction when the shaft is already within half a degree.
2. **Known logic / docstring mismatches (T11, L2, L3)** that tests either miss or only partly lock. Several need a board check before anyone “fixes” them.
3. **Decided non-coverage** that a later session must not reopen as if it were a forgotten test (F5, F6, Unicode whitespace, brightness range, color tuples, display pin lock).

**Do not add tests in this pass.** Alex asked for analysis. Motor review is still his open thread.

## How this was judged

- Suite this evening: **1521 passed** in 43.90 s (`<venv>/bin/pytest -q tests`). Same collected count as the morning redundancy pass.
- Records read: `Notes/motor-review-todo.md` (T11), `Notes/library-review-todo.md` (L1–L4), `Notes/motor-zero-read-fix-plan.md` (decisions; student library does not try to detect the zero-read state), display audit `ai-notes/2026-11-20_display-audit/{findings,test-gaps}.md` (may vanish; durable summary in persona `CONCLUSIONS.md` and CONTEXT), CONCLUSIONS rows on `ticks_add`, Unicode `strip()`, F5/F6 history.
- Live code: `lib/planetx/motor.py` (`turn`, `go_to`, `go_zero`, `_wait_turned`, `_wait_seconds`, `_read_speed_count`), `light.py`, `crash.py`, `i2c.py`, `display/core.py` `_sleep_pollable`.
- Host probes (not committed): light/crash constructors on the wrong port kind; `average_lux` `pause_ms`; `lux()` after `deinit`; `go_zero`; `turn(..., unit=SECONDS)`; `turn(2)`; `go_to(45, CLOCKWISE)` from 45.3°; speed reply `0xFFFF`; `I2CDevice.readinto` success.

Reproduce a probe: install the `adafruit_ticks` stub from `tests/conftest.py`, put `lib/` and `tests/` on `sys.path`, then call the library. Do not use bare `python` without that stub (`import planetx` loads `neopixel`, which imports `adafruit_ticks`).

## Decided: do not treat these as missing tests

A later session that “closes coverage” must leave these alone unless Alex reopens them.

| Item | Decision | Where recorded | What the suite does now |
|---|---|---|---|
| Display `set_pixel` / `get_pixel` / `set_rotation` / `build_lut` non-integers (F5) | Unspecified, **not a defect**. Do not add `type(v) is int` there. | Audit findings F5; CONTEXT headline | Tests **pin today’s behaviour** (`test_set_pixel_bool_follows_int_equality`, …). That is intentional. |
| Display hold past ~75 h (F6) | Not scheduled. Durations this display uses are far shorter. | Audit F6; CONTEXT | **Stale audit text:** the old `xfail` is gone. Current tests expect `OverflowError` at `2**28` ms (`test_sleep_pollable_raises_overflow_error_at_the_tick_horizon`) and a full wait one ms inside the horizon. CONCLUSIONS 2026-12-10: real `ticks_add` raises; the earlier “silent early end” host result is **invalidated**. Do not restore the xfail from the audit note. |
| Unicode whitespace in strip patterns | Host tests stay ASCII. Docstring: only ASCII whitespace counts on the board. No filter in `_single_row`. | CONCLUSIONS 2026-12-10 | ASCII end-trim and two-row tests exist. |
| Strip / display brightness outside 0.0–1.0 | Documented range, **not checked**. Audit: not raised. | Audit “Checked, and not findings” | Tests pass 0.0 / 0.05 / 1.0 only. |
| Color tuples not validated | Flagged 2026-12-10 (bad color can fail after `_acquire`). No later decision to add checks. | SESSION_LOG archive 2026-12-10 final pass | No test feeds `color="red"`. |
| Wrong `PixelSequence` type | Observed `AttributeError`; library-review “not re-checked” list. | `Notes/library-review-todo.md` | `test_a_wrong_sequence_object_raises_before_it_takes_the_strip` **pins** `AttributeError` and that a running hold is left alone. |
| Display pin lock on a second `Display()`, keypad scan timing | Out of host scope; needs the board. | `test_display_core_host.py` module docstring | Not in the host suite. Board `deinit` check still the 2026-11-18 item. |
| Detecting the sticky zero-read state in student code | Library does **not** try. A zero angle is legitimate. | `Notes/motor-zero-read-fix-plan.md` §1 | Model tests prevent the state; they do not add a student detector. |
| Forgotten `await` on a Tier 2 call | Standing risk, silent on the board `unverified`. | CONCLUSIONS Unverified | Not a host functional test of library logic. |
| Stage 4 motor sign-extend / Stage 5 glyphs / display `deinit` on the board | Device work, not host gaps. | CONTEXT headline | Host tests already cover the sign-extend helper. |

## Known logic gaps versus what tests lock

These are **behaviour** questions first. A missing test is secondary. T11 says check the board before changing motor code.

### Motor T11 (`Notes/motor-review-todo.md`)

| # | Claim | Live code this evening | Host test? | Probe this evening |
|---|---|---|---|---|
| T11.1 | `start(0)` docstring says it stops; code sends `0x60` speed 0, not `0x5F`. | Unchanged. | `test_start_takes_0_and_the_lowest_speed_…` checks the frame bytes, **not** that the shaft stops. | Not re-run (needs the board). |
| T11.2 | Move of 3° or less returns before the shaft moves (`_ARRIVED` = 30 tenths). | `_wait_turned` returns on the first poll if `left <= 30`. `turn(2)` target is 20 tenths away, so a still shaft already “arrived”. | **No** test calls `turn` with amount 1, 2, or 3. `test_turn_adds_up_steps_of_a_fraction_of_a_degree` uses `turn(10)`. | `turn(2)` from count 0: move frame sent, token completed, `angle()` still 0. |
| T11.3 | `turn(..., unit=SECONDS)` skips stop-first and the start check. | `SECONDS` branch: `_send_move`, `_wait_seconds`, complete. No `_halt_and_read_tenths`, no `_wait_turned`. | **No** test mentions `SECONDS` (grep of `tests/`). `TURNS` is covered on the model. | `turn(1, CLOCKWISE, unit=SECONDS, speed=20)` sent `0x77` then `0x70` with unit byte 3 and completed. |
| T11.4 | Forced direction near the target turns a full turn. Docstring: within half a degree, no turn. | `go_to`: `degrees == 0` only when rounded way is 0. `SHORTEST` of 45.3° → 45° sends nothing. `CLOCKWISE` from 45.3° to 45° sets `way = ahead` ≈ 3597 tenths → 360°. | `test_go_to_at_the_angle_with_the_shaft_at_rest_sends_nothing` uses default `SHORTEST` only. Forced-direction rows in `test_go_to_picks_the_way_and_its_direction` start tens of degrees away. | `go_to(45, CLOCKWISE)` from 453 tenths: one clockwise move of **360** degrees. `SHORTEST` from the same pose: no move. |
| T11.5 | No time limit after a move has started; `go_home` has none either. | `_wait_turned` loops until arrived or token expired. `_wait_home` keeps polling through expiry until `_HOME_HOLD_MS` if the token expired. | **Locked as current behaviour:** `test_a_shaft_that_stops_in_the_middle_of_a_turn_is_waited_for_without_limit`. | — |
| T11.6 | Speed reply decoded unsigned. | `_read_speed_count`: `self._read2[0] \| (self._read2[1] << 8)`. | Speed tests use positive raw 360 and 100. | Bytes `FF FF` → `angular_velocity()` **65535**. Whether the motor sends two’s complement for reverse is still unverified (T11.6). |

T11.5 is not a coverage hole: the suite records the hang. Changing it is a product decision.

### Non-motor L1–L4 (`Notes/library-review-todo.md`)

| # | Claim | Host test? | Probe this evening |
|---|---|---|---|
| L1 | `DarknessWatcher` example reads `is_dark()` before `run()` has awaited. | Docstring only. No library class. | Not a runtime test gap. |
| L2 | Light sensor on a non-GPIO port: `AttributeError`, not the documented `ValueError`. | `test_light_sensor_rejects_digital_jack` covers **J3 only** (`ValueError`). J4 is the same `analog_pin is None` path. | J3 and J4: `ValueError`. `Nezha2.I2C` and `Nezha2.M1`: `AttributeError: … has no attribute 'analog_pin'`. |
| L3 | Crash sensor accepts the I2C port and binds `pins[1]` (SDA). Motor port has no `pins`. | Buttons test binds a fake GPIO port’s second wire. No I2C / motor-port constructor test. | With a fake `keypad`: `PlanetXCrashSensor(port=Nezha2.I2C)` **constructs** and `Keys` saw `('IO20',)` (SDA). `Nezha2.M1`: `AttributeError` (no `pins`). |
| L4 | LED `Token.is_expired` docstring vs completed-then-expired. | Token tests already assert completed stays set after a later call (`test_was_completed_stays_true_after_a_later_call`). Docstring issue, not a missing behaviour test. | — |

## Functional coverage gaps (public behaviour, little or no test)

These are paths a student can call. They are not T11 logic bugs by themselves.

| Gap | Why it matters | Evidence |
|---|---|---|
| **`go_zero()` happy path** | Public method; body is `go_to(0, …)`. Only argument errors are tested (`speed` floor, bad direction). | Probe: from 100 tenths, `go_zero()` completed and sent a 10° counter-clockwise `0x70`. |
| **`turn(..., unit=SECONDS)`** | Documented third unit. Skips the checks the `turn` docstring promises (T11.3). Also untested: `stop` during a SECONDS wait; bad `unit`. | Grep: `SECONDS` absent from `tests/`. Probe: bad unit 99 raises `ValueError`. |
| **`turn` amount 0** | `_ensure_valid_amount(0)` is accepted. No test runs `turn(0, …)`. | Grep of `tests/` for `turn(0`. |
| **Invalid `turn` unit** | Code raises. Untested. | Probe above. |
| **`go_to` forced direction at the target** | T11.4; docstring vs code. | Probe above. |
| **`average_lux` `pause_ms` checks** | Code type-checks and rejects negative. Tests only reject bad `measurements`. | Probe: `True` / `1.5` → `TypeError`; `-1` → `ValueError`. |
| **`lux()` after `deinit`** | `_adc` is `None`. Untested. | Probe: `AttributeError`. Second `deinit` is harmless. |
| **Light on J4** | Same rule as J3; only J3 is tested. | Probe: J4 raises the same `ValueError`. |
| **`I2CDevice.readinto` success** | Public method. Tests call it only on the “bus locked by other code” error path. `write_then_read` success is tested. | Probe: `readinto` filled `01 02 03` from the i2c fake. |
| **`wait_for_halt` after `deinit`** | Docstring promises `RuntimeError`. Tests cover still / timeout / bad timeout. | Grep: no deinit case. |
| **Crash on J4** | Same as J3; example uses J3. Small. | Not probed; same constructor. |

`home_position()` before and after `go_home` **is** covered on the model. `set_zero(..., stop_settle=False)` **is** covered on the model (parallel motor edits this evening).

## Display and strip: mostly covered; leftover edges

Display audit G1–G10 are **done**. Do not reopen them from the gitignored audit folder.

Still thin, and **not** decided as “must test”:

- `display.colorwheel` is a `rainbowio` re-export. Host fixture stubs it. No test of the re-export itself (board Stage 1 used it).
- `Image.clone` is touched once as a helper inside another test, not as a student contract.
- Strip `fill` / `set_pixel` with a non-tuple color: unspecified, see decided table.

`scroll_number` / `scroll_image` share the scroll-frame law with `scroll_string` and have their own loop / interval / wrong-object rows. Not a gap.

## Host versus board

Host tests cannot discharge:

- Whether `start(0)` actually stops the shaft (T11.1).
- Reverse-speed encoding (T11.6).
- Real pin lock, keypad timing, NeoPixel `deinit` on the board.
- Light curve against a meter (CONCLUSIONS: MakeCode curve chosen, not meter-checked).
- Crash sensor on the I2C jack: host shows it binds SDA; what the board does with that pin while the bus is open is unknown (L3).

Board scripts (`code_stage4c.py` …) have host smoke tests that the script runs on `NezhaModel`. That is not a substitute for a watched board run.

## What a later session should do (only if Alex asks)

Order, if he wants tests added **without** changing library behaviour:

1. Pin T11.2, T11.3, T11.4, `go_zero` happy path, `turn(0)`, bad `unit` — these lock **current** code so a later fix is visible.
2. Pin L2/L3 constructor errors (I2C / motor port) as today’s exceptions, same way F5 pinned unspecified display behaviour.
3. Small leftovers: `pause_ms`, light `deinit`, J4 light, `readinto` success, `wait_for_halt` after `deinit`.

Do **not**:

- Add F5 integer checks, restore the F6 xfail, or filter Unicode whitespace.
- Treat T11.5’s “wait without limit” test as a bug to delete.
- Change motor logic from this record. T11 still wants board checks first.
- Consolidate tests (see the redundancy record).

## Cross-references

- Redundancy (do not shorten the suite): `Notes/test-redundancy-analysis.md`
- Motor open work: `Notes/motor-review-todo.md` T9–T11
- Non-motor open work: `Notes/library-review-todo.md` L1–L4
- Motor decisions: `Notes/motor-zero-read-fix-plan.md`
- Display audit (gitignored, may vanish): `ai-notes/2026-11-20_display-audit/findings.md` — F6/`xfail` text there is **stale** relative to the current OverflowError tests
- How to run tests: `tests/README.md`
- Persona CONCLUSIONS: F5/F6 history, `ticks_add` OverflowError, Unicode whitespace
