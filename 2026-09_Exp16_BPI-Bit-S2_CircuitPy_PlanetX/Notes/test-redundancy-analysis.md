# Host-test redundancy analysis (Exp16)

**Audience:** a later AI session. Not a student document.
**Date:** 2026-12-27.
**Scope:** host pytest under `tests/` of this experiment. Tests were **not** changed.
**Question asked:** are there **significant** redundancies — large bloat from a large cross-section of overlapping tests? Pragmatic bar: ignore small helper copies and pairwise lookalikes. Do **not** consolidate tests, and do **not** add harness complexity just to shorten the suite.
**Status of claims:** `evidence-supported` for counts, file roles, and the absence of identical / near-identical test bodies (measured this day). Judgements that a cluster is layered coverage rather than waste are engineering judgement from reading the tests and the library methods they call.
**Companion:** `Notes/test-coverage-gap-analysis.md` (same day, evening).
**Find this record from:** experiment `README.md` § Further reading; `tests/README.md` § Analysis records; persona `CONTEXT.md` § Resumption point and entry-points table; persona `SESSION_LOG.md` entries dated 2026-12-27.

## Analysed tree (pin)

The analysis is of the **working tree**, not of commit `f14014f` alone. Motor library and three motor test files had uncommitted edits. Hashes below were written in the documentation pass the same evening (the morning measurement did not record hashes). After these notes are committed, HEAD moves; the analysed **library and tests** are still the hashes below. A later session: if any hash differs, re-read the suite before trusting counts or the “no identical bodies” scan.

| Item | Value |
|---|---|
| Experiment | `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX` |
| Branch | `alex/coding-tutor-planning` |
| HEAD | `f14014fdae5cc7b7094e4a2c4c7d3f47c2305311` (`f14014f`, 2026-12-26, “Exp16: consolidate motor notes, hardware index, and persona memory”) |
| Dirty tracked files | `lib/planetx/motor.py`; `tests/test_planetx_drivers.py`; `tests/test_planetx_i2c.py`; `tests/test_planetx_zero_read_gate.py`; `Notes/hardware/EF05071_smart-brick-motor.md`; `Notes/motor-review-todo.md`; `Notes/motor-zero-read-fix-plan.md`; `code_stage4c.py`; `code_stage4h.py` |
| Untracked analysis notes | this file; `Notes/test-coverage-gap-analysis.md` |
| Host Python | CPython **3.13.11**, pytest **9.1.1**, pytest-asyncio **1.4.0** |
| Suite | **1521 collected**; morning run **1521 passed** in 43.57 s; evening re-collect still 1521 |
| Check | `git rev-parse HEAD`; `git status -sb -- lib tests Notes`; `shasum -a 256 tests/*.py lib/planetx/motor.py pytest.ini` |

SHA-256 of the test tree and the dirty motor module (documentation pass, 2026-12-27 evening):

