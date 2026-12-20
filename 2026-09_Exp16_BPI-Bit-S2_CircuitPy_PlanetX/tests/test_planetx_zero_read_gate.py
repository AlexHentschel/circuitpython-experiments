"""The pause after a motor command (the fix of the Nezha V2 "zero-read bug"), tested against a model of the motor controller.

The bug (``Notes/hardware/EF05071_smart-brick-motor.md``, section "Board findings: the zero-read bug"): when a read request for a motor reaches the
controller less than about 1 ms after a command for that motor, every later angle and speed read returns 0 until the Nezha is switched off and on.
The fix (``Notes/motor-zero-read-fix-plan.md``): every command starts a pause, and a blocking read first waits out the rest of it.

``NezhaModel`` stands in for ``busio.I2C`` with a virtual clock in milliseconds. It applies the rule above to every read request and records each
violation, and it records, for every read request, the time since the last command for any motor. The library's tick counter, its blocking
``time.sleep`` and ``asyncio.sleep_ms`` all run on that clock, so a test sees exactly which waits the library makes.
"""

import asyncio
import types

import pytest

import planetx.i2c as i2c_module
from planetx import CLOCKWISE, COUNTERCLOCKWISE, I2CDevice, Nezha2, PlanetXSmartMotor
from planetx.motor import _fill

_CONTROLLER = 0x10
_KILL_MS = 1.0  # a request for motor p less than this after a command for motor p kills the reads (board: 0 to 250 us killed, 500 us passed)
_READS = (0x46, 0x47)
_HOME_TENTHS_PER_MS = 7.0  # the zero command drives the shaft home at about 700 degrees per second (board, ``code_stage4d.py`` M9 and M11)


class NezhaModel:
    """``busio.I2C`` stand-in: the motor controller at 0x10, as far as the board findings describe it, on a virtual clock ``now`` (ms).

    Writes and reads take no virtual time; only ``sleep`` (the library's blocking waits) and the patched ``asyncio.sleep_ms`` advance it.
    """

    def __init__(self):
        self.now = 0.0
        self.locked = False
        self.angles = {1: 1000, 2: 1000, 3: 1000, 4: 1000}  # tenths of a degree, nonzero (a power-cycled Nezha starts at 0)
        self.pending = None  # (opcode, port) of the request whose reply waits to be fetched
        self.last_command = {}  # port -> time of the last command for that motor
        self.last_any_command = None
        self.dead = False
        self.violations = []
        self.request_gaps = []  # (port, ms since the last command for any motor) for every angle or speed request
        self.sleeps = []  # every blocking sleep of the library, in seconds
        self.last_absolute_move = None
        self.gaps_after_absolute_move = []  # (opcode, ms) of every frame after the last absolute move 0x5D
        self.fail_next_write = False
        self.homing = {}  # port -> (time the zero command arrived, signed distance from home in tenths) while the shaft drives home

    def count(self, port):
        """The angle count of ``port`` now; a shaft on its way home moves toward 0 at ``_HOME_TENTHS_PER_MS``."""
        if port in self.homing:
            start, distance = self.homing[port]
            left = max(0.0, abs(distance) - (self.now - start) * _HOME_TENTHS_PER_MS)
            self.angles[port] = int(left) if distance > 0 else -int(left)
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
        if opcode in _READS and self.last_absolute_move is not None:
            self.gaps_after_absolute_move.append((opcode, self.now - self.last_absolute_move))
        if opcode in _READS:
            last = self.last_command.get(port)
            if last is not None and self.now - last < _KILL_MS:
                self.dead = True
                self.violations.append(f"request {opcode:#x} for motor {port} {self.now - last:.2f} ms after a command for it")
            if self.last_any_command is not None:
                self.request_gaps.append((port, self.now - self.last_any_command))
            self.pending = (opcode, port)
            return
        if self.last_absolute_move is not None:
            self.gaps_after_absolute_move.append((opcode, self.now - self.last_absolute_move))
        self.last_any_command = self.now
        if opcode == 0x5D:
            self.last_absolute_move = self.now
        if port:
            self.last_command[port] = self.now
            self.count(port)
            if port in self.homing:
                # During the drive home the motor ignores a stop and loses a move or a second zero command (board, ``code_stage4d.py`` M9, M13,
                # M15). A start there parks the shaft just past home on the board; here it is lost as well.
                return
        value = (high << 8) | low
        if opcode == 0x70:  # relative move: mode 2 degrees, 1 turns; direction byte 1 clockwise (count rises), 2 counterclockwise
            tenths = value * (3600 if frame[6] == 1 else 10)
            self.angles[port] += tenths if arg == 1 else -tenths
        elif opcode == 0x5D:  # absolute move: arrive at once
            self.angles[port] = value * 10
        elif opcode == 0x1D:  # the count jumps to the signed distance from home and runs down to 0 (home is count 0 here); the split of the
            distance = (self.angles[port] + 1840) % 3600 - 1840  # jump lies at about +176 degrees, not 180 (``code_stage4d.py`` M17)
            self.angles[port] = distance
            if distance:
                self.homing[port] = (self.now, distance)

    def readfrom_into(self, address, buf):
        assert self.locked, "read without the lock"
        if address != _CONTROLLER or self.pending is None:
            buf[:] = bytes(len(buf))
            return
        opcode, port = self.pending
        value = 0 if self.dead else (self.count(port) if opcode == 0x46 else 0)
        buf[:] = (value & 0xFFFFFFFF).to_bytes(4, "little")[: len(buf)]

    # --- the clock ---

    def ticks_ms(self):
        return int(self.now) & 0x1FFFFFFF

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds * 1000


