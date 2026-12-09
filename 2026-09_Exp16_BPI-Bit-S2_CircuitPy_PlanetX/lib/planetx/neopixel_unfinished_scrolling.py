"""
Controlling an LED strip light plugged into the Nezha2 board. This is for a specific type of LEDs that understand the
``WS2812B`` communication protocol. In a nutshell, the LEDs sit in a chain on one data wire. Your program sends one
color per LED down that wire. The first LED keeps the first color and passes the rest to the next LED, and each
following LED does the same. That first LED is pixel 0.
While each LED (except for the last) is connected with a wire to the next LED, the LEDs don't have to be
arranged in a straight line. They can be arranged in a circle, or in zigzag patterns to create more complex shapes.
For example, the ``PlanetXRainbowRing`` arranges 8 LEDs in a circle like this:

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
P8 → J1, P12 → J2, P14 → J3, and P16 → J4. Pixel 0 is the first LED that wire reaches.

    from planetx import J2, PlanetXRainbowRing

    ring = PlanetXRainbowRing(port=J2)
    ring.fill((255, 150, 0))   # yellow
    ring.off()

With the ``PlanetXNeoPixel`` object, you can control a strip of any length; you just need to specify the number of
LEDs in the strip, for example: ``PlanetXNeoPixel(port=J1, count=24)``.
``PixelSequence`` holds a picture you can draw, the way ``Image`` does for the matrix. Each entry in that picture is called
a 'cell'. Cell 0 is the first entry. It lands on pixel 0 unless you specify otherwise by passing the ``start`` parameter.

We have two kinds of methods, called tiers:
  Tier 1, immediate (no ``await``): updates the pixels once and returns right away. No other task runs meanwhile:
                   ``fill``, ``set_pixel``, ``clear``, ``off``, ``render_sequence``, and setting ``brightness``.
  Tier 2, awaited: inside your own code, write ``await`` before calling the following methods:
                   ``show_sequence``, ``scroll_sequence``.
                   Your code stays on that line until the call finishes. Your other tasks keep running while it waits.
                   The call then gives you a ``Token``. ``Token.was_completed`` means the call ran to its own end.
                   ``Token.is_expired`` means a later call has taken the strip.
  Lifecycle:      ``deinit`` — frees the data pin. This object is unusable
                   afterwards, but a new strip or ring can use the pin.

* ``render_sequence`` puts the sequence up and returns. The pixels stay until something else uses the strip.
* ``show_sequence`` puts the sequence up, waits ``duration_ms`` (other tasks keep running), then turns the
  pixels off, unless some other operation took the strip during the wait (then it leaves the pixels alone).
  A sequence longer than the strip is cut off at the end. The call returns a ``Token``. ``Token.was_completed``
  tells whether the operation ran to its end. ``Token.is_expired`` tells whether another operation has since
  taken the pixels. To move a sequence, use ``scroll_sequence``.
* ``scroll_sequence`` moves the sequence one pixel at a time, waiting ``interval_ms`` between frames.
  The default direction is ``RIGHT`` (``+1``): cell 0 moves toward the last LED. On the ring that same step is
  ``CLOCKWISE``. ``LEFT`` and ``COUNTERCLOCKWISE`` (``-1``): cell 0 moves toward pixel 0.
  By default the call returns when the scroll has run its course, or when some other operation takes
  the strip (the call then leaves the pixels alone, to not interfere with whatever logic has taken over).
  For ``blank_edges=True``: the first frame is a strip with all LEDs off. The sequence sits entirely off one end. In the
  diagram below, ``[...]`` represents an LED strip. ``▪`` is a cell not on the strip yet. ``☐`` is an LED that is off.

      RIGHT / CLOCKWISE, content sequence longer than LED strip        ▪▪▪▪▪▪→[☐ ☐ ☐ ☐]
      RIGHT / CLOCKWISE, content sequence shorter than LED strip           ▪▪→[☐ ☐ ☐ ☐]
      LEFT / COUNTERCLOCKWISE, content sequence longer than LED strip         [☐ ☐ ☐ ☐]←▪▪▪▪▪▪
      LEFT / COUNTERCLOCKWISE, content sequence shorter than LED strip        [☐ ☐ ☐ ☐]←▪▪

  ``RIGHT`` / ``CLOCKWISE`` then enters at pixel 0, scrolls out past the last LED, and the strip ends with all pixels off.
  ``LEFT`` / ``COUNTERCLOCKWISE`` enters at the last LED and leaves past pixel 0.

  For ``blank_edges=False``: the first frame is already on the strip. ``▣`` depicts a cell on an LED.

      RIGHT / CLOCKWISE, content sequence longer than LED strip       ▪▪[▣ ▣ ▣ ▣]→
      LEFT / COUNTERCLOCKWISE, content sequence longer than LED strip  ←[▣ ▣ ▣ ▣]▪▪
      RIGHT / CLOCKWISE, content sequence shorter than LED strip        [▣ ▣→☐ ☐]
      LEFT / COUNTERCLOCKWISE, content sequence shorter than LED strip  [☐ ☐←▣ ▣]

  As depicted above, a longer sequence with ``RIGHT`` / ``CLOCKWISE`` starts with its last cell on the last LED and stops when
  cell 0 reaches pixel 0. ``LEFT`` / ``COUNTERCLOCKWISE`` starts with cell 0 on pixel 0 and stops when the last cell reaches the
  last LED. A sequence no longer than the strip does not move. ``RIGHT`` / ``CLOCKWISE`` leaves cell 0 on pixel 0.
  ``LEFT`` / ``COUNTERCLOCKWISE`` leaves the last cell on the last LED. That picture is the only frame.
  ``loop=True`` repeats the scroll, so the call returns only when some other operation takes the strip.
* ``start`` chooses where the sequence starts: the pixel that gets cell 0. ``0`` is the first LED on the data
  wire and is the default, so ``render_sequence(pixels, start=2)`` starts two LEDs further along. On a strip,
  parts that land outside are cut off. On the ring, ``start`` wraps around the circle. Always write the
  parameter with its name: ``start=2``. ``scroll_sequence``, ``set_pixel``, ``fill``, ``clear`` and ``off`` do not take it.
* Times are integers ``>= 0``. A float or a bool raises ``TypeError``. A negative value raises ``ValueError``.
  Both happen before the pixels change.
* The method name tells you whether to ``await``. ``show_sequence`` and ``scroll_sequence`` are awaited.
  The other methods above are immediate.

Cancellation:
* A call that changes the LEDs takes over the strip: ``render_sequence``, ``show_sequence``, ``scroll_sequence``,
  ``fill``, ``set_pixel``, ``clear``, ``off``, and setting ``brightness``. A running awaited call then stops, and
  its ``Token`` reports ``is_expired``. Reading ``count`` or ``brightness`` does not take over the strip.
* ``set_pixel`` leaves the latest frame, with that pixel updated when the index is on the strip. An index outside
  the strip leaves the frame unchanged and still expires the running token.
* After the ``await`` returns, when ``Token.is_expired`` is false, the pixels are still as that call left them.
"""