| File | SHA-256 |
|---|---|
| `pytest.ini` | `cc78df40d1661d564a71419fb31871bee73b612fd4ff2e6229dea4bc177b0821` |
| `tests/conftest.py` | `368138c0a54c81a9c4ba926a29e9ae4424cccca84ba190c50f4e85ac282a210b` |
| `tests/test_buttons.py` | `67a909455f48460b40ebb4f076de9f484660fca8712e01ed2c3a3cb5fb04471a` |
| `tests/test_code_bench_try.py` | `0f2baec325b02c9b13aa7b627cfc3259976b1eb97b215404bfaf5efc1fe36a41` |
| `tests/test_code_stage4f.py` | `70cb1b9410ed3aef8cf0dbb6ddfbd232075d49617b40c4aec59f8f5b8c64c8df` |
| `tests/test_code_stage4g.py` | `05bf87b828f5053c604d925e324c4aa11e82798267a6446acb72e567fb5ff4d0` |
| `tests/test_code_stage4h.py` | `2465dda94959af2725876bf05e944d72c32da8ab089a5b59f484eab1c87596fb` |
| `tests/test_code_stage4i.py` | `98ae9027fc4b528278073f3d86e5827d746927789e14ded215b6df4d016e8e42` |
| `tests/test_display_core_host.py` | `80eee37832c5007a44f07e108602f58017512708a4a9eee90392765d6b44ae61` |
| `tests/test_font_spacing.py` | `2ccafcfee3e0ce73e156196cac4bd6e5c8d0e0bb531c357f2b87e16f0b874b67` |
| `tests/test_geometry.py` | `5dd0df9cb9595d78335051fd1f5d58aea2e998c27ea8e976dc66120f7fa377cf` |
| `tests/test_icons_data.py` | `6f6ce420b7d157173139c29a1b13ec8b7ff599e4ad1205ed7f3fac5f6ffa0f5f` |
| `tests/test_no_board_core.py` | `0366da588186dd7c82a46251f4fd2279aa9a51f4cfdde0926a09a255cb59e04c` |
| `tests/test_pattern_codec.py` | `a5b1f4e34a51009ba3fc08495987b68953d54bcc8c22d3943470b09fc823697f` |
| `tests/test_planetx_drivers.py` | `e104416ab6f5f1f9d34790739497a9a6096de738441878bef61bc5ebbc405a4f` |
| `tests/test_planetx_i2c.py` | `10517bb184b911deef6be80e7a86938ae949a84e2658c57f3bd27fd683be2f1a` |
| `tests/test_planetx_neopixel_writers.py` | `eaf45abc5a6599bdbd763d0cfff95a57d89129af8011b836145d56d217139fd4` |
| `tests/test_planetx_ports.py` | `efa673c881ad56532a73bfaab950bd8c58acaf329f2ec1a266cbb2c5a54f9e37` |
| `tests/test_planetx_zero_read_gate.py` | `94ebe2c4b6b638a90c3928d79e824d68f7da5a73804d79f5a905de3d98f60f55` |
| `tests/test_public_names.py` | `698d3d845473255cb4fe8d1684dad6f5fbc44eff85a795e66f8abe998eab64a5` |
| `tests/test_text_layout.py` | `633cce14d7c178b8bb37a3f57f853a5df33d3d7a175aa543ffec5f1df9cf08ad` |
| `lib/planetx/motor.py` | `7cb449b97268a2228fe5249615df876df1914bbe31a7bce90c26314201680c96` |

## Verdict

There is **no large redundancy-driven bloat**. The suite is large because it covers many distinct bug classes, two LED APIs, and two motor oracles. Collapsing the clusters that *look* redundant would either drop a public-method wiring check or add a shared harness whose review cost exceeds the lines saved.

**Do not start a consolidation pass** unless Alex asks for one. If a later session is tempted, re-read § Clusters that look redundant and are not.

## How the suite was measured (2026-12-27)

Interpreter: `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/pytest` from the experiment root (`python -m pytest` fails here: root `code.py` shadows stdlib `code`). `pytest.ini` sets `testpaths = tests`.

| Measure | Value |
|---|---|
| Collected tests | **1521 passed** in 43.57 s |
| Test modules | 19 `test_*.py` + `conftest.py` |
| Source size | ~11.9k lines / ~508 KB under `tests/*.py` |
| Identical test bodies (whitespace-normalized) | **0** groups |
| Near-duplicate bodies (difflib ratio ≥ 0.82, both ≥ 350 chars) | **4** pairs, all short twins of opposite cases (codec height/width; too-few/too-many rows; strip `show` vs `show_pattern` fill-during-hold; button press/release `None` handler). None is a large cross-section. |

Collected counts (functions expand under `@pytest.mark.parametrize`):

