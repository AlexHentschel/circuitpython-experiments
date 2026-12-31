# Host-test redundancy analysis (Exp16)

**Audience:** a later AI session. Not a student document.
**Date:** 2026-12-30.
**Scope:** host pytest under `tests/` of this experiment. The redundancy scan itself changed no test. Later the same day, coverage-gap tests were added (see `Notes/test-coverage-gap-analysis.md` § Tests added after the analysis). Those additions are new contracts, not copies. Counts below that changed are marked.
**Question asked:** are there **significant** redundancies, meaning large bloat from a large cross-section of overlapping tests? Pragmatic bar: ignore small helper copies and pairwise lookalikes. Do **not** consolidate tests, and do **not** add harness complexity just to shorten the suite.
**Status of claims:** `evidence-supported` for counts, file roles, and the absence of identical / near-identical test bodies (measured this day). Judgements that a cluster is layered coverage rather than waste are engineering judgement from reading the tests and the library methods they call.
**Companion:** `Notes/test-coverage-gap-analysis.md` (same day).
**Find this record from:** experiment `README.md` § Further reading; `tests/README.md`; persona `CONTEXT.md` § Resumption point and entry-points table; persona `SESSION_LOG.md` entry dated 2026-12-30.

**How to read the labels in this file.** `NezhaModel` is the host stand-in for the motor controller in `tests/test_planetx_zero_read_gate.py`. A "collected" count is pytest cases after `@pytest.mark.parametrize` expands a function. `parametrize` is that expansion.

## How a later session re-checks this record

1. `git rev-parse HEAD` must equal `a70e0ee22f276cdb472318c0d7f9f7130dcdbcb7`.
2. `lib/` must still match commit `a70e0ee`. After the coverage-gap tests of the same day, four test files differ from the analysis pin: `test_buttons.py`, `test_planetx_drivers.py`, `test_planetx_i2c.py`, `test_planetx_motor_commands.py`. Their new hashes are in the pin table.
3. Recompute SHA-256 of every file in the pin table below. Command: `shasum -a 256 pytest.ini tests/conftest.py tests/test_*.py lib/planetx/motor.py`.
4. From the experiment root: `<path-to-venv>/bin/pytest --collect-only -q tests`. After the added tests, expect **1635** collected and 1635 passed. The analysis scan itself was 1622. `python -m pytest` fails here: root `code.py` shadows the standard-library `code` module.
5. If HEAD moved, or `lib/` changed, this record is stale: re-count and re-scan before trusting the "no identical bodies" claim.

The body-similarity scan walked top-level `test_*` functions, including `async def`, **inside each file**. It did not treat a same-named helper in two files as a duplicate body. Cross-file lookalikes that were read by hand are in § Small overlaps.

## Analysed tree (pin)

The analysis is of commit `a70e0ee` with clean `lib/` and clean `tests/*.py`. A later session: if any hash differs, re-read the suite before trusting counts or the “no identical bodies” scan.

| Item | Value |
|---|---|
| Experiment | Exp16 BPI-Bit-S2 CircuitPython PlanetX |
| Branch | `alex/coding-tutor-planning` |
| HEAD | `a70e0ee22f276cdb472318c0d7f9f7130dcdbcb7` |
| Dirty tracked files in `lib/` or `tests/*.py` | none |
| Host Python | CPython **3.13.11**, pytest **9.1.1**, pytest-asyncio **1.4.0** |
| Suite | **1622 collected**; **1622 passed** in 50.83 s |
| Check | `git rev-parse HEAD`; `git status -sb -- lib tests`; SHA-256 of `tests/*.py`, `lib/planetx/motor.py`, `pytest.ini` |

SHA-256 of the test tree and the motor module (2026-12-30):