from __future__ import annotations

import asyncio
import sys

from leds import Token

try:
    from leds import ColorDict, RGBcolor
except ImportError:
    pass

from adafruit_ticks import ticks_add, ticks_diff, ticks_ms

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
RIGHT = 1
CLOCKWISE = RIGHT
LEFT = -1
COUNTERCLOCKWISE = LEFT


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


def _one_row(pattern: str) -> str:
    """Parse a string that represents the pixels for an LED strip.

    An LED strip is a line of pixels, and the pattern encodes what the LEDs in that strip show. Whitespace in the ``pattern`` helps
    human readability, but it is not a pixel and is filtered out here. A line that is empty or only whitespace is ignored. A string with
    no pixel characters returns an empty string. A second line of pixel characters would represent an LED grid. An LED strip is not a grid,
    so that second line raises ``ValueError``.
    """
    row = ""
    for raw in pattern.split("\n"):
        r = "".join(raw.split())
        if not r:  # this source line has no entries representing pixels (i.e. empty, or whitespaces only)
            continue
        if row:
            raise ValueError("PixelSequence(): the pattern must be a single row")
        row = r
    return row


class PixelSequence:
    """Pixels parsed once from a pattern string, for an LED strip or ring.

    Keep the ``PixelSequence`` and pass it to ``render_sequence``, ``show_sequence``, or ``scroll_sequence`` repeatedly.
    Parsing (expensive) happens once when you create the ``PixelSequence``, so when displaying the ``PixelSequence`` we
    don't have to parse again.

    If ``color`` is a single RGBcolor (e.g. orange (255, 100, 10)), every ``#`` is a pixel lit in that color and every other
    character represents off, so ``#.#`` is on, off, on. The default color is white. If ``color`` is a dict
    ``{character: RGBcolor}``, you set each character's color, for example ``color["R"] = (255, 0, 0)``.
    A character that is not in the dict is off.

    An LED strip is a line of pixels, and the ``pattern`` encodes what that string of LED pixels shows. The first character is
    cell 0, the LED pixel that is first in the strip. Unless you pass ``start``, cell 0 stays on that first LED pixel.
    Whitespaces are for readability only. A line that is empty or only whitespace is ignored. A string with no pixel characters is
    an empty sequence. A second line of pixel characters would be a grid. A strip is not a grid, so a pattern with more than one
    line raises ``ValueError``.

        dots = PixelSequence(".#..##")
        colors = PixelSequence(
            " . R . . B G . G",
            color={"R": (255, 0, 0), "G": (0, 255, 0), "B": (0, 0, 255)},
        )
    """

    def __init__(self, pattern: str, color: RGBcolor | ColorDict = (255, 255, 255)) -> None:
        row = _one_row(pattern)
        if type(color) is dict:
            self._cells = tuple(color.get(mark, _OFF) for mark in row)
        else:
            self._cells = tuple(color if mark == "#" else _OFF for mark in row)

    def __len__(self) -> int:
        """How many cells are in the one row, after spaces in that row were skipped."""
        return len(self._cells)


