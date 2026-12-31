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
from planetx import CLOCKWISE, COUNTERCLOCKWISE, TURNS, I2CDevice, MotorError, Nezha2, PlanetXSmartMotor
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
        self.start_moves = False  # True: a start frame 0x60 turns the shaft (with ``timed``-style travel) until a stop; False: it changes nothing
        self.limit_value = 900  # the speed limit last sent with 0x77: percent of top speed times 9, which is also degrees per second
        self.moving = {}  # port -> (time the move started, count at the start, count at the end, tenths per ms) while a timed move runs
        self.home_count = {}  # port -> the count of the motor's home pose in the motor's current frame (0 after a zero command; 0 if absent)
        self.homing = {}  # port -> (time the zero command arrived, the jump, the early reading or None) while the shaft rests and drives home
        self.home_rate = {}  # port -> tenths/ms override for homing speed (0.0 simulates a jammed shaft; absent uses ``_HOME_TENTHS_PER_MS``)
        self.lost_until = {}  # port -> time until which a command for that motor is lost
        self.lost_commands = []  # (opcode, port, time) of every command that reached the controller and was lost
        self.move_limits = []  # (port, limit value) of every relative move: the limit it took when its frame arrived (board: C23)
        self.behind_after_move = {}  # port -> tenths: the first angle reply after the next relative move of that port lies this far from the count
        self._behind_pending = {}  # at that move frame (board: the first reads of a turn can lie a few tenths behind the start, C23)
        self.hand_turned = set()  # ports whose shaft someone keeps turning by hand (the count moves at every look, also after a stop)
        self.construct_at_rest = True  # see the ``nezha`` fixture: a new motor is ready at once, its construction stop leaves no trace
        self.settle_after_move = {}  # port -> (overshoot tenths, duration ms): a timed relative move runs on past its end by the overshoot, then back in the duration
        self.start_shift = {}  # port -> tenths in the direction of the next relative move: the shaft stands this far on (or, negative, behind) where the last read said
        self._run_on = {}  # port -> (end count of the move, signed overshoot, duration) while the shaft is still on its way to the overshoot
        self._settling = {}  # port -> (end count, time the shaft reached the overshoot, signed overshoot, duration) while the shaft comes back
        self.reply_at_request = False  # True: an angle reply shows the count at the request, not at the fetch (the controller prepares its answer then)
        self._pending_count = None  # the count taken at the request when ``reply_at_request``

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
        if port in self.hand_turned:  # someone turns the shaft by hand: every look at the count finds it 5 tenths on
            self.angles[port] += 5
        if port in self.moving:
            start, from_count, to_count, rate = self.moving[port]
            travelled = int((self.now - start) * rate)
            if travelled >= abs(to_count - from_count):
                self.angles[port] = to_count
                del self.moving[port]
                if port in self._run_on:
                    end_count, signed, duration = self._run_on.pop(port)
                    self._settling[port] = (end_count, start + abs(to_count - from_count) / rate, signed, duration)
            else:
                self.angles[port] = from_count + (travelled if to_count > from_count else -travelled)
        if port in self._settling:  # the shaft ran on past the end of its move and comes back at a steady pace
            end_count, reached, signed, duration = self._settling[port]
            fraction = (self.now - reached) / duration
            if fraction >= 1:
                self.angles[port] = end_count
                del self._settling[port]
            else:
                self.angles[port] = end_count + int(signed * (1 - fraction))
        if port in self.homing:
            start, jump, early = self.homing[port]
            elapsed = self.now - start
            if elapsed < _REST_MS:
                self.angles[port] = early if early is not None and elapsed < _EARLY_MS else jump
            else:
                rate = self.home_rate.get(port, _HOME_TENTHS_PER_MS)
                left = max(0.0, abs(jump) - (elapsed - _REST_MS) * rate)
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
            self._pending_count = self.count(port) if self.reply_at_request and opcode == 0x46 and port else None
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
            self._settling.pop(port, None)  # a new command takes the shaft from where it is: the run-on of the earlier move is over
            self._run_on.pop(port, None)
            if self.now < self.lost_until.get(port, 0.0):
                # During the drive home the motor ignores a stop and loses a move or a second zero command, and it loses moves until 400 ms
                # after the shaft arrived (board, ``code_stage4d.py`` M9, M13, M15, M20). A start there parks the shaft just past home on the
                # board; here it is lost as well.
                self.lost_commands.append((opcode, port, self.now))
                return
        value = (high << 8) | low
        if opcode == 0x70:  # relative move: mode 2 degrees, 1 turns; direction byte 1 clockwise (count rises), 2 counterclockwise
            self.move_limits.append((port, self.limit_value))
            shift = self.start_shift.pop(port, 0)  # the move ends at the shaft's true position at its frame plus the amount (board, run 42)
            self.angles[port] += shift if arg == 1 else -shift
            if port in self.behind_after_move:
                self._behind_pending[port] = self.angles[port] + self.behind_after_move.pop(port)
            if frame[6] == 3:  # a timed turn (unit SECONDS): ``value`` seconds at the speed limit, ``limit_value / 100`` tenths per ms
                tenths = int(value * 1000 * self.limit_value / 100)
            else:
                tenths = value * (3600 if frame[6] == 1 else 10)
            delta = tenths if arg == 1 else -tenths
            if self.timed:
                end_count = self.angles[port] + delta
                if port in self.settle_after_move and frame[6] != 3:
                    overshoot, duration = self.settle_after_move[port]
                    signed = overshoot if delta > 0 else -overshoot
                    self._run_on[port] = (end_count, signed, duration)
                    end_count += signed
                self.moving[port] = (self.now, self.angles[port], end_count, self.limit_value / 100)
            else:
                self.angles[port] += delta
        elif opcode == 0x60 and self.start_moves:  # start: the shaft runs at ``high`` percent of 900 tenths per second until a stop
            self.moving[port] = (self.now, self.angles[port], self.angles[port] + (10**9 if arg == 1 else -(10**9)), high * 9 / 100)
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
            rate = self.home_rate.get(port, _HOME_TENTHS_PER_MS)
            arrival = self.now + (_REST_MS + abs(jump) / rate if jump and rate > 0 else 0.0)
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
            if port in self._behind_pending:
                value = self._behind_pending.pop(port)
            else:
                value = self.count(port) if self._pending_count is None else self._pending_count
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
    monkeypatch.setattr(motor_module, "time", types.SimpleNamespace(sleep=model.sleep))
    monkeypatch.setattr(i2c_module, "time", types.SimpleNamespace(sleep=model.sleep))
    monkeypatch.setattr(asyncio, "sleep_ms", model.sleep_ms, raising=False)
    original_init = PlanetXSmartMotor.__init__

    def init_at_rest(self, *, port):
        """With ``model.construct_at_rest`` (the default), a new motor counts as standing still and its construction leaves no trace in the
        model or in the cool-down: the tests below were written for a motor that is ready at once. Tests of the construction set it False."""
        if not model.construct_at_rest:
            original_init(self, port=port)
            return
        frames = len(model.frames)
        saved = (dict(model.last_command), model.last_any_command, dict(model.sensitive_until))
        before = motor_module._controllers.get((port.i2c, port.motor_controller_address))
        read_after = None if before is None else before._cooldown_expiry
        original_init(self, port=port)
        del model.frames[frames:]
        model.last_command, model.last_any_command, model.sensitive_until = saved
        self._controller._cooldown_expiry = read_after if read_after is not None else (model.ticks_ms() - 1) & 0x1FFFFFFF
        self._at_rest_from = model.ticks_ms()  # at rest from now on

    monkeypatch.setattr(PlanetXSmartMotor, "__init__", init_at_rest)
    return model