| File | SHA-256 |
|---|---|
| `pytest.ini` | `cc78df40d1661d564a71419fb31871bee73b612fd4ff2e6229dea4bc177b0821` |
| `tests/conftest.py` | `368138c0a54c81a9c4ba926a29e9ae4424cccca84ba190c50f4e85ac282a210b` |
| `tests/test_buttons.py` | `dc98ec13fff387d87c96876ab91473c1b2ca993704ebae93a3293282c61f2f8e` (after the added constructor test; analysis pin was `67a90945…`) |
| `tests/test_code_bench_try.py` | `0f2baec325b02c9b13aa7b627cfc3259976b1eb97b215404bfaf5efc1fe36a41` |
| `tests/test_code_stage4f.py` | `70cb1b9410ed3aef8cf0dbb6ddfbd232075d49617b40c4aec59f8f5b8c64c8df` |
| `tests/test_code_stage4g.py` | `05bf87b828f5053c604d925e324c4aa11e82798267a6446acb72e567fb5ff4d0` |
| `tests/test_code_stage4h.py` | `80b16e6f3601245c3b4a5245f97ebd1aa5904f00d859c6cc2c7f71b1d6267341` |
| `tests/test_code_stage4i.py` | `225a85de6ecbb6d92b4afb486800df09932224e440935d0f06534b65f31e2720` |
| `tests/test_code_stage4j.py` | `8e326b1c06ab2643c1a9b09484eae33d769a79e7049d35d3f76d8a521cc3ce02` |
| `tests/test_display_core_host.py` | `80eee37832c5007a44f07e108602f58017512708a4a9eee90392765d6b44ae61` |
| `tests/test_font_spacing.py` | `2ccafcfee3e0ce73e156196cac4bd6e5c8d0e0bb531c357f2b87e16f0b874b67` |
| `tests/test_geometry.py` | `5dd0df9cb9595d78335051fd1f5d58aea2e998c27ea8e976dc66120f7fa377cf` |
| `tests/test_icons_data.py` | `6f6ce420b7d157173139c29a1b13ec8b7ff599e4ad1205ed7f3fac5f6ffa0f5f` |
| `tests/test_no_board_core.py` | `0366da588186dd7c82a46251f4fd2279aa9a51f4cfdde0926a09a255cb59e04c` |
| `tests/test_pattern_codec.py` | `a5b1f4e34a51009ba3fc08495987b68953d54bcc8c22d3943470b09fc823697f` |
| `tests/test_planetx_drivers.py` | `ee6c968717235300ccbee290b594b5d0180f607f73fc4f95a42c2668718cfffd` (after the added light and speed tests; analysis pin was `30997507…`) |
| `tests/test_planetx_i2c.py` | `f65332bc593659295cb41bc4674f6ee020ea79bb69b917b5f96cd0cbe69c6557` (after the added `readinto` and settle tests; analysis pin was `a9192478…`) |
| `tests/test_planetx_motor_commands.py` | `659a4226dbf5246d1d8eb025aefc19074764bde2264c15133de4d4afab8cfe14` (after the added `go_zero` and bad-unit tests; analysis pin was `94fc9d1f…`) |
| `tests/test_planetx_neopixel_writers.py` | `eaf45abc5a6599bdbd763d0cfff95a57d89129af8011b836145d56d217139fd4` |
| `tests/test_planetx_ports.py` | `efa673c881ad56532a73bfaab950bd8c58acaf329f2ec1a266cbb2c5a54f9e37` |
| `tests/test_planetx_small_moves.py` | `9dbc06355c20380923eb0dae4d0debfddd97e84f0b5e5eefd7c216b3adac6232` |
| `tests/test_planetx_zero_read_gate.py` | `f0607d125d57cc5d6cb90ce76dea1d562ac385bfd2a9da8f3e1938718d428140` |
| `tests/test_public_names.py` | `698d3d845473255cb4fe8d1684dad6f5fbc44eff85a795e66f8abe998eab64a5` |
| `tests/test_text_layout.py` | `633cce14d7c178b8bb37a3f57f853a5df33d3d7a175aa543ffec5f1df9cf08ad` |
| `lib/planetx/motor.py` | `4841139cb968381e95813fb146de0d29e454248e7971035241f6023a641f70c7` |

## Verdict

There is **no large redundancy-driven bloat**. The suite is large because it covers many distinct bug classes, two LED APIs, and two motor oracles. Collapsing the clusters that *look* redundant would either drop a public-method wiring check or add a shared harness whose review cost exceeds the lines saved.

**Do not start a consolidation pass** unless Alex asks for one. If a later session is tempted, re-read § Clusters that look redundant and are not.

## How the suite was measured (2026-12-30)

Interpreter: `<path-to-venv>/bin/pytest` from the experiment root (`python -m pytest` fails here: root `code.py` shadows standard-library `code`). `pytest.ini` sets `testpaths = tests`.

| Measure | Value |
|---|---|
| Collected tests | analysis: **1622 passed** in 50.83 s; after the added tests: **1635 passed** in 50.67 s |
| Test modules | 22 `test_*.py` + `conftest.py` |
| Source size | analysis: 12677 lines under `tests/test_*.py`; after the added tests: 12846 lines |
| Top-level `test_*` functions (sync and async) | analysis: **542**; after the added tests: **551** |
| Identical test bodies (whitespace-normalized) | **0** groups |
| Near-duplicate bodies in the same file (difflib ratio ≥ 0.82, both ≥ 350 chars) | **3** pairs, all short twins of opposite cases (codec too-few/too-many rows; codec negative height/width; button `on_pressed(None)` vs `on_released(None)`). None is a large cross-section. |