class PlanetXNeoPixel:
    """A strip of LEDs plugged into a  Nezha2 GPIO interface ``port`` J1, J2, J3, or J4.
    ``count`` is how many pixels are on the strip.

    ``fill``, ``set_pixel``, ``clear``, ``off``, ``render_sequence``,
    and setting ``brightness`` update the pixels before they return. You do not await
    them. ``show_sequence`` is awaited: it holds the picture for ``duration_ms`` and then
    turns the pixels off, unless another call took the strip during the wait.
    ``scroll_sequence`` is awaited: by default it moves the picture toward the last pixel (``RIGHT``).
    ``LEFT`` moves it toward pixel 0. On the ring those same two steps are ``CLOCKWISE`` and
    ``COUNTERCLOCKWISE``. Both ``show_sequence`` and ``scroll_sequence`` return a
    ``Token``. A later call can end them early.

    Cell 0 of a ``PixelSequence`` lands on pixel 0 unless you pass ``start``.
    Pixel 0 is the first LED on the data wire. On a strip, cells past either end are off.
    On the ring, ``start`` wraps around the circle.

        strip = PlanetXNeoPixel(port=J1, count=8)
        strip.fill((255, 0, 0))
        strip.render_sequence(PixelSequence(".#..##"))
    """

    _wraps = False

    def __init__(self, *, port: Port, count: int, brightness: float = _DEFAULT_BRIGHTNESS) -> None:
        if count < 1:
            raise ValueError("count must be at least 1")
        self._count = count
        self._pin = port.pins[1]
        self._token = Token()
        assert neopixel is not None, "neopixel is CircuitPython-only; tests must replace planetx.neopixel.neopixel"
        self._pixels = neopixel.NeoPixel(self._pin, count, brightness=brightness, auto_write=False)

    def _acquire(self) -> Token:
        """Start a new strip-operation generation.

        Expires the previous token (specifically setting ``is_expired`` to True) and creates a new one which is then returned. Any
        ``show_sequence`` or ``scroll_sequence`` holding the previous token will see its ``is_expired`` become True on its next check,
        and should return early.
        """
        self._token._expire()
        self._token = Token()
        return self._token

    def _check_int(self, method: str, name: str, value: int) -> None:
        """Reject a ``value`` that is not an integer (strict type check: for example, ``float`` or ``bool`` is rejected too).

        ``method`` is the name of the public method that was called and ``name`` is its parameter. Both only appear in the error
        message, for example ``render_sequence(): 'start' must be an integer, got 'True'``. This check does not acquire the strip.
        Callers run it before ``_acquire``, so a rejected value leaves the pixels and any running call untouched.
        """
        # ``type(value) is int`` is exact: ``bool`` is a subclass of ``int`` and needs no separate check.
        # Maintainer: ``False`` would pass an ``isinstance(..., int)`` test and then be used as 0. Integer 0 stays legal.
        if type(value) is not int:
            raise TypeError(f"{method}(): '{name}' must be an integer, got '{value}'")

    def _check_time(self, method: str, name: str, value: int) -> None:
        """Reject a time ``value`` that is not an integer or is negative (strict type check: for example, ``float`` or ``bool`` is rejected too).

        ``method`` is the name of the public method that was called and ``name`` is its parameter providing the time ``value``. Both only
        appear in the error message, for example ``show_sequence(): 'duration_ms' must be >= 0, got '-5'``. This check does not acquire the
        strip. Callers run it before ``_acquire``, so a rejected value leaves the pixels and any running call untouched.
        """
        # ``type(value) is int`` is exact: ``bool`` is a subclass of ``int`` and needs no separate check.
        # Maintainer: durations are type-checked so a hot loop cannot spin on an accidental zero wait. ``False`` would be that
        # zero. Integer 0 stays legal (one yield). The type test is written out here, rather than calling ``_check_int``, so both
        # checks stay in this one method.
        if type(value) is not int:
            raise TypeError(f"{method}(): '{name}' must be an integer, got '{value}'")
        if value < 0:
            raise ValueError(f"{method}(): '{name}' must be >= 0, got '{value}'")

    def _place(self, cells: tuple[RGBcolor, ...], start: int, *, wrap: bool) -> None:
        """Write one frame: cell 0 of ``cells`` lands on pixel ``start``. Then ``show()``.

        The frame starts with every pixel off. ``p_min`` and ``p_max`` split the strip into three slices: a left off margin ``[0, p_min)``, the span the sequence covers ``[p_min, p_max)``, and a right off margin ``[p_max, count)``. The write covers ``range(p_min, p_max)`` only. Pixel ``p`` in that span shows cell ``p - start``.

            0          p_min                 p_max         count
            │           [──── sequence ──── )               │
            ☐ ☐ ☐ ☐ ☐ ☐ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ▣ ☐ ☐ ☐ ☐ ☐ ☐ ☐ ☐ │
            ╰── off ──╯                      ╰──── off ────╯

        ``n`` is the number of cells. Pixel ``p`` is covered when ``0 ≤ p - start < n``, so the covered pixels are ``p ∈ [max(0, start), min(count, start + n))``. The interval is empty when the lower bound is at least the upper bound, and the strip stays off.

        Cases (``[...]`` = the strip; ``▣`` a cell on the strip, ``☐`` an LED left off, ``▪`` a cell that did not land on the strip). Each picture is a strip of 4 LEDs:

            (0) start = 0, sequence longer than the strip   [▣▣▣▣]▪▪    p_min=0,      p_max=count
            (1) start = 0, sequence ends on the strip       [▣▣☐☐]      p_min=0,      p_max=start+n
            (2) start > 0, sequence runs off the end        [☐☐▣▣]▪▪    p_min=start,  p_max=count
            (3) start > 0, sequence ends on the strip       [☐▣▣☐]      p_min=start,  p_max=start+n
            (4) start < 0                                   ▪▪[▣▣☐☐]    p_min=0,      p_max=start+n
            (5) sequence entirely off the strip             [☐☐☐☐]      p_min ≥ p_max

        ``wrap`` false is the picture above. ``wrap`` true, the ring, first folds ``start`` into ``0 .. count-1`` and then uses that same picture, except a cell that passes the last LED continues at LED 0. Only the first ``count`` cells are used.

        This method does not acquire a token and does not mark one completed. The caller already holds the token for this operation.
        """
        # One ``show()`` after the frame is stored. A show per pixel would push a partial frame.
        # Wrap does not use ``%`` on each pixel. ``start`` is reduced once, and only when it is outside
        # 0..count-1. The two loops then have no modulo and no bounds test. A per-pixel ``%`` was the slow
        # form on this board (matrix ring, 2026-11-16). Skipping many steps by doubling, instead of one
        # division, is for a clock that jumps over many intervals. A pixel index is folded once.
        count = self._count
        lamps = [_OFF] * count
        n = len(cells)
        if wrap:
            if start < 0 or start >= count:
                start %= count
            room = count - start
            take = n if n < room else room
            for index in range(take):
                lamps[start + index] = cells[index]
            rest = n - take
            if rest > start:
                rest = start
            base = take
            for index in range(rest):
                lamps[index] = cells[base + index]
        elif start < count:
            if start < 0:
                begin = -start
                lamp = 0
            else:
                begin = 0
                lamp = start
            end = count - start
            if end > n:
                end = n
            for index in range(begin, end):
                lamps[lamp] = cells[index]
                lamp += 1
        for index, color in enumerate(lamps):
            self._pixels[index] = color
        self._pixels.show()

    async def _sleep(self, token: Token, total_ms: int, poll_ms: int = 47) -> None:
        """Sleep up to ``total_ms`` milliseconds, returning early once ``token.is_expired``.

        Chunks the sleep into at most ``poll_ms``-sized pieces so a caller notices a superseding strip operation approximately within ``poll_ms``
        (not only after the full ``total_ms`` has elapsed). Without cancellation the wait ends close to ``total_ms``, usually negligibly longer:
        other coroutines run until their next ``await``, so this coroutine might resume a little beyond the requested ``total_ms``.

        This method always awaits at least once, so other coroutines get a turn even when ``total_ms`` is very small, 0 or negative (a negative
        value behaves like 0).
        """
        # Maintainer: only durations in about [0, 2**28] ms are waited out (0 included; about 75 h). Past that, ``ticks_diff``
        # could mis-read the time still left. The clock overflows at 2**29 ms (about 149 h), so that duration is stored by
        # ``ticks_add`` as 0. Not rejected in code.
        deadline = ticks_add(ticks_ms(), total_ms)
        remaining = total_ms
        while remaining > poll_ms and not token.is_expired:
            await asyncio.sleep_ms(poll_ms)
            remaining = ticks_diff(deadline, ticks_ms())
        # Last piece, always awaited: ensures we yield at least once, even if ``total_ms`` is negative, 0 or very small. An expired token (also on entry)
        # shortens it to 0. ``remaining`` can be negative, since scheduling jitters may overshoot the deadline, and ``total_ms`` itself may be negative.
        # Note: ``asyncio.sleep_ms`` clamping negative values to 0 is an undocumented feature of asyncio ``core.py`` (10.3.0). Therefore, we do not rely
        # on it and clamp explicitly with ``max(0, remaining)``.
        await asyncio.sleep_ms(0 if token.is_expired else max(0, remaining))

    @property
    def count(self) -> int:
        """How many pixels are on this strip."""
        return self._count

    @property
    def brightness(self) -> float:
        """Scale for every pixel, from 0.0 (off) to 1.0 (full). Setting it updates the pixels before it returns."""
        return self._pixels.brightness

    @brightness.setter
    def brightness(self, value: float) -> None:
        self._acquire()
        self._pixels.brightness = value
        self._pixels.show()

    def fill(self, color: RGBcolor) -> None:
        """Light every pixel with ``color``, an ``(red, green, blue)`` tuple."""
        self._acquire()
        self._pixels.fill(color)
        self._pixels.show()

    def set_pixel(self, index: int, color: RGBcolor) -> None:
        """Set one pixel.

        The strip stays on the most recent frame. When ``index`` is on the strip, that pixel is changed and
        shown. When it is outside, nothing is written and the frame is left as it was. An index outside the
        strip draws nothing visible, but it still cancels any awaited call that is running (such as
        ``scroll_sequence``), as every other call that changes the LEDs does. A float or a bool raises
        ``TypeError`` before the pixels change.
        """
        if type(index) is not int:
            raise TypeError(f"set_pixel(): 'index' must be an integer, got '{index}'")
        self._acquire()
        if 0 <= index < self._count:
            self._pixels[index] = color
            self._pixels.show()

    def clear(self) -> None:
        """Turn every pixel off."""
        self._acquire()
        self._pixels.fill(_OFF)
        self._pixels.show()

    def off(self) -> None:
        """Turn every pixel off."""
        self.clear()

    def render_sequence(self, pixels: PixelSequence, *, start: int = 0) -> None:
        """Draw ``pixels`` and leave them lit until some other call overwrites them.
        By default, cell 0 lands on pixel 0, and a sequence longer than the strip is cut off at the end.
        To scroll a longer sequence, call ``scroll_sequence``.

        ``start`` is the pixel where cell 0 goes. It must be an integer and defaults to 0. Always pass it by name, for example
        ``start=2``. ``start=0`` means the sequence starts at the first LED on the data wire. A positive value moves the sequence
        toward the last LED, so ``start=2`` leaves pixels 0 and 1 off. A negative value moves it back past pixel 0, partly off the
        strip. Cells that would land before pixel 0, or at ``count`` and further on, are cut off, and LEDs the sequence does not
        cover are off. On a ring, ``start`` wraps around the circle instead of cutting off. A float or a bool raises ``TypeError``
        before the pixels change.
        """
        self._check_int("render_sequence", "start", start)
        self._acquire()
        self._place(pixels._cells, start, wrap=self._wraps)

    async def show_sequence(self, pixels: PixelSequence, *, start: int = 0, duration_ms: int) -> Token:
        """Draw ``pixels``, hold them for ``duration_ms`` milliseconds, then turn the pixels off.

        Always pass the hold by name, for example ``duration_ms=1000``. Without the name the call raises ``TypeError``. The picture stays up for
        the hold. If another call takes the pixels during the hold, ``show_sequence`` returns at that point (leaving the pixels to the other caller)
        and its returned token is expired. With ``duration_ms=0``, the call draws, lets other ready tasks run once, and then turns the pixels off
        (if no other call has taken over). This is probably just a short flicker.

        By default, cell 0 lands on pixel 0, and a sequence longer than the strip is cut off at the end.
        To scroll a longer sequence, call ``scroll_sequence``. ``start`` is the same placement as on ``render_sequence``.
        A float or a bool for ``duration_ms`` or ``start`` raises ``TypeError``, and a negative ``duration_ms`` raises ``ValueError``,
        both before the pixels change.
        """
        self._check_int("show_sequence", "start", start)
        self._check_time("show_sequence", "duration_ms", duration_ms)
        token = self._acquire()
        self._place(pixels._cells, start, wrap=self._wraps)
        await self._sleep(token, duration_ms)
        if not token.is_expired:
            self._pixels.fill(_OFF)
            self._pixels.show()
        token._complete_unless_expired()
        return token

    def _scroll_starts(self, length: int, blank_edges: bool, step: int) -> tuple[int, ...]:
        """Landing pixels for cell 0. ``step`` is ``+1`` or ``-1`` and is the change in that pixel each frame.

        ``blank_edges`` false and a sequence that fits is one frame. ``step`` ``+1`` puts cell 0 on pixel 0. ``step`` ``-1`` puts the last cell on the last LED.
        """
        count = self._count
        if not blank_edges and length <= count:
            # One still frame. +1: cell 0 on pixel 0. -1: last cell on the last LED.
            return (0 if step > 0 else count - length,)
        if blank_edges:
            start = -length if step > 0 else count
            stop = count + step if step > 0 else -length + step
        else:
            span = length - count
            start = -span if step > 0 else 0
            stop = step if step > 0 else -span + step
        return tuple(range(start, stop, step))

    async def scroll_sequence(
        self,
        pixels: PixelSequence,
        *,
        interval_ms: int = 150,
        loop: bool = False,
        blank_edges: bool = True,
        direction: int = RIGHT,
    ) -> Token:
        """Move ``pixels`` one pixel every ``interval_ms`` milliseconds.

        Always pass the interval by name, for example ``interval_ms=150``. Without the name the call raises ``TypeError``. ``interval_ms=0`` still lets other
        ready tasks run once between frames.

        ``direction`` is ``RIGHT`` or ``CLOCKWISE`` (``+1``), or ``LEFT`` or ``COUNTERCLOCKWISE`` (``-1``).
        ``+1`` moves cell 0 to the next higher pixel: toward the last LED on a strip, and clockwise on the ring.
        ``-1`` moves cell 0 toward pixel 0. The default is ``RIGHT``. A value other than ``1`` or ``-1`` raises
        ``ValueError``. A float or a bool raises ``TypeError``. Both happen before the pixels change.

        With the default ``blank_edges=True``, the strip starts off. ``RIGHT`` brings the sequence in at pixel 0,
        moves it toward the last LED, and leaves it past that LED, so the strip ends off. ``LEFT`` enters at the
        last LED and leaves past pixel 0. With ``blank_edges=False``, a sequence longer than the strip starts, for
        ``RIGHT``, with its last cell on the last LED and stops when cell 0 reaches pixel 0. ``LEFT`` starts with
        cell 0 on pixel 0 and stops when the last cell reaches the last LED. When the scroll runs through to its
        end, it stops on its last frame, which stays lit until another call replaces it: an off strip with
        ``blank_edges=True``, and the sequence's final window with ``blank_edges=False``.

        A sequence no longer than the strip does not move with ``blank_edges=False``: its first frame is also its last.
        ``RIGHT`` / ``CLOCKWISE`` leaves cell 0 on pixel 0. ``LEFT`` / ``COUNTERCLOCKWISE`` leaves the last cell on the last LED. With
        ``blank_edges=True`` it still scrolls in and out. With ``loop=True`` the scroll repeats until another call takes the
        pixels, and only then does ``scroll_sequence`` return (leaving the pixels to the other caller).

        A float or a bool for ``interval_ms`` raises ``TypeError``, and a negative ``interval_ms`` raises ``ValueError``, both
        before the pixels change.
        """
        self._check_time("scroll_sequence", "interval_ms", interval_ms)
        if type(loop) is not bool or type(blank_edges) is not bool:
            raise TypeError("scroll_sequence(): 'loop' and 'blank_edges' must be True or False")
        if type(direction) is not int:
            raise TypeError(f"scroll_sequence(): 'direction' must be an integer, got '{direction}'")
        if direction not in (LEFT, RIGHT):
            raise ValueError(f"scroll_sequence(): 'direction' must be 1 or -1, got '{direction}'")
        token = self._acquire()
        frames = self._scroll_starts(len(pixels), blank_edges, direction)
        await self._run_frames(token, pixels._cells, frames, interval_ms, leading_wait=False)
        while loop and not token.is_expired:
            await self._run_frames(token, pixels._cells, frames, interval_ms, leading_wait=True)
        token._complete_unless_expired()
        return token

    async def _run_frames(self, token: Token, cells, frames: tuple[int, ...], interval_ms: int, *, leading_wait: bool) -> None:
        for start in frames:
            if token.is_expired:
                return
            if leading_wait:
                await asyncio.sleep_ms(interval_ms)
                if token.is_expired:
                    return
            leading_wait = True
            self._place(cells, start, wrap=False)

    def deinit(self) -> None:
        """Shut the strip down and free the pin it uses for the LEDs.

        Call this only when you are completely done with this strip, for example when you want to use the same pin for something else.
        It stops any ``show_sequence`` or ``scroll_sequence`` that is running. After that, this object can no longer be used: any drawing
        call on it raises an error. To use the same LEDs again, create a new ``PlanetXNeoPixel`` or ``PlanetXRainbowRing``.
        """
        self._acquire()
        pixels = self._pixels
        self._pixels = None
        deinit = getattr(pixels, "deinit", None)
        if deinit is not None:
            deinit()


