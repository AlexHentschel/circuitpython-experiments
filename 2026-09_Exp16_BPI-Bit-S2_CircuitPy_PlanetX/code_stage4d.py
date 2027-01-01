"""On-device bench, Stage 4d: how a motor read behaves on the Nezha V2 controller, as input for an asynchronous read.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the active one (``code_stage4d.py -> /code.py``). Comment any other
``-> /code.py`` line first. Background and decision gates: ``Notes/motor-async-read-plan.md``; every run, result and raw log: ``Notes/hardware/EF05071_bench-log.md``.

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
 10  absolute move, many turns  The count has grown to 2 or 5 turns and 10 degrees: does an absolute move to 0 (``go_zero``) turn back all
                               those turns, or only to the nearest 0 within one turn? Also which way each path byte turns.  open items: 4.3
  2  command in the window      A command is sent 0, 0.5, 1, 2 and 3 ms after a read request, before the reply is fetched (stop, speed
                               limit, start, relative turn; other motor and same motor). What happens to the reply, and does the command
                               still work?                                                                                              plan: U2, G2
  7  interrupted read, retry    The asynchronous read at its worst, with raw frames: request, a stop or start of the same motor in the window,
                               the lost reply fetched or not, a pause of 8, 4 or 2 ms, a second request, 4 ms, fetch. Is the second reply
                               right, are the reads alive? (The first board run died at 2 ms with the reply not fetched.)          plan: U2, U3, G2
  8  after an absolute move     The vendor waits 4 ms after an absolute move (0x5D) before any frame: "otherwise there is a BUG". A second frame
                               8, 4, 2, 1 or 0 ms after it (version, read or command, other motor and same motor): does each command still
                               act, is the reply right, do the reads survive?                                                         open items: 4.1
  9  after the zero command     What the zero command (0x1D) does to the shaft and the count; then a second frame 8, 4, 2, 1 or 0 ms after it
                               (read, stop, move; other motor and same motor). The vendor waits 1 s after it.                    bench log: M9
 11  where the zero command     Run it as the FIRST experiment after a Nezha power cycle (count 0), once per power cycle, several times. Is
     goes ("home")              the zero command's home the pose at power-on or a fixed pose of the motor? Not in the run order: after it the
                               bench stays on 11, so: Nezha off and on, C, again.                                     bench log: H5
 12  zero command, by eye       The same question for a human to watch: a pointer on M3's shaft, four rounds, one per Nezha power cycle (keep
                               the board on USB and do not press Ctrl-D, so the bench remembers the round). Each round: the zero command (does
                               the pointer swing home?), then a turn of 135, -90 or 60 degrees away from home that stays through the power cycle.
 13  zero command details       (a) After 5.2 turns (+1872 and -1872 degrees): does the zero command drop the turns (count 0, shaft turns
                               72 degrees) or keep them (count 18000)? (b) Does path byte 3 force the falling direction when that is the
                               long way? (c) Does a stop halt the drive home? No risk to the reads.                  bench log: M13
 14  pause of about 3 ms        Can the pause after a command shrink from about 4 ms to about 3 ms? The M7 sequence (a stop or start of the
                               motor being read, inside its read) with pauses of 3.5, 3.0 and 2.5 ms, 30, 60 and 30 trials, longest first.
                               Can kill the reads (then Nezha off and on); not in the run order.                     bench log: H8, M14
 15  command during the drive   100 ms into the drive home, a relative move, an absolute move, a start or a second zero command of the same
     home                       motor: does it act at once, after the drive, or not at all? No risk to the reads.      open items: 2.1
 16  stop during a turn         A stop 300 ms into a relative move in degrees, turns and seconds, at 30 and 100 percent: does it halt the
                               shaft? PASS or FAIL. No risk to the reads.                                              open items: 2.2
 17  half-turn edge             The zero command from 176 to 184 degrees away from home, both ways: which side of the jump (minus or plus
                               180 degrees) does a pose exactly half a turn away land on? No risk to the reads.       open items: 2.3
 18  read right after the zero  A read request 8, 4, 2 or 1 ms after the zero command: how much has the shaft turned before the jump is
     command                    seen (the precision of keeping a program's own zero across ``go_home``)? Can kill the reads; run it last.
                                                                                                                   fix plan: 5.7
 19  half turn, read densely  The zero command from 170 to 184 degrees away from home, read every 7 ms for 200 ms, then a second zero
                               command at rest: is the first count after the jump wrong near half a turn, and does the shaft reach home
                               from there? Low risk to the reads (reads as in M18).                                  bench log: M17, M19
 20  move after the drive home  A relative move 0 to 800 ms after the count has come within 3 degrees of 0 (where ``go_home`` stops
                               waiting): from when does it act? No risk to the reads.                                bench log: M20

Reads that die
--------------
The Nezha has a defect (the "zero-read bug", ``Notes/hardware/EF05071_smart-brick-motor.md``): after a command frame for motor p (move, stop, start)
followed by a read request for the same motor p within about 1 ms, every angle and speed read returns 0 until the Nezha is switched off and on. This
bench therefore never sends a read request less than 3 ms after a command frame (``Wire`` waits; ``_COOLDOWN_US``). M7 lowers that to 2 ms on
purpose, M8 and M9 send their second frame without any pause (``guard=False``), and M18 and M19 a read request after the zero command. Experiments
2, 7, 8, 9, 14, 18 and 19 are the ones that can kill the reads. After every trial they check that both motors still read a nonzero angle; if not, the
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
_MIN_COOLDOWN_US = 1000  # M7 lowers the pause to this at the least (hardware note: 100 to 250 us died within 14 rounds, 500 us passed 25)
_ROTATE_DEG = 1187  # the first turn of each motor after the start: 3 turns and 107 degrees, so that it rests at a new position and reads nonzero
_M2_DELAYS_US = (0, 500, 1000, 2000, 3000)  # M2: pause between the end of the read request and the start of the command frame
_M2_TRIALS = 3  # per variant and delay
_M2_FETCH_US = 6000  # M2: the reply is fetched this long after the request (a fetch 4 to 24 ms after the request is correct)
_M7_DELAY_US = 2000  # M7: pause between request and command (the command then ends about 3 ms after the request: after the reply was ready)
_M7_ROWS = ((8000, True), (8000, False), (4000, True), (4000, False), (2000, True))  # M7: (pause after the command, fetch the lost reply first)
_M7_TRIALS = 5  # per case and row
_LONG_PAUSE_US = 5000  # after an absolute move (no frame at all) and after a zero command (no read request): the vendor waits 4 ms
_M8_DELAYS_US = (8000, 4000, 2000, 1000, 0)  # M8 and M9: pause from the end of the first frame to the start of the second, longest first
_M8_TRIALS = 2  # per variant and delay
_M9_TRIALS = 2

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


def f_abs(port, degrees, path=1):
    """Absolute move to ``degrees`` (0 to 359, counted from the motor's own zero) along ``path`` (MakeCode: 1 shortest, 2 clockwise, 3
    counterclockwise; not yet checked on a marked shaft)."""
    return _frame(port, 0, 0x5D, (degrees >> 8) & 0xFF, path, degrees & 0xFF)


def f_zero(port):
    """The zero command (``go_home`` in the library): it drives the shaft the short way to the home stored in the motor (M9, M11 to M13)."""
    return _frame(port, 0, 0x1D, 0, 0xF5, 0)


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
        self.hold_ns = 0  # no frame at all before this time (after an absolute move)

    def write(self, frame, guard=True):
        """Send one frame. A read request waits until ``cooldown_us`` have passed since the last command frame (the zero-read bug); a command frame
        starts that pause. Every frame without a reply (stop, start, move, speed limit) is a command. After an absolute move (0x5D) no frame goes
        out for ``_LONG_PAUSE_US``, and after a zero command (0x1D) no read request, as the library does it. ``guard=False`` sends at once:
        only for the frame under test in M8 and M9."""
        opcode = frame[4]
        is_read = opcode in _READ_OPCODES
        if guard:
            until = max(self.hold_ns, self.quiet_ns) if is_read else self.hold_ns
            left = until - time.monotonic_ns()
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
            now = time.monotonic_ns()
            pause = max(_MIN_COOLDOWN_US, self.cooldown_us)
            if opcode in (0x5D, 0x1D):
                pause = max(pause, _LONG_PAUSE_US)
            self.quiet_ns = max(self.quiet_ns, now + pause * 1000)
            if opcode == 0x5D:
                self.hold_ns = now + _LONG_PAUSE_US * 1000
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
        self.tasks = []  # helper tasks of the running experiment (M5); the stop button cancels them before it sends its stop frames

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
        """Raise ``DeadReads`` when a motor reads angle 0 twice, 20 ms apart. Valid only after ``prepare``: from then on every angle is nonzero.
        The message names every motor that reads 0 and adds both speeds and the version reply, so that dead reads (every value 0, the version
        still answers) can be told from a single motor at count 0."""
        zero = []
        reads = []
        for port in (_M3, _M4):
            first, _ = self.angle(port)
            second = self.angle(port)[0] if first == 0 else first
            reads.append(f"motor {port} angle {first}, {second}, speed {self.speed(port)}")
            if second == 0:
                zero.append(port)
        if zero:
            _, raw, error, _, _ = self.w.ask(0, 0x88)
            raise DeadReads(f"the reads died {where}: motor {' and '.join(str(p) for p in zero)} read angle 0 twice in a row ({'; '.join(reads)}; "
                            f"version reply {_hex(raw) if not error else error}). Switch the Nezha off and on, press Ctrl-D in the serial console, "
                            f"then go on with the experiments that have not run yet")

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
    return "INFO", (f"smallest wait with no failure from there on: at rest {reliable[False]} us, moving {reliable[True]} us (None: not even 100 ms was clean); "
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
# Sequence: request for M3; after ``_M7_DELAY_US`` a command for M3 (stop, or start at 60 percent) as another task would send it; the reply is
# lost (the counter of the read noticed the command); optionally the lost reply is fetched and thrown away; a pause; a second request for M3; 4 ms;
# fetch. The board run of 2026-12-19 (commit 24733d4) died in "stop M3" with the reply NOT fetched and a pause of 2 ms (the cases with a command
# for M4 passed 5 of 5). Two things differ from the many safe command-then-read pairs before: the unfetched request, and the pause. The rows
# separate them, longest pause first; the row "2 ms, reply not fetched" is the known killer and is left out. The real pause of every trial is
# measured (busy waits on this board sometimes run 10 to 20 ms long), and a kill reports the row, the trial and that pause.

_M7_CASES = (
    ("stop M3", lambda d: f_stop(_M3)),
    ("start M3 at 60 %", lambda d: f_start(_M3, 60, d)),
)


async def m7_interrupted_read(b):
    w = b.w
    b.begin(len(_M7_ROWS) * len(_M7_CASES))
    all_right = True
    lines = []
    number = 0
    try:
        for pause_us, fetch_first in _M7_ROWS:
            for name, make_frame in _M7_CASES:
                row = f"{name}, pause {pause_us} us, lost reply {'fetched first' if fetch_first else 'not fetched'}"
                right = zero = other = errors = 0
                pauses = []
                details = []
                for trial in range(1, _M7_TRIALS + 1):
                    direction = 1 + (number & 1)
                    number += 1
                    w.cooldown_us = _COOLDOWN_US  # the set-up reads use the safe pause; only the retry below uses the pause under test
                    await _window_start(b, False, direction)
                    before, _ = b.angle(_M3)
                    w.cooldown_us = pause_us
                    # ---- the sequence under test: no await ----
                    request_error = w.write(f_read(_M3, 0x46))
                    _wait_us(_M7_DELAY_US)
                    gap_error = w.write(make_frame(direction))  # this command ends the window
                    t_command = time.monotonic_ns()
                    if fetch_first:
                        w.fetch(4)  # the lost reply, thrown away
                    left = w.quiet_ns - time.monotonic_ns()
                    if left > 0:
                        _wait_us(left // 1000 + 1)
                    real_pause = (time.monotonic_ns() - t_command) // 1000
                    value, raw, read_error, _, _ = w.ask(_M3, 0x46, 4000)
                    # --------------------------------------------
                    w.cooldown_us = _COOLDOWN_US
                    pauses.append(real_pause)
                    after, _ = b.angle(_M3)
                    b.alive(f"in '{row}', trial {trial} (real pause {real_pause} us; second reply {value})")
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
                lines.append(
                    f"{row}: second reply right {right}/{_M7_TRIALS}, zero {zero}, other {other}, error {errors}; real pause min {min(pauses)} us, "
                    f"median {_median(pauses)} us, max {max(pauses)} us" + (f" {details[:2]}" if details else "")
                )
                b.say(lines[-1])
                all_right = all_right and right == _M7_TRIALS
                b.advance()
    finally:
        w.cooldown_us = _COOLDOWN_US
    if not all_right:
        return "FAIL", "the second read after an interrupted one was not always right (see the lines)"
    return "PASS", f"the second reply was right and the reads stayed alive in every row ({len(lines) * _M7_TRIALS} interrupted reads)"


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
                await motor.angle()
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
    # The pollers read through the library, which does not know the pause after a command that ``Wire`` keeps. So the stop button cancels them
    # before it sends its stop frames (``Rig.on_stop`` cancels ``b.tasks``), and the ``finally`` below cancels them before ``deinit`` stops the motors.
    tasks = b.tasks
    try:
        for name, pollers in scenarios:
            stats = {}
            tasks.append(asyncio.create_task(_spinner(stats)))
            tasks.append(asyncio.create_task(_ticker(stats)))
            for index, (motor, interval) in enumerate(pollers):
                tasks.append(asyncio.create_task(_poller(motor, interval, stats, f"poll{index}")))
            await asyncio.sleep_ms(_M5_MS)
            for task in tasks:
                task.cancel()
            tasks.clear()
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
        for task in tasks:
            task.cancel()
        tasks.clear()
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


# ----------------------------------------------------------------------------------------------------------------------------------
# M8: a second frame right after an absolute move (0x5D)
# ----------------------------------------------------------------------------------------------------------------------------------
# The vendor's MakeCode code busy-waits 4 ms after every absolute move, with the comment "the wait cannot be deleted, and no other task may be
# inserted, otherwise there is a BUG". No earlier run sent 0x5D. Each trial: M3 rests; an absolute move of M3 by 120 degrees (the shortest way,
# alternating direction); after ``delay`` (from the end of that frame to the start of the next) a second frame: a read or a command, for the
# other motor or for M3. Then the bench watches what happened: did M3 take the move (and the short way), did the second command act, was the
# reply right, and do the reads still work. The delays run longest first, and within a delay the frames for M3 come last; the angle read of M3
# right behind its own move (the pattern that kills the reads after the other commands) is the last of all.


def _circular_gap(a, b):
    """Distance of two motor angles in tenths of a degree, the short way around one turn."""
    gap = (a - b) % 3600
    return min(gap, 3600 - gap)


# name, second frame ("read", port, opcode) or ("cmd", frame maker), what M3 should do, what M4 should do
_M8_VARIANTS = (
    ("version read", ("read", 0, 0x88), "target", "still"),
    ("angle read of M4 (other motor)", ("read", _M4, 0x46), "target", "still"),
    ("stop M4 (other motor, at rest)", ("cmd", lambda c: f_stop(_M4)), "target", "still"),
    ("start M4 at 30 % (other motor)", ("cmd", lambda c: f_start(_M4, 30, c["dir"])), "target", "runs"),
    ("absolute move of M4 by 90 degrees (other motor)", ("cmd", lambda c: f_abs(_M4, c["t4"])), "target", "at_t4"),
    ("absolute move of M3 to a second target (same motor)", ("cmd", lambda c: f_abs(_M3, c["t3b"])), "second", "still"),
    ("stop M3 (same motor)", ("cmd", lambda c: f_stop(_M3)), "short", "still"),
    ("angle read of M3 (same motor)", ("read", _M3, 0x46), "target", "still"),
)


def _send_second(w, second, ctx):
    """Send the frame under test at once (no pause of the wire). For a read, also fetch the reply 4 ms later. Returns ``(reply, error)``."""
    if second[0] == "read":
        error = w.write(f_read(second[1], second[2]), guard=False)
        _wait_us(4000)
        value, raw, fetch_error = w.fetch(3 if second[2] == 0x88 else 4)
        return value, error or fetch_error
    return None, w.write(second[1](ctx), guard=False)


async def m8_after_absolute_move(b):
    w = b.w
    b.begin(len(_M8_DELAYS_US) * len(_M8_VARIANTS))
    version, raw, error, _, _ = w.ask(0, 0x88)
    if error:
        raise BenchError(f"version read failed: {error}")
    problems = []
    number = 0
    for delay in _M8_DELAYS_US:
        for name, second, m3_should, m4_should in _M8_VARIANTS:
            notes = []
            for _ in range(_M8_TRIALS):
                number += 1
                sign = 1 if number & 1 else -1
                await b.settle_motors(300)
                w.write(f_limit(30))
                a3, _ = b.angle(_M3)
                a4, _ = b.angle(_M4)
                t3 = ((a3 % 3600) // 10 + sign * 120) % 360
                ctx = {"dir": 1 + (number & 1), "t4": ((a4 % 3600) // 10 + sign * 90) % 360, "t3b": ((a3 % 3600) // 10 - sign * 60) % 360}
                # ---- the sequence under test: no await ----
                first_error = w.write(f_abs(_M3, t3))
                _wait_us(delay)
                reply, second_error = _send_second(w, second, ctx)
                # --------------------------------------------
                await asyncio.sleep_ms(250)
                mid3, _ = b.angle(_M3)
                await asyncio.sleep_ms(1250)
                end3, _ = b.angle(_M3)
                end4, _ = b.angle(_M4)
                w.write(f_stop(_M4))
                findings = []
                if first_error or second_error:
                    findings.append(f"I2C error: {first_error or second_error}")
                if second[0] == "read":
                    expected = version if second[2] == 0x88 else a4 if second[1] == _M4 else a3
                    tolerance = 0 if second[2] == 0x88 else 15 if second[1] == _M4 else 60
                    if reply is None or abs(reply - expected) > tolerance:
                        findings.append(f"reply {reply}, expected {expected}")
                if m3_should == "target":
                    if _circular_gap(end3, t3 * 10) > 30:
                        findings.append(f"M3 did not arrive: end {end3 % 3600}, target {t3 * 10}")
                    elif (mid3 - a3) * sign < 0:
                        findings.append("M3 went the long way round")
                elif m3_should == "second":
                    if _circular_gap(end3, ctx["t3b"] * 10) > 30:
                        findings.append(f"M3 not at the second target: end {end3 % 3600}, second target {ctx['t3b'] * 10}, first {t3 * 10}")
                elif _circular_gap(end3, t3 * 10) <= 100 or abs(end3 - a3) >= 1100:  # "short": the stop should have cut the move
                    findings.append(f"M3 did not stop short: moved {end3 - a3} tenths")
                if m4_should == "still" and abs(end4 - a4) > 30:
                    findings.append(f"M4 moved {end4 - a4} tenths")
                elif m4_should == "runs" and abs(end4 - a4) < 1000:
                    findings.append(f"M4 did not run: moved {end4 - a4} tenths")
                elif m4_should == "at_t4" and _circular_gap(end4, ctx["t4"] * 10) > 30:
                    findings.append(f"M4 not at its target: end {end4 % 3600}, target {ctx['t4'] * 10}")
                b.alive(f"after '{name}', {delay} us after the absolute move")
                notes.append("ok" if not findings else "; ".join(findings))
            line = f"{delay:5d} us, {name}: " + " | ".join(notes)
            b.say(line)
            if any(note != "ok" for note in notes):
                problems.append(line)
            b.advance()
    w.write(f_limit(100))
    if problems:
        b.say("trials with a finding: " + str(len(problems)))
        return "CHECK", f"{len(problems)} cells with a finding (see the lines); the first: {problems[0]}"
    return "PASS", f"every second frame acted and every reply was right at {', '.join(str(d) for d in _M8_DELAYS_US)} us after an absolute move"


# ----------------------------------------------------------------------------------------------------------------------------------
# M9: the zero command (0x1D), and a second frame right after it
# ----------------------------------------------------------------------------------------------------------------------------------
# Part 1 finds out what 0x1D does: M3 is turned to a new pose, gets the zero command, and its angle and speed are sampled for 2.5 s. Possible
# outcomes: the count becomes 0 at once and the shaft stays (a pure reset of the count); the shaft drives back to the pose it had at power-on
# and the count reaches 0 there (what MakeCode users report; the vendor waits 1 s after it); nothing. Part 2 sends a second frame 8, 4, 2, 1 or 0
# ms after the zero command. A zero angle of M3 is expected after the command, so the liveness check of M3 turns it instead of reading it.

_M9_SAMPLES_MS = (10, 50, 200, 500, 1000, 1500, 2500)
_M9_VARIANTS = (
    ("angle read of M4 (other motor)", ("read", _M4, 0x46)),
    ("relative 45 degree move of M4 (other motor)", ("cmd", lambda c: f_turn(_M4, 45, c["dir"]))),
    ("stop M3 (same motor)", ("cmd", lambda c: f_stop(_M3))),
    ("angle read of M3 (same motor)", ("read", _M3, 0x46)),
)


async def _m3_still_turns(b, where, number):
    """Liveness of M3 that does not trust a zero angle: turn it 30 to 50 degrees and check that the reads report the turn."""
    degrees = 30 + 5 * (number % 5)
    gained = await b.rotate(_M3, degrees, 1 + (number & 1))
    if gained < degrees * 10 - 100:
        raise DeadReads(f"the reads died {where}: M3 turned {degrees} degrees but the reads saw {gained} tenths. Switch the Nezha off and on, "
                        f"press Ctrl-D in the serial console, then go on with the experiments that have not run yet")


async def m9_after_zero_command(b):
    w = b.w
    b.begin(2 + len(_M8_DELAYS_US) * len(_M9_VARIANTS))
    kinds = []
    for run in range(2):
        await b.settle_motors(300)
        await b.rotate(_M3, 150 + 70 * run, 1 + run)
        before, _ = b.angle(_M3)
        w.write(f_zero(_M3))
        t0 = time.monotonic_ns()
        samples = []
        for at_ms in _M9_SAMPLES_MS:
            left = at_ms - (time.monotonic_ns() - t0) // 1000000
            if left > 0:
                await asyncio.sleep_ms(left)
            t = (time.monotonic_ns() - t0) // 1000000
            angle, _ = b.angle(_M3)
            speed = b.speed(_M3)
            samples.append((t, angle, speed))
        moving = any(speed > 0 for _, _, speed in samples)
        final = samples[-1][1]
        kind = ("shaft moved after the zero command" if moving else "shaft stayed") + (", count 0 at the end" if final == 0 else f", count {final} at the end")
        kinds.append(kind)
        b.say(f"zero command, run {run + 1}: angle before {before} tenths; samples (ms, angle, speed): {samples}; {kind}")
        b.advance()
    problems = []
    number = 0
    for delay in _M8_DELAYS_US:
        for name, second in _M9_VARIANTS:
            notes = []
            found = False
            for _ in range(_M9_TRIALS):
                number += 1
                await b.settle_motors(300)
                w.write(f_limit(30))
                await b.rotate(_M3, 40 + 10 * (number % 4), 1 + (number & 1))
                a4, _ = b.angle(_M4)
                ctx = {"dir": 1 + (number & 1)}
                # ---- the sequence under test: no await ----
                first_error = w.write(f_zero(_M3))
                _wait_us(delay)
                reply, second_error = _send_second(w, second, ctx)
                # --------------------------------------------
                await asyncio.sleep_ms(1500)
                end3, _ = b.angle(_M3)
                end4, _ = b.angle(_M4)
                findings = []
                if first_error or second_error:
                    findings.append(f"I2C error: {first_error or second_error}")
                if second[0] == "read" and second[1] == _M4 and (reply is None or abs(reply - a4) > 15):
                    findings.append(f"M4 reply {reply}, expected {a4}")
                if second[0] == "cmd" and second[1](ctx)[2] == _M4 and abs(abs(end4 - a4) - 450) > 50:
                    findings.append(f"M4 turned {end4 - a4} tenths for a 45 degree move")
                found = found or bool(findings)
                info = [f"M3 count after 1.5 s: {end3}"]
                if second[0] == "read" and second[1] == _M3:
                    info.append(f"M3 reply {reply}")  # information only: 0 is expected right after the zero command
                await _m3_still_turns(b, f"after '{name}', {delay} us after the zero command", number)
                b.alive(f"after '{name}', {delay} us after the zero command")
                notes.append("; ".join(findings + info))
            line = f"{delay:5d} us, {name}: " + " | ".join(notes)
            b.say(line)
            if found:
                problems.append(line)
            b.advance()
    w.write(f_limit(100))
    summary = f"what the zero command does: {' / '.join(kinds)}"
    if problems:
        return "CHECK", f"{summary}; {len(problems)} cells with a finding (see the lines)"
    return "INFO", f"{summary}; every second frame acted and the reads stayed alive at {', '.join(str(d) for d in _M8_DELAYS_US)} us"


# ----------------------------------------------------------------------------------------------------------------------------------
# M10: an absolute move when the count has grown over several turns
# ----------------------------------------------------------------------------------------------------------------------------------
# The absolute move carries an angle of 0 to 359 and a path (MakeCode: 1 shortest, 2 clockwise, 3 counterclockwise), while the motor's count
# keeps every turn (11872 tenths after 1187 degrees). Two readings are possible, and nothing so far says which one the firmware follows:
#   nearest: the shaft goes to the next pose that reads the angle within one turn (from 1810 degrees, a move to 0 the short way turns 10 degrees);
#   unwind:  the shaft goes to that angle of the whole count (from 1810 degrees it turns back 1810 degrees, 5 turns and 10 degrees).
# The library's ``go_to`` waits until the angle within one turn is close to the target, so with "unwind" it would report arrival at the first
# pass while the shaft keeps turning. Each case first moves M3 (relative moves, which are safe) to a count of 2 or 5 turns and 10 degrees, then
# sends one absolute move to 0 and follows the count every 100 ms until the shaft has rested for 1 s (at most 20 s). The speed limit is 60 %.
# No frame comes closer to another than the wire allows, so this experiment is not expected to harm the reads.

_M10_CASES = (  # name, the count to start from (tenths), the path byte
    ("2 turns, to 0 the shortest way", 7200, 1),
    ("5 turns and 10 degrees, to 0 the shortest way", 18100, 1),
    ("5 turns and 10 degrees, to 0 with path byte 2 (MakeCode: clockwise)", 18100, 2),
    ("5 turns and 10 degrees, to 0 with path byte 3 (MakeCode: counterclockwise)", 18100, 3),
    ("minus 5 turns and 10 degrees, to 0 the shortest way", -18100, 1),
)


async def _m10_move_to_count(b, count):
    """Turn M3 by relative moves until its count is within 5 degrees of ``count`` (a move is accurate to about 3). Returns the count reached."""
    w = b.w
    now, _ = b.angle(_M3)
    for _ in range(4):
        delta = count - now
        if abs(delta) <= 50:
            return now
        w.write(f_limit(60))
        w.write(f_turn(_M3, abs(delta) // 10, 1 if delta > 0 else 2))  # direction byte 1 makes the count rise (measured on two motors)
        await _m10_follow(b, min(90000, abs(delta) // 3 + 5000))  # at 60 percent the shaft turns about 500 degrees per second (5 tenths per ms)
        now, _ = b.angle(_M3)
    if abs(count - now) <= 50:
        return now
    raise BenchError(f"could not bring M3 to the count {count}: it reads {now}")


async def _m10_follow(b, limit_ms):
    """Read the count of M3 every 100 ms until it has not changed by more than 1 degree for 1 s, or ``limit_ms`` passed.
    Returns ``(first, last, largest, smallest, ms)``: the counts seen and how long the shaft moved."""
    first, _ = b.angle(_M3)
    last = largest = smallest = first
    quiet_since = 0
    moving_until = 0
    t = 0
    while t < limit_ms:
        await asyncio.sleep_ms(100)
        t += 100
        now, _ = b.angle(_M3)
        largest = max(largest, now)
        smallest = min(smallest, now)
        if abs(now - last) > 10:
            quiet_since = t
            moving_until = t
        last = now
        if t - quiet_since >= 1000:
            break
    return first, last, largest, smallest, moving_until


async def m10_absolute_after_many_turns(b):
    w = b.w
    b.begin(len(_M10_CASES))
    lines = []
    kinds = []
    for name, start, path in _M10_CASES:
        await b.settle_motors(300)
        c0 = await _m10_move_to_count(b, start)
        w.write(f_limit(60))
        w.write(f_abs(_M3, 0, path))
        first, end, largest, smallest, ms = await _m10_follow(b, 20000)
        travel = end - c0
        if abs(end) <= 30:
            kind = "unwind (count back to 0)" if abs(c0) > 1800 else "count back to 0"
        elif end % 3600 <= 30 or end % 3600 >= 3570:
            kind = "nearest (0 within one turn)"
        else:
            kind = "neither: did not reach 0"
        if abs(c0) <= 1800 and abs(end) <= 30:
            kind = "count back to 0 (start was within half a turn: no difference)"
        kinds.append(f"{name}: {kind}")
        lines.append(f"{name}: start count {c0}, end {end} (travel {travel} tenths, range seen {smallest} to {largest}, moved for about {ms} ms): {kind}")
        b.say(lines[-1])
        b.w.write(f_stop(_M3))
        b.advance()
    w.write(f_limit(100))
    # Leave M3 at a nonzero count for the experiments that follow (they read 0 as dead reads).
    now, _ = b.angle(_M3)
    if abs(now) < 300:
        await b.rotate(_M3, 120, 1)
    return "INFO", " | ".join(kinds)


# ----------------------------------------------------------------------------------------------------------------------------------
# M11: where the zero command (0x1D) drives the shaft: the pose at power-on, or a fixed home of the motor
# ----------------------------------------------------------------------------------------------------------------------------------
# Needs a fresh Nezha life: right after a power cycle the count is 0 at the power-on pose. Per motor (M3, then M4):
#   step 1: the zero command at count 0. If home is the power-on pose, nothing moves. If home is a fixed pose, the shaft drives there; seen so far
#           (bench log, M9): the count jumps to the distance from home in [0, 360) degrees and falls to 0.
#   step 2: a relative turn of 100 degrees in direction 2 (the count falls), then the zero command: checks the [0, 360) rule (expect a jump to
#           about 2600 tenths and a drive DOWN by 260 degrees, not back up by 100).
#   step 3: a turn by Y degrees (60 to 300, from the clock, printed), and the shaft is left there. With a fixed home, the next life's step 1 must
#           then jump to about Y * 10 tenths (the pose at the next power-on is home + Y). With the power-on pose as home, step 1 never moves.
# The experiment does not turn the motors first (no ``prepare``) and is not in the run order; repeat it after each Nezha power cycle.

_M11_STEP2_DEG = 100


async def _m11_zero_and_follow(b, port):
    """Send the zero command to ``port`` and sample angle and speed as M9 does. Returns ``(samples, moved, final)``."""
    w = b.w
    w.write(f_zero(port))
    t0 = time.monotonic_ns()
    samples = []
    for at_ms in _M9_SAMPLES_MS:
        left = at_ms - (time.monotonic_ns() - t0) // 1000000
        if left > 0:
            await asyncio.sleep_ms(left)
        t = (time.monotonic_ns() - t0) // 1000000
        angle, _ = b.angle(port)
        speed = b.speed(port)
        samples.append((t, angle, speed))
    moved = any(speed > 0 for _, _, speed in samples) or any(angle != 0 for _, angle, _ in samples)
    return samples, moved, samples[-1][1]


async def m11_zero_home(b):
    w = b.w
    b.begin(6)
    results = []
    for port in (_M3, _M4):
        await b.settle_motors(300)
        c0, _ = b.angle(port)
        fresh = c0 == 0
        if not fresh:
            b.say(f"motor {port}: count {c0} before step 1, not 0: the Nezha was not power-cycled since the last move, so step 1 says nothing")
        samples, moved, final = await _m11_zero_and_follow(b, port)
        b.say(f"motor {port}, step 1 (zero command at count {c0}): samples (ms, angle, speed): {samples}; "
              + ("the shaft moved" if moved else "the shaft stayed") + f", count {final} at the end")
        b.advance()
        await b.rotate(port, _M11_STEP2_DEG, 2)
        before, _ = b.angle(port)
        samples2, moved2, final2 = await _m11_zero_and_follow(b, port)
        b.say(f"motor {port}, step 2 (turned {_M11_STEP2_DEG} degrees in direction 2, count {before}, then the zero command): samples: {samples2}; "
              f"count {final2} at the end")
        b.advance()
        y_deg = 60 + (time.monotonic_ns() // 1000000 + 97 * port) % 241
        await b.rotate(port, y_deg, 1)
        left, _ = b.angle(port)
        b.say(f"motor {port}, step 3: turned Y = {y_deg} degrees in direction 1 and left there (count {left}). A fixed home predicts that step 1 "
              f"of the next life jumps to about {left % 3600} tenths; the power-on pose as home predicts no motion")
        b.advance()
        first = samples[0][1]
        results.append(f"M{port}: step 1 {'(count was ' + str(c0) + ', invalid) ' if not fresh else ''}"
                       f"{'moved, first count ' + str(first) if moved else 'stayed'}; left at {left} tenths")
    return "INFO", "; ".join(results) + ". Nezha off and on, then C again (the bench stays on 11)"


# ----------------------------------------------------------------------------------------------------------------------------------
# M12: the zero command's home, for a human to watch
# ----------------------------------------------------------------------------------------------------------------------------------
# A pointer (a LEGO beam or a paper flag) on M3's shaft. Four rounds, each the first experiment after a Nezha power cycle; the BPI-Bit-S2 stays on
# USB and nobody presses Ctrl-D, so ``_m12_state`` remembers the round and the offset left behind. Round k: (1) the zero command at count 0: the
# prediction of a fixed home is a swing of the offset left by round k-1 (in round 1 unknown); of "home is the power-on pose": no motion. (2) The
# pointer now shows HOME; the operator marks it. (3) A relative turn to HOME + _M12_OFFSETS[k], left there through the power cycle. Round 4 only
# zeroes. Every movement and every pose difference is at least 45 degrees, so the eye can tell them apart.

_M12_OFFSETS = (135, -90, 60)  # degrees from home after rounds 1, 2, 3 (count rising is positive)
_m12_state = {"round": 0, "offset": None}


async def m12_zero_by_eye(b):
    w = b.w
    st = _m12_state
    k = st["round"] + 1
    b.begin(3)
    c0, _ = b.angle(_M3)  # raises when the Nezha is off; the round then does not count
    st["round"] = k
    if k == 1:
        b.say("round 1. Put a pointer on M3's shaft if there is none. Watch it now: the zero command comes in 3 s")
    else:
        b.say(f"round {k}. The pointer should be about {abs(st['offset'])} degrees from your HOME mark. Watch it: the zero command comes in 3 s")
    if c0 != 0:
        b.say(f"note: the count is {c0}, not 0, so the Nezha was not power-cycled since the last move; this round's first step says less")
    await asyncio.sleep_ms(3000)
    samples, moved, final = await _m11_zero_and_follow(b, _M3)
    first = samples[0][1]
    if k == 1:
        prediction = "round 1 has no prediction"
    else:
        prediction = (f"fixed home predicts a swing of about {abs(st['offset'])} degrees back to your HOME mark; "
                      "the power-on pose as home predicts no motion")
    b.say(f"zero command at count {c0}: samples (ms, angle, speed): {samples}; " + ("the shaft moved" if moved else "the shaft stayed")
          + f" ({prediction}). Did the pointer swing, and does it now point at your HOME mark?")
    b.advance()
    b.say("the pointer now shows HOME" + (": mark it (a pencil line, a piece of tape)" if k == 1 else ": is it on your mark?"))
    await asyncio.sleep_ms(4000)
    b.advance()
    if k > len(_M12_OFFSETS):
        st["round"] = 0
        st["offset"] = None
        b.advance()
        return "INFO", f"round {k} (last): zero command at count {c0}, first count {first}, " + ("moved" if moved else "stayed") + ". M12 done; it starts at round 1 again"
    offset = _M12_OFFSETS[k - 1]
    await b.rotate(_M3, abs(offset), 1 if offset > 0 else 2)
    left, _ = b.angle(_M3)
    st["offset"] = offset
    b.say(f"turned to HOME {offset:+d} degrees (count {left}). Leave it there. Now: Nezha off and on (board stays on USB, no Ctrl-D), "
          f"then C for round {k + 1}")
    b.advance()
    return "INFO", f"round {k}: zero command at count {c0}, first count {first}, " + ("moved" if moved else "stayed") + f"; left at HOME {offset:+d} degrees"


# ----------------------------------------------------------------------------------------------------------------------------------
# M13: three details of the zero command and the absolute move
# ----------------------------------------------------------------------------------------------------------------------------------
# (a) From home, M3 turns +1872 degrees (5 turns and 72 degrees), then the zero command: the short way home is 72 degrees back. Does the count end
#     at 0 (the turns are dropped) or at 18000 (only the angle within the turn is reset)? The same from -1872 degrees.
# (b) Path byte 3 (MakeCode: counterclockwise) where falling is the long way: from count 900 to the angle 180 (falling: 270 degrees down to -1800;
#     shortest: 90 degrees up to 1800), and from count 300 to the angle 90 (falling: 300 degrees down to -2700; shortest: 60 up to 900).
# (c) From +150 degrees the zero command, a stop 100 ms later, then the count every 100 ms for 1 s: does the shaft stop on its way or go on home?
# Every frame keeps the bench's guards, so no step can kill the reads. M3 ends away from 0 (the end check reads 0 as dead reads).


async def _m13_home(b):
    """Zero command and follow until the shaft rests; returns the count at the end."""
    b.w.write(f_zero(_M3))
    _, end, _, _, _ = await _m10_follow(b, 5000)
    return end


async def m13_zero_details(b):
    w = b.w
    b.begin(5)
    lines = []
    await b.settle_motors(300)
    await _m13_home(b)
    for sign in (1, -1):
        start = await _m10_move_to_count(b, sign * 18720)
        samples, _, _ = await _m11_zero_and_follow(b, _M3)
        _, end, _, _, _ = await _m10_follow(b, 3000)
        kind = "turns dropped (count 0)" if abs(end) <= 30 else f"turns kept (count {end})" if abs(abs(end) - 18000) <= 30 else f"neither (count {end})"
        lines.append(f"(a) from {start} tenths: zero command, first samples {samples[:3]}, end count {end}: {kind}")
        b.say(lines[-1])
        b.advance()
        await _m13_home(b)
    for start_count, target in ((900, 180), (300, 90)):
        start = await _m10_move_to_count(b, start_count)
        w.write(f_limit(60))
        w.write(f_abs(_M3, target, 3))
        first, end, largest, smallest, ms = await _m10_follow(b, 8000)
        falling = end < start
        lines.append(f"(b) path byte 3 from {start} to the angle {target}: end {end} (range {smallest} to {largest}): "
                     + ("went DOWN the long way: 3 forces the falling direction" if falling else "went UP the short way: 3 does not force a direction"))
        b.say(lines[-1])
        b.advance()
        await _m13_home(b)
    start = await _m10_move_to_count(b, 1500)
    w.write(f_zero(_M3))
    await asyncio.sleep_ms(100)
    w.write(f_stop(_M3))
    counts = []
    for _ in range(10):
        await asyncio.sleep_ms(100)
        counts.append(b.angle(_M3)[0])
    lines.append(f"(c) zero command from {start}, stop after 100 ms, then the count every 100 ms: {counts}: "
                 + ("the stop halted the drive home" if abs(counts[-1]) > 100 and abs(counts[-1] - counts[0]) <= 20 else
                    "the shaft went on home" if abs(counts[-1]) <= 30 else "unclear"))
    b.say(lines[-1])
    b.advance()
    w.write(f_limit(100))
    await b.rotate(_M3, 120, 1)  # end away from 0
    return "INFO", " | ".join(lines)


# ----------------------------------------------------------------------------------------------------------------------------------
# M14: can the pause after a command shrink to about 3 ms (bench log H8)
# ----------------------------------------------------------------------------------------------------------------------------------
# Per trial, the sequence that killed in M7: motor p turns at 30 percent; request for p; 2 ms; a stop of p or a start of p at 60 percent (they
# alternate); the pause under test, a busy wait measured from the end of the command; request for p; 4 ms; fetch. The reply must lie between the
# reference reads before and after, and both motors must still read nonzero. Rows longest first; the first kill ends the experiment.
# Blocks of _M14_BLOCK trials on one motor, then the same on the other, so a state that builds up over trials on one motor is not hidden by
# switching motors every trial. After each block both motors turn a pseudo-random 90 to 270 degrees in a random direction, to spread the wear;
# the seed is printed, and setting _M14_SEED to it repeats the run. A trial counts for its row only when its measured pause is within
# _M14_TOLERANCE_US of the target; a longer one (the busy waits on this board sometimes run long) is counted apart.

_M14_ROWS = ((3500, 30), (3000, 60), (2500, 30))  # (pause after the command in us, trials)
_M14_BLOCK = 6
_M14_TOLERANCE_US = 200
_M14_SEED = None  # None: from the clock


def _m14_random(state):
    """Next value of a small linear congruential generator (all numbers stay below 2**17, so no long integers)."""
    return (state * 75 + 74) % 65537


async def m14_pause_3ms(b):
    w = b.w
    b.begin(sum(trials for _, trials in _M14_ROWS) // _M14_BLOCK)
    seed = _M14_SEED if _M14_SEED is not None else (time.monotonic_ns() // 1000) % 65537
    state = seed
    b.say(f"seed {seed}")
    lines = []
    number = 0
    try:
        for pause_us, trials in _M14_ROWS:
            right = zero = other = errors = too_long = 0
            pauses = []
            for trial in range(1, trials + 1):
                port = _M3 if ((trial - 1) // _M14_BLOCK) % 2 == 0 else _M4
                stop_it = number % 2 == 0
                direction = 1 + (number // 2) % 2
                number += 1
                w.cooldown_us = _COOLDOWN_US
                await b.settle_motors(250)
                w.write(f_limit(30))
                w.write(f_start(port, 30, direction))
                await asyncio.sleep_ms(600)
                before, _ = b.angle(port)
                w.cooldown_us = _MIN_COOLDOWN_US  # the guard must not stretch the pause under test; the busy wait below sets it
                # ---- the sequence under test: no await ----
                request_error = w.write(f_read(port, 0x46))
                _wait_us(_M7_DELAY_US)
                gap_error = w.write(f_stop(port) if stop_it else f_start(port, 60, direction))
                t_command = time.monotonic_ns()
                _wait_us(pause_us)
                real_pause = (time.monotonic_ns() - t_command) // 1000
                value, raw, read_error, _, _ = w.ask(port, 0x46, 4000)
                # --------------------------------------------
                w.cooldown_us = _COOLDOWN_US
                after, _ = b.angle(port)
                b.alive(f"in row {pause_us} us, trial {trial}, motor {port}, {'stop' if stop_it else 'start'} (real pause {real_pause} us; second reply {value})")
                if abs(real_pause - pause_us) > _M14_TOLERANCE_US:
                    too_long += 1
                else:
                    pauses.append(real_pause)
                    if request_error or gap_error or read_error:
                        errors += 1
                    elif _in_bracket(value, before, after):
                        right += 1
                    elif value == 0:
                        zero += 1
                    else:
                        other += 1
                if trial % _M14_BLOCK == 0:
                    await b.settle_motors(200)
                    for wear_port in (_M3, _M4):
                        state = _m14_random(state)
                        degrees = 90 + state % 181
                        state = _m14_random(state)
                        await b.rotate(wear_port, degrees, 1 + state % 2)
                    b.advance()
            counted = len(pauses)
            span = f"real pause min {min(pauses)} us, median {_median(pauses)} us, max {max(pauses)} us" if pauses else "no trial in tolerance"
            lines.append(f"{pause_us} us: counted {counted} of {trials} (too long {too_long}): right {right}, zero {zero}, other {other}, "
                         f"error {errors}; {span}")
            b.say(lines[-1])
    finally:
        w.cooldown_us = _COOLDOWN_US
        w.write(f_limit(100))
    return "INFO", f"seed {seed}; reads alive in every row; " + " | ".join(lines)


# ----------------------------------------------------------------------------------------------------------------------------------
# M15 to M20: the board tests that must pass before the library counts as ready (archived in ``Notes/archive/motor-zero-read-open-items.md``, section 2), and how
# precisely a program can keep its own zero across the zero command (``Notes/motor-zero-read-fix-plan.md``, section 5.7)
# ----------------------------------------------------------------------------------------------------------------------------------
# Shared rules. A trial that needs a count measured from home starts with a zero command (``_home``). The motor under test alternates between M3
# and M4, so both motors share the load and the wear. Every trial ends with the motor turned about 90 degrees away from home (``_trial_end``), so
# both motors read nonzero and ``alive`` can tell dead reads from a count of 0. M15, M16 and M17 keep every guard of ``Wire`` and cannot kill
# the reads. M18 sends a read request 0 to 8 ms after the zero command, without the guard (the board kept the reads alive in 10 of 10 such reads,
# M9); it checks the reads after every trial and ends at the first kill. 0 ms is left out: the library never reads that early. M19 reads 2 ms
# after the zero command as M18 does; M20 keeps every guard.

_DEGREES_MODE = 2  # byte [6] of the relative move 0x70 (``planetx.motor``: DEGREES, TURNS, SECONDS)
_TURNS_MODE = 1
_SECONDS_MODE = 3


def f_move(port, amount, direction, mode):
    """Relative move 0x70 of ``amount`` degrees, turns or seconds (``mode``) at the current speed limit; direction byte 1 makes the count rise."""
    return _frame(port, direction, 0x70, (amount >> 8) & 0xFF, mode, amount & 0xFF)


def _wrap_half(tenths):
    """The signed short distance to the nearest whole turn, in -1800 to 1799 tenths (the motor's own split lies near +1760 instead, M17)."""
    return (tenths + 1800) % 3600 - 1800


def _port_for(trial):
    return _M3 if trial % 2 == 0 else _M4


async def _follow(b, port, limit_ms=5000):
    """Read the count of ``port`` every 100 ms until it has changed by at most 1 degree for 0.6 s, or ``limit_ms`` passed. Returns the last count."""
    last, _ = b.angle(port)
    quiet = 0
    waited = 0
    while waited < limit_ms and quiet < 600:
        await asyncio.sleep_ms(100)
        waited += 100
        now, _ = b.angle(port)
        quiet = quiet + 100 if abs(now - last) <= 10 else 0
        last = now
    return last


async def _samples(b, port, every_ms, total_ms):
    """The count of ``port`` every ``every_ms`` for ``total_ms``: a list of ``(ms, count)``; a reference read itself takes about 25 ms."""
    out = []
    t0 = time.monotonic_ns()
    for k in range(1, total_ms // every_ms + 1):
        left = k * every_ms - (time.monotonic_ns() - t0) // 1000000
        if left > 0:
            await asyncio.sleep_ms(left)
        out.append(((time.monotonic_ns() - t0) // 1000000, b.angle(port)[0]))
    return out


async def _home(b, port):
    """The zero command, then wait until the shaft rests at home. Returns the count there (0 at home)."""
    b.w.write(f_zero(port))
    return await _follow(b, port)


async def _away(b, port, tenths, speed=30):
    """One relative move of ``tenths`` (rounded to whole degrees; the sign is the direction: positive makes the count rise), then wait until the
    shaft rests. Returns the count reached."""
    w = b.w
    w.write(f_limit(speed))
    degrees = (abs(tenths) + 5) // 10
    if degrees:
        w.write(f_turn(port, degrees, 1 if tenths > 0 else 2))
    return await _follow(b, port, 3000 + degrees * 12)


async def _trial_end(b, port, where):
    """Stop both motors, turn ``port`` about 90 degrees away from home, and check that the reads are alive."""
    await b.settle_motors(100)
    await _away(b, port, 900)
    b.alive(where)


# M15: a command for the same motor during the drive home. A stop is ignored there (M13); does a move, a start or a second zero command act?
# Runs 7 and 8: the relative and the absolute move were lost; after the start the shaft stood 4 to 16 degrees past home, not turning, until a
# stop let it finish the drive home. The start case runs last, and after every trial a probe logs each step (now, after a stop, after a turn).
# From +150 or -150 degrees (M3 and M4 alternate) the zero command; 100 ms later, while the shaft is still on its way, the command under test;
# then the count every 100 ms for 2.5 s. Reading: never within 3 degrees of home = the command took over during the drive; home, then away =
# it acted after the drive (queued); home and staying = ignored (for a second zero command, "ignored" and "restarted" look the same).

_M15_VARIANTS = (
    ("no second command (control)", None),
    ("relative move of 90 degrees, count rising", "turn"),
    ("absolute move to the angle 90", "abs"),
    ("a second zero command", "zero"),
    ("start at 30 percent, count rising", "start"),  # last: in run 7 the reads died right after this case
)
_M15_START = 1500  # tenths from home; the drive home from there takes about 0.25 s
_M15_AT_MS = 100


def _m15_reading(samples):
    home_at = None
    for t, count in samples:
        if abs(count) <= 30:
            home_at = t
            break
    if home_at is None:
        return "never reached home: the command took over during the drive"
    if any(abs(count) > 60 for t, count in samples if t > home_at):
        return f"reached home after {home_at} ms, then moved away: the command acted after the drive (queued)"
    return f"reached home after {home_at} ms and stayed: the command was ignored (or had no visible effect)"


async def m15_command_during_home(b):
    w = b.w
    b.begin(2 * len(_M15_VARIANTS))
    lines = []
    trial = 0
    for name, kind in _M15_VARIANTS:
        for sign in (1, -1):
            port = _port_for(trial)
            trial += 1
            await b.settle_motors(200)
            await _home(b, port)
            start = await _away(b, port, sign * _M15_START)
            w.write(f_limit(30))
            w.write(f_zero(port))
            await asyncio.sleep_ms(_M15_AT_MS)
            if kind == "turn":
                w.write(f_turn(port, 90, 1))
            elif kind == "abs":
                w.write(f_abs(port, 90, 1))
            elif kind == "start":
                w.write(f_start(port, 30, 1))
            elif kind == "zero":
                w.write(f_zero(port))
            samples = await _samples(b, port, 100, 2500)
            turning = abs(samples[-1][1] - samples[-2][1]) > 10
            reading = _m15_reading(samples)
            lines.append(f"{name}, motor {port}, from {start}: counts every 100 ms {[count for _, count in samples]}; end {samples[-1][1]}"
                         f"{', still turning' if turning else ''}: {reading}")
            b.say(lines[-1])
            await _follow(b, port, 3000)
            await _m15_probe(b, port, name)
            await _trial_end(b, port, f"after '{name}', motor {port}")
            b.advance()
    w.write(f_limit(100))
    return "INFO", " | ".join(lines)


async def _m15_probe(b, port, name):
    """After a trial, one step at a time, so that a log shows at which step the reads die: the values now, after a stop, after a 90 degree turn.
    Every frame keeps the guards of ``Wire``."""
    w = b.w
    other = _M4 if port == _M3 else _M3
    count, _ = b.angle(port)
    b.say(f"probe after '{name}', motor {port}: now count {count}, speed {b.speed(port)}; other motor {b.angle(other)[0]}")
    w.write(f_stop(port))
    await asyncio.sleep_ms(300)
    count, _ = b.angle(port)
    b.say(f"probe: after a stop, count {count}, speed {b.speed(port)}")
    w.write(f_limit(30))
    w.write(f_turn(port, 90, 1))
    await asyncio.sleep_ms(900)
    after, _ = b.angle(port)
    _, raw, error, _, _ = w.ask(0, 0x88)
    b.say(f"probe: after a 90 degree turn, count {after} (moved {after - count}), other motor {b.angle(other)[0]}, "
          f"version reply {_hex(raw) if not error else error}")


# M16: a stop during a relative move (the library's ``turn``) in each unit: degrees (720), turns (3), seconds (3 s); at 30 and 100 percent, both
# directions, on M3 and on M4 (24 trials). The stop comes about 300 ms after the move frame; then the count every 50 ms for 1 s. Halted: the count
# changed by at most 1 degree over the last 150 ms and the shaft turned less than half of the move. A move that was not halted is waited out.

_M16_CASES = ((_DEGREES_MODE, 720, "720 degrees", 7200), (_TURNS_MODE, 3, "3 turns", 10800), (_SECONDS_MODE, 3, "3 seconds", 9000))
_M16_SPEEDS = (30, 100)
_M16_STOP_MS = 300


async def m16_stop_during_turn(b):
    w = b.w
    b.begin(len(_M16_CASES) * len(_M16_SPEEDS) * 4)
    lines = []
    not_halted = []
    for mode, amount, label, full in _M16_CASES:
        for speed in _M16_SPEEDS:
            for direction in (1, 2):
                for port in (_M3, _M4):
                    await b.settle_motors(200)
                    start, _ = b.angle(port)
                    w.write(f_limit(speed))
                    w.write(f_move(port, amount, direction, mode))
                    await asyncio.sleep_ms(_M16_STOP_MS)
                    at_stop, _ = b.angle(port)  # a read, then the stop at once: a command may follow a read without a pause
                    w.write(f_stop(port))
                    samples = await _samples(b, port, 50, 1000)
                    end = samples[-1][1]
                    settled = abs(end - samples[-4][1]) <= 10
                    halted = settled and abs(end - start) < full // 2
                    case = f"{label}, {speed} %, direction {direction}, motor {port}"
                    lines.append(f"{case}: turned {at_stop - start:+d} tenths before the stop, {end - start:+d} in all (after the stop "
                                 f"{end - at_stop:+d}): {'halted' if halted else 'NOT halted'}")
                    b.say(lines[-1])
                    if not halted:
                        not_halted.append(case)
                        await _follow(b, port, 15000)
                    b.advance()
    w.write(f_limit(100))
    b.alive("at the end of M16")
    if not_halted:
        return "FAIL", f"the stop did not halt {len(not_halted)} of {len(lines)} moves: " + "; ".join(not_halted) + " | " + " | ".join(lines)
    return "PASS", f"the stop halted every relative move ({len(lines)} of {len(lines)}) | " + " | ".join(lines)


# M17: which side of the jump a pose exactly half a turn from home lands on. From home, one relative move of 176 to 184 degrees, count rising or
# falling (M3 and M4 alternate, 18 trials); the count reached, then the zero command, its first count (a reference read: the count at its request,
# about 5 ms after the command) and the direction of the drive. Run 8: near half a turn that first count was not the pose (M19 follows up). The
# reached counts scatter by a few degrees around each target (the motor's stated accuracy is 3 degrees), so together they cover both sides of 1800
# tenths.

_M17_DEGREES = (176, 177, 178, 179, 180, 181, 182, 183, 184)


async def m17_half_turn_edge(b):
    w = b.w
    b.begin(2 * len(_M17_DEGREES))
    rows = []
    trial = 0
    for degrees in _M17_DEGREES:
        for sign in (1, -1):
            port = _port_for(trial)
            trial += 1
            await b.settle_motors(200)
            await _home(b, port)
            reached = await _away(b, port, sign * degrees * 10)
            w.write(f_zero(port))
            first, _ = b.angle(port)
            later = await _samples(b, port, 100, 600)
            falling = later[-1][1] < first
            rows.append((reached, first, falling, port))
            b.say(f"motor {port}: reached {reached} tenths from home; after the zero command the count jumped to {first} and then "
                  f"{'fell' if falling else 'rose'} (counts {[count for _, count in later]})")
            await _follow(b, port, 3000)
            await _trial_end(b, port, f"after the trial from {reached}, motor {port}")
            b.advance()
    rows.sort()
    table = ", ".join(f"{reached}->{'+' if first > 0 else '-'}" for reached, first, _, _ in rows)
    to_minus = [reached for reached, first, _, _ in rows if reached > 0 and first < 0]
    to_plus = [reached for reached, first, _, _ in rows if reached < 0 and first > 0]
    edge = []
    if to_minus:
        edge.append(f"from +{min(to_minus)} tenths on, the jump went to the minus side")
    if to_plus:
        edge.append(f"from {max(to_plus)} tenths down, the jump went to the plus side")
    w.write(f_limit(100))
    found = "; ".join(edge) if edge else "every jump kept the sign of the reached count"
    return "INFO", f"reached count -> side of the jump: {table} | {found}"


# M18: how soon after the zero command a read shows the jump, and how far the shaft has turned by then. A program that keeps its own zero across the
# zero command needs the count C just before it and the jump J right after it (old count = new count + C - J); the error is the angle turned before
# the read. From home, the count C (6 values, two of them with whole turns), the zero command, then one read request 8, 4, 2 or 1 ms later (no guard),
# fetched 4 ms after the request. Turned before the read = the expected jump (C wrapped into half a turn) minus the read, in size. Delays longest
# first (M3 and M4 alternate); the reads are checked after every trial; the first kill ends the experiment. Run 8: the read did not change from 1 to 8
# ms, so the shaft had not moved yet; the 0 to 6.7 degree difference is an error of the jump itself (bench log, M18 and M19).

_M18_DELAYS_US = (8000, 4000, 2000, 1000)
_M18_COUNTS = (600, -600, 1500, -1500, 7800, -8100)


async def m18_jump_read(b):
    w = b.w
    b.begin(len(_M18_DELAYS_US) * len(_M18_COUNTS))
    lines = []
    trial = 0
    for delay_us in _M18_DELAYS_US:
        errors = []
        delays = []
        notes = []
        for target in _M18_COUNTS:
            port = _port_for(trial)
            trial += 1
            await b.settle_motors(200)
            await _home(b, port)
            await _away(b, port, target, speed=60)
            before, _ = b.angle(port)
            expected = _wrap_half(before)
            # ---- the sequence under test: no await ----
            w.write(f_zero(port))
            t_command = time.monotonic_ns()
            _wait_us(delay_us)
            real_delay = (time.monotonic_ns() - t_command) // 1000
            request_error = w.write(f_read(port, 0x46), guard=False)
            _wait_us(4000)
            value, raw, read_error = w.fetch(4)
            # --------------------------------------------
            await _follow(b, port, 3000)
            delays.append(real_delay)
            if request_error or read_error:
                notes.append(f"from {before}: I2C error {request_error or read_error}")
            else:
                errors.append(abs(expected) - abs(value) if (expected > 0) == (value > 0) else 99999)
                notes.append(f"from {before}: expected {expected}, read {value}")
            await _trial_end(b, port, f"after the read {real_delay} us after the zero command, motor {port}")
            b.advance()
        span = f"turned before the read (tenths; 99999: other sign) min {min(errors)}, median {_median(errors)}, max {max(errors)}" if errors else "no read"
        lines.append(f"{delay_us} us (measured median {_median(delays)} us): {span}; " + "; ".join(notes))
        b.say(lines[-1])
    w.write(f_limit(100))
    return "INFO", "reads alive in every row; " + " | ".join(lines)


# M19: the zero command near half a turn, read densely. In M17 (run 8) the first count after the zero command from 176 to 184 degrees was not
# the pose: about -102 or -162 degrees (once +157) where about -184 to +184 was expected; the later counts fitted a drive from the pose. M19 tells
# two readings apart: (a) only the first values are wrong, the count is right from a few ms on, and the shaft drives home from its pose; (b) the
# values are right, so the shaft ends away from the home. From home one relative move of 170 (control), 176, 178, 180, 182 or 184 degrees, count
# rising or falling, on M3 and on M4 (24 trials); the zero command; a read 2 ms later without the guard (as M18), then reads back to back for
# 200 ms (fetch 4 ms after each request, about 7 ms apart; each value is the count at its request). When the shaft rests, a second zero command
# and one read 2 ms after it: in (a) it finds the shaft at home (a count near 0), in (b) it jumps again. Reading (a) also shows in the trace: a
# later count further from home than the first read. The reads after the zero command are the kind M18 kept alive in 24 of 24 trials; the reads
# are checked after every trial.

_M19_DEGREES = (170, 176, 178, 180, 182, 184)
_M19_TRACE_MS = 200


def _ms_since(t0_ns):
    return (time.monotonic_ns() - t0_ns) // 1000000


def _quick_read(w, port, t0_ns, guard=True):
    """One angle read: request, fetch 4 ms later. Returns ``(ms since t0 at the request, count or error text)``."""
    at = _ms_since(t0_ns)
    error = w.write(f_read(port, 0x46), guard=guard)
    _wait_us(4000)
    value, _, read_error = w.fetch(4)
    return at, error or read_error or value


async def m19_half_turn_trace(b):
    w = b.w
    b.begin(len(_M19_DEGREES) * 4)
    lines = []
    off_pose = 0
    further = 0
    second_home = 0
    trials = 0
    for degrees in _M19_DEGREES:
        for sign in (1, -1):
            for port in (_M3, _M4):
                await b.settle_motors(200)
                await _home(b, port)
                reached = await _away(b, port, sign * degrees * 10)
                wrapped = _wrap_half(reached)
                sides = (wrapped, wrapped - 3600 if wrapped > 0 else wrapped + 3600)
                # ---- the sequence under test: no await from the zero command to the end of the trace ----
                w.write(f_zero(port))
                t0 = time.monotonic_ns()
                _wait_us(2000)
                trace = [_quick_read(w, port, t0, guard=False)]
                while trace[-1][0] < _M19_TRACE_MS:
                    trace.append(_quick_read(w, port, t0))
                # -------------------------------------------------------------------------------------------
                rest = await _follow(b, port, 3000)
                w.write(f_zero(port))
                t1 = time.monotonic_ns()
                _wait_us(2000)
                _, second = _quick_read(w, port, t1, guard=False)
                after = [count for _, count in await _samples(b, port, 100, 600)]
                counts = [count for _, count in trace if isinstance(count, int)]
                trials += 1
                if counts:
                    first = counts[0]
                    if min(abs(first - side) for side in sides) > 100:
                        off_pose += 1
                    if any(abs(count) > abs(first) + 50 for count in counts[1:]):
                        further += 1
                if isinstance(second, int) and abs(second) <= 30:
                    second_home += 1
                text = " ".join(f"{t}:{count}" for t, count in trace)
                lines.append(f"motor {port}, {sign * degrees} degrees: reached {reached} (wrapped {wrapped}); ms:count after the zero command "
                             f"{text}; at rest {rest}; a second zero command at rest: {second} after 2 ms, then {after}")
                b.say(lines[-1])
                await _trial_end(b, port, f"after the trial from {reached}, motor {port}")
                b.advance()
    w.write(f_limit(100))
    return "INFO", (f"first read more than 10 degrees from the pose (either side) in {off_pose} of {trials}; a later count further from home "
                    f"than the first read in {further} of {trials}; the second zero command at rest read within 3 degrees of 0 in {second_home} "
                    f"of {trials} | " + " | ".join(lines))


# M20: how soon after the drive home a command acts. A move 100 ms into the drive home is lost (M15, runs 7 and 8), and the library's
# ``go_home`` ends its wait as soon as the count is within 3 degrees of 0, while the motor may still be in its drive. From +150 or -150 degrees
# (M3 and M4, both signs) the zero command, then the count about every 7 ms until it is within 3 degrees of 0 (as ``go_home`` waits), then a
# pause of 0, 50, 100, 200, 400 or 800 ms, a relative move of 90 degrees (count rising, 30 percent), and the count 1.2 s later. Acted: the count
# rose by at least 60 degrees. 24 trials; every frame keeps the guards of ``Wire``, so no risk to the reads.

_M20_PAUSES_MS = (0, 50, 100, 200, 400, 800)
_M20_START = 1500


async def m20_command_after_home(b):
    w = b.w
    b.begin(len(_M20_PAUSES_MS) * 4)
    lines = []
    summary = []
    for pause in _M20_PAUSES_MS:
        acted = 0
        for sign in (1, -1):
            for port in (_M3, _M4):
                await b.settle_motors(200)
                await _home(b, port)
                start = await _away(b, port, sign * _M20_START)
                w.write(f_limit(30))
                w.write(f_zero(port))
                t0 = time.monotonic_ns()
                arrived = None
                while _ms_since(t0) < 2000:
                    at, count = _quick_read(w, port, t0)
                    if isinstance(count, int) and abs(count) <= 30:
                        arrived = (at, count)
                        break
                    await asyncio.sleep_ms(0)
                if arrived is None:
                    lines.append(f"pause {pause} ms, motor {port}, from {start}: the count never came within 3 degrees of 0 in 2 s")
                else:
                    await asyncio.sleep_ms(pause)
                    w.write(f_turn(port, 90, 1))
                    await asyncio.sleep_ms(1200)
                    end, _ = b.angle(port)
                    moved = end - arrived[1]
                    if moved >= 600:
                        acted += 1
                    lines.append(f"pause {pause} ms, motor {port}, from {start}: within 3 degrees of 0 after {arrived[0]} ms (count {arrived[1]}); "
                                 f"the move {'acted' if moved >= 600 else 'was lost'}: count {arrived[1]} -> {end}")
                b.say(lines[-1])
                await _trial_end(b, port, f"after the move {pause} ms after the drive home, motor {port}")
                b.advance()
        summary.append(f"{pause} ms: acted {acted} of 4")
    w.write(f_limit(100))
    return "INFO", ", ".join(summary) + " | " + " | ".join(lines)


EXPERIMENTS = (
    ("settle sweep: how short can the wait be", m0_settle_sweep),
    ("reply buffer: one for all motors or one per motor", m1_reply_buffer),
    ("a command in the window between request and reply", m2_command_in_gap),
    ("requests that are never read", m3_unread_replies),
    ("polling versus a move in progress", m4_polling_vs_motion),
    ("library capacity: pollers, spinner, ticker", m5_library_capacity),
    ("ports without a motor", m6_empty_ports),
    ("interrupted read and its retry", m7_interrupted_read),
    ("a second frame right after an absolute move", m8_after_absolute_move),
    ("the zero command, and a second frame right after it", m9_after_zero_command),
    ("absolute move after many turns: unwind or nearest", m10_absolute_after_many_turns),
    ("where the zero command goes: power-on pose or a fixed home (first after a power cycle)", m11_zero_home),
    ("zero command by eye: a pointer on M3, four rounds, one per Nezha power cycle", m12_zero_by_eye),
    ("zero command details: turns dropped or kept, path byte 3, stop on the way home", m13_zero_details),
    ("pause of about 3 ms after a command inside a read (can kill the reads)", m14_pause_3ms),
    ("a command for the same motor during the drive home", m15_command_during_home),
    ("a stop during a relative move, in degrees, turns and seconds", m16_stop_during_turn),
    ("the zero command from about half a turn: which side does the jump take", m17_half_turn_edge),
    ("a read right after the zero command: how soon does it show the jump (can kill the reads)", m18_jump_read),
    ("the zero command near half a turn, read every 7 ms, then a second zero command (low risk to the reads)", m19_half_turn_trace),
    ("a move 0 to 800 ms after the drive home arrives: when does it act", m20_command_after_home),
)
_NO_PREPARE = (11, 12)  # experiments that must not turn the motors first

_RUN_ORDER = (0, 1, 3, 4, 5, 6, 10, 2, 7, 8, 9)  # the experiments that can kill the reads (2, 7, 8, 9) come last


# ----------------------------------------------------------------------------------------------------------------------------------
# The rig: LEDs, buttons, runner
# ----------------------------------------------------------------------------------------------------------------------------------


class Rig:
    """Runs one experiment at a time and implements the four button actions."""

    def __init__(self, bench):
        self.b = bench
        self.d = display.OnboardLedMatrix()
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
        for task in self.b.tasks:  # first, so that no library reader of M5 sends a request right behind the stop frames
            task.cancel()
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
            if index not in _NO_PREPARE:
                await self.b.prepare()
            verdict, summary = await experiment(self.b)
            try:
                if index not in _NO_PREPARE:  # M11 and M12 may end at count 0 on purpose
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
        if verdict != "STOPPED" and index in _RUN_ORDER:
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
    d = display.OnboardLedMatrix()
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