| File | Collected | Functions | Lines | Role |
|---|---:|---:|---:|---|
| `test_display_core_host.py` | 602 | 115 | 3374 | `display.core` behind per-test stubs |
| `test_planetx_drivers.py` | 516 | 135 | 3328 | light, HSL, motor API on a scripted bus, crash, strip/ring |
| `test_planetx_zero_read_gate.py` | 84 | 72 | 1523 | motor controller timing / zero-read rules on `NezhaModel` |
| `test_pattern_codec.py` | 63 | 17 | 241 | codec invertibility |
| `test_geometry.py` | 58 | 17 | 329 | 5×5 LUT vs a hand grid |
| `test_planetx_neopixel_writers.py` | 51 | 10 | 251 | strip drawing **helpers**, no strip object |
| `test_text_layout.py` | 38 | 22 | 456 | `ScreenText` / column readers |
| `test_buttons.py` | 36 | 36 | 823 | button dispatcher |
| `test_icons_data.py` | 17 | 17 | 270 | icon bytes vs MakeCode fixtures |
| `test_planetx_i2c.py` | 16 | 16 | 300 | shared I2C bus, lock, motor `deinit` |
| `test_public_names.py` | 13 | 13 | 281 | AST public-name / hook guards |
| `test_font_spacing.py` | 10 | 10 | 209 | single-glyph font accessor |
| `test_planetx_ports.py` | 6 | 6 | 80 | jack / pin map |
| `test_code_stage4i.py` | 4 | 4 | 132 | hands-on motor script on the model |
| `test_code_stage4h.py` | 2 | 2 | 76 | low-speed bench script on the model |
| `test_no_board_core.py` | 2 | 2 | 31 | host import must not load `board` / `core` |
| `test_code_stage4g.py` | 1 | 1 | 51 | motor probe script on the model |
| `test_code_stage4f.py` | 1 | 1 | 46 | motor probe script on the model |
| `test_code_bench_try.py` | 1 | 1 | 16 | `try`/`raise` host benchmark script |

Two files hold **1118 / 1521** collected tests (74 %) and **~6.7k / 11.9k** lines: display core and PlanetX drivers. Size there is parametrize matrices and distinct contracts, not copied functions.

Reproduce counts: `<venv>/bin/pytest --collect-only -q tests`. Reproduce the body-similarity scan with an AST walk of `test_*` functions (no identical normalized bodies).

## File map (what each file is for)

Keep this split. Merging files would not remove tests; it would only move them.

- **Display helpers, no `core`:** `test_geometry.py`, `test_pattern_codec.py`, `test_icons_data.py`, `test_font_spacing.py`, `test_text_layout.py`. `test_no_board_core.py` guards that a normal `import display` does not load `core`.
- **Display runtime:** `test_display_core_host.py` installs `board` / `neopixel` / ticks stubs **inside a fixture** and removes them after each test.
- **Buttons:** `test_buttons.py`. Crash-sensor **construction** (second wire) lives here; crash **handler** smoke lives in `test_planetx_drivers.py` (three short tests). That overlap is small.
- **PlanetX ports / I2C:** `test_planetx_ports.py`, `test_planetx_i2c.py`.
- **PlanetX drivers:** `test_planetx_drivers.py` is a kitchen-sink **file** (light ~212 lines, ring ctor, HSL, motor API ~552 lines, crash ~66, strip/ring drawing ~2159). That is organization, not duplicated cases.
- **Motor protocol:** `test_planetx_zero_read_gate.py` owns `NezhaModel`, `VirtualTimeLoop`, and the `nezha` fixture. Stage-script tests import that fixture.
- **Strip helpers:** `test_planetx_neopixel_writers.py`. Its module docstring already states the split: helpers here; public methods, tokens, `show()`, and documented pictures in `test_planetx_drivers.py`.
- **Board scripts on the host model:** `test_code_stage4f.py`, `4g`, `4h`, `4i`, `test_code_bench_try.py`. These check that the **script** runs and prints; they are not a second copy of the library tests.

## Clusters that look redundant and are not

A later session should treat these as **keep**. Each row is a large *cross-section of similar tests*. None is a large *cross-section of the same test*.

### 1. Display `show_*` noun matrix (~187 collected names matching `test_show_`)

`_SHOW_NOUNS = (pattern, icon, arrow, image, filled, string, number)`. The same hold / takeover / cancel / duration checks run for each noun.

Why it is not waste: each `show_*` in `lib/display/core.py` has **its own body** (own acquire helper call, own draw path, own hold). `show_pattern` draws without `render_pattern`. `show_filled` has no `start_col`. `show_icon` and `show_arrow` are near-twins in source, but they are still separate student methods. A method that forgets `_hold_then_blank` or checks `duration_ms` after drawing fails only if that noun is in the matrix.

`test_show_checks_duration_before_start_col` is 54 collected cases (3 bad durations × 3 bad `start_col` × 6 nouns). Same reason: each method names itself in the error.

Do **not** replace the matrix with one noun plus a comment. That is the consolidation Alex ruled out unless the gain is large; here the gain is small and the miss is a whole public method.

