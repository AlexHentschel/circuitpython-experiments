"""On-device motor test bench, Stage 4c: two smart motors at the same time, each at its own speed.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the active one. Comment any other ``-> /code.py`` line first.

Wiring: smart motors on M3 and M4 (``_MOTOR_PORTS``), the PlanetX button module on J3, the rainbow ring on J2 (optional, ``_USE_RING``).
The motors turn freely, in both directions, at up to full speed (100 percent). Keep the shafts and anything attached to them clear.

What this answers
-----------------
The library can drive several motors from one program. These tests find out whether the motors really run at different speeds
at the same time, and which of the commands we send are shared by all motors or private to one motor. The questions:

  * Does ``turn`` / ``go_to`` at one speed on motor 1 disturb a ``turn`` at another speed on motor 2? ``turn`` sets the speed with the
    "speed limit" command (opcode ``0x77``). The MakeCode source sends that command to port 0 (the whole board), which suggests that
    the limit is shared by every motor. ``start`` carries its own speed inside its frame and is expected to be independent.
  * Does the firmware accept a motor number instead of 0 in the speed-limit frame, and does port 0 work as "all motors" for start and stop?
  * Do the open comments in ``planetx/motor.py`` hold on the board: which way ``CLOCKWISE`` turns, the path byte of ``go_to``,
    the units of ``turn``, that ``go_home`` finishes at the motor's home, and what the speed read-back (opcode ``0x47``) counts?

Controls
--------
  C (PlanetX module, blue)  go: run the experiment that is shown. Afterwards the next one is selected.
  D (PlanetX module, red)   stop: stop every motor at once and end the experiment that is running. The same experiment stays selected.
  B (board)                 select the next experiment.          A (board)   select the previous experiment.

What the LEDs show
------------------
Matrix, idle: the number of the selected experiment, cyan.     Matrix, running: that number, yellow.
Ring, running: a yellow bar that grows with each step (all 8 LEDs lit means the last step).
After an experiment the matrix shows the verdict for 2.5 seconds, and the ring keeps the verdict color until the next run starts:
  PASS green tick        FAIL red cross        INFO blue (a question got its answer, which is neither good nor bad)
  CHECK orange (inconclusive or needs a look)  ERROR magenta (the program failed)     STOPPED white (you pressed D)

The experiments (digits on the matrix)
--------------------------------------
  0  rest readings, then each motor turns 20 degrees and back       (do the motors answer? does ``turn`` finish?)
  1  one motor at a time: ``start`` at 20, 50, 100 percent         (degrees per second per percent, direction sign, ``0x47`` units)
  2  both motors: ``start`` at different speeds                    (expected to pass: the speed is in each ``start`` frame)
  3  both motors: ``turn`` at different speeds with ``gather``     (the student's way; the speed limit may be shared)
  4  one slow ``turn``, a fast ``turn`` of the other motor starts  (does the running move change speed? this is the leak test)
     two seconds later
  5  raw frames: speed limit addressed to one motor                (does the firmware accept a motor number there?)
  6  raw frames: port 0 as "all motors" for start and stop         (can one frame start or stop all motors?)
  7  stop one motor while the other runs, then ``go_to`` on both   (are the tokens and the commands independent?)
  8  one motor: ``go_to`` path byte, ``turn`` in TURNS and SECONDS, (the TODOs in ``motor.py``)
     ``go_home``, sign of the raw angle count
  9  both motors: independent ``turn`` sequences for about 12 s    (a student-like soak with different amounts, speeds and directions)
 10  a move while the shaft still turns: a ``turn`` that replaces  (does the library stop, wait until the shaft stands still, and
     a running ``turn``, a ``turn`` right after ``stop()``, and      end the new move? how long does a coast after a stop take?)
     ``wait_for_halt()`` after a stop at 30 and 100 percent
 11  low speeds: ``start`` at 1, 2, 4, 7 and 11 percent, the count  (how does the count look while the shaft creeps, and after a stop?
     read back to back for 1 s while driven and 1 s after a stop    when would the library's stillness rule say "still"? raw traces)
 12  a move whose shaft does not start: ``turn`` and ``go_to`` on   (does the call stop the motor and raise ``MotorError`` after about
     the empty ports M1 and M2; ``start`` and ``turn`` at speed 7     half a second, instead of waiting for ever? speed 7: ValueError?)
 13  start delay: 50 ``start``s per motor at 5, 6, 7 and 8 percent, (from which speed on does ``start`` turn a shaft reliably and at
     both motors at once; the time until the shaft moved 1 degree   once? one lowest speed for the library)
 14  command paths of ``motor.py``: ``start`` during ``go_home``,    (do the plain ``start``, ``stop()``, ``turn(0)``, the stop first of a
     ``stop()``, ``turn(0)``, a timed ``turn`` after a running     timed ``turn`` and ``go_to`` next to its target behave as
     ``start``, ``go_to`` 0.2 degrees from its target, forced way    documented?)

Run them in order: 0 and 1 show that the setup works, 2 to 4 are the main question, 5 and 6 matter if 3 or 4 report a shared speed limit.
Without buttons: copy ``code_stage4c_autorun.py`` to the board as ``/code.py`` and this file as ``/code_stage4c.py``; it runs the experiments
that file names and ends. Before an experiment that file marks as watched, the run waits: the display scrolls "<number> - press C", and the
experiment starts when button C (blue) is pressed.

Reading the serial log
----------------------
The first lines give the I2C addresses that answer and the firmware version of the Nezha motor controller, for the record (``V 1.0.3``).
Every line starts with ``[E<n>]``. The last line of an experiment is ``RESULT E<n> <verdict>: <summary>``. ``deg/s`` is degrees per second
measured from the angle readings (every 100 ms), after 0.7 s of settling. ``k`` is degrees per second per percent of speed. The firmware's
own speed read-back (opcode ``0x47``, called ``raw`` in the log) is compared with that measured number.

Notes for the maintainer
------------------------
All motors share the one I2C bus held by ``Nezha2.I2C``; at start the script prints the addresses that answer on it (``0x10`` is the motor controller).
Experiments 5 and 6 send frames with ``planetx.motor._fill`` and ``_MotorController.motion_now``, which are internal, because the public API cannot
address port 0 or send ``0x77`` to one motor.
"""

import asyncio
import random
import time

import supervisor

import display
import leds
from display import Emojis

from buttons import OnboardButtons
from planetx import (
    CLOCKWISE,
    COUNTERCLOCKWISE,
    DEGREES,
    SECONDS,
    SHORTEST,
    TURNS,
    MotorError,
    Nezha2,
    PlanetXButtonSensor,
    PlanetXSmartMotor,
    RainbowRing,
)
from planetx.motor import _fill, _firmware_tenths_from, _normalized_degrees_from_tenths

try:  # CircuitPython has ``sys.print_exception``; CPython has ``traceback.print_exception``.
    from sys import print_exception as _print_exception
except ImportError:
    from traceback import print_exception as _print_exception

# ----------------------------------------------------------------------------------------------------------------------------------
# Setup
# ----------------------------------------------------------------------------------------------------------------------------------

# The motors under test. The first one is "motor 1" in the descriptions, the second "motor 2". Experiments 2 to 7 and 9 need two.
_MOTOR_PORTS = (Nezha2.M3, Nezha2.M4)
_RING_PORT = Nezha2.J2
_BUTTON_PORT = Nezha2.J3
_USE_RING = True
_BRIGHTNESS = 0.10
# Experiment numbers to run one after the other without buttons, then end; empty: the buttons choose. ``code_stage4c_autorun.py`` sets it.
AUTORUN = ()
# Experiment numbers before which such a run waits for button C (blue), so that someone can watch the motors without watching for the moment
# itself: the display scrolls "<number> - press C" until C is pressed. Empty: no wait. ``code_stage4c_autorun.py`` sets it.
AUTORUN_WAIT_FOR = ()

_SAMPLE_MS = 100  # how often the monitor reads every motor's angle and speed
_SETTLE_MS = 700  # a speed is not measured until this long after the command
_WINDOW_MS = 1200  # how long a speed is measured
_TICKS_MASK = 0x1FFFFFFF  # ``supervisor.ticks_ms`` wraps after 2**29 ms
_NOMINAL_K = 9.0  # degrees per second per percent of speed according to MakeCode (900 degrees per second at 100 percent); replaced by experiment 1

_VERDICT_LOOK = {
    "PASS": (Emojis.YES, leds.GREEN),
    "FAIL": (Emojis.NO, leds.RED),
    "INFO": (Emojis.SURPRISED, leds.BLUE),
    "CHECK": (Emojis.CONFUSED, leds.ORANGE),
    "ERROR": (Emojis.SAD, leds.MAGENTA),
    "STOPPED": (Emojis.MEH, leds.WHITE),
}

time.sleep(5)  # time to open the serial console


# ----------------------------------------------------------------------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------------------------------------------------------------------


def _since(t0):
    """Milliseconds since ``supervisor.ticks_ms()`` read ``t0``."""
    return (supervisor.ticks_ms() - t0) & _TICKS_MASK


def _sg(value):
    """``value`` with its sign and one decimal, or ``n/a`` when there is no value."""
    if value is None:
        return "n/a"
    return ("+" if value >= 0 else "-") + "%.1f" % abs(value)


def _sn(value):
    """``value`` rounded to a whole number, with its sign."""
    return ("+" if value >= 0 else "-") + "%d" % round(abs(value))


def _f1(value):
    """``value`` with one decimal, or ``n/a`` when there is no value."""
    return "n/a" if value is None else "%.1f" % value


def _close(a, b, relative):
    """True when ``a`` and ``b`` differ by at most ``relative`` (0.15 is 15 percent) of the larger magnitude."""
    return abs(a - b) <= relative * max(abs(a), abs(b))


def _wrap(degrees):
    """``degrees`` turned into -180 up to +180: the short way around."""
    return (degrees + 180) % 360 - 180


def _signed16(raw):
    """A 16-bit count read as a signed number."""
    return raw - 65536 if raw >= 32768 else raw


def _name(direction):
    return "CLOCKWISE" if direction == CLOCKWISE else "COUNTERCLOCKWISE"


def _short(direction):
    return "CW" if direction == CLOCKWISE else "CCW"


def _raw_frame(motor, port_byte, arg_a, opcode, high, mode, low):
    """Send one 8-byte frame as it is, through ``motor``'s bus. ``port_byte`` is byte [2]: 1 to 4 for a motor, 0 for the whole board."""
    _fill(motor._sync_command_buf, port_byte, arg_a, opcode, high, mode, low)
    motor._controller.motion_now(motor._sync_command_buf)


def _raw_limit(motor, port_byte, speed):
    """Opcode 0x77: the speed (percent of top speed) that the next 0x70 or 0x5D uses."""
    value = speed * 9
    _raw_frame(motor, port_byte, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)


def _raw_turn(motor, degrees, direction):
    """Opcode 0x70 in degrees, with no waiting and no token."""
    _raw_frame(motor, motor._motor_number, 1 if direction == CLOCKWISE else 2, 0x70, (degrees >> 8) & 0xFF, DEGREES, degrees & 0xFF)


def _ok(result):
    """True when a ``_timed_turn`` / ``_timed_goto`` result ended on its own, without an error and without being taken over."""
    return result["error"] is None and result["completed"] and not result["expired"]


def _problem(result):
    """Why a ``_timed_turn`` / ``_timed_goto`` result is not ``_ok``."""
    if result["error"] is not None:
        return result["error"]
    return f"was_completed={result['completed']}, is_expired={result['expired']}"


