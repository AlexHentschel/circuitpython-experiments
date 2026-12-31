"""
Controlling an LED strip light plugged into the Nezha2 board. This is for a specific type of LEDs that understand the
``WS2812B`` communication protocol. In a nutshell, the LEDs sit in a chain on one data wire. Your program sends one
color per LED down that wire. The first LED keeps the first color and passes the rest to the next LED, and each
following LED does the same. That first LED is pixel 0.
While each LED (except for the last) is connected with a wire to the next LED, the LEDs don't have to be
arranged in a straight line. They can be arranged in a circle, or in zigzag patterns to create more complex shapes.
For example, the ``RainbowRing`` arranges 8 LEDs in a circle like this:
```
           ╭────────────────────────╮
           │             [2]        │
           │ ┏━━┓    [1]     [3]    │
    ═cable════  ┃  [0]         [4]  │
           │ ┗━━┛    [7]     [5]    │
           │             [6]        │
           ╰────────────────────────╯
```
Pixel 0 sits next to the cable connector and the "strip" of LED lights continues clockwise.

Each GPIO interface port J1, J2, J3, or J4 has two data wires, plus power and ground. The LED strip uses
only one of the two data wires. The microcontroller pin is routed out through the Nezha2 board to that wire:
P8 → J1, P12 → J2, P14 → J3, and P16 → J4.
```
    from planetx import Nezha2, RainbowRing

    ring = RainbowRing(port=Nezha2.J2)
    ring.fill((255, 150, 0))   # yellow
    ring.clear()
```
With the ``PlanetXNeoPixel`` object, you can control a strip of any length; you just need to specify the number of
LEDs in the strip, for example: ``PlanetXNeoPixel(port=Nezha2.J1, pixel_count=24)``.
``PixelSequence`` holds a picture you can draw on an LED strip, written as a pattern string such as ``".#..##"``.
Each entry in that picture is called a 'cell'. Cell 0 is the first entry. It lands on pixel 0 unless you choose
another pixel with ``start``, for example ``render_sequence(picture, start=2)``.

We have two kinds of methods, called tiers:
  Tier 1, immediate (no ``await``): updates the pixels once and returns right away. No other task runs meanwhile:
                   ``fill``, ``set_pixel``, ``rotate``, ``clear``, ``render_sequence``, ``render_pattern``, and ``set_brightness``.
  Tier 2, awaited: inside your own code, write ``await`` before calling the following methods:
                   ``show_sequence``, ``show_pattern``, ``scroll_sequence``.
                   Your code stays on that line until the call finishes. Your other tasks keep running while it waits.
                   The call then gives you a ``Token``. ``Token.was_completed`` means the call ran to its own end.
                   ``Token.is_expired`` means a later call has taken the strip.
  Lifecycle:      ``deinit`` frees the data pin. This object is unusable afterwards, but a new strip or ring can use the pin.

* ``render_sequence`` puts the sequence up and returns. The pixels stay until something else uses the strip.
* ``show_sequence`` puts the sequence up, waits ``duration_ms`` (other tasks keep running), then turns the
  pixels off, unless some other operation took the strip during the wait (then it leaves the pixels alone).
  A sequence longer than the strip is cut off at the end. The call returns a ``Token``. ``Token.was_completed``
  tells whether the operation ran to its end. ``Token.is_expired`` tells whether another operation has since
  taken the pixels. To move a sequence, use ``scroll_sequence``.
* ``render_pattern`` and ``show_pattern`` behave similarly to ``render_sequence`` and ``show_sequence``, but take the pattern string itself,
  such as ``strip.render_pattern("#.#.#")``. They are essentially convenience methods: you do not build a ``PixelSequence`` first. They are best
  for a picture you draw once. For a picture you draw many times, or scroll, build a ``PixelSequence`` once instead, so the string is not
  parsed again on every call. As when constructing a ``PixelSequence`` from a string, the pattern must be a single row. An optional
  ``color`` (default white) and ``start`` work the same as when showing a ``PixelSequence``. ``show_pattern`` also needs ``duration_ms``,
  just like ``show_sequence``, specifying how long the pattern should stay on the LEDs.
* ``scroll_sequence`` places cell 0 on the pixel with index ``start``, then moves the sequence ``steps`` times, one pixel every
  ``interval_ms`` milliseconds. Cells that land before pixel 0, or past the last LED, are not shown. The ring clips the same way.
  In the illustration below, ``[…]`` is the LED strip. ``▣`` is an LED pixel showing a cell, ``☐`` is an LED pixel that is not
  covered by any cell, and ``▪`` is a cell outside the strip (not shown).
  If ``direction`` is set to ``RIGHT`` or ``CLOCKWISE`` (``+1``), the cells move as if ``start`` was increasing every step:
  ```
      start = 1, steps = 2
        ↓
     [☐ ▣ ▣ ▣]▪▪▪  ━━━▶  [☐ ☐ ▣ ▣]▪▪▪▪  ━━━▶  [☐ ☐ ☐ ▣]▪▪▪▪▪

     start = -2, steps = 3
     ↓
     ▪▪[▣ ▣ ▣ ▣]  ━━━▶  ▪[▣ ▣ ▣ ▣]▪  ━━━▶  [▣ ▣ ▣ ▣]▪▪  ━━━▶  [☐ ▣ ▣ ▣]▪▪▪
  ```
  If ``direction`` is set to ``LEFT`` or ``COUNTERCLOCKWISE`` (``-1``), the cells move as if ``start`` was decreasing every step:
  ```
      start = 1, steps = 4
        ↓
     [☐ ▣ ▣ ▣]▪▪▪  ━━━▶  [▣ ▣ ▣ ▣]▪▪  ━━━▶  ▪[▣ ▣ ▣ ▣]▪  ━━━▶  ▪▪[▣ ▣ ▣ ▣]  ━━━▶  ▪▪▪[▣ ▣ ▣ ☐]

     start = -2, steps = 2
     ↓
     ▪▪[▣ ▣ ▣ ▣]  ━━━▶  ▪▪▪[▣ ▣ ▣ ☐]  ━━━▶  ▪▪▪▪[▣ ▣ ☐ ☐]
  ```
  ``loop=True`` repeats that trip, so the call returns only when some other operation takes the strip.
* ``rotate`` moves the colors already on the LEDs, in one step, and takes over the strip.
  ``rotate(3 * CLOCKWISE)`` moves every color three LEDs along the strip toward the last LED, and a color that runs off the end comes
  back at the start. ``rotate(3 * COUNTERCLOCKWISE)`` moves them the other way, toward pixel 0, and a color that runs off pixel 0
  comes back at the end of the LED strip.
* ``start`` chooses where the sequence (or pattern) starts: the LED that gets cell 0. ``0`` is the first LED on the data
  wire and is the default, so ``render_sequence(picture, start=2)`` starts two LEDs further along.
  Cells before pixel 0, and cells past the last LED, are cut off, on a strip and on the ring. Always write the
  parameter with its name: ``start=2``. ``set_pixel``, ``fill``, ``rotate`` and ``clear`` do not take it.
* The times ``duration_ms`` and ``interval_ms`` are non-negative integers (value ``0`` or higher).
  A negative value raises ``ValueError``, and the LEDs do not change in that case.
* Write ``await`` before ``show_sequence``, ``show_pattern`` and ``scroll_sequence``. The other methods above draw and then return immediately.

Cancellation:
* A call that changes the LEDs takes over the strip: ``render_sequence``, ``render_pattern``, ``show_sequence``, ``show_pattern``,
  ``scroll_sequence``, ``fill``, ``set_pixel``, ``rotate`` and ``clear``. A running awaited call then stops, and its ``Token`` reports
  ``is_expired``. ``set_brightness`` and reading ``pixel_count`` or ``brightness`` do not take over the strip. Dimming leaves
  the running animation going.
* ``set_pixel`` leaves the latest frame, with that pixel updated when the index is on the strip. An index outside
  the strip leaves the frame unchanged and still expires the running token.
* After the ``await`` returns, when ``Token.is_expired`` is false, the pixels are still as that call left them.
* Cancelling the asyncio task that runs a call (``task.cancel()``, or a timeout of ``asyncio.wait_for``) is different from taking over the strip.
  ``show_sequence`` and ``show_pattern`` turn the pixels off before the cancellation reaches your code, as they do when the hold ends, unless
  another call has taken the strip. ``scroll_sequence`` leaves the frame that is on the strip.
"""

from __future__ import annotations

import asyncio
import sys

try:  # CircuitPython / MicroPython have ``sys.print_exception``; CPython does not.
    from sys import print_exception as _print_exception
except ImportError:
    from traceback import print_exception as _print_exception

from leds import WHITE, Token

