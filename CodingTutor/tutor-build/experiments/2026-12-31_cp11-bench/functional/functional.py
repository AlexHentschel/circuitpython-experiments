#@@ A1 20
# Group A1: whitespace on the device. No lib. The host runs this same text under CPython and compares the printed lines.
NB = chr(0xA0)
EM = chr(0x2003)


def fmt(v):
    if isinstance(v, str):
        return "S" + str([ord(c) for c in v])
    if isinstance(v, list):
        return "L" + "|".join([fmt(x) for x in v])
    return str(v)


CASES = [
    ("space_lead_strip", lambda: " #".strip()),
    ("space_trail_strip", lambda: "# ".strip()),
    ("vt_ff_lead_strip", lambda: "\x0b\x0c#".strip()),
    ("two_spaces_split", lambda: "#  #".split()),
    ("vt_split", lambda: "#\x0b#".split()),
    ("nbsp_lead_strip", lambda: (NB + "#").strip()),
    ("nbsp_trail_strip", lambda: ("#" + NB).strip()),
    ("emsp_lead_strip", lambda: (EM + "#").strip()),
    ("emsp_trail_strip", lambda: ("#" + EM).strip()),
    ("nbsp_split", lambda: ("#" + NB + "#").split()),
    ("emsp_split", lambda: ("#" + EM + "#").split()),
    ("fs_lead_strip", lambda: ("\x1c#").strip()),
    ("isspace_space", lambda: " ".isspace()),
    ("isspace_vt", lambda: "\x0b".isspace()),
    ("isspace_nbsp", lambda: NB.isspace()),
    ("isspace_emsp", lambda: EM.isspace()),
]
for name, fn in CASES:
    print("A1," + name + ",INFO," + fmt(fn()))
#@@ PRE 40
import asyncio
import gc
import time

import leds
from planetx import Nezha2, PixelSequence, RainbowRing

J2 = Nezha2.J2  # cp11 copy: the library at cecfb45 names the port Nezha2.J2
from display import display as mx

ring = RainbowRing(port=J2)
OFF = (0, 0, 0)
N = ring.pixel_count
S = {}


def P(i, n, v, d=""):
    print(i + "," + n + "," + v + "," + str(d))


def ring_lit():
    return [i for i in range(N) if ring._pixels[i] != OFF]


def ring_all(c):
    return all(ring._pixels[i] == c for i in range(N))


def mx_lit():
    return [(x, y) for x in range(5) for y in range(5) if mx.get_pixel(x, y) != OFF]


def mx_all(c):
    return all(mx.get_pixel(x, y) == c for x in range(5) for y in range(5))


async def probe(ms, key, fn):
    await asyncio.sleep_ms(ms)
    S[key] = fn()


async def cancel_after(coro, ms, pre=None):
    t = asyncio.create_task(coro)
    await asyncio.sleep_ms(ms)
    if pre:
        pre()
    t.cancel()
    try:
        await t
        return "returned"
    except BaseException as e:
        return type(e).__name__


async def wait_for_exc(coro, seconds):
    try:
        await asyncio.wait_for(coro, seconds)
        return "returned"
    except BaseException as e:
        return type(e).__name__


