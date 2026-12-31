"""On-device probe, Stage 4f: the speed limit and the end of a turn on the Nezha V2 motor controller. Runs by itself; no buttons.

Copied to the board as ``/code.py`` (with a manifest of its own, see ``Notes/hardware/EF05071_speed-and-arrival-log.md``, which records every run).
Wiring: smart motors on M3 and M4, nothing on the shafts. The motors turn in both directions at up to 100 percent: keep the shafts clear. The
script runs once after the board starts (a few minutes), prints its results to the serial console, stops both motors and ends.

What this answers
-----------------
The first run of the library bench (``code_stage4c.py``, hardware note series S5) showed that two ``turn`` calls started together ran at one
speed, that two ``go_to`` calls did too, and that a ``turn`` could end before the shaft had moved. The probes (archived in
``Notes/archive/motor-zero-read-open-items.md``, section 2):

  P3  absolute moves and the limit: one absolute move ``0x5D`` of about 300 degrees at limits 20, 50 and 100 percent, and the same relative move
      ``0x70`` for comparison. Does an absolute move follow the speed limit at all?
  P1  when a move takes the limit: limit 30, a relative move, then a limit 90 sent 0 to 200 ms after the move frame. Does the running move change
      speed? With an absolute move too, if P3 found that absolute moves follow the limit.
  P2  a limit per motor: speed-limit frames addressed to port 3 or 4 (not port 0), then moves. Does each motor keep its own limit?
  P4  the signals around a turn: the angle count and the speed reply, read back to back, at rest, through turns of several sizes and speeds, and
      through a reversal sent as soon as the count is within 3 degrees of the target (what the library does). Start-up delay, end error, readings
      behind the start, speed reply at the end, equal reads at low speed.

Frames and safety
-----------------
All frames are raw (same layout as ``planetx.motor._fill``) through the bus of ``Nezha2.I2C``, with the library's pauses: no read request less
than 6 ms after a command frame, no frame at all less than 5 ms after an absolute move, nothing between a read request and its fetch (4 ms). The
probes are not meant to reach the zero-read state; ``alive`` checks after every block, and on dead reads the script stops the motors and ends with
``RESULT DEAD``.

Wear (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 1): amounts, speeds and directions vary; each block of trials on one motor
starts with a "spread" move of one turn plus 30 to 330 degrees; heavy blocks alternate between the motors.

Reading the serial log
----------------------
``[P<n>]`` lines are results, one per trial. ``TRACE`` lines are the raw samples of a trial: ``ms/delta`` pairs, ms after the move frame and the
count minus the count at the start, in tenths of a degree; ``SPEED`` lines the same for the speed reply (degrees per second, unsigned). The last
lines are ``RESULT P<n> ...`` and ``END``.
"""

import random
import time

from planetx import Nezha2

try:  # CircuitPython has ``sys.print_exception``; CPython has ``traceback.print_exception``.
    from sys import print_exception as _print_exception
except ImportError:
    from traceback import print_exception as _print_exception

_M3 = 3
_M4 = 4
_ADDR = 0x10
_SETTLE_US = 4000  # between a read request and its fetch (the reply is ready after 2 to 3 ms, hardware note C11)
_COOLDOWN_US = 6000  # no read request sooner than this after a command frame (the library's pause: more than 3.9 ms)
_HOLD_US = 5000  # no frame at all sooner than this after an absolute move (hardware note C14)
_ARRIVED = 30  # tenths of a degree: the library's "arrived" margin


class DeadReads(Exception):
    """A motor reads angle 0 twice in a row after it was moved away from 0: the zero-read state."""


def _frame(port, arg, opcode, high, mode, low):
    return bytes((0xFF, 0xF9, port, arg, opcode, high, mode, low))


def f_read(port, opcode):
    return _frame(port, 0, opcode, 0, 0xF5 if opcode != 0x88 else 0, 0)


