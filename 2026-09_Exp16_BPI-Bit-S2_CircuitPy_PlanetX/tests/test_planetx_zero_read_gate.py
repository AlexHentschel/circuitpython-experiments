"""The rules for talking to the Nezha V2 motor controller (the fix of the "zero-read bug"), tested against a model of the controller.

The bug (``Notes/hardware/EF05071_smart-brick-motor.md``, section "Board findings: the zero-read bug"): when a read request for a motor reaches the
controller less than about 1 ms after a command for that motor, every later angle and speed read returns 0 until the Nezha is switched off and on.
The fix (``Notes/motor-zero-read-fix-plan.md``): one motor controller object per bus and address (``planetx.motor._MotorController``). Every command
starts a pause that every read request waits out. A read yields while it waits, and it discards its reply when another frame was sent between its
request and its fetch.

``NezhaModel`` stands in for ``busio.I2C`` with a virtual clock in milliseconds. It applies the findings of the board runs to every frame and records
each violation. The library's tick counter, its blocking ``time.sleep`` and ``asyncio.sleep_ms`` all run on that clock, so a test sees exactly which
waits the library makes. A wait of ``sleep_ms(0)`` takes half a millisecond, as on the board. Tests that run on the event loop of pytest-asyncio share
the one clock in a simple way: a sleeping task adds its time to it and yields, so such a test makes its tasks yield in the order it wants them to
meet. A test with many tasks that sleep for their own times (the stress script) runs on ``VirtualTimeLoop``, whose clock the model follows.
"""

import asyncio
import heapq
import importlib.util
import pathlib
import random
import types

import pytest

import planetx.i2c as i2c_module
import planetx.motor as motor_module
from planetx import CLOCKWISE, COUNTERCLOCKWISE, TURNS, I2CDevice, Nezha2, PlanetXSmartMotor
from planetx.motor import _fill
from planetx.ports import I2CBus, MotorPort

_CONTROLLER = 0x10
_KILL_MS = 1.0  # a request for motor p less than this after a command for motor p kills the reads (board: 0 to 250 us killed, 500 us passed)
_SAME_MOTOR_MS = 3.0  # a command that lands inside a pending read of motor p: the next request for p needs this long (board: 2.6 ms killed once)
_WIPE_MS = 1.0  # a command this long after a request, before the fetch, turns that reply into 0 (board: 1 ms and later)
_READY_MS = 2.0  # a fetch earlier than this after the request returns a wrong value (board: the reply is ready after 2 ms at rest, 3 ms turning)
_WRONG_VALUE = 7777
_READS = (0x46, 0x47, 0x88)
_VERSION_REPLY = bytes((1, 0, 3))  # the firmware version reply of the board's Nezha: V 1.0.3
_HOME_TENTHS_PER_MS = 7.0  # the zero command drives the shaft home at about 700 degrees per second (board, ``code_stage4d.py`` M9 and M11)
_REST_MS = 40.0  # after the zero command the shaft rests this long before it drives home (board, M19)
_EARLY_MS = 30.0  # on the minus side near half a turn the first reads of the rest show _EARLY_MINUS (board, M17 and M19: 17 to 40 ms)
_EARLY_MINUS = -1020
_JUMP_CAP_PLUS = 1570  # the count jumps to the distance from home, but never beyond these (board, C17)
_JUMP_CAP_MINUS = -1624
_LOST_AFTER_ARRIVAL_MS = 400.0  # a command of the motor is lost during the drive and until this long after the shaft arrived (board, M15, M20)
_SLEEP_MS_0 = 0.5  # one ``await asyncio.sleep_ms(0)`` takes about this long on the board (alone; longer next to busy tasks)


class VirtualTimeLoop(asyncio.SelectorEventLoop):
    """An event loop with a virtual clock: when no task is ready it jumps to the next timer instead of waiting for it."""

    def __init__(self):
        super().__init__()
        self.virtual_time = 0.0

    def time(self):
        return self.virtual_time

    def _run_once(self):
        scheduled = self._scheduled
        while scheduled and scheduled[0]._cancelled:  # the same clean-up as in the standard loop, so that a cancelled timer does not set the time
            self._timer_cancelled_count -= 1
            handle = heapq.heappop(scheduled)
            handle._scheduled = False
        if not self._ready and scheduled:
            self.virtual_time = max(self.virtual_time, scheduled[0]._when)
        super()._run_once()


