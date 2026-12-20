"""PlanetX Smart Motor on a Nezha Pro motor connector (M1-M4).

The motor turns on its own after you send a command. ``turn``, ``go_to`` and ``go_home``
wait until that motion finishes, and other tasks keep running during the wait.
``stop`` holds the motor shaft immediately where it is.

Convention of ``CLOCKWISE`` direction:
Look at the PlanetX smart motor's red disk, with the white motor body behind the red disk and the shaft pointing towards you.
The shaft has two ends. One end sits in the motor. The other end is where the motor's power goes to the driven equipment, for example a gear
or a wheel. In engineering that end is called the "shaft end" or "drive end". You are at the shaft end, looking along the shaft towards the motor.
```
                                     ↺ COUNTERCLOCKWISE rotation
                                                angle decreases
   ╭───────╮                                                   ↖ //
   │ ◜ ● ◝ │                                                    // ↘ ↻ CLOCKWISE rotation: angle increases
   │ ● + ●⋯│⋯ student-defined zero point                      ⋯⨂⋯⋯⋯⋯⋯⋯⋯⋯
   │ ◟ ● ◞ │  (can be changed with `set_zero()`)
   │       │
   │       │
   ╰───────╯
```
``CLOCKWISE`` turns the disk the way the hands of a clock turn, and ``COUNTERCLOCKWISE`` turns it the other way.
Right-hand rule: point your right thumb along your line of sight, from the shaft end into the motor. Your fingers curl ``CLOCKWISE``.
This right-hand rule is the common way to say which direction of a rotation is "positive". With the thumb along our line of sight, positive is
``CLOCKWISE``: ``angle()`` grows while the shaft turns ``CLOCKWISE``.
```
    import asyncio

    from planetx import CLOCKWISE, Nezha2, PlanetXSmartMotor

    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.start(10, CLOCKWISE)  # set motor in motion at 10% of the motor's top speed; this call returns at once and the shaft keeps turning
    await asyncio.sleep(2)      # let it run for 2 seconds
    motor.stop()                # then stop it; without the wait the motor would stop right away and the shaft would barely move

    token = await motor.turn(340, CLOCKWISE)  # 340 is how far to turn: 340 degrees, at full speed
    if token.was_completed and not token.is_expired:
        # this move finished, and the shaft is still where that move left it
```
"""

from __future__ import annotations

import asyncio
import time

try:  # CircuitPython provides ``micropython.const``; mpy-cross replaces the ``_NAME = const(...)`` names below by their values.
    from micropython import const
except ImportError:  # host tests

    def const(value):
        return value


from .direction import CLOCKWISE, COUNTERCLOCKWISE
from .i2c import I2CDevice
from .ports import MotorPort

# Student facing parameters: ``CLOCKWISE`` (+1) and ``COUNTERCLOCKWISE`` (-1) are shared with the LED strip (``planetx.direction``).
# Caution: The motor firmware encodes the direction with 1 and 2, so with a different convention.
# ``_encode_direction_to_byte`` and ``_encode_path_to_byte`` translate. ``SHORTEST`` (0) is only for ``go_to`` / ``go_zero``.
SHORTEST = const(0)

DEGREES = const(2)
TURNS = const(1)
SECONDS = const(3)

# ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────── #
# Internally we work in UNITS of TENTHS of a DEGREE (0.1°).
# We have to convert between two different reference frames:
#  - The motor has its own zero point (count 0). After power-on it is the position the shaft had then. ``go_home()`` (opcode 0x1D) drives the
#    shaft the short way to the motor's home, a pose fixed inside each motor that survives power cycles, and makes that pose count 0
#    (board runs of ``code_stage4d.py``, ``Notes/hardware/EF05071_smart-brick-motor.md`` C15).
#
# Maintainer: the motor's angle count (board runs of ``code_stage4d.py``, hardware note C15 to C17).
#  - The count is not wrapped into one turn: it accumulates every degree turned (e.g. a count of 189018 tenths, 52.5 turns, reads back as such). It
#    grows when the shaft turns CLOCKWISE and falls when it turns COUNTERCLOCKWISE. It is a signed 32-bit number of tenths (about 596000 turns).
#  - Until the first zero command it counts from the pose the shaft had when the Nezha was switched on (it is 0 after every Nezha power cycle,
#    whatever the pose), not from the motor's home. A restart of only the MCU board keeps the count.
#  - The zero command makes the count jump at once to the signed distance from home, and the whole turns are dropped. The count then runs towards 0
#    while the shaft drives home. The split of the jump is not at half a turn: from about +176 degrees up the count jumps to the minus side and the
#    shaft drives home clockwise, the long way (up to about 184 degrees), so the motor normalizes into about -184 to +176 degrees. Near half a turn
#    the first count after the command is wrong (about -102 or -162 degrees whatever the pose; later counts fit a drive from the pose; board run 8,
#    hardware note C17). TODO (board run 9, ``code_stage4d.py`` M19): check that only the first counts are wrong there and that the shaft still
#    reaches home.
#  - So the count has only two possible origins: the power-on pose until the first zero command, then the motor's home until the next Nezha power
#    cycle. No other known command sets the count. After a zero command the controller has no way back to the power-on frame; a program could keep it
#    only by reading the count just before the command (C) and the jump right after it (J): old count = new count + C - J. The shaft has not moved
#    measurably 1 to 8 ms after the command (below 0.3 degrees, M18), so this is exact up to that motion, except near half a turn, where J is wrong
#    (see above). J differs from C wrapped by up to about 7 degrees even when C counts from home; that difference is real (the count and the motor's
#    own angle disagree a little after a move), and J - C includes it. This file does not do that yet; ``go_home`` moves the student zero to the home.
#    TODO (refactoring round, ``Notes/motor-zero-read-fix-plan.md`` section 5.7): keep the student zero across ``go_home`` this way, with a check of J
#    near half a turn, and add ``home_position()``.
#  - So the motor and this file wrap differently. The motor normalizes into about -184 to +176 degrees, and only in the zero command. This file wraps
#    with Python's modulo operator ``%``, which maps every count (a negative one as well) into 0 to 3599 tenths, that is 0 to 359.9 degrees.
#    Code that needs the motor's own value (``_wait_home``, ``encoder_tenths``) uses the signed count unwrapped.
#  - The student has their own zero point. Its location in the motor's reference frame is `_zero_offset`. This is a reference frame
#    the student can explicitly reset (with `set_zero()`).
#
# Both reference frames count the angle in the same direction. Seen from the shaft end (the motor sits behind the shaft, furthest away
# from the viewer), the angle grows CLOCKWISE. This is the direction that the firmware, MakeCode and this library call CLOCKWISE (verified).
#
#           motor zero point             ↺ COUNTERCLOCKWISE rotation
#             ╱                                  angle decreases
#    ╭───────╱                                                   ↖ //
#    │ ◜ ● ◝ │                                                    // ↘ ↻ CLOCKWISE rotation: angle increases
#    │ ● + ●⋯│⋯ student zero point `_zero_offset`               ⋯⨂⋯⋯⋯⋯⋯⋯⋯⋯
#    │ ◟ ● ◞ │
#    │       │
#    │       │
#    ╰───────╯
#
# The student zero point is wherever ``set_zero()`` put it. In the diagram, ``_zero_offset`` is about 45°: the student angle 0° lies at the motor
# angle 45°, and a shaft at the motor angle 135° reads 90° for the student. Seen from behind the motor, every direction in the diagram flips.
# Maintainer: IEC 60034-8 (clause 5) names a motor's direction of rotation as seen facing the drive end, which is the shaft end, so
# ``CLOCKWISE`` agrees with that convention. The standard does not say which direction is positive, and servo makers differ; our angle
# follows the firmware and MakeCode: it grows in the ``CLOCKWISE`` direction. This is consistent with the right-hand rule when your thumb
# points along the line of sight of an observer at the shaft end looking towards the motor.
# CONVERSION:
# - `_zero_offset` is the angle in the motor's reference frame that is the zero-point of the student reference.
# - The conversion between a student-facing angle σ and the angle α in the motor frame is (all values are in tenths)
#   α = (_zero_offset + σ) % 3600        σ = (α - _zero_offset) % 3600
# CAUTION: Whole degrees exist only at the public edge: ``angle()`` returns round(σ / 10), ``go_to`` and ``set_zero`` take
# degrees d (σ = 10 * d), and the ``go_to`` frame carries round(α / 10).
# ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────── #


_FULL_TURN = const(3600)  # tenths of a degree in one full turn. All angles inside the class are counted in tenths of a degree.
_HALF_TURN = const(1800)
_MAX_AMOUNT = const(65535)  # the frame holds the amount of a relative move in two bytes (``[5]`` high, ``[7]`` low), so 0xFFFF is the largest
_ARRIVED = const(30)  # tenths of a degree (3°): the motor's stated accuracy is about 3°
# The hold after the absolute move ``0x5D`` (``I2CDevice.command``: no frame at all for more than 3.9 ms). The vendor's MakeCode code waits 4 ms
# there ("otherwise there is a BUG"); on the board two absolute moves of one motor 1 ms apart killed the reads and 2 ms apart did not (hardware
# note, C14). The zero command ``0x1D`` needs no such pause (C15); every other command gets the short pause.
_LONG_PAUSE_MS = const(5)
# Same two bits as ``leds.Token``. This class stays here; the motor is not an LED strip.
_EXPIRED_MASK = const(1)
_COMPLETED_MASK = const(2)