def f_stop(port):
    return _frame(port, 0, 0x5F, 0, 0xF5, 0)


def f_limit(speed, port=0):
    """Speed limit, percent of top speed, sent as percent times 9. Port 0 is how MakeCode and the library send it."""
    value = speed * 9
    return _frame(port, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)


def f_turn(port, degrees, sign):
    """Relative move of ``degrees``; ``sign`` +1 makes the count rise (direction byte 1), -1 fall (byte 2)."""
    return _frame(port, 1 if sign > 0 else 2, 0x70, (degrees >> 8) & 0xFF, 2, degrees & 0xFF)


def f_abs(port, degrees, path):
    """Absolute move to ``degrees`` (0 to 359 of the count's own frame); path byte 1 shortest, 2 count rising, 3 count falling (C16)."""
    return _frame(port, 0, 0x5D, (degrees >> 8) & 0xFF, path, degrees & 0xFF)


def _now():
    return time.monotonic_ns()


def _wait_until(deadline_ns):
    """Wait until ``deadline_ns``: a sleep for the bulk, then a busy wait (the clock steps in about 30 us). Host tests replace this."""
    left = deadline_ns - time.monotonic_ns()
    if left > 3000000:
        time.sleep((left - 2000000) / 1e9)
    while time.monotonic_ns() < deadline_ns:
        pass


class Wire:
    """The raw frames, with the library's pauses. ``read`` returns ``(value, t_request_ns)``."""

    def __init__(self, bus):
        self.bus = bus
        self.quiet = 0  # no read request before this time (ns)
        self.hold = 0  # no frame at all before this time (ns)
        self.bufs = {4: bytearray(4), 2: bytearray(2), 3: bytearray(3)}

    def _write(self, frame):
        while not self.bus.try_lock():
            pass
        try:
            self.bus.writeto(_ADDR, frame)
        finally:
            self.bus.unlock()

    def command(self, frame):
        if self.hold > _now():
            _wait_until(self.hold)
        self._write(frame)
        done = _now()
        self.quiet = max(self.quiet, done + _COOLDOWN_US * 1000)
        if frame[4] == 0x5D:
            self.hold = done + _HOLD_US * 1000
        return done

    def read(self, port, opcode):
        size = 4 if opcode == 0x46 else 2 if opcode == 0x47 else 3
        due = max(self.quiet, self.hold)
        if due > _now():
            _wait_until(due)
        t = _now()
        self._write(f_read(port, opcode))
        _wait_until(_now() + _SETTLE_US * 1000)
        buf = self.bufs[size]
        while not self.bus.try_lock():
            pass
        try:
            self.bus.readfrom_into(_ADDR, buf)
        finally:
            self.bus.unlock()
        if size == 4:
            value = int.from_bytes(bytes(buf), "little")
            if value >= 2147483648:
                value -= 4294967296
        elif size == 2:
            value = buf[0] | (buf[1] << 8)
        else:
            value = (buf[0] << 16) | (buf[1] << 8) | buf[2]
        return value, t

    def count(self, port):
        return self.read(port, 0x46)[0]


# ----------------------------------------------------------------------------------------------------------------------------------
# Shared steps
# ----------------------------------------------------------------------------------------------------------------------------------


def _first(items):
    """The first item of ``items``, or None (written out: two-argument ``next`` may be missing from a CircuitPython build)."""
    for item in items:
        return item
    return None


def _ms(t_ns, t0_ns):
    return (t_ns - t0_ns) // 1000000


def stop_both(w):
    w.command(f_stop(_M3))
    w.command(f_stop(_M4))


def rest(w, port, limit_ms=8000):
    """Read the count about every 20 ms until it has changed by at most 2 tenths for 300 ms; returns the count (also after ``limit_ms``)."""
    t0 = _now()
    last = w.count(port)
    quiet_since = _now()
    while _ms(_now(), quiet_since) < 300 and _ms(_now(), t0) < limit_ms:
        time.sleep(0.013)
        now = w.count(port)
        if abs(now - last) > 2:
            quiet_since = _now()
        last = now
    return last