ring.fill(leds.RED)
RED_R = ring._pixels[0]
ring.fill(leds.BLUE)
BLUE_R = ring._pixels[0]
ring.clear()
mx.render_filled(leds.RED)
RED_M = mx.get_pixel(2, 2)
mx.clear()
P("A0", "readback", "INFO", "ring RED->%s BLUE->%s matrix RED->%s brightness ring=%s" % (RED_R, BLUE_R, RED_M, ring.brightness))
#@@ A2 60
async def a2():
    mk_ring = (
        ("show_sequence", lambda: ring.show_sequence(PixelSequence("########"), duration_ms=3000)),
        ("show_pattern", lambda: ring.show_pattern("########", duration_ms=3000)),
    )
    # (i) task.cancel()
    for name, mk in mk_ring:
        S.clear()
        asyncio.create_task(probe(150, "lit", lambda: len(ring_lit())))
        r = await cancel_after(mk(), 300)
        lit = ring_lit()
        ok = r == "CancelledError" and not lit and S.get("lit") == N
        P("A2", "i_cancel_" + name, "PASS" if ok else "FAIL", "exc=%s lit_at_150ms=%s lit_after=%s" % (r, S.get("lit"), lit))
        ring.clear()
    # (ii) asyncio.wait_for timeout
    if hasattr(asyncio, "wait_for"):
        for name, mk in mk_ring:
            S.clear()
            asyncio.create_task(probe(150, "lit", lambda: len(ring_lit())))
            r = await wait_for_exc(mk(), 0.3)
            lit = ring_lit()
            ok = r != "returned" and not lit and S.get("lit") == N
            P("A2", "ii_wait_for_" + name, "PASS" if ok else "FAIL", "exc=%s lit_at_150ms=%s lit_after=%s" % (r, S.get("lit"), lit))
            ring.clear()
    else:
        P("A2", "ii_wait_for", "INFO", "asyncio.wait_for not available")
    # (iii) take-over, then cancel: the other picture stays
    for name, mk in mk_ring:
        r = await cancel_after(mk(), 300, pre=lambda: ring.fill(leds.RED))
        ok = r in ("CancelledError", "returned") and ring_all(RED_R)
        P("A2", "iii_takeover_then_cancel_" + name, "PASS" if ok else "FAIL", "exc=%s still_red=%s lit=%s" % (r, ring_all(RED_R), ring_lit()))
        ring.clear()
    # (iv) cancelled scroll keeps its frame
    r = await cancel_after(ring.scroll_sequence(PixelSequence("#"), steps=7, interval_ms=100, loop=True), 350)
    lit = ring_lit()
    P("A2", "iv_cancelled_scroll_keeps_frame", "PASS" if (r == "CancelledError" and len(lit) == 1) else "FAIL", "exc=%s lit=%s" % (r, lit))
    ring.clear()
    # (v) matrix
    mk_mx = (
        ("show_filled", lambda: mx.show_filled(leds.RED, duration_ms=3000)),
        ("show_string", lambda: mx.show_string("A", duration_ms=3000)),
    )
    for name, mk in mk_mx:
        S.clear()
        asyncio.create_task(probe(150, "lit", lambda: len(mx_lit())))
        r = await cancel_after(mk(), 300)
        lit = mx_lit()
        P("A2", "v_i_cancel_" + name, "PASS" if (r == "CancelledError" and not lit and S.get("lit")) else "FAIL", "exc=%s lit_at_150ms=%s lit_after=%s" % (r, S.get("lit"), lit))
        mx.clear()
    if hasattr(asyncio, "wait_for"):
        for name, mk in mk_mx:
            S.clear()
            asyncio.create_task(probe(150, "lit", lambda: len(mx_lit())))
            r = await wait_for_exc(mk(), 0.3)
            lit = mx_lit()
            P("A2", "v_ii_wait_for_" + name, "PASS" if (r != "returned" and not lit and S.get("lit")) else "FAIL", "exc=%s lit_at_150ms=%s lit_after=%s" % (r, S.get("lit"), lit))
            mx.clear()
    for name, mk in mk_mx:
        r = await cancel_after(mk(), 300, pre=lambda: mx.render_filled(leds.RED))
        ok = r in ("CancelledError", "returned") and mx_all(RED_M)
        P("A2", "v_iii_takeover_then_cancel_" + name, "PASS" if ok else "FAIL", "exc=%s still_red=%s lit=%s" % (r, mx_all(RED_M), len(mx_lit())))
        mx.clear()
    r = await cancel_after(mx.scroll_string("HELLO", leds.RED, interval_ms=100, loop=True), 350)
    lit = mx_lit()
    P("A2", "v_iv_cancelled_scroll_keeps_frame", "PASS" if (r == "CancelledError" and lit) else "FAIL", "exc=%s lit_pixels=%s" % (r, len(lit)))
    mx.clear()
    ring.clear()