def healthy(model):
    """The model is alive, no rule was broken, and every read request came more than 3.9 ms after the last command (for any motor): the
    cool-down of the library."""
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


async def test_a_turn_of_whole_turns_ends_at_its_count_also_when_polls_are_more_than_a_turn_apart(nezha, monkeypatch):
    """Two turns are 7200 tenths of the count, not "back at the start angle": the wait compares the count with start + 7200, so a poll interval
    longer than one turn of travel (here 700 ms at 900 degrees per second) neither ends the turn early nor loses a turn."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    monkeypatch.setattr("planetx.motor._POLL_MS", 700)
    start = nezha.angles[3]
    token = await bounded(motor.turn(2, CLOCKWISE, speed=100, unit=TURNS))
    assert token.was_completed
    assert abs(nezha.count(3) - (start + 7200)) <= 30
    healthy(nezha)


@pytest.mark.parametrize("poll_ms", [29, 41])
async def test_turn_polls_at_its_interval_far_from_the_end_and_back_to_back_in_its_last_50_ms(nezha, monkeypatch, poll_ms):
    """Alex, 2026-12-20/21: poll every ``_POLL_MS`` while the end is far, and at once when the estimated time to the end (from the last two
    reads) is less than 50 ms, whatever ``_POLL_MS`` is. Reads are counted by their request frames; the first one is the start read."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    monkeypatch.setattr("planetx.motor._POLL_MS", poll_ms)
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


async def test_set_zero_without_argument_stops_settles_and_sets_resting_zero(nezha):
    """``set_zero()`` with default ``stop_settle=True`` stops a running move, waits for stillness, and sets 0° to the resting pose."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    started = motor.start(30, CLOCKWISE)
    await asyncio.sleep_ms(100)
    token = await motor.set_zero()
    assert started.is_expired
    assert token.was_completed and not token.is_expired
    assert await motor.angle() == 0
    healthy(nezha)


async def test_set_zero_stop_settle_false_leaves_running_move_alone(nezha):
    """``set_zero(stop_settle=False)`` shifts the zero mark on the fly without stopping or expiring a running command."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    running = motor.start(30, CLOCKWISE)
    frames_before = len(nezha.frames)
    z1 = await motor.set_zero(45, stop_settle=False)
    assert z1.was_completed and z1.is_expired
    assert not running.is_expired
    assert len(nezha.frames) == frames_before  # pure arithmetic: no I2C frame
    z2 = await motor.set_zero(stop_settle=False)
    assert z2.was_completed and z2.is_expired
    assert not running.is_expired
    assert 0x5F not in [opcode for opcode, _, _ in nezha.frames[frames_before:]]
    motor.stop()
    healthy(nezha)