def alive(w, where):
    """Raise ``DeadReads`` when a motor reads angle 0 twice in a row (the counts are kept away from 0 by ``spread``)."""
    for port in (_M3, _M4):
        if w.count(port) == 0 and w.count(port) == 0:
            raise DeadReads(f"motor {port} read angle 0 twice in a row {where}")


_spread_sign = [1]


def spread(w, port):
    """One turn plus 30 to 330 degrees at 50 percent, the direction alternating: new rest pose and gear contacts before a block of trials."""
    degrees = 360 + random.randint(30, 330)
    sign = _spread_sign[0]
    _spread_sign[0] = -sign
    before = w.count(port)
    w.command(f_limit(50))
    w.command(f_turn(port, degrees, sign))
    time.sleep(degrees / 450 + 0.2)
    after = rest(w, port)
    moved = (after - before) * sign
    print(f"[spread] motor {port}: {sign * degrees:+d} degrees, count {before} -> {after}")
    if moved < degrees * 10 - 150:
        raise DeadReads(f"motor {port} did not report its spread move of {sign * degrees} degrees (count {before} -> {after})")
    return after


def trace_counts(w, ports, t0, duration_ms, stop_at=None):
    """Read the counts of ``ports`` in turn, back to back, for ``duration_ms`` after ``t0``. ``stop_at(port, samples)`` may end it early.
    Returns ``{port: [(ms, count), ...]}``."""
    out = {port: [] for port in ports}
    while _ms(_now(), t0) < duration_ms:
        for port in ports:
            value, t = w.read(port, 0x46)
            out[port].append((_ms(t, t0), value))
            if stop_at is not None and stop_at(port, out[port]):
                return out
    return out


def slope(samples, t_from, t_to):
    """Degrees per second between the first sample at or after ``t_from`` and the last at or before ``t_to``; None with too few samples."""
    inside = [s for s in samples if t_from <= s[0] <= t_to]
    if len(inside) < 2 or inside[-1][0] == inside[0][0]:
        return None
    return (inside[-1][1] - inside[0][1]) * 100 / (inside[-1][0] - inside[0][0])


def mid_speed(samples, c0, sign):
    """Degrees per second over the middle half of the travel (from 25 to 75 percent of the total), or None."""
    travel = [(t, (c - c0) * sign) for t, c in samples]
    total = max(d for _, d in travel) if travel else 0
    if total < 200:
        return None
    a = _first(s for s in travel if s[1] >= total * 0.25)
    b = _first(s for s in travel if s[1] >= total * 0.75)
    if a is None or b is None or b[0] == a[0]:
        return None
    return (b[1] - a[1]) * 100 / (b[0] - a[0])


def _trace_text(samples, c0, step=1):
    return " ".join("%d/%d" % (t, c - c0) for t, c in samples[::step])


def _f(value):
    return "-" if value is None else f"{value:.0f}"


def _order(items):
    """A shuffled copy (CircuitPython's ``random`` has no ``shuffle``)."""
    rest_items = list(items)
    out = []
    while rest_items:
        out.append(rest_items.pop(random.randrange(len(rest_items))))
    return out


def _speed_class(value, low, high):
    """'low' or 'high' speed, by which expected value is nearer; '?' without a value."""
    if value is None:
        return "?"
    return "low" if abs(abs(value) - low) < abs(abs(value) - high) else "high"


def _travelled_until_rest(w, port, t0, max_ms):
    """Counts back to back from ``t0`` until the count has not changed by more than 2 tenths for 250 ms after it moved, or ``max_ms``."""
    state = {"moved": False, "quiet_from": None}

    def done(_, samples):
        if len(samples) < 2:
            return False
        if abs(samples[-1][1] - samples[0][1]) > 20:
            state["moved"] = True
        if abs(samples[-1][1] - samples[-2][1]) > 2:
            state["quiet_from"] = samples[-1][0]
            return False
        return state["moved"] and state["quiet_from"] is not None and samples[-1][0] - state["quiet_from"] >= 250

    return trace_counts(w, [port], t0, max_ms, done)[port]


