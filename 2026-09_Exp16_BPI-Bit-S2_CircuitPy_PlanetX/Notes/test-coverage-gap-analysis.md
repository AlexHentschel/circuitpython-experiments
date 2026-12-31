# Host-test functional coverage and edge-case analysis (Exp16)

**Audience:** a later AI session. Not a student document.
**Date:** 2026-12-30. The analysis itself changed no test and no library file. Later the same day Alex asked to add the safe missing tests; those additions are in § Tests added after the analysis. Later still the same day L2/L3 were applied and committed (`f5ecc26`); after the deinit cleanup the suite is **1653 passed**. The L2/L3 rows below describe the tree **before** that apply.
**Question asked:** gaps in **functional** coverage or edge cases on the current tree. Standing decisions about what not to test stay in force. A missing test is not the same thing as a library bug.
**Companion:** `Notes/test-redundancy-analysis.md` (same day): no large redundancy-driven bloat. This file is the gap side.
**Status of claims:** host probes, greps, branch coverage and scratch-copy mutants this day are `evidence-supported`. Whether a missing test is worth adding is engineering judgement. Board-only behaviour stays `unverified` unless a CONCLUSIONS row already says otherwise.
**Find this record from:** experiment `README.md` § Further reading; `tests/README.md`; persona `CONTEXT.md` § Resumption point and entry-points table; persona `SESSION_LOG.md` entry dated 2026-12-30; persona `CONCLUSIONS.md` (host-suite row of 2026-12-30); `Notes/motor-review-todo.md` and `Notes/library-review-todo.md` (one-line pointers).

**How to read the labels in this file.** L1 to L4 are the open non-motor library items in `Notes/library-review-todo.md` (docstring example, light-sensor port error, crash-sensor port error, LED token docstring). F5 and F6 are display-audit decisions: non-integer pixel coordinates are unspecified, and a hold near 75 hours is not scheduled. E14 is bench experiment 14 of `code_stage4c.py`. G1 to G10 were display-audit test gaps, already closed. `NezhaModel` is the host stand-in for the motor controller in `tests/test_planetx_zero_read_gate.py`. A “mutant” is a one-line change on a scratch copy of the library, used to see whether any test fails.

## How a later session re-checks this record

1. `git rev-parse HEAD` must equal `a70e0ee22f276cdb472318c0d7f9f7130dcdbcb7`.
2. `git status -- lib tests` must show no change under `lib/` or `tests/*.py` (`tests/README.md` may differ: it is a pointer, not a test).
3. Recompute SHA-256 of `lib/planetx/motor.py` and of every `tests/test_*.py`. Motor and motor-test hashes are in the pin below. The full test-tree table is in `Notes/test-redundancy-analysis.md` § Analysed tree (pin). Other `lib/` files must still match commit `a70e0ee` (clean `git status -- lib`).
4. From the experiment root: `<path-to-venv>/bin/pytest -q tests`. The analysis run was 1622 passed. After the tests in § Tests added after the analysis, expect **1635 passed**. `python -m pytest` fails here: root `code.py` shadows the standard-library `code` module.
5. If HEAD moved, or `lib/` changed, this record is stale: re-run the independent pass in § How this was judged before trusting the gap list. Dirty `tests/*.py` after 2026-12-30 means the added tests (or later edits); re-read those files before trusting a gap row marked closed.

## Analysed tree (pin)

The analysis is of commit `a70e0ee` plus a clean `lib/` and clean `tests/*.py`. Notes and READMEs were rewritten after the measurements; they are not part of the analysed library or tests.

