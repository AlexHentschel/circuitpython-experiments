"""On-device motor stress test, Stage 4e: two smart motors, a poller for each, random stops, and many turns of varied size and speed.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the active one. Comment any other ``-> /code.py`` line first.
Run it on a Nezha that has just been switched off and on, after ``code_stage4c.py`` has passed.

Wiring: smart motors on M3 and M4 (``_PORTS``). Nothing else is needed. The motors turn freely in both directions at up to 100 percent of
their top speed; at the start motor 1 turns six whole turns and motor 2 ten. Keep the shafts and anything attached to them clear. The run takes about
a minute. It writes only to the serial console, and it ends by itself.

What this answers
-----------------
Can several tasks use the motors at the same time without the library giving a wrong value, raising an error, or putting the Nezha motor
controller into the zero-read state (every angle and speed read returns 0 until the Nezha is switched off and on)? Per motor, one task turns
the shaft again and again (a driver), and one task reads the angle every few milliseconds (a poller). A fifth task, the stopper, sends
``stop()`` to a random motor at random times, also in the middle of a read or a turn.

How a wrong value is found
--------------------------
Before the test, motor 1 turns six whole turns counterclockwise and motor 2 ten clockwise (again, if needed), so that each count is at
least 1800 degrees from 0 and the two counts are at least 1800 degrees apart. Each motor then stays within ``_WINDOW`` tenths of a degree of
its own starting count (the driver turns back toward it when it has drifted). A read outside that window is the value of the other motor, or
a 0: no window holds 0, so a real count of 0 cannot occur during the test, and every 0 is a stray reply or the zero-read state. ``turn``
that does not end within ``_LIMIT_S`` seconds is a failure too: with every read 0 a turn never ends.

Reading the serial log
----------------------
The first line after the title gives the firmware version of the Nezha motor controller, for the record (``V 1.0.3``).
The last line is ``RESULT STRESS PASS`` or ``RESULT STRESS FAIL`` with a summary. Above it, the counts: reads, turns that finished, turns cut
short by a stop, stops sent, ``retries`` (reads that another task disturbed, and that the library made again; a few hundred are normal), and
``stray zeros`` (angle reads during the test whose first reply was 0 and the repeat was not: what the library's zero retry caught; the
retry may be dropped if several runs show 0, ``Notes/motor-review-todo.md``, "Deferred: drop the zero-angle retry once the library is
mature"). The line ``starting counts`` also gives ``stray zeros in the preparation``, the same count during the turns before the test:
there a count of 0 is real after a power cycle, so a 0 read at rest whose repeat comes after the shaft began to move counts too.
A read error is a read that raised ``RuntimeError`` because other code kept sending commands: it should not happen at this rate of stops.
With ``TRACE = True`` (default False) each stray zero also prints a ``STRAY ZERO`` line with the motor, the phase and the time, followed by
the last 16 bus events (``_BusTrace``): the frames written (``W``, opcode and motor) and the replies fetched (``R``, the request's opcode and
motor, the reply bytes), each with its time before the last fetch. After the summary, a line gives all all-zero angle replies of the run, the
first replies of every retry included. The trace slows the reads by about 20 percent and so lowers the chance of a stray zero: a run that must
show the real rate leaves it off.
"""

import asyncio
import random
import sys
import time

from planetx import CLOCKWISE, COUNTERCLOCKWISE, TURNS, Nezha2, PlanetXSmartMotor
from planetx.motor import _fill

_PORTS = (Nezha2.M3, Nezha2.M4)  # the first one is "motor 1" in the descriptions, the second "motor 2"
_ROUNDS = 60  # turns per motor
_AMOUNTS = (10, 25, 45, 70, 90)  # degrees of one turn
_SPEEDS = (20, 40, 70, 100)  # percent of top speed
_POLL_MS = (7, 23)  # the pause of the poller of motor 1 and of motor 2 between two reads
_STOP_MS = (4, 140)  # the stopper waits a random time in this range between two stops
_REST_MS = 250  # the driver waits this long before each turn: a stopped shaft coasts for up to about 40 degrees
_SPREAD = (6, 10)  # whole turns that motor 1 (counterclockwise) and motor 2 (clockwise) make first, to be far from 0 and from each other
_WINDOW = 6000  # tenths of a degree: how far a count may be from its motor's starting count
_DRIFT = 3000  # tenths of a degree: the driver turns back toward the starting count when it is this far away
_LIMIT_S = 25  # a turn that takes longer than this fails the test
TRACE = False  # True: record the bus (``_BusTrace``), print every stray zero with the last bus events, and count all-zero angle replies. The trace
# slows the reads by about 20 percent, so a clean stress run keeps it off: its load is the real one.
_TRACE_LEN = 16  # bus events kept for the trace of a stray zero