# ----------------------------------------------------------------------------------------------------------------------------------
# P3: does an absolute move follow the speed limit?
# ----------------------------------------------------------------------------------------------------------------------------------


def p3_absolute_and_limit(w, results):
    speeds = {}
    for port in (_M3, _M4):
        spread(w, port)
        for limit in (20, 50, 100):
            for kind in ("abs", "rel"):
                c0 = rest(w, port)
                degrees = 300 + random.randint(-15, 15)
                sign = random.choice((1, -1))
                w.command(f_limit(limit))
                if kind == "abs":
                    target = (((c0 + sign * degrees * 10) % 3600) + 5) // 10 % 360
                    t0 = w.command(f_abs(port, target, 2 if sign > 0 else 3))
                else:
                    t0 = w.command(f_turn(port, degrees, sign))
                samples = _travelled_until_rest(w, port, t0, int(degrees / (9 * limit) * 2500) + 1500)
                v = mid_speed(samples, c0, sign)
                travel = (samples[-1][1] - c0) * sign if samples else 0
                moving = [t for t, c in samples if abs(c - c0) > 20]
                arrive = _first(t for t, c in samples if abs(c - (c0 + sign * degrees * 10)) <= _ARRIVED)
                speeds.setdefault((kind, limit), []).append(v)
                print(f"[P3] motor {port} {kind} {sign * degrees:+d} deg at limit {limit}%: middle speed {_f(v)} deg/s, travel {travel} tenths, "
                      f"moving from {moving[0] if moving else '-'} ms, within 3 deg of the target at {_f(arrive)} ms")
                print(f"TRACE P3 motor {port} {kind} {limit}% c0={c0}: {_trace_text(samples, c0)}")
    line = []
    for kind in ("abs", "rel"):
        for limit in (20, 50, 100):
            values = [v for v in speeds.get((kind, limit), []) if v is not None]
            mean = sum(values) / len(values) if values else None
            line.append(f"{kind} {limit}% {_f(mean)}")
            speeds[(kind, limit)] = mean
    low, high = speeds.get(("abs", 20)), speeds.get(("abs", 100))
    follows = None if not low or not high else high / low
    ratio = "-" if follows is None else "%.2f" % follows
    results["P3"] = "mean middle speeds deg/s: " + ", ".join(line) + "; absolute 100%/20% = " + ratio
    return follows is not None and follows > 2.0


# ----------------------------------------------------------------------------------------------------------------------------------
# P1: when does a move take the speed limit?
# ----------------------------------------------------------------------------------------------------------------------------------

_P1_DELAYS = (None, "before", 0, 1, 2, 4, 8, 16, 50, 200)  # None: no second limit (30 control); "before": limit 90 before the move (90 control)
_P1_ABS_DELAYS = (None, "before", 5, 8, 16, 50, 200)  # the second frame after an absolute move waits 5 ms anyway (``_HOLD_US``)


