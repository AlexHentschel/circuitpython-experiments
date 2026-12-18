"""On-device bench, Stage 4d: how a motor read behaves on the Nezha V2 controller, as input for an asynchronous read.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the active one (``code_stage4d.py -> /code.py``). Comment any other
``-> /code.py`` line first. Background and decision gates: ``Notes/motor-async-read-plan.md`` (the experiments here are its M0 to M7).

Wiring: smart motors on M3 and M4, the PlanetX button module on J3, the rainbow ring on J2 (optional, ``_USE_RING``). Same setup as
``code_stage4c.py``. Motors turn freely at 30 percent (and for a short time at 60 percent): keep the shafts and anything attached to them clear.
The Nezha has to read correctly: if an experiment reports that the reads died, switch the Nezha off and on first.
Board writes: this file is copied to the board by hand (``.vscode/cpfiles.txt``), one deployment per edit.

Why raw frames
--------------
A read is "send a request frame, wait, read the reply". The experiments need to send the request and the reply read separately, and to put
other frames in between, which the library deliberately does not allow. So all experiments except M5 talk to the controller through the bus
object of ``Nezha2.I2C`` with hard-coded frames (same layout as ``planetx.motor._fill``). M5 uses the library as it is.

Controls (same as ``code_stage4c.py``)
--------------------------------------
  C (PlanetX module, blue)  go: run the experiment that is shown. Afterwards the next one is selected.
  D (PlanetX module, red)   stop: stop both motors and end the experiment that is running (the experiment ends at its next pause, within about 1 s).
  B (board)                 select the next experiment.          A (board)   select the previous experiment.
Matrix, idle: experiment number, cyan. Matrix, running: yellow. Ring: a bar that grows with each step. Verdict after a run, matrix and ring:
  INFO blue (a measurement, neither good nor bad)   PASS green   FAIL red   CHECK orange   ERROR magenta   STOPPED white

The experiments (digits on the matrix) and the run order
---------------------------------------------------------
Run them in this order; the bench selects the next one by itself after a run (A and B walk through the numbers instead). Every experiment that can
kill the reads is at the end, so that a kill costs as little as possible (see "Reads that die").
  0  settle sweep               How short can the wait between request and reply be, and how long may it be (100 ms down to 0)? Reply correct,
                               error or garbage per wait, at rest and while M3 turns. Also the real duration of a library-style read.      plan: U4, G1
  1  reply buffer               Two requests, then one read: which reply comes? Angle request then speed request. Read twice.             plan: U1 (answered), M1
  3  unread replies             Requests that are never read, then an ordinary read. Read without any request.                           plan: U3
  4  polling versus motion      The same 273 degree move with no polling, every 100 ms, every 25 ms: same end angle?                      plan: U5
  5  library capacity           Library ``angle()`` polled by 1, 2, 4 tasks next to a spinner task and a 10 ms ticker: how much loop
                               capacity is left, and how late does the ticker wake? Only reads, no command.                              plan: M5, G4
  6  empty ports                Read M1, M2 (no motor) and the version: error, zeros or hang?                                             plan: M6
  2  command in the window      A command is sent 0, 0.5, 1, 2 and 3 ms after a read request, before the reply is fetched (stop, speed
                               limit, start, relative turn; other motor and same motor). What happens to the reply, and does the command
                               still work?                                                                                              plan: U2, G2
  7  interrupted read, retry    The asynchronous read at its worst, with raw frames: request, a command in the window, the reply is not
                               fetched, a pause of 1 or 2 ms, a second request, 4 ms, fetch. Is the second reply right, are the reads alive?   plan: U2, U3, G2

Reads that die
--------------
The Nezha has a defect (the "zero-read bug", ``Notes/hardware/EF05071_smart-brick-motor.md``): after a command frame for motor p (move, stop, start)
followed by a read request for the same motor p within about 1 ms, every angle and speed read returns 0 until the Nezha is switched off and on. This
bench therefore never sends a read request less than 3 ms after a command frame (``Wire`` waits; ``_COOLDOWN_US``). M7 lowers that to 1 ms and 2 ms on
purpose. Experiments 2 and 7 are the ones with an unknown outcome. After every trial they check that both motors still read a nonzero angle; if not, the
experiment ends with ERROR "the reads died ..." naming the case. Then: switch the Nezha off and on, press Ctrl-D in the serial console, go on.
Before the first experiment each motor turns 3 turns and 107 degrees once, so that every angle is nonzero (a zero reply then means dead reads, not
"the count starts at 0" after a power cycle).

Reading the serial log
----------------------
Every line starts with ``[M<n>]``. The last line of an experiment is ``RESULT M<n> <verdict>: <summary>``. Angles are in tenths of a degree (raw
count of opcode 0x46); ``us`` is microseconds. Copy the whole log (from the I2C scan line to the last ``RESULTS`` line) back to the AI.
"""

import asyncio
import time

import display
import leds
from display import Emojis

from buttons import OnboardButtons
from planetx import Nezha2, PlanetXButtonSensor, PlanetXSmartMotor, RainbowRing

try:  # CircuitPython has ``sys.print_exception``; CPython has ``traceback.print_exception``.
    from sys import print_exception as _print_exception
except ImportError:
    from traceback import print_exception as _print_exception

# ----------------------------------------------------------------------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------------------------------------------------------------------

_M3 = 3  # motor number in byte [2] of a frame (Nezha2.M3)
_M4 = 4
_RING_PORT = Nezha2.J2
_BUTTON_PORT = Nezha2.J3
_USE_RING = True
_BRIGHTNESS = 0.10

_ADDR = 0x10  # the Nezha V2 motor controller
_REF_SETTLE_US = 20000  # a wait that is known to give a correct reply (bare-I2C reference run, 2026-12-11)
_SETTLES_US = (100000, 50000, 30000, 10000, 6000, 4000, 3000, 2000, 1500, 1000, 500, 250, 0)  # M0: waits between request and reply, longest first
_M0_TRIALS = 60
_COOLDOWN_US = 3000  # no read request goes out sooner than this after a command frame (the zero-read bug needs at least about 1000; see ``Wire``)
_MIN_COOLDOWN_US = 1000  # M7 lowers the pause to this at the least; below it the reads die within a few rounds (hardware note, run S2-9 to S2-13)
_ROTATE_DEG = 1187  # the first turn of each motor after the start: 3 turns and 107 degrees, so that it rests at a new position and reads nonzero
_M2_DELAYS_US = (0, 500, 1000, 2000, 3000)  # M2: pause between the end of the read request and the start of the command frame
_M2_TRIALS = 3  # per variant and delay
_M2_FETCH_US = 6000  # M2: the reply is fetched this long after the request (a fetch 4 to 24 ms after the request is correct)
_M7_DELAY_US = 2000  # M7: pause between request and command (the command then ends about 3 ms after the request: after the reply was ready)
_M7_COOLDOWNS_US = (2000, 1000)  # M7: pause between the command and the second request
_M7_TRIALS = 5  # per case and pause