class NezhaModel:
    """``busio.I2C`` stand-in: the motor controller at 0x10, as far as the board findings describe it, on a virtual clock ``now`` (ms).

    Writes and reads take no virtual time; only ``sleep`` (the library's blocking waits) and the patched ``asyncio.sleep_ms`` advance it.
    """

    def __init__(self):
        self.loop = None  # a ``VirtualTimeLoop`` whose clock this model follows (``follow``); None: the model keeps its own clock
        self._now = 0.0
        self.locked = False
        self.angles = {1: 1000, 2: 1000, 3: 1000, 4: 1000}  # tenths of a degree, nonzero (a power-cycled Nezha starts at 0)
        self.speeds = {}  # port -> the raw speed reply (degrees per second); 0 when absent
        self.pending = None  # (opcode, port, time of the request) of the request whose reply waits to be fetched
        self.pending_wiped = False
        self.last_command = {}  # port -> time of the last command for that motor
        self.sensitive_until = {}  # port -> time until which a request for that motor kills the reads (see ``_SAME_MOTOR_MS``)
        self.last_any_command = None
        self.dead = False
        self.violations = []
        self.frames = []  # (opcode, port, time) of every frame that reached the controller
        self.request_gaps = []  # (port, ms since the last command for any motor) for every angle or speed request
        self.unread_requests = []  # requests whose reply was replaced by a later request before it was fetched
        self.fetch_gaps = []  # ms between the request and the fetch, for every fetch of a pending reply
        self.sleeps = []  # every blocking sleep of the library, in seconds
        self.last_absolute_move = None
        self.gaps_after_absolute_move = []  # (opcode, ms) of every frame after the last absolute move 0x5D
        self.fail_next_write = False
        self.timed = False  # True: a relative move takes time (see ``moving``); False: the shaft arrives at once
        self.limit_value = 900  # the speed limit last sent with 0x77: percent of top speed times 9, which is also degrees per second
        self.moving = {}  # port -> (time the move started, count at the start, count at the end, tenths per ms) while a timed move runs
        self.home_count = {}  # port -> the count of the motor's home pose in the motor's current frame (0 after a zero command; 0 if absent)
        self.homing = {}  # port -> (time the zero command arrived, the jump, the early reading or None) while the shaft rests and drives home
        self.lost_until = {}  # port -> time until which a command for that motor is lost
        self.lost_commands = []  # (opcode, port, time) of every command that reached the controller and was lost
        self.move_limits = []  # (port, limit value) of every relative move: the limit it took when its frame arrived (board: C23)
        self.behind_after_move = {}  # port -> tenths: the first angle reply after the next relative move of that port lies this far from the count
        self._behind_pending = {}  # at that move frame (board: the first reads of a turn can lie a few tenths behind the start, C23)

    @property
    def now(self):
        """The virtual time in milliseconds."""
        return self._now if self.loop is None else self.loop.virtual_time * 1000

    @now.setter
    def now(self, value):
        if self.loop is None:
            self._now = value
        else:
            self.loop.virtual_time = value / 1000

    def follow(self, loop):
        """Let ``loop`` (a ``VirtualTimeLoop``) keep the time: a task that sleeps then really waits for its time, whatever the other tasks do."""
        loop.virtual_time = self._now / 1000
        self.loop = loop

    def count(self, port):
        """The angle count of ``port`` now. After a zero command it shows the jump while the shaft rests, then runs down to 0 at
        ``_HOME_TENTHS_PER_MS`` (on the minus side near half a turn, the first reads show ``_EARLY_MINUS``)."""
        if port in self.moving:
            start, from_count, to_count, rate = self.moving[port]
            travelled = int((self.now - start) * rate)
            if travelled >= abs(to_count - from_count):
                self.angles[port] = to_count
                del self.moving[port]
            else:
                self.angles[port] = from_count + (travelled if to_count > from_count else -travelled)
        if port in self.homing:
            start, jump, early = self.homing[port]
            elapsed = self.now - start
            if elapsed < _REST_MS:
                self.angles[port] = early if early is not None and elapsed < _EARLY_MS else jump
            else:
                left = max(0.0, abs(jump) - (elapsed - _REST_MS) * _HOME_TENTHS_PER_MS)
                self.angles[port] = int(left) if jump > 0 else -int(left)
                if left == 0:
                    del self.homing[port]
        return self.angles[port]

    # --- the busio.I2C surface the library uses ---

    def try_lock(self):
        self.locked = True
        return True

    def unlock(self):
        self.locked = False

    def writeto(self, address, buf):
        assert self.locked, "write without the lock"
        frame = bytes(buf)
        if self.fail_next_write:
            self.fail_next_write = False
            raise OSError(5, "Input/output error")
        if address != _CONTROLLER:
            return
        port, arg, opcode, high, low = frame[2], frame[3], frame[4], frame[5], frame[7]
        self.frames.append((opcode, port, self.now))
        if self.last_absolute_move is not None:
            self.gaps_after_absolute_move.append((opcode, self.now - self.last_absolute_move))
        if opcode in _READS:
            last = self.last_command.get(port)
            if opcode == 0x88:  # the version request is harmless at any time (board, ``code_stage4d.py`` M8 and M14: it passed, also with reads dead)
                last = None
            if last is not None and self.now - last < _KILL_MS:
                self.dead = True
                self.violations.append(f"request {opcode:#x} for motor {port} {self.now - last:.2f} ms after a command for it")
            if opcode != 0x88 and self.now < self.sensitive_until.get(port, 0.0):
                self.dead = True
                self.violations.append(f"request {opcode:#x} for motor {port} too soon after a command inside a pending read of it")
            if self.last_any_command is not None:
                self.request_gaps.append((port, self.now - self.last_any_command))
            if self.pending is not None:
                self.unread_requests.append(self.pending)
            self.pending = (opcode, port, self.now)
            self.pending_wiped = False
            return
        if self.pending is not None:  # a command inside the window of a read: it acts, and it can wipe the reply
            _, pending_port, requested = self.pending
            if self.now - requested >= _WIPE_MS:
                self.pending_wiped = True
            if pending_port == port:
                self.sensitive_until[port] = self.now + _SAME_MOTOR_MS
        self.last_any_command = self.now
        if opcode == 0x5D:
            self.last_absolute_move = self.now
        if port:
            self.last_command[port] = self.now
            self.count(port)
            if self.now < self.lost_until.get(port, 0.0):
                # During the drive home the motor ignores a stop and loses a move or a second zero command, and it loses moves until 400 ms
                # after the shaft arrived (board, ``code_stage4d.py`` M9, M13, M15, M20). A start there parks the shaft just past home on the
                # board; here it is lost as well.
                self.lost_commands.append((opcode, port, self.now))
                return
        value = (high << 8) | low
        if opcode == 0x70:  # relative move: mode 2 degrees, 1 turns; direction byte 1 clockwise (count rises), 2 counterclockwise
            self.move_limits.append((port, self.limit_value))
            if port in self.behind_after_move:
                self._behind_pending[port] = self.angles[port] + self.behind_after_move.pop(port)
            tenths = value * (3600 if frame[6] == 1 else 10)
            delta = tenths if arg == 1 else -tenths
            if self.timed:
                self.moving[port] = (self.now, self.angles[port], self.angles[port] + delta, self.limit_value / 100)
            else:
                self.angles[port] += delta
        elif opcode == 0x5F:  # a stop halts a move where the shaft is (the count was brought up to date above); no coasting here
            self.moving.pop(port, None)
        elif opcode == 0x77:
            self.limit_value = value
        elif opcode == 0x5D:  # absolute move: arrive at once
            self.moving.pop(port, None)
            self.angles[port] = value * 10
        elif opcode == 0x1D:
            # The count jumps to about the signed distance from home and runs down to 0 after a rest. The split between the two sides lies at
            # about +176 degrees, not 180 (``code_stage4d.py`` M17).
            self.moving.pop(port, None)
            distance = (self.angles[port] - self.home_count.get(port, 0) + 1840) % 3600 - 1840
            jump = max(_JUMP_CAP_MINUS, min(_JUMP_CAP_PLUS, distance))
            self.angles[port] = jump
            self.home_count[port] = 0  # the count counts from home from now on
            arrival = self.now + (_REST_MS + abs(jump) / _HOME_TENTHS_PER_MS if jump else 0.0)
            self.lost_until[port] = arrival + _LOST_AFTER_ARRIVAL_MS
            if jump:
                self.homing[port] = (self.now, jump, _EARLY_MINUS if distance < -1500 else None)

    def readfrom_into(self, address, buf):
        assert self.locked, "read without the lock"
        if address != _CONTROLLER or self.pending is None:  # a fetch with no request returns 0 (board: C12)
            buf[:] = bytes(len(buf))
            return
        opcode, port, requested = self.pending
        self.pending = None  # a fetch consumes the reply
        gap = self.now - requested
        self.fetch_gaps.append(gap)
        if opcode == 0x88:
            buf[:] = _VERSION_REPLY[: len(buf)]
            return
        if self.dead or self.pending_wiped:
            value = 0
        elif gap < _READY_MS:
            value = _WRONG_VALUE
        elif opcode == 0x46:
            value = self._behind_pending.pop(port) if port in self._behind_pending else self.count(port)
        else:
            value = self.speeds.get(port, 0)
        buf[:] = (value & 0xFFFFFFFF).to_bytes(4, "little")[: len(buf)]

    # --- the clock ---

    def ticks_ms(self):
        return int(self.now) & 0x1FFFFFFF

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds * 1000

    async def sleep_ms(self, ms):
        if self.loop is None:
            self.now += max(ms, _SLEEP_MS_0)
            await asyncio.sleep(0)
        else:
            await asyncio.sleep(max(ms, _SLEEP_MS_0) / 1000)