| Item | Value |
|---|---|
| Branch | `alex/coding-tutor-planning` |
| HEAD | `a70e0ee22f276cdb472318c0d7f9f7130dcdbcb7` |
| Dirty for this analysis | none in `lib/` or `tests/*.py`. Unrelated dirty files (deploy manifest, hardware log) were left alone. |
| `lib/planetx/motor.py` SHA-256 | `4841139cb968381e95813fb146de0d29e454248e7971035241f6023a641f70c7` |
| Motor test files SHA-256 (analysis) | `tests/test_planetx_drivers.py` `30997507…`; `tests/test_planetx_motor_commands.py` `94fc9d1f…`; `tests/test_planetx_small_moves.py` `9dbc0635…`; `tests/test_planetx_zero_read_gate.py` `f0607d12…`; `tests/test_planetx_i2c.py` `a9192478…`. Current hashes after the added tests: `Notes/test-redundancy-analysis.md` § Analysed tree (pin). |
| Full test-tree hashes | `Notes/test-redundancy-analysis.md` § Analysed tree (pin) |
| Host | CPython 3.13.11, pytest 9.1.1, pytest-asyncio 1.4.0, coverage 7.18.1 |
| Suite | analysis: **1622 passed** in 50.83 s; after the added tests: **1635 passed** in 50.67 s |
| Coverage of `lib/` | 2070 / 2129 statements (97%); 744 / 778 branches (96%). 59 statements unexecuted. Measured on the analysis suite, before the added tests. |
| Stale if | HEAD moves, or `lib/` changes. After 2026-12-30 the four edited test files no longer match the analysis hashes. |

## Verdict

The host suite is dense on the contracts it already names: display verbs, strip tokens, motor pause rules, `go_home`, short moves, timed turns, `start(0)`, `turn(0)`, and `go_to` next to its target. Display and strip are saturated. Further tests there have diminishing returns.

The remaining gaps are smaller. Ranked by risk to a student’s program:

1. **Silent or surprising behaviour that a student can hit, still unpinned or still the documented library defect.** Crash sensor on the I2C jack constructs and binds the SDA pin (item L3). Light sensor on the I2C jack or a motor port raises a bare `AttributeError` (item L2). These are open library defects, not forgotten tests of a correct contract. Pin today’s exceptions only if Alex wants a regression lock before the driver fix.
2. **Public motor paths whose happy path or error path is not locked.** At analysis time, `go_zero()` as a move worked on the host model and was untested under its own name: a mutant that made `go_zero` call `go_to(1, …)` left 697 library tests green. A bad `turn` unit was rejected and untested. **Closed later the same day:** named tests now lock both paths; the same mutants fail.
3. **Loud error paths that already raise, with no test.** At analysis time: `average_lux` `pause_ms`; `lux()` after `deinit`; light sensor on J4; successful `I2CDevice.readinto`; `write_then_read` with a non-zero settle; motor speed that is not an integer; `PlanetXButtonSensor(port=…)`; `PlanetXButtonSensor.deinit`. **Closed later the same day** by named tests.
4. **Cosmetic or host-unreachable leftovers.** CircuitPython-only imports, typing blocks, `const` fallbacks, the unused `0x5D` path-byte helper’s error branch, `hsl`’s sector clamp after `hue % 360`. Not worth tests.

**Still open:** L2 and L3 (library defects). Do not pin today’s `AttributeError` or the I2C-jack bind unless Alex asks for a regression lock before the driver fix.

The 2026-12-27 gap list is superseded. `turn(0)`, timed `turn(..., unit=SECONDS)` including the start check, short moves of 1 to 5 degrees, `start`, `start(0)` raising `ValueError`, `go_to` within half a degree with a forced direction, `MotorPort.number`, `laps_per_sec` plain-hundredths printing, `set_zero` argument checks, `home_position`, `wait_for_halt` after `deinit`, and `deinit` during a homing hold now have named tests.

## How this was judged

Independent pass first, old records second.