_VERDICT_LOOK = {
    "PASS": (Emojis.YES, leds.GREEN),
    "FAIL": (Emojis.NO, leds.RED),
    "INFO": (Emojis.SURPRISED, leds.BLUE),
    "CHECK": (Emojis.CONFUSED, leds.ORANGE),
    "ERROR": (Emojis.SAD, leds.MAGENTA),
    "STOPPED": (Emojis.MEH, leds.WHITE),
}

time.sleep(5)  # time to open the serial console


class BenchError(Exception):
    """The controller did not give the reference answer the experiment needs, so the experiment cannot go on."""


class DeadReads(BenchError):
    """A motor with a nonzero angle reads 0 twice in a row: the controller is in the zero-read state."""


# ----------------------------------------------------------------------------------------------------------------------------------
# Frames and the wire
# ----------------------------------------------------------------------------------------------------------------------------------


def _frame(port, arg, opcode, high, mode, low):
    """The 8-byte Nezha V2 frame ``FF F9 port arg opcode high mode low``; ``port`` 0 addresses the whole board."""
    return bytes((0xFF, 0xF9, port, arg, opcode, high, mode, low))


def f_read(port, opcode):
    """Read request: opcode 0x46 (angle, 4 byte reply), 0x47 (speed, 2 byte reply) or 0x88 (firmware version, 3 byte reply)."""
    return _frame(port, 0, opcode, 0, 0xF5 if opcode != 0x88 else 0, 0)


def f_stop(port):
    return _frame(port, 0, 0x5F, 0, 0xF5, 0)


def f_start(port, speed, direction=1):
    """Turn until stopped. ``speed`` is a percent of top speed, ``direction`` 1 is CLOCKWISE."""
    return _frame(port, direction, 0x60, speed, 0xF5, 0)


def f_limit(speed):
    """Speed limit (percent of top speed) that the next relative move uses; sent to port 0, the whole board."""
    value = speed * 9
    return _frame(0, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)


def f_turn(port, degrees, direction=1):
    """Relative move of ``degrees`` (0 to 65535) at the current speed limit."""
    return _frame(port, direction, 0x70, (degrees >> 8) & 0xFF, 2, degrees & 0xFF)


_READ_OPCODES = (0x46, 0x47, 0x88)  # angle, speed, version: the frames that get a reply


def _err(error):
    return f"{type(error).__name__}: {error}"


def _wait_us(us):
    """Busy wait (the clock steps in about 30 us on this board). Never yields, on purpose."""
    end = time.monotonic_ns() + us * 1000
    while time.monotonic_ns() < end:
        pass


def _hex(data):
    return " ".join("%02X" % byte for byte in data)