@pytest.fixture
def nezha(monkeypatch):
    """A fresh ``NezhaModel`` as the Nezha2 bus, with the library's clock, blocking sleep and ``asyncio.sleep_ms`` on its virtual clock."""
    model = NezhaModel()
    monkeypatch.setattr("planetx.ports.busio", types.SimpleNamespace(I2C=lambda scl, sda, *, frequency: model))
    monkeypatch.setattr(Nezha2.I2C, "_bus", None)
    monkeypatch.setattr(Nezha2.I2C, "_device_states", {})
    monkeypatch.setattr(i2c_module, "_ticks_ms", model.ticks_ms)
    monkeypatch.setattr(i2c_module, "time", types.SimpleNamespace(sleep=model.sleep))

    async def sleep_ms(ms):
        model.now += ms
        await asyncio.sleep(0)

    monkeypatch.setattr(asyncio, "sleep_ms", sleep_ms, raising=False)
    return model


def healthy(model):
    """The model is alive, no rule was broken, and every read request came at least one tick after the last command (for any motor)."""
    assert model.violations == []
    assert not model.dead
    assert all(gap >= 1.0 for _, gap in model.request_gaps), model.request_gaps


# --- the library paths that put a read right behind a command (they killed the reads before the fix) ---


async def test_turn_waits_after_the_speed_limit_and_after_the_move(nezha):
    """``turn`` sends the speed limit, reads the start angle, sends the move and polls at once: both reads wait out the pause."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    token = await motor.turn(90, CLOCKWISE)
    assert token.was_completed
    healthy(nezha)
    assert len(nezha.request_gaps) == 2  # the start angle after the limit frame, the first poll after the move frame


async def test_turn_counterclockwise_on_another_port_stays_healthy(nezha):
    """The model moves the shaft at once, so the amount stays below half a turn (``turn`` counts the travel between two polls modulo a turn)."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(120, COUNTERCLOCKWISE)
    healthy(nezha)


async def test_go_to_waits_after_the_absolute_move(nezha):
    """``go_to`` sends the absolute move and polls the angle at once."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    token = await motor.go_to(45, speed=50)
    assert token.was_completed
    healthy(nezha)


def test_set_zero_without_argument_waits_after_its_stop(nezha):
    """``set_zero()`` sends a stop and then reads the angle it makes the new zero."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.set_zero()
    healthy(nezha)
    assert motor.angle() == 0


@pytest.mark.parametrize("command", ["start", "stop"])
@pytest.mark.parametrize("read", ["angle", "encoder_tenths", "speed", "angular_velocity"])
def test_a_student_command_then_a_read_stays_healthy(nezha, command, read):
    """A student's ``motor.start(...)`` (or ``stop``) followed by any read of the same motor."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    if command == "start":
        motor.start(30, CLOCKWISE)
    else:
        getattr(motor, command)()
    getattr(motor, read)()
    healthy(nezha)


# --- one pause for the whole controller ---


def test_a_command_for_one_motor_delays_the_read_of_another(nezha):
    """The four motors share one controller and one pause: a stop for M3 delays an angle read of M4."""
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    m3.stop()
    m4.angle()
    assert nezha.request_gaps == [(4, 2.0)]


def test_reads_after_reads_wait_only_the_settle_time(nezha):
    """No pause after reads: two reads with no command before them take two settle waits of 4 ms and nothing else."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.angle()
    motor.speed()
    assert nezha.sleeps == [0.004, 0.004]
    assert nezha.now == 8.0


def test_the_wait_is_only_the_rest_of_the_pause(nezha):
    """A command at 0.5 ms stamps tick 0 + 2; a read at 1.2 ms (tick 1) sleeps 1 ms, then the 4 ms settle wait."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.now = 0.5
    motor.stop()
    nezha.now = 1.2
    motor.angle()
    assert nezha.sleeps == [0.001, 0.004]
    healthy(nezha)


def test_a_command_long_ago_costs_no_wait(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.stop()
    nezha.now += 10000
    motor.angle()
    assert nezha.sleeps == [0.004]


def test_the_pause_holds_across_the_wrap_of_the_tick_counter(nezha):
    """``ticks_ms`` wraps at 2**29: a command one tick before the wrap stamps tick 1, and the read just before the wrap still waits 2 ms."""
    nezha.now = float((1 << 29) - 1)
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.stop()
    motor.angle()
    assert nezha.sleeps == [0.002, 0.004]
    healthy(nezha)


def test_a_failed_command_still_starts_the_pause(nezha):
    """A frame that failed with an I2C error may still have reached the controller in part, so the next read waits as after a sent one."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.fail_next_write = True
    with pytest.raises(OSError):
        motor.stop()
    nezha.last_command[4] = nezha.now  # the model counts the failed frame as arrived
    motor.angle()
    assert nezha.sleeps == [0.002, 0.004]
    healthy(nezha)