# ----------------------------------------------------------------------------------------------------------------------------------
# The monitor: reads every motor's angle and speed in the background while an experiment runs
# ----------------------------------------------------------------------------------------------------------------------------------


class Monitor:
    """Samples each motor's angle and speed count every ``step_ms``, and answers speed questions about a time window.

    ``series[i]`` holds ``(time_ms, travel_degrees, raw)`` for motor ``i``. ``travel_degrees`` is the angle with the wrap at 360 removed:
    it counts up while the angle grows (CLOCKWISE, as far as this library assumes) and down while it shrinks, starting at 0. ``raw`` is the
    firmware's speed count (opcode 0x47). Times are milliseconds since ``start``. Between two samples a motor must turn less than
    180 degrees, which is 1800 degrees per second at a 100 ms step.
    """

    def __init__(self, motors, step_ms=_SAMPLE_MS):
        self.motors = motors
        self.step_ms = step_ms
        count = len(motors)
        self.series = [[] for _ in range(count)]
        self.errors = [0] * count
        self.last_error = [""] * count
        self._t0 = 0
        self._task = None

    def start(self):
        self._t0 = supervisor.ticks_ms()
        self._task = asyncio.create_task(self._run())

    def stop(self):
        if self._task is not None:
            self._task.cancel()
            self._task = None

    def now(self):
        """Milliseconds since ``start``."""
        return _since(self._t0)

    async def _run(self):
        count = len(self.motors)
        last = [None] * count
        travel = [0] * count
        while True:
            for i in range(count):
                try:
                    angle = await self.motors[i].angle()
                    raw = await self.motors[i].angular_velocity()
                except Exception as error:  # noqa: BLE001
                    self.errors[i] += 1
                    self.last_error[i] = f"{type(error).__name__}: {error}"
                    continue
                if last[i] is not None:
                    step = (angle - last[i]) % 360
                    if step > 180:
                        step -= 360
                    travel[i] += step
                last[i] = angle
                self.series[i].append((_since(self._t0), travel[i], raw))
            await asyncio.sleep_ms(self.step_ms)

    def _window(self, i, t0, t1):
        return [point for point in self.series[i] if t0 <= point[0] <= t1]

    def speed(self, i, t0, t1):
        """Signed mean speed of motor ``i`` in degrees per second between ``t0`` and ``t1`` (ms), or None without two samples."""
        points = self._window(i, t0, t1)
        if len(points) < 2 or points[-1][0] == points[0][0]:
            return None
        return (points[-1][1] - points[0][1]) * 1000 / (points[-1][0] - points[0][0])

    def raw_abs_mean(self, i, t0, t1):
        """Mean magnitude of the firmware speed count of motor ``i`` between ``t0`` and ``t1`` (ms), or None without a sample."""
        points = self._window(i, t0, t1)
        if not points:
            return None
        return sum(abs(_signed16(point[2])) for point in points) / len(points)

    def travel(self, i):
        """Signed degrees motor ``i`` has turned since ``start``, as of the latest sample."""
        return self.series[i][-1][1] if self.series[i] else 0


# ----------------------------------------------------------------------------------------------------------------------------------
# Timed motor calls that report instead of raising
# ----------------------------------------------------------------------------------------------------------------------------------


async def _timed_turn(rig, i, amount, direction, speed, unit=DEGREES):
    """``turn`` on motor ``i``, bounded in time. Returns a dict with ``t0`` / ``t1`` (monitor ms), ``completed``, ``expired`` and ``error``."""
    result = {"t0": rig.mon.now(), "t1": None, "completed": False, "expired": None, "error": None}
    if unit == SECONDS:
        limit_s = amount + 4
    else:
        degrees = amount * 360 if unit == TURNS else amount
        limit_s = degrees / (speed * 3.0) + 4  # three times slower than the nominal 9 degrees per second per percent still passes
    try:
        token = await asyncio.wait_for(rig.motors[i].turn(amount, direction, speed=speed, unit=unit), limit_s)
        result["completed"] = token.was_completed
        result["expired"] = token.is_expired
    except asyncio.TimeoutError:
        result["error"] = f"turn did not end within {limit_s:.0f} s"
    except Exception as error:  # noqa: BLE001
        result["error"] = f"{type(error).__name__}: {error}"
    result["t1"] = rig.mon.now()
    return result


async def _timed_goto(rig, i, angle, direction, speed):
    """``go_to`` on motor ``i``, bounded in time. Same result dict as ``_timed_turn``."""
    result = {"t0": rig.mon.now(), "t1": None, "completed": False, "expired": None, "error": None}
    limit_s = 360 / (speed * 3.0) + 4
    try:
        token = await asyncio.wait_for(rig.motors[i].go_to(angle, direction, speed=speed), limit_s)
        result["completed"] = token.was_completed
        result["expired"] = token.is_expired
    except asyncio.TimeoutError:
        result["error"] = f"go_to did not end within {limit_s:.0f} s"
    except Exception as error:  # noqa: BLE001
        result["error"] = f"{type(error).__name__}: {error}"
    result["t1"] = rig.mon.now()
    return result


# ----------------------------------------------------------------------------------------------------------------------------------
# The rig: motors, LEDs, buttons and the experiment runner
# ----------------------------------------------------------------------------------------------------------------------------------


