"""Host checks for the three module-level helpers behind the strip's drawing methods in ``planetx.neopixel``.

``_single_row``, ``_write_pattern`` and ``_write_cells`` take plain inputs (a pixel buffer, a pixel count, a row or cells, a color and a
start), so they are checked here without a strip object, a token or the ``neopixel`` module. Each check compares the helper with a short
rule that is written independently of the helper's loops. ``test_planetx_drivers.py`` keeps the checks that go through the public
methods: token handling, ``show()``, argument validation and the documented pictures.
"""

import pytest

from planetx.neopixel import _single_row, _write_cells, _write_pattern, _write_wrapped

_OFF = (0, 0, 0)
_WHITE = (255, 255, 255)
_RED = (255, 0, 0)
_GREEN = (0, 255, 0)
_BLUE = (0, 0, 255)
_OLD = (7, 7, 7)  # what every pixel holds before a call; a pixel that keeps it was not written


class _PixelLog:
    """A stand-in for the NeoPixel buffer that only allows what the helpers are documented to do.

    It has item assignment and nothing else, so a helper that called ``show()`` or ``fill()`` fails with ``AttributeError``. A store
    outside ``0 <= index < count`` raises ``IndexError``, even for a negative index, where a plain list would wrap around silently.
    Every store is recorded in ``stores``.
    """

    def __init__(self, count):
        self.count = count
        self.colors = [_OLD] * count
        self.stores = []

    def __setitem__(self, index, color):
        if not 0 <= index < self.count:
            raise IndexError(f"store at pixel {index} of a {self.count}-pixel strip")
        self.stores.append(index)
        self.colors[index] = color


def _expected_frame(cells, start, count):
    """The documented frame: pixel ``p`` shows ``cells[p - start]`` when that cell exists, and is off otherwise."""
    return [cells[p - start] if 0 <= p - start < len(cells) else _OFF for p in range(count)]


def _check_frame(log, expected, context):
    assert log.colors == expected, context
    assert sorted(log.stores) == list(range(log.count)), f"every pixel is stored exactly once: {context}"


_PIXEL_COUNTS = range(1, 7)


@pytest.mark.parametrize("pixel_count", _PIXEL_COUNTS)
def test_write_cells_puts_cell_i_on_pixel_start_plus_i(pixel_count):
    """Cell ``i`` lands on pixel ``start + i``, cells off either end are dropped, and every other pixel is off.

    - Covers: an off-by-one at either end of the covered range, a wrong cell on a pixel, a store outside the strip, a sequence that
      is empty or entirely outside the strip leaving old colors, or a pixel written twice or not at all.
    - How: every sequence length from 0 to ``pixel_count + 3`` at every ``start`` from ``-length - 2`` to ``pixel_count + 2``. Each
      pixel holds an old color before the call. Afterwards the frame equals the rule above and each pixel was stored once.
    """
    for length in range(pixel_count + 4):
        cells = tuple((i + 1, 0, 0) for i in range(length))
        for start in range(-length - 2, pixel_count + 3):
            log = _PixelLog(pixel_count)
            _write_cells(log, pixel_count, cells, start)
            _check_frame(log, _expected_frame(cells, start, pixel_count), (pixel_count, length, start))


_PATTERNS = [
    "",
    "#",
    ".",
    ".#.",
    "#.#.#",
    "##..",
    "R.GB",
    "RGBWRG",
    "RGBWRGBWRG",
    " R . G\tB \r W ",
    "x1#?",
]
_DICT_COLOR = {"R": _RED, "G": _GREEN, "B": _BLUE, "W": _WHITE, "#": _WHITE}


def _cell_color(ch, color):
    """The color of one cell: a dict names it (off when missing); a single color is used for ``#`` and the rest are off."""
    if isinstance(color, dict):
        return color.get(ch, _OFF)
    return color if ch == "#" else _OFF