async def test_set_zero_preempted_during_settle_leaves_zero_unchanged(nezha):
    """If another command takes over while ``set_zero()`` is waiting to settle, ``_zero_offset`` stays unchanged and ``was_completed`` is false."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.start(30, CLOCKWISE)
    nezha.hand_turned.add(4)  # keep shaft moving during settle so the stopper wins cleanly
    original_offset = motor._zero_offset

    async def stopper():
        await asyncio.sleep_ms(30)
        motor.stop()

    task = asyncio.create_task(stopper())
    token = await motor.set_zero()
    await task
    assert token.is_expired and not token.was_completed
    assert motor._zero_offset == original_offset
    healthy(nezha)


@pytest.mark.parametrize("command", ["start", "stop"])
@pytest.mark.parametrize("read", ["angle", "motor_count_tenths", "speed", "angular_velocity"])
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
    """``ticks_ms`` wraps at 2**29: a command one tick before the wrap stamps tick 2, and the read just before the wrap still waits it out."""
    nezha.now = float((1 << 29) - 1)
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.stop()
    await motor.angle()
    assert nezha.request_gaps == [(4, 6.0)]
    healthy(nezha)


def test_cooldown_constants_and_remaining_boundaries(nezha):
    """``_COOLDOWN_TICKS`` must not exceed ``_MAX_COOLDOWN_TICKS``, and ``_cooldown_remaining`` must respect boundaries and 2**29 wrap."""
    cooldown = motor_module._COOLDOWN_TICKS
    max_cooldown = motor_module._MAX_COOLDOWN_TICKS
    mask = motor_module._TICKS_MASK
    assert 0 < cooldown <= max_cooldown

    nezha.now = 100.0
    assert motor_module._cooldown_remaining(100) == 0
    assert motor_module._cooldown_remaining(99) == 0
    assert motor_module._cooldown_remaining(100 + cooldown) == cooldown
    assert motor_module._cooldown_remaining(100 + max_cooldown) == max_cooldown
    assert motor_module._cooldown_remaining(100 + max_cooldown + 1) == 0

    # Across the 2**29 wrap boundary:
    nezha.now = float(mask - 2)
    assert motor_module._cooldown_remaining((mask - 2 + cooldown) & mask) == cooldown
    assert motor_module._cooldown_remaining((mask - 3) & mask) == 0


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
    count = await motor.motor_count_tenths()
    await task
    assert count == 1000
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x46, 4), (0x5F, 4), (0x46, 4)]
    assert len(nezha.fetch_gaps) == 1  # the first reply was never fetched
    assert len(nezha.unread_requests) == 1
    assert nezha.frames[2][2] - nezha.frames[1][2] > 3.9  # the cool-down after the stop
    healthy(nezha)


async def test_a_command_never_waits_for_a_read(nezha):
    """A ``stop()`` of another motor, sent from another task in the middle of a read, goes out at once: no blocking sleep, no wait for the reader."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    other = PlanetXSmartMotor(port=Nezha2.M4)

    async def stopper():
        other.stop()

    task = asyncio.create_task(stopper())
    assert await motor.motor_count_tenths() == 1000
    await task
    assert nezha.sleeps == []
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x46, 3), (0x5F, 4), (0x46, 3)]  # the stop wiped the reply, so the read repeated
    healthy(nezha)


async def test_a_task_that_keeps_sending_commands_makes_the_read_raise(nezha):
    """The 6th interference of one read raises ``RuntimeError``: it must not wait for ever on a task that commands every millisecond."""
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
    """A task that sends one command into the window of every request of the read ends it too, after the fifth discarded reply."""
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
    assert len(nezha.unread_requests) == 5  # five requests were replaced; the sixth was disturbed too and the read gave up
    assert nezha.violations == []


async def test_start_during_another_motors_read_goes_out_at_once_and_that_read_asks_again(nezha):
    """``start`` is a plain call: it takes no lock and goes out at once, also into the window of another motor's read. That read sees the
    frame (``_frames``), discards its reply and asks again after the cool-down, so it still returns the right count."""
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)

    reader = asyncio.create_task(m3.motor_count_tenths())
    await asyncio.sleep_ms(0)  # m3's request is out and its read sits in the settle wait
    token = m4.start(30, CLOCKWISE)  # no ``await``: the frame goes out here
    assert not token.is_expired
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x46, 3), (0x60, 4)]
    assert await reader == 1000
    assert m3._controller.retries == 1
    assert len(nezha.unread_requests) == 1  # the first request stays behind unread; the second one was answered
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x46, 3), (0x60, 4), (0x46, 3)]
    healthy(nezha)


async def test_two_readers_take_turns_and_every_reply_is_its_own(nezha):
    """Tasks that poll different motors at once: one reply buffer, so the reads are serialized; no request is replaced before its fetch."""
    nezha.angles.update({3: 300, 4: 400})
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)

    async def poll(motor, expected):
        return [await motor.motor_count_tenths() for _ in range(6)] == [expected] * 6

    assert await asyncio.gather(poll(m3, 300), poll(m4, 400)) == [True, True]
    assert nezha.unread_requests == []
    assert len(nezha.fetch_gaps) == 12
    healthy(nezha)


async def test_a_zero_angle_is_read_twice_and_a_zero_speed_once(nezha):
    """A zero angle may be a stray reply, so it is read once more (and then accepted); a zero speed is normal and never read again."""
    nezha.angles[4] = 0
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    assert await motor.motor_count_tenths() == 0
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
    assert await motor.motor_count_tenths() == 1000
    assert len(nezha.unread_requests) == 1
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
    await motor.set_zero(45)
    token = await motor.go_home()
    assert token.was_completed and not token.is_expired
    assert abs(await motor.motor_count_tenths()) <= 30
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