### 2. Display `start_col` / `x` sweeps

- `test_render_pattern_x_equals_the_parsed_image_at_x_for_every_x`: 88 collected (11 patterns × 2 color forms × 4 rotations); each case then sweeps `_START_COL_SWEEP`. Oracle is `Image` + `render_image`, a different parser and writer. A pinned-frame test beside it breaks a shared-derivation bug.
- `test_show_frame_matches_render_at_the_same_x`: 48 collected (6 nouns × 8 `start_col` values). Checks `show_*` uses the same window as `render_*`.

These are exhaustive small domains (bug-taxonomy card), not copies.

### 3. Display scroll families

`test_scroll_string_frames_at_ring_edges` and the loop twin: 22 + 22. `test_scroll_ends_on_its_last_frame_which_stays_lit`: 36 (pan/marquee × string/number/image × widths). Widths around `WIDTH` and `2*WIDTH` are the ring-refill edges. Dropping widths would miss those edges.

### 4. Strip takeover matrix and bad-argument table (`test_planetx_drivers.py`)

- `test_every_drawing_call_ends_a_running_call_and_nothing_else_does`: **64** collected. Running call ∈ {show, show_pattern, scroll, loop} × operation ∈ drawing calls and non-cancelling reads. A loop is paired only with takeovers. This is the strip’s token contract, one cell per pair.
- `test_a_bad_argument_raises_before_drawing_or_taking_over`: **45** collected. Each row is a different parameter / type / missing keyword. The shared assertion (running show still completes) is the point: a bad call must not `_acquire`.

### 5. Strip `show_sequence` vs `show_pattern`

Several tests exist as a pair (`test_show_*` and `test_show_pattern_*`; hold-piece table × 2 = 20 collected). In `lib/planetx/neopixel.py` the two methods each validate, acquire, draw, and hold. They do **not** share one `show` implementation. The pair is wiring coverage. The near-duplicate body pair found by difflib (`test_show_keeps_a_fill_that_takes_the_lamps` vs the `show_pattern` twin, ratio 0.905) is this case: 25 lines, two methods.

### 6. Helper tests vs public-method tests (strip)

`test_planetx_neopixel_writers.py` exhausts `_write_cells` / `_write_pattern` / `_write_wrapped` / `_single_row` against an independent placement rule, with a strict pixel log (no `show()`, no wrap of a negative index).

`test_planetx_drivers.py` still checks `render_sequence` / `render_pattern` through a strip: token, one `show()`, documented pictures, clip vs wrap on the ring. `test_strip_render_places_cells_as_documented` is 12 pinned placements, not a second exhaustive helper sweep. `test_render_pattern_leaves_the_frame_render_sequence_leaves` compares the two **public** entry points.

Removing either layer would drop either helper off-by-ones or public-method wiring. The writers file is 251 lines; it is not the bloat.

### 7. Display helpers vs `display.core`

`test_text_layout.py` drives `ScreenText` with stand-in fonts. `test_display_core_host.py` drives `render_string` / `centered` on the display. `test_font_spacing.py` is one glyph; sequence spacing is text layout. `test_pattern_codec.py` proves invertibility from stored bytes; `test_icons_data.py` proves those bytes match MakeCode. Each pair is named as complementary in the module docstrings.

### 8. Motor: scripted bus vs controller model

| Layer | File | Fake | What it can see |
|---|---|---|---|
| Student API, frames, tokens, argument checks | `test_planetx_drivers.py` (`FakeBus`, `motor_on`) | queued read bytes | opcode order, rounding, `go_to` way, speed floor |
| Pause, lock, retry, `go_home` physics, two-motor races | `test_planetx_zero_read_gate.py` (`NezhaModel`) | virtual clock + board timing rules | zero-read bug, hold after `0x1D`, settle |
| Bus open / lock / port claim / `deinit` | `test_planetx_i2c.py` (`LockingBus`) | lock events | one bus, unlock on error |

The same student call (`set_zero`, `turn`, `go_to`) appears in more than one file. The assertions differ: drivers check frames and tokens on scripted reads; the model checks that the call stays inside the pause rules and that the shaft arrives. `go_home` lives on the model (the jump, the 1 s hold, the student zero). `go_zero` is `go_to(0, …)` (`motor.py`); drivers only hit it in argument checks. That is a **coverage thin spot**, not redundancy.