def _p1_trial(w, port, kind, delay, sign):
    c0 = rest(w, port)
    w.command(f_limit(90 if delay == "before" else 30))
    if kind == "rel":
        degrees = 1000 + random.randint(0, 120)
        t0 = w.command(f_turn(port, degrees, sign))
    else:
        degrees = 300 + random.randint(-15, 15)
        target = (((c0 + sign * degrees * 10) % 3600) + 5) // 10 % 360
        t0 = w.command(f_abs(port, target, 2 if sign > 0 else 3))
    sent = None
    if isinstance(delay, int):
        _wait_until(t0 + delay * 1000000)
        sent = _ms(w.command(f_limit(90)), t0)
    if kind == "rel":
        samples = trace_counts(w, [port], t0, 950)[port]
        v = slope(samples, 450, 950)
        w.command(f_stop(port))
    else:
        samples = _travelled_until_rest(w, port, t0, 3000)
        v = mid_speed(samples, c0, sign)
    rest(w, port)
    cls = _speed_class(v, 280, 840)
    label = "no second limit" if delay is None else "limit 90 before the move" if delay == "before" else f"limit 90 {delay} ms after"
    print(f"[P1] motor {port} {kind} {label} (sent at {_f(sent)} ms): speed {_f(v)} deg/s -> {cls}")
    print(f"TRACE P1 motor {port} {kind} {label} c0={c0}: {_trace_text(samples, c0, 2)}")
    return cls


def p1_when_the_limit_is_taken(w, results, with_absolute):
    seen = {}
    sign = 1
    kinds = ("rel", "abs") if with_absolute else ("rel",)
    for kind in kinds:
        delays = _P1_DELAYS if kind == "rel" else _P1_ABS_DELAYS
        for round_number in range(2):
            for port in ((_M3, _M4) if round_number == 0 else (_M4, _M3)):
                spread(w, port)
                for delay in _order(delays):
                    sign = -sign
                    cls = _p1_trial(w, port, kind, delay, sign)
                    seen.setdefault((kind, delay), []).append(cls)
                alive(w, f"after P1 {kind} round {round_number + 1} on motor {port}")
    summary = []
    for kind in kinds:
        for delay in (_P1_DELAYS if kind == "rel" else _P1_ABS_DELAYS):
            summary.append(f"{kind} {delay}: {'/'.join(seen.get((kind, delay), []))}")
    results["P1"] = "speed class per delay of the second limit (low = 30%, high = 90%): " + "; ".join(summary)


# ----------------------------------------------------------------------------------------------------------------------------------
# P2: can the limit be addressed to one motor?
# ----------------------------------------------------------------------------------------------------------------------------------

# (name, limit frames as (port, percent) in order, moved motors, what each motor shows if limits are private, if they are one setting)
_P2_VARIANTS = (
    ("a", ((0, 90), (3, 30)), (_M4,), "M4 high", "M4 low"),
    ("b", ((0, 30), (4, 90)), (_M3,), "M3 low", "M3 high"),
    ("c", ((3, 30), (4, 90)), (_M3, _M4), "M3 low, M4 high", "both high"),
    ("d", ((3, 90), (4, 30)), (_M3, _M4), "M3 high, M4 low", "both low"),
    ("e", ((3, 30), (0, 90)), (_M3,), "M3 low (port 0 does not override) or high", "M3 high"),
)


def _p2_trial(w, name, frames, movers, kind, sign):
    starts = {port: rest(w, port) for port in movers}
    for port, percent in frames:
        w.command(f_limit(percent, port))
    t0 = None
    for port in movers:
        if kind == "rel":
            t = w.command(f_turn(port, 900 + random.randint(0, 120), sign))
        else:
            degrees = 300 + random.randint(-15, 15)
            target = (((starts[port] + sign * degrees * 10) % 3600) + 5) // 10 % 360
            t = w.command(f_abs(port, target, 2 if sign > 0 else 3))
        t0 = t if t0 is None else t0
    if kind == "rel":
        traces = trace_counts(w, list(movers), t0, 950)
        speeds = {port: slope(traces[port], 450, 950) for port in movers}
        stop_both(w)
    else:
        traces = trace_counts(w, list(movers), t0, 1200)
        speeds = {port: mid_speed(traces[port], starts[port], sign) for port in movers}
    for port in movers:
        rest(w, port)
    shown = ", ".join(f"M{port} {_f(speeds[port])} deg/s {_speed_class(speeds[port], 280, 840)}" for port in movers)
    print(f"[P2] {kind} variant {name}: limit frames {frames}, moves of {movers}: {shown}")
    for port in movers:
        print(f"TRACE P2 {kind} {name} motor {port} c0={starts[port]}: {_trace_text(traces[port], starts[port], 2)}")
    return ", ".join(f"M{port} {_speed_class(speeds[port], 280, 840)}" for port in movers)


