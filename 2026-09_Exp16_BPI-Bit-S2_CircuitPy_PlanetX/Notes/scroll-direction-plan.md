# Scroll direction — plan

**Status:** executed 2026-12-05, then superseded the same day. The live `scroll_sequence` no longer uses `blank_edges`. It takes `start` and `steps`. The built `blank_edges` version is the untouched copy `lib/planetx/neopixel_unfinished_scrolling.py`. The sign convention below still holds: `CLOCKWISE = RIGHT = +1`, `COUNTERCLOCKWISE = LEFT = -1`.

**Confirmed.** With the ring layout Alex checked on the board (pixel 0 beside the cable, numbers clockwise), clockwise is the same index step as a right shift, and counterclockwise is the same index step as a left shift. Uniform assignment: `CLOCKWISE = RIGHT = +1`, `COUNTERCLOCKWISE = LEFT = -1`. `+1` is the next higher pixel number on both objects. No per-class sign flip.

**Supersedes** the same-day draft that kept today's frames and gave `+1` a different index step on the strip and on the ring. The library is being designed, not frozen. There is no caller whose frames have to stay.

## Goal

One integer means one motion. `+1` moves cell 0 to the next higher pixel number each frame. `-1` moves it to the next lower pixel number.

On the ring Alex confirmed 2026-12-05, pixel 0 sits beside the cable and the numbers continue clockwise, so a higher pixel is clockwise. Pixel 2 is the top LED. Pixel 6 is the bottom LED. On a strip, pixel 0 is the first LED the data wire reaches, so a higher pixel is toward the far end. Drawn with pixel 0 on the left, that is to the right.

| Name | Value | Cell 0 moves |
|---|---|---|
| `RIGHT` | `+1` | toward the last pixel |
| `CLOCKWISE` | `+1` | clockwise on the ring picture |
| `LEFT` | `-1` | toward pixel 0 |
| `COUNTERCLOCKWISE` | `-1` | counterclockwise on the ring picture |

Left is not `+1`. Pairing left with clockwise as the same `+1` needs a sign flip inside the ring and another inside the strip. That is two meanings for one number. Dropped.

The default is `+1` on both classes. One method, no per-class default. A call that omits `direction` scrolls right on a strip and clockwise on a ring.

## API

`CLOCKWISE = 1` and `COUNTERCLOCKWISE = -1` live in `lib/planetx/direction.py` and are exported from `planetx`. The strip, the ring and the motor use that one pair. The motor translates it to wire bytes (1 and 2 for a relative move; 2 and 3 for an absolute path). `RIGHT` and `LEFT` are strip aliases in `planetx.neopixel`. A scroll `direction` of `2` raises `ValueError`.

```python
RIGHT = CLOCKWISE      # +1
LEFT = COUNTERCLOCKWISE  # -1

async def scroll_sequence(
    self,
    pixels: PixelSequence,
    *,
    interval_ms: int = 150,
    loop: bool = False,
    blank_edges: bool = True,
    direction: int = RIGHT,
) -> Token:
    ...
```

```python
await strip.scroll_sequence(pixels)                       # right, +1
await strip.scroll_sequence(pixels, direction=LEFT)
await ring.scroll_sequence(pixels)                        # clockwise, +1
await ring.scroll_sequence(pixels, direction=COUNTERCLOCKWISE)
```

`direction` must be the integer `1` or `-1`. A bool fails `type(value) is int`. The check runs before the pixels change.

`render_sequence` and `show_sequence` do not take `direction`.

`RainbowRing` does not override `scroll_sequence`.

## Core logic

`direction` is the index step. No `_index_step`. `_run_frames` and `_place` stay. Scroll still slides on and off (`wrap=False`). It does not lap the ring.

```python
def _scroll_starts(self, length: int, blank_edges: bool, step: int) -> tuple[int, ...]:
    count = self._count
    if not blank_edges and length <= count:
        return (0,)
    if blank_edges:
        start = -length if step > 0 else count
        stop = count + step if step > 0 else -length + step
    else:
        span = length - count
        start = -span if step > 0 else 0
        stop = step if step > 0 else -span + step
    return tuple(range(start, stop, step))
```

`blank_edges=True`, 8 pixels, length 4:

- `+1`: starts `-4 … 8`. The picture enters at pixel 0 and leaves past the last LED.
- `-1`: starts `8 … -4`. The picture enters at the last LED and leaves past pixel 0.

`blank_edges=False` and the sequence is longer than the strip: `+1` starts with the last cell on the last LED and ends with cell 0 on pixel 0. `-1` starts with cell 0 on pixel 0 and ends with the last cell on the last LED. A sequence that fits does not move. One frame: `+1` puts cell 0 on pixel 0, `-1` puts the last cell on the last LED.

## Change surface

| File | Change |
|---|---|
| `lib/planetx/neopixel.py` | Four constants, `direction` on `scroll_sequence`, `_scroll_starts` takes `step`. Module intro and the scroll docstring say right / clockwise for `+1` and left / counterclockwise for `-1`. |
| `tests/test_planetx_drivers.py` | Scroll tests describe the `+1` default. A `-1` case covers the other order. Reject `2` and `True`. |
| `code_stage4b.py` | The two scroll print lines currently say the picture enters at the last pixel. Update them to the `+1` default when the library changes. |
| `lib/planetx/__init__.py` | No new export. |
| Display `scroll_*` | Unchanged. The matrix still scrolls left only. |

## Out of this plan

A scroll that stays on the ring and laps it is a different motion. Not included. The ring layout is confirmed: pixel 0 beside the cable, then clockwise (pixel 2 at the top, pixel 6 at the bottom). `+1` is still the next higher pixel number, which is clockwise on that ring.

## Execution

Built 2026-12-05 after Alex said to do the refactoring. Host `tests/test_planetx_drivers.py`: 49 passed. Not copied to the board.
