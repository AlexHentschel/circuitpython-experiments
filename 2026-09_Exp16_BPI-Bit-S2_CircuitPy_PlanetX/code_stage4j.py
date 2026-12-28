"""On-device bench, Stage 4j: does a move of 1 to 3 degrees turn the shaft reliably? (``Notes/motor-review-todo.md``, T11 item 2.)

Copied to the board as ``/code.py``; the experiment log ``Notes/hardware/EF05071_speed-and-arrival-log.md`` records every run. Run it once on each
Nezha (firmware V 1.0.2 and V 1.0.3), freshly switched on. Wiring: smart motors on M3 and M4 (``_PORTS``), no load, nothing else. It writes only
to the serial console and ends by itself, after about 2 minutes. The motors turn slowly in both directions; keep the shafts clear.

What this answers
-----------------
``turn(amount, direction, speed=...)`` of 1, 2 and 3 degrees at 10, 50 and 100 percent, both directions, 3 repetitions each (54 moves per motor).
The library is used as it is. Today a move of 3 degrees or less returns almost at once (its first read is already within 3 degrees of the
target), so the script measures what the shaft does afterwards: right after ``turn`` returns it reads the count back to back for 250 ms. A
spy on the controller notes the time of the move frame (``0x70``), so every time below counts from that frame.

Per move: ``delay`` (ms until the count has moved 0.4 degrees in the commanded direction), ``end`` (the count's progress, in tenths of a
degree, in the commanded direction, at the end of the trace: the median of the last 3 reads), ``want`` (the amount in tenths), ``rule`` and
``at`` (the ms and the progress at which the proposed wait would end: the shaft has covered half the move and its count then stays within 0.2
degrees for 20 ms), ``still`` (ms of the last change of more than 0.2 degrees), and ``late`` (change of the progress between the end of the
trace and 400 ms later). Flags: ``NOMOVE`` the move covered less than half its amount, ``SLOW`` no ``rule`` within ``_RULE_LIMIT_MS``,
``ERR:<name>`` ``turn`` raised, ``OVER`` the move covered more than the amount plus 3 degrees, ``PREM`` the count rose by more than 0.5 degree
after ``rule`` (the proposed wait would end early), ``LATE`` ``late`` is more than 0.3 degree. Only ``NOMOVE``, ``SLOW`` and ``ERR`` fail the run.

After the moves of a motor: a table of ``end`` by amount, direction and speed (3 repetitions), and the speed-sign check of T11 item 6 (turn
3 times at 50 percent in each direction and read ``angular_velocity()``; the sign shows whether the motor sends a signed value).

Wear (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 1): amounts, speeds and directions vary and every combination is repeated only
3 times; each block of 18 moves starts with a spread move (one turn plus some degrees, direction alternating), and clockwise and counterclockwise
alternate, so no net drift. Blocks are per motor, M3 first, then M4.

The last line is ``RESULT SMALLTURN PASS`` or ``RESULT SMALLTURN FAIL`` (or ``RESULT DEAD``: every read is 0; switch the Nezha off and on).
"""

import asyncio
import sys

try:  # CircuitPython: a millisecond counter (the library uses it too); host tests replace this function
    from supervisor import ticks_ms as _ticks_ms