@pytest.mark.parametrize("color", [_RED, _DICT_COLOR], ids=["single-color", "color-dict"])
@pytest.mark.parametrize("pixel_count", _PIXEL_COUNTS)
def test_write_pattern_puts_each_cell_on_its_pixel(pixel_count, color):
    """The characters of the row, minus space, tab and carriage return, are cells that land from pixel ``start`` on.

    - Covers: an off-by-one in the scan at either end, a margin pixel left with its old color, a row longer than the strip read
      past the last pixel, a store outside the strip, a pixel stored twice or not at all, or a color form decoded wrongly.
    - How: every sample row (empty, shorter than, as long as and longer than the strip; with spaces, tabs, carriage returns, marks
      the color does not name) at every ``start`` from ``-len(row) - 2`` to ``pixel_count + 2``. The frame equals the one built from
      the list of cells, which is written down first, with ``_expected_frame``.
    """
    for row in _PATTERNS:
        cells = [_cell_color(ch, color) for ch in row if ch not in " \t\r"]
        for start in range(-len(row) - 2, pixel_count + 3):
            log = _PixelLog(pixel_count)
            _write_pattern(log, pixel_count, row, color, start)
            _check_frame(log, _expected_frame(cells, start, pixel_count), (pixel_count, row, start))


class _CountingRow(str):
    """A row that counts the characters the scan takes from it, so a test can see where the scan stops."""

    reads = 0

    def __iter__(self):
        for ch in str.__iter__(self):
            self.reads += 1
            yield ch


@pytest.mark.parametrize("color", [_RED, _DICT_COLOR], ids=["single-color", "color-dict"])
def test_write_pattern_stops_at_the_first_cell_past_the_last_pixel(color):
    """The scan reads up to and including the first cell that would land after the last pixel, and no further.

    - Covers: a scan that keeps going through the rest of a long row (the frame stays right, the time on the board does not).
    - How: a 4-pixel strip and 40 ``#`` cells. Cells dropped before pixel 0 are read, then the 4 cells on the strip, then one more
      that ends the scan. ``start`` 8 and beyond reads one character, the first cell, which lands past the strip.
    """
    for start in range(-6, 12):
        row = _CountingRow("#" * 40)
        log = _PixelLog(4)
        _write_pattern(log, 4, row, color, start)
        assert row.reads == max(4 - start, 0) + 1, start


@pytest.mark.parametrize("start", [-(2**31), -(2**30), -(10**9), 10**9, 2**30, 2**31])
def test_a_start_far_outside_the_strip_leaves_every_pixel_off_and_stores_each_once(start):
    """A huge ``start``, in either direction and past the 31-bit range of a board integer, blanks the strip without a store outside it.

    - Covers: a margin loop whose length follows ``start`` instead of the strip, or a bound that overflows.
    - How: both writers, a 3-pixel strip and a few cells, ``start`` at ``±2**30``, ``±2**31`` and ``±10**9``. Every pixel is off
      and was stored once. The strict ``_PixelLog`` raises on any store outside the strip.
    """
    cells = ((1, 0, 0), (2, 0, 0))
    log = _PixelLog(3)
    _write_cells(log, 3, cells, start)
    _check_frame(log, [_OFF] * 3, ("cells", start))
    log = _PixelLog(3)
    _write_pattern(log, 3, "#.#", _RED, start)
    _check_frame(log, [_OFF] * 3, ("pattern", start))


def test_write_pattern_with_a_dict_that_names_nothing_turns_every_cell_off():
    """An empty dict is a dict: every character is a cell and is off. The strip is fully written.

    - Covers: an empty dict treated like "no color given", or a cell that is not stored when its mark is not in the dict.
    - How: ``"#R."`` with ``{}`` on four pixels that hold an old color. Every pixel is off and was stored once.
    """
    log = _PixelLog(4)
    _write_pattern(log, 4, "#R.", {}, 1)
    _check_frame(log, [_OFF] * 4, "empty dict")


def test_write_pattern_skips_only_space_tab_and_carriage_return():
    """Any other whitespace character, such as a form feed or a vertical tab, is a cell.

    - Covers: skipping every whitespace character, as ``PixelSequence`` does, or skipping one of the three too few.
    - How: a dict names ``" "``, ``"\\t"`` and ``"\\r"`` as well as ``"\\f"`` and ``"\\v"``. The row ``"#\\f\\v #\\t\\r#"`` puts
      ``#``, the form feed, the vertical tab, ``#`` and ``#`` on pixels 0 to 4, so the three named skipped characters never show.
    """
    color = {"#": _WHITE, "\f": _BLUE, "\v": _GREEN, " ": _RED, "\t": _RED, "\r": _RED}
    log = _PixelLog(6)
    _write_pattern(log, 6, "#\f\v #\t\r#", color, 0)
    assert log.colors == [_WHITE, _BLUE, _GREEN, _WHITE, _WHITE, _OFF]