class _BusTrace:
    """Records the last ``_TRACE_LEN`` bus events of the motor controller, and prints them when the library's zero retry catches a stray zero.

    It sits between the controller object and its I2C device (``write`` and ``readinto`` pass through unchanged) and wraps the controller's
    ``read``; the library's own code runs as it is. An event is ``(time in microseconds, "W" or "R", opcode, motor, reply)``: a write gives the
    frame's opcode (byte 4) and motor (byte 2); a fetch gives the opcode and motor of the request before it and the reply bytes in hexadecimal.
    """

    def __init__(self, controller):
        self.device = controller._device
        self.events = []
        self.started = time.monotonic_ns()
        self.request = (0, 0)  # opcode and motor of the last read request: a fetch has no frame of its own
        self.phase = "preparation"
        self.zero_fetches = 0  # all-zero angle replies, the first replies of a retry included
        self.read = controller.read
        controller._device = self
        controller.read = self.traced_read
        self.controller = controller

    def _add(self, event):
        if len(self.events) >= _TRACE_LEN:
            self.events.pop(0)
        self.events.append(event)

    def write(self, frame):
        self.device.write(frame)
        if frame[4] in (0x46, 0x47, 0x88):
            self.request = (frame[4], frame[2])
        self._add(((time.monotonic_ns() - self.started) // 1000, "W", frame[4], frame[2], ""))

    def readinto(self, dest):
        self.device.readinto(dest)
        if self.request[0] == 0x46 and not any(dest):
            self.zero_fetches += 1
        reply = " ".join(f"{byte:02X}" for byte in dest)
        self._add(((time.monotonic_ns() - self.started) // 1000, "R", self.request[0], self.request[1], reply))

    async def traced_read(self, frame, dest, settle_ms, retry_zero):
        before = self.controller.stray_zeros
        await self.read(frame, dest, settle_ms, retry_zero)
        if self.controller.stray_zeros != before:
            last = self.events[-1][0]
            print(f"STRAY ZERO in the {self.phase} on M{frame[2]}, {last / 1e6:.3f} s after the start; the last bus events (time before the last fetch):")
            for when, kind, opcode, motor, reply in self.events:
                print(f"  {(when - last) / 1000:9.2f} ms  {kind} 0x{opcode:02X} M{motor} {reply}")


class Stress:
    """The motors, the counters, and the failures of one run."""

    def __init__(self, motors):
        self.motors = motors
        self.centers = [0] * len(motors)  # each motor's starting count, in tenths of a degree
        self.running = True
        self.reads = [0] * len(motors)
        self.finished = [0] * len(motors)  # turns that ended on their own
        self.cut = [0] * len(motors)  # turns that a stop (or another command) ended
        self.stops = 0
        self.read_errors = 0
        self.stray_zeros_before = 0  # the controller's stray-zero count at the end of the preparation
        self.failures = []

    def fail(self, text):
        print("FAIL:", text)
        if len(self.failures) < 10:
            self.failures.append(text)

    def check(self, i, count, who):
        """A count outside motor ``i``'s window is a wrong value."""
        low, high = self.centers[i] - _WINDOW, self.centers[i] + _WINDOW
        if not low <= count <= high:
            zero = " (a zero: the zero-read state)" if count == 0 else ""
            self.fail(f"motor {i + 1} read {count} in the {who}, outside {low} to {high}{zero}")


async def _poll(rig, i):
    motor = rig.motors[i]
    while rig.running:
        try:
            count = await motor.motor_count_tenths()
        except Exception as error:  # noqa: BLE001
            rig.read_errors += 1
            print(f"read error on motor {i + 1}: {type(error).__name__}: {error}")
        else:
            rig.reads[i] += 1
            rig.check(i, count, "poller")
        await asyncio.sleep_ms(_POLL_MS[i % len(_POLL_MS)])


async def _stopper(rig):
    while rig.running:
        await asyncio.sleep_ms(random.randrange(_STOP_MS[0], _STOP_MS[1]))
        random.choice(rig.motors).stop()
        rig.stops += 1


async def _drive(rig, i, rounds):
    motor = rig.motors[i]
    for number in range(rounds):
        await asyncio.sleep_ms(_REST_MS)
        try:
            count = await motor.motor_count_tenths()
        except Exception as error:  # noqa: BLE001
            rig.read_errors += 1
            print(f"read error on motor {i + 1}: {type(error).__name__}: {error}")
            continue
        rig.check(i, count, "driver")
        drift = count - rig.centers[i]
        if drift > _DRIFT:
            direction = COUNTERCLOCKWISE
        elif drift < -_DRIFT:
            direction = CLOCKWISE
        else:
            direction = random.choice((CLOCKWISE, COUNTERCLOCKWISE))
        amount = random.choice(_AMOUNTS)
        speed = random.choice(_SPEEDS)
        try:
            token = await asyncio.wait_for(motor.turn(amount, direction, speed=speed), _LIMIT_S)
        except asyncio.TimeoutError:
            rig.fail(f"motor {i + 1}, round {number}: turn({amount}, speed={speed}) did not end within {_LIMIT_S} s")
            continue
        except Exception as error:  # noqa: BLE001
            rig.read_errors += 1
            print(f"error in turn on motor {i + 1}: {type(error).__name__}: {error}")
            continue
        if token.was_completed and not token.is_expired:
            rig.finished[i] += 1
        else:
            rig.cut[i] += 1


async def _prepare(rig):
    """Turn motor 1 whole turns counterclockwise until its count is far from 0, then motor 2 whole turns clockwise until its count is far
    from 0 and from motor 1's count, and note both starting counts and the stray-zero count so far. Far is more than ``3 * _WINDOW``: no
    window then holds 0."""
    first, second = rig.motors
    for _ in range(4):
        await asyncio.wait_for(first.turn(_SPREAD[0], COUNTERCLOCKWISE, speed=80, unit=TURNS), _LIMIT_S)
        await asyncio.sleep_ms(_REST_MS)
        rig.centers[0] = await first.motor_count_tenths()
        if abs(rig.centers[0]) > 3 * _WINDOW:
            break
    else:
        rig.fail(f"motor 1 could not be turned away from 0: count {rig.centers[0]}")
        return
    for _ in range(4):
        await asyncio.wait_for(second.turn(_SPREAD[1], CLOCKWISE, speed=80, unit=TURNS), _LIMIT_S)
        await asyncio.sleep_ms(_REST_MS)
        rig.centers[1] = await second.motor_count_tenths()
        if abs(rig.centers[1]) > 3 * _WINDOW and abs(rig.centers[1] - rig.centers[0]) > 3 * _WINDOW:
            rig.stray_zeros_before = first._controller.stray_zeros
            return
    rig.fail(f"the counts could not be set apart: motor 1 {rig.centers[0]}, motor 2 {rig.centers[1]}")


async def run(motors, rounds=_ROUNDS):
    """The whole test on ``motors`` (two ``PlanetXSmartMotor`` objects). Returns the ``Stress`` object after printing the result line."""
    rig = Stress(motors)
    trace = _BusTrace(motors[0]._controller) if TRACE else None
    started = time.monotonic()
    await _prepare(rig)
    if trace is not None:
        trace.phase = "test"
    print(
        f"starting counts: motor 1 {rig.centers[0]}, motor 2 {rig.centers[1]}; stray zeros in the preparation {rig.stray_zeros_before}; "
        f"{rounds} turns per motor"
    )
    background = [asyncio.create_task(_poll(rig, i)) for i in range(len(motors))] + [asyncio.create_task(_stopper(rig))]
    await asyncio.gather(*[_drive(rig, i, rounds) for i in range(len(motors))])
    rig.running = False
    await asyncio.gather(*background)
    for i, motor in enumerate(motors):  # at the end every motor must still answer with a count that fits
        await asyncio.sleep_ms(_REST_MS)
        rig.check(i, await motor.motor_count_tenths(), "final read")
    retries = motors[0]._controller.retries
    stray_zeros = motors[0]._controller.stray_zeros - rig.stray_zeros_before
    seconds = time.monotonic() - started
    summary = (
        f"reads {rig.reads}, turns finished {rig.finished}, cut short {rig.cut}, stops {rig.stops}, retries {retries}, "
        f"stray zeros {stray_zeros}, read errors {rig.read_errors}, {seconds:.0f} s"
    )
    if trace is not None:
        print(f"all-zero angle replies (the first replies of a retry included, preparation and test): {trace.zero_fetches}")
    print(summary)
    if rig.failures or rig.read_errors:
        print(f"RESULT STRESS FAIL: {len(rig.failures)} wrong values or stalled turns, {rig.read_errors} read errors; {summary}")
    else:
        print(f"RESULT STRESS PASS: no wrong value, no stalled turn, no read error; {summary}")
    return rig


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


async def main():
    motors = [PlanetXSmartMotor(port=port) for port in _PORTS]
    print("Stage 4e: motor stress test on", ", ".join(port.name for port in _PORTS))
    await _print_driver_version(motors[0])
    try:
        await run(motors)
    finally:
        for motor in motors:
            motor.deinit()


if sys.implementation.name == "circuitpython":
    asyncio.run(main())