asyncio.run(a2())
#@@ A3 90
async def lat(make):
    t = asyncio.create_task(make())
    await asyncio.sleep_ms(300)
    t0 = time.monotonic_ns()
    ring.fill(leds.BLUE)
    await t
    t1 = time.monotonic_ns()
    return (t1 - t0) // 1000


async def a3():
    for name, make in (
        ("show_sequence_5000", lambda: ring.show_sequence(PixelSequence("#"), duration_ms=5000)),
        ("scroll_interval_2000", lambda: ring.scroll_sequence(PixelSequence("#"), steps=3, interval_ms=2000, loop=True)),
    ):
        xs = []
        for _ in range(5):
            xs.append(await lat(make))
            ring.clear()
        xs_sorted = sorted(xs)
        med = xs_sorted[2]
        mx_ = xs_sorted[-1]
        P("A3", "takeover_latency_" + name, "PASS" if mx_ < 100000 else "FAIL", "max_us=%d median_us=%d all_us=%s" % (mx_, med, xs))
    ring.clear()


asyncio.run(a3())
#@@ A4 120
async def timed(coro):
    t0 = time.monotonic_ns()
    await coro
    return (time.monotonic_ns() - t0) // 1000


async def a4():
    # show() of the ring alone, quick (the real B0 comes later)
    gc.collect()
    px = ring._pixels
    px.fill((1, 1, 1))
    t0 = time.monotonic_ns()
    for _ in range(200):
        px.show()
    show_us = (time.monotonic_ns() - t0) // 200 // 1000
    ring.clear()
    P("A4", "ring_show_quick", "INFO", "us=%d (mean of 200, 8 pixels)" % show_us)
    holds = []
    for d in (100, 1000, 3000):
        ex = []
        for _ in range(3):
            gc.collect()
            w = await timed(ring.show_sequence(PixelSequence("#"), duration_ms=d))
            ex.append(w - d * 1000)
        holds.append(max(ex))
        P("A4", "hold_excess_%d" % d, "INFO", "max_us=%d all_us=%s" % (max(ex), ex))
    hold_ok = max(holds) < 47000 and min(holds) > -2000
    P("A4", "hold_accuracy", "PASS" if hold_ok else "FAIL", "max_excess_us_per_D=%s (limit: below one 47 ms piece, above -2 ms)" % holds)
    per = []
    for i_ms in (0, 10, 40, 100, 150):
        tot = []
        for _ in range(3):
            gc.collect()
            w = await timed(ring.scroll_sequence(PixelSequence("#"), steps=20, interval_ms=i_ms))
            tot.append(w)
        ex = [(w - 20 * i_ms * 1000) // 20 for w in tot]
        m = max(ex)
        per.append((i_ms, m))
        P("A4", "frame_excess_I%d" % i_ms, "INFO", "per_frame_us max=%d all=%s minus_show=%d" % (m, ex, m - show_us))
        ring.clear()
    spread = max(v for i, v in per if i >= 10) - min(v for i, v in per if i >= 10)
    P("A4", "frame_excess_constant", "PASS" if (spread <= 2000 and max(v for i, v in per) <= 5000) else "FAIL", "spread_us_I10-150=%d (limit 2000); per_I=%s" % (spread, per))
    ring.clear()


asyncio.run(a4())
#@@ A5 30
async def a5():
    t0 = time.monotonic_ns()
    task = asyncio.create_task(ring.show_sequence(PixelSequence("#"), duration_ms=999_999_999))
    await asyncio.sleep_ms(1000)
    done = task.done()
    res = None
    if done:
        try:
            res = task.data
        except BaseException as e:
            res = type(e).__name__
    else:
        task.cancel()
        try:
            await task
        except BaseException as e:
            res = type(e).__name__
    t1 = time.monotonic_ns()
    lit = ring_lit()
    tok = res if hasattr(res, "was_completed") else None
    P("A5", "limit_2pow28", "INFO", "done_at_1s=%s lit_after=%s token_completed=%s token_expired=%s" % (done, lit, tok and tok.was_completed, tok and tok.is_expired))
    ring.clear()


asyncio.run(a5())
#@@ A5b 30
async def a5b():
    # when exactly did the 999_999_999 ms hold end by itself
    async def go():
        t0 = time.monotonic_ns()
        tok = await ring.show_sequence(PixelSequence("#"), duration_ms=999_999_999)
        return (time.monotonic_ns() - t0) // 1000, tok.was_completed, tok.is_expired

    r = await asyncio.wait_for(go(), 2) if hasattr(asyncio, "wait_for") else None
    P("A5", "limit_2pow28_hold_us", "INFO", "hold_us=%s completed=%s expired=%s" % r)
    ring.clear()


asyncio.run(a5b())
#@@ A6 20
from planetx.neopixel import _write_pattern, _write_cells, _sleep, _single_row, PixelSequence as _PS

P("A6", "helpers_import", "INFO", "ok")
P("A6", "asyncio_file", "INFO", getattr(asyncio, "__file__", "no __file__ attribute"))
P("A6", "asyncio_wait_names", "INFO", [n for n in dir(asyncio) if "wait" in n.lower()])
P("A6", "asyncio_module", "INFO", asyncio)
P("A6", "gc_free", "INFO", (gc.collect(), gc.mem_free())[1])
#@@ A2v 40
async def a2v():
    print("A2,visual,INFO,run 1 starts: white for 3 s, not cancelled, then dark")
    await ring.show_pattern("########", duration_ms=3000)
    P("A2", "visual_run1_after", "INFO", "lit_after=%s" % ring_lit())
    await asyncio.sleep(2)
    print("A2,visual,INFO,run 2 starts: white, hold 3 s, cancelled after 1 s")
    t = asyncio.create_task(ring.show_pattern("########", duration_ms=3000))
    await asyncio.sleep_ms(1000)
    t.cancel()
    try:
        await t
    except BaseException as e:
        P("A2", "visual_run2_cancel", "INFO", "exc=%s lit_after=%s" % (type(e).__name__, ring_lit()))
    await asyncio.sleep(3)
    ring.clear()
    print("A2,visual,INFO,done")


asyncio.run(a2v())
#@@ B1D 200
import asyncio
import gc
import time

import leds

TARGET_NS = 250000000
ROUNDS = 7
NMAX = 300000
OFF = (0, 0, 0)


def row(bid, variant, med, mn, samples, notes):
    print("%s,%s,%.3f,%.3f,%d,%s" % (bid, variant, med, mn, samples, notes))


def median(xs):
    ys = sorted(xs)
    return ys[len(ys) // 2]


async def stub_sleep(token, ms):
    """Stands in for ``_sleep`` / ``_sleep_pollable`` in B1: returns at once, never suspends, so only the structure is timed."""
    return None


async def tail_plain(token, pixels, ms):
    await stub_sleep(token, ms)
    if not token.is_expired:
        pixels.fill(OFF)
        pixels.show()
    token._complete_unless_expired()
    return token


async def tail_finally(token, pixels, ms):
    try:
        await stub_sleep(token, ms)
    finally:
        if not token.is_expired:
            pixels.fill(OFF)
            pixels.show()
    token._complete_unless_expired()
    return token


class Disp:
    """The shape of ``Display._hold_then_blank``: the pixels live on ``self``."""

    def __init__(self, pixels):
        self._pixels = pixels

    async def hold_plain(self, token, ms):
        await stub_sleep(token, ms)
        if not token.is_expired:
            self._pixels.fill(OFF)
            self._pixels.show()
        return token

    async def hold_finally(self, token, ms):
        try:
            await stub_sleep(token, ms)
        finally:
            if not token.is_expired:
                self._pixels.fill(OFF)
                self._pixels.show()
        return token


class NullPix:
    """Pixel stand-in that does nothing, so ``show()`` cannot hide a microsecond difference."""

    def fill(self, color):
        pass

    def show(self):
        pass

    def __setitem__(self, index, color):
        pass


def _expired_token():
    t = leds.Token()
    t._expire()
    return t


def time_empty(n):
    gc.collect()
    t0 = time.monotonic_ns()
    i = 0
    while i < n:
        i += 1
    return time.monotonic_ns() - t0


def next_n(n, dt):
    if dt < 1:
        n = n * 10
    else:
        nxt = int(n * TARGET_NS / dt) + 1
        n = nxt if nxt > n else n * 2
    return NMAX if n > NMAX else n


def next_n(n, dt):
    if dt < 1:
        n = n * 10
    else:
        nxt = int(n * TARGET_NS / dt) + 1
        n = nxt if nxt > n else n * 2
    return NMAX if n > NMAX else n


async def drive(fn, n, a, b, c):
    gc.collect()
    t0 = time.monotonic_ns()
    i = 0
    while i < n:
        await fn(a, b, c)
        i += 1
    return time.monotonic_ns() - t0


async def calibrate_async(fn, a, b, c):
    n = 40
    dt = await drive(fn, n, a, b, c)
    while dt < TARGET_NS and n < NMAX:
        n = next_n(n, dt)
        dt = await drive(fn, n, a, b, c)
    return n


async def emit_group_async(bid, variants, notes):
    """variants: list of (name, async function, a, b, c); the function is awaited as ``fn(a, b, c)``."""
    m = len(variants)
    ns = []
    for v in variants:
        ns.append(await calibrate_async(v[1], v[2], v[3], v[4]))
    per = [[] for _ in range(m)]
    works = [[] for _ in range(m)]
    for r in range(ROUNDS):
        for j in range(m):
            k = (j + r) % m
            v = variants[k]
            work = await drive(v[1], ns[k], v[2], v[3], v[4])
            gc.collect()
            base = time_empty(ns[k])
            works[k].append(work)
            per[k].append((work - base) / float(ns[k]) / 1000.0)
    for k in range(m):
        row(bid, variants[k][0], median(per[k]), min(per[k]), ROUNDS, "%s; n=%d; work_ms=%.1f" % (notes, ns[k], median(works[k]) / 1000000.0))



async def b1d():
    pix = NullPix()
    live = leds.Token()
    dead = _expired_token()
    disp = Disp(pix)
    await emit_group_async("B1", [("display_plain_live", Disp.hold_plain, disp, live, 0), ("display_finally_live", Disp.hold_finally, disp, live, 0)], "_hold_then_blank shape, token live; stub pixels; rerun from exec'd text")
    await emit_group_async("B1", [("display_plain_expired", Disp.hold_plain, disp, dead, 0), ("display_finally_expired", Disp.hold_finally, disp, dead, 0)], "_hold_then_blank shape, token expired; stub pixels; rerun from exec'd text")


asyncio.run(b1d())
#@@ GAP 60
import gc
import neopixel
import time

from planetx import Nezha2

J2 = Nezha2.J2

px = neopixel.NeoPixel(J2.pins[1], 8, brightness=0.2, auto_write=False)
px.fill((1, 1, 1))


def busy(us):
    end = time.monotonic_ns() + us * 1000
    while time.monotonic_ns() < end:
        pass


for x in (0, 300, 600, 900, 1200, 1500, 1800, 2100, 3000):
    gc.collect()
    n = 100
    t0 = time.monotonic_ns()
    for _ in range(n):
        busy(x)
        px.show()
    per = (time.monotonic_ns() - t0) / n / 1000.0
    print("GAP,busy_%d_then_show,%.1f,%.1f,%d,per iteration us; minus busy us in the 4th column" % (x, per, per - x, n))
px.fill((0, 0, 0))
px.show()
px.deinit()