class Token:
    """Reports two facts about one motor command.

    ``was_completed`` stays true once an awaited command has ended on its own:
    the shaft arrived, or the seconds passed to ``turn`` have elapsed. A later command does not change it.
    ``start`` leaves it false, because the shaft is still turning.

    ``is_expired`` becomes true when a later ``stop``, ``start``, ``turn``,
    ``go_to``, ``go_zero``, ``go_home``, or ``set_zero`` takes the motor. That can still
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
    - A waited command (``turn``, ``go_to``, ``go_zero``, ``go_home``) sets COMPLETED on its own token
      by calling ``_complete_unless_expired``, and only while EXPIRED is still clear.
      The command counts as completed when the shaft arrives (``go_to``, ``go_zero``, ``go_home``), has turned the requested amount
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
    sent to the I2C address of the motor controller: ``0x10`` on the Nezha V2, which the board definition supplies through the ``MotorPort``
    (``motor_controller_address``). This function only builds frames for the I2C protocol of the Nezha V2 motor controller. The WRO page for
    the Nezha Pro breakout labels M1-M4 as UART to the smart motor (the link between the controller and the motor; the BPI-Bit still reaches
    the controller over I2C) and the blue jacks as I2C (https://wro-learn.org/en_us/wiki/nezha-pro-breakout-board-ef05070).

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
      ``[5]`` and ``[7]`` contain the speed, ``[5]`` holding the high byte and ``[7]`` the low byte. The value is a percent of top speed times 9, so 100 is encoded as 900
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
    - ``0x1D`` drives the shaft to the motor's home and sets the angle count to 0 there (``go_home``). Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      Board runs: the home is a pose fixed inside each motor (two motors have it in different places, and it survives power cycles), not the
      power-on pose; the shaft takes the short way (from about +176 to +180 degrees the long way, clockwise), at up to about 700 degrees per second
      whatever the speed limit, and arrives in about 0.5 s. The count jumps at once to the signed distance from home (about -184 to +176 degrees,
      the turns counted so far are dropped; near half a turn the first count is wrong) and runs down to 0. The motor ignores a stop during the
      drive, and a move of the same motor sent during it is lost.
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
      The board agrees with MakeCode: ``1`` goes to the nearest pose, ``2`` turns with the count rising (``CLOCKWISE``) and ``3`` with the count
      falling (``COUNTERCLOCKWISE``), also where that is the long way (``code_stage4d.py`` M10 and M13).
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
    """Byte ``[6]`` (the path) for absolute-move opcode 0x5D: 1 for ``SHORTEST``, 2 for ``CLOCKWISE``, 3 for ``COUNTERCLOCKWISE``.

    This function uses the convention from MakeCode. Caution, MicroPython ``Nezha_V2.py`` ``modePostion`` assigns different
    bytes to that same opcode: clockwise=1, counterclockwise=2, shortest=3. Its clockwise byte is MakeCode's shortest.
    The motor and the board are the same, so one mapping is likely a bug. The board agrees with MakeCode for 1, 2 and 3, with 3 turning
    ``COUNTERCLOCKWISE`` also where that is the long way (``code_stage4d.py`` M10 and M13).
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
    """Byte ``[3]`` for opcodes ``0x70`` and ``0x60``: 1 for ``CLOCKWISE``, 2 for ``COUNTERCLOCKWISE``.
    ``SHORTEST`` and any other value are rejected. The returned byte is not the student constant: ``COUNTERCLOCKWISE`` is -1, the byte is 2.
    The path byte of the absolute move ``0x5D`` is a different field (``[6]``); ``_encode_path_to_byte`` builds it."""
    if direction == CLOCKWISE:
        return 1
    if direction == COUNTERCLOCKWISE:
        return 2
    raise ValueError("direction must be CLOCKWISE or COUNTERCLOCKWISE")


def _check_speed(speed: int) -> None:
    """Raise ``ValueError`` unless ``speed`` is an int in 0..100 (boundaries inclusive).
    The number is a percent of top speed: 0 is stopped, and 100 is the fastest speed this command can request. Unlike a signed
    angular velocity, it carries no direction. Direction is a separate argument: ``CLOCKWISE`` or ``COUNTERCLOCKWISE``.
    The check should run before ``_acquire``, so a rejected value does not expire the previous command."""
    if type(speed) is not int:  # ``type(speed) is int`` is exact, also rejecting ``bool`` which is a subclass of ``int``.
        raise TypeError(f"Motor speed must be an integer, got '{speed}'")
    if speed < 0 or speed > 100:
        raise ValueError(
            f"Motor speed must be 0..100 (percent of top speed), but got '{speed}'. A negative number is not the other direction. Pass CLOCKWISE or COUNTERCLOCKWISE as the direction"
        )


