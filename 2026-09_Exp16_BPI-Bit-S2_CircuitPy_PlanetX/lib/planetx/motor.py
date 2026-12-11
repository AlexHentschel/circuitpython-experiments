"""PlanetX Smart Motor on a Nezha Pro motor connector (M1-M4).

The motor turns on its own after you send a command. ``turn`` and ``go_to``
wait until that motion finishes, and other tasks keep running during the wait.
``stop`` holds the motor shaft immediately where it is.
```
    from planetx import CLOCKWISE, Nezha2, PlanetXSmartMotor

    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.start(10, CLOCKWISE)  # turn at 10% of the motor's top speed
    motor.stop()

    token = await motor.turn(340, CLOCKWISE)  # 340 is how far to turn: 340 degrees, at full speed
    if token.was_completed and not token.is_expired:
        # this move finished, and the shaft is still where that move left it
```
"""

from __future__ import annotations

import asyncio
import sys
import time

from .direction import CLOCKWISE, COUNTERCLOCKWISE
from .ports import MotorPort, Nezha2

# ``busio`` exists only on CircuitPython. In the test environment it is ``None``, and tests that
# need it replace it with a fake (see ``buttons.py``).
if sys.implementation.name == "circuitpython":
    import busio
else:
    busio = None

# Type hints only. ``typing`` does not exist on CircuitPython, so nothing after it in this block runs there.
try:
    from typing import Any
except ImportError:
    pass

# Student facing parameters: ``CLOCKWISE`` (+1) and ``COUNTERCLOCKWISE`` (-1) are shared with the LED strip (``planetx.direction``).
# Caution: The motor firmware encodes the direction with 1 and 2, so with a different convention.
# ``_encode_direction_to_byte`` and ``_encode_path_to_byte`` translate. ``SHORTEST`` (0) is only for ``go_to`` / ``go_zero``.
SHORTEST = 0

DEGREES = 2
TURNS = 1
SECONDS = 3

_ADDR = 0x10
_ARRIVED = 3  # degrees; the motor's stated accuracy is about 3°
# Same two bits as ``leds.Token``. This class stays here; the motor is not an LED strip.
_EXPIRED_MASK = 1
_COMPLETED_MASK = 2


class Token:
    """Reports two facts about one motor command.

    ``was_completed`` stays true once an awaited command has ended on its own:
    the shaft arrived, or the seconds passed to ``turn`` have elapsed. A later command does not change it.
    ``start`` leaves it false, because the shaft is still turning.

    ``is_expired`` becomes true when a later ``stop``, ``start``, ``turn``,
    ``go_to``, ``go_zero``, or ``set_zero`` takes the motor. That can still
    happen after the command has finished. Check both right after ``await``.
    ```
        token = await motor.turn(340, CLOCKWISE)
        if token.was_completed and not token.is_expired:
            # this move finished, and the shaft is still where that move left it
    ```
    """

    _state: int
    """Trailing two bits of ``_state``: bit 0 EXPIRED, bit 1 COMPLETED.
    Binary: _state ≡ … 0 0 0 [COMPLETED] [EXPIRED].
    Convention:
    - A waited command (``turn``, ``go_to``, ``go_zero``) sets COMPLETED on its own token
      by calling ``_complete_unless_expired``, and only while EXPIRED is still clear.
      The command counts as completed when the shaft arrives (``go_to``, ``go_zero``), has turned the requested amount
      (``turn`` in ``DEGREES`` or ``TURNS``), or the requested seconds have elapsed (``turn`` in ``SECONDS``).
      Waiting for the motor to arrive at a specified position has no timeout deadline; it only ends when the motor arrives
      or another operation takes over the motor.
      ``start`` never reaches a completed state, because the shaft keeps turning until cancelled.
    - ``_acquire`` sets EXPIRED on the previous token, whether that command completed or not.
      ``stop`` returns None and only expires the token it replaced.
    """

    def __init__(self) -> None:
        self._state = 0

    @property
    def was_completed(self) -> bool:
        """True once this waited command ended on its own. Stays true if a later command takes the motor.
        Stays false when the command was cut off, and for ``start``, which turns until cancelled."""
        return (self._state & _COMPLETED_MASK) != 0

    @property
    def is_expired(self) -> bool:
        """True once a later command has taken the motor. A finished command can still become expired."""
        return (self._state & _EXPIRED_MASK) != 0

    def _expire(self) -> None:
        """Set the expired bit. A completed bit that is already set stays set."""
        self._state |= _EXPIRED_MASK

    def _complete_unless_expired(self) -> None:
        """Set the completed bit only when this command was not already cut off."""
        if not (self._state & _EXPIRED_MASK):
            self._state |= _COMPLETED_MASK