# Type hints only. ``typing`` does not exist on CircuitPython, so nothing after it in this block runs there.
try:
    import typing  # noqa: F401  (guard: raises ImportError on CircuitPython)
    from microcontroller import Pin
except ImportError:
    pass

try:
    from leds import ColorDict, RGBcolor
except ImportError:
    pass

from adafruit_ticks import ticks_add, ticks_diff, ticks_ms

from .direction import CLOCKWISE, COUNTERCLOCKWISE
from .ports import Port

# ``neopixel`` here is the firmware driver, not this module. It exists only on CircuitPython.
# On the host it is ``None``. A test that needs it replaces this name with a fake, for example
# ``monkeypatch.setattr("planetx.neopixel.neopixel", fake)``.
if sys.implementation.name == "circuitpython":
    import neopixel
else:
    neopixel = None

# brightness of 0.20 matches the onboard matrix cap, so a full-white strip stays a modest current on the 3.3 V port.
_DEFAULT_BRIGHTNESS = 0.20
RAINBOW_RING_PIXELS = 8
_OFF = (0, 0, 0)

# directional convention for scrolling:
# ``+1`` moves cell 0 to the next higher pixel. On a strip that is toward the last LED.
# On the ring that is clockwise: pixel 0 is beside the cable, then 1, 2, ...
# ``CLOCKWISE`` and ``COUNTERCLOCKWISE`` are the package-wide pair (``planetx.direction``), shared with the motor.
RIGHT = CLOCKWISE
LEFT = COUNTERCLOCKWISE