except ImportError:
    import time

    def _ticks_ms():
        return (time.monotonic_ns() // 1000000) & _TICKS_MASK


from planetx import CLOCKWISE, COUNTERCLOCKWISE, TURNS, Nezha2, PlanetXSmartMotor
from planetx.motor import _fill

_PORTS = (Nezha2.M3, Nezha2.M4)
_AMOUNTS = (1, 2, 3)  # degrees
_SPEEDS = (10, 50, 100)  # percent of top speed
_REPS = 3
_TRACE_MS = 250  # the count is read back to back for this long after ``turn`` returns
_TRACE_MAX = 80  # reads kept per trace (a read takes 4.5 to 8 ms)
_REST_MS = 400  # after the trace: the wait before the last reads (``late``)
_SPREAD_SPEED = 60
_SPREAD_DEGREES = (130, 70, 200)  # added to one turn in the spread move of block 1, 2, 3
_SPEED_SIGN = True  # run the speed-sign check of T11 item 6 after the moves of each motor
_TICKS_MASK = 0x1FFFFFFF
# The thresholds below follow the library's stillness rule (``_STILL_TENTHS`` and ``_STILL_MS`` in ``planetx.motor``; mpy-cross hides the library's
# constants, so they are repeated here).
_STILL_TENTHS = 2
_STILL_MS = 20
_MOVED = 4  # tenths: the count has moved (the noise at rest is 2 to 3 tenths)
_RULE_LIMIT_MS = 150  # a normal small move ends within tens of milliseconds
_OVER = 30  # tenths beyond the amount
_PREM = 5
_LATE = 3


def _median3(a, b, c):
    return sorted((a, b, c))[1]


def analyse(times, counts, n, base, sign, want):
    """The numbers of one move from its trace: ``times[i]`` ms after the move frame, ``counts[i]`` the count read then, ``n`` reads,
    ``base`` the count before the move, ``sign`` +1 clockwise / -1 counterclockwise, ``want`` the amount in tenths. Returns
    ``(delay, end, rule, at, still)``: ``delay``, ``rule`` and ``at`` are ``None`` when they never happened."""
    half = want // 2
    delay = rule = at = None
    anchor_count = anchor_time = None
    for i in range(n):
        progress = (counts[i] - base) * sign
        if delay is None and progress >= _MOVED:
            delay = times[i]
        if progress < half:
            anchor_count = None
            continue
        if anchor_count is None or abs(counts[i] - anchor_count) > _STILL_TENTHS:
            anchor_count, anchor_time = counts[i], times[i]
        elif rule is None and times[i] - anchor_time >= _STILL_MS:
            rule, at = times[i], progress
    last = _median3(counts[n - 3], counts[n - 2], counts[n - 1]) if n >= 3 else counts[n - 1]
    end = (last - base) * sign
    still = times[0]
    for i in range(n):
        if abs(counts[i] - last) > _STILL_TENTHS:
            still = times[i + 1] if i + 1 < n else times[i]
    return delay, end, rule, at, still


def flags(want, error, delay, end, rule, at, late):
    """The flags of one move (see the module docstring); an empty string for a move without any."""
    found = []
    if error:
        found.append("ERR:" + error)
    if end < want // 2:
        found.append("NOMOVE")
    if rule is None or rule > _RULE_LIMIT_MS:
        found.append("SLOW")
    if end > want + _OVER:
        found.append("OVER")
    if at is not None and end - at > _PREM:
        found.append("PREM")
    if abs(late) > _LATE:
        found.append("LATE")
    return " ".join(found)


class Rig:
    """The motors, the spy on the move frames, the buffers of one trace and the results."""

    def __init__(self, motors):
        self.motors = motors
        self.frame_at = None  # ticks of the last move frame (opcode 0x70), taken after its write returned
        self.times = [0] * _TRACE_MAX
        self.counts = [0] * _TRACE_MAX
        self.rows = []  # (motor index, amount, direction, speed, end) of every move
        self.failed = 0
        self.dead = False
        self.moves = [0] * len(motors)


def _install_spy(rig):
    controller = rig.motors[0]._controller
    original = controller.send_frame

    def spy(frame):
        original(frame)
        if frame[4] == 0x70:
            rig.frame_at = _ticks_ms()

    controller.send_frame = spy


async def _rest_count(motor):
    """The count at rest: the median of 3 reads (the count's noise is 2 to 3 tenths)."""
    a = await motor.encoder_tenths()
    b = await motor.encoder_tenths()
    c = await motor.encoder_tenths()
    return _median3(a, b, c)


async def _one_move(rig, i, amount, direction, speed, rep):
    motor = rig.motors[i]
    sign = 1 if direction == CLOCKWISE else -1
    want = amount * 10
    base = await _rest_count(motor)
    rig.frame_at = None
    error = ""
    try:
        await motor.turn(amount, direction, speed=speed)
    except Exception as exc:  # noqa: BLE001
        error = type(exc).__name__
    returned = _ticks_ms()
    frame_at = returned if rig.frame_at is None else rig.frame_at
    n = 0
    while n < _TRACE_MAX:
        rig.counts[n] = await motor.encoder_tenths()
        now = _ticks_ms()
        rig.times[n] = (now - frame_at) & _TICKS_MASK
        n += 1
        if ((now - returned) & _TICKS_MASK) >= _TRACE_MS:
            break
    await asyncio.sleep_ms(_REST_MS)
    settled = await _rest_count(motor)
    if base == 0 and settled == 0 and not any(rig.counts[:n]):
        rig.dead = True
    delay, end, rule, at, still = analyse(rig.times, rig.counts, n, base, sign, want)
    late = (settled - base) * sign - end
    found = flags(want, error, delay, end, rule, at, late)
    if "NOMOVE" in found or "SLOW" in found or "ERR" in found:
        rig.failed += 1
    rig.rows.append((i, amount, direction, speed, end))
    rig.moves[i] += 1
    name = "cw" if sign > 0 else "ccw"
    print(
        "[4j] M%d %s %ddeg s%d #%d: want=%d delay=%s end=%d rule=%s at=%s still=%d late=%d %s"
        % (motor._index, name, amount, speed, rep, want, delay, end, rule, at, still, late, found or "ok")
    )


async def _spread(motor, block):
    """One turn plus some degrees, the direction alternating: the rest pose and the gear contacts change before the next block."""
    direction = CLOCKWISE if block % 2 == 0 else COUNTERCLOCKWISE
    await motor.turn(1, direction, speed=_SPREAD_SPEED, unit=TURNS)
    await motor.turn(_SPREAD_DEGREES[block % len(_SPREAD_DEGREES)], direction, speed=_SPREAD_SPEED)
    await asyncio.sleep_ms(_REST_MS)


async def _moves_of(rig, i):
    motor = rig.motors[i]
    for block, speed in enumerate(_SPEEDS):
        await _spread(motor, block)
        for rep in range(_REPS):
            for k in range(len(_AMOUNTS)):
                amount = _AMOUNTS[(k + rep) % len(_AMOUNTS)]
                for direction in (CLOCKWISE, COUNTERCLOCKWISE):
                    await _one_move(rig, i, amount, direction, speed, rep + 1)
                    if rig.dead:
                        return


def _print_table(rig, i):
    port = rig.motors[i]._index
    print("[4j] M%d end (tenths of a degree; want 10, 20, 30) at speed %s, 3 repetitions each:" % (port, " | ".join("%d" % s for s in _SPEEDS)))
    for amount in _AMOUNTS:
        for direction, name in ((CLOCKWISE, "cw "), (COUNTERCLOCKWISE, "ccw")):
            cells = []
            for speed in _SPEEDS:
                ends = [str(row[4]) for row in rig.rows if row[:4] == (i, amount, direction, speed)]
                cells.append("/".join(ends))
            print("[4j]   %ddeg %s: %s" % (amount, name, " | ".join(cells)))


async def _speed_sign(rig, i):
    """T11 item 6: ``angular_velocity()`` while the shaft turns each way: a raw value near 65536 minus the speed means two's complement."""
    motor = rig.motors[i]
    for direction, name in ((COUNTERCLOCKWISE, "ccw"), (CLOCKWISE, "cw")):
        task = asyncio.create_task(motor.turn(3, direction, speed=50, unit=TURNS))
        await asyncio.sleep_ms(500)
        first = await motor.encoder_tenths()
        raws = []
        for _ in range(5):
            raws.append(await motor.angular_velocity())
        last = await motor.encoder_tenths()
        try:
            await task
        except Exception as exc:  # noqa: BLE001
            print("[4j] speed sign: turn raised", type(exc).__name__, exc)
        print("[4j] SPEEDSIGN M%d %s: angular_velocity raw %s, as signed 16 bit %s, count change %d tenths" % (motor._index, name, raws, [r - 65536 if r >= 32768 else r for r in raws], last - first))
        await asyncio.sleep_ms(_REST_MS)


async def _print_driver_version(motor):
    """Print the firmware version of the Nezha motor controller (opcode ``0x88``, a 3-byte reply such as ``01 00 03``), for the record."""
    request = bytearray(8)
    _fill(request, 0, 0, 0x88, 0, 0, 0)
    reply = bytearray(3)
    try:
        await motor._controller.read(request, reply, motor._settle_ms, False)
    except Exception as exc:  # noqa: BLE001
        print("Nezha motor controller firmware version: not read (%s: %s)" % (type(exc).__name__, exc))
        return
    raw = " ".join("%02X" % byte for byte in reply)
    print("Nezha motor controller firmware version: V %d.%d.%d (raw %s)" % (reply[0], reply[1], reply[2], raw))


async def run(motors):
    """The whole check on ``motors`` (two ``PlanetXSmartMotor`` objects). Returns the ``Rig`` after printing the result line."""
    rig = Rig(motors)
    _install_spy(rig)
    for i, motor in enumerate(motors):
        try:
            # A freshly switched-on Nezha counts from 0, which a dead read cannot be told from: one turn first.
            await motor.turn(1, CLOCKWISE, speed=_SPREAD_SPEED, unit=TURNS)
            await asyncio.sleep_ms(_REST_MS)
            await _moves_of(rig, i)
            if rig.dead:
                break
            _print_table(rig, i)
            if _SPEED_SIGN:
                await _speed_sign(rig, i)
        except Exception as exc:  # noqa: BLE001
            rig.failed += 1
            print("[4j] M%d stopped by %s: %s" % (motor._index, type(exc).__name__, exc))
    summary = "moves %s, failed %d" % (rig.moves, rig.failed)
    if rig.dead:
        print("RESULT DEAD: every read was 0; switch the Nezha off and on;", summary)
    elif rig.failed:
        print("RESULT SMALLTURN FAIL: %d of the moves covered less than half their amount, had no rule within %d ms, or raised; %s" % (rig.failed, _RULE_LIMIT_MS, summary))
    else:
        print("RESULT SMALLTURN PASS: every move covered at least half its amount and ended within %d ms by the rule; %s" % (_RULE_LIMIT_MS, summary))
    return rig


async def main():
    motors = [PlanetXSmartMotor(port=port) for port in _PORTS]
    print("Stage 4j: moves of 1 to 3 degrees on", ", ".join(port.name for port in _PORTS))
    await _print_driver_version(motors[0])
    try:
        await run(motors)
    finally:
        for motor in motors:
            motor.deinit()


if sys.implementation.name == "circuitpython":
    asyncio.run(main())