@pytest.fixture
def nezha(monkeypatch):
    """A fresh ``NezhaModel`` as the Nezha2 bus, with the library's clock, blocking sleep and ``asyncio.sleep_ms`` on its virtual clock."""
    model = NezhaModel()
    monkeypatch.setattr("planetx.ports.busio", types.SimpleNamespace(I2C=lambda scl, sda, *, frequency: model))
    monkeypatch.setattr(Nezha2.I2C, "_bus", None)
    monkeypatch.setattr(motor_module, "_controllers", {})
    monkeypatch.setattr(motor_module, "_ticks_ms", model.ticks_ms)
    monkeypatch.setattr(motor_module, "time", types.SimpleNamespace(sleep=model.sleep, monotonic=lambda: model.now / 1000))
    monkeypatch.setattr(i2c_module, "time", types.SimpleNamespace(sleep=model.sleep))
    monkeypatch.setattr(asyncio, "sleep_ms", model.sleep_ms, raising=False)
    return model


def healthy(model):
    """The model is alive, no rule was broken, and every read request came more than 3.9 ms after the last command (for any motor)."""
    assert model.violations == []
    assert not model.dead
    assert all(gap > 3.9 for _, gap in model.request_gaps), model.request_gaps


def bounded(awaitable):
    """``await bounded(x)``: a move that the model loses is waited for for ever, so a failing test must end by a time limit (real seconds)."""
    return asyncio.wait_for(awaitable, 5)


async def end(task):
    """Cancel a background task of a test and wait until it is gone."""
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)


# --- the library paths that put a read right behind a command (they killed the reads before the fix) ---


async def test_turn_reads_first_then_sends_limit_and_move_back_to_back_and_waits_before_the_poll(nezha):
    """``turn`` reads the start count, then sends the speed limit and the move with nothing between them, then polls: the poll waits out the
    pause after the two commands."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    token = await motor.turn(90, CLOCKWISE)
    assert token.was_completed
    healthy(nezha)
    assert [opcode for opcode, _, _ in nezha.frames][:4] == [0x46, 0x77, 0x70, 0x46]
    limit_time, move_time = nezha.frames[1][2], nezha.frames[2][2]
    assert move_time == limit_time  # back to back: no other task could send a frame between them
    assert len(nezha.request_gaps) == 1  # the first poll after the move frame; the start read follows no command


async def test_two_turns_started_together_each_take_their_own_speed_limit(nezha):
    """Board run S5-E3: with a read between the speed limit and the move, the other task's limit went out in between, and both moves ran at the
    last limit. The limit is one setting of the controller, and a relative move takes the limit current at its frame (C23; the model does the
    same), so each move must follow its own limit frame directly."""
    nezha.timed = True
    m3, m4 = PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)
    t3, t4 = await bounded(asyncio.gather(m3.turn(90, CLOCKWISE, speed=30), m4.turn(120, COUNTERCLOCKWISE, speed=80)))
    assert t3.was_completed and t4.was_completed
    assert sorted(nezha.move_limits) == [(3, 270), (4, 720)]
    healthy(nezha)


async def test_a_reading_behind_the_start_does_not_end_a_turn(nezha):
    """Board probe S6-P4: the first reads of a turn can lie a few tenths behind the start, against the direction of the move (the shaft still
    settles from the move before). A sum of steps modulo one turn counted that as almost a full turn and ended a turn of 360 degrees at once
    (S5-E8, E9). The wait must go on until the count reaches start + 3600."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    start = nezha.angles[3]
    nezha.behind_after_move[3] = -8
    token = await bounded(motor.turn(360, CLOCKWISE, speed=60))
    assert token.was_completed
    assert abs(nezha.count(3) - (start + 3600)) <= 30
    healthy(nezha)