Collected counts (functions expand under `@pytest.mark.parametrize`):

| File | Collected | Functions | Lines | Role |
|---|---:|---:|---:|---|
| `test_display_core_host.py` | 602 | 115 | 3374 | `display.core` behind per-test stubs |
| `test_planetx_drivers.py` | 521 | 139 | 3417 | light, HSL, motor API on a scripted bus, crash, strip/ring |
| `test_planetx_zero_read_gate.py` | 88 | 76 | 1580 | motor controller timing / zero-read rules on `NezhaModel` |
| `test_pattern_codec.py` | 63 | 17 | 241 | codec invertibility |
| `test_geometry.py` | 58 | 17 | 329 | 5×5 LUT vs a hand grid |
| `test_planetx_neopixel_writers.py` | 51 | 10 | 251 | strip drawing **helpers**, no strip object |
| `test_planetx_motor_commands.py` | 51 | 25 | 449 | `start`, `turn(0)`, timed turns, `go_to` next to its target, `go_zero`, bad `turn` unit, controller gate |
| `test_planetx_small_moves.py` | 42 | 9 | 176 | moves of 1 to 5 degrees |
| `test_text_layout.py` | 38 | 22 | 456 | `ScreenText` / column readers |
| `test_buttons.py` | 37 | 37 | 837 | button dispatcher |
| `test_icons_data.py` | 17 | 17 | 270 | icon bytes vs MakeCode fixtures |
| `test_planetx_i2c.py` | 18 | 18 | 332 | shared I2C bus, lock, motor `deinit` |
| `test_public_names.py` | 13 | 13 | 281 | AST public-name / hook guards |
| `test_font_spacing.py` | 10 | 10 | 209 | single-glyph font accessor |
| `test_code_stage4j.py` | 9 | 9 | 216 | small-move bench script on the model |
| `test_planetx_ports.py` | 6 | 6 | 80 | jack / pin map |
| `test_code_stage4i.py` | 4 | 4 | 132 | hands-on motor script on the model |
| `test_no_board_core.py` | 2 | 2 | 31 | host import must not load `board` / `core` |
| `test_code_stage4h.py` | 2 | 2 | 76 | low-speed bench script on the model |
| `test_code_stage4g.py` | 1 | 1 | 51 | motor probe script on the model |
| `test_code_stage4f.py` | 1 | 1 | 46 | motor probe script on the model |
| `test_code_bench_try.py` | 1 | 1 | 16 | `try`/`raise` host benchmark script |

Two files hold most of the suite: display core and PlanetX drivers (analysis: 1119 / 1622 collected; after the added tests, drivers is 521). Size there is parametrize matrices and distinct contracts, not copied functions.

Reproduce counts: `<path-to-venv>/bin/pytest --collect-only -q tests`. Reproduce the body-similarity scan with an AST walk of top-level `test_*` functions, including `async def` (no identical normalized bodies).

## File map (what each file is for)

Keep this split. Merging files would not remove tests; it would only move them.

- **Display helpers, no `core`:** `test_geometry.py`, `test_pattern_codec.py`, `test_icons_data.py`, `test_font_spacing.py`, `test_text_layout.py`. `test_no_board_core.py` guards that a normal `import display` does not load `core`.
- **Display runtime:** `test_display_core_host.py` installs `board` / `neopixel` / ticks stubs **inside a fixture** and removes them after each test.
- **Buttons:** `test_buttons.py`. Crash-sensor **construction** (second wire) lives here; crash **handler** smoke lives in `test_planetx_drivers.py` (three short tests). That overlap is small.
- **PlanetX ports / I2C:** `test_planetx_ports.py`, `test_planetx_i2c.py`.
- **PlanetX drivers:** `test_planetx_drivers.py` is a kitchen-sink **file** (light, ring constructor, HSL, motor API on a scripted bus, crash, strip/ring drawing). That is organization, not duplicated cases.
- **Motor protocol:** `test_planetx_zero_read_gate.py` owns `NezhaModel`, `VirtualTimeLoop`, and the `nezha` fixture. Stage-script tests import that fixture.
- **Motor commands added after the 2026-12-27 record:** `test_planetx_motor_commands.py` (plain `start`, `start(0)`, `turn(0)`, `SECONDS`, `go_to` next to its target, controller gate, bench E14). `test_planetx_small_moves.py` (1 to 5 degrees). These are new contracts, not a second copy of the scripted-bus motor tests.
- **Strip helpers:** `test_planetx_neopixel_writers.py`. Its module docstring already states the split: helpers here; public methods, tokens, `show()`, and documented pictures in `test_planetx_drivers.py`.
- **Board scripts on the host model:** `test_code_stage4f.py`, `4g`, `4h`, `4i`, `4j`, `test_code_bench_try.py`. These check that the **script** runs and prints; they are not a second copy of the library tests.