def _check_amount(amount: int) -> None:
    """Raise ``ValueError`` unless ``amount`` is an int from 0 to ``_MAX_AMOUNT`` (65535), both inclusive.
    A larger number does not fit into the two bytes of a motor control frame.
    The type check is strict, i.e. also ``bool`` is rejected despite being a subclass of ``int``.
    The check should run before ``_acquire``, so a rejected value does not expire the previous command."""
    if type(amount) is not int:
        raise TypeError(f"amount must be an integer, got '{amount}'")
    if amount < 0 or amount > _MAX_AMOUNT:
        raise ValueError(f"amount must be in the range 0 to {_MAX_AMOUNT}, got '{amount}'")


def _firmware_tenths_from(buf: bytes | bytearray) -> int:
    """The signed angle count in tenths of a degree from a 4-byte little-endian raw reading returned by the motor controller.

    This is the motor's own number, not wrapped into one turn, so it keeps the full resolution and the number of whole turns away from the zero
    pose (+3600 is one full turn). ``_normalized_degrees_from_tenths`` normalizes it into whole degrees 0..359.
    """
    # The reply is a signed 32-bit number (little-endian, two's complement), because the angle goes below zero when the shaft turns in the
    # negative direction past the zero pose. CircuitPython 10.3.0 raises ``NotImplementedError`` for ``int.from_bytes(..., signed=True)``, so we
    # read the bytes as an unsigned int and apply the sign flip if necessary:
    # A 4-byte two's-complement number is negative when its top bit is set, that is the number is larger or equal to 1 << 31 = 2147483648.
    # Then we subtract 1 << 32 = 4294967296. (In general the sign position is 1 << (8 * len(word) - 1) for a word of len(word) bytes.)
    raw = int.from_bytes(buf[:4], "little")
    if raw >= 2147483648:
        raw -= 4294967296
    return raw


def _normalized_degrees_from_tenths(tenths: int) -> int:
    """Normalize an angle count in tenths of a degree (the number ``_firmware_tenths_from`` returns) into whole degrees 0..359.

    A negative count, and a count of more than one turn, wrap into 0..359.9 before rounding to the nearest degree.
    """
    # TODO: ``%`` can be very expensive on a microcontroller. Check whether a lighter wrap of the tenths into 0..3599 is enough here.
    # Python's ``%`` has the sign of the divisor, so 0 <= tenths < 3600 also for a negative count: no extra branch needed
    tenths = tenths % _FULL_TURN
    degrees = (tenths + 5) // 10
    if degrees >= 360:
        return 0
    return degrees