class PlanetXRainbowRing(PlanetXNeoPixel):
    """PlanetX RainbowRing, plugged into J1, J2, J3, or J4.

    the ``PlanetXRainbowRing`` arranges 8 LEDs in a circle like this:

    ```
                ╭────────────────────────╮
                │             [2]        │
                │ ┏━━┓    [1]     [3]    │
         ═cable════  ┃  [0]         [4]  │
                │ ┗━━┛    [7]     [5]    │
                │             [6]        │
                ╰────────────────────────╯
    ```

    Pixel 0 sits next to the cable connector. The numbers continue clockwise, so pixel 2 is the LED at the top and pixel 6 is the LED at the bottom.

    ``port`` is the port you plugged the ring into. The tiers are the strip's tiers.
    ``render_sequence`` and ``show_sequence`` wrap ``start`` around the circle.
    ``scroll_sequence`` still slides the sequence on and off, so a picture can enter and leave.
    The default direction is ``CLOCKWISE`` (``+1``, the same value as ``RIGHT``): cell 0 moves to the next
    higher pixel. ``COUNTERCLOCKWISE`` moves cell 0 toward pixel 0.

        ring = PlanetXRainbowRing(port=J2)
        ring.fill((255, 150, 0))
        ring.off()
    """

    _wraps = True

    def __init__(self, *, port: Port, brightness: float = _DEFAULT_BRIGHTNESS) -> None:
        super().__init__(port=port, count=RAINBOW_RING_PIXELS, brightness=brightness)