def _fill(buf: bytearray, motor: int, arg_a: int, opcode: int, high: int, mode: int, low: int) -> None:
    """Write one 8-byte Nezha V2 frame into ``buf``. Every command for the motor is represented by one of these frames,
    sent to I2C address ``0x10``, which is the motor controller integrated into the Nezha V2.
    This file only speaks that I2C link to the motor controller. The WRO page for the Nezha Pro breakout labels M1–M4 as
    UART to the smart motor and the blue jacks as I2C (https://wro-learn.org/en_us/wiki/nezha-pro-breakout-board-ef05070).

    Source of the bytes this file sends: MakeCode ``pxt-nezha2`` ``main.ts`` (https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts).
    The opcode list below is every opcode in current MakeCode ``main.ts``, plus ``0x5E`` from the older MakeCode file.

    ``[0]`` ``0xFF`` and ``[1]`` ``0xF9`` are the header on every frame.
    ``[2]`` is the motor port: 1 is M1, 2 is M2, 3 is M3, 4 is M4. 0 addresses the whole board, which is how ``0x77`` is sent.
    ``[3]`` is ``arg_a``. On a relative move and on start it is the direction: 1 clockwise, 2 counterclockwise.
    It is 0 when the command has no direction.

    ``[4]`` is the opcode. Each item below is one value of ``[4]``, and the bytes named in that item are the other bytes of the same frame.
    - ``0x70`` turns the shaft by an amount from where it is now. ``[3]`` is the direction (specified above).
      ``[5]`` and ``[7]`` contain the numerical value of how far or long to turn: ``[5]`` holding the high byte and ``[7]`` the low byte.
      ``[6]`` is the unit: value ``1`` for full turns (``TURNS``), ``2`` for degrees (``DEGREES``), ``3`` for seconds (``SECONDS``).
    - ``0x77`` sets the speed a following command ``0x70`` or ``0x5D`` uses. ``turn`` always sends ``0x77`` first. ``go_to`` sends it first when
      ``speed`` is passed, before ``0x5D``. This opcode does not start a move. Set ``[2] = [3] = [6] = 0``.
      ``[5]`` and ``[7]`` contain the speed, ``[5]`` holding the high byte and ``[7]`` the low byte. The value is apercent of top speed times 9, so 100 is encoded as 900
      (caution: the frame specifies the speed as 0 … 900, which is a finer resolution than the 0 … 100 percent of top speed specified for opcode ``0x60``. This file still
      sends an integer percent of top speed times 9, so those calls have the same 101 steps as ``0x60``).
    - ``0x5D`` turns the shaft to an angle 0…359. ``[5]`` and ``[7]`` contain the angle, ``[5]`` holding the high byte and ``[7]`` the low byte.
      ``[6]`` is the path: value ``1`` for the shortest path, ``2`` for clockwise, ``3`` for counterclockwise. Method ``_encode_path_to_byte`` produces ``[6]``.
      This opcode does not use ``[3]`` (here ``[3]=0``; caution: ``[3]`` encodes direction on other opcodes, with a different convention).
    - ``0x60`` starts the shaft and leaves it turning. ``[3]`` is the direction (specified above).
      ``[5]`` is the speed 0 … 100 (percent of top speed), stored in one byte. Set ``[6] = 0xF5`` and ``[7] = 0``.
    - ``0x5F`` stops the motor at its current position. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
    - ``0x46`` retrieves the motor's current angle and does not command a move. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      The reply is 4 little-endian bytes, in tenths of a degree.
    - ``0x47`` asks how fast the shaft is turning. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``. The angular velocity is returned as 2 little-endian
      bytes, in units of degrees per second. ``angular_velocity`` returns that count. ``speed`` converts it to rotations per second with ``floor(raw / 3.6) * 0.01``,
      since 360 degrees per second is 1 rotation per second.
    - ``0x1D`` is the motor's own set-to-zero command. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      TODO: rewrite / update this point, and the class sentence that zero is the power-on pose until ``set_zero``, after ``encoder_zero`` is tested on a marked shaft.
      The open question is whether the shaft stays put and the pose it is in becomes 0, or the shaft turns back to the power-on pose and then reads 0.
      ``Nezha_V2.py`` names the call ``servoPostionReset`` and describes a reset of the position to the initial state. That function only sends ``0x1D``.
    - ``0x5E`` starts the shaft and leaves it turning. ``[3]`` is the direction (specified above). Set ``[5] = [7] = 0`` and ``[6] = 0xF5``.
      But compared to opcode ``0x60``, it does not specify a speed. The older MakeCode file uses this opcode while
      current MakeCode does not. Our implementation here currently does not utilize this opcode.
    - ``0x88`` asks for a 3-byte firmware version. Set ``[2] = [3] = [5] = [6] = [7] = 0``. This file does not send this opcode.

    Notes:
    - ``0x70``, ``0x77``, and ``0x5D`` transmit a 16-bit value by splitting it into ``[5]`` and ``[7]`` (not two adjacent bytes in the motor command).
    - ``0xF5`` in ``[6]`` is filler. MakeCode writes it on start, stop, both reads, and encoder zero, and gives it no further meaning.

    Differences from MicroPython ``EF_Produce_MicroPython`` ``Nezha_V2.py``
    (https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/Nezha_V2.py).
    This file follows MakeCode. MakeCode is the assumed match for the motor firmware.
    - ``0x5D`` byte ``[6]`` chooses the path. MakeCode, and our current implementation, use: ``1`` for the shortest path, ``2`` for clockwise, ``3`` for counterclockwise.
      ``Nezha_V2.py`` ``modePostion``: ``1`` is clockwise, ``2`` is counterclockwise, ``3`` is the shortest path.
      The motor and the board are the same for both stacks, so the same path must be the same bytes. The stacks disagree, so one mapping is likely a bug.
      Assume ``Nezha_V2.py`` ``modePostion`` is the bug for now.
      TODO: on a marked shaft, confirm these numbers match the MakeCode meanings.
    - ``0x77`` sets the speed a later command ``0x70`` or ``0x5D`` uses, as a percent of top speed times 9, in ``[5]`` and ``[7]``.
      ``0x60`` provides the speed as a percent of top speed, 0 … 100, in ``[5]`` as part of the motor command triggering the move. MakeCode ``main.ts`` writes both layouts
      and does not say why they differ. ``Nezha_V2.py`` never sends ``0x77``.
      ``Nezha_V2.py`` ``Motorspeed`` sends opcode ``0x70``, which puts how far or how long to turn in ``[5]`` and ``[7]`` and does *not* send the speed via ``0x77`` first.
    - ``0x5E`` starts the shaft in a direction and carries no speed. ``Nezha_V2.py`` ``nezha2MotorStart`` sends it. Current MakeCode does not use opcode ``0x5E``,
      and neither does our current implementation. Instead we use opcode ``0x60`` to start a rotation, which carries the speed as a percent of top speed.
      Speculation, not verified: ``0x5E`` might spin at the speed last sent with ``0x77``. A marked-shaft test would have to show that ``0x5E`` still runs, and which speed it uses.
    - ``0x47`` asks for the shaft speed and reads 2 bytes in both files.
      MakeCode, and this file, turn that reply into laps per second with ``floor(raw / 3.6) * 0.01``.
      ``Nezha_V2.py`` uses ``raw * 0.0926``, a different quantity.
    """
    buf[0] = 0xFF
    buf[1] = 0xF9
    buf[2] = motor & 0xFF
    buf[3] = arg_a & 0xFF
    buf[4] = opcode & 0xFF
    buf[5] = high & 0xFF
    buf[6] = mode & 0xFF
    buf[7] = low & 0xFF