## Clusters that look redundant and are not

A later session should treat these as **keep**. Each row is a large *cross-section of similar tests*. None is a large *cross-section of the same test*.

### 1. Display `show_*` noun matrix (187 collected names matching `test_show_`)

`_SHOW_NOUNS = (pattern, icon, arrow, image, filled, string, number)`. The same hold / takeover / cancel / duration checks run for each noun.

Why it is not waste: each `show_*` in `lib/display/core.py` has **its own body** (own acquire helper call, own draw path, own hold). `show_pattern` draws without `render_pattern`. `show_filled` has no `start_col`. `show_icon` and `show_arrow` are near-twins in source, but they are still separate student methods. A method that forgets `_hold_then_blank` or checks `duration_ms` after drawing fails only if that noun is in the matrix.

`test_show_checks_duration_before_start_col` is 54 collected cases. Same reason: each method names itself in the error.

Do **not** replace the matrix with one noun plus a comment. That is the consolidation Alex ruled out unless the gain is large; here the gain is small and the miss is a whole public method.

### 2. Display `start_col` / `x` sweeps

- `test_render_pattern_x_equals_the_parsed_image_at_x_for_every_x`: 88 collected. Oracle is `Image` + `render_image`, a different parser and writer. A pinned-frame test beside it breaks a shared-derivation bug.
- `test_show_frame_matches_render_at_the_same_x`: 48 collected (nouns × `start_col` values). Checks `show_*` uses the same window as `render_*`.

These are exhaustive small domains, not copies.

### 3. Display scroll families

`test_scroll_string_frames_at_ring_edges`: 22 collected. `test_scroll_ends_on_its_last_frame_which_stays_lit`: 36. Widths around the display width and twice that width are the ring-refill edges. Dropping widths would miss those edges.

### 4. Strip takeover matrix and bad-argument table (`test_planetx_drivers.py`)

- `test_every_drawing_call_ends_a_running_call_and_nothing_else_does`: **64** collected. Running call × operation. This is the strip’s token contract, one cell per pair.
- `test_a_bad_argument_raises_before_drawing_or_taking_over`: **45** collected. Each row is a different parameter / type / missing keyword. The shared assertion (running show still completes) is the point: a bad call must not take the strip.

### 5. Strip `show_sequence` vs `show_pattern`

Several tests exist as a pair (`test_show_*` and `test_show_pattern_*`). In `lib/planetx/neopixel.py` the two methods each validate, acquire, draw, and hold. They do **not** share one `show` implementation. The pair is wiring coverage.

### 6. Helper tests vs public-method tests (strip)

`test_planetx_neopixel_writers.py` exhausts `_write_cells` / `_write_pattern` / `_write_wrapped` / `_single_row` against an independent placement rule, with a strict pixel log (no `show()`, no wrap of a negative index).

`test_planetx_drivers.py` still checks `render_sequence` / `render_pattern` through a strip: token, one `show()`, documented pictures, clip vs wrap on the ring.

Removing either layer would drop either helper off-by-ones or public-method wiring. The writers file is 251 lines; it is not the bloat.

### 7. Display helpers vs `display.core`

`test_text_layout.py` drives `ScreenText` with stand-in fonts. `test_display_core_host.py` drives `render_string` / `centered` on the display. `test_font_spacing.py` is one glyph; sequence spacing is text layout. `test_pattern_codec.py` proves invertibility from stored bytes; `test_icons_data.py` proves those bytes match MakeCode. Each pair is named as complementary in the module docstrings.

### 8. Motor: scripted bus vs controller model vs command files

| Layer | File | Fake | What it can see |
|---|---|---|---|
| Student API, frames, tokens, argument checks | `test_planetx_drivers.py` (scripted bus) | queued read bytes | opcode order, rounding, `go_to` way, speed floor |
| Pause, lock, retry, `go_home` physics, two-motor races | `test_planetx_zero_read_gate.py` (`NezhaModel`) | virtual clock + board timing rules | zero-read bug, hold after `0x1D`, settle |
| Commands the motor review changed | `test_planetx_motor_commands.py`, `test_planetx_small_moves.py` | `NezhaModel` | `start`, `turn(0)`, `SECONDS`, short moves, `go_to` next to its target |
| Bus open / lock / port claim / `deinit` | `test_planetx_i2c.py` | lock events | one bus, unlock on error |

