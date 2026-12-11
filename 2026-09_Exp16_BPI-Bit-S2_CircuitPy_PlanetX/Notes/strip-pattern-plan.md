# Strip pattern strings — plan

**Status:** implemented 2026-12-10 on the host (tests pass); not yet run on the board. Code target: `lib/planetx/neopixel.py`. Reference implementation on the matrix:
`lib/display/core.py` (`render_pattern`, `show_pattern`, `_write_pattern_on_the_fly`).

## Goal

A student draws a pattern string straight onto an LED strip or the RainbowRing, without building a `PixelSequence` first, the same
way `Display.render_pattern` draws a pattern string on the 5×5 matrix. The string is parsed while it is drawn: one scan writes each
cell straight into the `NeoPixel` buffer. There is no intermediate row list and no cell tuple.

`PixelSequence` stays the input for pictures drawn repeatedly and for `scroll_sequence`: it is parsed once, then drawn many times.

## API

| Tier | Method | Matrix counterpart |
|---|---|---|
| 1, immediate | `render_pattern(pattern: str, color: RGBcolor \| ColorDict = WHITE, *, start: int = 0) -> None` | `render_pattern` |
| 2, awaited | `show_pattern(pattern: str, color: RGBcolor \| ColorDict = WHITE, *, start: int = 0, duration_ms: int) -> Token` | `show_pattern` |