async def test_a_stop_during_go_home_expires_its_token_without_sending_a_delayed_stop(nezha):
    """Another task stops the motor while the shaft drives home: the shaft still completes the drive home (``was_completed`` is true) while
    ``is_expired`` reflects that ``stop`` took ownership, no delayed stop frame is queued, and the student zero is shifted as without the stop."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = -1500
    nezha.home_count[4] = -300  # the home lies at count -300 of the power-on frame, so the shaft is 1200 tenths on the minus side of it

    async def stop_soon():
        await asyncio.sleep_ms(60)
        motor.stop()

    stopper = asyncio.create_task(stop_soon())
    token = await motor.go_home()
    await stopper
    assert token.is_expired and token.was_completed
    zero_index = next(i for i, (opcode, _, _) in enumerate(nezha.frames) if opcode == 0x1D)
    assert 0x5F not in [opcode for opcode, _, _ in nezha.frames[zero_index:]]
    assert motor._zero_offset == 300  # the zero offset before (0) + the distance from home (-1200) - the count before the command (-1500)
    nezha.now += 1000
    assert abs(await motor.motor_count_tenths()) <= 30  # the shaft went on home
    healthy(nezha)


async def test_the_zero_command_takes_the_plain_pause(nezha):
    """After ``0x1D`` a read waits only the plain pause (the board needs no longer one, hardware note C15)."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor._controller.motion_async(motor._acquire(), _fill(motor._async_command_buf, 4, 0, 0x1D, 0, 0xF5, 0))  # the frame and the call that ``go_home`` uses
    motor._controller.end_homing(4)
    await motor.motor_count_tenths()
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
    await motor.set_zero(20)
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
    await motor.set_zero(33)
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


def test_keep_student_zero_handles_zero_and_half_turn_seams(nezha):
    """When already homed, opposite signs across 0° (e.g. +0.2° vs -0.1°) or ±180° (split near half a turn) must still recognize the
    same reference frame and keep ``_zero_offset`` unchanged; a genuine shift (> 30°) must update ``_zero_offset``."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor._homed = True
    motor._zero_offset = 1234
    # Same frame across the 0° seam and ±180° seam (including multi-turn ``before`` values):
    for before, jump in (
        (2, -1),
        (-2, 1),
        (3600 * 3 + 5, -5),
        (-3600 * 2 - 5, 5),
        (1780, -1624),
        (-1780, 1570),
        (3600 * 4 + 1780, -1624),
    ):
        motor._zero_offset = 1234
        motor._keep_student_zero(before, jump)
        assert motor._zero_offset == 1234, (before, jump)
    # Genuine reference-frame shift (> 30°): must update ``_zero_offset`` by ``jump - before`` mod 3600.
    for before, jump in ((0, 900), (100, -800), (0, 1800)):
        motor._zero_offset = 1234
        motor._keep_student_zero(before, jump)
        assert motor._zero_offset == (1234 + jump - before) % 3600, (before, jump)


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
    await motor.set_zero()
    assert motor.home_position() == 270
    await motor.set_zero(10)  # the pose that reads 10 degrees now becomes the zero: the home reads 10 degrees less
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
    assert home_token.is_expired and home_token.was_completed  # homing still physically completed, while the turn took ownership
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


async def test_start_during_go_home_raises_without_taking_the_motor_and_the_other_motor_is_not_homing(nezha):
    """A ``start`` for the motor that ``go_home`` is driving raises ``MotorError`` and sends nothing; it does not expire ``go_home``'s token.
    Another motor is not held. After ``go_home`` returns, ``start`` works again."""
    nezha.angles[4] = 1500
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    tokens = {}

    async def starter():
        await asyncio.sleep_ms(100)
        with pytest.raises(MotorError, match="driving home"):
            m4.start(30, CLOCKWISE)
        m3.stop()  # goes out at once while M4 is still held
        tokens["m3"] = m3.start(20, COUNTERCLOCKWISE)

    task = asyncio.create_task(starter())
    home_token = await m4.go_home()
    await task
    assert not home_token.is_expired and home_token.was_completed
    assert not tokens["m3"].is_expired
    tokens["m4"] = m4.start(20, COUNTERCLOCKWISE)  # the hold is over
    assert not tokens["m4"].is_expired and home_token.is_expired
    frames = [(opcode, port) for opcode, port, _ in nezha.frames if opcode in (0x60, 0x5F, 0x1D)]
    assert frames == [(0x1D, 4), (0x5F, 3), (0x60, 3), (0x60, 4)]  # nothing of the refused M4 start went out
    assert nezha.lost_commands == []


async def test_a_command_of_a_homing_motor_that_was_replaced_is_not_acted_on(nezha):
    """A ``turn`` held back by ``go_home`` that another task takes the motor from meanwhile exits promptly and does not send its move."""
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    results = []

    async def turner():
        await asyncio.sleep_ms(100)
        token = await motor.turn(90, CLOCKWISE)
        results.append((token, nezha.now))

    async def stopper():
        await asyncio.sleep_ms(150)
        motor.stop()

    tasks = [asyncio.create_task(turner()), asyncio.create_task(stopper())]
    await motor.go_home()
    await asyncio.gather(*tasks)
    token, finished_at = results[0]
    assert token.is_expired and not token.was_completed
    assert finished_at < 300  # returned promptly on expiry rather than waiting out the 1 s hold
    assert 0x70 not in [opcode for opcode, _, _ in nezha.frames]
    healthy(nezha)


async def test_cancelling_go_home_releases_the_hold(nezha):
    nezha.angles[4] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    task = asyncio.create_task(motor.go_home())
    for _ in range(3):
        await asyncio.sleep_ms(10)
    with pytest.raises(MotorError, match="driving home"):
        motor.start(10, CLOCKWISE)
    assert 0x60 not in [opcode for opcode, _, _ in nezha.frames]
    task.cancel()
    await asyncio.gather(task, return_exceptions=True)
    live = motor.start(10, CLOCKWISE)  # hold ended: the start goes out now
    assert not live.is_expired
    assert nezha.frames[-1][0] == 0x60
    motor.stop()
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
    zero_index = next(i for i, (opcode, _, _) in enumerate(nezha.frames) if opcode == 0x1D)
    assert 0x5F not in [opcode for opcode, _, _ in nezha.frames[zero_index:]]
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


async def test_go_home_raises_motor_error_and_releases_hold_when_shaft_is_stalled(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 1200
    nezha.home_rate[4] = 0.0
    with pytest.raises(MotorError, match="did not reach home"):
        await motor.go_home()
    assert 2000 <= nezha.now < 2200
    assert motor._at_rest_from is None
    assert not (motor._controller._homing & (1 << 4))
    healthy(nezha)


async def test_stalled_go_home_still_raises_motor_error_when_expired(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 1200
    nezha.home_rate[4] = 0.0

    async def stop_soon():
        await asyncio.sleep_ms(60)
        motor.stop()

    stopper = asyncio.create_task(stop_soon())
    with pytest.raises(MotorError, match="did not reach home"):
        await motor.go_home()
    await stopper
    assert 2000 <= nezha.now < 2200
    assert motor._at_rest_from is None
    assert not (motor._controller._homing & (1 << 4))
    healthy(nezha)


async def test_slow_go_home_between_hold_and_timeout_completes_without_extra_sleep(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 1300
    nezha.home_rate[4] = 1.0  # ~1340ms to reach home (> 1000ms hold, < 2000ms timeout)
    token = await motor.go_home()
    assert token.was_completed and not token.is_expired
    assert 1300 <= nezha.now < 1500
    assert motor._at_rest_from is not None
    healthy(nezha)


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
    healthy controller. The stops disturb reads, so the library made some of them again. Both counts start at 0, as after a power cycle; the
    preparation turns motor 1 counterclockwise and motor 2 clockwise until no window holds 0. Runs on ``VirtualTimeLoop``: every task sleeps
    for its own time, as on the board."""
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
    assert rig.centers[0] < -3 * script._WINDOW and rig.centers[1] > 3 * script._WINDOW  # no window holds 0
    assert f"stray zeros in the preparation {rig.stray_zeros_before};" in output
    assert sum(rig.finished) + sum(rig.cut) == 100
    assert rig.stops > 50 and sum(rig.cut) > 0 and sum(rig.finished) > 20
    assert motors[0]._controller.retries > 0
    assert min(rig.reads) > 100
    healthy(nezha)
    assert nezha.unread_requests != []  # discarded replies were left behind, never fetched as another read's reply