async def test_a_turn_of_whole_turns_ends_at_its_count_also_when_polls_are_more_than_a_turn_apart(nezha):
    """Two turns are 7200 tenths of the count, not "back at the start angle": the wait compares the count with start + 7200, so a poll interval
    longer than one turn of travel (here 700 ms at 900 degrees per second) neither ends the turn early nor loses a turn."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor._poll_ms = 700
    start = nezha.angles[3]
    token = await bounded(motor.turn(2, CLOCKWISE, speed=100, unit=TURNS))
    assert token.was_completed
    assert abs(nezha.count(3) - (start + 7200)) <= 30
    healthy(nezha)


@pytest.mark.parametrize("poll_ms", [29, 41])
async def test_turn_polls_at_its_interval_far_from_the_end_and_back_to_back_in_its_last_50_ms(nezha, poll_ms):
    """Alex, 2026-12-20/21: poll every ``_poll_ms`` while the end is far, and at once when the estimated time to the end (from the last two
    reads) is less than 50 ms, whatever ``_poll_ms`` is. Reads are counted by their request frames; the first one is the start read."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor._poll_ms = poll_ms
    await bounded(motor.turn(720, CLOCKWISE, speed=50))
    polls = [t for opcode, port, t in nezha.frames if opcode == 0x46 and port == 3][1:]
    pairs = list(zip(polls, polls[1:]))
    assert pairs[0][1] - pairs[0][0] >= poll_ms
    near = [a for a, b in pairs if b - a < poll_ms]
    assert len(near) >= 2
    assert all(polls[-1] - a <= 50 + poll_ms for a in near)  # back to back only in the last 50 ms (plus the poll that saw it coming)
    healthy(nezha)


async def test_turn_counterclockwise_on_another_port_stays_healthy(nezha):
    """The model moves the shaft at once, so the amount stays below half a turn (``turn`` counts the travel between two polls modulo a turn)."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(120, COUNTERCLOCKWISE)
    healthy(nezha)


async def test_go_to_waits_after_its_move(nezha):
    """``go_to`` sends its move and polls the angle until the shaft is there."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    token = await motor.go_to(45, speed=50)
    assert token.was_completed
    healthy(nezha)


async def test_set_zero_without_argument_waits_after_its_stop(nezha):
    """``set_zero()`` sends a stop and then reads the angle it makes the new zero, with a blocking read (it is a plain method)."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.set_zero()
    healthy(nezha)
    assert len(nezha.request_gaps) == 1
    assert nezha.sleeps[-1] == 0.004  # the settle wait of the blocking read
    assert await motor.angle() == 0


@pytest.mark.parametrize("command", ["start", "stop"])
@pytest.mark.parametrize("read", ["angle", "encoder_tenths", "speed", "angular_velocity"])
async def test_a_student_command_then_a_read_stays_healthy(nezha, command, read):
    """A student's ``motor.start(...)`` (or ``stop``) followed by any read of the same motor."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    if command == "start":
        motor.start(30, CLOCKWISE)
    else:
        getattr(motor, command)()
    await getattr(motor, read)()
    healthy(nezha)
    assert len(nezha.request_gaps) == 1


# --- one pause for the whole controller ---


async def test_a_command_for_one_motor_delays_the_read_of_another(nezha):
    """The four motors share one controller and one pause: a stop for M3 delays an angle read of M4."""
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    m3.stop()
    await m4.angle()
    assert nezha.request_gaps == [(4, 6.0)]


def test_the_four_motors_share_one_controller_object(nezha):
    """The pause stamps live in one object per bus and address, so every motor on the Nezha sees the commands of the others."""
    motors = [PlanetXSmartMotor(port=port) for port in (Nezha2.M1, Nezha2.M2, Nezha2.M3, Nezha2.M4)]
    assert len({id(motor._controller) for motor in motors}) == 1


async def test_a_motor_port_on_another_bus_has_its_own_pause(nezha):
    """A made-up motor port on a second bus (same address) does not wait for the pause of the Nezha2 motors: another controller."""
    other = PlanetXSmartMotor(port=MotorPort("M1", 1, I2CBus("SCL2", "SDA2"), _CONTROLLER))
    nezha_motor = PlanetXSmartMotor(port=Nezha2.M4)
    assert other._controller is not nezha_motor._controller
    nezha_motor.stop()
    await other.angle()
    assert nezha.now == 4.0  # only the settle wait


async def test_reads_after_reads_wait_only_the_settle_time(nezha):
    """No pause after reads: two reads with no command before them take two settle waits of 4 ms and nothing else."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor.angle()
    await motor.speed()
    assert nezha.now == 8.0
    assert nezha.fetch_gaps == [4.0, 4.0]


async def test_the_wait_is_only_the_rest_of_the_pause(nezha):
    """A command at 0.5 ms stamps tick 0 + 6; a read at 1.2 ms (tick 1) requests as soon as tick 6 comes (each wait takes half a millisecond)."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.now = 0.5
    motor.stop()
    nezha.now = 1.2
    await motor.angle()
    assert nezha.request_gaps == [(4, pytest.approx(5.7))]
    healthy(nezha)