- Suite this day: **1622 passed** (`<path-to-venv>/bin/pytest -q tests` from the experiment root). `python -m pytest` fails here: the experiment’s `code.py` shadows the standard-library `code` module.
- Public API and error paths read from `lib/planetx/{motor,ports,i2c,light,crash,button,neopixel,direction}.py`, `lib/display`, `lib/buttons.py`, `lib/leds.py`. Tests grepped by method name and by behaviour.
- Branch coverage of `lib/` with `coverage` 7.18.1. Command shape: `<path-to-venv>/bin/coverage run --branch --source=lib <path-to-venv>/bin/pytest -q tests`, then `coverage report -m`. Line coverage is a map of unexecuted lines, not the verdict. Most unexecuted lines are host-unreachable (CircuitPython imports, typing, `const` fallbacks). Per-file numbers and the unexecuted-line list are below.
- Host probes (not committed): install the `adafruit_ticks` stub from `tests/conftest.py`, put `lib/` and `tests/` on `sys.path`. Bare `python` fails: `import planetx` loads `neopixel`. Observed values are in § Probe log.
- Scratch-copy mutants (library restored afterwards; live `motor.py` hash unchanged): `go_zero` → `go_to(1, …)` survived; dropped `turn` unit check survived; allowing speed 0 was caught by the existing `start(0)` tests. Protocol: § Mutant protocol.
- Records consulted **after** the independent map: decided non-coverage table of the 2026-12-27 record; `Notes/motor-review-todo.md` (open item: a wait has no limit); `Notes/library-review-todo.md` L1 to L4; `Notes/motor-zero-read-fix-plan.md` decisions through the rename of `MotorPort.number`. Standing decisions were not reopened.

Reproduce a probe: same stub and `sys.path` as above, then call the library. Motor moves need `asyncio.sleep_ms` and a bus fake (`NezhaModel` or the scripted bus of `test_planetx_drivers.py`). `NezhaModel` starts every port at count 1000 tenths (100°). Drive the move through pytest with the `nezha` fixture of `tests/test_planetx_zero_read_gate.py` (that fixture binds the model clock). A homemade frozen clock hung `go_zero` and a speed read; do not reuse that setup.

### Coverage by file (2026-12-30)

| File | Statements | Missed | Branches | Partial | Cover |
|---|---:|---:|---:|---:|---:|
| `lib/buttons.py` | 142 | 8 | 32 | 2 | 94% |
| `lib/display/__init__.py` | 7 | 1 | 2 | 1 | 78% |
| `lib/display/core.py` | 545 | 2 | 210 | 0 | 99% |
| `lib/leds.py` | 53 | 5 | 2 | 0 | 91% |
| `lib/planetx/button.py` | 35 | 8 | 6 | 2 | 71% |
| `lib/planetx/i2c.py` | 36 | 1 | 6 | 1 | 95% |
| `lib/planetx/light.py` | 44 | 3 | 24 | 4 | 90% |
| `lib/planetx/motor.py` | 566 | 21 | 218 | 17 | 95% |
| `lib/planetx/neopixel.py` | 332 | 6 | 144 | 2 | 98% |
| `lib/planetx/ports.py` | 70 | 4 | 10 | 1 | 94% |
| other `lib/display/*`, `lib/planetx/{crash,direction,__init__}.py` | | 0 | | | 100% |
| **Total `lib/`** | **2129** | **59** | **778** | **30** | **97%** |

### Unexecuted lines, classified

Host-unreachable on CPython (not gaps): CircuitPython `import` / `const` / `typing` fallbacks in `buttons.py` 137-138, 150-153, 160-161; `display/__init__.py` 29; `display/core.py` 114-115; `leds.py` 11-14, 27-28; `planetx/button.py` 66-67; `planetx/light.py` 28; `planetx/motor.py` 49-52; `planetx/neopixel.py` 119-120, 124-125, 136; `planetx/ports.py` 54-55, 72-73.