def _encode_path_to_byte(direction: SHORTEST | CLOCKWISE | COUNTERCLOCKWISE) -> int:
    """Path byte sent for absolute-move opcode ``0x5D``.

    This function used the convention from MakeCode ``ServoMotionMode``: shortest=1, clockwise=2, counterclockwise=3.
    Caution, MicroPython ``Nezha_V2.py`` ``modePostion`` assigns different bytes to that same opcode:
    clockwise=1, counterclockwise=2, shortest=3. Its clockwise byte is MakeCode's shortest.
    The motor and the board are the same, so one mapping is likely a bug. Assume ``modePostion`` is the bug for now.
    TODO: on a marked shaft, confirm these numbers match the MakeCode meanings.
    A relative move is opcode ``0x70``. Its direction bytes are 1 for ``CLOCKWISE`` and 2 for ``COUNTERCLOCKWISE``.
    """
    if direction == SHORTEST:
        return 1
    if direction == CLOCKWISE:
        return 2
    if direction == COUNTERCLOCKWISE:
        return 3
    raise ValueError("direction must be SHORTEST, CLOCKWISE, or COUNTERCLOCKWISE")


def _encode_direction_to_byte(direction: CLOCKWISE | COUNTERCLOCKWISE) -> int:
    """Byte ``[3]`` for opcodes ``0x70``, ``0x60``, and ``0x5E``: 1 for ``CLOCKWISE``, 2 for ``COUNTERCLOCKWISE``.

    ``SHORTEST`` and any other value are rejected. The returned byte is not the student constant: ``COUNTERCLOCKWISE`` is -1, the byte is 2.
    This file does not send ``0x5E``. The absolute-move path byte is a different field. ``_encode_path_to_byte`` builds it.
    """
    if direction == CLOCKWISE:
        return 1
    if direction == COUNTERCLOCKWISE:
        return 2
    raise ValueError("direction must be CLOCKWISE or COUNTERCLOCKWISE")