async def test_a_command_long_ago_costs_no_wait(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.stop()
    nezha.now += 10000
    await motor.angle()
    assert nezha.now == 10004.0


async def test_the_pause_holds_across_the_wrap_of_the_tick_counter(nezha):
    """``ticks_ms`` wraps at 2**29: a command one tick before the wrap stamps tick 5, and the read just before the wrap still waits it out."""
    nezha.now = float((1 << 29) - 1)
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.stop()
    await motor.angle()
    assert nezha.request_gaps == [(4, 6.0)]
    healthy(nezha)


async def test_a_failed_command_still_starts_the_pause(nezha):
    """A frame that failed with an I2C error may still have reached the controller in part, so the next read waits as after a sent one."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.fail_next_write = True
    with pytest.raises(OSError):
        motor.stop()
    nezha.last_command[4] = nezha.last_any_command = nezha.now  # the model counts the failed frame as arrived
    await motor.angle()
    assert nezha.request_gaps == [(4, 6.0)]
    healthy(nezha)


async def test_a_command_to_the_motor_controller_does_not_delay_other_devices(nezha):
    """The pause belongs to the address: a sensor at another address on the same bus reads without waiting."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    sensor = I2CDevice(0x3C, port=Nezha2.I2C)
    motor.stop()
    sensor.write_then_read(b"\x01", bytearray(2))
    assert nezha.sleeps == []


# --- reads: waits that yield, interference, the reply buffer ---


async def test_a_wait_for_the_pause_lets_other_tasks_run(nezha):
    """The read waits for its pause with ``await``, so another task runs meanwhile; no blocking sleep is made."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    frames_seen = []

    async def other():
        for _ in range(3):
            frames_seen.append(len(nezha.frames))
            await asyncio.sleep_ms(0)

    motor.stop()
    task = asyncio.create_task(other())
    await motor.angle()
    await task
    assert frames_seen[0] == 1  # the other task ran before the read sent its request: only the stop was on the wire
    assert nezha.sleeps == []


async def test_a_stop_from_another_task_during_a_read_is_detected_and_the_read_is_made_again(nezha):
    """Another task stops the motor between the request and the fetch: the stop acts, the reply is discarded unread, and the read is made again
    after the pause, with the same request frame."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)

    async def stopper():
        motor.stop()

    task = asyncio.create_task(stopper())  # runs when the read yields in its gap
    count = await motor.encoder_tenths()
    await task
    assert count == 1000
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x46, 4), (0x5F, 4), (0x46, 4)]
    assert len(nezha.fetch_gaps) == 1  # the first reply was never fetched
    assert len(nezha.unread_requests) == 1
    assert nezha.frames[2][2] - nezha.frames[1][2] > 3.9  # the second request waited out the pause after the stop
    healthy(nezha)


async def test_a_command_never_waits_for_a_read(nezha):
    """A ``stop()`` of another motor, sent from another task in the middle of a read, goes out at once: no blocking sleep, no wait for the reader."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    other = PlanetXSmartMotor(port=Nezha2.M4)

    async def stopper():
        other.stop()

    task = asyncio.create_task(stopper())
    assert await motor.encoder_tenths() == 1000
    await task
    assert nezha.sleeps == []
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x46, 3), (0x5F, 4), (0x46, 3)]  # the stop wiped the reply, so the read repeated
    healthy(nezha)


async def test_a_task_that_keeps_sending_commands_makes_the_read_raise(nezha):
    """The 4th interference of one read raises ``RuntimeError``: it must not wait for ever on a task that commands every millisecond."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)

    async def pest():
        while True:
            motor.stop()
            await asyncio.sleep_ms(1)

    task = asyncio.create_task(pest())
    with pytest.raises(RuntimeError, match="other code keeps sending commands"):
        await motor.angle()
    await end(task)
    assert nezha.violations == []


async def test_a_command_in_every_window_makes_the_read_raise(nezha):
    """A task that sends one command into the window of every request of the read ends it too, after the third discarded reply."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)

    async def pest():
        answered = None
        while True:
            if nezha.pending is not None and nezha.pending is not answered:
                answered = nezha.pending
                motor.stop()
            await asyncio.sleep_ms(0)

    task = asyncio.create_task(pest())
    with pytest.raises(RuntimeError, match="other code keeps sending commands"):
        await motor.angle()
    await end(task)
    assert len(nezha.unread_requests) == 3  # three requests were replaced; the fourth was disturbed too and the read gave up
    assert nezha.violations == []


async def test_two_readers_take_turns_and_every_reply_is_its_own(nezha):
    """Tasks that poll different motors at once: one reply buffer, so the reads are serialized; no request is replaced before its fetch."""
    nezha.angles.update({3: 300, 4: 400})
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)

    async def poll(motor, expected):
        return [await motor.encoder_tenths() for _ in range(6)] == [expected] * 6

    assert await asyncio.gather(poll(m3, 300), poll(m4, 400)) == [True, True]
    assert nezha.unread_requests == []
    assert len(nezha.fetch_gaps) == 12
    healthy(nezha)


async def test_a_zero_angle_is_read_twice_and_a_zero_speed_once(nezha):
    """A zero angle may be a stray reply, so it is read once more (and then accepted); a zero speed is normal and never read again."""
    nezha.angles[4] = 0
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    assert await motor.encoder_tenths() == 0
    assert len(nezha.fetch_gaps) == 2
    assert await motor.angular_velocity() == 0
    assert len(nezha.fetch_gaps) == 3


async def test_a_reader_that_is_cancelled_frees_the_reads(nezha):
    """A read cancelled in its gap leaves its request unread, and the next read works: the lock is released and the reply is its own."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    task = asyncio.create_task(motor.angle())
    await asyncio.sleep(0)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert await motor.encoder_tenths() == 1000
    assert len(nezha.unread_requests) == 1
    healthy(nezha)


