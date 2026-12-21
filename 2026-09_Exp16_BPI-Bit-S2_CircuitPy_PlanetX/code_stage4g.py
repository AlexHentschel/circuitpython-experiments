"""On-device probe, Stage 4g: the target speed setting ``0x77`` of the Nezha V2 motor controller. Runs by itself; no buttons.

Copied to the board as ``/code.py``, with ``code_stage4f.py`` as ``/code_stage4f.py`` beside it (this script uses its frames and helpers). The
experiment log ``Notes/hardware/EF05071_speed-and-arrival-log.md`` records every run. Wiring: smart motors on M3 and M4, nothing on the shafts.
The motors turn in both directions at up to 100 percent: keep the shafts clear. The script runs once after the board starts (about two
minutes), prints its results to the serial console, stops both motors and ends.

What this answers
-----------------
``0x77`` sets the target speed that later relative moves ``0x70`` use (hardware note C23). Not yet known:

  P5  the setting after power-on, and whether it survives a power cycle of the controller. The first moves of the script are relative moves
      with no ``0x77`` before them, so they run at whatever setting the controller holds. The script ends by leaving the setting at
      ``_MARKER`` percent. Procedure (one deployment, three runs):
        run A  after the copy: P5 shows what the controller held before (informative);
        run B  restart the program only (Ctrl-D in the serial console, or the board's reset button; the Nezha stays on): P5 must show
               ``_MARKER``, which checks the method;
        run C  Alex switches the Nezha off for about 10 s and on again; the program starts again (by itself if the board is powered by
               the Nezha, else by Ctrl-D or reset). P5 at ``_MARKER`` means the setting survives a power cycle; any other value is the
               power-on value.
  P6  whether other frames change the setting: target speed 30, then a ``start`` (``0x60`` at 80 percent, then a stop), a stop alone, a
      ``go_home`` (``0x1D``), an absolute move (``0x5D``), angle, speed and version reads, or nothing (control); then a relative move with
      no ``0x77`` before it.
      30 percent means unchanged.

  P7  what the library sees on an empty port (M1 and M2 have no motor): angle and speed reads, a stop, a relative move of 90 degrees,
      and the reads again 0.5 s later. The hardware note (C12) found reads of 0 and no error; this repeats it with the move, which a
      ``turn`` on an empty port would wait for (for ever, if the count stays 0).

Each speed is measured as degrees per second over the middle half of a move, and turned into a percent with a calibration in the same run
(target speed 30, 60 and 100 percent, then a relative move each).

Frames, safety and wear: as in ``code_stage4f.py`` (the library's pauses; ``alive`` after every block, ``RESULT DEAD`` on dead reads; varied
amounts and directions, a spread move of one turn plus 30 to 330 degrees before each block). No ``alive`` check before P5: after a power cycle
the counts may be 0, which ``alive`` would take for dead reads. After P5 a spread move of each motor checks the reads instead.

Reading the serial log: ``[P<n>]`` lines are results, one per move; ``TRACE`` lines the raw samples (ms after the move frame / count minus the
count at the start, tenths of a degree). The last lines are ``RESULT ...``, ``MARKER ...`` and ``END``.
"""

import random

import code_stage4f as f
from planetx import Nezha2

_M3 = f._M3
_M4 = f._M4
_MARKER = 37  # percent: the setting the script leaves behind; far from the 30, 50, 60, 80 and 100 that this work sends otherwise
_CAL = (30, 60, 100)
_P6_CHANGERS = ("none", "start", "stop", "home", "absolute", "reads")


def f_start(port, sign, percent):
    """Start (``0x60``) at ``percent``; ``sign`` +1 makes the count rise (direction byte 1), -1 fall (byte 2)."""
    return f._frame(port, 1 if sign > 0 else 2, 0x60, percent, 0xF5, 0)


def f_home(port):
    return f._frame(port, 0, 0x1D, 0, 0xF5, 0)


_sign = [1]


def _next_sign():
    _sign[0] = -_sign[0]
    return _sign[0]


def measure(w, port, label):
    """A relative move of 600 to 800 degrees with no ``0x77`` before it; returns its speed in degrees per second (None if not measurable)."""
    degrees = 600 + random.randint(0, 200)
    sign = _next_sign()
    c0 = f.rest(w, port)
    t0 = w.command(f.f_turn(port, degrees, sign))
    samples = f._travelled_until_rest(w, port, t0, 6000)
    w.command(f.f_stop(port))
    v = f.mid_speed(samples, c0, sign)
    if v is None and len(samples) >= 2:
        v = f.slope([(t, (c - c0) * sign) for t, c in samples], 200, samples[-1][0])  # a slow move that did not end within 6 s
    f.rest(w, port)
    print(f"[{label}] motor {port}: {sign * degrees:+d} degrees, speed {f._f(v)} deg/s")
    print(f"TRACE {label} motor {port} c0={c0}: {f._trace_text(samples, c0, 3)}")
    return v