Unexecuted student or helper paths (candidates, judged in the gap tables): `buttons.py` 335 (deinit during a handler); `planetx/button.py` 94-97 and 114-115 (construct from `port`, `deinit`); `i2c.py` 94 (`settle_s` sleep); `light.py` 175, 177 (`pause_ms` checks); `motor.py` 450 (bad `0x5D` path byte), 469 (speed `TypeError`), 534 (negative `laps_per_sec`), 1311 (bad `turn` unit). Partial branch `light.py` 191->exit is the second `deinit` (`_adc` already `None`); the probe showed that call returns. Other unexecuted `motor.py` lines are expired-token or internal sanity branches (703-704, 995, 1005, 1243, 1252, 1327, 1334, 1384, 1390, 1406, 1461, 1473, 1489): race and failure paths, not missing happy-path tests. `neopixel.py` 170 (`hsl` sector clamp) is dead after `hue % 360`.

Coverage re-run later the same day (after the records were first written) matched these totals and missing-line lists.

### Probe log (host, 2026-12-30)

| Call | Observed |
|---|---|
| `PlanetXLightSensor(port=J3)` and `J4` | `ValueError`: needs J1 or J2 |
| `PlanetXLightSensor(port=Nezha2.I2C)` and `M1` | `AttributeError`: no `analog_pin` |
| `lux()` after `deinit` | `AttributeError`: `_adc` is `None`. Second `deinit` returns |
| `average_lux(1, pause_ms=True)` / `1.5` / `-1` / `0` | `TypeError` / `TypeError` / `ValueError` / returns 0 |
| `PlanetXCrashSensor(port=J4)` | constructs; fake `Keys` saw `('IO16',)` |
| `PlanetXCrashSensor(port=Nezha2.I2C)` | constructs; fake `Keys` saw `('IO20',)` (SDA) |
| `PlanetXCrashSensor(port=M1)` | `AttributeError`: no `pins` |
| `PlanetXButtonSensor()` with neither port nor pins | `ValueError` |
| `PlanetXButtonSensor(port=J3)` | constructs; `Keys` saw `IO13` and `IO14`; `deinit` returns |
| `I2CDevice.readinto` | filled `01 02 03` |
| `write_then_read(..., settle_s=0.01)` | returned; about 0.013 s elapsed |
| `start(True, CLOCKWISE)` / `start(1.5, CLOCKWISE)` | `TypeError`: speed must be an integer |
| `turn(10, CLOCKWISE, unit=99)` | `ValueError`: unit must be `DEGREES`, `TURNS`, or `SECONDS` |
| `go_zero()` on `NezhaModel` from 100° | `SHORTEST` and `COUNTERCLOCKWISE`: student angle 0, count 0. `CLOCKWISE`: student angle 0, count 3600 (the long way, one extra turn). All completed. A test that checks only `angle() == 0` would miss the long way. |
| `laps_per_sec(-1)` | `0.0` |
| `_encode_path_to_byte(9)` | `ValueError` |
| speed reply `0xFFFF` | **not re-measured**: the homemade-clock probe hung. Board note already says the reply has no sign |

### Mutant protocol

Scratch copy of `lib/`, `tests/` and `pytest.ini` under `/tmp` (not the live tree). One replacement in the copied `motor.py`. After each mutant the copy was restored and the live `motor.py` hash re-checked (`4841139c…70c7`).

The five motor-related files collect **708** tests. On the scratch copy, **11** of those load `code_stage4c.py` or `code_stage4e.py` and fail with `FileNotFoundError` because the scratch root has no board scripts. Those 11 fail on the unmutated copy too. The remaining **697** are the library tests. A later session that wants the 11 as well copies `code_stage*.py` into the scratch root.

| Mutant | Change | Tests run | Result |
|---|---|---|---|
| `go_zero` calls `go_to(1, …)` | public name still exists; destination wrong | the five files above | **survived**: 11 bench `FileNotFoundError`, **697 passed**, same as the unmutated scratch baseline. The mutant changes behaviour: `go_zero` would stop 1° from zero |
| drop the `turn` unit `ValueError` | bad unit would fall through | same five files | **survived**: same 11 failed, 697 passed |
| allow speed 0 (`speed < _MIN_SPEED and speed != 0`) | `start(0)` no longer raises | `-k "start_0 or lowest_speed"` | **caught**: `test_start_0_raises_and_sends_nothing_and_leaves_the_running_start_alone` and `test_start_and_the_moves_take_the_lowest_speed_but_not_0` failed |