async def test_a_blocking_set_zero_during_a_read_makes_that_read_repeat(nezha):
    """``set_zero()`` (a stop and a blocking read) from another task during a read: the read sees both frames and makes its read again."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    other = PlanetXSmartMotor(port=Nezha2.M3)

    async def zeroer():
        other.set_zero()

    task = asyncio.create_task(zeroer())
    assert await motor.encoder_tenths() == 1000
    await task
    assert await other.angle() == 0
    healthy(nezha)


async def test_a_turn_does_not_send_its_move_when_another_task_took_the_motor_during_its_first_read(nezha):
    """``turn`` reads the start angle before it sends the move. A stop from another task during that read takes the motor: no move is sent."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)

    async def stopper():
        motor.stop()

    task = asyncio.create_task(stopper())
    token = await motor.turn(90, CLOCKWISE)
    await task
    assert token.is_expired and not token.was_completed
    assert 0x70 not in [opcode for opcode, _, _ in nezha.frames]
    healthy(nezha)


# --- go_to as a relative move, and the pause after the zero command (0x1D) ---


async def test_go_to_reads_first_then_sends_its_speed_and_move_back_to_back(nezha):
    """``go_to`` is a relative move, like ``turn``: start read, then target speed and move with nothing between them, then the polls."""
    nezha.angles[4] = 2 * 3600 + 300
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    token = await motor.go_to(90, speed=40)
    assert token.was_completed
    assert [opcode for opcode, _, _ in nezha.frames][:4] == [0x46, 0x77, 0x70, 0x46]
    assert nezha.frames[1][2] == nezha.frames[2][2]
    assert nezha.move_limits == [(4, 360)]
    assert nezha.count(4) == 2 * 3600 + 900  # 60 degrees on, without unwinding the two turns
    assert 0x5D not in [opcode for opcode, _, _ in nezha.frames]
    healthy(nezha)


async def test_two_go_tos_started_together_each_take_their_own_speed(nezha):
    """Board run S5-E7: two ``go_to`` calls at 30 and 80 percent ran at one speed, because the absolute move has none. Each relative move
    follows its own target speed frame directly."""
    nezha.timed = True
    m3, m4 = PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)
    t3, t4 = await bounded(asyncio.gather(m3.go_to(170, speed=30), m4.go_to(190, speed=80)))
    assert t3.was_completed and t4.was_completed
    assert sorted(nezha.move_limits) == [(3, 270), (4, 720)]
    healthy(nezha)


async def test_go_home_waits_until_the_shaft_is_home_and_keeps_the_student_zero(nezha):
    """``go_home`` sends the zero command, waits while the count runs down to 0, and leaves the count at 0 there. ``angle()`` reads the student
    angle of the home, which ``home_position()`` gives."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 2 * 3600 + 1200  # two turns and 120 degrees from home: the short way is 120 degrees back
    motor.set_zero(45)
    token = await motor.go_home()
    assert token.was_completed and not token.is_expired
    assert abs(await motor.encoder_tenths()) <= 30
    assert await motor.angle() == motor.home_position() == 315  # the student zero (45 degrees at the power-on pose) did not move
    assert nezha.now >= 1000
    healthy(nezha)


async def test_go_home_from_home_ends_after_the_hold(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 3 * 3600  # a whole number of turns: already at home
    token = await motor.go_home()
    assert token.was_completed
    assert 1000 <= nezha.now < 1100
    healthy(nezha)


async def test_a_stop_during_go_home_expires_its_token_and_goes_out_when_go_home_returns(nezha):
    """Another task stops the motor while the shaft drives home: the token is expired and not completed, the shaft goes on home, the stop is held
    back until ``go_home`` returns (1 s after the zero command), and the student zero is shifted as without the stop."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = -1500
    nezha.home_count[4] = -300  # the home lies at count -300 of the power-on frame, so the shaft is 1200 tenths on the minus side of it

    async def stop_soon():
        await asyncio.sleep_ms(60)
        motor.stop()

    stopper = asyncio.create_task(stop_soon())
    token = await motor.go_home()
    await stopper
    assert token.is_expired and not token.was_completed
    zero_command = next(time for opcode, _, time in nezha.frames if opcode == 0x1D)
    stop_time = next(time for opcode, _, time in nezha.frames if opcode == 0x5F)
    assert stop_time - zero_command >= 1000  # held until go_home returned
    assert motor._zero_offset == 300  # the zero offset before (0) + the distance from home (-1200) - the count before the command (-1500)
    nezha.now += 1000
    assert abs(await motor.encoder_tenths()) <= 30  # the shaft went on home
    healthy(nezha)


async def test_the_zero_command_takes_the_plain_pause(nezha):
    """After ``0x1D`` a read waits only the plain pause (the board needs no longer one, hardware note C15)."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor._acquire()
    _fill(motor._buf, 4, 0, 0x1D, 0, 0xF5, 0)
    motor._send(motor._buf)  # the frame and the call that ``go_home`` uses
    await motor.encoder_tenths()
    assert nezha.request_gaps == [(4, 6.0)]
    healthy(nezha)


# --- ``go_home`` keeps the student zero, holds the commands of its motor for 1 s, and ``home_position()`` ---


def _home_error(motor, expected_offset):
    """How far (tenths, signed, within half a turn) the motor's zero offset is from the exact one."""
    return (motor._zero_offset - expected_offset + 1800) % 3600 - 1800


async def test_the_first_go_home_keeps_the_student_zero(nezha):
    """The home lies 120 degrees on from the power-on pose and the shaft 80 degrees beyond that: the jump is exact, so the student zero (the
    pose that read 20 degrees) keeps its place: afterwards the home reads 100 degrees (120 - 20) and ``angle()`` of the shaft, now at home, too."""
    nezha.angles[4] = 2000
    nezha.home_count[4] = 1200
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.set_zero(20)
    assert motor.home_position() is None
    await motor.go_home()
    assert motor.home_position() == 100
    assert await motor.angle() == 100
    assert motor._zero_offset == (200 - 1200) % 3600
    healthy(nezha)