def p2_limit_per_motor(w, results, with_absolute):
    seen = []
    sign = 1
    kinds = ("rel", "abs") if with_absolute else ("rel",)
    for kind in kinds:
        for repeat in range(2):
            spread(w, _M3)
            spread(w, _M4)
            for name, frames, movers, private, shared in _P2_VARIANTS:
                if kind == "abs" and name in ("a", "b", "e"):
                    continue
                sign = -sign
                shown = _p2_trial(w, name, frames, movers, kind, sign)
                seen.append(f"{kind} {name}: {shown} (private: {private}; one setting: {shared})")
            alive(w, f"after P2 {kind} repeat {repeat + 1}")
    results["P2"] = "; ".join(seen)
    w.command(f_limit(100))


# ----------------------------------------------------------------------------------------------------------------------------------
# P4: the signals around a turn
# ----------------------------------------------------------------------------------------------------------------------------------

# (degrees, percent, sign, the next turn starts as soon as this one is within 3 degrees of its target)
_P4_TURNS = (
    (360, 60, 1, True),
    (360, 60, -1, False),
    (90, 30, 1, True),
    (90, 30, -1, False),
    (720, 100, -1, False),
    (20, 2, 1, False),
    (45, 5, -1, False),
    (270, 90, 1, True),
    (270, 90, -1, False),
)


def _p4_turn(w, port, degrees, percent, sign, hurry):
    """One turn traced with counts and speed replies alternating. Returns a dict of the measures and the samples."""
    c0 = w.count(port)
    target = c0 + sign * degrees * 10
    w.command(f_limit(percent))
    t0 = w.command(f_turn(port, degrees, sign))
    counts, speeds = [], []
    arrived = None
    quiet_from = None
    max_ms = int(degrees / (9 * percent) * 1500) + 1500
    while _ms(_now(), t0) < max_ms:
        value, t = w.read(port, 0x46)
        counts.append((_ms(t, t0), value))
        if arrived is None and abs(value - target) <= _ARRIVED:
            arrived = counts[-1][0]
            if hurry:
                break
        if len(counts) >= 2 and abs(counts[-1][1] - counts[-2][1]) > 2:
            quiet_from = counts[-1][0]
        if arrived is not None and quiet_from is not None and counts[-1][0] - quiet_from >= 400:
            break
        value, t = w.read(port, 0x47)
        speeds.append((_ms(t, t0), value))
    behind = min(0, min((c - c0) * sign for _, c in counts)) if counts else 0  # 0, or how far a reading lay behind the start
    behind_at = _first(t for t, c in counts if behind < 0 and (c - c0) * sign == behind)
    first_move = _first(t for t, c in counts if (c - c0) * sign >= 2)
    first_speed = _first(t for t, v in speeds if v != 0)
    zero_after = _first(t for t, v in speeds if arrived is not None and t > arrived and v == 0)
    moving = [s for s in counts if first_move is not None and arrived is not None and first_move <= s[0] <= arrived]
    equal = sum(1 for i in range(1, len(moving)) if moving[i][1] == moving[i - 1][1])
    final = counts[-1][1] if counts else c0
    over = max(0, max((c - target) * sign for _, c in counts)) if counts else 0
    return {
        "c0": c0, "target": target, "counts": counts, "speeds": speeds, "arrived": arrived, "behind": behind, "behind_at": behind_at,
        "first_move": first_move, "first_speed": first_speed, "zero_after": zero_after, "equal": equal, "pairs": max(0, len(moving) - 1),
        "end_error": final - target, "over": over, "hurried": hurry and arrived is not None,
    }