- No `scroll_pattern`. The matrix has none either: a scroll redraws every frame, so it takes the parsed `PixelSequence`.
- `RainbowRing` inherits both methods. No new names are exported from `planetx`.
- `color`, `start` and `duration_ms` mean what they mean on `render_sequence` / `show_sequence`. `start` is the pixel where cell 0
  lands (the matrix's `start_col`). Cells before pixel 0, and at `pixel_count` and beyond, are cut off. Uncovered pixels are off.
- Both calls take over the strip, like every other drawing call.

## Decisions (Alex, 2026-12-10)

| # | Question | Decision |
|---|---|---|
| D1 | A pattern with a second line of cells | Raise `ValueError`, like `PixelSequence`, before the strip changes and before the take-over. |
| D2 | Which characters are skipped | Inside the pattern: space, tab and carriage return only, as on the matrix's `render_pattern`. A form feed or vertical tab inside the pattern is a cell (off, unless the color dict names it). Whitespace of any kind at the two ends is ignored (`strip()`), the same rule `PixelSequence` uses. `PixelSequence` skips all whitespace inside the pattern; the docstrings say so, as the matrix's `Image` and `render_pattern` already do. |
| D3 | Wait-then-turn-off tail of `show_pattern` | Repeat the tail of `show_sequence` (`_sleep`, then `fill(_OFF)` + `show()` unless expired, then `_complete_unless_expired`). No shared helper. |
| D4 | Default color | `WHITE` from `leds`. |

## Design

### Single-row check (D1), before anything changes

```python
row = pattern.strip()
if "\n" in row:
    raise ValueError(f"{method_name}(): the pattern must be a single row")
```

Why this is exact: after stripping all whitespace from both ends, a newline is left only if a non-whitespace character sits before
it and another after it, that is, on two different lines. Conversely, any two lines with such characters keep the newline between them.
`PixelSequence` uses the same function and then drops the whitespace inside the row (`"".join(row.split())`); there is no second helper.
Blank lines before or after the row, and Windows line ends (`\r\n`), pass. Checked on the host for every string up to 6 characters
over the alphabet space, tab, CR, LF, `#`, `.`, form feed (137257 strings) against the rule "count the lines that hold a cell". The
`strip()` form was checked against the former `PixelSequence` check (597871 strings up to 6 characters, adding vertical tab and a Unicode
space): no difference.

Raising partway through the scan is not an option: by then the buffer is half written, and the next `set_pixel` or
`set_brightness`, which both call `show()`, would put that half frame on the LEDs.

Cost: `strip` and `in` run in C. `strip` may allocate one string (at most the pattern's length). Whether CircuitPython returns the
same object when nothing is stripped is not verified. Not measured on the board.

### Scan (the matrix scanner with one row and no Look-Up Table [LUT])

`row` holds no newline, so the loop needs no row handling. Two copies of the loop, one per color form, so the per-cell write
needs no type test (the matrix keeps two copies for the same reason).

```python
pixels = self._pixels
n = self._pixel_count
off = _OFF
x = start                        # pixel the next cell lands on
if type(color) is dict:
    for ch in row:
        if ch == " " or ch == "\t" or ch == "\r":
            continue
        if x >= n:               # every later cell is past the last LED
            break
        if x >= 0:
            pixels[x] = color.get(ch, off)
        x += 1
else:                            # same loop, single color: color if ch == "#" else off
    ...
b = start if start < n else n    # left margin [0, b)
for p in range(b):
    pixels[p] = off
b = x if x > 0 else 0            # right margin [b, n)
for p in range(b, n):
    pixels[p] = off
```

Every pixel is written exactly once: the covered pixels are `[max(start, 0), min(x, n))` and the two margins are the rest. This
is the rule `_write_cells` follows. Compares instead of `min` / `max`, as elsewhere in the module. The early `break` stops reading a
long pattern once a cell would land past the last LED; it replaces the upper half of `0 <= x < n`, so it adds no compare.

### Methods

`render_pattern`: check `start` (`TypeError`), check the row (`ValueError`), `_acquire()`, scan, `show()`.

`show_pattern`: check `duration_ms` (`TypeError`, `ValueError`) and `start` in the order `show_sequence` uses, check the row,
`token = self._acquire()`, scan, `show()`, then the `show_sequence` tail (D3). Returns the token.

All checks run before `_acquire`. A rejected call leaves the pixels alone, and a running `show_sequence` / `scroll_sequence` keeps
its token. After `deinit`, `_acquire` raises, as for every drawing call.

Both are helpers, shared by the two methods: the module functions `_single_row(pattern, method_name)` and
`_write_pattern(pixels, n, row, color, start)`, the latter mirroring the matrix's `_write_pattern_on_the_fly`. A helper call costs
about 9 µs on the Bit-S2.

## Tests (`tests/test_planetx_drivers.py`)

- **Same frame as the existing path:** for single-row patterns without form feed or vertical tab, `render_pattern(p, c, start=s)`
  leaves the same frame as `render_sequence(PixelSequence(p, c), start=s)`, for `s` from `-n - 2` to `n + 2`, both color forms,
  patterns shorter than, equal to and longer than the strip.
- Empty pattern and blank-only pattern: every pixel off.
- Blank lines before and after the row; `\r\n` line ends; tabs and spaces inside the row.
- Two rows (also separated by a blank line): `ValueError` naming the method; no store, no `show()`; a running scroll's token not
  expired.
- Form feed counts as one cell (D2).
- Exactly one store per pixel and one `show()` per call.
- `show_pattern`: hold, then off; interrupted hold leaves the pixels to the other caller and returns an expired token;
  `duration_ms=0`; `duration_ms` / `start` type and value errors before any store.
- Take-over: a running `scroll_sequence` stops and its token reports `is_expired`.
- Default color is `leds.WHITE`.
- Call after `deinit` raises.

## Documentation

- Module docstring: Tier 1 and Tier 2 method lists, the cancellation list, one bullet for `render_pattern` / `show_pattern`.
- `PlanetXNeoPixel` and `RainbowRing` docstrings: method lists.
- `PixelSequence` "parse once" paragraph: for a picture drawn once, `render_pattern` skips building a `PixelSequence`.
- New method docstrings: the matrix's `render_pattern` / `show_pattern` docstrings, with the strip's words (pixel, `start`,
  strip) and the single-row rule.

## Open

- Not on the board until a Stage 4 / 5 script uses it.

## Left out on purpose (no noticeable difference for a student or a maintainer)

- Measuring `strip` + scan against `PixelSequence` + `_write_cells` on the board, and whether `strip` returns the same object when
  nothing is stripped. One short string per call is small next to `show()`.
- More than one wording pass on the new docstrings: they are the matrix docstrings with the strip's words.