def hsl(hue: int, saturation: int, luminosity: int) -> RGBcolor:
    """One ``(red, green, blue)`` color, each channel 0–255.

    ``hue`` is 0–360, ``saturation`` and ``luminosity`` are 0–100.
    Pass the tuple to ``fill`` or ``set_pixel``.
    """
    # Integer HSL. h in 0..360, s and l in 0..100. One color, not a strip mode.
    h = hue % 360
    s = 0 if saturation < 0 else 100 if saturation > 100 else saturation
    l = 0 if luminosity < 0 else 100 if luminosity > 100 else luminosity
    c = (100 - abs(2 * l - 100)) * s // 100
    # hp is (hue/60) in hundredths. x drops to 0 at each sector edge.
    hp = h * 100 // 60
    x = c * (100 - abs(hp % 200 - 100)) // 100
    m = l - c // 2
    sector = h // 60
    if sector > 5:
        sector = 5
    if sector == 0:
        r, g, b = c, x, 0
    elif sector == 1:
        r, g, b = x, c, 0
    elif sector == 2:
        r, g, b = 0, c, x
    elif sector == 3:
        r, g, b = 0, x, c
    elif sector == 4:
        r, g, b = x, 0, c
    else:
        r, g, b = c, 0, x
    return ((r + m) * 255 // 100, (g + m) * 255 // 100, (b + m) * 255 // 100)


def _single_row(pattern: str, method_name: str) -> str:
    """Return ``pattern`` without the whitespace at its two ends, or raise ``ValueError`` if it has a second row of cells.

    An LED strip is a line of pixels, not a grid, so the pattern should have cells on one line only. Lines that are empty or hold only
    whitespace are ignored. ``strip()`` removes all whitespace, newlines included, from both ends. A newline that is left in the middle
    has a character that is not whitespace before it and another after it, so the pattern has cells on two different lines.

    This check should be run before the strip is touched: raising partway through a draw would leave a half-written frame that the next
    ``set_pixel`` or ``set_brightness`` call would put on the LEDs. Used by ``PixelSequence`` and by ``render_pattern`` / ``show_pattern``.
    """
    row = pattern.strip()
    if "\n" in row:
        raise ValueError(f"{method_name}(): the pattern must be a single row")
    return row


def _write_pattern(pixels, n: int, row: str, color: RGBcolor | ColorDict, start: int) -> None:
    """Write the cells of a pattern ``row`` straight into ``pixels`` (a NeoPixel strip of ``n`` pixels): cell 0 lands on pixel ``start``.
    Does not call ``show()``. REQUIREMENT: ``row`` contains no newline character; call ``_single_row`` first to guarantee that.

    One scan over ``row`` decodes each character and stores its color. Space, tab and carriage return are skipped; every other
    character is a cell. The loop is written twice, once per form of ``color``, so the per-cell store needs no type test.

    The whole strip is rewritten in this one call, and each pixel is written exactly once, so no separate clearing pass is needed.
    The pixels fall into three consecutive stretches: the pixels before the pattern are set off, then come the pattern's cells, then
    the pixels after the pattern are set off. Cells that would land before pixel 0 are dropped. The scan stops at the first cell that
    would land after the last pixel, so the rest of the row is never looked at.

    This is a plain function, not a method: it sees only the pixels, so it cannot touch a token. The caller already holds the
    token for this operation.
    """
    off = _OFF
    x = start
    if type(color) is dict:
        for ch in row:
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            if x >= n:
                break
            if x >= 0:
                pixels[x] = color.get(ch, off)
            x += 1
    else:
        for ch in row:
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            if x >= n:
                break
            if x >= 0:
                pixels[x] = color if ch == "#" else off
            x += 1
    b = start if start < n else n  # left margin [0, b); a negative start gives an empty range
    for p in range(b):
        pixels[p] = off
    b = x if x > 0 else 0  # right margin [b, n); empty when the scan stopped at n or start was beyond it
    for p in range(b, n):
        pixels[p] = off


def _write_cells(pixels, pixel_count: int, cells: tuple[RGBcolor, ...], start: int) -> None:
    """Write one frame into ``pixels`` (a NeoPixel strip of ``pixel_count`` pixels): element 0 of ``cells`` lands on pixel ``start``.
    Does not call ``show()``.

    ``p_min`` is the first pixel that shows a cell, and ``p_max`` is one past the last such pixel (formulas below). They split the
    strip into three segments, and every pixel is written once: pixels ``[0, p_min)`` are set off, pixels ``[p_min, p_max)`` show
    cells (pixel ``p`` shows ``cells[p - start]``), and pixels ``[p_max, pixel_count)`` are set off.
    ```
        0           p_min               p_max           pixel_count
        │          [──── sequence ──── )┊               ┊
        ☐ ☐ ☐ ☐ ☐ ☐ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ☐ ☐ ☐ ☐ ☐ ☐ ☐ ☐ ┊
        ╰── off ──╯                     ╰──── off ────╯
    ```
    Let ``n`` denote the number of cells, formally ``n = len(cells)``. Pixel ``p`` is covered if and only if ``0 ≤ p - start < n``,
    so the covered pixels are ``p ∈ [max(0, start), min(pixel_count, start + n))``. The interval is empty when the lower bound is at
    least the upper bound, and the strip stays off.
    In the following, we illustrate with ``[...]`` the LED strip; ``▣`` is a cell on the strip, ``☐`` an LED left off, ``▪`` a cell
    that did not land on the strip (not shown). Each picture illustrates a strip with 4 LEDs:
    ```
        (0) start = 0, sequence longer than the strip   [▣▣▣▣]▪▪    p_min=0,      p_max=pixel_count
        (1) start = 0, sequence ends on the strip       [▣▣☐☐]      p_min=0,      p_max=start+n
        (2) start > 0, sequence runs off the end        [☐☐▣▣]▪▪    p_min=start,  p_max=pixel_count
        (3) start > 0, sequence ends on the strip       [☐▣▣☐]      p_min=start,  p_max=start+n
        (4) start < 0, sequence ends on the strip     ▪▪[▣▣☐☐]      p_min=0,      p_max=start+n
        (5) start < 0, sequence runs off the end      ▪▪[▣▣▣▣]▪▪    p_min=0,      p_max=pixel_count
        (6) no cell on the strip                        [☐☐☐☐]      p_min ≥ p_max (argument in the code below)
    ```
    Nothing wraps around, on a strip or on a ring: a cell before pixel 0, or at ``pixel_count`` and further on, is not shown.
    To move the colors already on the LEDs around the ring, use ``rotate``. A suitable sequence of ``2 * pixel_count`` cells
    that slides across the strip can look like such a rotation, because its second half repeats the first.

    This is a plain function, not a method: it sees only the pixels, so it cannot touch a token. The caller already holds the
    token for this operation.
    """
    # In the following, we implement:
    #  p_min = max(0, start)
    #  p_max = min(pixel_count, start + n)    with n = len(cells)
    # Lemma: condition ``p_min ≥ p_max`` is necessary and sufficient to ensure that no cell lands on the LED strip.
    # Proof: pixel ``p`` shows a cell if and only if ``start ≤ p < start + n`` and ``0 ≤ p < pixel_count``.
    # Conditions ``start ≤ p`` and ``0 ≤ p`` are equivalently expressed as ``p ≥ max(0, start) = p_min``. Furthermore,
    # ``p < start + n`` and ``p < pixel_count`` are true if and only if ``p < min(pixel_count, start + n) = p_max``.
    # Therefore, we conclude that ``p`` shows a cell if and only if ``p_min ≤ p < p_max``. Hence no cell lands if and only if
    # no pixel lies in ``[p_min, p_max)``, i.e. ``p_min ≥ p_max`` (if ``p_min < p_max``, pixel ``p_min`` shows a cell). QED.
    p_min = start if start > 0 else 0  # max(0, start); but cheaper to implement with comparison on the board
    p_max = start + len(cells)
    if p_max > pixel_count:
        p_max = pixel_count
    if p_max <= p_min:  # nothing shown, so every pixel is off; the reset also keeps the first and third loops inside the strip
        p_min = p_max = 0
    # Each pixel is written exactly once, by either of the three loops. If we first ran ``pixels.fill(_OFF)``, we could limit
    # the individual LED writes to the pixels covered by cells, i.e. to ``[p_min, p_max)``. (Current NeoPixel configuration with
    # ``auto_write=False`` does not immediately update the LEDs, so flickering is not a concern.)
    # A pre-emptive fill of all 25 pixels cost 69.6 µs, but saves an explicit write for each LED that no cell covers.
    # So the following code is faster only when at most one pixel is uncovered for a 25-pixel strip.
    for p in range(p_min):
        pixels[p] = _OFF
    for p in range(p_min, p_max):
        pixels[p] = cells[p - start]
    for p in range(p_max, pixel_count):
        pixels[p] = _OFF


async def _sleep(token: Token, total_ms: int, poll_ms: int = 47) -> None:
    """Sleep up to ``total_ms`` milliseconds, returning early once ``token.is_expired``. Only reads the ``token``; never changes its state.

    Chunks the sleep into at most ``poll_ms``-sized pieces so a caller notices a superseding strip operation approximately within ``poll_ms``
    (not only after the full ``total_ms`` has elapsed). Without cancellation the wait ends close to ``total_ms``, usually negligibly longer:
    other coroutines run until their next ``await``, so this coroutine might resume a little beyond the requested ``total_ms``.

    This method always awaits at least once, so other coroutines get a turn even when ``total_ms`` is very small, 0 or negative (a negative
    value behaves like 0).
    """
    # Maintainer: ``ticks_add`` raises ``OverflowError`` when ``total_ms`` is 2**28 ms (about 75 h) or more. Measured on the BPI-Bit-S2 with CircuitPython 10.3.0
    # and ``adafruit_ticks`` 1.1.5: it raises on the first line below, before anything is slept. Not checked here, because a wait that long is not a use case.
    deadline = ticks_add(ticks_ms(), total_ms)
    remaining = total_ms
    while remaining > poll_ms and not token.is_expired:
        await asyncio.sleep_ms(poll_ms)
        remaining = ticks_diff(deadline, ticks_ms())
    # Last piece, always awaited: ensures we yield at least once, even if ``total_ms`` is negative, 0 or very small. An expired token (also on entry)
    # shortens it to 0. ``remaining`` can be negative, since scheduling jitter may overshoot the deadline, and ``total_ms`` itself may be negative.
    # Note: ``asyncio.sleep_ms`` clamping negative values to 0 is an undocumented feature of asyncio ``core.py`` (10.3.0). Therefore, we do not rely
    # on it and clamp explicitly with ``max(0, remaining)``.
    await asyncio.sleep_ms(0 if token.is_expired else max(0, remaining))


class PixelSequence:
    """A picture for an LED strip or ring, written as a pattern string such as ``".#..##"``.
    An LED strip is a line of pixels. The ``pattern`` describes a row of colors, one per character, which you can draw on a strip or ring.

    When creating a ``PixelSequence``, the constructor goes over the ``pattern`` string and decodes every character into an LED color. This
    is called "parsing" the ``pattern``. Parsing takes time, so do it once: keep the ``PixelSequence`` and pass it to ``render_sequence``,
    ``show_sequence``, or ``scroll_sequence`` as often as you like. Each of those calls draws the already parsed colors. For a picture you
    draw only once, ``render_pattern`` takes the string directly and skips building a ``PixelSequence``.

    If ``color`` is a single ``RGBcolor`` (e.g. orange (255, 100, 10)), every ``#`` is lit in that color and every other character represents
    off, so ``#.#`` is on, off, on. Whitespace is for readability only and ignored, so ``. # . . ##`` is the same as ``.#..##``. The default
    color is white. If ``color`` is a dictionary ``{character: RGBcolor}``, you specify each character's color, for example
    ``color["R"] = (255, 0, 0)``. A character that is not in the dictionary means off.

    A ``PixelSequence`` can describe fewer, as many, or more color dots than the LED strip can display. We call those color dots
    its *cells*: each character of the ``pattern``, whitespace excluded, is one cell, so ``".#..##"`` has 6 cells. A cell specifies an LED
    pixel's color when it is displayed on the LED strip. Depending on how the sequence of cells is shifted with respect to the LED strip,
    some cells might fall outside the strip and not be displayed, and some LED pixels might not be covered by any cell, so they are off.
    In the following example, ``[…]`` is the LED strip. Symbol ``●`` represents a cell, ``▣`` is an LED pixel showing a cell, ``☐`` is an
    LED pixel that is not covered by any cell, and ``▪`` is a cell outside the strip (not shown).
    ```
        cells:   ● ● ● ● ● ● ● ● ●         in the PixelSequence
                 0 1 2 3 4 5 6 7 8         with their respective cell indices
                           │ │ │ │
                           ↓ ↓ ↓ ↓
        strip:   ▪ ▪ ▪ ▪ ▪[▣ ▣ ▣ ▣ ☐ ☐]    LED strip with 6 pixels,
                 ╰cut-off╯ 0 1 2 3 4 5     with the LED pixels indexed from 0 to 5

        The LED strip displays cells 5 to 8;
        the last 2 pixels are not covered by cells, so they are off;
        the first 5 cells (cells with index 0…4) are outside the LED strip, so they are not shown.
    ```
    In the example above, the cells are shifted via ``start=-5``. The calls ``render_sequence``, ``show_sequence`` and ``scroll_sequence``
    take this optional ``start`` parameter: it is the index of the LED pixel on which cell 0 lands. It can be negative, or beyond the last
    pixel. In our example, cell 0 sits five pixels before the strip, so cell 5 lands on pixel 0.

    Unless you pass ``start``, cell 0 is displayed on the LED pixel with index 0 of the strip. A line that is entirely empty or only
    whitespace is ignored. A string with no pixel characters is an empty sequence. A second line of pixel characters would be a grid.
    A strip is not a grid, so a ``pattern`` with more than one line raises ``ValueError``.
    ```
        from planetx import Nezha2, PixelSequence, PlanetXNeoPixel

        # The picture above: 9 cells on a strip with 6 pixels. Cell 0 goes to pixel -5, so cell 5 lands on pixel 0.
        strip = PlanetXNeoPixel(port=Nezha2.J1, pixel_count=6)
        cells = PixelSequence(".....####")
        strip.render_sequence(cells, start=-5)

        dots = PixelSequence(".#..##")
        colors = PixelSequence(
            " . R . . B G . G",
            color={"R": (255, 0, 0), "G": (0, 255, 0), "B": (0, 0, 255)},
        )
    ```

    Caution with patterns copied from a website:
    If you copy and paste a pattern from a web page, it may contain spaces that look like normal spaces but are not. Web pages use many more
    kinds of white space than the standard character set that programs usually use (called ASCII), for example spaces of different widths.
    Only the ASCII white space (space, tab, line break) is skipped. On the board, any other kind of space is not skipped: it counts as one cell
    that is off, so it leaves a dark LED in the picture and moves everything after it by one LED. If your picture looks shifted, retype
    the spaces in your editor.
    """

    def __init__(self, pattern: str, color: RGBcolor | ColorDict = (255, 255, 255)) -> None:
        # By calling `_single_row` first, we enforce that there is only a single non-whitespace row, and we clip leading and trailing
        # whitespace. Then, by splitting and rejoining the resulting string, we drop every whitespace character inside the row.
        row = "".join(_single_row(pattern, "PixelSequence").split())
        if type(color) is dict:
            self._cells = tuple(color.get(mark, _OFF) for mark in row)
        else:
            self._cells = tuple(color if mark == "#" else _OFF for mark in row)

    def __len__(self) -> int:
        """How many cells are in the one row, after spaces in that row were skipped."""
        return len(self._cells)


class PlanetXNeoPixel:
    """A strip of LEDs plugged into a Nezha2 GPIO interface ``port`` J1, J2, J3, or J4. It works for LEDs that understand the
    ``WS2812B`` communication protocol. In a nutshell, ``WS2812B`` LEDs sit in a chain on one data wire. ``pixel_count`` is how
    many pixels are on the strip: an integer, 1 or more. A float or a bool raises ``TypeError``, and 0 or less raises ``ValueError``.
    Each LED is one pixel, and the pixels are indexed from 0 in the order the data wire reaches them:
    ```
        data wire ━━━▶ LED 0 → LED 1 → LED 2 → ... → LED pixel_count-1
                      ╰──────── Strip with `pixel_count` LEDs ────────╯
    ```

    ``fill``, ``set_pixel``, ``rotate``, ``clear``, ``render_sequence``, ``render_pattern``, and ``set_brightness`` change the LEDs once and then
    return right away, so you do not write ``await`` before them. ``show_sequence``, ``show_pattern`` and ``scroll_sequence`` take time, so you write
    ``await`` before them. These three calls give you a ``Token``, which is an object that tells you afterwards how the call ended:
    ``token.was_completed`` is ``True`` if it ran to its own end, and ``token.is_expired`` is ``True`` once a later call has taken over the LED strip.
    This also holds when the earlier call had already completed. The module docstring explains the two tiers and what happens when a call is
    interrupted.

    By default, cell 0 of a ``PixelSequence`` lands on pixel 0 unless you pass ``start``. Cells that fall before pixel 0 or past the
    last LED are not shown. A ``RainbowRing``, which is a ``PlanetXNeoPixel`` with 8 LEDs in a circle, works the same way. The
    documentation of each method has the details.
    ```
        from planetx import Nezha2, PixelSequence, PlanetXNeoPixel

        strip = PlanetXNeoPixel(port=Nezha2.J1, pixel_count=8)
        strip.fill((255, 0, 0))
        strip.render_sequence(PixelSequence(".#..##"))
        strip.render_pattern(".#..##", (255, 100, 10))  # the same picture, straight from the string, in orange

        # Inside an async function, you can call:
        await strip.show_sequence(PixelSequence(".#..##"), duration_ms=1000)
        await strip.show_pattern(".#..##", duration_ms=1000)
    ```
    """

    _pixel_count: int
    """How many pixels the strip has; fixed at construction. ``deinit`` leaves it as it is."""

    _pin: Pin
    """The data pin, ``port.pins[1]`` (the second data wire of the GPIO interface port)."""

    _pixels: neopixel.NeoPixel | None
    """The firmware ``NeoPixel`` buffer, written with ``auto_write=False``, so a change reaches the LEDs only on ``show()``.
    ``None`` if and only if ``deinit`` has run, so a drawing call on a shut-down strip raises (desired)."""

    _token: Token | None
    """The token of the current strip operation. A public method that changes the pixels calls ``_acquire()`` before it changes
    a pixel; that expires the previous token, which cancels a running ``show_sequence`` / ``scroll_sequence``. A Tier 2 method
    calls ``Token._complete_unless_expired()`` right before it returns. ``set_brightness`` and the properties do not acquire, so a
    running animation keeps going.

    The module-level helpers ``_write_pattern``, ``_write_cells`` and ``_sleep`` neither acquire nor complete: the first two never see
    a token, and ``_sleep`` only reads ``token.is_expired``.

    ``None`` if and only if ``deinit`` has run: the next ``_acquire()`` raises before any pixel changes. This is the only thing that
    makes a call fail when it never touches ``_pixels``, for example ``set_pixel`` with an index outside the strip. ``deinit`` relies
    on the "only if" direction: it reads ``None`` as "already shut down", so a second ``deinit`` does nothing."""

    def __init__(self, *, port: Port, pixel_count: int, brightness: float = _DEFAULT_BRIGHTNESS) -> None:
        if not isinstance(port, Port):
            raise ValueError("PlanetXNeoPixel(): needs a GPIO port: J1 to J4.")
        if type(pixel_count) is not int:  # type check is strict; rejects ``bool`` even though ``bool`` is a subclass of ``int``
            raise TypeError(f"PlanetXNeoPixel(): 'pixel_count' must be an integer, got '{pixel_count}'")
        if pixel_count < 1:
            raise ValueError(f"PlanetXNeoPixel(): 'pixel_count' must be >= 1, got '{pixel_count}'")
        self._init_strip(port, pixel_count, brightness)

    def _init_strip(self, port: Port, pixel_count: int, brightness: float) -> None:
        """Build the strip from arguments the caller has already checked. Each public constructor checks its own arguments
        first, so its error messages name its own class."""
        self._pixel_count = pixel_count
        self._pin = port.pins[1]
        assert neopixel is not None, "neopixel is CircuitPython-only; tests must replace planetx.neopixel.neopixel"
        port.claim_jack()
        pixels = None
        try:
            pixels = neopixel.NeoPixel(self._pin, pixel_count, brightness=brightness, auto_write=False)
            self._pixels = pixels
            self._port = port
            self._token = Token()
        except Exception:
            if pixels is not None:
                pixels.deinit()
            port.release_jack()
            raise

    def _acquire(self) -> Token:
        """Start a new strip-operation generation.

        Expires the previous token (specifically setting ``is_expired`` to True) and creates a new one which is then returned. Any
        ``show_sequence`` or ``scroll_sequence`` holding the previous token will see its ``is_expired`` become True on its next check,
        and should return early.
        """
        self._token._expire()
        self._token = Token()
        return self._token

    @property
    def pixel_count(self) -> int:
        """How many pixels are on this strip. Does not interfere with what the LEDs are displaying."""
        return self._pixel_count

    @property
    def brightness(self) -> float:
        """Scale for every pixel, from 0.0 (off) to 1.0 (full). Read only. To change it, call ``set_brightness``."""
        return self._pixels.brightness

    def set_brightness(self, value: float) -> None:
        """Set the scale for every pixel, from 0.0 (off) to 1.0 (full). The pixels update before this returns.

        A running ``show_sequence`` or ``scroll_sequence`` keeps going, now at the new brightness.
        """
        self._pixels.brightness = value
        self._pixels.show()

    def fill(self, color: RGBcolor) -> None:
        """Light every pixel with ``RGBcolor``, which is a 3-tuple ``(red, green, blue)``.
        Each number goes from 0 (none of that light) to 255 (full) and denotes how much red/green/blue is mixed into the color.
        For example, ``strip.fill((255, 0, 0))`` lights every pixel red.

        This takes over the strip: a running ``show_sequence`` or ``scroll_sequence`` stops, and its ``Token`` reports ``is_expired``.
        """
        self._acquire()
        self._pixels.fill(color)
        self._pixels.show()

    def set_pixel(self, index: int, color: RGBcolor) -> None:
        """Set one pixel.

        The strip stays on the most recent frame. When ``index`` is on the strip, that pixel is changed and
        shown. When it is outside, nothing is written and the frame is left as it was. An index outside the
        strip draws nothing visible, but it still cancels any awaited call that is running (such as
        ``scroll_sequence``), as ``fill`` and the other drawing calls do. A float or a bool raises
        ``TypeError`` before the pixels change.
        """
        if type(index) is not int:
            raise TypeError(f"set_pixel(): 'index' must be an integer, got '{index}'")
        self._acquire()
        if 0 <= index < self._pixel_count:
            self._pixels[index] = color
            self._pixels.show()

    def clear(self) -> None:
        """Turn every pixel off."""
        self._acquire()
        self._pixels.fill(_OFF)
        self._pixels.show()

    def rotate(self, positions: int) -> None:
        """Move the colors on the LEDs by ``positions`` pixels, all together in one step.

        For example, ``3 * CLOCKWISE`` moves every color three LEDs along the strip toward the last LED, and a color that runs off the end
        comes back at the start. ``3 * COUNTERCLOCKWISE`` moves them the other way, toward pixel 0, and a color that moves before pixel 0 comes
        back at the last LED. For example, with 8 pixels, ``rotate(3)`` moves the color of pixel 6 to pixel 1. The call takes over the strip,
        so a running ``scroll_sequence`` or ``show_sequence`` stops. A float or a bool raises ``TypeError`` before the pixels change.
        """
        if type(positions) is not int:
            raise TypeError(f"rotate(): 'positions' must be an integer, got '{positions}'")
        self._acquire()
        pixels = self._pixels
        pixel_count = self._pixel_count
        shift = positions % pixel_count  # Python's `%` has the sign of the divisor, so 0 ≤ shift < pixel_count also for negative positions
        # In-place rotation by cycles, known as the "juggling" algorithm. Background (that page rotates left and computes the gcd up front;
        # this version rotates right and counts writes instead): https://nishant-nimbare.github.io/algorithm/understanding-juggling-algo/
        #
        # Pixel `dst` takes the color of pixel `dst - shift`, wrapped around the ends. Equivalently, it takes the color `back` places ahead,
        # with `back = pixel_count - shift`. Starting at pixel `start` and stepping `back` places ahead each time (wrapped) walks a cycle that
        # returns to `start`. https://stackoverflow.com/questions/21910835/juggling-algorithm-of-string-rotation
        #
        # We define: g = gcd(pixel_count, shift)
        # Note: A cycle never changes a pixel's remainder modulo g. Each step adds back = pixel_count − shift, and a wrap subtracts
        # pixel_count. g divides both, so the remainder modulo g stays the same along the whole walk.
        #
        # There are g = gcd(pixel_count, shift) such cycles, of pixel_count / g pixels each. A cycle holds exactly the
        # pixels with the same remainder modulo g, so the starts 0, 1, …, g-1 each open a different cycle and together cover every pixel.
        #   Example, 8 pixels, shift 3 (g = 1): one cycle 0 ← 5 ← 2 ← 7 ← 4 ← 1 ← 6 ← 3 ← (saved color of 0).
        #   Example, 8 pixels, shift 2 (g = 2): two cycles 0 ← 6 ← 4 ← 2 ← (saved 0) and 1 ← 7 ← 5 ← 3 ← (saved 1).
        # Within a cycle, each pixel is read before it is written, and the color of `start` is saved before its cycle begins, so no color
        # is lost. Every pixel is written exactly once, so counting writes up to pixel_count ends the loop without computing g.
        # shift = 0 needs no special case: every pixel is its own cycle and gets its own color back.
        #
        # Why not copy the colors into a list first: each `pixels[i]` read builds a new tuple, which is unavoidable. A list adds a growing
        # allocation per call and keeps all those tuples alive until the call returns. Here at most two tuples are alive at once.
        # The source index wraps with ``%``: on the board that is faster than a compare and a subtraction (``Notes/modulo-and-wrap-decisions.md``).
        back = pixel_count - shift
        written = 0
        start = 0
        while written < pixel_count:  # one pass per cycle
            saved = pixels[start]
            dst = start
            src = (start + back) % pixel_count
            while src != start:
                pixels[dst] = pixels[src]
                written += 1
                dst = src
                src = (src + back) % pixel_count
            pixels[dst] = saved  # close the cycle
            written += 1
            start += 1
        pixels.show()

    def render_sequence(self, pixels: PixelSequence, *, start: int = 0) -> None:
        """Draw ``pixels`` and leave them lit until some other call overwrites them.
        By default, cell 0 lands on pixel 0, and a sequence longer than the strip is cut off at the end.
        To scroll a longer sequence, call ``scroll_sequence``.

        ``start`` is the pixel where cell 0 goes. It must be an integer and defaults to 0. Always pass it by name, for example
        ``start=2``. ``start=0`` means the sequence starts at the first LED on the data wire. A positive value moves the sequence
        toward the last LED, so ``start=2`` leaves pixels 0 and 1 off. A negative value moves it back past pixel 0, partly off the
        strip. Cells that would land before pixel 0, or at ``pixel_count`` and further on, are cut off, and LEDs the sequence does not
        cover are off. A float or a bool raises ``TypeError`` before the pixels change.
        """
        if type(start) is not int:  # type check is strict; rejects ``bool`` even though ``bool`` is a subclass of ``int``
            raise TypeError(f"render_sequence(): 'start' must be an integer, got '{start}'")
        cells = pixels._cells  # before ``_acquire``: a ``pixels`` that is not a ``PixelSequence`` raises while a running animation is untouched
        self._acquire()
        _write_cells(self._pixels, self._pixel_count, cells, start)
        self._pixels.show()

    def render_pattern(self, pattern: str, color: RGBcolor | ColorDict = WHITE, *, start: int = 0) -> None:
        """Draw a pattern string straight onto the LEDs. Leave it lit until some other call overwrites the pixels.
        Best for a picture you show once, because this method goes over the string and decodes every character into a pixel color (this
        is called "parsing" the pattern). For pictures you want to draw repeatedly, or scroll, parse the pattern only once: construct
        a ``PixelSequence(pattern)``, keep it, and pass it to ``render_sequence``, ``show_sequence`` or ``scroll_sequence``.

        The pattern is one row: cell 0 is the first character and lands on pixel 0 by default. A pattern longer than the strip is cut off at
        the end. A line that is empty or only whitespace is ignored. A second line of cells would be a grid, and a strip is not a grid, so it
        raises ``ValueError`` before the pixels change.

        ``start`` is the pixel where cell 0 goes. It must be an integer and defaults to 0. Always pass it by name, for example
        ``start=2``. ``start=0`` means the pattern starts at the first LED on the data wire. A positive value moves the pattern
        toward the last LED, so ``start=2`` leaves pixels 0 and 1 off. A negative value moves the pattern back past pixel 0, partly off the
        strip. Cells that would land before pixel 0, or at ``pixel_count`` and further on, are cut off, and LEDs the pattern does not
        cover are off. Parameter ``start`` must be an integer; a float or a bool raises ``TypeError`` before the pixels change.

        If ``color`` is an RGB tuple ``(red, green, blue)``, every ``#`` is an LED lit in that color and every other character is off, so
        ``#.#`` shows "on, off, on". The default color is white. If ``color`` is a dict ``{character: RGB tuple}``, you can specify
        different letters to represent different colors, such as ``color["G"] = (0, 255, 0)`` for green and ``color["R"] = (255, 0, 0)``
        for red (and so on). Then, writing ``G.RG`` shows "green, off, red, green". Any character that is not in the dict represents off.

        Whitespace at the start and end of the pattern is ignored. Inside the pattern, spaces, tabs and carriage returns are skipped, so
        ``#.#`` and ``# .  #`` are the same picture. Any other character represents one pixel. (``PixelSequence`` skips every whitespace
        character inside the pattern.)
        """
        if type(start) is not int:  # type check is strict; rejects ``bool`` even though ``bool`` is a subclass of ``int``
            raise TypeError(f"render_pattern(): 'start' must be an integer, got '{start}'")
        row = _single_row(pattern, "render_pattern")
        self._acquire()
        _write_pattern(self._pixels, self._pixel_count, row, color, start)
        self._pixels.show()

    async def show_sequence(self, pixels: PixelSequence, *, start: int = 0, duration_ms: int) -> Token:
        """Draw ``pixels``, hold them for ``duration_ms`` milliseconds, then turn the pixels off.

        Always pass the hold by name, for example ``duration_ms=1000``. Without the name the call raises ``TypeError``. The picture stays up for
        the hold. If another call takes the pixels during the hold, ``show_sequence`` returns at that point (leaving the pixels to the other caller)
        and its returned token is expired. With ``duration_ms=0``, the call draws, lets other ready tasks run once, and then turns the pixels off
        (if no other call has taken over). This is probably just a short flicker.

        By default, cell 0 lands on pixel 0, and a sequence longer than the strip is cut off at the end.
        To scroll a longer sequence, call ``scroll_sequence``. ``start`` is the same placement as on ``render_sequence``.
        A float or a bool for ``duration_ms`` or ``start`` raises ``TypeError``, and a negative ``duration_ms`` raises ``ValueError``,
        both before the pixels change. If the task running this call is cancelled during the hold, the pixels are turned off as well
        (unless another call has taken them).
        """
        # We type check time durations, so a hot loop cannot spin on an accidental zero wait. ``False`` would be that
        # zero. Integer 0 stays legal (one yield).
        if type(duration_ms) is not int:
            raise TypeError(f"show_sequence(): 'duration_ms' must be an integer, got '{duration_ms}'")
        if duration_ms < 0:
            raise ValueError(f"show_sequence(): 'duration_ms' must be >= 0, got '{duration_ms}'")
        if type(start) is not int:  # type check is strict; rejects ``bool`` even though ``bool`` is a subclass of ``int``
            raise TypeError(f"show_sequence(): 'start' must be an integer, got '{start}'")
        cells = pixels._cells  # before ``_acquire``, as in ``render_sequence``
        token = self._acquire()
        _write_cells(self._pixels, self._pixel_count, cells, start)
        self._pixels.show()
        try:
            await _sleep(token, duration_ms)
        finally:  # also runs when the task is cancelled during the hold, so a cancelled show does not leave its picture lit
            if not token.is_expired:
                self._pixels.fill(_OFF)
                self._pixels.show()
        token._complete_unless_expired()
        return token

    async def show_pattern(
        self,
        pattern: str,
        color: RGBcolor | ColorDict = WHITE,
        *,
        start: int = 0,
        duration_ms: int,
    ) -> Token:
        """Draw a pattern string, hold it for ``duration_ms`` milliseconds, then turn the pixels off.

        Always pass the duration by name, for example ``duration_ms=1000`` (without the parameter name the call raises ``TypeError``). The picture
        stays up for the hold duration. If another call takes the pixels during the hold, ``show_pattern`` returns at that point (leaving the pixels
        to the other caller) and its returned token is expired. With ``duration_ms=0``, the call draws, lets other ready tasks run once, and then turns the
        pixels off (if no other call has taken over). This is probably just a short flicker.

        ``start`` is the pixel where cell 0 goes, as on ``render_pattern``. By default, cell 0 lands on pixel 0, and cells that land before
        pixel 0 or at ``pixel_count`` and further on are cut off.

        If ``color`` is an RGB tuple, every ``#`` is an LED lit in that color and every other character is off.
        If ``color`` is a dict ``{character: RGB tuple}``, each listed character lights its LED in the given color
        and any character not in the dict is off. Whitespace at the two ends is ignored, and inside the pattern spaces, tabs and
        carriage returns are skipped; any other character represents one pixel. The pattern is one row. See ``render_pattern`` for more detailed examples.

        Raises ``TypeError`` if ``duration_ms`` or ``start`` is not an integer, ``ValueError`` if ``duration_ms < 0`` or if
        the pattern has a second row of cells. Those errors are raised before this operation takes over the LED strip.
        If the task running this call is cancelled during the hold, the pixels are turned off as well (unless another call has taken them).
        """
        if type(duration_ms) is not int:
            raise TypeError(f"show_pattern(): 'duration_ms' must be an integer, got '{duration_ms}'")
        if duration_ms < 0:
            raise ValueError(f"show_pattern(): 'duration_ms' must be >= 0, got '{duration_ms}'")
        if type(start) is not int:  # type check is strict; rejects ``bool`` even though ``bool`` is a subclass of ``int``
            raise TypeError(f"show_pattern(): 'start' must be an integer, got '{start}'")
        row = _single_row(pattern, "show_pattern")
        token = self._acquire()
        _write_pattern(self._pixels, self._pixel_count, row, color, start)
        self._pixels.show()
        try:
            await _sleep(token, duration_ms)
        finally:  # also runs when the task is cancelled during the hold, so a cancelled show does not leave its picture lit
            if not token.is_expired:
                self._pixels.fill(_OFF)
                self._pixels.show()
        token._complete_unless_expired()
        return token

    async def scroll_sequence(
        self,
        pixels: PixelSequence,
        *,
        start: int = 0,
        steps: int,
        direction: int = RIGHT,
        interval_ms: int = 150,
        loop: bool = False,
    ) -> Token:
        """Place cell 0 on the pixel with index ``start``, then move the sequence ``steps`` times, one pixel every ``interval_ms`` milliseconds.
        Always pass ``steps`` and ``interval_ms`` by name, for example ``steps=4, interval_ms=150``. Without the parameter name the call raises ``TypeError``.
        A negative ``steps`` or ``interval_ms`` raises ``ValueError``. ``interval_ms=0`` is allowed: it draws the frames as fast as possible, but still lets
        other ready tasks run once between frames.
        ``direction`` can be ``RIGHT`` or ``CLOCKWISE`` (``+1``), or ``LEFT`` or ``COUNTERCLOCKWISE`` (``-1``). A value other than ``1`` or ``-1`` raises
        ``ValueError``. A float or a bool raises ``TypeError``.

        Example of a simple program that looks like a counterclockwise rotation:
        ```
            from planetx import COUNTERCLOCKWISE, Nezha2, PixelSequence, PlanetXNeoPixel

            strip = PlanetXNeoPixel(port=Nezha2.J1, pixel_count=4)
            colors = {"A": (255, 0, 0), "B": (0, 255, 0), "C": (0, 0, 255), "D": (255, 255, 0)}
            ps = PixelSequence("A B C D   A B C D", color=colors)

            # Inside an async function: the four colors go around the strip until another call takes over the LEDs.
            await strip.scroll_sequence(ps, steps=3, direction=COUNTERCLOCKWISE, loop=True)
        ```

        If ``direction`` is set to ``RIGHT`` or ``CLOCKWISE`` (``+1``), the cells move as if ``start`` was increasing every step:
        ```
            start = 1, steps = 2
               ↓
            [☐ ▣ ▣ ▣]▪▪▪  ━━━▶  [☐ ☐ ▣ ▣]▪▪▪▪  ━━━▶  [☐ ☐ ☐ ▣]▪▪▪▪▪

            start = -2, steps = 3
            ↓
            ▪▪[▣ ▣ ▣ ▣]  ━━━▶  ▪[▣ ▣ ▣ ▣]▪  ━━━▶  [▣ ▣ ▣ ▣]▪▪  ━━━▶  [☐ ▣ ▣ ▣]▪▪▪
        ```
        If ``direction`` is set to ``LEFT`` or ``COUNTERCLOCKWISE`` (``-1``), the cells move as if ``start`` was decreasing every step:
        ```
            start = 1, steps = 4
               ↓
            [☐ ▣ ▣ ▣]▪▪▪  ━━━▶  [▣ ▣ ▣ ▣]▪▪  ━━━▶  ▪[▣ ▣ ▣ ▣]▪  ━━━▶  ▪▪[▣ ▣ ▣ ▣]  ━━━▶  ▪▪▪[▣ ▣ ▣ ☐]

            start = -2, steps = 2
            ↓
            ▪▪[▣ ▣ ▣ ▣]  ━━━▶  ▪▪▪[▣ ▣ ▣ ☐]  ━━━▶  ▪▪▪▪[▣ ▣ ☐ ☐]
        ```

        The first frame is the sequence at ``start``. Setting ``steps=0`` puts up the sequence and leaves it there. Each later frame is
        one step. When the call runs to its own end, the last frame stays lit. With ``loop=True`` that trip repeats until another call
        takes over the LED strip, and only then does ``scroll_sequence`` return (leaving the pixels to the other caller).
        If the task running a scroll is cancelled, the frame that is on the strip stays lit.

        With method ``scroll_sequence`` it is possible to implement a rotation similar to ``rotate(…)``:
        For a strip with ``pixel_count`` LEDs, you define a ``PixelSequence`` with ``2 * pixel_count`` cells. For example, with
        ``pixel_count = 4`` you need a ``PixelSequence`` with ``8`` cells, such as
        ``ps = PixelSequence("A B C D   A B C D", color={"A": (255, 0, 0), "B": (0, 255, 0), "C": (0, 0, 255), "D": (255, 255, 0)})``.
        Then ``scroll_sequence(ps, start=0, steps=4, direction=LEFT)`` shows these frames (the letters are the colors of the cells):
        ```
        [▣ ▣ ▣ ▣] ▪ ▪ ▪ ▪   ━━━▶   ▪ [▣ ▣ ▣ ▣] ▪ ▪ ▪   ━━━▶   ▪ ▪ [▣ ▣ ▣ ▣] ▪ ▪   ━▶ ... ━▶ ▪ ▪ ▪ ▪ [▣ ▣ ▣ ▣]
         A B C D  A B C D          A  B C D A  B C D          A B  C D A B  C D             A B C D  A B C D
        ```
        If you want to rotate in the other direction (``RIGHT`` or ``CLOCKWISE``), start with the last 4 cells on the strip: cell 4
        must land on pixel 0, so call ``scroll_sequence(ps, start=-4, steps=4, direction=RIGHT)``:
        ```
        ▪ ▪ ▪ ▪ [▣ ▣ ▣ ▣]   ━━━▶   ▪ ▪ ▪ [▣ ▣ ▣ ▣] ▪   ━━━▶   ▪ ▪ [▣ ▣ ▣ ▣] ▪ ▪   ━▶ ... ━▶ [▣ ▣ ▣ ▣] ▪ ▪ ▪ ▪
        A B C D  A B C D           A B C  D A B C  D          A B  C D A B  C D              A B C D  A B C D
        ```

        For either direction, note that the last frame (``A B C D``) looks the same as the first one. For an endless rotation, use
        ``loop=True`` with ``steps=3`` (that is, ``pixel_count - 1``), so that the repeat does not show ``A B C D`` twice in a row.
        The rotation then continues until another call takes over the LED strip.
        """
        # The type check is strict: ``type(x) is int`` rejects ``bool`` even though ``bool`` is a subclass of ``int``.
        if type(start) is not int:
            raise TypeError(f"scroll_sequence(): 'start' must be an integer, got '{start}'")
        if type(steps) is not int:
            raise TypeError(f"scroll_sequence(): 'steps' must be an integer, got '{steps}'")
        if steps < 0:
            raise ValueError(f"scroll_sequence(): 'steps' must be >= 0, got '{steps}'")
        # Maintainer: durations are type-checked so a hot loop cannot spin on an accidental zero wait. ``False`` would be that
        # zero. Integer 0 stays legal (one yield).
        if type(interval_ms) is not int:
            raise TypeError(f"scroll_sequence(): 'interval_ms' must be an integer, got '{interval_ms}'")
        if interval_ms < 0:
            raise ValueError(f"scroll_sequence(): 'interval_ms' must be >= 0, got '{interval_ms}'")
        if type(loop) is not bool:
            raise TypeError(f"scroll_sequence(): 'loop' must be True or False, got '{loop}'")
        if type(direction) is not int:
            raise TypeError(f"scroll_sequence(): 'direction' must be an integer, got '{direction}'")
        if direction not in (LEFT, RIGHT):
            raise ValueError(f"scroll_sequence(): 'direction' must be 1 or -1, got '{direction}'")
        cells = pixels._cells  # before ``_acquire``, as in ``render_sequence``
        token = self._acquire()
        strip_pixels = self._pixels
        pixel_count = self._pixel_count
        landing = start  # the pixel that gets cell 0 in the current frame
        last = start + direction * steps  # the pixel that gets cell 0 in the last frame of a trip
        _write_cells(strip_pixels, pixel_count, cells, start)
        strip_pixels.show()
        # The first frame is on the strip and nothing has been awaited yet. Another call can take the strip only while this coroutine
        # is suspended, and that happens only at the ``await`` below. So one token check, right after that sleep, is sufficient.
        # ``_sleep`` waits in pieces of at most 47 ms, so a take-over ends the call within one piece, however long ``interval_ms`` is.
        while loop or landing != last:
            await _sleep(token, interval_ms)
            if token.is_expired:
                break
            # A frame at ``last`` ends a trip. When looping, the next frame starts the next trip at ``start``.
            landing = start if landing == last else landing + direction
            _write_cells(strip_pixels, pixel_count, cells, landing)
            strip_pixels.show()
        token._complete_unless_expired()
        return token

    def deinit(self) -> None:
        """Shut the strip down and free the pin it uses for the LEDs. This method is idempotent, meaning
        repeatedly calling ``deinit()`` has no effect after the first time.

        Call this only when you are completely done with this strip, for example when you want to use the same pin for something else.
        It stops any ``show_sequence`` or ``scroll_sequence`` that is running. After that, this object can no longer be used: any drawing
        call on it raises an error. To use the same LEDs again, create a new ``PlanetXNeoPixel`` or ``RainbowRing``.
        """
        # REQUIREMENT: ``deinit()`` must leave both ``_pixels`` and ``_token`` as ``None``; other methods rely on that
        # to fail after ``deinit``. See the ``_pixels`` and ``_token`` attribute docs on this class.
        if self._token is None:  # ``self._token`` is ``None`` if and only if ``deinit`` has run, as per attribute docs on this class
            return
        self._acquire()
        self._token = None
        try:
            self._pixels.deinit()  # deinit only runs once (then _token is none and exits early); for properly initialized PlanetXNeoPixel, ``_pixels`` is never None
        except Exception as error:
            _print_exception(error)
        self._pixels = None
        self._port.release_jack()  # deinit only runs once (then _token is none and exits early); for properly initialized PlanetXNeoPixel, ``_port`` is never None
        self._port = None


def _write_wrapped(pixels, pixel_count: int, cells: tuple[RGBcolor, ...], first: int, last: int, offset: int) -> None:
    """Copy the sub-sequence ``cells[first:last]`` onto the LEDs ``offset``, ``offset + 1``, ... of ``pixels`` and switch every other LED off.
    Does not call ``show()``.

    ``pixels`` is a ring of ``pixel_count`` LEDs: after the last LED comes LED 0. So if the sub-sequence does not fit between ``offset`` and the
    last LED, its remaining cells wrap around to LED 0, 1, ... Requirements: ``0 ≤ offset < pixel_count`` and
    ``0 ≤ last - first ≤ pixel_count`` (``first == last`` is the empty sub-sequence: all LEDs off).

    This is a plain function: it sees only the pixels, so it cannot touch a token.
    """
    # Implementation: the frame is is written is four stretches of consecutive LEDs. Thereby we can cover all possible configurations of
    # overlaps between `pixels` and `cells[first:last]`. For a PlanetX RainbowRing with 8 LEDs (☐ = off), the following example:
    # the numbers under the LEDs are the stretches:
    #
    #   Example I: cells[first:last] = B C D E, offset = 6
    #
    #    0 1  2 3 4  5 6 7
    #   [D E ☐ ☐ ☐ ☐ B C]
    #    └1┘ └──2───┘  └3┘      (4 is empty)
    #
    #   Example II: cells[first:last] = A B C, offset = 2
    #
    #    0 1  2 3 4  5 6 7
    #   [☐ ☐ A B C ☐ ☐ ☐]
    #    └2┘ └─3─┘ └──4──┘      (1 is empty)
    #
    # ``wrap`` is the number of cells that overflow past the last LED (0 if none) and ``stop`` is one past the last LED that gets a cell
    # without wrapping (Example I: ``wrap`` = 2, ``stop`` = 8; Example II: ``wrap`` = 0, ``stop`` = 5). The stretches are:
    #   1. LEDs 0 up to ``wrap``:             the overflow cells, LED ``p ∈ [0 ,…, wrap-1]`` shows ``cells[last - wrap + p]``
    #   2. LEDs ``wrap`` up to ``offset``:    off
    #   3. LEDs ``offset`` up to ``stop``:    the cells that fit, LED ``p`` shows ``cells[first + p - offset]``
    #   4. LEDs ``stop`` up to the last LED:  off
    # Any stretch can be empty, and stretches 1 and 4 are never both filled (``wrap > 0`` forces ``stop = pixel_count``). Every LED is stored
    # exactly once and none needs a branch or a modulo: the only decision is the single compare ``stop > pixel_count``.
    stop = offset + last - first  # one past the last LED the cells reach if the ring did not wrap
    wrap = 0
    if stop > pixel_count:  # the last ``wrap`` cells come back at LED 0; ``wrap <= offset``, so the runs do not overlap
        wrap = stop - pixel_count
        stop = pixel_count
    tail = last - wrap  # the first wrapped cell
    for p in range(wrap):
        pixels[p] = cells[tail + p]
    for p in range(wrap, offset):
        pixels[p] = _OFF
    shift = first - offset  # computed once, so the following loop reads ``cells[shift + p]`` instead of ``cells[first + p - offset]``
    for p in range(offset, stop):
        pixels[p] = cells[shift + p]
    for p in range(stop, pixel_count):
        pixels[p] = _OFF


# ▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂ Planet X RainbowRing ▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂▂ #
#                                                     Rainbow LED Ring (EF05015)                                                     #


class RainbowRing(PlanetXNeoPixel):
    """PlanetX RainbowRing, plugged into J1, J2, J3, or J4.
    The ``RainbowRing`` arranges 8 LEDs in a circle like this:
    ```
            ╭────────────────────────╮
            │             [2]        │
            │ ┏━━┓    [1]     [3]    │
     ═cable════  ┃  [0]         [4]  │
            │ ┗━━┛    [7]     [5]    │
            │             [6]        │
            ╰────────────────────────╯
    ```
    Pixel 0 sits next to the cable connector. The pixel indices continue clockwise as shown in the diagram above.
    ```
        import leds
        from planetx import CLOCKWISE, Nezha2, PixelSequence, RainbowRing

        ring = RainbowRing(port=Nezha2.J2)
        # We draw a pattern with 8 cells, one per LED. Every `#` is orange, and character `.` represents off:
        arc = PixelSequence("##..#...", color=leds.ORANGE)
        ring.render_sequence(arc)  # pixels 0, 1 and 4 are orange
        ring.rotate(2 * CLOCKWISE)  # now pixels 2, 3 and 6 are orange
        ring.clear()
    ```
    ``port`` is the port you plugged the ring into. The ring has the same methods as a ``PlanetXNeoPixel`` strip. ``fill(…)``, ``set_pixel(…)``,
    ``rotate(…)``, ``clear()``, ``render_sequence(…)``, ``render_pattern(…)``, and ``set_brightness(…)`` change the LEDs once and then
    return right away, so you do not write ``await`` before them. Methods ``show_sequence(…)``, ``show_pattern(…)``, ``scroll_sequence(…)``
    and ``scroll_rotate(…)`` take time, so you write ``await`` before them.
    For a RainbowRing, a ``PixelSequence`` or a pattern string is clipped the same way as on an LED strip: cells before pixel 0, and cells at
    pixel 8 and further on, are not shown. ``rotate(…)`` turns the colors already showing. ``CLOCKWISE`` (``+1``, same value as ``RIGHT``) moves
    each color to the next higher pixel. ``COUNTERCLOCKWISE`` (``-1``, same value as ``LEFT``) moves each color to the next lower pixel.

    To send a picture around the ring, draw a sequence of 8 cells (one per LED) with ``render_sequence`` and move it with ``rotate``; a color
    that moves past pixel 7 comes back at pixel 0, and one that moves past pixel 0 comes back at pixel 7. Scrolling a sequence of 16 cells across
    the 8 LEDs with ``scroll_sequence(…)`` can look the same, if the second 8 cells repeat the first.

    ``scroll_rotate(…)`` does that for you: it turns a picture around the ring, one pixel every ``interval_ms`` milliseconds.
    """

    def __init__(self, *, port: Port, brightness: float = _DEFAULT_BRIGHTNESS) -> None:
        # Skips ``PlanetXNeoPixel.__init__`` on purpose: its checks are for a caller-supplied ``pixel_count``, and the ring's is fixed.
        # Checks on the ring's own arguments go here, with ``RainbowRing()`` in their messages.
        if not isinstance(port, Port):
            raise ValueError("RainbowRing(): needs a GPIO port: J1 to J4.")
        self._init_strip(port, RAINBOW_RING_PIXELS, brightness)

    async def scroll_rotate(
        self,
        pixels: PixelSequence,
        *,
        start: int = 0,
        steps: int | None = None,
        direction: int = CLOCKWISE,
        interval_ms: int = 150,
        loop: bool = False,
    ) -> Token:
        """Turn a picture around the ring, one pixel every ``interval_ms`` milliseconds. A color that leaves one end comes back at the other.

        ``pixels`` is the picture, a ``PixelSequence`` that is turned around the ring. First, think of ``pixels`` laid over the ring's LEDs,
        with ``pixels[0]`` on the LED with index ``start`` (default 0). Cells that do not fit on the ring are cut off, that is, not shown and never
        turned. LEDs that no cell covers are off, so ``PixelSequence("#.#", color=leds.RED)`` is one red LED, one off, one red, and five off.
        Then the colors of all the LEDs of the ring (the off values included) turn around the ring.
        ```
                ╭────────────────────────╮
                │             [2]        │
                │ ┏━━┓    [1]     [3]    │
         ═cable════  ┃  [0]         [4]  │
                │ ┗━━┛    [7]     [5]    │
                │             [6]        │
                ╰────────────────────────╯
        ```
        ``start`` must be an integer. ``steps`` and ``interval_ms`` must be integers of 0 or more, ``direction`` must be ``CLOCKWISE`` or ``COUNTERCLOCKWISE``,
        and ``loop`` must be ``True`` or ``False``. Otherwise the call raises ``TypeError`` or ``ValueError`` before it touches the ring, so a picture that is
        already showing stays as it is.

        ``direction`` is ``CLOCKWISE`` (the default) or ``COUNTERCLOCKWISE``. Each step moves every color one pixel that way, just like
        ``rotate(CLOCKWISE)`` or ``rotate(COUNTERCLOCKWISE)`` would. Always pass ``start``, ``steps``, ``direction``, ``interval_ms`` and ``loop`` by name.

        ``steps`` is how many times the colors move in one trip. Therefore, a trip shows ``steps + 1`` frames: the picture itself, before any move,
        and then one more frame resulting from each of the moves. By default, a trip is one turn around the ring: 8 steps, so the last frame looks
        like the first one. With ``loop=True`` the trip repeats, each time starting again from the picture, until another call takes over the ring,
        and only then does ``scroll_rotate`` return. If you leave out ``steps`` with ``loop=True``, the picture goes around smoothly until cancelled
        (implementation detail: a trip is then 7 steps, and the restart from the picture is the 8th move showing the initial frame).

        ``interval_ms=0`` is allowed: it draws the frames as fast as possible, but still lets other ready tasks run once between frames.

        The call returns a ``Token``: ``token.was_completed`` is ``True`` if the rotation ran to its full end, and ``token.is_expired`` is ``True``
        if another call took over the ring. It is common that the rotation ran to its full end, so ``was_completed`` is ``True`` and thereafter some
        other operation took over the ring, so ``is_expired`` is ``True``. When ``scroll_rotate(…)`` ends on its own, the last frame stays lit.

        Generally, other operations to display content on the ring stop the rotation, with the exception of changing the brightness. Brightness just affects
        how bright future frames are drawn, without interfering with other LED operations.

        Example:
        ```
            import leds
            from planetx import COUNTERCLOCKWISE, Nezha2, PixelSequence, RainbowRing

            ring = RainbowRing(port=Nezha2.J2)
            comet = PixelSequence("###.....", color=leds.GOLD)

            # Inside an async function:
            await ring.scroll_rotate(comet, interval_ms=100)  # one turn clockwise
            await ring.scroll_rotate(comet, direction=COUNTERCLOCKWISE, loop=True)  # endless, until another call takes over the ring
        ```
        """
        # Same checks as ``scroll_sequence``, repeated here so that the messages name ``scroll_rotate()``. All of them run before ``_acquire``.
        if type(start) is not int:
            raise TypeError(f"scroll_rotate(): 'start' must be an integer, got '{start}'")
        if type(interval_ms) is not int:
            raise TypeError(f"scroll_rotate(): 'interval_ms' must be an integer, got '{interval_ms}'")
        if interval_ms < 0:
            raise ValueError(f"scroll_rotate(): 'interval_ms' must be >= 0, got '{interval_ms}'")
        if type(loop) is not bool:
            raise TypeError(f"scroll_rotate(): 'loop' must be True or False, got '{loop}'")
        if type(direction) is not int:
            raise TypeError(f"scroll_rotate(): 'direction' must be an integer, got '{direction}'")
        if direction not in (LEFT, RIGHT):
            raise ValueError(f"scroll_rotate(): 'direction' must be CLOCKWISE (1) or COUNTERCLOCKWISE (-1), got '{direction}'")
        pixel_count = self._pixel_count
        if steps is not None:
            if type(steps) is not int:
                raise TypeError(f"scroll_rotate(): 'steps' must be an integer, got '{steps}'")
            if steps < 0:
                raise ValueError(f"scroll_rotate(): 'steps' must be >= 0, got '{steps}'")
        else:
            steps = pixel_count - 1 if loop else pixel_count
        cells = pixels._cells  # before ``_acquire``, as in ``scroll_sequence``
        # ``scroll_rotate`` keeps only the cells that lie on the ring when the picture is laid on it with ``cells[0]`` on LED ``start``: the
        # sub-sequence ``cells[first:last]``. Cell ``first`` sits on LED ``lo``, the next cells follow. Turning the ring moves that whole run
        # along the ring, so each frame copies the same sub-sequence to the LED ``offset``, which grows (clockwise) or shrinks
        # (counterclockwise) by one per step and wraps modulo ``pixel_count`` (Python's ``%`` is never negative).
        # This implementation avoids allocating interim frames, and instead writes directly to the ring's pixels.
        #
        # First we truncate the picture to the cells that lie on the ring, forming the initial frame:
        lo = start if start > 0 else 0  # first LED that shows a cell: ``start``, but not before LED 0
        hi = start + len(cells)  # one past the last LED the picture reaches
        if hi > pixel_count:
            hi = pixel_count  # cells beyond the last LED are cut off
        if hi > lo:  # at least one cell lies on the ring
            # We compute the indices of the cells that lie on the ring.
            first = lo - start  # cells that fall before LED 0 are cut off, for a negative ``start``, ``first`` is just ``-start``, and otherwise zero
            last = hi - start  # cell ``i`` sits on LED ``start + i``, so LED ``hi - 1`` shows cell ``hi - 1 - start``; slice ends are exclusive
        else:  # no cell on the ring
            first = last = lo = 0
        #
        # The truncation is done: now we show the initial frame and then rotate ``cells[first:last]`` on the ring.
        token = self._acquire()
        ring_leds = self._pixels
        _write_wrapped(ring_leds, pixel_count, cells, first, last, lo)
        ring_leds.show()
        frame = 0
        # Only a ``_sleep`` can let another call take over the ring, so one token check after it is enough (as in ``scroll_sequence``).
        while loop or frame != steps:
            await _sleep(token, interval_ms)
            if token.is_expired:
                break
            # A frame at ``steps`` ends a trip. When looping, the next frame starts the next trip from the picture.
            frame = 0 if frame == steps else frame + 1
            _write_wrapped(ring_leds, pixel_count, cells, first, last, (lo + direction * frame) % pixel_count)
            ring_leds.show()
        token._complete_unless_expired()
        return token