def test_write_pattern_with_one_color_lights_only_hash_marks():
    """With a single color, ``#`` is lit and every other character, letters and digits included, is off.

    - Covers: lighting any mark that is not ``#``, or ``.`` being treated as lit.
    - How: ``"#.x1#"`` in red lights pixels 0 and 4.
    """
    log = _PixelLog(5)
    _write_pattern(log, 5, "#.x1#", _RED, 0)
    assert log.colors == [_RED, _OFF, _OFF, _OFF, _RED]


@pytest.mark.parametrize(
    ("pattern", "row"),
    [
        ("#.#", "#.#"),
        ("  #.#  ", "#.#"),
        ("\n#.#\n", "#.#"),
        ("\r\n\r\n #.# \r\n", "#.#"),
        ("\f#.#\v", "#.#"),
        (" \n # \n", "#"),
        ("# #\t.", "# #\t."),
        ("", ""),
        (" \t\r\n\n ", ""),
    ],
)
def test_single_row_trims_the_two_ends_and_keeps_the_inside(pattern, row):
    """Whitespace of any kind at the two ends goes, newlines included. The inside of the row is left as it is.

    - Covers: a form feed, vertical tab or newline at an end counted as a cell, a blank line next to the row counted as a second
      row, or spaces inside the row removed here, where ``PixelSequence`` and ``_write_pattern`` each skip them.
    - How: the table above maps each pattern to its trimmed row.
    """
    assert _single_row(pattern, "render_pattern") == row


@pytest.mark.parametrize("pattern", [".#\n#.", "#\n \n#", "#\r\n#", " # \n . "])
def test_single_row_rejects_a_second_row_and_names_the_method(pattern):
    """Cells on two lines raise ``ValueError`` that names the calling method. A whitespace-only line between two rows is no help.

    - Covers: joining two rows into one, or an error message that does not say which public method rejected the pattern.
    - How: four patterns with a newline between non-whitespace characters, for two method names.
    """
    for method_name in ("PixelSequence", "show_pattern"):
        with pytest.raises(ValueError, match=rf"{method_name}\(\): the pattern must be a single row"):
            _single_row(pattern, method_name)


def _expected_wrapped_frame(cells, first, last, offset, count):
    """The documented frame: the sub-sequence ``cells[first:last]`` on LEDs ``offset``, ``offset + 1``, ... modulo ``count``; the rest is off."""
    frame = [_OFF] * count
    for index in range(first, last):
        frame[(offset + index - first) % count] = cells[index]
    return frame


@pytest.mark.parametrize("pixel_count", range(1, 10))
def test_write_wrapped_copies_the_sub_sequence_to_the_offset_around_the_ring(pixel_count):
    """``cells[first:last]`` lands on LEDs ``offset``, ``offset + 1``, ... with wrap-around, every other LED is off, every LED is stored once.

    - Covers: a wrong wrap bound, an off-by-one at either end of a run, a wrapped cell taken from the wrong end of the sub-sequence,
      an empty sub-sequence, a sub-sequence as long as the ring starting on any LED, and an LED written twice or not at all.
    - How: a sequence of ``pixel_count + 3`` cells; every ``first`` and every length from 0 to ``pixel_count`` (cells before ``first`` and
      after ``last`` must stay out of the frame); every ``offset`` from 0 to ``pixel_count - 1``. Each LED holds an old color before the call.
    """
    cells = tuple((i + 1, 0, 0) for i in range(pixel_count + 3))
    for first in range(len(cells)):
        for length in range(min(pixel_count, len(cells) - first) + 1):
            last = first + length
            for offset in range(pixel_count):
                log = _PixelLog(pixel_count)
                _write_wrapped(log, pixel_count, cells, first, last, offset)
                _check_frame(log, _expected_wrapped_frame(cells, first, last, offset, pixel_count), (pixel_count, first, last, offset))