@pytest.mark.parametrize("distance", [1700, -1700, -1790, 1750])
async def test_the_first_go_home_far_from_home_is_off_by_the_capped_jump_only(nezha, distance):
    """From more than 155 degrees away the jump is capped (and on the minus side the first reads show -102 degrees): the zero is a few degrees
    off, never by the early reading."""
    nezha.angles[4] = 4000
    nezha.home_count[4] = 4000 - distance
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor.go_home()
    exact = (0 + distance - 4000) % 3600  # the zero offset with the exact distance (the zero offset before is 0)
    assert abs(_home_error(motor, exact)) <= 250, (distance, motor._zero_offset, exact)
    assert motor._zero_offset != (0 - 1020 - 4000) % 3600  # not the -102 degree reading
    healthy(nezha)


async def test_a_second_go_home_keeps_the_student_zero_exactly(nezha):
    """Once the count counts from home, the distance is the count before the command, wrapped: the zero offset does not change at all."""
    nezha.angles[4] = 2000
    nezha.home_count[4] = 700
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.set_zero(33)
    await motor.go_home()
    offset = motor._zero_offset
    home = motor.home_position()
    for count in (5000, 3600 * 7 + 1750, -3 * 3600 - 1750, 12, 0):  # far, near half a turn on the plus side, on the minus side, close, home
        nezha.angles[4] = count
        await bounded(motor.go_home())
        assert motor._zero_offset == offset, count
        assert motor.home_position() == home
        assert await motor.angle() == home
    healthy(nezha)


async def test_a_go_home_after_a_nezha_power_cycle_uses_the_jump(nezha):
    """If the Nezha was switched off and on since the last ``go_home``, the count counts from the power-on pose again: the wrapped count differs
    from the jump by more than 30 degrees, so the jump is used."""
    nezha.angles[4] = 100
    nezha.home_count[4] = 0
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor.go_home()
    offset = motor._zero_offset
    nezha.angles[4] = 0  # power cycle: the count starts at 0 at the pose the shaft has
    nezha.home_count[4] = -900  # the home lies 900 tenths back from that pose: the shaft is 900 tenths past it
    await bounded(motor.go_home())
    assert _home_error(motor, (offset + 900 - 0) % 3600) == 0
    healthy(nezha)


async def test_set_zero_moves_the_home_position(nezha):
    """The home stays where it is; its angle in the student's frame follows ``set_zero``."""
    nezha.angles[4] = 0
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor.go_home()
    assert motor.home_position() == 0
    nezha.angles[4] = 900  # the shaft turns 90 degrees clockwise from home
    motor.set_zero()
    assert motor.home_position() == 270
    motor.set_zero(10)  # the pose that reads 10 degrees now becomes the zero: the home reads 10 degrees less
    assert motor.home_position() == 260


async def test_go_home_returns_one_second_after_the_command_and_holds_turn_until_then(nezha):
    """A ``turn`` from another task during the drive is held, then acts: the model loses every move until 400 ms after the shaft arrived."""
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    results = []

    async def turner():
        await asyncio.sleep_ms(100)
        results.append(await motor.turn(90, CLOCKWISE))

    task = asyncio.create_task(turner())
    home_token = await motor.go_home()
    await bounded(task)
    zero_command = next(time for opcode, _, time in nezha.frames if opcode == 0x1D)
    move = next(time for opcode, _, time in nezha.frames if opcode == 0x70)
    assert move - zero_command >= 1000
    assert nezha.lost_commands == []
    assert home_token.is_expired and not home_token.was_completed  # the turn took the motor from go_home's wait
    assert results[0].was_completed
    healthy(nezha)


async def test_go_home_then_turn_in_one_task_turns(nezha):
    """The sequence a student writes: ``await go_home()``, then ``await turn(...)``: no command is lost."""
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor.go_home()
    start = nezha.count(4)
    token = await bounded(motor.turn(120, CLOCKWISE))
    assert token.was_completed
    assert nezha.count(4) - start == 1200
    assert nezha.lost_commands == []
    healthy(nezha)


async def test_go_to_waits_for_the_end_of_the_hold_too(nezha):
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    results = []

    async def mover():
        await asyncio.sleep_ms(100)
        results.append(await motor.go_to(90))

    task = asyncio.create_task(mover())
    await motor.go_home()
    await bounded(task)
    zero_command = next(time for opcode, _, time in nezha.frames if opcode == 0x1D)
    move = next(time for opcode, _, time in nezha.frames if opcode == 0x70)
    assert move - zero_command >= 1000
    assert nezha.lost_commands == [] and results[0].was_completed
    healthy(nezha)


async def test_start_and_stop_from_another_task_wait_and_go_out_in_order_and_the_other_motor_is_not_held(nezha):
    nezha.angles[4] = 1500
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    m3 = PlanetXSmartMotor(port=Nezha2.M3)

    async def commander():
        await asyncio.sleep_ms(100)
        m4.start(30, CLOCKWISE)
        m3.stop()
        m4.stop()
        m4.start(20, COUNTERCLOCKWISE)

    task = asyncio.create_task(commander())
    await m4.go_home()
    await task
    frames = [(opcode, port) for opcode, port, _ in nezha.frames if opcode in (0x60, 0x5F, 0x1D)]
    assert frames == [(0x1D, 4), (0x5F, 3), (0x60, 4), (0x5F, 4), (0x60, 4)]  # the stop of M3 went out at once, the three of M4 in order
    zero_command = nezha.frames[[opcode for opcode, _, _ in nezha.frames].index(0x1D)][2]
    assert [time - zero_command >= 1000 for opcode, port, time in nezha.frames if port == 4 and opcode in (0x60, 0x5F)] == [True] * 3
    assert nezha.lost_commands == []