def calibrate(w):
    """Degrees per second per percent, from relative moves at the target speeds ``_CAL``: a least-squares line through 0."""
    pairs = []
    for index, percent in enumerate(_CAL):
        port = _M3 if index % 2 == 0 else _M4
        w.command(f.f_limit(percent))
        v = measure(w, port, f"CAL {percent}")
        if v is not None:
            pairs.append((percent, abs(v)))
    if not pairs:
        return None
    rate = sum(p * v for p, v in pairs) / sum(p * p for p, _ in pairs)
    print(f"[CAL] {rate:.2f} deg/s per percent from " + ", ".join(f"{p}%: {v:.0f}" for p, v in pairs))
    return rate


def _percent(v, rate):
    if v is None or not rate:
        return "?"
    return f"{abs(v) / rate:.0f}"


def _p6_trial(w, port, changer):
    f.rest(w, port)
    w.command(f.f_limit(30))
    if changer == "start":
        w.command(f_start(port, _next_sign(), 80))
        f.time.sleep(0.5)
        w.command(f.f_stop(port))
    elif changer == "stop":
        w.command(f.f_stop(port))
    elif changer == "home":
        w.command(f_home(port))
        f.time.sleep(0.8)  # the drive home takes about 0.5 s; a move sent up to 200 ms after arrival is lost (hardware note C18)
    elif changer == "reads":  # angle, speed and version reads of both motors, as the library sends them between moves
        for port in (_M3, _M4):
            w.read(port, 0x46)
            w.read(port, 0x47)
        w.read(0, 0x88)
    elif changer == "absolute":
        c0 = f.rest(w, port)
        sign = _next_sign()
        target = (((c0 + sign * (200 + random.randint(0, 60)) * 10) % 3600) + 5) // 10 % 360
        w.command(f.f_abs(port, target, 2 if sign > 0 else 3))
    f.rest(w, port)
    return measure(w, port, f"P6 {changer}")


def p6_other_frames(w, rate, results):
    seen = {}
    for port in (_M3, _M4):
        f.spread(w, port)
        for changer in f._order(_P6_CHANGERS):
            seen.setdefault(changer, []).append(_percent(_p6_trial(w, port, changer), rate))
        f.alive(w, f"after P6 on motor {port}")
    results["P6"] = "percent after target speed 30 and then: " + "; ".join(f"{c} {'/'.join(seen.get(c, []))}" for c in _P6_CHANGERS)


def p7_empty_ports(w, results):
    seen = []
    for port in (1, 2):
        before = (w.count(port), w.read(port, 0x47)[0])
        w.command(f.f_stop(port))
        w.command(f.f_limit(50))
        w.command(f.f_turn(port, 90, 1))
        f.time.sleep(0.5)
        after = (w.count(port), w.read(port, 0x47)[0])
        print(f"[P7] empty port M{port}: angle/speed before {before[0]}/{before[1]}, after a stop and a 90 degree move {after[0]}/{after[1]}")
        seen.append(f"M{port} {before[0]}/{before[1]} -> {after[0]}/{after[1]}")
    f.alive(w, "after P7")
    results["P7"] = "angle/speed reads of the empty ports, before and 0.5 s after a stop and a 90 degree move: " + "; ".join(seen)


def run(bus):
    w = f.Wire(bus)
    results = {}
    started = f._now()
    try:
        version = w.read(0, 0x88)[0]
        print(f"Stage 4g: target speed setting probes. Nezha firmware V {version >> 16}.{(version >> 8) & 0xFF}.{version & 0xFF}; "
              f"counts M3 {w.count(_M3)}, M4 {w.count(_M4)}")
        first = {port: measure(w, port, "P5") for port in (_M3, _M4)}  # nothing but reads before these two moves
        for port in (_M3, _M4):  # a P5 move at a setting of 0 would not move the shaft; a spread move must, or the reads are dead
            f.spread(w, port)
        rate = calibrate(w)
        results["P5"] = (f"setting held at start: M3 {_percent(first[_M3], rate)} percent ({f._f(first[_M3])} deg/s), "
                         f"M4 {_percent(first[_M4], rate)} percent ({f._f(first[_M4])} deg/s)")
        p6_other_frames(w, rate, results)
        p7_empty_ports(w, results)
        f.alive(w, "at the end")
    except f.DeadReads as error:
        print(f"RESULT DEAD: {error}. Switch the Nezha off and on before the next run.")
    except Exception as error:  # noqa: BLE001
        f._print_exception(error)
        print(f"RESULT ERROR: {type(error).__name__}: {error}")
    finally:
        try:
            f.stop_both(w)
            w.command(f.f_limit(_MARKER))
        except Exception as error:  # noqa: BLE001
            print(f"stopping the motors failed: {type(error).__name__}: {error}")
    for key in ("P5", "P6", "P7"):
        if key in results:
            print(f"RESULT {key} INFO: {results[key]}")
    print(f"MARKER target speed left at {_MARKER} percent")
    print(f"END after {f._ms(f._now(), started) // 1000} s")
    return results


def main():
    Nezha2.I2C.init()
    run(Nezha2.I2C.bus)


if __name__ == "__main__":
    main()