@pytest.mark.parametrize("trace_on", [False, True])
def test_the_stress_script_records_the_bus_only_when_its_trace_switch_is_on(nezha, capsys, monkeypatch, trace_on):
    """``TRACE`` is off by default (the clean stress runs carry the real load): then the run prints no all-zero reply count and leaves the
    controller's ``read`` and device as they are; with it on the count line is printed and the controller's ``read`` is wrapped."""
    random.seed(20261230)
    nezha.timed = True
    script = _load_stress_script()
    assert script.TRACE is False
    monkeypatch.setattr(script, "TRACE", trace_on)
    loop = VirtualTimeLoop()
    nezha.follow(loop)
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    original_read = motors[0]._controller.read
    try:
        rig = loop.run_until_complete(asyncio.wait_for(script.run(motors, rounds=5), 3600))
    finally:
        loop.close()
    output = capsys.readouterr().out
    assert rig.failures == [] and "RESULT STRESS PASS" in output, output[-1500:]
    assert ("all-zero angle replies" in output) is trace_on
    assert (motors[0]._controller.read != original_read) is trace_on
    healthy(nezha)


async def test_the_stress_script_traces_a_stray_zero_and_leaves_the_reads_unchanged(nezha, capsys):
    """The bus trace of the stress script: a first angle reply of 0 and a nonzero repeat print one ``STRAY ZERO`` line with the motor, then
    the last bus events, ending with the zero reply and the repeat; the read still returns the repeat's value, and a normal read prints
    nothing."""
    script = _load_stress_script()
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    trace = script._BusTrace(motor._controller)
    nezha.angles[3] = 4321
    assert await motor.motor_count_tenths() == 4321
    assert capsys.readouterr().out == ""
    replies = iter([0, 1234])
    original = nezha.readfrom_into

    def first_zero(address, buf):
        original(address, buf)
        value = next(replies, None)
        if value is not None:
            buf[:] = value.to_bytes(4, "little")
    nezha.readfrom_into = first_zero
    trace.phase = "test"
    assert await motor.motor_count_tenths() == 1234
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("STRAY ZERO in the test on M3, ")
    assert lines[-3].endswith("R 0x46 M3 00 00 00 00")
    assert lines[-2].endswith("W 0x46 M3 ")
    assert lines[-1].endswith("R 0x46 M3 D2 04 00 00") and "     0.00 ms" in lines[-1]
    assert trace.zero_fetches == 1 and motor._controller.stray_zeros == 1
    healthy(nezha)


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