class Wire:
    """One lock-write-unlock or lock-read-unlock at a time on the shared bus. Methods return an error text, or None when it worked."""

    def __init__(self, bus):
        self.bus = bus
        self.bufs = {4: bytearray(4), 2: bytearray(2), 3: bytearray(3)}
        self.cooldown_us = _COOLDOWN_US  # the pause after a command frame before the next read request (M7 changes it, never below _MIN_COOLDOWN_US)
        self.quiet_ns = 0  # no read request before this time

    def write(self, frame):
        """Send one frame. A read request waits until ``cooldown_us`` have passed since the last command frame (the zero-read bug); a command frame
        starts that pause. Every frame without a reply (stop, start, move, speed limit) is a command."""
        is_read = frame[4] in _READ_OPCODES
        if is_read:
            left = self.quiet_ns - time.monotonic_ns()
            if left > 0:
                _wait_us(left // 1000 + 1)
        if not self.bus.try_lock():
            raise RuntimeError("the I2C bus is locked by other code")
        try:
            self.bus.writeto(_ADDR, frame)
            error = None
        except Exception as caught:  # noqa: BLE001
            error = _err(caught)
        finally:
            self.bus.unlock()
        if not is_read:
            self.quiet_ns = time.monotonic_ns() + max(_MIN_COOLDOWN_US, self.cooldown_us) * 1000
        return error

    def note_command(self):
        """Tell the wire that code outside it (the library: ``deinit`` sends a stop frame) has just sent a command frame."""
        self.quiet_ns = time.monotonic_ns() + max(_MIN_COOLDOWN_US, self.cooldown_us) * 1000

    def fetch(self, size):
        """Read ``size`` bytes (4, 2 or 3). Returns ``(value, raw_bytes, error)``. 4 bytes: signed little endian; 2: unsigned; 3: ``x.y.z`` as x*65536+y*256+z."""
        buf = self.bufs[size]
        if not self.bus.try_lock():
            raise RuntimeError("the I2C bus is locked by other code")
        try:
            self.bus.readfrom_into(_ADDR, buf)
        except Exception as error:  # noqa: BLE001
            return None, b"", _err(error)
        finally:
            self.bus.unlock()
        raw = bytes(buf)
        number = int.from_bytes(raw, "little")
        if size == 4 and number >= 2147483648:
            number -= 4294967296
        elif size == 3:
            number = (raw[0] << 16) | (raw[1] << 8) | raw[2]
        return number, raw, None

    def ask(self, port, opcode, settle_us=_REF_SETTLE_US):
        """Request, busy-wait ``settle_us``, read: one blocking read as the library does it.

        Returns ``(value, raw, error, t_request_ns, gap_us)``; ``gap_us`` is the measured time between the end of the request and the start of the read.
        """
        size = 4 if opcode == 0x46 else 2 if opcode == 0x47 else 3
        t_request = time.monotonic_ns()
        error = self.write(f_read(port, opcode))
        if error:
            return None, b"", error, t_request, 0
        t_written = time.monotonic_ns()
        _wait_us(settle_us)
        t_read = time.monotonic_ns()
        value, raw, error = self.fetch(size)
        return value, raw, error, t_request, (t_read - t_written) // 1000


# ----------------------------------------------------------------------------------------------------------------------------------
# The bench: wire, output and small shared steps
# ----------------------------------------------------------------------------------------------------------------------------------


class Bench:
    """Holds the wire, prints with the experiment's tag, drives the ring bar, and has the reference reads."""

    def __init__(self, wire, ring):
        self.w = wire
        self.ring = ring
        self.exp = 0
        self._steps = 1
        self._done = 0
        self.rotated = set()  # the motors that already turned once since the start

    def say(self, text):
        print(f"[M{self.exp}] {text}")

    def begin(self, steps):
        self._steps = steps
        self._done = 0
        self._bar(0)

    def advance(self, text=None):
        self._done += 1
        if text:
            self.say(f"step {self._done}/{self._steps}: {text}")
        self._bar(self._done)

    def _bar(self, done):
        if self.ring is not None:
            lit = min(8, done * 8 // self._steps)
            self.ring.render_pattern("#" * lit + "." * (8 - lit), leds.YELLOW)

    def angle(self, port):
        """Reference angle (20 ms wait). Returns ``(tenths, t_request_ns)``; raises ``BenchError`` if the controller does not answer."""
        value, raw, error, t_request, _ = self.w.ask(port, 0x46)
        if error:
            raise BenchError(f"reference angle of motor {port} failed: {error}")
        return value, t_request

    def speed(self, port):
        """Reference speed count (20 ms wait)."""
        value, raw, error, _, _ = self.w.ask(port, 0x47)
        if error:
            raise BenchError(f"reference speed of motor {port} failed: {error}")
        return value

    async def moved(self, port, ms=100):
        """How many tenths the angle changed over ``ms`` (two reference reads, async pause between)."""
        first, _ = self.angle(port)
        await asyncio.sleep_ms(ms)
        second, _ = self.angle(port)
        return second - first

    async def settle_motors(self, ms=400):
        self.w.write(f_stop(_M3))
        self.w.write(f_stop(_M4))
        await asyncio.sleep_ms(ms)

    def alive(self, where):
        """Raise ``DeadReads`` when a motor reads angle 0 twice, 20 ms apart. Valid only after ``prepare``: from then on every angle is nonzero."""
        for port in (_M3, _M4):
            first, _ = self.angle(port)
            if first == 0:
                second, _ = self.angle(port)
                if second == 0:
                    raise DeadReads(f"the reads died {where}: motor {port} reads angle 0 twice in a row. Switch the Nezha off and on, press Ctrl-D "
                                    f"in the serial console, then go on with the experiments that have not run yet")

    async def rotate(self, port, degrees, direction):
        """Turn ``port`` by ``degrees`` at 30 percent and wait until the angle has changed that much (at most about 15 s)."""
        start, _ = self.angle(port)
        self.w.write(f_limit(30))
        self.w.write(f_turn(port, degrees, direction))
        waited = 0
        gained = 0
        while waited < 15000 and gained < degrees * 10 - 60:
            await asyncio.sleep_ms(100)
            waited += 100
            gained = abs(self.angle(port)[0] - start)
        self.w.write(f_stop(port))
        await asyncio.sleep_ms(300)
        return gained

    async def prepare(self):
        """Before an experiment: the first time after the start each motor turns ``_ROTATE_DEG`` degrees (new rest position, nonzero angle, and a
        check that the motor turns and reads); later a motor that reads 0 is turned once more. Raises ``DeadReads`` when a motor does not report a turn."""
        for port in (_M3, _M4):
            value, _ = self.angle(port)
            if port in self.rotated and value != 0:
                continue
            degrees = _ROTATE_DEG if port not in self.rotated else 200
            self.say(f"motor {port} reads {value}; turning it {degrees} degrees first")
            gained = await self.rotate(port, degrees, 1 + (port & 1))
            self.rotated.add(port)
            if gained < degrees * 10 - 100:
                raise DeadReads(f"motor {port} did not report its {degrees} degree turn (angle changed by {gained} tenths): the motor is not connected, "
                                f"or the reads died. Switch the Nezha off and on, press Ctrl-D in the serial console and start again")
        self.w.write(f_limit(100))


def _interpolate(before, t_before, after, t_after, t):
    """The angle at time ``t`` on the straight line between two reference reads."""
    if t_after == t_before:
        return before
    return before + (after - before) * (t - t_before) / (t_after - t_before)


def _median(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2] if ordered else 0


# ----------------------------------------------------------------------------------------------------------------------------------
# M0: how short can the wait be
# ----------------------------------------------------------------------------------------------------------------------------------


async def m0_settle_sweep(b):
    w = b.w
    b.begin(2 * len(_SETTLES_US) + 1)
    version, raw, error, _, _ = w.ask(0, 0x88)
    b.say(f"firmware version (port 0): {_hex(raw) if not error else error}")
    reliable = {False: None, True: None}  # smallest wait such that it and every longer wait was clean
    for moving in (False, True):
        await b.settle_motors(500)
        if moving:
            w.write(f_start(_M3, 30))
            await asyncio.sleep_ms(800)
        label = "M3 turning at 30 %" if moving else "at rest"
        clean_from = None
        broken = False  # set at the first wait (longest first) that fails; shorter waits then no longer count
        for settle in _SETTLES_US:
            ok = errors = zeros = off = 0
            gaps = []
            devs = []
            for _ in range(_M0_TRIALS):
                before, t_before = b.angle(_M3)
                value, raw, error, t_request, gap = w.ask(_M3, 0x46, settle)
                after, t_after = b.angle(_M3)
                gaps.append(gap)
                if error:
                    errors += 1
                else:
                    dev = value - _interpolate(before, t_before, after, t_after, t_request)
                    if abs(dev) <= (60 if moving else 15):
                        ok += 1
                        devs.append(dev)
                    elif value == 0:
                        zeros += 1
                    else:
                        off += 1
                await asyncio.sleep_ms(0)
            mean = sum(devs) / len(devs) if devs else 0
            b.say(f"{label}: wait {settle:5d} us (measured gap median {_median(gaps)} us): ok {ok}/{_M0_TRIALS}, error {errors}, zero {zeros}, "
                  f"off {off}, mean deviation {mean:+.1f} tenths")
            if ok == _M0_TRIALS and not broken:
                clean_from = settle
            else:
                broken = True
            b.advance()
        b.alive(f"after the sweep ({label})")
        reliable[moving] = clean_from
    # The real cost of one read as the library does it: request, ``time.sleep(0.004)``, reply.
    totals = []
    writes = []
    sleeps = []
    reads = []
    for _ in range(40):
        t0 = time.monotonic_ns()
        w.write(f_read(_M3, 0x46))
        t1 = time.monotonic_ns()
        time.sleep(0.004)
        t2 = time.monotonic_ns()
        w.fetch(4)
        t3 = time.monotonic_ns()
        writes.append((t1 - t0) // 1000)
        sleeps.append((t2 - t1) // 1000)
        reads.append((t3 - t2) // 1000)
        totals.append((t3 - t0) // 1000)
    b.say(f"library-style read (time.sleep(0.004)), median of 40: request {_median(writes)} us, sleep {_median(sleeps)} us, reply {_median(reads)} us, "
          f"total {_median(totals)} us (min {min(totals)}, max {max(totals)})")
    b.advance()
    return "INFO", (f"smallest wait with no failure from there on: at rest {reliable[False]} us, moving {reliable[True]} us (None: not even 10 ms was clean); "
                    f"library-style read costs {_median(totals)} us")


# ----------------------------------------------------------------------------------------------------------------------------------
# M1: one reply buffer or one per motor
# ----------------------------------------------------------------------------------------------------------------------------------


async def _separate_motors(b):
    """Park M3 and M4 at angles at least 30 degrees apart. Returns the two raw counts."""
    w = b.w
    for _ in range(6):
        a3, _ = b.angle(_M3)
        a4, _ = b.angle(_M4)
        if abs(a3 - a4) >= 300:
            return a3, a4
        w.write(f_start(_M4, 30))
        await asyncio.sleep_ms(400)
        await b.settle_motors(600)
    raise BenchError("could not park the two motors at different angles")


async def m1_reply_buffer(b):
    w = b.w
    b.begin(3)
    await b.settle_motors(600)
    a3, a4 = await _separate_motors(b)
    b.say(f"parked: M3 {a3}, M4 {a4} tenths")
    summary = []
    # (a) two requests for different motors, one read
    for first, second in ((_M3, _M4), (_M4, _M3)):
        tally = {"M3": 0, "M4": 0, "other": 0, "error": 0}
        example = ""
        for _ in range(20):
            w.write(f_read(first, 0x46))
            w.write(f_read(second, 0x46))
            _wait_us(_REF_SETTLE_US)
            value, raw, error = w.fetch(4)
            if error:
                tally["error"] += 1
            elif abs(value - a3) <= 15:
                tally["M3"] += 1
            elif abs(value - a4) <= 15:
                tally["M4"] += 1
            else:
                tally["other"] += 1
                example = _hex(raw)
            await asyncio.sleep_ms(0)
        b.say(f"request M{first} then M{second}, one read of 4 bytes: reply was M3 {tally['M3']}, M4 {tally['M4']}, other {tally['other']} {example}, "
              f"error {tally['error']} (of 20)")
        winner = "last request" if tally["M3" if second == _M3 else "M4"] == 20 else "first request" if tally["M3" if first == _M3 else "M4"] == 20 else "mixed"
        summary.append(f"M{first} then M{second}: {winner} wins")
    b.advance()
    # (b) angle request, then speed request, read 4 bytes while M3 turns
    w.write(f_start(_M3, 30))
    await asyncio.sleep_ms(800)
    tally = {"angle": 0, "speed": 0, "other": 0, "error": 0}
    examples = []
    for _ in range(20):
        before, t_before = b.angle(_M3)
        w.write(f_read(_M3, 0x46))
        t_request = time.monotonic_ns()
        w.write(f_read(_M3, 0x47))
        _wait_us(_REF_SETTLE_US)
        value, raw, error = w.fetch(4)
        after, t_after = b.angle(_M3)
        if error:
            tally["error"] += 1
        elif abs(value - _interpolate(before, t_before, after, t_after, t_request)) <= 60:
            tally["angle"] += 1
        elif raw[2] == 0 and raw[3] == 0 and 100 <= value <= 700:
            tally["speed"] += 1
        else:
            tally["other"] += 1
            if len(examples) < 3:
                examples.append(_hex(raw))
        await asyncio.sleep_ms(0)
    b.say(f"request angle then speed, read 4 bytes (M3 turning): angle {tally['angle']}, speed-like {tally['speed']}, other {tally['other']} {examples}, "
          f"error {tally['error']} (of 20)")
    summary.append(f"angle then speed: {'speed wins' if tally['speed'] == 20 else 'angle stays' if tally['angle'] == 20 else 'mixed'}")
    await b.settle_motors(600)
    b.advance()
    # (c) read again without a new request, at rest
    tally = {"same": 0, "zeros": 0, "other": 0, "error": 0}
    for _ in range(20):
        w.write(f_read(_M3, 0x46))
        _wait_us(_REF_SETTLE_US)
        first_value, raw, error = w.fetch(4)
        second_value, raw2, error2 = w.fetch(4)
        if error or first_value is None:
            tally["error"] += 1
        elif error2:
            tally["error"] += 1
        elif second_value == first_value:
            tally["same"] += 1
        elif second_value == 0:
            tally["zeros"] += 1
        else:
            tally["other"] += 1
        await asyncio.sleep_ms(0)
    b.say(f"second read without a new request (rest): same value {tally['same']}, zeros {tally['zeros']}, other {tally['other']}, error {tally['error']} (of 20)")
    summary.append(f"second read: {'same value again' if tally['same'] == 20 else 'zeros' if tally['zeros'] == 20 else 'error' if tally['error'] == 20 else 'mixed'}")
    b.advance()
    return "INFO", "; ".join(summary)


# ----------------------------------------------------------------------------------------------------------------------------------
# M2: a command in the window between a read request and the fetch of its reply
# ----------------------------------------------------------------------------------------------------------------------------------
# An asynchronous read leaves the controller alone between request and fetch, so another task may send a command in that window. The
# zero-read investigation found that a stop for the other motor, sent about 1 ms or more after the request, turns the pending reply into 0
# (no lasting harm), and that one sent sooner leaves it intact. This experiment repeats that for more command types and for the motor that is
# being read, and checks that every command still takes effect. The delay is the pause between the end of the request and the START of the
# command frame; an 8-byte frame needs about 1.1 ms on the wire after that.


async def _effect_stop_self(b, ctx):
    await asyncio.sleep_ms(400)
    delta = await b.moved(_M3)
    return abs(delta) < 10, f"M3 moved {delta} tenths in 100 ms after the stop"


async def _effect_stop_other(b, ctx):
    await asyncio.sleep_ms(400)
    delta4 = await b.moved(_M4)
    speed3 = b.speed(_M3)
    return abs(delta4) < 10 and speed3 > 100, f"M4 moved {delta4} tenths after its stop, M3 speed count {speed3}"


async def _effect_limit(b, ctx):
    """The limit of 60 percent only shows in a relative move: turn M4 and compare its speed with the 30 percent run of the prologue."""
    b.w.write(f_turn(_M4, 540, ctx["direction"]))
    await asyncio.sleep_ms(400)
    speed = b.speed(_M4)
    b.w.write(f_stop(_M4))
    return speed >= 1.5 * ctx["speed30"], f"M4 speed count {speed} under the limit sent in the window, {ctx['speed30']} at 30 %"


async def _effect_start_other(b, ctx):
    await asyncio.sleep_ms(400)
    delta = await b.moved(_M4)
    return abs(delta) > 100, f"M4 moved {delta} tenths in 100 ms after its start"


async def _effect_restart_self(b, ctx):
    await asyncio.sleep_ms(700)
    speed = b.speed(_M3)
    before = ctx["speed_before"]
    return speed >= 1.6 * before, f"M3 speed count {speed} after the 60 % start, {before} before at 30 %"


async def _effect_turn_other(b, ctx):
    await asyncio.sleep_ms(1500)
    angle, _ = b.angle(_M4)
    gained = abs(angle - ctx["m4_before"])
    return 800 <= gained <= 1000, f"M4 turned {gained} tenths for the 90 degree move"


# name, M4 running before the window, frame sent in the window (as a function of the direction 1 or 2), effect check. Safest first: the stop for the
# other motor is the case that the investigation already ran; commands for the motor that is being read come last.
_M2_VARIANTS = (
    ("stop M4 (other motor, running)", True, lambda d: f_stop(_M4), _effect_stop_other),
    ("speed limit 60 % to port 0", False, lambda d: f_limit(60), _effect_limit),
    ("start M4 (other motor, at rest)", False, lambda d: f_start(_M4, 30, d), _effect_start_other),
    ("relative 90 degree turn of M4 (other motor)", False, lambda d: f_turn(_M4, 90, d), _effect_turn_other),
    ("stop M3 (the motor being read)", False, lambda d: f_stop(_M3), _effect_stop_self),
    ("start M3 again at 60 % (the motor being read)", False, lambda d: f_start(_M3, 60, d), _effect_restart_self),
)


async def _window_start(b, m4_running, direction):
    """Both motors settle, then M3 (and M4) turn at 30 percent; returns the reference values for one trial."""
    w = b.w
    await b.settle_motors(250)
    w.write(f_limit(30))
    w.write(f_start(_M3, 30, direction))
    if m4_running:
        w.write(f_start(_M4, 30, direction))
    await asyncio.sleep_ms(600)
    return {"speed_before": b.speed(_M3), "m4_before": b.angle(_M4)[0], "direction": direction}


def _in_bracket(value, before, after):
    """Is ``value`` between the two reference reads (either direction of travel), give or take 2 degrees?"""
    return min(before, after) - 20 <= value <= max(before, after) + 20


async def m2_command_in_gap(b):
    w = b.w
    b.begin(len(_M2_VARIANTS))
    # The 30 percent speed count of M4, for the speed-limit variant.
    await b.settle_motors(300)
    w.write(f_limit(30))
    w.write(f_turn(_M4, 540, 1))
    await asyncio.sleep_ms(400)
    speed30 = b.speed(_M4)
    await b.settle_motors(400)
    if speed30 < 100:
        raise BenchError(f"M4 turned at only {speed30} counts of speed at 30 percent; check the motor")
    b.say(f"M4 speed count at 30 percent: {speed30}")
    all_effects_ok = True
    zeros_by_delay = {delay: 0 for delay in _M2_DELAYS_US}
    trials_by_delay = {delay: 0 for delay in _M2_DELAYS_US}
    number = 0
    for name, m4_running, make_frame, effect in _M2_VARIANTS:
        cells = []
        for delay in _M2_DELAYS_US:
            valid = zero = other = errors = effects = 0
            details = []
            for _ in range(_M2_TRIALS):
                direction = 1 + (number & 1)  # the direction alternates from trial to trial, so the shafts do not repeat one movement
                number += 1
                ctx = await _window_start(b, m4_running, direction)
                ctx["speed30"] = speed30
                before, _ = b.angle(_M3)
                # ---- the sequence under test: no await from the request to the fetch ----
                request_error = w.write(f_read(_M3, 0x46))
                t_request = time.monotonic_ns()
                _wait_us(delay)
                gap_error = w.write(make_frame(direction))
                _wait_us(max(0, _M2_FETCH_US - (time.monotonic_ns() - t_request) // 1000))
                value, raw, read_error = w.fetch(4)
                # -------------------------------------------------------------------------
                after, _ = b.angle(_M3)
                b.alive(f"in '{name}', delay {delay} us")
                trials_by_delay[delay] += 1
                if request_error or gap_error or read_error:
                    errors += 1
                    details.append(request_error or gap_error or read_error)
                elif _in_bracket(value, before, after):
                    valid += 1
                elif value == 0:
                    zero += 1
                    zeros_by_delay[delay] += 1
                else:
                    other += 1
                    if len(details) < 2:
                        details.append(f"reply {_hex(raw)} = {value}, expected between {before} and {after}")
                ok, text = await effect(b, ctx)
                if ok:
                    effects += 1
                else:
                    details.append(f"EFFECT MISSING at delay {delay} us: {text}")
                b.alive(f"after the effect check of '{name}', delay {delay} us")
            cells.append(f"{delay} us: reply right {valid}, zero {zero}, other {other}, error {errors}, command effective {effects}/{_M2_TRIALS}"
                         + (f" {details[:2]}" if details else ""))
            all_effects_ok = all_effects_ok and effects == _M2_TRIALS
        b.say(f"{name}:")
        for cell in cells:
            b.say("    " + cell)
        b.advance()
    w.write(f_limit(100))
    zero_text = ", ".join(f"{delay} us: {zeros_by_delay[delay]}/{trials_by_delay[delay]}" for delay in _M2_DELAYS_US)
    b.say(f"zero replies by delay over all variants: {zero_text}")
    if not all_effects_ok:
        return "FAIL", "a command sent between request and fetch did not take effect in some trials (see the EFFECT MISSING lines): gate G2 fails"
    return "INFO", f"every command took effect; zero replies by delay: {zero_text}"


# ----------------------------------------------------------------------------------------------------------------------------------
# M7: the interrupted read and its retry, the way an asynchronous read would do it (raw frames, no library)
# ----------------------------------------------------------------------------------------------------------------------------------
# Sequence: request for M3; after ``_M7_DELAY_US`` another task's command; the reply is NOT fetched (the counter of the read noticed the command);
# a pause of 1 or 2 ms (the cool-down of the fix); a second request; 4 ms; fetch. The second request comes right after a command and right after an
# unread request, a combination no earlier run has tried, and in the cases "stop M3" and "start M3" for the very motor that is read: the pair
# that kills the reads when the pause is missing. The pause is the thing under test; the experiment ends with ERROR as soon as the reads die.

_M7_CASES = (
    ("stop M4 (other motor, running)", True, lambda d: f_stop(_M4)),
    ("start M4 (other motor, at rest)", False, lambda d: f_start(_M4, 30, d)),
    ("stop M3 (the motor being read)", False, lambda d: f_stop(_M3)),
    ("start M3 again at 60 % (the motor being read)", False, lambda d: f_start(_M3, 60, d)),
)


async def m7_interrupted_read(b):
    w = b.w
    b.begin(len(_M7_CASES) * len(_M7_COOLDOWNS_US))
    all_right = True
    lines = []
    number = 0
    try:
        for name, m4_running, make_frame in _M7_CASES:
            for cooldown in _M7_COOLDOWNS_US:
                w.cooldown_us = cooldown
                right = zero = other = errors = 0
                spans = []
                details = []
                for _ in range(_M7_TRIALS):
                    direction = 1 + (number & 1)
                    number += 1
                    w.cooldown_us = _COOLDOWN_US  # the set-up reads use the safe pause; only the retry below uses the pause under test
                    await _window_start(b, m4_running, direction)
                    before, _ = b.angle(_M3)
                    w.cooldown_us = cooldown
                    # ---- the sequence under test: no await ----
                    t0 = time.monotonic_ns()
                    request_error = w.write(f_read(_M3, 0x46))
                    _wait_us(_M7_DELAY_US)
                    gap_error = w.write(make_frame(direction))  # this command ends the window; its reply is never fetched
                    value, raw, read_error, _, _ = w.ask(_M3, 0x46, 4000)  # waits the pause under test after the command, then request, 4 ms, fetch
                    t1 = time.monotonic_ns()
                    # --------------------------------------------
                    w.cooldown_us = _COOLDOWN_US
                    after, _ = b.angle(_M3)
                    b.alive(f"in '{name}', pause {cooldown} us")
                    spans.append((t1 - t0) // 1000)
                    if request_error or gap_error or read_error:
                        errors += 1
                        details.append(request_error or gap_error or read_error)
                    elif _in_bracket(value, before, after):
                        right += 1
                    elif value == 0:
                        zero += 1
                    else:
                        other += 1
                        if len(details) < 2:
                            details.append(f"reply {_hex(raw)} = {value}, expected between {before} and {after}")
                lines.append(f"{name}, pause {cooldown} us: second reply right {right}/{_M7_TRIALS}, zero {zero}, other {other}, error {errors}; "
                             f"request to second fetch: median {_median(spans)} us, max {max(spans)} us" + (f" {details[:2]}" if details else ""))
                b.say(lines[-1])
                all_right = all_right and right == _M7_TRIALS
                b.advance()
    finally:
        w.cooldown_us = _COOLDOWN_US
    if not all_right:
        return "FAIL", "the second read after an interrupted one was not always right (see the lines): the retry as designed does not work; gate G2 fails"
    return "PASS", ("the second reply was right and the reads stayed alive in every case, at pauses of "
                    + " and ".join(f"{pause} us" for pause in _M7_COOLDOWNS_US) + f" ({len(lines) * _M7_TRIALS} interrupted reads)")


# ----------------------------------------------------------------------------------------------------------------------------------
# M3: requests that are never read
# ----------------------------------------------------------------------------------------------------------------------------------


async def m3_unread_replies(b):
    w = b.w
    b.begin(3)
    await b.settle_motors(600)
    a3, _ = b.angle(_M3)
    a4, _ = b.angle(_M4)
    version, raw, error, _, _ = w.ask(0, 0x88)
    if error:
        raise BenchError(f"version read failed: {error}")
    bad = []
    # (a) one unread request, a pause, then an ordinary read
    ok = 0
    for _ in range(10):
        w.write(f_read(_M3, 0x46))
        await asyncio.sleep_ms(500)
        value, _, error, _, _ = w.ask(_M3, 0x46)
        if not error and abs(value - a3) <= 15:
            ok += 1
        else:
            bad.append(f"after one unread request: {value} {error}")
    b.say(f"one unread request, 500 ms, ordinary read of M3: correct {ok}/10")
    b.advance()
    # (b) a burst of unread requests of every kind, then an ordinary read
    ok = 0
    version_ok = 0
    for _ in range(5):
        for _ in range(5):
            w.write(f_read(_M3, 0x46))
            w.write(f_read(_M4, 0x46))
            w.write(f_read(_M3, 0x47))
            w.write(f_read(_M4, 0x47))
        _wait_us(50000)
        value, _, error, _, _ = w.ask(_M4, 0x46)
        if not error and abs(value - a4) <= 15:
            ok += 1
        else:
            bad.append(f"after 20 unread requests: {value} {error}")
        again, _, error, _, _ = w.ask(0, 0x88)
        if not error and again == version:
            version_ok += 1
        await asyncio.sleep_ms(0)
    b.say(f"20 unread requests in a row, then an ordinary read of M4: correct {ok}/5; firmware version read correct {version_ok}/5")
    b.advance()
    # (c) reads with no request in front of them (information only)
    notes = []
    w.write(f_read(_M3, 0x46))
    _wait_us(_REF_SETTLE_US)
    first, raw1, _ = w.fetch(4)
    await asyncio.sleep_ms(100)
    value, raw, error = w.fetch(4)
    notes.append(f"read 100 ms after a consumed reply: {_hex(raw) if not error else error}")
    w.write(f_stop(_M3))
    _wait_us(_REF_SETTLE_US)
    value, raw, error = w.fetch(4)
    notes.append(f"read right after a stop command: {_hex(raw) if not error else error}")
    b.say("; ".join(notes) + f" (the last real reply was {_hex(raw1)})")
    b.advance()
    if bad:
        b.say(f"wrong or failed ordinary reads: {bad[:5]}")
        return "FAIL", "an unread request disturbed a later ordinary read: gate G2 fails"
    return "PASS", "unread requests (single and burst) did not disturb the next ordinary read or the version read"


# ----------------------------------------------------------------------------------------------------------------------------------
# M4: does polling disturb a move
# ----------------------------------------------------------------------------------------------------------------------------------


async def m4_polling_vs_motion(b):
    w = b.w
    levels = (("no polling", None), ("every 100 ms", 100), ("every 25 ms", 25))
    repeats = 3
    b.begin(len(levels) * repeats)
    finals = {}
    for repeat in range(repeats):
        direction = 1 + (repeat & 1)  # the shaft does not repeat one movement: the direction alternates per repeat; the three levels share it
        for name, period in levels:
            await b.settle_motors(700)
            start, _ = b.angle(_M3)
            w.write(f_limit(30))
            w.write(f_turn(_M3, 273, direction))
            t0 = time.monotonic_ns()  # the first poll goes out 3 ms after the move frame (``Wire`` keeps the pause that the zero-read bug needs)
            arrive = None
            poll_errors = 0
            if period is None:
                await asyncio.sleep_ms(3500)
            else:
                while (time.monotonic_ns() - t0) < 3500 * 1000000:
                    value, raw, error, _, _ = w.ask(_M3, 0x46, 4000)  # the library's wait
                    if error:
                        poll_errors += 1
                    elif arrive is None and abs(value - start) >= 2700:
                        arrive = (time.monotonic_ns() - t0) // 1000000
                    await asyncio.sleep_ms(period)
            final, _ = b.angle(_M3)
            delta = abs(final - start)
            finals.setdefault(name, []).append(delta)
            b.say(f"run {repeat + 1}, {name}: moved {delta} tenths (a clean 273 degrees is 2730), 2700 reached after {arrive} ms, poll errors {poll_errors}")
            b.advance()
    everything = [delta for deltas in finals.values() for delta in deltas]
    spread = max(everything) - min(everything)
    means = ", ".join(f"{name} {sum(deltas) / len(deltas):.0f}" for name, deltas in finals.items())
    b.say(f"mean end change per level (tenths): {means}; spread over all {len(everything)} runs: {spread} tenths")
    w.write(f_limit(100))
    if spread <= 30:
        return "PASS", f"polling did not change the end angle (spread {spread} tenths over {len(everything)} runs; the motor's stated accuracy is 30 tenths)"
    return "CHECK", f"end angles differ by {spread} tenths between runs; compare the levels in the log: {means}"


# ----------------------------------------------------------------------------------------------------------------------------------
# M5: loop capacity with the library as it is
# ----------------------------------------------------------------------------------------------------------------------------------

_M5_MS = 4000


async def _spinner(stats):
    spins = 0
    try:
        while True:
            spins += 1
            await asyncio.sleep_ms(0)
    finally:
        stats["spins"] = spins


async def _ticker(stats):
    count = 0
    total = 0
    worst = 0
    try:
        while True:
            due = time.monotonic_ns() + 10000000
            await asyncio.sleep_ms(10)
            late = max(0, time.monotonic_ns() - due)
            count += 1
            total += late
            worst = max(worst, late)
    finally:
        stats["ticks"] = count
        stats["late_mean_us"] = total // max(1, count) // 1000
        stats["late_max_us"] = worst // 1000


async def _poller(motor, interval_ms, stats, key):
    reads = 0
    spent = 0
    errors = 0
    last_error = ""
    try:
        while True:
            t0 = time.monotonic_ns()
            try:
                motor.angle()
            except Exception as error:  # noqa: BLE001
                errors += 1
                last_error = _err(error)
            spent += time.monotonic_ns() - t0
            reads += 1
            await asyncio.sleep_ms(interval_ms)
    finally:
        stats[key] = (reads, spent // max(1, reads) // 1000, errors, last_error)


async def m5_library_capacity(b):
    b.w.write(f_stop(_M3))
    b.w.write(f_stop(_M4))
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    # name, ((motor, interval_ms), ...)
    scenarios = (
        ("idle (spinner and ticker only)", ()),
        ("1 poller on M3, every 23 ms", ((m3, 23),)),
        ("2 pollers (M3, M4), every 23 ms", ((m3, 23), (m4, 23))),
        ("4 pollers (2 per motor), every 23 ms", ((m3, 23), (m4, 23), (m3, 23), (m4, 23))),
        ("1 poller on M3, every 5 ms (a student loop)", ((m3, 5),)),
    )
    b.begin(len(scenarios))
    idle_spins = None
    lines = []
    try:
        for name, pollers in scenarios:
            stats = {}
            tasks = [asyncio.create_task(_spinner(stats)), asyncio.create_task(_ticker(stats))]
            for index, (motor, interval) in enumerate(pollers):
                tasks.append(asyncio.create_task(_poller(motor, interval, stats, f"poll{index}")))
            await asyncio.sleep_ms(_M5_MS)
            for task in tasks:
                task.cancel()
            await asyncio.sleep_ms(100)
            spins = stats.get("spins", 0)
            if idle_spins is None:
                idle_spins = max(1, spins)
            left = 100 * spins / idle_spins
            reads = [stats.get(f"poll{i}", (0, 0, 0, "")) for i in range(len(pollers))]
            read_text = ", ".join(f"{count} reads of {cost} us" + (f" ({errors} errors, last {last})" if errors else "") for count, cost, errors, last in reads) if reads else "-"
            lines.append(f"{name}: loop capacity left {left:.0f} % (spinner {spins} turns), ticker late mean {stats.get('late_mean_us', 0)} us / max "
                         f"{stats.get('late_max_us', 0)} us over {stats.get('ticks', 0)} ticks; {read_text}")
            b.say(lines[-1])
            b.advance()
    finally:
        m3.deinit()  # sends a stop frame through the library, which the wire does not see
        m4.deinit()
        b.w.note_command()
    return "INFO", " | ".join(lines)


# ----------------------------------------------------------------------------------------------------------------------------------
# M6: ports without a motor
# ----------------------------------------------------------------------------------------------------------------------------------


async def m6_empty_ports(b):
    w = b.w
    b.begin(4)
    await b.settle_motors(300)
    notes = []
    for port in (1, 2):
        for opcode, name in ((0x46, "angle"), (0x47, "speed")):
            value, raw, error, _, _ = w.ask(port, opcode)
            text = f"M{port} {name}: {_hex(raw) + ' = ' + str(value) if not error else error}"
            notes.append(text)
            b.say(text)
        b.advance()
    for port in (0, 1):
        value, raw, error, _, _ = w.ask(port, 0x88)
        text = f"version asked with port {port}: {_hex(raw) if not error else error}"
        notes.append(text)
        b.say(text)
    error = w.write(f_stop(1))
    b.say(f"stop frame to the empty port M1: {error or 'accepted'}")
    again, _ = b.angle(_M3)
    b.say(f"M3 still answers: {again} tenths")
    b.advance()
    b.advance()
    return "INFO", "; ".join(notes)


EXPERIMENTS = (
    ("settle sweep: how short can the wait be", m0_settle_sweep),
    ("reply buffer: one for all motors or one per motor", m1_reply_buffer),
    ("a command in the window between request and reply", m2_command_in_gap),
    ("requests that are never read", m3_unread_replies),
    ("polling versus a move in progress", m4_polling_vs_motion),
    ("library capacity: pollers, spinner, ticker", m5_library_capacity),
    ("ports without a motor", m6_empty_ports),
    ("interrupted read and its retry", m7_interrupted_read),
)

_RUN_ORDER = (0, 1, 3, 4, 5, 6, 2, 7)  # the experiments that can kill the reads (2, 7) come last


# ----------------------------------------------------------------------------------------------------------------------------------
# The rig: LEDs, buttons, runner
# ----------------------------------------------------------------------------------------------------------------------------------


class Rig:
    """Runs one experiment at a time and implements the four button actions."""

    def __init__(self, bench):
        self.b = bench
        self.d = display.display
        self.index = 0
        self.running = False
        self.epoch = 0
        self.task = None
        self.results = {}

    def stop_all(self):
        for port in (_M3, _M4):
            error = self.b.w.write(f_stop(port))
            if error:
                print(f"stop of motor {port} failed: {error}")

    def on_go(self):
        if self.running:
            print("busy: press the stop button (D, red) first")
            return
        self.running = True
        self.task = asyncio.create_task(self.run_selected())

    def on_stop(self):
        print("STOP pressed")
        self.stop_all()
        if self.running and self.task is not None:
            self.task.cancel()

    def switch(self, step):
        if self.running:
            print("busy: press the stop button (D, red) first")
            return
        self.index = (self.index + step) % len(EXPERIMENTS)
        self.epoch += 1
        print(f"selected M{self.index}: {EXPERIMENTS[self.index][0]}")
        self.d.render_number(self.index, leds.CYAN)

    async def run_selected(self):
        index = self.index
        title, experiment = EXPERIMENTS[index]
        self.epoch += 1
        epoch = self.epoch
        self.b.exp = index
        print("")
        print(f"=== M{index}: {title} ===")
        self.d.render_number(index, leds.YELLOW)
        self.b.begin(1)
        verdict, summary = "ERROR", ""
        try:
            self.stop_all()
            self.b.w.write(f_limit(100))
            await self.b.prepare()
            verdict, summary = await experiment(self.b)
            try:
                self.b.alive("at the end of the experiment")
            except DeadReads as error:
                verdict, summary = "ERROR", f"{summary} | {error}"
        except asyncio.CancelledError:
            verdict, summary = "STOPPED", "ended with the stop button"
        except BenchError as error:
            verdict, summary = "ERROR", str(error)
        except Exception as error:  # noqa: BLE001
            _print_exception(error)
            verdict, summary = "ERROR", _err(error)
        finally:
            self.stop_all()
            self.running = False
        self.results[index] = verdict
        print(f"RESULT M{index} {verdict}: {summary}")
        print("RESULTS " + " ".join(f"M{i}={self.results.get(i, '-')}" for i in range(len(EXPERIMENTS))))
        print("")
        if verdict != "STOPPED":
            self.index = _RUN_ORDER[(_RUN_ORDER.index(index) + 1) % len(_RUN_ORDER)]
        icon, color = _VERDICT_LOOK[verdict]
        self.d.render_icon(icon, color)
        if self.b.ring is not None:
            self.b.ring.fill(color)
        await asyncio.sleep(2.5)
        if self.epoch == epoch and not self.running:
            self.d.render_number(self.index, leds.CYAN)


async def main():
    Nezha2.I2C.init()
    bus = Nezha2.I2C.bus
    wire = Wire(bus)
    bus.try_lock()
    try:
        print("I2C devices that answer on the Nezha2 bus:", [hex(address) for address in bus.scan()], "(0x10 is the motor controller)")
    finally:
        bus.unlock()
    ring = RainbowRing(port=_RING_PORT) if _USE_RING else None
    d = display.display
    d.set_brightness(_BRIGHTNESS)
    d.clear()
    if ring is not None:
        ring.clear()
    rig = Rig(Bench(wire, ring))
    buttons_ab = OnboardButtons()
    buttons_cd = PlanetXButtonSensor(port=_BUTTON_PORT)
    buttons_ab.button_a.on_pressed(lambda: rig.switch(-1))
    buttons_ab.button_b.on_pressed(lambda: rig.switch(1))
    buttons_cd.button_d.on_pressed(rig.on_stop)  # red
    buttons_cd.button_c.on_pressed(rig.on_go)  # blue
    print("Stage 4d: motor read bench. Motors on M3 and M4. C (blue) go, D (red) stop, B next, A previous. The experiments:")
    for i, (title, _) in enumerate(EXPERIMENTS):
        print(f"  M{i}: {title}")
    print("Run order (the bench selects the next one itself): " + ", ".join(f"M{i}" for i in _RUN_ORDER) + ". The last two can kill the reads (Nezha off and on).")
    rig.switch(0)
    await asyncio.gather(buttons_ab.run(), buttons_cd.run())


if __name__ == "__main__":
    asyncio.run(main())