def p4_signals_around_a_turn(w, results):
    worst_behind = 0
    end_errors = []
    lines = []
    for port in (_M3, _M4):
        spread(w, port)
        c0 = rest(w, port)
        t0 = _now()
        counts, speeds = [], []
        while _ms(_now(), t0) < 1000:
            value, t = w.read(port, 0x46)
            counts.append((_ms(t, t0), value))
            value, t = w.read(port, 0x47)
            speeds.append((_ms(t, t0), value))
        values = [c for _, c in counts]
        print(f"[P4] motor {port} at rest, 1 s: count {min(values) - c0} to {max(values) - c0} tenths around {c0}, speed replies "
              f"{sorted(set(v for _, v in speeds))}")
        print(f"TRACE P4 motor {port} rest c0={c0}: {_trace_text(counts, c0)}")
        for number, (degrees, percent, sign, hurry) in enumerate(_P4_TURNS):
            m = _p4_turn(w, port, degrees, percent, sign, hurry)
            if not m["hurried"]:
                end_errors.append(m["end_error"])
            worst_behind = min(worst_behind, m["behind"])
            end = "(next turn sent)" if m["hurried"] else str(m["end_error"])
            print("[P4] motor %d #%d %+d deg at %d%%: count moves from %s ms, speed nonzero from %s ms, within 3 deg at %s ms, speed 0 again at %s "
                  "ms; most behind the start %d tenths (at %s ms); end error %s tenths, overshoot %d; equal neighbour counts while moving %d of %d"
                  % (port, number, sign * degrees, percent, _f(m["first_move"]), _f(m["first_speed"]), _f(m["arrived"]), _f(m["zero_after"]),
                     m["behind"], _f(m["behind_at"]), end, m["over"], m["equal"], m["pairs"]))
            print("TRACE P4 motor %d #%d c0=%d: %s" % (port, number, m["c0"], _trace_text(m["counts"], m["c0"])))
            print("SPEED P4 motor %d #%d: %s" % (port, number, " ".join("%d/%d" % (t, v) for t, v in m["speeds"])))
            if m["behind"] < 0:
                lines.append(f"motor {port} #{number} {m['behind']}")
        rest(w, port)
        alive(w, f"after P4 on motor {port}")
    results["P4"] = (f"end errors of turns that ran to rest: {end_errors} tenths; readings behind the start: {lines if lines else 'none'} "
                     f"(worst {worst_behind} tenths)")


# ----------------------------------------------------------------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------------------------------------------------------------


def run(bus):
    w = Wire(bus)
    results = {}
    started = _now()
    try:
        version = w.read(0, 0x88)[0]
        print(f"Stage 4f: speed-limit and turn-end probes. Nezha firmware V {version >> 16}.{(version >> 8) & 0xFF}.{version & 0xFF}; "
              f"counts M3 {w.count(_M3)}, M4 {w.count(_M4)}")
        stop_both(w)
        p4_signals_around_a_turn(w, results)
        absolute_follows = p3_absolute_and_limit(w, results)
        p1_when_the_limit_is_taken(w, results, absolute_follows)
        p2_limit_per_motor(w, results, absolute_follows)
        alive(w, "at the end")
    except DeadReads as error:
        print(f"RESULT DEAD: {error}. Switch the Nezha off and on before the next run.")
    except Exception as error:  # noqa: BLE001
        _print_exception(error)
        print(f"RESULT ERROR: {type(error).__name__}: {error}")
    finally:
        try:
            stop_both(w)
            w.command(f_limit(100))
        except Exception as error:  # noqa: BLE001
            print(f"stopping the motors failed: {type(error).__name__}: {error}")
    for key in ("P4", "P3", "P1", "P2"):
        if key in results:
            print(f"RESULT {key} INFO: {results[key]}")
    print(f"END after {_ms(_now(), started) // 1000} s")
    return results


def main():
    Nezha2.I2C.init()
    run(Nezha2.I2C.bus)


if __name__ == "__main__":
    main()