# --- the stop at construction, the settle before a move, ``wait_for_halt``, the target speed skip, the stray-zero counter ---


async def test_construction_stops_the_motor_and_the_first_move_settles_first(nezha):
    """A new motor sends a stop at once (a motor left running by an older program stops before any command), and its first move stops it again
    and reads until the shaft stands still before it reads its start."""
    nezha.construct_at_rest = False
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    assert [(opcode, port) for opcode, port, _ in nezha.frames] == [(0x5F, 4)]
    token = await motor.turn(90, CLOCKWISE)
    assert token.was_completed
    opcodes = [opcode for opcode, port, _ in nezha.frames if port == 4]
    assert opcodes[:2] == [0x5F, 0x5F] and opcodes.index(0x70) > 4  # the settle reads come between the stop and the move
    assert motor._at_rest_from is not None
    healthy(nezha)


def test_construction_with_no_nezha_on_the_bus_raises_and_leaves_the_port_free(nezha):
    nezha.construct_at_rest = False
    nezha.fail_next_write = True
    with pytest.raises(OSError):
        PlanetXSmartMotor(port=Nezha2.M4)
    assert Nezha2.M4.in_use is False
    PlanetXSmartMotor(port=Nezha2.M4)  # the port can be used again


async def test_a_turn_that_replaces_a_running_turn_stops_and_settles_and_ends(nezha):
    """The hazard of a move sent while the shaft still turns: the start read lies a few ms before the move frame, so without the settle the
    wait for "read start + amount" never ends (the model turns 9 tenths per ms at 100 percent). With it, the new turn stops the old one, waits
    until the shaft stands still, and ends at its own amount from there."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    first = asyncio.create_task(motor.turn(5, CLOCKWISE, unit=TURNS))
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    for _ in range(30):  # 300 ms into the first turn, in small steps so that its polls run too
        await asyncio.sleep_ms(10)
    assert 3 in nezha.moving
    token = await bounded(motor.turn(90, CLOCKWISE))
    assert (await first).is_expired
    assert token.was_completed
    stop = max(time for opcode, port, time in nezha.frames if opcode == 0x5F and port == 3)
    second = max(time for opcode, port, time in nezha.frames if opcode == 0x70 and port == 3)
    assert second - stop >= 20  # the move went out only after the settle reads had seen the shaft still for 20 ms
    assert motor._at_rest_from is not None
    healthy(nezha)


async def test_after_a_completed_turn_and_a_pause_the_next_turn_does_not_settle(nezha):
    """A move that arrived leaves the shaft standing at its target: a move that starts after the pause of ``_ARRIVAL_SETTLE_MS`` reads once,
    with no stop and no settle reads. (Right after the arrival it waits for stillness first: ``test_planetx_turn_after_arrival.py``.)"""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(90, CLOCKWISE)
    await asyncio.sleep_ms(motor_module._ARRIVAL_SETTLE_MS)
    count = len(nezha.frames)
    await motor.turn(45, COUNTERCLOCKWISE)
    assert [opcode for opcode, _, _ in nezha.frames[count:]][:2] == [0x46, 0x70]  # one start read; the same speed, so no 0x77
    healthy(nezha)


async def test_a_shaft_that_never_stands_still_raises_motor_error_after_1_s(nezha):
    """A shaft turned by hand after the stop: the settle gives up after about 1 s with ``MotorError`` (also a ``RuntimeError``)."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor.start(30, CLOCKWISE)
    nezha.hand_turned.add(3)
    started = nezha.now
    with pytest.raises(MotorError, match="did not stand still"):
        await motor.turn(90, CLOCKWISE)
    assert 1000 <= nezha.now - started < 1100
    assert issubclass(MotorError, RuntimeError)
    assert 0x70 not in [opcode for opcode, _, _ in nezha.frames]
    healthy(nezha)