The same student call (`set_zero`, `turn`, `go_to`) appears in more than one file. The assertions differ: drivers check frames and tokens on scripted reads; the model checks that the call stays inside the pause rules and that the shaft arrives. `go_home` lives on the model (the jump, the 1 s hold, the student zero). `go_zero` is `go_to(0, …)` (`motor.py`); drivers only hit `go_zero` in argument checks. That is a **coverage thin spot**, not redundancy. Detail: `Notes/test-coverage-gap-analysis.md`.

Do **not** move the scripted-bus motor tests onto `NezhaModel` to “have one motor suite”. The model hides frame-level mistakes that a queued reply makes obvious, and the scripted bus cannot see timing.

### 9. Display vs strip (two LED libraries)

Both have Token, sliced holds (about 47 ms), takeover, `show` then blank, scroll. They are **separate implementations** (`display.core._sleep_pollable` vs `planetx.neopixel._sleep`). Display tests of `_sleep_pollable` and strip tests of `_sleep` are not copies of each other.

### 10. Stage / bench scripts on the model

Each `test_code_stage4*.py` loads one board script against `nezha`. A script that crashes or skips a step fails here without a deployment. Re-running library asserts inside those files would be redundancy; they do not. `test_code_stage4j.py` is new since the 2026-12-27 record (9 collected).

### 11. `rotate` lengths 1..100

`test_rotate_covers_every_cycle_for_every_shift` is 100 collected cases. Each length is a different cycle structure (greatest common divisor of length and shift). Exhaustive small domain, not a copy of the wrap table above it.

## Small overlaps (below the bar; leave them)

Listed so a later pass does not spend time here.

- `FakeEvent` / `FakeEventQueue` copied in `test_buttons.py` and `test_planetx_drivers.py` (crash smoke). Tens of lines.
- Crash: handler smoke in drivers; port/wire construction in buttons; AST “uses `pins[1]`” in drivers. Three different checks.
- Light `lux()`: several tests re-hit raw 0 and 65535 while checking a different property (scale, one sample, current sample). A few dozen lines.
- Codec negative tests: height vs width, too few vs too many rows. Opposite cases, similar bodies.
- Button `on_pressed(None)` vs `on_released(None)`. Opposite handlers.
- `test_public_names.py` AST guards vs runtime tests of the same methods. Different failure mode (rename vs behaviour).
- `go_to(0)` in the drivers file vs untested `go_zero()` happy path: the second is a coverage gap, not a duplicate.

None of these is a large cross-section.

## What size is actually made of

1. **Two runtime surfaces** (5×5 display, PlanetX strip/ring) with parallel student verbs.
2. **Parametrize matrices** whose axes are public methods, rotations, `start_col`, content width, or strip length.
3. **Layered oracles** (helper vs public method; layout vs display; codec vs MakeCode fixtures; scripted bus vs `NezhaModel`).
4. **Motor protocol** after the zero-read work: model + library + board scripts, plus the command and small-move files added after 2026-12-27.

Parametrize inflates **collected** count (display 115 functions → 602; drivers 136 → 517) without inflating source the same way. Collected count is a poor proxy for redundancy.

## If Alex later asks to shorten the suite

Only then, and only with a new grant to edit tests. Order of consideration (not a plan to execute now):

1. Leave the matrices in § Clusters. They are the cheap way to catch a method that drifted.
2. File-splitting `test_planetx_drivers.py` (light / motor / strip) would help reading; it would not remove tests.
3. Small helper dedup (`FakeEvent`) is optional tidy, not a bloat fix.
4. Do **not** build a shared “LED contract” harness across display and strip. Two implementations, two fakes; the harness would be the extra complexity this analysis was told to avoid.

## Out of scope of this record

- Functional coverage gaps and edge cases: `Notes/test-coverage-gap-analysis.md` (2026-12-30).
- On-device stage scripts (`code_stage*.py`) as board programs. Only their host smoke tests were in scope.
- Motor library review (`Notes/motor-review-todo.md`): this analysis did not edit `lib/` or `tests/`.

## Cross-references

- How to run: `tests/README.md`
- Test design bar (bug class, not line coverage): persona coding principle *Test design follows the bug taxonomy* (`../../ai-persona/.cursor/rules/memory/universal/CODING_PRINCIPLES.md`)
- Writers vs public strip tests: module docstring of `tests/test_planetx_neopixel_writers.py`
- Motor model: module docstring of `tests/test_planetx_zero_read_gate.py`
- Open motor work (not this record): `Notes/motor-review-todo.md`
- Functional coverage gaps: `Notes/test-coverage-gap-analysis.md`