Re-run later the same day: same outcomes. A first full-suite mutant run on a scratch copy without `code_stage*.py` failed 29 bench tests; those failures were discarded.

## Decided: do not treat these as missing tests

A later session that “closes coverage” must leave these alone unless Alex reopens them. Each row was re-checked against the current tests.

| Item | Decision | Where recorded | What the suite does now |
|---|---|---|---|
| Display `set_pixel` / `get_pixel` / `set_rotation` / `build_lut` non-integers | Unspecified, **not a defect**. Do not add `type(v) is int` there. | Display audit; CONTEXT headline | Tests **pin today’s behaviour** (`test_set_pixel_bool_follows_int_equality`, `test_get_pixel_bool_follows_int_equality`, float cases). Intentional. |
| Display hold past about 75 h | Not scheduled. Durations this display uses are far shorter. | Display audit; CONTEXT | Tests expect `OverflowError` at `2**28` ms (`test_sleep_pollable_raises_overflow_error_at_the_tick_horizon`). Do not restore an xfail. |
| Unicode whitespace in strip patterns | Host tests stay ASCII. Docstring: only ASCII whitespace counts on the board. No filter in `_single_row`. | CONCLUSIONS 2026-12-10 | ASCII end-trim and two-row tests exist (`test_whitespace_of_any_kind_at_the_ends_is_ignored`). |
| Strip / display brightness outside 0.0–1.0 | Documented range, **not checked**. | Display audit “Checked, and not findings” | Tests pass 0.0 / 0.05 / 1.0 only. |
| Color tuples not validated | Bad color can fail after the strip is taken. No later decision to add checks. | SESSION_LOG archive 2026-12-10 | No test feeds `color="red"`. |
| Wrong `PixelSequence` type | Observed `AttributeError`. | `Notes/library-review-todo.md` “Not re-checked” | `test_a_wrong_sequence_object_raises_before_it_takes_the_strip` **pins** `AttributeError` and that a running hold is left alone. |
| Display pin lock on a second `Display()`, keypad scan timing | Out of host scope; needs the board. | `test_display_core_host.py` module docstring | Not in the host suite. |
| Detecting the sticky zero-read state in student code | Library does **not** try. A zero angle is legitimate. | `Notes/motor-zero-read-fix-plan.md` | Model tests prevent the state; they do not add a student detector. |
| Forgotten `await` on a Tier 2 call | Standing risk, silent on the board `unverified`. | CONCLUSIONS | Not a host functional test of library logic. |
| A wait has no limit once a move has started | Locked on purpose. Not a bug. | `Notes/motor-review-todo.md` (the remaining open motor item) | `test_a_shaft_that_stops_in_the_middle_of_a_turn_is_waited_for_without_limit`. |
| Tests pin today’s behaviour where a behaviour is unspecified | Standing rule. | This analysis and the display audit | Keep pinning; do not “fix” unspecified display integers from a coverage pass. |

## Known logic gaps versus what tests lock

These are **behaviour** questions first. A missing test is secondary.

### Motor: the remaining open wait, and items that tests now lock