def _check_speed(speed: int) -> None:
    """Raise ``ValueError`` unless ``speed`` is an int in 0..100 (boundaries inclusive).

    The number is a percent of top speed. It does not carry a direction.
    0 is stopped, and 100 is the fastest speed this command can request.
    A signed angular velocity would use the sign as the direction. This function does not.
    Direction is a separate argument: ``CLOCKWISE`` or ``COUNTERCLOCKWISE``.

    ``type(speed) is int`` is exact, also rejecting ``bool`` which is a subclass of ``int``.
    The check should run before ``_acquire``, so a rejected value does not expire the previous command.
    """
    if type(speed) is not int:
        raise TypeError(f"Motor speed must be an integer, got '{speed}'")
    if speed < 0 or speed > 100:
        raise ValueError(
            f"Motor speed must be 0..100 (percent of top speed), but got '{speed}'. A negative number is not the other direction. Pass CLOCKWISE or COUNTERCLOCKWISE as the direction"
        )


def _check_amount(amount: int) -> None:
    """Raise ``ValueError`` unless ``amount`` is an int >= 0.

    We utilize the type check ``type(amount) is int`, which is exact. For example, ``bool`` is rejected because is a subclass of ``int``
    and needs no separate check. The check should run before ``_acquire``, so a rejected value does not expire the previous command.
    """
    if type(amount) is not int:
        raise TypeError(f"amount must be an integer, got '{amount}'")
    if amount < 0:
        raise ValueError(f"amount must be >= 0, got '{amount}'")


def _firmware_degrees_from(buf: bytes | bytearray) -> int:
    """Whole degrees 0..359 from a 4-byte little-endian encoder reading.

    The motor reports tenths of a degree. Negative readings wrap into 0..359.9
    before rounding to the nearest degree.
    """
    # Maintainer: CircuitPython 10.3.0 raises ``NotImplementedError: signed=True``.
    # The sign bit belongs to this word (8 bits per byte), not to the CPU word size.
    # A 4-byte reply therefore subtracts 2**32 when its top bit is set. A shorter buffer uses its own width.
    word = buf[:4]
    raw = int.from_bytes(word, "little")
    if word:
        sign = 1 << (8 * len(word) - 1)
        if raw >= sign:
            raw -= sign << 1
    # TODO: ``%`` can be very expensive on a microcontroller. Check whether a lighter wrap of ``raw`` into 0..3599 is enough here.
    tenths = raw % 3600
    if tenths < 0:
        tenths += 3600
    degrees = (tenths + 5) // 10
    if degrees >= 360:
        return 0
    return degrees