async def test_wait_for_halt_reports_still_and_times_out_while_the_shaft_moves(nezha):
    """``wait_for_halt`` sends nothing: True once the shaft stands still, False after its timeout while the shaft is turned by hand."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    count = len(nezha.frames)
    assert await motor.wait_for_halt() is True
    nezha.hand_turned.add(3)
    started = nezha.now
    assert await motor.wait_for_halt(timeout_ms=200) is False
    assert 200 <= nezha.now - started < 260
    assert {opcode for opcode, _, _ in nezha.frames[count:]} == {0x46}
    with pytest.raises(TypeError):
        await motor.wait_for_halt(timeout_ms=0.2)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        await motor.wait_for_halt(timeout_ms=True)
    with pytest.raises(ValueError):
        await motor.wait_for_halt(timeout_ms=-1)
    healthy(nezha)


async def test_the_target_speed_frame_is_skipped_while_the_controller_holds_that_value(nezha):
    """``0x77`` goes out only when the value changes: two turns at 50 send one; a turn of the other motor at 50 sends none (one setting for
    the controller); 80 sends one; a ``start``, a stop and ``go_home`` keep it (they do not change the setting); after a failed write the value
    is sent again."""
    m3, m4 = PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)

    def limits():
        return [opcode for opcode, _, _ in nezha.frames if opcode == 0x77]

    await m3.turn(30, CLOCKWISE, speed=50)
    await m3.turn(30, COUNTERCLOCKWISE, speed=50)
    await m4.turn(30, CLOCKWISE, speed=50)
    assert len(limits()) == 1
    await m4.turn(30, COUNTERCLOCKWISE, speed=80)
    assert len(limits()) == 2
    m3.start(10, CLOCKWISE)
    m3.stop()
    await m3.go_home()
    await m4.turn(30, CLOCKWISE, speed=80)
    assert len(limits()) == 2
    nezha.fail_next_write = True
    with pytest.raises(OSError):
        m4.stop()
    await m4.turn(30, COUNTERCLOCKWISE, speed=80)
    assert len(limits()) == 3
    assert [limit for _, limit in nezha.move_limits] == [450, 450, 450, 720, 720, 720]
    healthy(nezha)


async def test_a_stray_zero_angle_that_the_retry_catches_is_counted(nezha):
    """The zero retry: a first reply of 0 and a second nonzero one count as one stray zero; a real 0 (read twice) does not count."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    controller = motor._controller
    replies = iter([0, 1234])
    original = nezha.readfrom_into

    def first_zero(address, buf):
        original(address, buf)
        value = next(replies, None)
        if value is not None:
            buf[:] = value.to_bytes(4, "little")
    nezha.readfrom_into = first_zero
    assert await motor.motor_count_tenths() == 1234
    assert controller.stray_zeros == 1
    nezha.readfrom_into = original
    nezha.angles[3] = 0
    assert await motor.motor_count_tenths() == 0
    assert controller.stray_zeros == 1
    healthy(nezha)



def _bench_with_stub_display(nezha, monkeypatch):
    """``code_stage4c.py``, loaded with stand-ins for the board-only modules: ``supervisor`` on the model's clock, and ``display`` and ``leds``
    as modules in which any attribute, call or item is a harmless dummy. Skips the test when the bench does not import on the host."""
    import sys

    monkeypatch.setitem(sys.modules, "supervisor", types.SimpleNamespace(ticks_ms=nezha.ticks_ms))

    class _Dummy:
        def __getattr__(self, name):
            return _Dummy()

        def __call__(self, *args, **kwargs):
            return _Dummy()

        def __getitem__(self, key):
            return _Dummy()

    class _Anything(types.ModuleType):
        def __getattr__(self, name):
            return _Dummy()

    for name in ("display", "leds"):
        monkeypatch.setitem(sys.modules, name, _Anything(name))
    try:
        return _load_bench("code_stage4c")
    except ImportError as error:  # a board-only module the host cannot provide
        pytest.skip(f"code_stage4c.py does not import on the host: {error}")


async def test_bench_experiment_10_passes_on_the_model(nezha, monkeypatch):
    """``code_stage4c.py`` E10 runs on the model with a minimal rig: every move after a running move or a stop ends, and ``wait_for_halt``
    reports still. The model stops a shaft at once (no coast), so this checks the script's flow and bounds, not the board's settle times."""
    bench = _bench_with_stub_display(nezha, monkeypatch)
    monkeypatch.setattr(bench, "time", types.SimpleNamespace(monotonic=lambda: nezha.now / 1000))
    nezha.timed = True
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(now=lambda: int(nezha.now)),
        begin=lambda steps: None, advance=lines.append, say=lines.append,
    )
    verdict, summary = await bounded(bench.exp10_move_while_the_shaft_still_turns(rig))
    assert verdict == "PASS", (summary, lines)
    healthy(nezha)


async def test_bench_autorun_waits_for_button_c_before_a_watched_experiment(nezha, monkeypatch):
    """``code_stage4c.py``: before an experiment of ``AUTORUN_WAIT_FOR`` the run scrolls "<number> - press C" until button C sets the flag,
    then takes the display over, which ends the scroll."""
    bench = _bench_with_stub_display(nezha, monkeypatch)

    class _Display:  # a scroll with ``loop=True`` runs until another display call: here ``clear``
        def __init__(self):
            self.text = None
            self.cleared = False

        async def scroll_string(self, text, color, *, loop):
            self.text = text
            while not self.cleared:
                await asyncio.sleep(0.01)

        def clear(self):
            self.cleared = True

    rig = types.SimpleNamespace(d=_Display())
    pressed = [True]  # a press from before the wait does not count
    waiting = asyncio.ensure_future(bench._wait_for_button_c(rig, pressed, 10))
    await asyncio.sleep(1.0)
    assert not waiting.done()
    assert rig.d.text == "10 - press C"
    assert not rig.d.cleared
    pressed[0] = True
    await bounded(waiting)
    assert rig.d.cleared


async def test_bench_experiment_11_runs_on_the_model(nezha, monkeypatch, capsys):
    """``code_stage4c.py`` E11 on the model: every motor and speed gives a driven and a stop trace, printed as ``TRACE`` lines, and an
    informative verdict. The model's shaft stops at once, so the rule sees no coast; this checks the script's flow, not the board's data."""
    bench = _bench_with_stub_display(nezha, monkeypatch)
    monkeypatch.setattr(bench, "time", types.SimpleNamespace(monotonic_ns=lambda: int(nezha.now * 1_000_000)))
    nezha.timed = True
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(stop=lambda: None),
        begin=lambda steps: None, advance=lines.append, say=lines.append,
    )
    verdict, summary = await asyncio.wait_for(bench.exp11_low_speed_coast(rig), 60)
    assert verdict == "INFO", (summary, lines)
    printed = capsys.readouterr().out
    for name in ("M3", "M4"):
        for speed in bench._E11_SPEEDS:
            assert f"TRACE E11 {name} {speed}% driven:" in printed
            assert f"TRACE E11 {name} {speed}% stop:" in printed
    healthy(nezha)