def laps_per_sec(raw: int) -> float:
    """Laps (full rotations) per second, in steps of 0.01, from the raw speed count ``raw`` of opcode ``0x47`` (degrees per second).

    Source: the MakeCode ``pxt-nezha2`` block "speed (laps/sec)", function ``readSpeed`` in ``main.ts``
    (https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts). It reads the 2-byte reply as ``retData`` and returns
    ``Math.floor(retData / 3.6) * 0.01``. Here ``raw * 10 // 36`` is the same as ``floor(raw / 3.6)``, using whole numbers only.
    A negative ``raw`` counts as 0. The motor never sends one, because the 2-byte reply is read as an unsigned number.
    """
    # Maintainer: the floor keeps the result at a whole number of hundredths (0.08, 0.27), as in MakeCode, so a student who prints it sees a short
    # number. ``raw / 360`` is exact but prints long, for example 0.2777778 for ``raw`` 100. A hundredths value is no exact binary float either: on
    # CPython (64-bit floats) some print with extra digits (0.35000000000000003). The board's 32-bit floats should hide that noise when printed with
    # 7 digits (calculated, not yet checked on the board). ``angular_velocity()`` returns the raw degrees per second for callers who need finer steps.
    if raw < 0:  # Not expected: the reply is unsigned. A speed in laps per second is never negative here, so a bad value reads as "standing still".
        return 0.0
    return (raw * 10 // 36) * 0.01


class PlanetXSmartMotor:
    """One PlanetX smart motor on NezhaV2 board's interface M1, M2, M3, or M4.

    Create one object per motor. A second ``PlanetXSmartMotor`` on a port that already has one raises ``ValueError``.
    ``deinit()`` stops the shaft and gives the port back (then you can create a new ``PlanetXSmartMotor`` on the same port).

    ``angle()`` tells where the shaft is, in degrees from its zero mark, as a whole number from 0° to 359°. The angle grows while the shaft turns
    ``CLOCKWISE``. That is the direction in which the red disk moves when you look at the motor with the white motor body behind the red disk and
    the shaft pointing towards you. You are then at the shaft end, where the gear or wheel sits (see ``planetx.motor`` for the picture).

    The zero mark is initially the position the shaft has when the motor is powered on. Calling ``set_zero()`` changes the zero position to wherever
    the shaft is now, without turning the shaft. It also stops a move that is running, like ``stop``. ``go_home()`` drives the shaft to the
    motor's home, a pose built into the motor that stays the same when the power goes off, and makes that pose the zero mark.
    ``go_to`` specifies the destination as an angle that is relative to this zero position. ``turn`` is a step from wherever the
    shaft is now.
    ```
        motor = PlanetXSmartMotor(port=Nezha2.M4)
        motor.start(10, CLOCKWISE)  # set motor in motion at 10% of the motor's top speed; this call returns at once and the shaft keeps turning
        await asyncio.sleep(2)      # let it run for 2 seconds
        motor.stop()                # then stop it; without the wait the motor would stop right away and the shaft would barely move

        token = await motor.turn(340, CLOCKWISE) # 340 is how far to turn: 340 degrees, at full speed
        if token.was_completed and not token.is_expired:
            # this move finished, and the shaft is still where that move left it
    ```
    ``was_completed`` stays true once an awaited move has reached its specified state: either the shaft arrived or the specified movement
    time elapsed. Once ``was_completed`` is True, it never changes again. ``was_completed`` can be false either because the shaft is still
    turning or because another operation took over the motor.
    ``is_expired`` means another command took the motor, and that can also happen after the move has finished.
    When ``is_expired`` is still false after ``await``, this command was not cancelled and therefore ``was_completed`` is then
    true (either the shaft arrived or the specified movement time elapsed).
    """

    def __init__(self, *, port: MotorPort) -> None:
        if not isinstance(port, MotorPort):
            raise TypeError(f"PlanetXSmartMotor(): 'port' must be a motor port such as Nezha2.M4, got '{getattr(port, 'name', port)}'")
        if port.in_use:
            raise ValueError(f"PlanetXSmartMotor(): {port.name} is already in use by another PlanetXSmartMotor; call deinit() on that one first")
        self._port = port
        self._closed = False
        self._index = port.index
        # The zero offset links the motor reference and the student reference; see the comment at the top of this file.
        self._zero_offset = 0  # tenths of a degree, 0..3599: the motor angle that is 0 for the student; ``set_zero()`` changes it
        self._token = Token()
        self._buf = bytearray(8)  # Pre-allocated 8-byte frame for the motor controller; ``_fill`` writes into it
        self._read4 = bytearray(4)
        self._read2 = bytearray(2)
        self._settle_s = 0.004  # The no-yield pause after a read opcode: 4ms
        self._poll_ms = 23  # How often, in whole milliseconds, a waiting ``turn`` or ``go_to`` re-reads the angle. ``asyncio.sleep_ms`` clamps a negative to 0.
        # 23 is prime, so this poll does not stay in step with other periodic tasks (button poll 17 ms, strip and display waits 47 ms), which spreads the load.
        self._limit = 100  # The speed limit (percent) last sent with opcode 0x77; the power-on value is not known
        self._device = I2CDevice(port.motor_controller_address, port=port.i2c)  # opens the bus; a failure raises and leaves the port free
        # The cool-down channel of this motor's frames (``I2CDevice.command``): 0 gives one pause for the whole controller, shared by all four
        # motors. ``port.index`` here would give each motor its own pause (the speed-limit frame always uses 0, the whole controller).
        self._channel = 0
        # The following marks the ``MotorPort`` object (the only one for this port, e.g. ``Nezha2.M3``) as taken. A second motor on it raises ``ValueError``
        # in the check at the top of ``__init__``, until ``deinit()`` frees the port:
        port.in_use = True

    def _acquire(self) -> Token:
        """Expire the previous token and return a new one.
        After acquiring a new token, the caller can send its own control frame to the motor. An ongoing operation (e.g. ``turn`` or ``go_to``
        that is still waiting for its move to end) that sees its token expired must not send ``stop`` or otherwise interfere with new commands."""
        # The previous token expires before the caller's frame is sent. If that send then fails, the old move may still be running on the motor
        # although its token reads expired, and the new token belongs to a command that never arrived. Accepted: it needs a failing bus mid-run.
        self._token._expire()
        self._token = Token()
        return self._token

    def _send(self, *, whole_controller: bool = False, pause_ms: int = 1, hold: bool = False) -> None:
        """Write the control frame in the shared buffer to the motor controller. Raises ``RuntimeError`` after ``deinit``.

        Every frame this class sends without a reply is a command: it starts the pause that the next read request waits out (the zero-read
        bug, see ``I2CDevice.command``). ``whole_controller`` is for a frame to port 0 (the speed limit), which delays the reads of every motor.
        ``pause_ms`` and ``hold`` are passed on: ``hold`` keeps every frame, also of the other motors, back until the pause has ended."""
        if self._closed:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")
        self._device.command(self._buf, channel=0 if whole_controller else self._channel, pause_ms=pause_ms, hold=hold)

    def _read_into(self, opcode: int, dest: bytearray) -> None:
        """Send a read request ``opcode``, wait ``_settle_s`` (4 ms) for the motor to prepare its answer, then read the answer into ``dest``.
        Raises ``RuntimeError`` after ``deinit()``. Only two opcodes are valid here (others are undefined behaviour), each requiring ``dest``
        to be a ``bytearray`` of the expected length (unchecked):
         - ``0x46`` (angle) replies with 4 bytes; the caller is recommended to provide ``self._read4``  as ``dest``to avoid repeated allocations.
           Use ``_firmware_tenths_from`` to decode the 4-byte value in ``dest``.
         - ``0x47`` (speed) replies with 2 bytes; recommended to provide ``self._read2`` as ``dest``. ``_read_speed_count`` decodes the result.
        Any other ``opcode`` is a command, not a read (for example ``0x5F`` stop or ``0x70`` move), and the motor sends no reply to it."""
        if self._closed:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")
        _fill(self._buf, self._index, 0, opcode, 0, 0xF5, 0)
        # Request, settle pause and read run in one call that never yields (keep this a plain function), so no other command lands between
        # request and read: the answer would otherwise belong to that command's request, not ours.
        # Maintainer, for the planned asynchronous read (``Notes/motor-async-read-plan.md`` section 4): bound the interference. Either at most
        # 3 interferences per read, counted in both phases (a command that moves the pause forward, a command after the request), or a time
        # limit of about 50 ms for the whole read; then ``RuntimeError``. This blocking read needs neither: nothing runs during its waits.
        # TODO: ``time.sleep`` quantizes to whole milliseconds. ``microcontroller.delay_us`` can wait less, and it busy-waits. Benchmark first.
        # Two waits, both blocking: first the rest of the pause after the last command (at most about 2 ms, also when another motor sent that
        # command; ``I2CDevice.command``), then the settle wait (``_settle_s``, default 4 ms) between request and reply.
        self._device.write_then_read(self._buf, dest, settle_s=self._settle_s, channel=self._channel)

    def _motor_angle_tenths(self) -> int:
        """Read the shaft angle in tenths of a degree, 0..3599, as the controller counts it (before ``_zero_offset`` is applied)."""
        self._read_into(0x46, self._read4)
        return _firmware_tenths_from(self._read4) % _FULL_TURN

    def _to_student_reference(self, motor: int) -> int:
        """Convert a motor angle into the student reference (tenths, 0..3599): ``(motor - zero_offset) % 3600``.

        The inverse of ``_to_motor_reference``.
        """
        return (motor - self._zero_offset) % _FULL_TURN

    def _to_motor_reference(self, student: int) -> int:
        """Convert a student angle into the motor reference (tenths, 0..3599): ``(zero_offset + student) % 3600``.

        The inverse of ``_to_student_reference``.
        """
        return (self._zero_offset + student) % _FULL_TURN

    def _send_limit(self, speed: int) -> None:
        """Send the speed limit (percent of top speed) with opcode 0x77 to port 0, the setting for the whole controller."""
        _check_speed(speed)
        self._limit = speed
        value = speed * 9
        _fill(self._buf, 0, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)
        self._send(whole_controller=True)

    def _close(self, student: int, target: int) -> bool:
        """True if the angles ``student`` and ``target`` (tenths of a degree) are within ``_ARRIVED`` of each other, the short way around."""
        gap = (student - target) % _FULL_TURN
        if gap > _HALF_TURN:
            gap = _FULL_TURN - gap
        return gap <= _ARRIVED

    async def _wait_student(self, token: Token, target: int) -> None:
        """Poll the angle until it is close to ``target`` (a student angle in tenths of a degree) or ``token`` expires."""
        # This compares the angle within one turn, which is right: the absolute move goes to the nearest pose with that angle and never unwinds
        # a count of several turns (``code_stage4d.py`` M10, hardware note C16).
        # TODO: re-evaluate: is this consistent given the motor's intrinsic angular error / uncertainty?
        while not token.is_expired:
            if self._close(self._to_student_reference(self._motor_angle_tenths()), target):
                return
            await asyncio.sleep_ms(self._poll_ms)

    async def _wait_delta(self, token: Token, start: int, amount: int, direction: int) -> None:
        """Poll until the shaft has turned ``amount`` in ``direction`` from ``start`` (a motor angle), or ``token`` expires.

        ``amount`` and ``start`` are in tenths of a degree.
        """
        prev = start
        accum = 0
        while not token.is_expired:
            now = self._motor_angle_tenths()
            # Clockwise increases the motor angle (measured on two motors).
            if direction == CLOCKWISE:
                step = (now - prev) % _FULL_TURN
            else:
                step = (prev - now) % _FULL_TURN
            accum += step
            prev = now
            if accum + _ARRIVED >= amount:
                return
            await asyncio.sleep_ms(self._poll_ms)

    async def _wait_home(self, token: Token) -> None:
        """Poll the motor's own count until it is within ``_ARRIVED`` of 0, or ``token`` expires."""
        # The count itself, not wrapped into one turn: the zero command makes it jump at once to the signed distance from home (about -1840 to
        # +1760 tenths) and run down to 0, so a count of a whole number of turns before the jump cannot end this wait by mistake. On the board, a read
        # right after the command already saw the jumped count (``code_stage4d.py`` M9).
        while not token.is_expired:
            self._read_into(0x46, self._read4)
            if abs(_firmware_tenths_from(self._read4)) <= _ARRIVED:
                return
            await asyncio.sleep_ms(self._poll_ms)

    async def _wait_seconds(self, token: Token, seconds: float) -> None:
        """Wait ``seconds``, or until ``token`` expires."""
        deadline = time.monotonic() + seconds
        while not token.is_expired:
            if time.monotonic() >= deadline:
                return
            await asyncio.sleep_ms(self._poll_ms)

    def angle(self) -> int:
        """Degrees from the zero mark, 0–359. The angle grows while the shaft turns ``CLOCKWISE``.

        Does not stop or replace a move that is already running.
        """
        return _normalized_degrees_from_tenths(self._to_student_reference(self._motor_angle_tenths()))

    def encoder_tenths(self) -> int:
        """The motor's own angle count: a whole number of tenths of a degree, with a sign, and not wrapped into one turn.

        A tenth of a degree is the smallest step the motor reports, so 10 is one degree and 3600 is one full turn.
        ``angle()`` rounds this count to whole degrees and wraps it into one turn (0 to 359). This method does neither. It keeps the
        sign and the number of whole turns, so it tells how far the shaft is from the zero pose, in which direction, and how many turns away:

            motor.encoder_tenths()  # 3600 + 555: one full turn and 55.5 degrees on from the zero pose
            motor.encoder_tenths()  # -10: one degree back from the zero pose

        The zero of this count is the pose the shaft had when the motor was powered on, until ``go_home()``, which makes the motor's home 0.
        ``set_zero()`` and ``go_zero()`` do not change this count, because they only move the zero mark of ``angle()``.
        Does not stop or replace a move that is already running. Raises ``RuntimeError`` after ``deinit()``.

        Checked on two motors: ``CLOCKWISE`` makes the count rise, and the count keeps growing past 3600 (it reached 8188) instead of
        starting again at 0 after one turn. Not yet checked: that ``COUNTERCLOCKWISE`` makes the count fall below 0 from the zero pose.
        """
        self._read_into(0x46, self._read4)
        return _firmware_tenths_from(self._read4)

    def _read_speed_count(self) -> int:
        """Read the raw speed reply: 2 bytes, little-endian, unsigned (degrees per second according to the vendor; E1 checks the unit)."""
        # The speed reply is 2 bytes. A 4-byte read here waits for bytes the motor does not send.
        self._read_into(0x47, self._read2)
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

        A ``turn``, ``go_to`` or ``go_home`` that was waiting ends, and its token's ``is_expired`` becomes true.
        The shaft coasts on a little after the stop: about 10 degrees at speed 30, up to about 40 degrees at speed 100.
        During the drive of ``go_home`` the motor does not obey the stop: the shaft goes on home.
        """
        # On the board a stop halts a running ``start``, an absolute move (``go_to``) and a relative move (``turn`` in DEGREES, TURNS and SECONDS;
        # coasting 7 to 11 degrees at 30 percent, 23 to 41 at 100 percent, ``code_stage4d.py`` M16), and is ignored during the drive home
        # (hardware note C18).
        self._acquire()
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send()

    def deinit(self) -> None:
        """Stop the shaft and give the motor port back, so a new ``PlanetXSmartMotor`` can be created on it.

        A ``turn`` or ``go_to`` that was waiting ends and its token's ``is_expired`` becomes true. Afterwards this object raises
        ``RuntimeError`` when you use it. Calling ``deinit`` again does nothing.
        """
        if self._closed:
            return
        try:
            self.stop()
        finally:
            self._closed = True
            self._port.in_use = False

    def set_zero(self, degrees: int | None = None) -> None:
        """Move the zero mark. The shaft is not driven to a new pose, but a move that is running stops, the same way ``stop`` does.

        With no argument, the pose the shaft is in right now becomes 0.
        ``set_zero(45)`` makes the pose that currently reads 45° the new zero.
        Both forms stop the motor: a ``turn`` or ``go_to`` that was waiting ends, and its token's ``is_expired`` becomes true.
        Afterwards ``angle()`` counts from the new zero, and the next ``go_to`` uses it. Raises ``RuntimeError`` after ``deinit()``.
        """
        # Why the motor stops: a ``go_to`` waits for a student angle, and a new zero would move that target to another pose, so the wait could
        # never end. The stop and the expired token end that wait.
        if degrees is not None:
            # The pose that reads ``degrees`` now has the motor angle ``zero_offset + 10 * degrees`` tenths (the ``_to_motor_reference`` rule).
            # That motor angle is the new zero offset.
            zero_offset = self._to_motor_reference(degrees * 10)
        self._acquire()
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send()
        if degrees is None:
            self._zero_offset = self._motor_angle_tenths()  # the pose the shaft is in now is the new zero, kept to the tenth
        else:
            self._zero_offset = zero_offset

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

        ``unit`` is ``DEGREES``, ``TURNS``, or ``SECONDS``. ``amount`` is a whole number from 0 to 65535 in that unit.
        ``speed`` is 0–100, a percent of top speed.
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
            tenths = amount * _FULL_TURN
            mode = TURNS
            wire_amount = amount
        else:
            tenths = amount * 10
            mode = DEGREES
            wire_amount = amount
        start = self._motor_angle_tenths()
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
        await self._wait_delta(token, start, tenths, direction)
        token._complete_unless_expired()
        return token

    async def go_to(self, angle: int, direction: int = SHORTEST, *, speed: int | None = None) -> Token:
        """Turn to ``angle`` degrees from the zero mark, and wait.

        ``direction`` defaults to the shortest way. Pass ``CLOCKWISE`` or ``COUNTERCLOCKWISE`` to force a direction.
        ``speed`` (0–100, a percent of top speed) changes how fast; leave it out to keep the previous speed.
        ``was_completed`` and ``is_expired`` mean the same as on ``turn``.
        """
        if speed is not None:
            _check_speed(speed)
        _direction = _encode_path_to_byte(direction)
        target = (angle * 10) % _FULL_TURN  # internally, we work in units of 0.1°
        # The frame carries whole degrees, so this is the one place where the motor angle is rounded; the wait compares in tenths.
        wire_degrees = _normalized_degrees_from_tenths(self._to_motor_reference(angle * 10))
        token = self._acquire()
        if speed is not None:
            self._send_limit(speed)
        _fill(self._buf, self._index, 0, 0x5D, (wire_degrees >> 8) & 0xFF, _direction, wire_degrees & 0xFF)
        self._send(pause_ms=_LONG_PAUSE_MS, hold=True)  # no frame for about 4 ms, as in the vendor's code: a stop right after this waits too
        await self._wait_student(token, target)
        token._complete_unless_expired()
        return token

    async def go_zero(self, direction: int = SHORTEST, *, speed: int | None = None) -> Token:
        """Turn to the zero mark, and wait.

        Same direction and speed choices as ``go_to``.
        """
        return await self.go_to(0, direction, speed=speed)

    async def go_home(self) -> Token:
        """Drive the shaft to the motor's home, and wait. Afterwards the home is the zero mark: ``angle()`` reads 0 there.

        Every smart motor has a home of its own: a pose built into the motor. It stays the same when the power goes off, and two motors
        usually have it in different places. So ``go_home`` gives a zero mark you can find again after a restart, while ``set_zero`` gives
        one you choose. The shaft takes the short way, at most about half a turn (from just below half a turn it goes the long way round,
        clockwise), at the motor's own fast speed (about two turns per second; the speed of earlier moves does not apply), and gets there in
        about half a second.
        ``was_completed`` and ``is_expired`` mean the same as on ``turn``: a ``stop`` or another move while the shaft is on its way expires the token.
        Caution: the motor does not obey a ``stop`` (nor ``set_zero``, which sends one) during the drive home; the shaft goes on home anyway.
        A ``turn`` or ``go_to`` of this motor sent from another task while the shaft is on its way is lost; a ``start`` leaves the shaft
        standing just past home.
        Afterwards ``encoder_tenths()`` counts from the home as well.
        """
        # Opcode 0x1D; what it does: ``_fill``. The library's zero mark goes to the home too, so student angle 0 is the home.
        # A stop during the drive home does not halt the shaft (``code_stage4d.py`` M9, M13); the token expires anyway: the stop takes the motor.
        # A move of the same motor sent during the drive home is lost, and a start parks the shaft just past home until a stop (M15).
        # TODO (refactoring round, fix plan section 5.7): hold every later command for this motor until the drive has ended. Board run 9
        # (``code_stage4d.py`` M20) tells how soon after the count reaches 0 a move acts; until then a move right after this returns may be lost.
        token = self._acquire()
        _fill(self._buf, self._index, 0, 0x1D, 0, 0xF5, 0)
        self._send()
        self._zero_offset = 0
        await self._wait_home(token)
        token._complete_unless_expired()
        return token