def laps_per_sec(raw: int) -> float:
    """MakeCode speed block: ``floor(raw / 3.6) * 0.01`` laps per second."""
    if raw < 0:
        raw = 0
    return (raw * 10 // 36) * 0.01


class PlanetXSmartMotor:
    """One PlanetX smart motor on NezhaV2 board's interface M1, M2, M3, or M4.

    ``angle()`` is degrees from a zero you can move with ``set_zero``.
    Until you call ``set_zero``, zero is the pose at power-on.
    TODO: after the marked-shaft test of ``encoder_zero`` (opcode ``0x1D``), update this sentence if that command changes which pose reads 0.
    ``go_to`` specifies the destination as an angle that is relative to this zero position. ``turn`` is a step from wherever the
    shaft is now.

        motor = PlanetXSmartMotor(port=Nezha2.M4)
        motor.start(10, CLOCKWISE)
        motor.stop()

        token = await motor.turn(340, CLOCKWISE)
        if token.was_completed and not token.is_expired:
            # this move finished, and the shaft is still where that move left it

    ``was_completed`` stays true once an awaited move has reached it's specified state: either the shaft arrived
    or the specified movement time elapsed. Once ``was_completed`` is True, it never changes again.
    ``was_completed`` can be false either because the shaft is still turning or because another operation took over the motor.
    ``is_expired`` means another command took the motor, and that can also happen after the move has finished.
    When ``is_expired`` is still false after ``await``, this command was not cancelled and therefore ``was_completed`` is then
    true (either the shaft arrived or the specified movement time elapsed).
    """

    def __init__(self, *, port: MotorPort) -> None:
        self._index = port.index
        self._bookmark = 0
        self._token = Token()
        self._buf = bytearray(8)
        self._read4 = bytearray(4)
        self._read2 = bytearray(2)
        self._bus = None
        self._settle_s = 0.004
        self._poll_ms = 20  # Whole milliseconds. ``asyncio.sleep_ms`` clamps a negative to 0.
        self._limit = 100

    @classmethod
    def _for_test(cls, port: MotorPort, bus: Any, *, settle_s: float = 0.004, poll_s: float = 0.02) -> PlanetXSmartMotor:
        """Internal constructor for testing:
        Motor on a stand-in bus. Tests pass ``settle_s=0`` and ``poll_s=0`` so the waits do not run.

        ``bus`` may be a ``busio.I2C`` (``try_lock`` / ``writeto``) or a plain ``write`` / ``readinto`` object.
        ``settle_s`` is the no-yield pause after a read opcode.
        """
        motor = cls(port=port)
        motor._bus = bus
        motor._settle_s = settle_s
        motor._poll_ms = int(poll_s * 1000)
        return motor

    def _acquire(self) -> Token:
        """Expire the previous token and return a new one.

        The caller then writes its own frame. A waiter that sees expiry must not
        send stop: that would cancel this new command.
        """
        self._token._expire()
        self._token = Token()
        return self._token

    def _ensure_bus(self) -> Any:
        if self._bus is None:
            assert busio is not None, "busio is CircuitPython-only; tests must replace motor.busio"
            self._bus = busio.I2C(Nezha2.I2C.scl, Nezha2.I2C.sda, frequency=100000)
        return self._bus

    def _send(self) -> None:
        bus = self._ensure_bus()
        if hasattr(bus, "try_lock"):
            while not bus.try_lock():
                time.sleep(0.001)
            try:
                bus.writeto(_ADDR, self._buf)
            finally:
                bus.unlock()
        else:
            bus.write(self._buf)

    def _read_encoder(self, opcode: int, nbytes: int) -> None:
        # Hold the bus across the settle. Do not await here: the board
        # mis-reads if another command lands in this window.
        # ``nbytes`` is the reply length. Speed is 2 bytes. A 4-byte read there waits
        # for bytes the motor does not send. Angle is 4 bytes.
        dest = self._read2 if nbytes == 2 else self._read4
        _fill(self._buf, self._index, 0, opcode, 0, 0xF5, 0)
        bus = self._ensure_bus()
        # TODO: ``time.sleep`` quantizes to whole milliseconds. ``microcontroller.delay_us`` can wait less, and it busy-waits.
        # Benchmark before using it. These pauses are the lock retry (1 ms) and the I2C reply window (default 4 ms), not an overly long wait.
        # ``_send`` uses the same 1 ms lock retry.
        if hasattr(bus, "try_lock"):
            while not bus.try_lock():
                time.sleep(0.001)
            try:
                bus.writeto(_ADDR, self._buf)
                time.sleep(self._settle_s)
                bus.readfrom_into(_ADDR, dest)
            finally:
                bus.unlock()
        else:
            bus.write(self._buf)
            if self._settle_s:
                time.sleep(self._settle_s)
            bus.readinto(dest)

    def _firmware_degrees(self) -> int:
        self._read_encoder(0x46, 4)
        return _firmware_degrees_from(self._read4)

    def _student(self, firmware: int) -> int:
        return (firmware - self._bookmark) % 360

    def _to_firmware(self, student: int) -> int:
        return (self._bookmark + (student % 360)) % 360

    def _send_limit(self, speed: int) -> None:
        _check_speed(speed)
        self._limit = speed
        value = speed * 9
        _fill(self._buf, 0, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)
        self._send()

    def _close(self, student: int, target: int) -> bool:
        gap = (student - target) % 360
        if gap > 180:
            gap = 360 - gap
        return gap <= _ARRIVED

    async def _wait_student(self, token: Token, target: int) -> None:
        while not token.is_expired:
            if self._close(self._student(self._firmware_degrees()), target):
                return
            await asyncio.sleep_ms(self._poll_ms)

    async def _wait_delta(self, token: Token, start: int, amount: int, direction: int) -> None:
        prev = start
        accum = 0
        while not token.is_expired:
            now = self._firmware_degrees()
            # Clockwise is assumed to increase the firmware count.
            if direction == CLOCKWISE:
                step = (now - prev) % 360
            else:
                step = (prev - now) % 360
            accum += step
            prev = now
            if accum + _ARRIVED >= amount:
                return
            await asyncio.sleep_ms(self._poll_ms)

    async def _wait_seconds(self, token: Token, seconds: float) -> None:
        deadline = time.monotonic() + seconds
        while not token.is_expired:
            if time.monotonic() >= deadline:
                return
            await asyncio.sleep_ms(self._poll_ms)

    def angle(self) -> int:
        """Degrees from the bookmarked zero, 0–359.

        Does not stop or replace a move that is already running.
        """
        return self._student(self._firmware_degrees())

    def _read_speed_count(self) -> int:
        self._read_encoder(0x47, 2)
        return self._read2[0] | (self._read2[1] << 8)

    def speed(self) -> float:
        """How fast the shaft is turning, in rotations per second (rps).

        One rotation per second means the shaft makes one full turn each second.
        360 degrees per second is 1 rotation per second.
        The result changes in steps of 0.01 rotation per second. One such step is 3.6 degrees per second,
        so a smaller change does not show up here.
        ``angular_velocity`` is how many degrees the shaft turns each second, and it changes by 1 degree per second.
        Does not stop or replace a move that is already running.

            motor.angular_velocity()  # 100 degrees each second
            motor.speed()             # 0.27 rotations each second, while the shaft stays at that 100
        """
        return laps_per_sec(self._read_speed_count())

    def angular_velocity(self) -> int:
        """How fast the shaft is turning, in degrees per second.

        Angular velocity here is how many degrees the shaft turns each second.
        360 degrees per second is one full turn each second. ``speed`` reports that full turn as 1 rotation per second.
        ``speed`` changes in steps of 0.01 rotation per second, which is 3.6 degrees per second.
        This method changes by 1 degree per second, so it shows smaller changes than ``speed``.
        Does not stop or replace a move that is already running.

            motor.angular_velocity()  # 100 degrees each second
            motor.speed()             # 0.27 rotations each second, while the shaft stays at that 100
        """
        return self._read_speed_count()

    def stop(self) -> None:
        """Hold the shaft where it is.

        A ``turn`` or ``go_to`` that was waiting ends, and its token's
        ``is_expired`` becomes true.
        """
        self._acquire()
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send()

    def set_zero(self, degrees: int | None = None) -> None:
        """Move the zero mark.

        With no argument, the pose the shaft is in right now becomes 0.
        ``set_zero(45)`` makes the pose that currently reads 45° the new
        zero. The shaft is not driven there. This also stops the motor,
        the same way ``stop`` does.
        """
        if degrees is not None:
            bookmark = (self._bookmark + (degrees % 360)) % 360
        self._acquire()
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send()
        if degrees is None:
            self._bookmark = self._firmware_degrees()
        else:
            self._bookmark = bookmark

    def encoder_zero(self) -> None:
        """Send the motor's own "set to zero" command.

        Caution: in MakeCode, this zeroing turned the shaft back to the pose it had
        when the motor was powered on. Afterwards the motor reports 0 because the shaft
        is back at that pose. That is different from declaring the pose the shaft is in
        now as the new zero. ``set_zero`` does that, and does not drive the shaft.
        Use ``set_zero`` and ``go_zero`` to remember a pose and come back later.

        TODO: test this on a marked shaft before trusting which of those two things happens.
        Watch the shaft, then read ``angle()``.

        This command can change the number ``angle()`` returns.
        """
        # Opcode 0x1D. Bookmark is cleared so a firmware reading of 0 is student 0.
        # Do not describe the shaft motion here until the marked-shaft test is done. See the docstring TODO.
        self._acquire()
        _fill(self._buf, self._index, 0, 0x1D, 0, 0xF5, 0)
        self._send()
        self._bookmark = 0

    def start(self, speed: int, direction: int) -> Token:
        """Start turning and return immediately.

        ``speed`` is 0–100, a percent of top speed. 0 is stopped, and 100 is the fastest speed this command can request. The shaft keeps going until ``stop`` or another
        move. ``was_completed`` stays false, because the shaft is still turning.
        ``is_expired`` becomes true when ``stop`` or another move takes the motor.
        """
        wire_direction = _encode_direction_to_byte(direction)
        _check_speed(speed)
        token = self._acquire()
        _fill(self._buf, self._index, wire_direction, 0x60, speed, 0xF5, 0)
        self._send()
        return token

    async def turn(self, amount: int, direction: int, *, speed: int = 100, unit: int = DEGREES) -> Token:
        """Turn ``amount`` from the current pose, and wait until it finishes.

        ``unit`` is ``DEGREES``, ``TURNS``, or ``SECONDS``. ``speed`` is 0–100, a percent of top speed.
        Returns a token. ``was_completed`` is true when the wait ended on its own.
        ``is_expired`` means another command took over. A later command can set
        ``is_expired`` and leaves ``was_completed`` as it was.
        """
        _check_amount(amount)
        if unit not in (DEGREES, TURNS, SECONDS):
            raise ValueError("unit must be DEGREES, TURNS, or SECONDS")
        wire_direction = _encode_direction_to_byte(direction)
        _check_speed(speed)
        token = self._acquire()
        self._send_limit(speed)
        if unit == SECONDS:
            _fill(self._buf, self._index, wire_direction, 0x70, (amount >> 8) & 0xFF, SECONDS, amount & 0xFF)
            self._send()
            await self._wait_seconds(token, amount)
            token._complete_unless_expired()
            return token
        if unit == TURNS:
            degrees = amount * 360
            mode = TURNS
            wire_amount = amount
        else:
            degrees = amount
            mode = DEGREES
            wire_amount = amount
        start = self._firmware_degrees()
        _fill(
            self._buf,
            self._index,
            wire_direction,
            0x70,
            (wire_amount >> 8) & 0xFF,
            mode,
            wire_amount & 0xFF,
        )
        self._send()
        await self._wait_delta(token, start, degrees, direction)
        token._complete_unless_expired()
        return token

    async def go_to(self, angle: int, direction: int = SHORTEST, *, speed: int | None = None) -> Token:
        """Turn to ``angle`` degrees from the bookmarked zero, and wait.

        ``direction`` defaults to the shortest way. Pass ``CLOCKWISE`` or
        ``COUNTERCLOCKWISE`` to force a direction. ``speed`` (0–100, a percent of top speed) changes
        how fast; leave it out to keep the previous speed.
        ``was_completed`` and ``is_expired`` mean the same as on ``turn``.
        """
        if speed is not None:
            _check_speed(speed)
        path = _encode_path_to_byte(direction)
        target = angle % 360
        firmware = self._to_firmware(angle)
        token = self._acquire()
        if speed is not None:
            self._send_limit(speed)
        _fill(self._buf, self._index, 0, 0x5D, (firmware >> 8) & 0xFF, path, firmware & 0xFF)
        self._send()
        await self._wait_student(token, target)
        token._complete_unless_expired()
        return token

    async def go_zero(self, direction: int = SHORTEST, *, speed: int | None = None) -> Token:
        """Turn to the bookmarked zero, and wait.

        Same direction and speed choices as ``go_to``.
        """
        return await self.go_to(0, direction, speed=speed)