def test_bench_experiment_11_rule_and_stats_on_made_up_traces(nezha, monkeypatch):
    """The copy of the stillness rule in E11 and its numbers: a count that creeps 1 tenth every 7 ms is never still; a count that stops is
    still 20 ms after its last move by more than 2 tenths."""
    bench = _bench_with_stub_display(nezha, monkeypatch)
    creep = [(t * 7000, t) for t in range(50)]
    assert bench._e11_still_rule(creep) is None
    stops = [(t * 7000, min(t, 10) * 5) for t in range(30)]  # +5 tenths per read until read 10, then flat
    assert bench._e11_still_rule(stops) == (91000, 50)  # read 10 at 70 ms starts the quiet stretch; read 13 at 91 ms is 21 ms later
    stats = bench._e11_stats(stops)
    assert stats["travel"] == 50
    assert stats["last_change_ms"] == 70
    assert stats["settled_ms"] == 63
    assert stats["longest_flat_ms"] == 133


# --- a shaft that does not start to turn: no motor in the port, a held shaft, a speed too low ---


@pytest.mark.parametrize("command", ["turn", "go_to"])
async def test_a_move_whose_shaft_does_not_start_stops_the_motor_and_raises(nezha, command):
    """The model loses every command for M3, so its count stays (as on an empty port, where the count reads 0): half a second after the
    move frame the call sends a stop and raises ``MotorError`` naming the port, instead of waiting for ever."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    nezha.timed = True
    nezha.lost_until[3] = 1e12
    with pytest.raises(MotorError, match="M3 does not turn"):
        if command == "turn":
            await bounded(motor.turn(90, CLOCKWISE, speed=50))
        else:
            await bounded(motor.go_to(90, speed=50))
    move = max(t for opcode, _, t in nezha.frames if opcode == 0x70)
    assert 500 <= nezha.now - move < 560
    assert nezha.frames[-1][:2] == (0x5F, 3)
    healthy(nezha)


async def test_a_slow_turn_that_starts_within_half_a_second_ends_normally(nezha):
    """At the lowest speed, 8 percent, the model turns at 72 degrees per second, 1 degree in about 14 ms: the start check passes and the
    turn of 60 degrees completes after about 0.8 s, past the half second of the check."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    nezha.timed = True
    started = nezha.now
    token = await bounded(motor.turn(60, CLOCKWISE, speed=8))
    assert token.was_completed
    assert nezha.now - started > 700
    healthy(nezha)


async def test_bench_experiment_12_passes_on_the_model(nezha, monkeypatch):
    """``code_stage4c.py`` E12 on the model: the model has no empty port, so the test loses every command for M1 and M2 (their counts
    stay); both calls on each raise ``MotorError`` within the bounds, and speed 7 raises ``ValueError`` on M3 and M4."""
    bench = _bench_with_stub_display(nezha, monkeypatch)
    nezha.timed = True
    nezha.lost_until[1] = nezha.lost_until[2] = 1e12
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(motors=motors, names=["M3", "M4"], begin=lambda steps: None, advance=lines.append, say=lines.append)
    verdict, summary = await asyncio.wait_for(bench.exp12_shaft_does_not_start(rig), 60)
    assert verdict == "PASS", (summary, lines)
    assert sum("MotorError" in line for line in lines) == 4, lines
    assert sum("ValueError" in line for line in lines) == 4, lines
    healthy(nezha)


async def test_bench_experiment_13_runs_on_the_model(nezha, monkeypatch, capsys):
    """``code_stage4c.py`` E13 on the model with 3 starts per speed: a ``DELAYS`` line per motor and speed, and a shaft whose commands the
    model loses (M4 here) counts as not started in every round."""
    bench = _bench_with_stub_display(nezha, monkeypatch)
    monkeypatch.setattr(bench, "time", types.SimpleNamespace(monotonic_ns=lambda: int(nezha.now * 1_000_000)))
    monkeypatch.setattr(bench, "_E13_STARTS", 3)
    nezha.timed = True
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    nezha.lost_until[4] = 1e12
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(stop=lambda: None),
        begin=lambda steps: None, advance=lines.append, say=lines.append,
    )
    verdict, summary = await asyncio.wait_for(bench.exp13_start_delay(rig), 120)
    assert verdict == "INFO", (summary, lines)
    printed = capsys.readouterr().out
    for speed in bench._E13_SPEEDS:
        assert f"DELAYS E13 M4 {speed}%: -,-,-" in printed, printed
        assert f"DELAYS E13 M3 {speed}%: " in printed
    assert "M4 5%: not started 3 of 3" in " ".join(lines)
    healthy(nezha)


def test_bench_experiment_13_summary(nezha, monkeypatch):
    bench = _bench_with_stub_display(nezha, monkeypatch)
    assert bench._e13_summary([40, None, 500, 60, 80]) == (1, 1, 80)
    assert bench._e13_summary([None, None]) == (2, 0, None)