async def test_a_command_of_a_held_motor_that_was_replaced_is_not_acted_on(nezha):
    """A ``turn`` held back by ``go_home`` that another task takes the motor from meanwhile does not send its move."""
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    results = []

    async def turner():
        await asyncio.sleep_ms(100)
        results.append(await motor.turn(90, CLOCKWISE))

    async def stopper():
        await asyncio.sleep_ms(150)
        motor.stop()

    tasks = [asyncio.create_task(turner()), asyncio.create_task(stopper())]
    await motor.go_home()
    await asyncio.gather(*tasks)
    assert results[0].is_expired and not results[0].was_completed
    assert 0x70 not in [opcode for opcode, _, _ in nezha.frames]
    healthy(nezha)


async def test_cancelling_go_home_releases_the_held_commands(nezha):
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    task = asyncio.create_task(motor.go_home())
    for _ in range(3):
        await asyncio.sleep_ms(10)
    motor.start(10, CLOCKWISE)  # held
    assert 0x60 not in [opcode for opcode, _, _ in nezha.frames]
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
    assert 0x60 in [opcode for opcode, _, _ in nezha.frames]  # sent when the hold ended
    motor.stop()  # goes out at once now
    assert nezha.frames[-1][0] == 0x5F


async def test_deinit_during_go_home_ends_it_without_an_error(nezha):
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)

    async def closer():
        await asyncio.sleep_ms(20)
        motor.deinit()

    task = asyncio.create_task(closer())
    token = await motor.go_home()
    await task
    assert token.is_expired and not token.was_completed
    assert nezha.frames[-1][0] == 0x5F  # the stop of ``deinit`` was held back and sent when ``go_home`` ended
    assert not Nezha2.M4.in_use


async def test_two_motors_go_home_at_the_same_time(nezha):
    """The hold is per motor, and the reads of both take turns."""
    nezha.angles.update({3: 1500, 4: -1200})
    nezha.home_count.update({3: 200, 4: 100})
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    tokens = await asyncio.gather(m3.go_home(), m4.go_home())
    assert all(token.was_completed for token in tokens)
    assert (m3._zero_offset, m4._zero_offset) == ((0 + 1300 - 1500) % 3600, (0 - 1300 + 1200) % 3600)
    healthy(nezha)


async def test_go_home_does_not_start_when_another_task_takes_the_motor_during_its_first_read(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)

    async def stopper():
        motor.stop()

    task = asyncio.create_task(stopper())
    token = await motor.go_home()
    await task
    assert token.is_expired and not token.was_completed
    assert 0x1D not in [opcode for opcode, _, _ in nezha.frames]
    assert motor.home_position() is None


# --- the stress script of the board (``code_stage4e.py``), checked on the model ---


def _load_stress_script():
    """The board script as a module. It starts nothing on the host (its ``asyncio.run`` is for CircuitPython only)."""
    path = pathlib.Path(__file__).parent.parent / "code_stage4e.py"
    spec = importlib.util.spec_from_file_location("code_stage4e", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_stress_script_passes_on_the_model(nezha, capsys):
    """Two motors, a poller each, random stops, 50 turns of varied size and speed per motor: no wrong value, no stalled turn, no read error, a
    healthy controller. The stops disturb reads, so the library made some of them again. Runs on ``VirtualTimeLoop``: every task sleeps for its
    own time, as on the board."""
    random.seed(20261220)
    nezha.timed = True
    script = _load_stress_script()
    loop = VirtualTimeLoop()
    nezha.follow(loop)
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    try:
        rig = loop.run_until_complete(asyncio.wait_for(script.run(motors, rounds=50), 3600))
    finally:
        loop.close()
    output = capsys.readouterr().out
    assert rig.failures == [] and rig.read_errors == 0, output[-2000:]
    assert "RESULT STRESS PASS" in output
    assert sum(rig.finished) + sum(rig.cut) == 100
    assert rig.stops > 50 and sum(rig.cut) > 0 and sum(rig.finished) > 20
    assert motors[0]._controller.retries > 0
    assert min(rig.reads) > 100
    healthy(nezha)
    assert nezha.unread_requests != []  # discarded replies were left behind, never fetched as another read's reply


# --- the firmware version line of the two motor benches (``code_stage4c.py``, ``code_stage4e.py``) ---


def _load_bench(name):
    """A board script as a module. It starts nothing on the host (its ``asyncio.run`` is for CircuitPython only)."""
    path = pathlib.Path(__file__).parent.parent / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_stress_script_prints_the_firmware_version(nezha, capsys):
    """The version request (opcode 0x88, port 0) goes through the controller object, so it waits out the pause after a command like a read, and
    the line shows the three bytes as ``V 1.0.3`` with the raw bytes."""
    script = _load_bench("code_stage4e")
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor.stop()  # a command right before: the version request must wait for the pause
    asyncio.run(script._print_driver_version(motor))
    assert capsys.readouterr().out == "Nezha motor controller firmware version: V 1.0.3 (raw 01 00 03)\n"
    assert [opcode for opcode, _, _ in nezha.frames] == [0x5F, 0x88]
    healthy(nezha)


def test_a_failed_version_read_is_printed_and_does_not_end_the_script(nezha, capsys):
    """A bus error while reading the version prints one line and returns: the bench goes on without the version."""
    script = _load_bench("code_stage4e")
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    nezha.fail_next_write = True
    asyncio.run(script._print_driver_version(motor))
    assert capsys.readouterr().out.startswith("Nezha motor controller firmware version: not read (OSError")