| Claim | Live code this day | Host test? | Probe / mutant this day |
|---|---|---|---|
| A wait has no limit after a move has started. | `_wait_turned` loops until arrived or token expired. | **Locked as current behaviour.** | Not re-probed. Do not delete the test. |
| `start(0)` raises `ValueError` and tells the student to call `stop()`. | `_ensure_valid_speed` rejects 0. | `test_start_0_raises_and_sends_nothing_and_leaves_the_running_start_alone`; `test_start_and_the_moves_take_the_lowest_speed_but_not_0`. | Mutant allowing speed 0: those two tests failed. |
| `turn(0)` sends nothing and completes. | `amount == 0` returns at once. | `test_turn_0_turns_nothing_sends_nothing_and_completes_at_once` for `DEGREES`, `TURNS`, `SECONDS`. | Covered. |
| Timed `turn(..., unit=SECONDS)` stops first and has the start check. | `SECONDS` branch: halt, send, wait `_START_LIMIT_MS`, read, stop and raise if the shaft did not start. | Four named tests in `test_planetx_motor_commands.py`. | Covered on the model. Board E14 not re-run in this pass. |
| Moves of 1 to 5 degrees. | `_SENT_ONLY` / half-distance arrival. | `tests/test_planetx_small_moves.py`. | Covered on the model. |
| `go_to` within half a degree does not turn, whatever the direction. | `abs(nearest) < 5` completes at once. | `test_go_to_within_half_a_degree_completes_at_once_whatever_the_direction`; half-a-degree-away still turns. | Covered. |
| Speed reply decoded unsigned. | `_read_speed_count`: two bytes, unsigned. | Speed tests use raw 360 and 100. | Board note: the reply has no sign. Host decode of `0xFFFF` was not re-measured this day (probe hung on a homemade clock). Not a missing student-facing test of a signed speed. |
| Reverse-speed encoding on the board. | Unsigned read. | none | Board-confirmed unsigned. Host cannot add a sign the motor does not send. |

### Non-motor L1–L4 (`Notes/library-review-todo.md`)

| # | Claim | Host test? | Probe this day |
|---|---|---|---|
| L1 | `DarknessWatcher` example reads `is_dark()` before `run()` has awaited. | Docstring only. No library class. | Not a runtime test gap. |
| L2 | Light sensor on a non-GPIO port: `AttributeError`, not the documented `ValueError`. Decided 2026-12-28: raise the same clear `ValueError` as J3/J4; **not yet done**. | `test_light_sensor_rejects_digital_jack` covers **J3 only**. Docstring of that test names J3/J4. | J3 and J4: `ValueError`. `Nezha2.I2C` and `Nezha2.M1`: `AttributeError: … has no attribute 'analog_pin'`. |
| L3 | Crash sensor accepts the I2C port and binds `pins[1]` (SDA). Motor port has no `pins`. Decided 2026-12-28: port check, **not yet done**. Port-in-use stays open. | Buttons test binds a fake GPIO port’s second wire. No I2C / motor-port constructor test. | With a fake `keypad`: `PlanetXCrashSensor(port=Nezha2.J4)` constructs, `Keys` saw `('IO16',)`. `Nezha2.I2C`: constructs, `Keys` saw `('IO20',)` (SDA). `Nezha2.M1`: `AttributeError` (no `pins`). |
| L4 | LED `Token.is_expired` docstring vs completed-then-expired. | Token tests already assert completed stays set after a later call. Docstring issue, not a missing behaviour test. | not a runtime probe |

## Functional coverage gaps (public behaviour, little or no test)

These are paths a student can call. They are not logic bugs by themselves, except where the probe shows today’s exception differs from the docstring (L2, L3).

