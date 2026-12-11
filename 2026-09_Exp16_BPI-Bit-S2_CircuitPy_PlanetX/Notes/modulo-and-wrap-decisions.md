# Modulo and wrap: design decisions, and the board tests that confirm them

Scope: every place in this library where the cost of `%` (modulo) shaped the code, the alternative that was built or measured, and the tests to repeat on a new board (RP2350 or any other) before the decisions are carried over. A living document: add a row when a new decision depends on the cost of `%`.

Status words: **measured** = timed on the board named below; **unmeasured** = chosen on a belief about cost, no timing recorded; **cold path** = runs rarely or once per human action, so the cost does not matter.

Board for all figures: BPI-Bit-S2 (ESP32-S2), CircuitPython 10.3.0, 8-pixel PlanetX RainbowRing on J2, clock `time.monotonic_ns` (ticks at 30.5 µs, so timings average over thousands of operations).

## What was measured

| Question | Result on the BPI-Bit-S2 |
|---|---|
| Next frame's ring offset, per frame, net of the frame loop alone (4.6 µs): `(lo + direction * frame) % N` | **2.3 µs** (the fastest) |
| the same with a running `offset += direction` plus `== N` / `< 0` compares and a reset at the end of a trip | 2.8 to 3.5 µs |
| the same with `lo + direction * frame` then one `if` / `elif` wrap fix (valid up to N steps) | 4.0 (clockwise), 4.6 (counterclockwise) µs |
| the same with `while` | 5.4 to 5.9 µs at 7 to 8 steps, 6.7 to 14.1 µs at 15 to 64 steps |
| `RainbowRing.rotate` cycle loop, wrap by `%` against compare-and-subtract, plain list, per rotation of 8 pixels | `%` faster by 4.7 to 11.2 µs (74 to 85 µs down to 69 to 77 µs) |
| the same on the real `NeoPixel` (each read builds a tuple), no `show()` | `%` faster by 8.6 ± 1.2 µs of about 930 µs |
| Ring writer with a `%` per pixel against two plain range loops (an earlier 8-pixel writer) | `%` per pixel slower by 44 µs per frame |
| Ring frame, four range loops with bounds computed once (`_write_wrapped`'s predecessor), per frame | 189 to 211 µs, no heap use |
| Ring frame, window copy of a doubled list | 244 µs, no heap use |
| Ring frame, `rotate` by one pixel (reads every pixel back) | 856 to 888 µs, 256 bytes |
| One Python function call | about 9.4 µs |
| `NeoPixel.show()` of the 8-pixel ring | 1943 µs |

Reading: one `%` of small integers costs about as much as two compares and a branch, so replacing a single `%` by compare-and-adjust code loses. A `%` per element inside a loop that could be split into range loops loses to the split loops, because the loops also drop the per-element index arithmetic.

## Decisions

| # | Code | Decision and alternative | Evidence | Revisit when |
|---|---|---|---|---|
| D1 | `_write_wrapped` (`lib/planetx/neopixel.py`) | A ring frame is four range loops. Two numbers, `wrap` and `stop`, come from one compare per call. **Alternative built earlier:** a `%` per pixel, replaced by two loops. | measured: per-pixel `%` slower by 44 µs per frame; the four-loop form 189 to 211 µs | a board where a per-pixel `%` costs about the same as a loop step (test T3) |
| D2 | `RainbowRing.scroll_rotate`, per-frame offset | One `%` per frame: `(lo + direction * frame) % pixel_count`. **Alternatives measured:** running offset with compares, `if`/`elif` fix, `while` (table above). | measured: `%` fastest | a board where `%` is expensive (test T1) |
| D3 | `RainbowRing.rotate`, source index wrap | `src = (src + back) % pixel_count`. **Alternative that was in the code:** `src += back` then `if src >= pixel_count: src -= pixel_count`, written on a belief that `%` was slower. | measured: `%` faster by 4.7 to 11.2 µs per rotation (list) and 8.6 µs (ring) | test T2 |
| D4 | `RainbowRing.rotate`, `positions % pixel_count` once per call | Kept: it also turns a negative `positions` into `0 ≤ shift < pixel_count`, because Python's `%` has the sign of the divisor. | correctness; cost is once per call | test T8 (the sign rule must hold on the new port) |
| D5 | `Display._render_ring_window` (`lib/display/core.py`) | The column ring buffer is drawn in two range loops (`read_head` to the end, then the start up to `read_head`). **Alternative:** `(read_head + i) % WIDTH` per column in one loop. | unmeasured here (the loop split is the same shape as D1) | test T4 |
| D6 | the text-scroll loop in `lib/display/core.py` that calls `_render_ring_window` | `read_head += 1; if read_head == WIDTH: read_head = 0` per column. **Alternative:** `read_head = (read_head + 1) % WIDTH`. The driver for the compare form is not recorded. The ring-offset data (D2) suggests `%` costs about 0.5 to 1 µs less per update on the BPI-Bit-S2, a negligible amount against a scroll interval of many ms. | unmeasured for this loop | test T4; no change needed on the BPI-Bit-S2 |
| D7 | `lib/planetx/motor.py`, `_firmware_degrees_from`: `raw % 3600` | Kept; the code carries a TODO asking for a lighter wrap. Runs once per motor read, which already waits for an I2C transfer. The ring data says a `%` of small integers is cheap, so the TODO has no measured basis on this board. A 32-bit `raw` can exceed the small-integer range on some ports, where a `%` may cost more (test T5). | cold path; unmeasured | test T5 on a port with a smaller small-integer range |
| D8 | `lib/planetx/motor.py`, angle arithmetic with `% 360` | Kept: runs on human-speed calls. | cold path | no test |
| D9 | `lib/display/geometry.py`, `build_lut` | The primitive does **not** wrap its rotation argument; a caller who wants wrap-around writes `build_lut(degrees % 360)`. **Alternative built and removed:** `rotation % 360` inside `build_lut`. The driver is an API rule (a primitive pays only for what every caller needs), not the cost of one `%`. | design rule; the cost is once per rotation change | no test |
| D10 | `lib/planetx/neopixel.py`, `hue % 360` in the HSL conversion | Kept: runs once per color conversion. | cold path | no test |

Related but not modulo: `min`/`max` clamps replaced by two compares (the call is 91 µs slower per clamp on this board), and integer division `//` in `lib/planetx/light.py` and `motor.py` (once per sensor read). Both are the same kind of decision (a measured call or operator against branches) and belong in the same measurement run.

## Tests to run on a new board

Run them in this order. Each prints microseconds per operation, takes many operations per timing so the clock tick does not matter, alternates the variants so drift hits both alike, and prints a `MISMATCH` marker if two variants disagree on the result. Compare with the BPI-Bit-S2 figures above; the decision rule says what to change.

| Test | What it times | Confirms | Decision rule |
|---|---|---|---|
| T0 Environment | firmware version, clock tick, `NeoPixel.show()` for 8 pixels (and for 25, if a matrix is present), an idle loop, free heap | the yardsticks for every other test | record; nothing to decide |
| T1 Offset update per frame | the four variants of D2 for N = 8 over 3000 frames; steps 7, 8, 15, 16, 64; both directions; a loop alone as baseline, subtracted | D2 | keep `%` unless a variant beats it by about 1 µs per frame |
| T2 `rotate` wrap | the `rotate` cycle kernel with `%` against compare-and-subtract; shifts 1 to 7 on N = 8; on a plain list and on the real `NeoPixel` | D3 | keep `%` unless compare-and-subtract wins on both |
| T3 Ring writer | a per-pixel `%` writer, the four-loop `_write_wrapped`, a window copy of a doubled list; N = 8, 24 or 25 and 64 pixels (to see how the gap scales) | D1 | if the per-pixel `%` is within about 5 % of the four loops, the loops may be replaced by the simpler single loop |
| T4 Column ring | `_render_ring_window` with two loops against a per-column `%` single loop; the `read_head` update with compare-and-reset against `%`; WIDTH 5 and 8 | D5, D6 | keep the loop split unless the single loop is within about 5 %; use `%` for the update if it is not slower |
| T5 Large operand | `raw % 3600` for raw near ±2**31 and for small raw, against compare-add; also report whether the port allocates for such a `%` (heap before and after) | D7 | if a large operand allocates or costs several times a small one, use a cheaper wrap in the motor decoder |
| T6 Division | `(raw * 1023) // 65535` and `(r - 200) * 12400 // 823` against a shift-based form, once per sensor read | related decisions | only if a read shows up in a frame budget |
| T7 Clamp | two compares against `min`/`max` | related decision | keep the compares if `min`/`max` is slower |
| T8 `%` semantics | `-1 % 8 == 7`, `-9 % 8 == 7`, `0 % 8 == 0`, `8 % 8 == 0`, `7 % 1 == 0` on the board | D2, D3, D4 correctness (counterclockwise turns rely on a non-negative `%`) | any failure blocks the port; it is a correctness test, not a speed test |

How to read a result: the unit that matters is microseconds per frame as a share of the frame (a ring `show()` is 1943 µs on the BPI-Bit-S2; take the new board's own `show()` from T0). The established rule is to change code only for a saving of about 1 % of a frame or more. Below that, keep the simpler code.

## Open items

- D6 and D5 have no timing of their own (T4).
- D7's TODO in `motor.py` can be closed once T5 is run, or closed now on the BPI-Bit-S2, where a `%` of small integers is cheap.
- The 44 µs figure for a per-pixel `%` comes from an earlier 8-pixel writer that no longer exists; T3 rebuilds it.