class Rig:
    """Holds the motors and LEDs, runs one experiment at a time, and implements the four button actions."""

    def __init__(self, motors, ring):
        self.motors = motors
        self.names = [port.name for port in _MOTOR_PORTS]
        self.ring = ring
        self.d = display.OnboardLedMatrix()
        self.index = 0  # the selected experiment
        self.running = False
        self.epoch = 0  # counts runs and selections, so a late redraw of the idle picture can tell it is out of date
        self.task = None
        self.mon = None
        self.results = {}
        self.k = _NOMINAL_K  # degrees per second per percent; experiment 1 measures it
        self._exp = 0
        self._steps = 1
        self._done = 0

    # ---- output ----

    def say(self, text):
        print(f"[E{self._exp}] {text}")

    def begin(self, steps):
        """Start a progress bar of ``steps`` steps for the running experiment."""
        self._steps = steps
        self._done = 0
        self._bar(0, leds.YELLOW)

    def advance(self, text):
        """Count one step, print what it does, and grow the ring's bar."""
        self._done += 1
        self.say(f"step {self._done}/{self._steps}: {text}")
        self._bar(self._done, leds.YELLOW)

    def tick(self):
        """Count one step without printing."""
        self._done += 1
        self._bar(self._done, leds.YELLOW)

    def _bar(self, done, color):
        if self.ring is None:
            return
        lit = min(8, done * 8 // self._steps)
        self.ring.render_pattern("#" * lit + "." * (8 - lit), color)

    def show_selected(self):
        self.d.render_number(self.index, leds.CYAN)

    def show_running(self):
        self.d.render_number(self.index, leds.YELLOW)

    def show_result(self, verdict):
        icon, color = _VERDICT_LOOK[verdict]
        self.d.render_icon(icon, color)
        if self.ring is not None:
            self.ring.fill(color)

    def print_table(self):
        print("RESULTS " + " ".join(f"E{i}={self.results.get(i, '-')}" for i in range(len(EXPERIMENTS))))
        print("")

    # ---- motors ----

    def stop_all(self):
        """Stop every motor now. A motor that does not answer is reported and does not keep the others running."""
        for i, motor in enumerate(self.motors):
            try:
                motor.stop()
            except Exception as error:  # noqa: BLE001
                print(f"stop of {self.names[i]} failed: {type(error).__name__}: {error}")

    def prepare(self):
        """Stop the motors and put the shared speed limit back to 100 percent, so every experiment starts the same way."""
        self.stop_all()
        _raw_limit(self.motors[0], 0, 100)

    # ---- buttons ----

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

    def on_next(self):
        self.switch_experiment(1)

    def on_previous(self):
        self.switch_experiment(-1)

    def switch_experiment(self, step):
        if self.running:
            print("busy: press the stop button (D, red) first")
            return
        self.index = (self.index + step) % len(EXPERIMENTS)
        self.epoch += 1
        print(f"selected E{self.index}: {EXPERIMENTS[self.index][0]}")
        self.show_selected()

    # ---- runner ----

    async def run_selected(self):
        index = self.index
        title, experiment = EXPERIMENTS[index]
        self.epoch += 1
        epoch = self.epoch
        self._exp = index
        print("")
        print(f"=== E{index}: {title} ===")
        self.show_running()
        self.begin(1)
        verdict = "ERROR"
        summary = ""
        self.mon = Monitor(self.motors)
        try:
            self.prepare()
            self.mon.start()
            verdict, summary = await experiment(self)
        except asyncio.CancelledError:
            verdict, summary = "STOPPED", "ended with the stop button"
        except asyncio.TimeoutError:
            verdict, summary = "FAIL", "a motor call did not end in time"
        except Exception as error:  # noqa: BLE001
            _print_exception(error)
            verdict, summary = "ERROR", f"{type(error).__name__}: {error}"
        finally:
            self.mon.stop()
            self.stop_all()
            self.running = False
        self.results[index] = verdict
        print(f"RESULT E{index} {verdict}: {summary}")
        self.print_table()
        if verdict != "STOPPED":
            self.index = (index + 1) % len(EXPERIMENTS)
        self.show_result(verdict)
        await asyncio.sleep(2.5)
        if self.epoch == epoch and not self.running:
            self.show_selected()


# ----------------------------------------------------------------------------------------------------------------------------------
# Judging two motors that run at once
# ----------------------------------------------------------------------------------------------------------------------------------


def _judge_pair(rig, label, va, sa, da, vb, sb, db, fails, checks):
    """Compare the measured speeds of motor 1 (``va``) and motor 2 (``vb``) with what was asked (``sa`` / ``sb`` percent, ``da`` / ``db`` direction).

    A speed that is private to its motor scales with its own percentage: degrees per second per percent (``k``) is the same for both motors.
    Both motors at the same speed although different percentages were asked means the speed is shared.
    """
    na, nb = rig.names[0], rig.names[1]
    if va is None or vb is None:
        fails.append(f"{label}: no speed samples ({na} {_sg(va)}, {nb} {_sg(vb)})")
        return
    ka, kb = abs(va) / sa, abs(vb) / sb
    rig.say(f"{label}: {na} {_sg(va)} deg/s (k {ka:.2f}), {nb} {_sg(vb)} deg/s (k {kb:.2f})")
    if va * da <= 0:
        fails.append(f"{label}: {na} turned the wrong way ({_sg(va)} deg/s for {_name(da)})")
    if vb * db <= 0:
        fails.append(f"{label}: {nb} turned the wrong way ({_sg(vb)} deg/s for {_name(db)})")
    if sa != sb and _close(abs(va), abs(vb), 0.10):
        fails.append(f"{label}: both motors ran at the same speed ({_sg(va)} and {_sg(vb)} deg/s) although {sa}% and {sb}% were asked")
    elif not _close(ka, kb, 0.15):
        checks.append(f"{label}: degrees per second per percent differ, {ka:.2f} against {kb:.2f}")


def _verdict(fails, checks, ok_text):
    """FAIL if anything failed, CHECK if only doubts remain, else PASS with ``ok_text``."""
    if fails:
        return "FAIL", "; ".join(fails + checks)
    if checks:
        return "CHECK", "; ".join(checks)
    return "PASS", ok_text


# ----------------------------------------------------------------------------------------------------------------------------------
# Experiments. Each takes the rig and returns (verdict, summary).
# ----------------------------------------------------------------------------------------------------------------------------------


async def exp0_rest_and_presence(rig):
    """Every motor answers, stands still, and finishes one small ``turn`` out and back (which also shows which way CLOCKWISE turns)."""
    mon = rig.mon
    rig.begin(1 + len(rig.motors))
    rig.advance("rest: read every motor for 0.6 s")
    await asyncio.sleep_ms(600)
    problems = []
    for i, name in enumerate(rig.names):
        points = mon.series[i]
        if len(points) < 3:
            rig.say(f"{name}: no usable reply ({mon.errors[i]} failed reads, last error: {mon.last_error[i] or 'none'})")
            problems.append(f"{name} does not answer on I2C")
            continue
        drift = max(p[1] for p in points) - min(p[1] for p in points)
        raw_max = max(abs(_signed16(p[2])) for p in points)
        angle_now, speed_now = await rig.motors[i].angle(), await rig.motors[i].speed()
        rig.say(f"{name}: angle {angle_now} deg, drift {drift:.0f} deg, raw speed count max {raw_max}, speed() {speed_now:.2f} rps")
        if drift > 3:
            problems.append(f"{name} drifts {drift:.0f} deg at rest")
        if raw_max != 0:
            problems.append(f"{name} reports speed count {raw_max} at rest")
    for i, name in enumerate(rig.names):
        motor = rig.motors[i]
        rig.advance(f"{name}: turn(20, CLOCKWISE, speed=30), then turn(20, COUNTERCLOCKWISE, speed=30)")
        before = await motor.angle()
        out = await _timed_turn(rig, i, 20, CLOCKWISE, 30)
        await asyncio.sleep_ms(250)
        middle = await motor.angle()
        back = await _timed_turn(rig, i, 20, COUNTERCLOCKWISE, 30)
        await asyncio.sleep_ms(250)
        after = await motor.angle()
        moved_out, moved_back = _wrap(middle - before), _wrap(after - middle)
        rig.say(
            f"{name}: angle {before} -> {middle} -> {after} deg (moved {_sn(moved_out)}, then {_sn(moved_back)}); out {out['t1'] - out['t0']} ms, back {back['t1'] - back['t0']} ms"
        )
        if not _ok(out):
            problems.append(f"{name} turn clockwise: {_problem(out)}")
        elif not _ok(back):
            problems.append(f"{name} turn counterclockwise: {_problem(back)}")
        elif not (12 <= moved_out <= 28 and -28 <= moved_back <= -12):
            problems.append(f"{name} moved {_sn(moved_out)} and {_sn(moved_back)} deg instead of +20 and -20")
    if problems:
        return "FAIL", "; ".join(problems)
    return "PASS", "every motor answers, stands still, and CLOCKWISE increases the angle"


async def exp1_start_calibration(rig):
    """One motor at a time, ``start`` at several speeds and both directions: sign, linearity, and what the firmware's speed count means."""
    plan = ((CLOCKWISE, 20), (CLOCKWISE, 50), (CLOCKWISE, 100), (COUNTERCLOCKWISE, 50))
    mon = rig.mon
    rig.begin(len(rig.motors) * len(plan))
    fails, checks, k50 = [], [], []
    for i, name in enumerate(rig.names):
        motor = rig.motors[i]
        k_by_speed = {}
        for direction, speed in plan:
            rig.advance(f"{name}: start({speed}, {_short(direction)}) and measure")
            motor.start(speed, direction)
            await asyncio.sleep_ms(_SETTLE_MS)
            t0 = mon.now()
            await asyncio.sleep_ms(_WINDOW_MS)
            t1 = mon.now()
            motor.stop()
            v = mon.speed(i, t0, t1)
            raw = mon.raw_abs_mean(i, t0, t1)
            if v is None:
                fails.append(f"{name} start({speed}, {_short(direction)}): no speed samples")
                continue
            k = abs(v) / speed
            rig.say(f"{name} {_short(direction)} {speed}%: {_sg(v)} deg/s, k {k:.2f}, raw speed count mean {_f1(raw)}")
            if v * direction <= 0:
                fails.append(f"{name} start({speed}, {_short(direction)}) changed the angle by {_sg(v)} deg/s, the wrong way")
            if direction == CLOCKWISE:
                k_by_speed[speed] = k
            if speed == 50 and direction == CLOCKWISE and raw is not None and not _close(raw, abs(v), 0.20):
                checks.append(f"{name}: speed count {raw:.0f} against measured {abs(v):.0f} deg/s, so the count is not degrees per second")
            await asyncio.sleep_ms(400)
        if 20 in k_by_speed and 50 in k_by_speed:
            k50.append(k_by_speed[50])
            if not _close(k_by_speed[20], k_by_speed[50], 0.15):
                checks.append(f"{name}: k is {k_by_speed[20]:.2f} at 20% and {k_by_speed[50]:.2f} at 50%, not proportional")
        if 100 in k_by_speed and 50 in k_by_speed and k_by_speed[100] < 0.85 * k_by_speed[50]:
            rig.say(f"{name}: 100% gives k {k_by_speed[100]:.2f} against {k_by_speed[50]:.2f} at 50%, so the top speed saturates")
    if k50:
        rig.k = sum(k50) / len(k50)
        rig.say(f"mean k at 50%: {rig.k:.2f} deg/s per percent (MakeCode nominal {_NOMINAL_K:.1f})")
    return _verdict(fails, checks, f"CLOCKWISE increases the angle, speed is proportional to the percent, k {rig.k:.2f} deg/s per percent")


async def exp2_start_two_speeds(rig):
    """Both motors turn at once with ``start``, at different speeds and in different directions. The speed is inside each frame."""
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    rounds = ((30, CLOCKWISE, 80, CLOCKWISE), (80, CLOCKWISE, 30, CLOCKWISE), (40, CLOCKWISE, 40, COUNTERCLOCKWISE))
    mon = rig.mon
    a, b = rig.motors[0], rig.motors[1]
    na, nb = rig.names[0], rig.names[1]
    rig.begin(len(rounds))
    fails, checks = [], []
    for sa, da, sb, db in rounds:
        label = f"{na} {sa}% {_short(da)} with {nb} {sb}% {_short(db)}"
        rig.advance(f"start both: {label}")
        a.start(sa, da)
        b.start(sb, db)
        await asyncio.sleep_ms(_SETTLE_MS)
        t0 = mon.now()
        await asyncio.sleep_ms(_WINDOW_MS)
        t1 = mon.now()
        a.stop()
        b.stop()
        _judge_pair(rig, label, mon.speed(0, t0, t1), sa, da, mon.speed(1, t0, t1), sb, db, fails, checks)
        await asyncio.sleep_ms(500)
    return _verdict(fails, checks, "each motor follows its own start speed and direction while the other runs")


async def exp3_turn_two_speeds(rig):
    """Both motors ``turn`` at once with ``asyncio.gather``, at different speeds, as a student would write it. Tried with each motor slow and fast."""
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    cases = ((30, 1080, 80, 1440), (80, 1440, 30, 1080))
    mon = rig.mon
    na, nb = rig.names[0], rig.names[1]
    rig.begin(len(cases))
    fails, checks = [], []
    for sa, amount_a, sb, amount_b in cases:
        label = f"{na} turn({amount_a}, {sa}%) with {nb} turn({amount_b}, {sb}%)"
        rig.advance(f"gather: {label}")
        ra, rb = await asyncio.gather(
            _timed_turn(rig, 0, amount_a, CLOCKWISE, sa),
            _timed_turn(rig, 1, amount_b, CLOCKWISE, sb),
        )
        rig.say(f"{na}: {ra['t1'] - ra['t0']} ms, {_problem(ra) if not _ok(ra) else 'ok'}; {nb}: {rb['t1'] - rb['t0']} ms, {_problem(rb) if not _ok(rb) else 'ok'}")
        if not _ok(ra) or not _ok(rb):
            fails.append(f"{label}: {na} {_problem(ra) if not _ok(ra) else 'ok'}, {nb} {_problem(rb) if not _ok(rb) else 'ok'}")
            rig.stop_all()
            continue
        lo = max(ra["t0"], rb["t0"]) + _SETTLE_MS
        hi = min(ra["t1"], rb["t1"]) - 150
        va, vb = mon.speed(0, lo, hi), mon.speed(1, lo, hi)
        _judge_pair(rig, label, va, sa, CLOCKWISE, vb, sb, CLOCKWISE, fails, checks)
        slow = 0 if sa < sb else 1
        fast_end = (rb if slow == 0 else ra)["t1"]
        slow_end = (ra if slow == 0 else rb)["t1"]
        if slow_end - fast_end - 650 >= 500:
            alone = mon.speed(slow, fast_end + 500, slow_end - 150)
            together = va if slow == 0 else vb
            rig.say(f"slow motor {rig.names[slow]}: {_sg(together)} deg/s while both ran, {_sg(alone)} deg/s after the other finished")
            if alone is not None and together is not None and not _close(alone, together, 0.12):
                checks.append(f"{label}: the slow motor changed speed when the other finished ({_sg(together)} to {_sg(alone)} deg/s)")
        await asyncio.sleep_ms(600)
    return _verdict(fails, checks, "two awaited turns at different speeds run at their own speeds")


async def exp4_limit_leak(rig):
    """The leak test. Motor 1 starts a long slow ``turn``. Two seconds later motor 2 starts a fast ``turn``. Does motor 1 change speed?"""
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    mon = rig.mon
    na, nb = rig.names[0], rig.names[1]
    rig.begin(3)
    rig.advance(f"{na}: turn(1800, CLOCKWISE, speed=30) starts")
    slow_task = asyncio.create_task(_timed_turn(rig, 0, 1800, CLOCKWISE, 30))
    try:
        await asyncio.sleep(2.0)
        rig.advance(f"{nb}: turn(1440, CLOCKWISE, speed=90) starts while {na} is still turning")
        rb = await _timed_turn(rig, 1, 1440, CLOCKWISE, 90)
        rig.advance(f"waiting for {na} to finish")
        ra = await slow_task
    finally:
        if not slow_task.done():
            slow_task.cancel()
    if not _ok(ra) or not _ok(rb):
        return "FAIL", f"{na}: {_problem(ra) if not _ok(ra) else 'ok'}; {nb}: {_problem(rb) if not _ok(rb) else 'ok'}"
    v_alone = mon.speed(0, ra["t0"] + _SETTLE_MS, rb["t0"] - 100)
    v_during = mon.speed(0, rb["t0"] + _SETTLE_MS, rb["t1"] - 150)
    v_fast = mon.speed(1, rb["t0"] + _SETTLE_MS, rb["t1"] - 150)
    after = (rb["t1"] + 600, ra["t1"] - 150)
    v_after = mon.speed(0, after[0], after[1]) if after[1] - after[0] >= 500 else None
    rig.say(f"{na}: {_sg(v_alone)} deg/s alone, {_sg(v_during)} while {nb} turns, {_sg(v_after)} after {nb} finished; {nb}: {_sg(v_fast)} deg/s")
    if v_alone is None or v_during is None or v_fast is None:
        return "CHECK", "not enough speed samples in one of the windows"
    if _close(v_during, v_alone, 0.15):
        note = f"{na} kept {_sg(v_alone)} deg/s while {nb} ran at {_sg(v_fast)} deg/s ({abs(v_fast) / abs(v_alone):.1f} times faster)"
        if v_after is not None and not _close(v_after, v_alone, 0.15):
            return "CHECK", f"{note}, but {na} changed to {_sg(v_after)} deg/s after {nb} finished"
        return "PASS", f"a later turn at another speed does not change a running turn: {note}"
    if _close(abs(v_during), abs(v_fast), 0.15):
        return "FAIL", f"the speed limit is shared and takes effect at once: {na} went from {_sg(v_alone)} to {_sg(v_during)} deg/s when {nb} started at {_sg(v_fast)} deg/s"
    return "CHECK", f"{na} changed from {_sg(v_alone)} to {_sg(v_during)} deg/s, which is not {nb}'s {_sg(v_fast)} deg/s either"


async def exp5_raw_per_motor_limit(rig):
    """Raw frames. Is the speed-limit frame (0x77) accepted with a motor number in byte [2], and does a later one leave a running move alone?

    It does not show whether such a limit belongs to that motor alone: it does not (``code_stage4f.py`` P2, hardware note C23).
    """
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    mon = rig.mon
    a, b = rig.motors[0], rig.motors[1]
    na, nb = rig.names[0], rig.names[1]
    rig.begin(3)
    rig.advance(f"limit 60% for port 0; then limit 30% addressed to {na} (port {a._motor_number}) and a 3600 degree move on {na}")
    _raw_limit(a, 0, 60)
    _raw_limit(a, a._motor_number, 30)
    _raw_turn(a, 3600, CLOCKWISE)
    t_a = mon.now()
    await asyncio.sleep(2.0)
    t_b = mon.now()
    rig.advance(f"limit 90% addressed to {nb} (port {b._motor_number}) and a 2160 degree move on {nb}")
    _raw_limit(b, b._motor_number, 90)
    _raw_turn(b, 2160, CLOCKWISE)
    await asyncio.sleep(2.0)
    t_c = mon.now()
    rig.advance("measure")
    v_alone = mon.speed(0, t_a + _SETTLE_MS, t_b - 100)
    v_during = mon.speed(0, t_b + _SETTLE_MS, t_c - 100)
    v_b = mon.speed(1, t_b + _SETTLE_MS, t_c - 100)
    rig.say(f"{na}: {_sg(v_alone)} deg/s alone, {_sg(v_during)} while {nb} runs; {nb}: {_sg(v_b)} deg/s")
    if v_alone is None or v_during is None or v_b is None:
        return "CHECK", "not enough speed samples in one of the windows"
    ratio = abs(v_b) / abs(v_alone)
    if _close(v_during, v_alone, 0.15) and 2.2 <= ratio <= 4.0:
        return "PASS", f"a motor number in the speed-limit frame is accepted, and a running move keeps its speed: {na} {_sg(v_alone)} deg/s kept, {nb} {_sg(v_b)} deg/s ({ratio:.1f} times faster)"
    if _close(v_during, v_alone, 0.15) and _close(v_alone, v_b, 0.15):
        return "INFO", f"a speed-limit frame with a motor number is ignored: both motors ran at {_sg(v_alone)} deg/s, the 60% of port 0"
    if _close(abs(v_during), abs(v_b), 0.20):
        return "INFO", f"a speed-limit frame with a motor number acts on every motor: {na} went from {_sg(v_alone)} to {_sg(v_during)} deg/s"
    return "CHECK", f"unclear: {na} {_sg(v_alone)} then {_sg(v_during)} deg/s, {nb} {_sg(v_b)} deg/s"


async def exp6_raw_port_zero(rig):
    """Raw frames. Does byte [2] = 0 start every motor (opcode 0x60) and stop every motor (opcode 0x5F)?"""
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    mon = rig.mon
    a, b = rig.motors[0], rig.motors[1]
    rig.begin(2)
    expected = 40 * rig.k
    rig.advance("one start frame (0x60, 40% clockwise) addressed to port 0")
    _raw_frame(a, 0, 1, 0x60, 40, 0xF5, 0)
    await asyncio.sleep_ms(_SETTLE_MS)
    t0 = mon.now()
    await asyncio.sleep_ms(_WINDOW_MS)
    t1 = mon.now()
    started = [mon.speed(i, t0, t1) for i in range(len(rig.motors))]
    rig.stop_all()
    rig.say("speeds after the port 0 start: " + ", ".join(f"{rig.names[i]} {_sg(v)} deg/s" for i, v in enumerate(started)) + f" (a motor at 40% would show about {expected:.0f})")
    await asyncio.sleep_ms(700)
    rig.advance("both motors started one by one at 40%, then one stop frame (0x5F) addressed to port 0")
    a.start(40, CLOCKWISE)
    b.start(40, CLOCKWISE)
    await asyncio.sleep_ms(_SETTLE_MS)
    _raw_frame(a, 0, 0, 0x5F, 0, 0xF5, 0)
    await asyncio.sleep_ms(500)
    t2 = mon.now()
    await asyncio.sleep_ms(_WINDOW_MS)
    t3 = mon.now()
    stopped = [mon.speed(i, t2, t3) for i in range(len(rig.motors))]
    rig.say("speeds after the port 0 stop: " + ", ".join(f"{rig.names[i]} {_sg(v)} deg/s" for i, v in enumerate(stopped)))
    moved = sum(1 for v in started if v is not None and abs(v) > 0.3 * expected)
    halted = sum(1 for v in stopped if v is not None and abs(v) < 0.1 * expected)
    count = len(rig.motors)
    summary = f"a start frame for port 0 moved {moved} of {count} motors, a stop frame for port 0 halted {halted} of {count}"
    return ("PASS" if moved == count and halted == count else "INFO"), summary


async def exp7_independence(rig):
    """Stopping one motor leaves the other running, and two ``go_to`` calls at different speeds both arrive."""
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    mon = rig.mon
    a, b = rig.motors[0], rig.motors[1]
    na, nb = rig.names[0], rig.names[1]
    rig.begin(3)
    fails, checks = [], []
    rig.advance(f"start({na}, 30%) and start({nb}, 60%); then stop {na} only")
    token_a = a.start(30, CLOCKWISE)
    token_b = b.start(60, CLOCKWISE)
    await asyncio.sleep_ms(_SETTLE_MS)
    t0 = mon.now()
    await asyncio.sleep_ms(_WINDOW_MS)
    t1 = mon.now()
    a.stop()
    await asyncio.sleep_ms(_SETTLE_MS)
    t2 = mon.now()
    await asyncio.sleep_ms(_WINDOW_MS)
    t3 = mon.now()
    va1, vb1 = mon.speed(0, t0, t1), mon.speed(1, t0, t1)
    va2, vb2 = mon.speed(0, t2, t3), mon.speed(1, t2, t3)
    rig.say(f"{na}: {_sg(va1)} then {_sg(va2)} deg/s after its stop; {nb}: {_sg(vb1)} then {_sg(vb2)} deg/s")
    expired_a, expired_b = token_a.is_expired, token_b.is_expired  # read before ``b.stop()`` expires its token
    rig.say(f"tokens: {na} is_expired={expired_a}, {nb} is_expired={expired_b}")
    b.stop()
    if None in (va1, va2, vb1, vb2):
        fails.append("no speed samples")
    else:
        if abs(va2) > 20:
            fails.append(f"{na} still turns at {_sg(va2)} deg/s after stop()")
        if not _close(vb1, vb2, 0.15):
            fails.append(f"stopping {na} changed {nb} from {_sg(vb1)} to {_sg(vb2)} deg/s")
    if not expired_a:
        fails.append(f"{na}'s token is not expired after stop()")
    if expired_b:
        fails.append(f"{nb}'s token expired when only {na} was stopped")
    await asyncio.sleep_ms(500)
    rig.advance("set_zero on both motors (no movement)")
    await a.set_zero()
    await b.set_zero()
    await asyncio.sleep_ms(300)
    rig.advance(f"gather: {na}.go_to(170, speed=30) with {nb}.go_to(190, speed=80)")
    ra, rb = await asyncio.gather(_timed_goto(rig, 0, 170, SHORTEST, 30), _timed_goto(rig, 1, 190, SHORTEST, 80))
    await asyncio.sleep_ms(400)
    final_a, final_b = await a.angle(), await b.angle()
    time_a, time_b = ra["t1"] - ra["t0"], rb["t1"] - rb["t0"]
    rig.say(f"{na}: ended at {final_a} deg (target 170) after {time_a} ms; {nb}: ended at {final_b} deg (target 190) after {time_b} ms")
    if not _ok(ra) or not _ok(rb):
        fails.append(f"go_to: {na} {_problem(ra) if not _ok(ra) else 'ok'}, {nb} {_problem(rb) if not _ok(rb) else 'ok'}")
    else:
        if abs(_wrap(final_a - 170)) > 6 or abs(_wrap(final_b - 190)) > 6:
            fails.append(f"go_to ended at {final_a} and {final_b} deg instead of 170 and 190")
        if time_a < 1.6 * time_b:
            checks.append(f"go_to at 30% took {time_a} ms and at 80% took {time_b} ms, which is not the expected 2.7 to 1")
    return _verdict(fails, checks, "stop(), tokens and go_to are independent per motor")


async def exp8_single_motor_open_questions(rig):
    """Motor 1 alone: ``go_to`` path byte, ``turn`` in TURNS and SECONDS, ``go_home``, sign of the raw angle count.

    Each answers a TODO in ``planetx/motor.py``. The last step answers which direction makes the motor's angle count negative.
    """
    mon = rig.mon
    motor = rig.motors[0]
    name = rig.names[0]
    rig.begin(9)
    fails, checks = [], []
    rig.advance(f"{name}: set_zero, the current pose becomes 0 (no movement)")
    await motor.set_zero()
    await asyncio.sleep_ms(300)
    cases = (
        (270, SHORTEST, -90, "SHORTEST"),
        (270, CLOCKWISE, 270, "CLOCKWISE"),
        (90, COUNTERCLOCKWISE, -270, "COUNTERCLOCKWISE"),
        (90, SHORTEST, 90, "SHORTEST"),
    )
    for target, direction, expected, label in cases:
        rig.advance(f"go_to({target}, {label}) from 0: expect {_sn(expected)} deg of travel")
        before = mon.travel(0)
        result = await _timed_goto(rig, 0, target, direction, 60)
        await asyncio.sleep_ms(300)
        travel = mon.travel(0) - before
        rig.say(f"go_to({target}, {label}): travelled {_sn(travel)} deg, expected {_sn(expected)}; {'ok' if _ok(result) else _problem(result)}")
        if not _ok(result):
            fails.append(f"go_to({target}, {label}): {_problem(result)}")
        elif abs(travel - expected) > 25:
            fails.append(f"go_to({target}, {label}) travelled {_sn(travel)} deg instead of {_sn(expected)}")
        home = await _timed_goto(rig, 0, 0, SHORTEST, 60)
        await asyncio.sleep_ms(300)
        if not _ok(home):
            fails.append(f"go_to(0) after {label}: {_problem(home)}")
            break
    rig.advance("turn(1, CLOCKWISE, speed=60, unit=TURNS): expect +360 deg")
    before = mon.travel(0)
    result = await _timed_turn(rig, 0, 1, CLOCKWISE, 60, TURNS)
    await asyncio.sleep_ms(300)
    travel = mon.travel(0) - before
    rig.say(f"TURNS: travelled {_sn(travel)} deg; {'ok' if _ok(result) else _problem(result)}")
    if not _ok(result) or abs(travel - 360) > 25:
        fails.append(f"turn(1, unit=TURNS) travelled {_sn(travel)} deg ({'ok' if _ok(result) else _problem(result)})")
    rig.advance("turn(2, CLOCKWISE, speed=30, unit=SECONDS): expect about 2 s")
    before = mon.travel(0)
    result = await _timed_turn(rig, 0, 2, CLOCKWISE, 30, SECONDS)
    await asyncio.sleep_ms(300)
    travel = mon.travel(0) - before
    seconds = (result["t1"] - result["t0"]) / 1000
    rig.say(f"SECONDS: took {seconds:.2f} s, travelled {_sn(travel)} deg (about {2 * 30 * rig.k:.0f} expected); {'ok' if _ok(result) else _problem(result)}")
    if not _ok(result) or not 1.85 <= seconds <= 2.6 or travel < 0.5 * 2 * 30 * rig.k:
        fails.append(f"turn(2, unit=SECONDS) took {seconds:.2f} s and travelled {_sn(travel)} deg ({'ok' if _ok(result) else _problem(result)})")
    rig.advance("go_home after moving to 120 deg: the token completes after about 1 s, the count reads 0, angle() reads home_position()")
    result = await _timed_goto(rig, 0, 120, SHORTEST, 60)
    await asyncio.sleep_ms(300)
    if not _ok(result):
        fails.append(f"go_to(120) before go_home: {_problem(result)}")
    before = await motor.motor_count_tenths()
    student_before = await motor.angle()
    t0 = time.monotonic()
    token = await motor.go_home()
    seconds = time.monotonic() - t0
    await asyncio.sleep_ms(300)
    count, now, home = await motor.motor_count_tenths(), await motor.angle(), motor.home_position()
    zero_note = f"go_home from count {before} (angle() {student_before}): took {seconds:.2f} s, completed {token.was_completed}, count {count}, angle() {now}, home_position() {home}"
    rig.say(zero_note)
    # The student zero stays where it was, so the shaft at home reads the angle of the home, which ``home_position()`` gives (within the 3 degrees of the motor).
    if not token.was_completed or abs(count) > 30 or home is None or abs(_wrap(now - home)) > 3 or not 0.95 <= seconds <= 2.5:
        fails.append(f"go_home: completed {token.was_completed}, count {count}, angle() {now}, home_position() {home}, {seconds:.2f} s")
    # The count is now close to 0, so a short COUNTERCLOCKWISE turn shows which way the count goes below zero, and how the motor sends a negative
    # count: as a 32-bit two's complement number (``0xFFFFFED4`` is -300) or in some other form. ``planetx/motor.py`` assumes the first.
    rig.advance("raw angle count: turn(30, COUNTERCLOCKWISE) from the zero: expect a negative count of about -300 tenths of a degree")
    result = await _timed_turn(rig, 0, 30, COUNTERCLOCKWISE, 30)
    await asyncio.sleep_ms(300)
    await motor._read_into(0x46, motor._read4)
    reply = bytes(motor._read4)
    unsigned = int.from_bytes(reply, "little")
    signed = unsigned - (1 << 32) if unsigned >= (1 << 31) else unsigned
    library_degrees = _normalized_degrees_from_tenths(_firmware_tenths_from(reply))
    hex_reply = " ".join("%02X" % b for b in reply)
    rig.say(f"raw angle reply {hex_reply} = {signed} tenths of a degree; the library reads it as {library_degrees} deg (expected 330)")
    sign_note = "sign not checked: the turn did not finish"
    if not _ok(result):
        fails.append(f"turn(30, COUNTERCLOCKWISE) before the sign check: {_problem(result)}")
    else:
        if abs(signed + 300) <= 60 and abs(library_degrees - 330) <= 6:
            sign_note = "COUNTERCLOCKWISE makes the count negative, sent as 32-bit two's complement, and the library decodes it"
        elif abs(signed - 300) <= 60:
            sign_note = "COUNTERCLOCKWISE makes the count positive: CLOCKWISE is the direction that lowers it, the opposite of motor.py"
            fails.append(sign_note)
        else:
            sign_note = f"the raw angle reply {hex_reply} ({signed} tenths) is not +-300; motor.py expects 32-bit two's complement"
            fails.append(sign_note)
        await _timed_turn(rig, 0, 30, CLOCKWISE, 30)
    rig.say(sign_note)
    verdict, summary = _verdict(fails, checks, "go_to path bytes, TURNS, SECONDS, go_home and the raw count sign behave as documented")
    return verdict, f"{summary}; {zero_note}; {sign_note}"


async def _run_moves(rig, i, moves, repeats):
    """Run ``turn`` calls one after the other on motor ``i``. Stops at the first error. Returns the list of results."""
    results = []
    for _ in range(repeats):
        for amount, direction, speed in moves:
            result = await _timed_turn(rig, i, amount, direction, speed)
            results.append(result)
            rig.tick()
            rig.say(f"{rig.names[i]} turn({amount}, {_short(direction)}, {speed}%): {result['t1'] - result['t0']} ms, {'ok' if _ok(result) else _problem(result)}")
            if not _ok(result):
                return results
    return results


async def exp9_independent_sequences(rig):
    """Two coroutines, one per motor, each runs its own list of ``turn`` calls with different amounts, speeds and directions, back to back."""
    if len(rig.motors) < 2:
        return "CHECK", "needs two motors"
    mon = rig.mon
    moves_a = ((360, CLOCKWISE, 100), (180, COUNTERCLOCKWISE, 40), (90, CLOCKWISE, 70), (720, COUNTERCLOCKWISE, 25), (270, CLOCKWISE, 90))
    moves_b = ((720, COUNTERCLOCKWISE, 30), (360, CLOCKWISE, 90), (1080, CLOCKWISE, 60), (45, COUNTERCLOCKWISE, 100))
    repeats = 2
    rig.begin((len(moves_a) + len(moves_b)) * repeats)
    rig.say(f"{rig.names[0]} runs {len(moves_a)} moves, {rig.names[1]} runs {len(moves_b)} moves, each list {repeats} times, at the same time")
    results_a, results_b = await asyncio.gather(_run_moves(rig, 0, moves_a, repeats), _run_moves(rig, 1, moves_b, repeats))
    await asyncio.sleep_ms(500)
    fails = []
    for i, moves, results in ((0, moves_a, results_a), (1, moves_b, results_b)):
        name = rig.names[i]
        expected_moves = len(moves) * repeats
        bad = [r for r in results if not _ok(r)]
        expected = sum(direction * amount for amount, direction, _ in moves) * repeats
        travel = mon.travel(i)
        rig.say(f"{name}: {len(results)} of {expected_moves} moves ended, travel {_sn(travel)} deg, expected {_sn(expected)} deg")
        if len(results) < expected_moves or bad:
            fails.append(f"{name}: {len(results)} of {expected_moves} moves, first problem: {_problem(bad[0]) if bad else 'none'}")
        elif abs(travel - expected) > 8 * expected_moves:
            fails.append(f"{name} travelled {_sn(travel)} deg instead of {_sn(expected)} (allowed 8 deg per move)")
    if mon.errors[0] or mon.errors[1]:
        rig.say(f"monitor read errors: {mon.errors}, last: {mon.last_error}")
    if fails:
        return "FAIL", "; ".join(fails)
    return "PASS", "both motors ran their own sequences at the same time and travelled the requested total"


async def exp10_move_while_the_shaft_still_turns(rig):
    """A ``turn`` sent while the shaft still turns ends, because the library stops the shaft and waits until it stands still first.

    Without that settle the start read lies a few ms before the move frame, the shaft moves on meanwhile (up to about 6 degrees at top speed),
    and the wait for "read start + amount" never ends (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 6, item 6). Each motor:
    (a) a ``turn`` of 90 degrees that replaces a running ``turn`` of 3 turns at 100 percent, 300 ms after it started; (b) a ``turn`` of 90
    degrees right after ``stop()`` of such a ``turn``; (c) ``stop()`` after 0.5 s of ``start`` at 30 and 100 percent, then ``wait_for_halt()``,
    timed: the coast that a student waits for. Every ``turn`` is bounded in time, so a hang shows as a failure."""
    fails = []
    settle_ms = []
    rig.begin(4 * len(rig.motors))
    for i, motor in enumerate(rig.motors):
        name = rig.names[i]
        sign = CLOCKWISE if i % 2 == 0 else COUNTERCLOCKWISE
        for case in ("replace", "after stop"):
            rig.advance(f"{name}: turn(3, TURNS, speed=100), after 300 ms {'stop(), then ' if case == 'after stop' else ''}turn(90, speed=50)")
            first = asyncio.create_task(_timed_turn(rig, i, 3, sign, 100, TURNS))
            await asyncio.sleep_ms(300)
            if case == "after stop":
                motor.stop()
            result = await _timed_turn(rig, i, 90, -sign, 50)
            await first
            await asyncio.sleep_ms(300)
            at_end = await motor.motor_count_tenths()
            await asyncio.sleep_ms(300)
            later = await motor.motor_count_tenths()
            took = result["t1"] - result["t0"]
            rig.say(f"{name} {case}: {'ok' if _ok(result) else _problem(result)}, the 90 degree turn took {took} ms, "
                    f"drift after it {later - at_end} tenths")
            if not _ok(result):
                fails.append(f"{name} {case}: {_problem(result)}")
            sign = -sign
        for speed in (30, 100):
            rig.advance(f"{name}: start({speed}), 0.5 s, stop(), wait_for_halt()")
            motor.start(speed, sign)
            await asyncio.sleep_ms(500)
            motor.stop()
            t0 = time.monotonic()
            still = await motor.wait_for_halt(1000)
            waited = int((time.monotonic() - t0) * 1000)
            settle_ms.append(waited)
            rig.say(f"{name} stop at {speed}%: {'still' if still else 'NOT still'} after {waited} ms")
            if not still:
                fails.append(f"{name}: not still within 1 s after a stop at {speed}%")
            sign = -sign
    rig.say(f"settle times after a stop (includes the 20 ms quiet window): {settle_ms} ms")
    if fails:
        return "FAIL", "; ".join(fails)
    return "PASS", f"every move after a running move or a stop ended; settle after a stop {min(settle_ms)} to {max(settle_ms)} ms"


def _allow_low_speeds():
    """Let ``start`` and ``turn`` take speeds 1 to 7 too, below the library's lowest speed (``_MIN_SPEED`` in ``lib/planetx/motor.py``), for
    the low-speed experiments that measured where that limit lies. Returns the function that puts the library's check back."""
    from planetx import motor

    library_check = motor._ensure_valid_speed

    def check_0_to_100(speed):
        if type(speed) is not int or speed < 0 or speed > 100:
            library_check(speed)

    motor._ensure_valid_speed = check_0_to_100

    def restore():
        motor._ensure_valid_speed = library_check

    return restore


_E11_SPEEDS = (1, 2, 4, 7, 11)  # percent
_E11_SPIN_UP_MS = 500  # after ``start``, before the trace of the driven shaft
_E11_TRACE_MS = 1000  # each trace: the driven shaft, then the shaft after the stop
_E11_LATE_MS = 1000  # after the second trace, one more read: does the count still move?
_E11_PER_LINE = 16  # samples per TRACE line


async def _e11_trace(motor, duration_ms):
    """Read the raw count back to back for ``duration_ms``: a list of (microseconds since the trace began, count in tenths of a degree)."""
    samples = []
    t0 = time.monotonic_ns()
    while True:
        count = await motor.motor_count_tenths()
        t = (time.monotonic_ns() - t0) // 1000
        samples.append((t, count))
        if t >= duration_ms * 1000:
            return samples


def _e11_still_rule(samples, tenths=2, quiet_ms=20):
    """When the library's stillness rule (``_read_until_still`` in ``lib/planetx/motor.py``) would say "still" on this trace: ``(t, count)``
    of that read, or ``None``. The rule: the count has stayed within ``tenths`` of the count at the start of the quiet stretch for at least
    ``quiet_ms``; a read further away starts a new quiet stretch at itself."""
    anchor_t, anchor_count = samples[0]
    for t, count in samples[1:]:
        if abs(count - anchor_count) > tenths:
            anchor_t, anchor_count = t, count
        elif t - anchor_t >= quiet_ms * 1000:
            return t, count
    return None


def _e11_stats(samples):
    """Numbers of one trace: travel (tenths), share of equal neighbour counts, the longest stretch with no change (ms), the time of the last
    change (ms), the time from which the count stays within 2 tenths of its last value (ms)."""
    first, last = samples[0][1], samples[-1][1]
    equal = sum(1 for i in range(1, len(samples)) if samples[i][1] == samples[i - 1][1])
    longest = 0
    flat_since = samples[0][0]
    last_change = 0
    for i in range(1, len(samples)):
        t, count = samples[i]
        if count != samples[i - 1][1]:
            flat_since = t
            last_change = t
        longest = max(longest, t - flat_since)
    settled = 0
    for t, count in samples:
        if abs(count - last) > 2:
            settled = t
    return {
        "travel": last - first,
        "equal": equal / max(1, len(samples) - 1),
        "longest_flat_ms": longest / 1000,
        "last_change_ms": last_change / 1000,
        "settled_ms": settled / 1000,
    }


def _e11_print_trace(rig, label, samples):
    """``TRACE`` lines: ``ms:tenths`` per read, the count relative to the trace's first read."""
    base = samples[0][1]
    for i in range(0, len(samples), _E11_PER_LINE):
        part = samples[i:i + _E11_PER_LINE]
        print(f"TRACE E11 {label}: " + " ".join(f"{t / 1000:.1f}:{count - base}" for t, count in part))


async def exp11_low_speed_coast(rig):
    """Data for the stillness rule at low speed. Each motor and speed: ``start``, 0.5 s, a 1 s trace of the count read back to back while the
    shaft is driven, ``stop()``, a 1 s trace while it coasts, and one more read 1 s later. Prints the raw traces (``TRACE`` lines) and, per
    trace, what the library's rule would say. Informative only: the rule's thresholds are chosen from these data."""
    rig.mon.stop()  # the background monitor's reads would interleave with the traces
    restore = _allow_low_speeds()
    try:
        return await _e11_run(rig)
    finally:
        restore()


async def _e11_run(rig):
    rig.begin(len(rig.motors) * len(_E11_SPEEDS))
    false_still = []
    missed = []
    for i, motor in enumerate(rig.motors):
        name = rig.names[i]
        sign = CLOCKWISE
        for speed in _E11_SPEEDS:
            rig.advance(f"{name}: start({speed}), traces while driven and after the stop")
            motor.start(speed, sign)
            await asyncio.sleep_ms(_E11_SPIN_UP_MS)
            driven = await _e11_trace(motor, _E11_TRACE_MS)
            motor.stop()
            coast = await _e11_trace(motor, _E11_TRACE_MS)
            await asyncio.sleep_ms(_E11_LATE_MS)
            late = await motor.motor_count_tenths()
            d = _e11_stats(driven)
            c = _e11_stats(coast)
            rule_driven = _e11_still_rule(driven)
            rule_coast = _e11_still_rule(coast)
            label = f"{name} {speed}%"
            rig.say(f"{label} driven: {len(driven)} reads, {d['travel'] / 10 / (_E11_TRACE_MS / 1000):+.1f} deg/s, equal neighbours "
                    f"{d['equal'] * 100:.0f}%, longest flat {d['longest_flat_ms']:.0f} ms, rule: "
                    + ("never still" if rule_driven is None else f"STILL at {rule_driven[0] / 1000:.0f} ms"))
            _e11_print_trace(rig, f"{label} driven", driven)
            if rule_coast is None:
                rule_text = "never still"
                missed_tenths = None
            else:
                missed_tenths = late - rule_coast[1]
                rule_text = f"still at {rule_coast[0] / 1000:.0f} ms, the count moved {missed_tenths} tenths after that"
            rig.say(f"{label} after the stop: coast {c['travel']} tenths, last change at {c['last_change_ms']:.0f} ms, within 2 tenths of "
                    f"the end from {c['settled_ms']:.0f} ms, {late - coast[-1][1]} tenths more 1 s later; rule: {rule_text}")
            _e11_print_trace(rig, f"{label} stop", coast)
            if rule_driven is not None:
                false_still.append(f"{label}")
            if missed_tenths is not None and abs(missed_tenths) > 2:
                missed.append(f"{label}: {missed_tenths} tenths")
            sign = -sign
    return "INFO", (f"the rule took a driven shaft for still at: {', '.join(false_still) or 'none'}; it missed more than 2 tenths after "
                    f"a stop at: {', '.join(missed) or 'none'}")


_E12_EMPTY_PORTS = (Nezha2.M1, Nezha2.M2)  # no motor plugged in on the rig


async def _e12_timed(call):
    """Await ``call``; returns (milliseconds, what happened: "MotorError: ...", "completed", or another error), bounded by 5 s."""
    t0 = supervisor.ticks_ms()
    try:
        token = await asyncio.wait_for(call, 5)
        outcome = "completed" if token.was_completed else f"was_completed={token.was_completed}, is_expired={token.is_expired}"
    except MotorError as error:
        outcome = f"MotorError: {error}"
    except asyncio.TimeoutError:
        outcome = "no end within 5 s"
    except Exception as error:  # noqa: BLE001
        outcome = f"{type(error).__name__}: {error}"
    return _since(t0), outcome


async def exp12_shaft_does_not_start(rig):
    """A ``turn`` or ``go_to`` whose shaft does not start to turn stops the motor and raises ``MotorError`` after about half a second
    (``_START_LIMIT_MS`` in ``lib/planetx/motor.py``): on the empty ports M1 and M2 (the count stays 0 there, hardware note C12). And a speed
    below the lowest one (``_MIN_SPEED``, 8 percent) raises ``ValueError`` before anything is sent. PASS when both empty ports raise
    ``MotorError`` within 0.4 to 1.5 s and ``start(7)`` and ``turn(30, speed=7)`` raise ``ValueError`` on both motors."""
    fails = []
    rig.begin(2 * len(_E12_EMPTY_PORTS) + len(rig.motors))
    for port in _E12_EMPTY_PORTS:
        motor = PlanetXSmartMotor(port=port)
        try:
            for label, call in (("turn(90, speed=50)", motor.turn(90, CLOCKWISE, speed=50)), ("go_to(180)", motor.go_to(180))):
                rig.advance(f"empty port M{motor._motor_number}: {label}")
                took, outcome = await _e12_timed(call)
                rig.say(f"empty port M{motor._motor_number} {label}: {outcome} after {took} ms")
                if not (outcome.startswith("MotorError") and 400 <= took <= 1500):
                    fails.append(f"M{motor._motor_number} {label}: {outcome} after {took} ms")
        finally:
            motor.deinit()
    for i, motor in enumerate(rig.motors):
        name = rig.names[i]
        rig.advance(f"{name}: start(7) and turn(30, speed=7), below the lowest speed")
        try:
            motor.start(7, CLOCKWISE)
            fails.append(f"{name} start(7): no ValueError")
        except ValueError as error:
            rig.say(f"{name} start(7): ValueError: {error}")
        try:
            await motor.turn(30, CLOCKWISE, speed=7)
            fails.append(f"{name} turn(30, speed=7): no ValueError")
        except ValueError as error:
            rig.say(f"{name} turn(30, speed=7): ValueError: {error}")
    if fails:
        return "FAIL", "; ".join(fails)
    return "PASS", "a move on an empty port stops and raises MotorError after about half a second; speed 7 raises ValueError"


_E13_SPEEDS = (5, 6, 7, 8)  # percent (Alex: 4 percent and less are too unreliable to consider)
_E13_STARTS = 50  # per motor and speed
_E13_TIMEOUT_MS = 2000  # a shaft that has not moved by then counts as not started
_E13_RUN_MS = 300  # how long a started shaft runs before the stop
_E13_MOVED_TENTHS = 10  # moved: the count is more than 1 degree away from the count before the start
_E13_LATE_MS = 300  # a start that took longer than this counts as late in the summary


async def _e13_one_start(motor, speed, direction):
    """``start`` the motor and read its count back to back until it has moved more than 1 degree or 2 s have passed; then stop it and wait
    until it stands still. Returns the milliseconds from the start frame to the first read that saw the move, or ``None``: not started."""
    before = await motor.motor_count_tenths()
    motor.start(speed, direction)
    t0 = time.monotonic_ns()
    delay = None
    while True:
        count = await motor.motor_count_tenths()
        elapsed = (time.monotonic_ns() - t0) // 1_000_000
        if abs(count - before) > _E13_MOVED_TENTHS:
            delay = elapsed
            break
        if elapsed >= _E13_TIMEOUT_MS:
            break
    if delay is not None:
        await asyncio.sleep_ms(_E13_RUN_MS)
    motor.stop()
    await motor.wait_for_halt(1000)
    return delay


def _e13_summary(delays):
    """``(not started, late, median ms of the started ones)`` for a list of delays (``None`` = not started)."""
    started = sorted(d for d in delays if d is not None)
    late = sum(1 for d in started if d > _E13_LATE_MS)
    median = started[len(started) // 2] if started else None
    return len(delays) - len(started), late, median


async def exp13_start_delay(rig):
    """From which speed on does ``start`` turn a shaft reliably? Per speed, ``_E13_STARTS`` rounds; in each, both motors start at once (the
    direction alternates between rounds), each is read back to back until its shaft moved 1 degree (the delay) or 2 s passed (not started),
    runs 0.3 s, stops and comes to rest. Prints a ``DELAYS`` line per motor and speed (ms per start, ``-`` = not started) and a summary.
    Informative: the lowest speed for the library is chosen from these data (experiment log section 6, item 11)."""
    rig.mon.stop()  # the background monitor's reads would slow the back-to-back reads
    restore = _allow_low_speeds()
    try:
        return await _e13_run(rig)
    finally:
        restore()


async def _e13_run(rig):
    rig.begin(len(_E13_SPEEDS))
    lines = []
    for speed in _E13_SPEEDS:
        rig.advance(f"{_E13_STARTS} starts of both motors at {speed}%")
        delays = [[] for _ in rig.motors]
        for n in range(_E13_STARTS):
            direction = CLOCKWISE if n % 2 == 0 else COUNTERCLOCKWISE
            results = await asyncio.gather(*(_e13_one_start(motor, speed, direction) for motor in rig.motors))
            for i, delay in enumerate(results):
                delays[i].append(delay)
        for i, name in enumerate(rig.names):
            missing, late, median = _e13_summary(delays[i])
            print(f"DELAYS E13 {name} {speed}%: " + ",".join("-" if d is None else str(d) for d in delays[i]))
            rig.say(f"{name} {speed}%: not started {missing} of {_E13_STARTS}, late (over {_E13_LATE_MS} ms) {late}, median delay {median} ms")
            lines.append(f"{name} {speed}% {missing}/{late}")
    return "INFO", "not started / late per motor and speed: " + ", ".join(lines)


_E14_STOP_FIRST_MS = 60  # a timed turn after a running start must take at least this much longer than one from rest (the board's settle: 109 to 184 ms)


async def _timed_ms(awaitable):
    """Await ``awaitable``; returns ``(its result, milliseconds it took)``."""
    t0 = time.monotonic_ns()
    result = await awaitable
    return result, (time.monotonic_ns() - t0) // 1_000_000


async def exp14_command_paths(rig):
    """The command paths of ``lib/planetx/motor.py`` that the other experiments do not reach. Five steps (on both motors unless noted):
    1. ``go_home`` runs in a task: during the drive home ``start`` of that motor raises ``MotorError`` (and does not expire ``go_home``'s token),
       ``start`` of the other motor goes out; after ``go_home`` ``start`` works again.
    2. ``stop()`` stops a running ``start``, and the shaft then stands still.
    3. ``turn(0)`` in DEGREES, TURNS and SECONDS completes at once and sends nothing; a shaft that was turning keeps turning.
    4. A timed ``turn`` (SECONDS) after a running ``start`` takes longer than one from rest (it stops the shaft first and waits for stillness),
       and on the empty port M1 it stops the motor and raises ``MotorError`` after about half a second (the start check of ``_wait_turned``).
    5. ``go_to(0, direction)`` with the shaft 0.2 degrees to either side of the target completes at once without turning, for ``CLOCKWISE``,
       ``COUNTERCLOCKWISE`` and ``SHORTEST``.
    PASS when every check holds."""
    rig.mon.stop()  # the background monitor's reads would add to the timings
    fails = []
    a, b = rig.motors[0], rig.motors[1]
    na, nb = rig.names[0], rig.names[1]
    rig.begin(5)

    rig.advance(f"{na}: go_home in a task; {na}.start during the drive home, {nb}.start meanwhile")
    home = asyncio.create_task(a.go_home())
    for _ in range(100):  # until the controller holds the motor: the go-home frame is out (the hold lasts at least 1 s)
        if a._controller.is_homing(a._motor_number):
            break
        await asyncio.sleep_ms(10)
    await asyncio.sleep_ms(100)
    try:
        a.start(30, CLOCKWISE)
        fails.append(f"{na} start during go_home: no MotorError")
    except MotorError as error:
        rig.say(f"{na} start during go_home: MotorError: {error}")
        if "driving home" not in str(error):
            fails.append(f"{na} start during go_home: unexpected message: {error}")
    before = await b.motor_count_tenths()
    b.start(30, CLOCKWISE)
    await asyncio.sleep_ms(300)
    moved = await b.motor_count_tenths() - before
    b.stop()
    await b.wait_for_halt(1000)
    rig.say(f"{nb} start during the drive home of {na}: moved {moved} tenths")
    if moved < 100:
        fails.append(f"{nb} start during the drive home of {na}: moved only {moved} tenths")
    token = await asyncio.wait_for(home, 5)
    rig.say(f"{na} go_home: completed={token.was_completed}, expired={token.is_expired}")
    if not token.was_completed or token.is_expired:
        fails.append(f"{na} go_home: completed={token.was_completed}, expired={token.is_expired}")
    before = await a.motor_count_tenths()
    a.start(30, CLOCKWISE)
    await asyncio.sleep_ms(300)
    moved = await a.motor_count_tenths() - before
    a.stop()
    await a.wait_for_halt(1000)
    rig.say(f"{na} start after go_home: moved {moved} tenths")
    if moved < 100:
        fails.append(f"{na} start after go_home: moved only {moved} tenths")

    rig.advance("stop() after a running start, both motors")
    for motor, name in zip(rig.motors, rig.names):
        before = await motor.motor_count_tenths()
        motor.start(50, CLOCKWISE)
        await asyncio.sleep_ms(500)
        running = await motor.motor_count_tenths()
        motor.stop()
        still = await motor.wait_for_halt(1000)
        after = await motor.motor_count_tenths()
        await asyncio.sleep_ms(300)
        later = await motor.motor_count_tenths()
        rig.say(f"{name} stop(): turned {running - before} tenths in 0.5 s, still={still}, drift after the stop {later - after} tenths")
        if running - before < 300:
            fails.append(f"{name} start(50) turned only {running - before} tenths in 0.5 s")
        if not still or abs(later - after) > 5:
            fails.append(f"{name} stop(): still={still}, count moved {later - after} tenths afterwards")

    rig.advance("turn(0) in DEGREES, TURNS and SECONDS, then with a turning shaft, both motors")
    for motor, name in zip(rig.motors, rig.names):
        count = await motor.motor_count_tenths()
        for unit, label in ((DEGREES, "DEGREES"), (TURNS, "TURNS"), (SECONDS, "SECONDS")):
            token, took = await _timed_ms(motor.turn(0, COUNTERCLOCKWISE, unit=unit))
            rig.say(f"{name} turn(0, unit={label}): completed={token.was_completed}, expired={token.is_expired}, {took} ms")
            if not token.was_completed or token.is_expired or took > 100:
                fails.append(f"{name} turn(0, unit={label}): completed={token.was_completed}, expired={token.is_expired}, {took} ms")
        drift = await motor.motor_count_tenths() - count
        if abs(drift) > 5:
            fails.append(f"{name} turn(0): the count moved {drift} tenths")
        motor.start(30, CLOCKWISE)
        await asyncio.sleep_ms(300)
        first = await motor.motor_count_tenths()
        await motor.turn(0, CLOCKWISE)
        await asyncio.sleep_ms(200)
        second = await motor.motor_count_tenths()
        rig.say(f"{name} turn(0) while the shaft turns: the count moved {second - first} tenths in 0.2 s afterwards")
        if second - first < 100:
            fails.append(f"{name} turn(0) stopped a turning shaft (moved {second - first} tenths in 0.2 s)")
        motor.stop()
        await motor.wait_for_halt(1000)

    rig.advance(f"{na}: a timed turn from rest and after a running start; the empty port M1")
    await a.turn(30, CLOCKWISE, speed=50)  # an arrived move: the shaft counts as at rest
    await asyncio.sleep_ms(400)  # longer than the library's wait for stillness after an arrival (300 ms): a start from rest reads once
    _, from_rest = await _timed_ms(a.turn(1, CLOCKWISE, speed=30, unit=SECONDS))
    await a.turn(30, COUNTERCLOCKWISE, speed=50)
    a.start(50, CLOCKWISE)
    await asyncio.sleep_ms(300)
    token, after_start = await _timed_ms(a.turn(1, COUNTERCLOCKWISE, speed=30, unit=SECONDS))
    await a.wait_for_halt(1000)
    rig.say(f"{na} turn(1, SECONDS): {from_rest} ms from rest, {after_start} ms after a running start (completed={token.was_completed})")
    if not 950 <= from_rest <= 1300:
        fails.append(f"{na} timed turn from rest took {from_rest} ms")
    if after_start - from_rest < _E14_STOP_FIRST_MS or not token.was_completed:
        fails.append(f"{na} timed turn after a running start took {after_start} ms (from rest {from_rest}), completed={token.was_completed}")
    empty = PlanetXSmartMotor(port=Nezha2.M1)
    try:
        took, outcome = await _e12_timed(empty.turn(1, CLOCKWISE, speed=30, unit=SECONDS))
        rig.say(f"empty port M1 turn(1, SECONDS): {outcome}, {took} ms")
        if not outcome.startswith("MotorError") or not 400 <= took <= 1500:
            fails.append(f"empty port M1 timed turn: {outcome}, {took} ms (expected a MotorError after about 500 ms)")
    finally:
        empty.deinit()

    rig.advance("go_to(0, direction) with the shaft 0.2 degrees from its target, both sides, both motors")
    for motor, name in zip(rig.motors, rig.names):
        await motor.set_zero()
        saved = motor._zero_offset
        for shift in (-2, 2):  # tenths of a degree: the target lies this far from the shaft, in the motor's reference frame
            for direction, label in ((CLOCKWISE, "CLOCKWISE"), (COUNTERCLOCKWISE, "COUNTERCLOCKWISE"), (SHORTEST, "SHORTEST")):
                here = await motor.motor_count_tenths()
                motor._zero_offset = (here + shift) % 3600  # a ``const`` of ``planetx.motor`` is not importable on the board
                token, took = await _timed_ms(motor.go_to(0, direction, speed=50))
                drift = await motor.motor_count_tenths() - here
                rig.say(f"{name} go_to(0, {label}), target {shift:+d} tenths away: completed={token.was_completed}, {took} ms, the count moved {drift} tenths")
                if not token.was_completed or token.is_expired or took > 400 or abs(drift) > 10:
                    fails.append(f"{name} go_to(0, {label}) with the target {shift:+d} tenths away: completed={token.was_completed}, {took} ms, moved {drift}")
        motor._zero_offset = saved

    if fails:
        return "FAIL", "; ".join(fails)
    return "PASS", "start during go_home raises, stop() stops, turn(0) does nothing, a timed turn stops first, go_to next to its target does not turn"


_E15_REPEATS = 10  # transitions per block: a short fast turn, then at once a long slow one in the same direction
_E15_SHORT = (45, 100)  # degrees and percent of the short fast turn (the last move of E9's list for M4)
_E15_LONG = (720, 30)  # degrees and percent of the long slow turn (the first move of that list)
_E15_LIMIT_S = 6  # a long turn takes about 2.7 s; one that has not ended after this counts as hung
_E15_TAIL = 8  # counts printed from the end of a hung turn's wait


class _TurnRecorder:
    """Wraps three methods of one motor object for the length of E15 (``lib/planetx/motor.py`` stays unchanged): ``motor_count_tenths``
    (each count with its time in ms since ``t0``), ``_wait_turned`` (each wait's start count and target) and ``_halt_and_read_tenths`` (how long
    each call took, in ``last_halt_ms``: the time a turn spends before its move frame). ``waits`` holds one entry per wait, the last four,
    oldest first: ``[start, target, counts]`` with ``counts`` the ``(ms, count)`` read during that wait; ``started`` counts all waits.
    ``restore`` removes the wrappers."""

    def __init__(self, motor, t0):
        self.motor = motor
        self.t0 = t0
        self.waits = []
        self.started = 0
        self.last_halt_ms = 0
        self._counts = None  # the counts list of the wait in progress, or None between waits
        self._read = motor.motor_count_tenths
        self._wait = motor._wait_turned
        self._halt = motor._halt_and_read_tenths
        motor.motor_count_tenths = self._traced_read
        motor._wait_turned = self._traced_wait
        motor._halt_and_read_tenths = self._traced_halt

    async def _traced_read(self):
        count = await self._read()
        if self._counts is not None:
            self._counts.append((_since(self.t0), count))
        return count

    async def _traced_wait(self, token, start, target):
        if len(self.waits) >= 4:
            self.waits.pop(0)
        self._counts = []
        self.waits.append([start, target, self._counts])
        self.started += 1
        try:
            await self._wait(token, start, target)
        finally:
            self._counts = None

    async def _traced_halt(self, token):
        began = supervisor.ticks_ms()
        try:
            return await self._halt(token)
        finally:
            self.last_halt_ms = _since(began)

    def restore(self):
        del self.motor.motor_count_tenths
        del self.motor._wait_turned
        del self.motor._halt_and_read_tenths


def _longest_still_then_moving(counts):
    """The longest time in ms that the counts ``(ms, count)`` of one wait stayed within 2 tenths of a stretch's first count and then moved on: the
    longest pause of the shaft inside a move (a stretch at the end of the list is not followed by movement and does not count)."""
    longest = 0
    if not counts:
        return longest
    first_ms = last_ms = counts[0][0]
    first_count = counts[0][1]
    for ms, count in counts[1:]:
        if abs(count - first_count) <= 2:
            last_ms = ms
        else:
            if last_ms - first_ms > longest:
                longest = last_ms - first_ms
            first_ms = last_ms = ms
            first_count = count
    return longest


async def _e15_long_after_short(rig, i, recorder, direction, number):
    """One transition on motor ``i``: the short fast turn, then at once the long slow one. Prints one line and returns an error text or None.

    The end count ``E``, read 300 ms after the long turn, minus the long turn's target ``T`` is how far the shaft stood from the start count
    the library read (a relative move ends at the true start plus the amount). The short turn's last count in its wait is its arrival count."""
    name = rig.names[i]
    motor = rig.motors[i]
    short = await _timed_turn(rig, i, _E15_SHORT[0], direction, _E15_SHORT[1])
    if not _ok(short) or not recorder.waits:
        return f"{name} #{number}: the short turn: {_problem(short)}"
    arrival = recorder.waits[-1][2][-1][1] if recorder.waits[-1][2] else None
    count_before = recorder.started
    t0 = rig.mon.now()
    error = None
    try:
        await asyncio.wait_for(motor.turn(_E15_LONG[0], direction, speed=_E15_LONG[1]), _E15_LIMIT_S)
    except asyncio.TimeoutError:
        error = f"did not end within {_E15_LIMIT_S} s"
    except Exception as exc:  # noqa: BLE001
        error = f"{type(exc).__name__}: {exc}"
    took = rig.mon.now() - t0
    if error is not None:
        motor.stop()
        await motor.wait_for_halt(1000)
    await asyncio.sleep_ms(300)
    end = await motor.motor_count_tenths()
    if recorder.started == count_before:
        return f"{name} #{number}: the long turn sent no wait ({error})"
    start, target, counts = recorder.waits[-1]
    by_stillness = bool(counts) and abs(counts[-1][1] - target) > 30  # a wait that ends by arrival ends within 30 tenths of its target
    rig.say(
        f"{name} {_short(direction)} #{number}: short arrived at {arrival}, long: start {start} ({_sn(start - arrival) if arrival is not None else '?'} "
        f"after the arrival), target {target}, end {end}, end - target {_sn(end - target)} tenths, start read waited {recorder.last_halt_ms} ms, "
        f"ended by {'the stillness exit' if by_stillness else 'arrival'}, longest pause inside the move {_longest_still_then_moving(counts)} ms, "
        f"{took} ms, {'ok' if error is None else error}"
    )
    if error is not None:
        tail = " ".join(f"{ms}:{count}" for ms, count in counts[-_E15_TAIL:])
        rig.say(f"{name} #{number} last counts of the wait (ms since the experiment's start:count): {tail}")
        return f"{name} {_short(direction)} #{number}: {error}, end - target {_sn(end - target)} tenths"
    if by_stillness:
        return f"{name} {_short(direction)} #{number}: ended by the stillness exit, end - target {_sn(end - target)} tenths"
    return None


async def exp15_long_turn_after_a_short_fast_one(rig):
    """The transition that failed in E9 on V 1.0.3 (run 41): ``turn(720, speed=30)`` right after ``turn(45, speed=100)`` in the same direction.

    Part 1, per motor and direction, a block of ``_E15_REPEATS`` transitions, each printing the short turn's arrival count, the long turn's
    start count, target and end count (300 ms after it), how long its start read waited (the library waits for stillness after a recent
    arrival), whether its wait ended by arrival or by the stillness exit, and the longest pause of the shaft inside the move. A spread turn of
    one turn plus 30 to 330 degrees comes before each block. Part 2: E9's two move lists once more, both motors at the same time, with the same
    recording; a move that does not end prints the counts of its wait. Three methods of each motor object are wrapped for the length of the
    experiment (``_TurnRecorder``); the library is unchanged. PASS when every turn ends by arrival; the lines with ``end - target`` are the
    data either way."""
    fails = []
    t0 = supervisor.ticks_ms()
    recorders = [_TurnRecorder(motor, t0) for motor in rig.motors]
    rig.begin(2 * len(rig.motors) + 1)
    try:
        for i in range(len(rig.motors)):
            for direction in (CLOCKWISE, COUNTERCLOCKWISE):
                spread = 360 + random.randrange(30, 331)
                rig.advance(f"{rig.names[i]}: spread turn of {spread} degrees, then {_E15_REPEATS} transitions {_short(direction)}")
                result = await _timed_turn(rig, i, spread, -direction, 60)
                if not _ok(result):
                    fails.append(f"{rig.names[i]} spread turn: {_problem(result)}")
                    continue
                await asyncio.sleep_ms(300)
                for number in range(1, _E15_REPEATS + 1):
                    problem = await _e15_long_after_short(rig, i, recorders[i], direction, number)
                    if problem is not None:
                        fails.append(problem)
        rig.advance("E9's two move lists once more, both motors at the same time")
        moves_a = ((360, CLOCKWISE, 100), (180, COUNTERCLOCKWISE, 40), (90, CLOCKWISE, 70), (720, COUNTERCLOCKWISE, 25), (270, CLOCKWISE, 90))
        moves_b = ((720, COUNTERCLOCKWISE, 30), (360, CLOCKWISE, 90), (1080, CLOCKWISE, 60), (45, COUNTERCLOCKWISE, 100))
        results = await asyncio.gather(_run_moves(rig, 0, moves_a, 2), _run_moves(rig, 1, moves_b, 2))
        for i, moves in ((0, moves_a), (1, moves_b)):
            if len(results[i]) < 2 * len(moves) or not all(_ok(r) for r in results[i]):
                start, target, counts = recorders[i].waits[-1]
                tail = " ".join(f"{ms}:{count}" for ms, count in counts[-_E15_TAIL:])
                rig.motors[i].stop()
                await rig.motors[i].wait_for_halt(1000)
                end = await rig.motors[i].motor_count_tenths()
                rig.say(
                    f"{rig.names[i]} E9 lists: a move did not end: start {start}, target {target}, end {end}, "
                    f"end - target {_sn(end - target)}; last counts {tail}"
                )
                fails.append(f"{rig.names[i]} E9 lists: {len(results[i])} of {2 * len(moves)} moves ended")
    finally:
        for recorder in recorders:
            recorder.restore()
    if fails:
        return "FAIL", f"{len(fails)} problems, first: {fails[0]}"
    return "PASS", f"every turn ended: {2 * len(rig.motors) * _E15_REPEATS} transitions and E9's lists"


EXPERIMENTS = (
    ("rest readings, one small turn per motor", exp0_rest_and_presence),
    ("start at 20/50/100 percent, one motor at a time", exp1_start_calibration),
    ("both motors: start at different speeds", exp2_start_two_speeds),
    ("both motors: turn at different speeds with gather", exp3_turn_two_speeds),
    ("leak test: a fast turn starts while a slow turn runs", exp4_limit_leak),
    ("raw frames: speed limit with a motor number", exp5_raw_per_motor_limit),
    ("raw frames: port 0 as all motors", exp6_raw_port_zero),
    ("stop one motor, go_to on both", exp7_independence),
    ("one motor: go_to path byte, TURNS, SECONDS, go_home, raw count sign", exp8_single_motor_open_questions),
    ("independent turn sequences on both motors", exp9_independent_sequences),
    ("a move while the shaft still turns; wait_for_halt", exp10_move_while_the_shaft_still_turns),
    ("low speeds: the count while driven and after a stop", exp11_low_speed_coast),
    ("a move whose shaft does not start: empty ports; speed 7", exp12_shaft_does_not_start),
    ("start delay: 50 starts per motor at 5 to 8 percent", exp13_start_delay),
    ("command paths: start during go_home, stop(), turn(0), timed turn, go_to next to its target", exp14_command_paths),
    ("a long slow turn right after a short fast one, recorded (E9 on V 1.0.3)", exp15_long_turn_after_a_short_fast_one),
)


# ----------------------------------------------------------------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------------------------------------------------------------


async def _print_driver_version(motor):
    """Print the firmware version of the Nezha motor controller (opcode ``0x88``, a 3-byte reply such as ``01 00 03``), for the record."""
    request = bytearray(8)
    _fill(request, 0, 0, 0x88, 0, 0, 0)
    reply = bytearray(3)
    try:
        await motor._controller.read(request, reply, motor._settle_ms, False)
    except Exception as error:  # noqa: BLE001
        print(f"Nezha motor controller firmware version: not read ({type(error).__name__}: {error})")
        return
    raw = " ".join(f"{byte:02X}" for byte in reply)
    print(f"Nezha motor controller firmware version: V {reply[0]}.{reply[1]}.{reply[2]} (raw {raw})")


async def _wait_for_button_c(rig, pressed, index):
    """Before experiment ``index`` of an autorun: scroll ``"<index> - press C"`` until ``pressed[0]`` is True (button C sets it)."""
    pressed[0] = False
    print(f"WAIT: E{index} starts when button C (blue) is pressed")
    scroll = asyncio.create_task(rig.d.scroll_string(f"{index} - press C", leds.CYAN, loop=True))
    while not pressed[0]:
        await asyncio.sleep_ms(50)
    rig.d.clear()  # takes the display over, which ends the scroll
    await scroll
    print(f"button C pressed: E{index} starts")


async def main():
    motors = [PlanetXSmartMotor(port=port) for port in _MOTOR_PORTS]
    print("I2C devices that answer on the Nezha2 bus:", [hex(address) for address in Nezha2.I2C.scan()], "(0x10 is the motor controller)")
    await _print_driver_version(motors[0])
    ring = RainbowRing(port=_RING_PORT) if _USE_RING else None
    d = display.OnboardLedMatrix()
    d.set_brightness(_BRIGHTNESS)
    d.clear()
    if ring is not None:
        ring.clear()

    rig = Rig(motors, ring)
    buttons_ab = OnboardButtons()
    buttons_cd = PlanetXButtonSensor(port=_BUTTON_PORT)
    stop_button = buttons_cd.button_d  # red
    go_button = buttons_cd.button_c  # blue
    buttons_ab.button_a.on_pressed(rig.on_previous)
    buttons_ab.button_b.on_pressed(rig.on_next)
    stop_button.on_pressed(rig.on_stop)
    go_button.on_pressed(rig.on_go)

    print("Stage 4c: motor test bench. Motors on " + ", ".join(rig.names) + ".")
    print("C (blue) go, D (red) stop, B next, A previous. The experiments:")
    for i, (title, _) in enumerate(EXPERIMENTS):
        print(f"  E{i}: {title}")
    rig.switch_experiment(0)  # keeps E0 selected, prints it and shows its number
    if AUTORUN:
        # Each experiment in the order given, then the program ends. Button C only starts an experiment of ``AUTORUN_WAIT_FOR``; D stops the motors.
        pressed = [False]

        def on_c():
            pressed[0] = True

        go_button.on_pressed(on_c)
        buttons = asyncio.create_task(buttons_cd.run()) if AUTORUN_WAIT_FOR else None
        for index in AUTORUN:
            if index in AUTORUN_WAIT_FOR:
                await _wait_for_button_c(rig, pressed, index)
            rig.index = index
            rig.running = True
            await rig.run_selected()
        print("AUTORUN done: " + " ".join(f"E{i}" for i in AUTORUN))
        if buttons is not None:
            buttons.cancel()
        return
    await asyncio.gather(buttons_ab.run(), buttons_cd.run())


if __name__ == "__main__":
    asyncio.run(main())