| Gap | Why it matters | Evidence |
|---|---|---|
| **`go_zero()` happy path** | Public method; body is `go_to(0, …)`. | **Closed 2026-12-30:** `test_go_zero_turns_to_the_student_zero` and `test_go_zero_default_is_the_shortest_way`. Mutant `go_to(1)` now fails those tests. |
| **Invalid `turn` unit** | Docstring: `unit` must be `DEGREES`, `TURNS` or `SECONDS`. Code raises `ValueError`. | **Closed 2026-12-30:** `test_turn_rejects_a_bad_unit`. Mutant dropping the check now fails. |
| **Motor speed not an integer** | `_ensure_valid_speed` raises `TypeError` for `True` and `1.5`. | **Closed 2026-12-30:** `test_motor_speed_must_be_an_integer`. |
| **`average_lux` `pause_ms` checks** | Code type-checks and rejects negative. | **Closed 2026-12-30:** `test_average_lux_rejects_a_bad_pause`. |
| **`lux()` after `deinit`** | `_adc` is `None`. | **Closed 2026-12-30:** `test_lux_after_deinit_raises` pins today’s `AttributeError`. |
| **Light on J4** | Same rule as J3. | **Closed 2026-12-30:** `test_light_sensor_rejects_digital_jack` now covers J3 and J4. |
| **`I2CDevice.readinto` success** | Public method. | **Closed 2026-12-30:** `test_readinto_fills_the_buffer_under_the_lock`. |
| **`write_then_read(..., settle_s>0)`** | Blocking wait. | **Closed 2026-12-30:** `test_write_then_read_honours_settle`. |
| **Crash on J4** | Same constructor as J3; example uses J3. Small. | Probe: J4 constructs on `pins[1]`. Still untested. Low value. |
| **`PlanetXButtonSensor(port=J3)` and `.deinit()`** | Public constructor and pin release. | **Closed 2026-12-30:** `test_button_sensor_constructs_from_port_and_deinits`. |
| **Button `run()` deinitialized during a handler** | After `_on_event`, a deinit raises `RuntimeError`. Tests deinit outside a running handler. | Coverage: that raise is unexecuted. Small. |
| **`laps_per_sec` of a negative raw** | Documented: a negative raw reads as 0. The motor does not send one. | Probe: `laps_per_sec(-1) == 0.0`. Coverage: that return is unexecuted. Low value. |
| **`_encode_path_to_byte` of a bad direction** | Helper for opcode `0x5D`. Student `go_to` uses a relative move, not `0x5D`. Tests check the three valid path bytes. | Probe: direction `9` raises `ValueError`. Coverage: the raise is unexecuted. Not a student call. |

Closed since the 2026-12-27 record, verified this day rather than trusted from an earlier gap list: `turn(0)`; timed turns including the start check; short moves; `start`; `start(0)`; `go_to` next to its target and forced direction; `MotorPort.number`; `laps_per_sec` printing; `set_zero` argument checks; `home_position`; `wait_for_halt` after `deinit` (`test_a_command_on_a_deinitialized_motor_raises_and_sends_nothing`); `deinit` during a homing hold (`test_stop_and_deinit_of_a_motor_that_is_driving_home_send_nothing_and_do_not_raise`; a new motor on that port sends no stop).

`!=` chains for `unit` and `direction` are the live checks. Bad `go_to` / `go_zero` / `start` directions are tested. Bad `turn` unit is now tested too.

### Public motor names on this tree

A later session can use this table without re-grepping. "Happy path" means a named test that completes the call as a student would.

| Public name | Happy path tested? | Notes |
|---|---|---|
| `start` / `stop` | yes | `start(0)` raises; mutant allowing 0 was caught |
| `turn` | yes for `DEGREES`, `TURNS`, `SECONDS`, and `turn(0)` | bad `unit` tested |
| `go_to` | yes, including within half a degree | |
| `go_zero` | yes | count 0 for `SHORTEST` / `COUNTERCLOCKWISE`; count 3600 for `CLOCKWISE` from 100° |
| `go_home` | yes, on `NezhaModel` | |
| `set_zero` / `home_position` | yes | |
| `wait_for_halt` | yes, including after `deinit` | |
| `angle` / `motor_count_tenths` / `speed` / `angular_velocity` | yes | speed reply `0xFFFF` not re-measured this day |
| `deinit` | yes | |

## Display and strip: mostly covered; leftover edges

Display-audit test gaps G1 to G10 are done. Do not reopen them.

Line coverage of `lib/display/` is 99% or 100% except host-unreachable typing and the CircuitPython-only re-export in `display/__init__.py`. Strip coverage is 98%. Stop here: diminishing returns.

Still thin, and **not** decided as “must test”:

- `display.colorwheel` is a `rainbowio` re-export. Host fixture stubs it. No test of the re-export itself.
- `Image.clone` is touched once as a helper inside another test, not as a student contract.
- Strip `fill` / `set_pixel` with a non-tuple color: unspecified, see decided table.
- `hsl` sector clamp (`sector > 5`): after `hue % 360`, sector is 0..5. Dead on valid input.

`scroll_number` / `scroll_image` share the scroll-frame law with `scroll_string` and have their own loop / interval / wrong-object rows. Not a gap.

## Host versus board

Host tests cannot discharge:

- Whether `start(0)` actually refuses on the board (the host test locks the raise; the board set is separate).
- Real pin lock, keypad timing, NeoPixel `deinit` on the board.
- Light curve against a meter (CONCLUSIONS: MakeCode curve chosen, not meter-checked).
- Crash sensor on the I2C jack: host shows it binds SDA; what the board does with that pin while the bus is open is unknown (L3).
- Light sensor on I2C / motor port: host shows `AttributeError` (L2).

Board scripts (`code_stage4c.py` …) have host smoke tests that the script runs on `NezhaModel`. That is not a substitute for a watched board run.

## Tests added after the analysis

Alex asked later on 2026-12-30 to add the safe missing tests. Library files were not changed. Suite: **1635 passed**. The two previously surviving mutants now fail.

| Rank | Test | File |
|---|---|---|
| 1 | `test_go_zero_turns_to_the_student_zero`, `test_go_zero_default_is_the_shortest_way` | `tests/test_planetx_motor_commands.py` |
| 2 | `test_turn_rejects_a_bad_unit` | `tests/test_planetx_motor_commands.py` |
| 4 | `test_average_lux_rejects_a_bad_pause` | `tests/test_planetx_drivers.py` |
| 5 | `test_lux_after_deinit_raises` | `tests/test_planetx_drivers.py` |
| 6 | `test_light_sensor_rejects_digital_jack` now parametrized over J3 and J4 | `tests/test_planetx_drivers.py` |
| 7 | `test_readinto_fills_the_buffer_under_the_lock` | `tests/test_planetx_i2c.py` |
| 8 | `test_motor_speed_must_be_an_integer` | `tests/test_planetx_drivers.py` |
| 9 | `test_button_sensor_constructs_from_port_and_deinits` | `tests/test_buttons.py` |
| 10 | `test_write_then_read_honours_settle` | `tests/test_planetx_i2c.py` |

**Added after the L2/L3 apply:** wrong-port and occupancy tests for light, crash, button, and LED. The earlier “not added” note applied only before the driver fix.

Left untested on purpose (low value, from the analysis table): crash sensor on J4; button `run()` deinitialized during a handler; `laps_per_sec` of a negative raw; `_encode_path_to_byte` of a bad direction.

## What a later session should do (only if Alex asks)

Do **not**:

- Add F5 integer checks, restore an F6 xfail, or filter Unicode whitespace.
- Treat the “wait without limit” test as a bug to delete.
- Change motor logic from this record.
- Consolidate tests (see the redundancy record).
- Spend more coverage effort on display or strip.

## Cross-references

- Redundancy (do not shorten the suite): `Notes/test-redundancy-analysis.md`
- Motor open work: `Notes/motor-review-todo.md` (a wait has no limit)
- Non-motor open work: `Notes/library-review-todo.md` L1–L4
- Motor decisions: `Notes/motor-zero-read-fix-plan.md`
- How to run tests: `tests/README.md`
- Persona CONCLUSIONS: `../../ai-persona/.cursor/rules/memory/projects/circuitpython-exp16-planetx/CONCLUSIONS.md` (host-suite row of 2026-12-30; F5/F6 history; `ticks_add` OverflowError; Unicode whitespace)
- How to run host tests, branch coverage, and scratch mutants: `../../ai-persona/.cursor/rules/memory/concepts/tooling-host-testing.md`
- Hash check: `shasum -a 256 lib/planetx/motor.py tests/test_*.py tests/conftest.py pytest.ini`
