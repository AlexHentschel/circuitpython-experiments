# On-board benchmark for unmeasured display-library performance claims.
# Inline copies of the working tree, not an import of the board's display package
# (that copy is the 2026-09-13 library). Pre-change bodies are from
# git show HEAD:lib/display/core.py (x support is uncommitted).
# Compiled with mpy-cross 10.3.0, bytecode only. Brightness 0.02.
# Timer: time.monotonic_ns quantum on this board is one 32768 Hz tick (~30.5 us).

import gc
import time

import micropython

WIDTH = 5
HEIGHT = 5
NUM = WIDTH * HEIGHT
OFF = (0, 0, 0)
ON = (0, 255, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
WIDTH_CONST = micropython.const(5)  # folded literal; contrast WIDTH_PLAIN
WIDTH_PLAIN = 5
TARGET_NS = 250000000
MIN_NS = 200000000
ROUNDS = 7
SINK = 0

PAT = "# . #\n.##\n#.#.#\n#\n"
PAT_BARE = "#.#"
PAT_DICT = "R G\nGG\nRGRGR\nG\n"
COL = {"R": RED, "G": GREEN}
DATA5 = bytes((0x15, 0x0A, 0x1F, 0x0A, 0x15))
RING = bytearray((0x01, 0x02, 0x04, 0x08, 0x10))
LONG_TEXT = "HELLO-WORLD-AND-MORE-TEXT"
SHORT_TEXT = "HI"
XS = (-4, -1, 0, 2, 4, 5, 6, 9)
XI = 0
neo = None


@micropython.native
def fill_lut(lut):
    # geometry.build_lut, rotation 0 only: idx = y + HEIGHT * (WIDTH - 1 - x)
    for x in range(WIDTH):
        x_base = x * HEIGHT
        base = HEIGHT * (WIDTH - 1 - x)
        for y in range(HEIGHT):
            lut[x_base + y] = base + y


class ListPix:
    """Pure-Python stand-in for neopixel.NeoPixel.__setitem__."""

    def __init__(self):
        self.buf = [OFF] * NUM

    def __setitem__(self, index, value):
        self.buf[index] = value

    def __getitem__(self, index):
        return self.buf[index]

    def fill(self, value):
        buf = self.buf
        i = 0
        n = len(buf)
        while i < n:
            buf[i] = value
            i += 1

    def show(self):
        return None

    def snap(self):
        return self.buf[:]


def snap_of(pixels):
    if isinstance(pixels, ListPix):
        return pixels.snap()
    out = [None] * NUM
    i = 0
    while i < NUM:
        out[i] = pixels[i]
        i += 1
    return out


LP = ListPix()
LUT = bytearray(NUM)
fill_lut(LUT)


class Box:
    def __init__(self):
        self.pixels = LP
        self.lut = LUT
        self.off = OFF


BOX = Box()


@micropython.native
def _write_column(pixels, lut, x_base, col_byte, color, off):
    # lib/display/core.py _write_column
    for y in range(HEIGHT):
        pixels[lut[x_base + y]] = color if (col_byte >> y) & 1 else off


@micropython.native
def render_inline(pixels, lut, color, off, data):
    # _render_colmajor column loop with _write_column's body inlined
    x_base = 0
    for _x in range(WIDTH):
        col_byte = data[_x]
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = color if (col_byte >> y) & 1 else off
        x_base += HEIGHT


@micropython.native
def render_helper(pixels, lut, color, off, data):
    # _render_colmajor column loop as written: one _write_column call per column
    x_base = 0
    for _x in range(WIDTH):
        _write_column(pixels, lut, x_base, data[_x], color, off)
        x_base += HEIGHT


@micropython.native
def render_add(pixels, lut, color, off, data):
    # _render_colmajor: x_base += HEIGHT
    x_base = 0
    for _x in range(WIDTH):
        _write_column(pixels, lut, x_base, data[_x], color, off)
        x_base += HEIGHT


@micropython.native
def render_mul(pixels, lut, color, off, data):
    # same loop, per-column multiply instead of the running add
    for _x in range(WIDTH):
        x_base = _x * HEIGHT
        _write_column(pixels, lut, x_base, data[_x], color, off)


@micropython.native
def render_three(pixels, lut, data, color, off, x):
    # Display._render_colmajor (current): three loops, compares, x_base += HEIGHT
    first = 0 if x < 0 else (WIDTH if x > WIDTH else x)
    last = x + len(data)
    if last > WIDTH:
        last = WIDTH
    if last < first:
        last = first
    x_base = 0
    for _ in range(first):
        _write_column(pixels, lut, x_base, 0, color, off)
        x_base += HEIGHT
    src = first - x
    for _ in range(first, last):
        _write_column(pixels, lut, x_base, data[src], color, off)
        src += 1
        x_base += HEIGHT
    for _ in range(last, WIDTH):
        _write_column(pixels, lut, x_base, 0, color, off)
        x_base += HEIGHT


@micropython.native
def render_old(pixels, lut, data, color, off, offset):
    # pre-change Display._render_colmajor: one loop, data[offset + x], x_base += HEIGHT
    x_base = 0
    for col in range(WIDTH):
        _write_column(pixels, lut, x_base, data[offset + col], color, off)
        x_base += HEIGHT


@micropython.native
def render_branch(pixels, lut, data, color, off, x):
    # one loop, per-column branch, same picture as render_three
    n = len(data)
    x_base = 0
    for col in range(WIDTH):
        src = col - x
        if src < 0 or src >= n:
            byte = 0
        else:
            byte = data[src]
        _write_column(pixels, lut, x_base, byte, color, off)
        x_base += HEIGHT


@micropython.native
def write_current(pixels, lut, pattern_str, color, x):
    # Display._write_pattern_on_the_fly (current), margins inlined
    off = OFF
    width = WIDTH
    height = HEIGHT
    col = x
    y = 0
    row_has_cell = False
    if isinstance(color, dict):
        for ch in pattern_str:
            if ch == "\n":
                if row_has_cell:
                    c = 0
                    while c < x and c < width:
                        pixels[lut[c * height + y]] = off
                        c += 1
                    c = col if col > 0 else 0
                    while c < width:
                        pixels[lut[c * height + y]] = off
                        c += 1
                    y += 1
                    if y >= height:
                        return
                    col = x
                    row_has_cell = False
                continue
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            row_has_cell = True
            if 0 <= col < width:
                pixels[lut[col * height + y]] = color.get(ch, off)
            col += 1
        if row_has_cell and y < height:
            c = 0
            while c < x and c < width:
                pixels[lut[c * height + y]] = off
                c += 1
            c = col if col > 0 else 0
            while c < width:
                pixels[lut[c * height + y]] = off
                c += 1
            y += 1
        while y < height:
            for xi in range(width):
                pixels[lut[xi * height + y]] = off
            y += 1
    else:
        for ch in pattern_str:
            if ch == "\n":
                if row_has_cell:
                    c = 0
                    while c < x and c < width:
                        pixels[lut[c * height + y]] = off
                        c += 1
                    c = col if col > 0 else 0
                    while c < width:
                        pixels[lut[c * height + y]] = off
                        c += 1
                    y += 1
                    if y >= height:
                        return
                    col = x
                    row_has_cell = False
                continue
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            row_has_cell = True
            if 0 <= col < width:
                pixels[lut[col * height + y]] = color if ch == "#" else off
            col += 1
        if row_has_cell and y < height:
            c = 0
            while c < x and c < width:
                pixels[lut[c * height + y]] = off
                c += 1
            c = col if col > 0 else 0
            while c < width:
                pixels[lut[c * height + y]] = off
                c += 1
            y += 1
        while y < height:
            for xi in range(width):
                pixels[lut[xi * height + y]] = off
            y += 1


@micropython.native
def _while_margins(pixels, lut, x, col, y, off, width, height):
    c = 0
    while c < x and c < width:
        pixels[lut[c * height + y]] = off
        c += 1
    c = col if col > 0 else 0
    while c < width:
        pixels[lut[c * height + y]] = off
        c += 1


@micropython.native
def _for_margins(pixels, lut, x, col, y, off, width, height):
    left = x
    if left < 0:
        left = 0
    elif left > width:
        left = width
    for c in range(left):
        pixels[lut[c * height + y]] = off
    start = col if col > 0 else 0
    if start < 0:
        start = 0
    for c in range(start, width):
        pixels[lut[c * height + y]] = off


@micropython.native
def write_for(pixels, lut, pattern_str, color, x):
    # for-range margins, for the correctness check
    write_styled(pixels, lut, pattern_str, color, x, _for_margins)


@micropython.native
def write_styled(pixels, lut, pattern_str, color, x, margins):
    # Shared scanner for while-vs-for. Both sides pass a module-level function.
    off = OFF
    width = WIDTH
    height = HEIGHT
    col = x
    y = 0
    row_has_cell = False
    if isinstance(color, dict):
        for ch in pattern_str:
            if ch == "\n":
                if row_has_cell:
                    margins(pixels, lut, x, col, y, off, width, height)
                    y += 1
                    if y >= height:
                        return
                    col = x
                    row_has_cell = False
                continue
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            row_has_cell = True
            if 0 <= col < width:
                pixels[lut[col * height + y]] = color.get(ch, off)
            col += 1
        if row_has_cell and y < height:
            margins(pixels, lut, x, col, y, off, width, height)
            y += 1
        while y < height:
            for xi in range(width):
                pixels[lut[xi * height + y]] = off
            y += 1
    else:
        for ch in pattern_str:
            if ch == "\n":
                if row_has_cell:
                    margins(pixels, lut, x, col, y, off, width, height)
                    y += 1
                    if y >= height:
                        return
                    col = x
                    row_has_cell = False
                continue
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            row_has_cell = True
            if 0 <= col < width:
                pixels[lut[col * height + y]] = color if ch == "#" else off
            col += 1
        if row_has_cell and y < height:
            margins(pixels, lut, x, col, y, off, width, height)
            y += 1
        while y < height:
            for xi in range(width):
                pixels[lut[xi * height + y]] = off
            y += 1


@micropython.native
def write_old(pixels, lut, pattern_str, color):
    # pre-change Display._write_pattern_on_the_fly (no display offset; column cursor starts at 0)
    off = OFF
    width = WIDTH
    height = HEIGHT
    x = 0
    y = 0
    row_has_cell = False
    if isinstance(color, dict):
        for ch in pattern_str:
            if ch == "\n":
                if row_has_cell:
                    while x < width:
                        pixels[lut[x * height + y]] = off
                        x += 1
                    y += 1
                    if y >= height:
                        return
                    x = 0
                    row_has_cell = False
                continue
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            row_has_cell = True
            if x < width:
                pixels[lut[x * height + y]] = color.get(ch, off)
                x += 1
        if row_has_cell and y < height:
            while x < width:
                pixels[lut[x * height + y]] = off
                x += 1
            y += 1
        while y < height:
            for xi in range(width):
                pixels[lut[xi * height + y]] = off
            y += 1
    else:
        for ch in pattern_str:
            if ch == "\n":
                if row_has_cell:
                    while x < width:
                        pixels[lut[x * height + y]] = off
                        x += 1
                    y += 1
                    if y >= height:
                        return
                    x = 0
                    row_has_cell = False
                continue
            if ch == " " or ch == "\t" or ch == "\r":
                continue
            row_has_cell = True
            if x < width:
                pixels[lut[x * height + y]] = color if ch == "#" else off
                x += 1
        if row_has_cell and y < height:
            while x < width:
                pixels[lut[x * height + y]] = off
                x += 1
            y += 1
        while y < height:
            for xi in range(width):
                pixels[lut[xi * height + y]] = off
            y += 1


class ImageMini:
    # Image.__init__ (cold path). show() is not part of this object.

    def __init__(self, pattern_str, color):
        rows = []
        for raw in pattern_str.split("\n"):
            row = "".join(raw.split())
            if row:
                rows.append(row)
        height = min(len(rows), HEIGHT)
        img_width = max((len(r) for r in rows[:height]), default=WIDTH)
        self._width = img_width
        if isinstance(color, dict):
            pixels = [OFF] * (img_width * HEIGHT)
            for y in range(height):
                row = rows[y]
                for x in range(min(img_width, len(row))):
                    pixels[x * HEIGHT + y] = color.get(row[x], OFF)
            self._data = tuple(pixels)
            self._multi = True
            self._color = None
        else:
            cols = bytearray(img_width)
            for y in range(height):
                row = rows[y]
                for x in range(min(img_width, len(row))):
                    if row[x] == "#":
                        cols[x] |= 1 << y
            self._data = bytes(cols)
            self._multi = False
            self._color = color


@micropython.native
def render_window(img, pixels, lut, offset):
    # Image._render_window. pixels.show() omitted; P11 times show() alone.
    off = OFF
    width = img._width
    x_min = -offset
    if x_min < 0:
        x_min = 0
    elif x_min > WIDTH:
        x_min = WIDTH
    x_max = width - offset
    if x_max < x_min:
        x_max = x_min
    elif x_max > WIDTH:
        x_max = WIDTH
    if img._multi:
        data = img._data
        x_base = 0
        for _x in range(x_min):
            for y in range(HEIGHT):
                pixels[lut[x_base + y]] = off
            x_base += HEIGHT
        src_base = (offset + x_min) * HEIGHT
        for _x in range(x_min, x_max):
            for y in range(HEIGHT):
                pixels[lut[x_base + y]] = data[src_base + y]
            x_base += HEIGHT
            src_base += HEIGHT
        for _x in range(x_max, WIDTH):
            for y in range(HEIGHT):
                pixels[lut[x_base + y]] = off
            x_base += HEIGHT
    else:
        data = img._data
        color_on = img._color
        x_base = 0
        for _x in range(x_min):
            for y in range(HEIGHT):
                pixels[lut[x_base + y]] = off
            x_base += HEIGHT
        for _x in range(x_min, x_max):
            _write_column(pixels, lut, x_base, data[offset + _x], color_on, off)
            x_base += HEIGHT
        for _x in range(x_max, WIDTH):
            for y in range(HEIGHT):
                pixels[lut[x_base + y]] = off
            x_base += HEIGHT


@micropython.native
def window_add(pixels, lut, data, off, offset, width):
    # Image._render_window multi branch: one setup multiply, then src_base += HEIGHT
    x_min = -offset
    if x_min < 0:
        x_min = 0
    elif x_min > WIDTH:
        x_min = WIDTH
    x_max = width - offset
    if x_max < x_min:
        x_max = x_min
    elif x_max > WIDTH:
        x_max = WIDTH
    x_base = 0
    for _x in range(x_min):
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = off
        x_base += HEIGHT
    src_base = (offset + x_min) * HEIGHT
    for _x in range(x_min, x_max):
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = data[src_base + y]
        x_base += HEIGHT
        src_base += HEIGHT
    for _x in range(x_max, WIDTH):
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = off
        x_base += HEIGHT


@micropython.native
def window_mul(pixels, lut, data, off, offset, width):
    # same three loops; per-column multiply replaces the running src_base add
    x_min = -offset
    if x_min < 0:
        x_min = 0
    elif x_min > WIDTH:
        x_min = WIDTH
    x_max = width - offset
    if x_max < x_min:
        x_max = x_min
    elif x_max > WIDTH:
        x_max = WIDTH
    x_base = 0
    for _x in range(x_min):
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = off
        x_base += HEIGHT
    for _x in range(x_min, x_max):
        src_base = (offset + _x) * HEIGHT
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = data[src_base + y]
        x_base += HEIGHT
    for _x in range(x_max, WIDTH):
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = off
        x_base += HEIGHT


@micropython.native
def ring_split(pixels, lut, ring, read_head, color, off):
    # Display._render_ring_window: two loops, no per-column modulo
    x_base = 0
    for idx in range(read_head, WIDTH):
        _write_column(pixels, lut, x_base, ring[idx], color, off)
        x_base += HEIGHT
    for idx in range(read_head):
        _write_column(pixels, lut, x_base, ring[idx], color, off)
        x_base += HEIGHT


@micropython.native
def ring_mod(pixels, lut, ring, read_head, color, off):
    # one loop with a per-column modulo
    x_base = 0
    for i in range(WIDTH):
        idx = (read_head + i) % WIDTH
        _write_column(pixels, lut, x_base, ring[idx], color, off)
        x_base += HEIGHT


@micropython.native
def clamp_if(x, n):
    # Display._render_colmajor `first` / `last` clamp, compares
    first = 0 if x < 0 else (WIDTH if x > WIDTH else x)
    last = x + n
    if last > WIDTH:
        last = WIDTH
    if last < first:
        last = first
    return first, last


@micropython.native
def clamp_minmax(x, n):
    # same clamp with min/max
    first = max(0, min(x, WIDTH))
    last = max(first, min(WIDTH, x + n))
    return first, last


@micropython.native
def start_if(x):
    # Display._draw_text: start = WIDTH if x > WIDTH else x
    return WIDTH if x > WIDTH else x


@micropython.native
def start_min(x):
    return min(x, WIDTH)


@micropython.native
def column_count(text):
    # text_layout._column_count, fake width 4 for every character
    n = len(text)
    if n == 0:
        return 0
    count = 4
    for i in range(1, n):
        count += 1 + 4
    return count


@micropython.native
def wider_than(text, limit):
    # text_layout._column_count_wider_than
    n = len(text)
    if n == 0:
        return False
    count = 4
    if count > limit:
        return True
    for i in range(1, n):
        count += 1 + 4
        if count > limit:
            return True
    return False


def obvious(pattern_str, color, x):
    """Independent picture oracle. Space/tab/CR skipped; other characters are cells."""
    grid = []
    for _y in range(HEIGHT):
        grid.append([OFF] * WIDTH)
    col = x
    row = 0
    for ch in pattern_str:
        if ch == "\n":
            if row >= HEIGHT:
                break
            # A newline with no cell does not advance, matching _write_pattern_on_the_fly.
            # This oracle is only used on patterns with no blank lines; the cell writes below
            # are what the scanners paint, and untouched cells stay OFF.
            row += 1
            col = x
            continue
        if ch == " " or ch == "\t" or ch == "\r":
            continue
        if row < HEIGHT and 0 <= col < WIDTH:
            if isinstance(color, dict):
                grid[row][col] = color.get(ch, OFF)
            else:
                grid[row][col] = color if ch == "#" else OFF
        col += 1
    buf = [OFF] * NUM
    for yy in range(HEIGHT):
        for xx in range(WIDTH):
            buf[LUT[xx * HEIGHT + yy]] = grid[yy][xx]
    return buf


def paint_scan(fn, pattern_str, color, x):
    buf = ListPix()
    fn(buf, LUT, pattern_str, color, x)
    return buf.snap()


def check(label, got, exp):
    if got != exp:
        raise RuntimeError(label)


def self_check():
    monos = (PAT, PAT_BARE, "#\n", "#.#.#\n.#.#.\n#.#.#\n.#.#.\n#.#.#\n", "######\n#\n")
    dicts = (PAT_DICT, "R\n", "RGRGR\nGRGRG\nRGRGR\nGRGRG\nRGRGR\n", "RRRRRR\nR\n", "RGR")
    for pattern in monos:
        for x in (0, 2, -1):
            exp = obvious(pattern, ON, x)
            check("current " + str(x), paint_scan(write_current, pattern, ON, x), exp)
            check("for " + str(x), paint_scan(write_for, pattern, ON, x), exp)
            if x == 0:
                buf = ListPix()
                write_old(buf, LUT, pattern, ON)
                check("old", buf.snap(), exp)
            buf = ListPix()
            img = ImageMini(pattern, ON)
            render_window(img, buf, LUT, -x)
            check("image " + str(x), buf.snap(), exp)
    for pattern in dicts:
        for x in (0, 2):
            exp = obvious(pattern, COL, x)
            check("dict current", paint_scan(write_current, pattern, COL, x), exp)
            check("dict for", paint_scan(write_for, pattern, COL, x), exp)
            if x == 0:
                buf = ListPix()
                write_old(buf, LUT, pattern, COL)
                check("dict old", buf.snap(), exp)
            buf = ListPix()
            img = ImageMini(pattern, COL)
            render_window(img, buf, LUT, -x)
            check("dict image", buf.snap(), exp)
    for x in XS:
        if clamp_if(x, 5) != clamp_minmax(x, 5):
            raise RuntimeError("clamp")
        if start_if(x) != start_min(x):
            raise RuntimeError("start")
    for x in (0, 2, -1):
        a = ListPix()
        b = ListPix()
        render_three(a, LUT, DATA5, ON, OFF, x)
        render_branch(b, LUT, DATA5, ON, OFF, x)
        check("branch", a.snap(), b.snap())
        if x == 0:
            c = ListPix()
            render_old(c, LUT, DATA5, ON, OFF, 0)
            check("old col", a.snap(), c.snap())
            d = ListPix()
            e = ListPix()
            render_inline(d, LUT, ON, OFF, DATA5)
            render_helper(e, LUT, ON, OFF, DATA5)
            check("inline", d.snap(), e.snap())
            render_add(d, LUT, ON, OFF, DATA5)
            render_mul(e, LUT, ON, OFF, DATA5)
            check("mul", d.snap(), e.snap())
    frame = tuple((i, 0, 0) for i in range(8 * HEIGHT))
    for offset in (0, -2):
        a = ListPix()
        b = ListPix()
        window_add(a, LUT, frame, OFF, offset, 8)
        window_mul(b, LUT, frame, OFF, offset, 8)
        check("window", a.snap(), b.snap())
    for head in (0, 2, 4):
        a = ListPix()
        b = ListPix()
        ring_split(a, LUT, RING, head, ON, OFF)
        ring_mod(b, LUT, RING, head, ON, OFF)
        check("ring", a.snap(), b.snap())
    if (wider_than(LONG_TEXT, 5) != (column_count(LONG_TEXT) > 5)):
        raise RuntimeError("wider long")
    if (wider_than(SHORT_TEXT, 40) != (column_count(SHORT_TEXT) > 40)):
        raise RuntimeError("wider short")
    rows = ("# . #\t", ".# .#", "#\t#")
    for raw in rows:
        if "".join(raw.split()) != raw.replace(" ", "").replace("\t", "").replace("\r", ""):
            raise RuntimeError("join")
    fresh = bytearray(NUM)
    dest = bytearray(NUM)
    fill_lut(fresh)
    fill_lut(dest)
    if fresh != dest:
        raise RuntimeError("lut")
    return "CHECK_OK"


def row(bid, variant, med, mn, samples, notes):
    print("%s,%s,%.3f,%.3f,%d,%s" % (bid, variant, med, mn, samples, notes))


def median(xs):
    ys = sorted(xs)
    return ys[len(ys) // 2]


def time_n(fn, n):
    gc.collect()
    t0 = time.monotonic_ns()
    i = 0
    while i < n:
        fn()
        i += 1
    return time.monotonic_ns() - t0


def time_empty(n):
    gc.collect()
    t0 = time.monotonic_ns()
    i = 0
    while i < n:
        i += 1
    return time.monotonic_ns() - t0


def calibrate(fn):
    n = 40
    dt = time_n(fn, n)
    while dt < TARGET_NS and n < 300000:
        if dt < 1:
            n = n * 10
        else:
            nxt = int(n * TARGET_NS / dt) + 1
            if nxt <= n:
                nxt = n * 2
            n = nxt
        if n > 300000:
            n = 300000
        dt = time_n(fn, n)
    return n


def measure(fn, n):
    diffs = []
    works = []
    for r in range(ROUNDS):
        work = time_n(fn, n)
        base = time_empty(n)
        works.append(work)
        diffs.append(work - base)
    per = []
    for d in diffs:
        per.append(d / float(n) / 1000.0)
    return median(per), min(per), median(works)


def emit_pair(bid, name_a, fa, name_b, fb, notes):
    na = calibrate(fa)
    nb = calibrate(fb)
    # Interleave A and B. Each sample is paired with an empty loop of the same count.
    da = []
    db = []
    wa = []
    wb = []
    for r in range(ROUNDS):
        if (r & 1) == 0:
            work_a = time_n(fa, na)
            base_a = time_empty(na)
            work_b = time_n(fb, nb)
            base_b = time_empty(nb)
        else:
            work_b = time_n(fb, nb)
            base_b = time_empty(nb)
            work_a = time_n(fa, na)
            base_a = time_empty(na)
        wa.append(work_a)
        wb.append(work_b)
        da.append(work_a - base_a)
        db.append(work_b - base_b)
    per_a = []
    per_b = []
    for d in da:
        per_a.append(d / float(na) / 1000.0)
    for d in db:
        per_b.append(d / float(nb) / 1000.0)
    note_a = "%s; n=%d; work_ms=%.1f" % (notes, na, median(wa) / 1000000.0)
    note_b = "%s; n=%d; work_ms=%.1f" % (notes, nb, median(wb) / 1000000.0)
    row(bid, name_a, median(per_a), min(per_a), ROUNDS, note_a)
    row(bid, name_b, median(per_b), min(per_b), ROUNDS, note_b)


def emit_one(bid, name, fn, notes, divide):
    n = calibrate(fn)
    med, mn, work = measure(fn, n)
    if divide > 1:
        med = med / float(divide)
        mn = mn / float(divide)
    row(bid, name, med, mn, ROUNDS, "%s; n=%d; work_ms=%.1f; divide=%d" % (notes, n, work / 1000000.0, divide))


def mem_note(fn):
    gc.collect()
    before = gc.mem_free()
    fn()
    after = gc.mem_free()
    gc.collect()
    collected = gc.mem_free()
    return "free_before=%d; free_after=%d; free_collected=%d; retained=%d" % (
        before,
        after,
        collected,
        before - collected,
    )


@micropython.native
def p1_if():
    global XI, SINK
    x = XS[XI]
    XI += 1
    if XI == len(XS):
        XI = 0
    first, last = clamp_if(x, 5)
    SINK = first + last


@micropython.native
def p1_minmax():
    global XI, SINK
    x = XS[XI]
    XI += 1
    if XI == len(XS):
        XI = 0
    first, last = clamp_minmax(x, 5)
    SINK = first + last


@micropython.native
def p2_if():
    global XI, SINK
    x = XS[XI]
    XI += 1
    if XI == len(XS):
        XI = 0
    SINK = start_if(x)


@micropython.native
def p2_min():
    global XI, SINK
    x = XS[XI]
    XI += 1
    if XI == len(XS):
        XI = 0
    SINK = start_min(x)


@micropython.native
def p3_local():
    # locals bound once per call, then LOAD_FAST in the pixel loop (_render_colmajor / _draw_text)
    pixels = BOX.pixels
    lut = BOX.lut
    off = OFF
    color = ON
    col_byte = 0x15
    x_base = 0
    n = 0
    while n < WIDTH:
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = color if (col_byte >> y) & 1 else off
        x_base += HEIGHT
        n += 1


@micropython.native
def p3_attr():
    color = ON
    col_byte = 0x15
    x_base = 0
    n = 0
    while n < WIDTH:
        for y in range(HEIGHT):
            BOX.pixels[BOX.lut[x_base + y]] = color if (col_byte >> y) & 1 else BOX.off
        x_base += HEIGHT
        n += 1


@micropython.native
def p3_global():
    pixels = BOX.pixels
    lut = BOX.lut
    color = ON
    col_byte = 0x15
    x_base = 0
    n = 0
    while n < WIDTH:
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = color if (col_byte >> y) & 1 else OFF
        x_base += HEIGHT
        n += 1


@micropython.native
def p3_const():
    global SINK
    acc = 0
    i = 0
    while i < 25:
        acc += WIDTH_CONST
        i += 1
    SINK = acc


@micropython.native
def p3_plain():
    global SINK
    acc = 0
    i = 0
    while i < 25:
        acc += WIDTH_PLAIN
        i += 1
    SINK = acc


@micropython.native
def p3_localname():
    global SINK
    w = WIDTH_PLAIN
    acc = 0
    i = 0
    while i < 25:
        acc += w
        i += 1
    SINK = acc


@micropython.native
def p4_inline():
    render_inline(LP, LUT, ON, OFF, DATA5)


@micropython.native
def p4_helper():
    render_helper(LP, LUT, ON, OFF, DATA5)


@micropython.native
def p4_inline_hw():
    render_inline(neo, LUT, ON, OFF, DATA5)


@micropython.native
def p4_helper_hw():
    render_helper(neo, LUT, ON, OFF, DATA5)


@micropython.native
def p5_add():
    render_add(LP, LUT, ON, OFF, DATA5)


@micropython.native
def p5_mul():
    render_mul(LP, LUT, ON, OFF, DATA5)


class Tok:
    def __init__(self):
        self._is_expired = False
        self._token = None


HOLDER = Tok()


@micropython.native
def _check_type(x):
    # _ensure_integer_offset
    if type(x) is not int:
        raise TypeError("x")


@micropython.native
def _acquire(box):
    # Display._acquire token swap
    box._is_expired = True
    box._token = Tok()


@micropython.native
def p6_merged():
    # Display._ensure_integer_offset_and_acquire
    x = 2
    if type(x) is not int:
        raise TypeError("x")
    HOLDER._is_expired = True
    HOLDER._token = Tok()


@micropython.native
def p6_two():
    _check_type(2)
    _acquire(HOLDER)


@micropython.native
def p6_type_only():
    # the check half of _ensure_integer_offset, no Token
    x = 2
    if type(x) is not int:
        raise TypeError("x")
    global SINK
    SINK = x


@micropython.native
def p6_isinstance():
    x = 2
    if (not isinstance(x, int)) or isinstance(x, bool):
        raise TypeError("x")
    global SINK
    SINK = x


@micropython.native
def p7_scan_m0():
    write_current(LP, LUT, PAT, ON, 0)


@micropython.native
def p7_cold_m0():
    img = ImageMini(PAT, ON)
    render_window(img, LP, LUT, 0)


@micropython.native
def p7_scan_m2():
    write_current(LP, LUT, PAT, ON, 2)


@micropython.native
def p7_cold_m2():
    img = ImageMini(PAT, ON)
    render_window(img, LP, LUT, -2)


@micropython.native
def p7_scan_d0():
    write_current(LP, LUT, PAT_DICT, COL, 0)


@micropython.native
def p7_cold_d0():
    img = ImageMini(PAT_DICT, COL)
    render_window(img, LP, LUT, 0)


@micropython.native
def p7_scan_d2():
    write_current(LP, LUT, PAT_DICT, COL, 2)


@micropython.native
def p7_cold_d2():
    img = ImageMini(PAT_DICT, COL)
    render_window(img, LP, LUT, -2)


@micropython.native
def p7_scan_hw():
    write_current(neo, LUT, PAT, ON, 0)


@micropython.native
def p7_cold_hw():
    img = ImageMini(PAT, ON)
    render_window(img, neo, LUT, 0)


@micropython.native
def p8_current():
    write_current(LP, LUT, PAT, ON, 0)


@micropython.native
def p8_old():
    write_old(LP, LUT, PAT, ON)


@micropython.native
def p8_while0():
    write_styled(LP, LUT, PAT, ON, 0, _while_margins)


@micropython.native
def p8_for0():
    write_styled(LP, LUT, PAT, ON, 0, _for_margins)


@micropython.native
def p8_while2():
    write_styled(LP, LUT, PAT, ON, 2, _while_margins)


@micropython.native
def p8_for2():
    write_styled(LP, LUT, PAT, ON, 2, _for_margins)


@micropython.native
def p9_three0():
    render_three(LP, LUT, DATA5, ON, OFF, 0)


@micropython.native
def p9_old0():
    render_old(LP, LUT, DATA5, ON, OFF, 0)


@micropython.native
def p9_branch0():
    render_branch(LP, LUT, DATA5, ON, OFF, 0)


@micropython.native
def p9_three2():
    render_three(LP, LUT, DATA5, ON, OFF, 2)


@micropython.native
def p9_branch2():
    render_branch(LP, LUT, DATA5, ON, OFF, 2)


@micropython.native
def p9_three_hw():
    render_three(neo, LUT, DATA5, ON, OFF, 0)


@micropython.native
def p9_old_hw():
    render_old(neo, LUT, DATA5, ON, OFF, 0)


FRAME = tuple((i, 0, 0) for i in range(5 * HEIGHT))


@micropython.native
def p10_add():
    window_add(LP, LUT, FRAME, OFF, 0, 5)


@micropython.native
def p10_mul():
    window_mul(LP, LUT, FRAME, OFF, 0, 5)


@micropython.native
def p11_show():
    neo.show()


@micropython.native
def p11_set_list():
    LP[0] = ON


@micropython.native
def p11_set_hw():
    neo[0] = ON


@micropython.native
def p11_fill_list():
    LP.fill(OFF)


@micropython.native
def p11_fill_hw():
    neo.fill(OFF)


@micropython.native
def p11_timer():
    time.monotonic_ns()


def p12_mpy():
    global SINK
    first, last = clamp_if(2, 5)
    SINK = first + last


CLAMP_SRC = (
    "def clamp_if_py(x, n, WIDTH):\n"
    "    first = 0 if x < 0 else (WIDTH if x > WIDTH else x)\n"
    "    last = x + n\n"
    "    if last > WIDTH:\n"
    "        last = WIDTH\n"
    "    if last < first:\n"
    "        last = first\n"
    "    return first, last\n"
)
_ns = {}
exec(CLAMP_SRC, {}, _ns)
clamp_if_py = _ns["clamp_if_py"]


def p12_py():
    # same body as clamp_if, compiled on device from source (imported-.py stand-in)
    global SINK
    first, last = clamp_if_py(2, 5, WIDTH)
    SINK = first + last


@micropython.native
def p13_split():
    ring_split(LP, LUT, RING, 2, ON, OFF)


@micropython.native
def p13_mod():
    ring_mod(LP, LUT, RING, 2, ON, OFF)


_CELL = "#####.....#####.....#####"


@micropython.native
def _cell(ch, color, off):
    return color if ch == "#" else off


@micropython.native
def p14_direct():
    # mono cell write of _write_pattern_on_the_fly, inlined
    pixels = LP
    lut = LUT
    color = ON
    off = OFF
    i = 0
    while i < 25:
        pixels[lut[i]] = color if _CELL[i] == "#" else off
        i += 1


@micropython.native
def p14_cb():
    # same writes through a per-cell function, the callback the comment refuses
    pixels = LP
    lut = LUT
    color = ON
    off = OFF
    i = 0
    while i < 25:
        pixels[lut[i]] = _cell(_CELL[i], color, off)
        i += 1


@micropython.native
def p15_full_long():
    global SINK
    SINK = column_count(LONG_TEXT)


@micropython.native
def p15_early_long():
    global SINK
    SINK = 1 if wider_than(LONG_TEXT, 5) else 0


@micropython.native
def p15_full_short():
    global SINK
    SINK = column_count(SHORT_TEXT)


@micropython.native
def p15_early_short():
    global SINK
    SINK = 1 if wider_than(SHORT_TEXT, 40) else 0


@micropython.native
def xy_to_index(x, y, lut):
    # geometry.xy_to_index
    return lut[x * HEIGHT + y]


@micropython.native
def p16_inline():
    pixels = LP
    lut = LUT
    off = OFF
    color = ON
    x_base = 0
    x = 0
    while x < WIDTH:
        for y in range(HEIGHT):
            pixels[lut[x_base + y]] = color if y == 0 else off
        x_base += HEIGHT
        x += 1


@micropython.native
def p16_call():
    pixels = LP
    lut = LUT
    off = OFF
    color = ON
    x = 0
    while x < WIDTH:
        for y in range(HEIGHT):
            pixels[xy_to_index(x, y, lut)] = color if y == 0 else off
        x += 1


_DEST = bytearray(NUM)


@micropython.native
def p17_fresh():
    lut = bytearray(NUM)
    fill_lut(lut)
    global SINK
    SINK = lut[0]


@micropython.native
def p17_inplace():
    fill_lut(_DEST)
    global SINK
    SINK = _DEST[0]


_ROWS = ("# . #\t", ".# .#", "#\t#", "  #  .  ")


@micropython.native
def p18_join():
    # bitmap_codec.pattern_to_colmajor: "".join(raw.split())
    global SINK
    acc = 0
    for raw in _ROWS:
        row = "".join(raw.split())
        acc += len(row)
    SINK = acc


@micropython.native
def p18_replace():
    global SINK
    acc = 0
    for raw in _ROWS:
        row = raw.replace(" ", "").replace("\t", "").replace("\r", "")
        acc += len(row)
    SINK = acc


def safe(label, fn):
    try:
        fn()
    except Exception as exc:
        text = str(exc).replace(",", ";").replace("\n", " ")
        row(label, "ERROR", 0, 0, 0, type(exc).__name__ + " " + text)


def _resolution():
    prev = time.monotonic_ns()
    start = prev
    smallest = None
    n = 0
    while prev - start < MIN_NS:
        now = time.monotonic_ns()
        d = now - prev
        prev = now
        n += 1
        if d > 0 and (smallest is None or d < smallest):
            smallest = d
    us = smallest / 1000.0
    row("P0", "monotonic_ns_quantum", us, us, n, "quantum_ns=%d; window_ns=%d" % (smallest, prev - start))


def _empty_iter():
    n = 1000
    dt = time_empty(n)
    while dt < TARGET_NS and n < 300000:
        nxt = int(n * TARGET_NS / dt) + 1
        if nxt <= n:
            nxt = n * 2
        n = nxt
        if n > 300000:
            n = 300000
        dt = time_empty(n)
    samples = []
    for _r in range(ROUNDS):
        samples.append(time_empty(n))
    per = []
    for s in samples:
        per.append(s / float(n) / 1000.0)
    row("P11", "empty_iter", median(per), min(per), ROUNDS, "list-or-vm; n=%d; one while-body" % n)


def _hw_equal(fa, fb, label):
    fa()
    a = snap_of(neo)
    fb()
    b = snap_of(neo)
    if a != b:
        raise RuntimeError(label)


def run_all():
    _resolution()
    safe("P1", lambda: emit_pair("P1", "compare", p1_if, "minmax", p1_minmax, "op=one clamp; _render_colmajor first/last"))
    safe("P2", lambda: emit_pair("P2", "compare", p2_if, "min", p2_min, "op=one start clamp; _draw_text"))
    safe("P3", lambda: emit_pair("P3", "local", p3_local, "attr", p3_attr, "op=one 5x5 frame on list; LOAD_FAST vs LOAD_ATTR"))
    safe("P3", lambda: emit_pair("P3", "local_off", p3_local, "global_OFF", p3_global, "op=one 5x5 frame on list; local off vs LOAD_GLOBAL OFF"))
    safe("P3", lambda: emit_pair("P3", "const", p3_const, "plain_global", p3_plain, "op=25 adds; micropython.const vs WIDTH_PLAIN"))
    safe("P3", lambda: emit_pair("P3", "local_name", p3_localname, "plain_global_2", p3_plain, "op=25 adds; local copy vs LOAD_GLOBAL"))
    safe("P4", lambda: emit_pair("P4", "inline_list", p4_inline, "helper_list", p4_helper, "op=5 columns on list; _write_column"))
    safe("P5", lambda: emit_pair("P5", "add", p5_add, "mul", p5_mul, "op=5 columns on list; x_base += HEIGHT vs x * HEIGHT"))
    safe("P6", lambda: emit_pair("P6", "merged", p6_merged, "two_calls", p6_two, "op=one int check plus Token swap"))
    safe("P6", lambda: emit_pair("P6", "type_is", p6_type_only, "isinstance", p6_isinstance, "op=type(x) is int vs isinstance; no Token"))
    safe("P7", lambda: emit_pair(
        "P7", "scan_x0_mono", p7_scan_m0, "image_x0_mono", p7_cold_m0,
        "op=one pattern on list; show excluded; " + mem_note(p7_cold_m0),
    ))
    safe("P7", lambda: emit_pair(
        "P7", "scan_x2_mono", p7_scan_m2, "image_x2_mono", p7_cold_m2,
        "op=one pattern on list; x=2; show excluded; " + mem_note(p7_cold_m2),
    ))
    safe("P7", lambda: emit_pair(
        "P7", "scan_x0_dict", p7_scan_d0, "image_x0_dict", p7_cold_d0,
        "op=one dict pattern on list; show excluded; " + mem_note(p7_cold_d0),
    ))
    safe("P7", lambda: emit_pair(
        "P7", "scan_x2_dict", p7_scan_d2, "image_x2_dict", p7_cold_d2,
        "op=one dict pattern on list; x=2; show excluded; " + mem_note(p7_cold_d2),
    ))
    safe("P8", lambda: emit_pair("P8", "current_x0", p8_current, "prechange_x0", p8_old, "op=one mono pattern; x=0; list"))
    safe("P8", lambda: emit_pair("P8", "while_x0", p8_while0, "for_x0", p8_for0, "op=margin loops at x=0; both behind one call; list"))
    safe("P8", lambda: emit_pair("P8", "while_x2", p8_while2, "for_x2", p8_for2, "op=margin loops at x=2; both behind one call; list"))
    safe("P9", lambda: emit_pair("P9", "three_x0", p9_three0, "prechange_x0", p9_old0, "op=5 column bytes; x=0; list; " + mem_note(p9_three0)))
    safe("P9", lambda: emit_pair("P9", "three_x0_b", p9_three0, "branch_x0", p9_branch0, "op=5 column bytes; x=0; list"))
    safe("P9", lambda: emit_pair("P9", "three_x2", p9_three2, "branch_x2", p9_branch2, "op=5 column bytes; x=2; list; prechange has no display x"))
    safe("P10", lambda: emit_pair("P10", "additive", p10_add, "per_column_mul", p10_mul, "op=Image._render_window multi; offset 0; list"))
    safe("P12", lambda: emit_pair("P12", "mpy_clamp", p12_mpy, "exec_clamp", p12_py, "op=one clamp; mpy body vs exec-compiled body"))
    safe("P13", lambda: emit_pair("P13", "two_loops", p13_split, "modulo", p13_mod, "op=_render_ring_window; read_head=2; list"))
    safe("P14", lambda: emit_pair("P14", "inline_cell", p14_direct, "callback_cell", p14_cb, "op=25 cell writes; _write_pattern_on_the_fly"))
    safe("P15", lambda: emit_pair("P15", "full_long", p15_full_long, "early_long", p15_early_long, "op=column_count vs wider_than; long text; limit 5"))
    safe("P15", lambda: emit_pair("P15", "full_short", p15_full_short, "early_short", p15_early_short, "op=short text under the limit; early exit does not fire"))
    safe("P16", lambda: emit_pair("P16", "inline_index", p16_inline, "xy_to_index", p16_call, "op=one frame; geometry.xy_to_index vs x_base+y"))
    safe("P17", lambda: emit_pair("P17", "fresh_bytearray", p17_fresh, "inplace", p17_inplace, "op=build_lut fill; " + mem_note(p17_fresh)))
    safe("P18", lambda: emit_pair("P18", "join_split", p18_join, "replace_chain", p18_replace, "op=4 rows; bitmap_codec join"))
    safe("P11", _empty_iter)
    safe("P11", lambda: emit_one("P11", "timer_call", p11_timer, "op=one monotonic_ns", 1))
    safe("P11", lambda: emit_one("P11", "setitem_list", p11_set_list, "op=one list store", 1))
    safe("P11", lambda: emit_one("P11", "fill_list", p11_fill_list, "op=fill 25 list slots", 1))
    if neo is None:
        row("P11", "show", 0, 0, 0, "skipped; neopixel unavailable")
        return
    safe("P4", lambda: _hw_equal(p4_inline_hw, p4_helper_hw, "hw P4"))
    safe("P4", lambda: emit_pair("P4", "inline_neo", p4_inline_hw, "helper_neo", p4_helper_hw, "op=5 columns on NeoPixel; no show"))
    safe("P7", lambda: _hw_equal(p7_scan_hw, p7_cold_hw, "hw P7"))
    safe("P7", lambda: emit_pair("P7", "scan_x0_mono_neo", p7_scan_hw, "image_x0_mono_neo", p7_cold_hw, "op=one pattern on NeoPixel; no show"))
    safe("P9", lambda: _hw_equal(p9_three_hw, p9_old_hw, "hw P9"))
    safe("P9", lambda: emit_pair("P9", "three_x0_neo", p9_three_hw, "prechange_x0_neo", p9_old_hw, "op=5 columns on NeoPixel; no show"))
    safe("P11", lambda: emit_one("P11", "setitem_neo", p11_set_hw, "op=one NeoPixel store", 1))
    safe("P11", lambda: emit_one("P11", "fill_neo", p11_fill_hw, "op=NeoPixel.fill 25", 1))
    safe("P11", lambda: emit_one("P11", "show", p11_show, "op=NeoPixel.show 25 pixels; brightness 0.02", 1))


def prepare_neo():
    global neo
    try:
        import board
        import neopixel
        import sys
        mod = sys.modules.get("display")
        if mod is None:
            import display as mod
        obj = getattr(mod, "display", None)
        if obj is not None:
            obj.deinit()
        neo = neopixel.NeoPixel(board.NEOPIXEL, NUM, brightness=0.02, auto_write=False)
        row("P0", "neopixel", 0, 0, 0, "brightness=0.02; deinit=1")
    except Exception as exc:
        neo = None
        text = str(exc).replace(",", ";").replace("\n", " ")
        row("P0", "neopixel", 0, 0, 0, "UNAVAILABLE " + type(exc).__name__ + " " + text)


def main():
    print("BENCH_BEGIN")
    try:
        prepare_neo()
        self_check()
        row("P0", "self_check", 0, 0, 0, "passed")
        run_all()
    except Exception as exc:
        text = str(exc).replace(",", ";").replace("\n", " ")
        row("P0", "FATAL", 0, 0, 0, type(exc).__name__ + " " + text)
    finally:
        if neo is not None:
            try:
                neo.fill(OFF)
                neo.show()
            except Exception:
                pass
        print("BENCH_END")


main()