Do **not** move the FakeBus motor tests onto `NezhaModel` to “have one motor suite”. The model hides frame-level mistakes that a queued reply makes obvious, and the scripted bus cannot see timing.

### 9. Display vs strip (two LED libraries)

Both have Token, sliced holds (~47 ms), takeover, `show` then blank, scroll. They are **separate implementations** (`display.core._sleep_pollable` vs `planetx.neopixel._sleep`). Display tests of `_sleep_pollable` (every `total_ms` 0..300, three poll sizes) and strip tests of `_sleep` (a short table) are not copies of each other.

### 10. Stage / bench scripts on the model

Each `test_code_stage4*.py` loads one board script against `nezha`. A script that crashes or skips a step fails here without a deployment. Re-running library asserts inside those files would be redundancy; they do not.

### 11. `rotate` lengths 1..100

`test_rotate_covers_every_cycle_for_every_shift` is 100 collected cases. Each length is a different cycle structure (gcd of length and shift). Exhaustive small domain, not a copy of the 10-row wrap table above it.

## Small overlaps (below the bar; leave them)

Listed so a later pass does not spend time here.

- `FakeEvent` / `FakeEventQueue` copied in `test_buttons.py` and `test_planetx_drivers.py` (crash smoke). Tens of lines.
- Crash: handler smoke in drivers; port/wire construction in buttons; AST “uses `pins[1]`” in drivers. Three different checks.
- Light `lux()`: several tests re-hit raw 0 and 65535 while checking a different property (scale, one sample, current sample). A few dozen lines.
- Codec negative tests: height vs width, too few vs too many rows — opposite cases, similar bodies.
- Button `on_pressed(None)` vs `on_released(None)` — opposite handlers.
- `test_public_names.py` AST guards vs runtime tests of the same methods. Different failure mode (rename vs behaviour).

None of these is a large cross-section.

## What size is actually made of

1. **Two runtime surfaces** (5×5 display, PlanetX strip/ring) with parallel student verbs.
2. **Parametrize matrices** whose axes are public methods, rotations, `start_col`, content width, or strip length.
3. **Layered oracles** (helper vs public method; layout vs display; codec vs MakeCode fixtures; FakeBus vs `NezhaModel`).
4. **Motor protocol** after the zero-read work: model + library + board scripts.

Parametrize inflates **collected** count (display 115 functions → 602; drivers 135 → 516) without inflating source the same way. Collected count is a poor proxy for redundancy.

## If Alex later asks to shorten the suite

Only then, and only with a new grant to edit tests. Order of consideration (not a plan to execute now):

1. Leave the matrices in § Clusters. They are the cheap way to catch a method that drifted.
2. File-splitting `test_planetx_drivers.py` (light / motor / strip) would help reading; it would not remove tests.
3. Small helper dedup (`FakeEvent`) is optional tidy, not a bloat fix.
4. Do **not** build a shared “LED contract” harness across display and strip. Two implementations, two fakes; the harness would be the extra complexity this analysis was told to avoid.

## Out of scope of this record

- Functional coverage gaps and edge cases: `Notes/test-coverage-gap-analysis.md` (2026-12-27 evening). Mutation / coverage was not re-run.
- On-device stage scripts (`code_stage*.py`) as board programs. Only their host smoke tests were in scope.
- Motor library review (`Notes/motor-review-todo.md`) — parallel work; this analysis did not edit `lib/` or `tests/`.

## Cross-references

- How to run: `tests/README.md`
- Host pytest traps (`code.py` shadowing, `testpaths`): persona `concepts/tooling-host-testing.md`
- Test design bar (bug class, not line coverage): persona `CODING_PRINCIPLES.md` card *Test design follows the bug taxonomy*
- Writers vs public strip tests: module docstring of `tests/test_planetx_neopixel_writers.py`
- Motor model: module docstring of `tests/test_planetx_zero_read_gate.py`; virtual-time loop concept in `concepts/tooling-host-testing.md`
- Open motor work (not this record): `Notes/motor-review-todo.md`
- Functional coverage gaps: `Notes/test-coverage-gap-analysis.md`