def test_a_command_to_the_motor_controller_does_not_delay_other_devices(nezha):
    """The pause belongs to the address: a sensor at another address on the same bus reads without waiting."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    sensor = I2CDevice(0x3C, port=Nezha2.I2C)
    motor.stop()
    sensor.write_then_read(b"\x01", bytearray(2))
    assert nezha.sleeps == []


# --- the seam for a pause per motor (not used yet: ``PlanetXSmartMotor._channel`` is 0) ---


def test_with_a_channel_per_motor_only_the_commanded_motor_waits(nezha):
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    m3._channel = 3
    m4._channel = 4
    m3.stop()
    m4.angle()  # another motor's pause: no wait
    m3.angle()  # its own pause: waits (4 ms have passed during the read of M4, so nothing is left)
    assert nezha.sleeps == [0.004, 0.004]
    nezha.now += 100
    m3.stop()
    m3.angle()
    assert nezha.sleeps[-2:] == [0.002, 0.004]


def test_with_a_channel_per_motor_the_speed_limit_still_delays_every_motor(nezha):
    """The speed-limit frame goes to port 0, the whole controller; a channel created after it starts with its stamp."""
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    m3._channel = 3
    m4._channel = 4
    m3._send_limit(50)  # stamps the whole controller while channels 3 and 4 do not exist yet
    m3.stop()  # creates channel 3; channels 1 and 2 are created with the speed-limit stamp
    m4.angle()  # channel 4 does not exist: falls back to the whole-controller stamp, and waits
    assert nezha.sleeps == [0.002, 0.004]


# --- the longer pauses after the absolute move (0x5D) and the zero command (0x1D): about 4 ms, as in the vendor's code ---


def test_the_absolute_move_holds_every_frame_about_4_ms(nezha):
    """The vendor waits 4 ms after ``0x5D`` before any frame: a stop of another motor sent right after it waits, and so does a read."""
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    _fill(m4._buf, 4, 0, 0x5D, 0, 1, 90)
    m4._send(pause_ms=5, hold=True)  # the frame and the call that ``go_to`` uses
    m3.stop()
    m3.angle()
    assert [opcode for opcode, _ in nezha.gaps_after_absolute_move] == [0x5F, 0x46]
    assert all(gap > 3.9 for _, gap in nezha.gaps_after_absolute_move), nezha.gaps_after_absolute_move
    healthy(nezha)


async def test_go_to_reads_its_first_angle_about_4_ms_after_the_absolute_move(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    await motor.go_to(90)
    assert nezha.gaps_after_absolute_move[0][0] == 0x46
    assert nezha.gaps_after_absolute_move[0][1] > 3.9
    healthy(nezha)


async def test_go_home_waits_until_the_shaft_is_home_and_makes_it_the_zero_mark(nezha):
    """``go_home`` sends the zero command, waits while the count runs down to 0, and leaves ``angle()`` and the count at 0 there."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 2 * 3600 + 1200  # two turns and 120 degrees from home: the short way is 120 degrees back
    motor.set_zero(45)
    token = await motor.go_home()
    assert token.was_completed and not token.is_expired
    assert abs(motor.encoder_tenths()) <= 30
    assert motor.angle() == 0
    assert nezha.now >= 1200 / 7.0  # it waited for the drive home
    healthy(nezha)


async def test_go_home_from_home_ends_at_once(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = 3 * 3600  # a whole number of turns: already at home
    token = await motor.go_home()
    assert token.was_completed
    healthy(nezha)


async def test_a_stop_during_go_home_expires_its_token(nezha):
    """Another task stops the motor while the shaft drives home: the wait ends, the token is expired and not completed, and the shaft
    goes on home (the stop does not halt the drive home)."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    nezha.angles[4] = -1500

    async def stop_soon():
        await asyncio.sleep_ms(60)
        motor.stop()

    stopper = asyncio.create_task(stop_soon())
    token = await motor.go_home()
    await stopper
    assert token.is_expired and not token.was_completed
    assert nezha.now < 1500 / 7.0  # the wait ended before the shaft was home
    nezha.now += 1000
    assert abs(motor.encoder_tenths()) <= 30  # the shaft went on home
    healthy(nezha)


def test_the_zero_command_takes_the_short_pause(nezha):
    """After ``0x1D`` a read waits only the short pause (the board needs no longer one, hardware note C15)."""
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor._acquire()
    _fill(motor._buf, 4, 0, 0x1D, 0, 0xF5, 0)
    motor._send()  # the frame and the call that ``go_home`` uses
    motor.encoder_tenths()
    assert nezha.sleeps == [0.002, 0.004]  # the short pause, then the settle wait
    healthy(nezha)
