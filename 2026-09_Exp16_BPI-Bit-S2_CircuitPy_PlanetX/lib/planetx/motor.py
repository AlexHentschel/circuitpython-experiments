"""PlanetX Smart Motor on a Nezha Pro motor connector (M1-M4).

The motor turns on its own after you send a command. ``turn``, ``go_to`` and ``go_home`` wait until that motion finishes,
and other tasks keep running during the wait. `stop`` holds the motor shaft immediately where it is.

Convention of ``CLOCKWISE`` direction:
Look at the PlanetX smart motor's red disk, with the white motor body behind the red disk and the shaft pointing towards you.
The shaft has two ends. One end sits in the motor. The other end is where the motor's power goes to the driven equipment, for example a gear
or a wheel. In engineering that end is called the "shaft end" or "drive end". You are at the shaft end, looking along the shaft towards the motor.
```
    motor's home
      position                       ↺ COUNTERCLOCKWISE rotation
       ⋮                                        angle decreases
   ╭───────╮                                                   ↖ //
   │ ◜ ● ◝ │                                                    // ↘ ↻ CLOCKWISE rotation: angle increases
   │ ● + ●⋯│⋯ student-defined zero point                      ⋯⨂⋯⋯⋯⋯⋯⋯⋯⋯
   │ ◟ ● ◞ │  (can be changed with `set_zero()`)
   │       │
   │       │
   ╰───────╯
```
``CLOCKWISE`` and ``COUNTERCLOCKWISE`` are the driections when looking at the motor's red disk, with the white motor body behind the red disk.
Right-hand rule: point your right thumb along your line of sight, from the shaft end into the motor. You will notice that fingers curl ``CLOCKWISE``.
This right-hand rule is the common way to say which direction of a rotation is "positive". With the thumb along our line of sight, positive is
``CLOCKWISE``: ``angle()`` grows while the shaft turns ``CLOCKWISE``.
```
    import asyncio

    from planetx import CLOCKWISE, Nezha2, PlanetXSmartMotor

    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.start(10, CLOCKWISE)  # set motor in motion at 10% of the motor's top speed; this call returns at once and the shaft keeps turning
    await asyncio.sleep(2)      # let it run for 2 seconds
    motor.stop()                # then stop it; without the wait the motor would stop right away and the shaft would barely move

    token = await motor.turn(340, CLOCKWISE)  # turn 340° clockwise at full speed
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
from .ports import I2CBus, MotorPort

try:  # CircuitPython: a millisecond counter that costs about 4.5 us per call and allocates nothing (measured on the BPI-Bit-S2)
    from supervisor import ticks_ms as _ticks_ms
except ImportError:  # host tests

    def _ticks_ms() -> int:
        return (time.monotonic_ns() // 1000000) & _TICKS_MASK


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
# Maintainer: the motor's angle count (board runs of ``code_stage4d.py``; ``Notes/hardware/EF05071_smart-brick-motor.md``, conclusions C15 to C17).
#  - The count is not wrapped into one turn: it accumulates every degree turned (e.g. a count of 189018 tenths, 52.5 turns, reads back as such). It
#    grows when the shaft turns CLOCKWISE and falls when it turns COUNTERCLOCKWISE. It is a signed 32-bit number of tenths (about 596000 turns).
#  - Until the first zero command it counts from the pose the shaft had when the Nezha was switched on (it is 0 after every Nezha power cycle,
#    whatever the pose), not from the motor's home. A restart of only the MCU board keeps the count.
#  - The zero command makes the count jump at once to about the signed distance from home, and the whole turns are dropped. The shaft rests about 40
#    ms, then drives home while the count runs to 0. The jump is not exact: a few degrees short up to 150 degrees from home, and capped near +157 and
#    -162 degrees; on the minus side near half a turn the first reads can show about -102 degrees before the cap. The split between the two sides lies
#    a few degrees below +180 (per motor, not sharp); from there the shaft drives home clockwise, the long way (up to about 184 degrees). Board runs 8
#    and 9, ``code_stage4d.py`` M17 to M19; ``Notes/hardware/EF05071_smart-brick-motor.md``, C17.
#  - So the count has only two possible origins: the power-on pose until the first zero command, then the motor's home until the next Nezha power
#    cycle. No other known command sets the count. A program that keeps its own zero across a zero command needs the shaft's distance d from home at
#    the command: old count = new count + C - d, with C the count just before it. If the count already counts from home, d is C wrapped to the side
#    the jump takes (exact); otherwise only the jump tells it, with the error above. ``go_home`` does this (``_keep_student_zero``): the student's
#    zero mark stays at the same pose of the shaft, and ``_zero_offset`` moves by d - C.
#  - So the motor and this file wrap differently. The motor normalizes into about half a turn, and only in the zero command. This file wraps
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
# degrees d (σ = 10 * d), and the relative move of ``go_to`` carries its distance rounded to whole degrees.
# ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────── #


_FULL_TURN = const(3600)  # tenths of a degree in one full turn. All angles inside the class are counted in tenths of a degree.
_HALF_TURN = const(1800)
_MAX_AMOUNT = const(65535)  # the frame holds the amount of a relative move in two bytes (``[5]`` high, ``[7]`` low), so 0xFFFF is the largest
# A move counts as arrived within this many tenths of a degree (3°) of its target: the motor's stated accuracy is about 3°, and a relative
# move ended within 0.6° of its target on the board (``Notes/hardware/EF05071_smart-brick-motor.md``, C23).
_ARRIVED = const(30)
# ``turn`` and ``go_to`` poll every ``_poll_ms`` while the move is far from the end, and back to back (each read takes about 7 ms) once the
# estimated time to the end is less than this many milliseconds. It does not depend on ``_poll_ms``.
_NEAR_MS = const(50)
# ``supervisor.ticks_ms()`` counts milliseconds modulo 2**29. All stamp arithmetic below is done modulo that period, so it survives the wrap.
_TICKS_MASK = const(0x1FFFFFFF)
# The cool-down of the read requests. At the end of every command the controller object sets a cool-down that applies only to read requests: a read
# request that would go out within it waits until it has passed; a read that comes later does not wait at all (simplified: a command sent while a
# read waits, or between a read's request and its fetch, makes that read wait or start again; see ``_MotorController.read``). Commands never wait
# for it. Its length is ``_COOLDOWN_TICKS`` ticks of ``supervisor.ticks_ms()``, which advances in irregular steps of 0.79 to 1.95 ms, so n ticks
# last more than (n - 1) x 0.79 ms: 6 ticks, more than 3.9 ms. The binding cases, all in ``Notes/hardware/EF05071_smart-brick-motor.md``:
# - a command for a turning motor that went out while a read request of that motor waited for its fetch: the next request needs more than 2.6
#   ms (2.62 ms killed the reads once, 3.05 to 3.17 ms passed 114 of 114, 3.5 ms and more every trial; C13);
# - a plain command for a turning motor, such as a stop, then a read: a cool-down of more than 1.5 ms (3 ticks) let the reads die in 2 of 2 runs
#   of ``code_stage4c.py``, 6 ticks passed (C24);
# - a command for a motor at rest, then a read: about 0.5 ms is enough (250 us killed the reads, 500 us passed 25 rounds; C4).
# The zero command ``0x1D`` needs no longer one (C15). The absolute move ``0x5D`` would need a longer rule (see its entry in the frame list below);
# this library does not send it.
_COOLDOWN_TICKS = const(6)
# A stamp further ahead than this many ticks has passed: the subtraction wrapped. An old stamp can look due again only after a full period of the
# counter (about 6.2 days), and then costs one extra wait.
_MAX_COOLDOWN_TICKS = const(8)
# Between a read request and its fetch: the reply is ready after 2 ms (3 ms while the motor turns), and ``sleep_ms(4)`` lasts at least 3.7 ms.
_SETTLE_MS = const(4)
_INTERFERENCES = const(3)  # a read gives up when other code has disturbed it more than this many times
# The shaft counts as still when every read since the start of a quiet stretch has stayed within ``_STILL_TENTHS`` of that stretch's first read
# for at least ``_STILL_MS`` (reads back to back, about every 8 ms; a read further away starts a new stretch). One pair of equal reads is not
# enough: the count moves in steps of 2 to 3 and 5 to 6 tenths with noise of 2 to 3 tenths (``Notes/hardware/EF05071_smart-brick-motor.md``,
# C23 and C25). Why 20 ms suffices: a shaft driven at 7 percent stayed within 2 tenths for at most 9 ms, at 11 percent never, and nothing drives
# a shaft below ``_MIN_SPEED`` (8 percent); at 1 and 2 percent, which the library refuses, it stayed so for up to 24 ms (C25 there). What 20 ms
# can miss is the tail of a coast: in 1 of 20 stops the count stayed flat for more than 20 ms before a last step of 0.6 degrees, harmless for
# ``turn`` and ``go_to`` (``_ARRIVED`` is 3 degrees) and small for ``set_zero``; 50 ms would catch it, at about 30 ms more per wait after a stop
# (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 6, item 10). The speed reply ``0x47`` is no better signal: it fell to 0 only 190
# to 330 ms after the count had stopped (C23 of the hardware note).
_STILL_TENTHS = const(2)
_STILL_MS = const(20)
# A ``turn`` or ``go_to`` that has to wait for the shaft to stand still before it starts (after an unfinished move) gives up after this long and
# raises ``MotorError``. A stop coasts 7 to 11 degrees at 30 percent and 23 to 41 degrees at 100 percent (``code_stage4d.py`` M16); the wait
# for stillness after it took 91 to 195 ms on the board, the 20 ms quiet window included (``code_stage4c.py`` E10,
# ``Notes/hardware/EF05071_speed-and-arrival-log.md``, deployments 9 and 10), so only a shaft that is held, turned by hand or driven by a load
# reaches this.
_SETTLE_LIMIT_MS = const(1000)
# A ``turn`` or ``go_to`` whose shaft has not moved by more than ``_STARTED_TENTHS`` within ``_START_LIMIT_MS`` after its move frame stops the
# motor and raises ``MotorError``: no motor in the port, a held shaft, a speed too low to turn it, or dead reads, all of which would otherwise
# make the wait hang. The slowest turning shaft on the board moved 1 degree in about 45 ms (1 percent; at 1 percent one motor did not turn at
# all; ``Notes/hardware/EF05071_smart-brick-motor.md``, C25). A shaft that stops later, in the middle of a move, is waited for without limit.
_STARTED_TENTHS = const(10)
_START_LIMIT_MS = const(500)
# ``go_home`` returns, and lets other tasks command the motor again, this long after the zero command. A move sent up to 200 ms after the shaft
# arrived (about 0.3 s after the command) was lost on the board, one sent 400 ms after it acted
# (``Notes/hardware/EF05071_smart-brick-motor.md``, C18), and the vendor waits 1 s.
_HOME_HOLD_MS = const(1000)
_HOLD_POLL_MS = const(10)  # a task that waits for the end of such a hold looks again after this long
# After the zero command the count jumps at once to about the shaft's distance from home and stays there while the shaft rests, about 40 ms
# (``Notes/hardware/EF05071_smart-brick-motor.md``, C17). ``go_home`` reads it for at most this long, and stops as soon as a read is smaller than the
# largest one by more than ``_JUMP_MOVING`` tenths: the count runs down to 0 from then on.
_JUMP_WINDOW_MS = const(80)
_JUMP_MOVING = const(50)
# When ``go_home`` has run before, the count counts from home and the distance from home is the count before the zero command, wrapped. If that
# differs from the jump by more than this (tenths: 30 degrees; the jump is short, about 9 degrees at 120 degrees from home and up to about 22
# beyond 155 degrees), the Nezha was switched off and on in between, and the jump is used.
_SAME_FRAME_TOLERANCE = const(300)
# Same two bits as ``leds.Token``. This class stays here; the motor is not an LED strip.
_EXPIRED_MASK = const(1)
_COMPLETED_MASK = const(2)


class MotorError(RuntimeError):
    """The motor could not do what was asked, for a reason in the hardware or in the timing of the program, not a wrong argument.

    Raised when the motor's answers keep getting disturbed (another task sends a command every few milliseconds); when a ``turn`` or
    ``go_to`` found the shaft still moving after a stop and it did not stand still within about 1 second (held, turned by hand, or driven
    by a load); and when the shaft of a ``turn`` or ``go_to`` does not start to turn within half a second (no motor in that port, the shaft
    held, or a speed too low to turn it). Catch it with ``except MotorError``; it is also a ``RuntimeError``.
    ```
        try:
            await motor.turn(90, CLOCKWISE)
        except MotorError as error:
            print("the motor did not turn:", error)
    ```
    """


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
      The move runs at the target speed set with ``0x77`` that is current when its frame arrives, and keeps that speed to the end.
    - ``0x77`` sets the target speed that later relative moves ``0x70`` use, until the next speed setting via ``0x77``. After the controller is
      switched on, the setting is 100 percent; no other opcode this file sends changes it (``Notes/hardware/EF05071_smart-brick-motor.md``, C23).
      It is one setting for the whole controller: it applies to the ``0x70`` commands of every motor. The value of ``[2]`` (the motor port) is
      ignored; this file sets it to 0, as ElecFreaks' MakeCode code does. Of the opcodes this file sends, only ``0x70`` uses it. This opcode does
      not start a move. Set ``[2] = [3] = [6] = 0``.
      ``[5]`` and ``[7]`` contain the speed, ``[5]`` holding the high byte and ``[7]`` the low byte. The value is a percent of top speed times 9, so 100 is encoded as 900
      (caution: the frame specifies the speed as 0 … 900, which is a finer resolution than the 0 … 100 percent of top speed specified for opcode ``0x60``. This file still
      sends an integer percent of top speed times 9, so those calls have the same 101 steps as ``0x60``).
    - ``0x5D`` turns the shaft to an angle 0…359. ``[5]`` and ``[7]`` contain the angle, ``[5]`` holding the high byte and ``[7]`` the low byte.
      ``[6]`` is the path: value ``1`` for the shortest path, ``2`` for clockwise, ``3`` for counterclockwise. Method ``_encode_path_to_byte`` produces ``[6]``.
      This opcode does not use ``[3]`` (here ``[3]=0``; caution: ``[3]`` encodes direction on other opcodes, with a different convention).
      The frame carries no speed: the shaft always turns at top speed, about 1030 degrees per second
      (``Notes/hardware/EF05071_smart-brick-motor.md``, C23).
      This library does not send ``0x5D`` (``go_to`` is a relative move, so that it has a speed).
      WARNING, for code that sends it: after ``0x5D`` no frame of any kind, for any motor, may go to the controller for at least 4 ms. The vendor's
      MakeCode code waits 4 ms right after it, with the comment "otherwise there is a BUG". On the board, two absolute moves of one motor 1 ms
      apart put the controller into the zero-read state (every read returns 0 until the Nezha is switched off and on), and 2, 4 and 8 ms apart
      did not; every frame kind passed at 2 ms and more (``Notes/hardware/EF05071_smart-brick-motor.md``, C14; run S4-M8 of ``code_stage4d.py``).
      The 6 ticks of ``_COOLDOWN_TICKS`` (more than 3.9 ms) are long enough, if they hold back every frame and not only read requests.
    - ``0x60`` starts the shaft and leaves it turning. ``[3]`` is the direction (specified above).
      ``[5]`` is the speed 0 … 100 (percent of top speed), stored in one byte. Set ``[6] = 0xF5`` and ``[7] = 0``.
    - ``0x5F`` stops the motor at its current position. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
    - ``0x46`` retrieves the motor's current angle and does not command a move. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      The reply is 4 little-endian bytes, in tenths of a degree.
    - ``0x47`` asks how fast the shaft is turning. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``. The angular velocity is returned as 2 little-endian
      bytes, in units of degrees per second. ``angular_velocity`` returns that count. ``speed`` converts it to rotations per second with ``floor(raw / 3.6) * 0.01``,
      since 360 degrees per second is 1 rotation per second.
    - ``0x1D`` drives the shaft to the motor's home and sets the angle count to 0 there (``go_home``). Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      Board runs: the home is a pose fixed inside the motor, the same marked pose on every motor (a thin line on the body and one on the red
      disk line up there), and it survives power cycles; it is not the power-on pose. The shaft takes the short way (from about +176 to +180
      degrees the long way, clockwise), at up to about 700 degrees per second whatever the target speed, and arrives in about 0.5 s, within about
      4 degrees of the marks. The count jumps at once to about the signed distance from home (the turns counted so far are dropped; short by
      about 9 degrees at 120 degrees from home, capped near +157 and -162 degrees) and runs down to 0. The motor ignores a stop during the drive, and
      a move of the same motor sent during it or up to 200 ms after it arrives is lost.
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
    - ``0x77`` sets the target speed for later relative moves ``0x70``, as a percent of top speed times 9, in ``[5]`` and ``[7]``.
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


# The lowest speed, in percent of top speed, that ``start``, ``turn`` and ``go_to`` accept (Alex, 2026-12-21: one value for all). Below it
# ``start`` often does not turn the shaft at all: within 2 s it did not move 36 of 100 shafts at 5 percent, 3 of 100 at 6 and none of 100 at 7
# and at 8, mostly counterclockwise and mostly one of the two motors (``Notes/hardware/EF05071_smart-brick-motor.md``, C27). A relative move
# turned at 1 percent too, but in small jumps (C26 there).
_MIN_SPEED = const(8)


def _check_speed(speed: int, stop_allowed: bool = False) -> None:
    """Raise ``TypeError`` unless ``speed`` is an int, and ``ValueError`` unless it is in ``_MIN_SPEED``..100, or 0 when ``stop_allowed``.
    The number is a percent of top speed: 100 is the fastest speed a command can request, and 0 (``start`` only) is stopped. Unlike a signed
    angular velocity, it carries no direction. Direction is a separate argument: ``CLOCKWISE`` or ``COUNTERCLOCKWISE``.
    The check should run before ``_acquire``, so a rejected value does not expire the previous command."""
    if type(speed) is not int:  # ``type(speed) is int`` is exact, also rejecting ``bool`` which is a subclass of ``int``.
        raise TypeError(f"Motor speed must be an integer, got '{speed}'")
    if speed < 0 or speed > 100:
        raise ValueError(
            f"Motor speed must be {_MIN_SPEED}..100 (percent of top speed), but got '{speed}'. A negative number is not the other direction. "
            "Pass CLOCKWISE or COUNTERCLOCKWISE as the direction"
        )
    if speed < _MIN_SPEED and not (stop_allowed and speed == 0):
        raise ValueError(f"Motor speed must be at least {_MIN_SPEED} (percent of top speed), but got '{speed}': slower, the motor may not turn at all")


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
    # Maintainer: ``(tenths + 5) // 10`` rounds to the nearest whole degree. The floor division by 10 cuts off the last digit, so adding 5 first
    # carries a last digit of 5 to 9 into the next degree (a half degree rounds up). The largest inputs, 3595 to 3599, give 360, which is the
    # same pose as 0, so the next ``if`` returns 0.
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


def _remaining(stamp: int) -> int:
    """Ticks until ``stamp``, or 0 when it has passed."""
    left = (stamp - _ticks_ms()) & _TICKS_MASK
    if 0 < left <= _MAX_COOLDOWN_TICKS:
        return left
    return 0


class _MotorController:
    """The Nezha V2 motor controller at one I2C address, shared by its four motors, and the rules for talking to it.

    What the controller does wrong: when a read request for a motor follows a command for that motor within less than about 1 ms, every
    later angle and speed read returns 0 until the Nezha is switched off and on (the zero-read bug; hardware note
    ``Notes/hardware/EF05071_smart-brick-motor.md``, section "Board findings: the zero-read bug"). It also has one reply buffer for all
    motors, and a frame that reaches it between a read request and the fetch of the reply can turn that reply into 0.

    This object makes sure that no code path of this library sends such a pair or uses such a reply. It is the only place that talks to the
    controller, and it keeps four things:

    - ``_read_after``: a tick stamp, the end of the cool-down. No read request goes out before it. Every command moves it forward (``command``).
    - ``_frames``: the number of frames sent so far, commands and read requests. A read compares it before its request and before its fetch;
      any other frame in between means that the reply may be lost, and the read starts again (``read``).
    - ``_readers``: a lock. One asynchronous read at a time, because of the single reply buffer.
    - ``_held``: the motors whose commands are kept back while ``go_home`` drives them home (``hold_commands_for``).

    A command never waits for a read. It goes out at once, except for a command of a motor in ``_held``, which is kept and sent when the hold
    ends. The tick stamps come from ``supervisor.ticks_ms()`` (modulo 2**29) and are
    compared by wrap-safe subtraction.
    """

    # Maintainer: why the cool-down is for the whole controller and not per motor (Alex, 2026-12-19). The only gain of one per motor is a read of
    # one motor that comes within about 4 ms after a stop, start or relative move of another motor: it could go at once instead of waiting up to
    # about 4 ms. Nothing else improves. Two reads of different motors still take turns, because the controller has one reply buffer. The 4 ms
    # wait for the reply stays shared, because a frame for any motor during that wait can wipe the reply. ``turn`` sends the target speed with its
    # move, a frame for the whole controller. If a program ever needs a cool-down per motor, it is one
    # stamp per motor beside ``_read_after``, set in ``command`` and checked in the reads (``Notes/motor-review-todo.md``, "Deferred: a pause per motor").

    def __init__(self, bus: I2CBus, address: int) -> None:
        self._device = I2CDevice(address, port=bus)  # opens the bus; a failure raises before anything is shared
        passed = (_ticks_ms() - 1) & _TICKS_MASK  # a stamp one tick ago: nothing is due
        self._read_after = passed
        self._frames = 0
        self._readers = asyncio.Lock()
        self.retries = 0  # how many reads have been discarded and made again so far, for tests and benches
        # How many angle reads had an all-zero first reply and a nonzero second one: a stray zero that the zero retry caught. Kept to decide
        # whether the retry is still needed (``Notes/motor-review-todo.md``, "Deferred: drop the zero-angle retry once the library is mature").
        self.stray_zeros = 0
        # The target speed (``0x77``) the controller holds, as sent (percent times 9), or ``None`` while it is not known: at the start of the
        # program and after a failed write. No other frame this file sends changes the setting: after a target speed of 30 percent, a start,
        # a stop, the zero command, an absolute move and angle, speed and version reads each left it at 30 percent (``code_stage4g.py`` P6,
        # ``Notes/hardware/EF05071_speed-and-arrival-log.md``, deployment 7). ``_send_target_speed`` skips a frame that would send the same value.
        self.target_speed = None
        self._held = []  # motor numbers whose commands wait (a motor that is driving home)
        self._held_frames = []  # copies of the frames kept for them, in the order they were sent

    def command(self, frame: bytearray) -> None:
        """Send the command ``frame`` (a frame that gets no reply) at once, then set the cool-down of the read requests.

        A frame for a motor in ``_held`` is not sent: a copy is kept, and ``release_commands`` sends it. The frame carries its motor in byte 2
        (0 is the whole controller, which is never held).

        The cool-down is ``_COOLDOWN_TICKS`` ticks (more than 3.9 ms). A read request that would go out within it waits until it has passed; a
        later one does not wait. The command itself does not wait: a stop, for example, goes out at once.
        """
        if self._held and frame[2] in self._held:
            self._held_frames.append(bytes(frame))
            return
        self._frames += 1
        try:
            self._device.write(frame)
        except OSError:
            # The stamp is also set after a failed write: a frame that partly went out may still have reached the controller. For the same
            # reason the target speed is no longer known.
            self._stamp()
            self.target_speed = None
            raise
        self._stamp()
        if frame[4] == 0x77:
            self.target_speed = (frame[5] << 8) | frame[7]

    def hold_commands_for(self, motor: int) -> None:
        """From now on every command for ``motor`` (1 to 4) is kept back, until ``release_commands``. Reads and other motors are not held."""
        self._held.append(motor)

    def release_commands(self, motor: int) -> None:
        """End the hold of ``motor`` and send the commands kept for it, in the order they were sent."""
        self._held.remove(motor)
        kept = self._held_frames
        self._held_frames = []
        for frame in kept:
            if frame[2] == motor:
                self.command(frame)
            else:
                self._held_frames.append(frame)

    async def wait_released(self, motor: int) -> None:
        """Wait, with ``await``, until commands for ``motor`` are no longer held. Returns at once, without yielding, when they are not."""
        while motor in self._held:
            await asyncio.sleep_ms(_HOLD_POLL_MS)

    def _stamp(self) -> None:
        """Set the cool-down after a command: ``_COOLDOWN_TICKS`` from now."""
        self._read_after = (_ticks_ms() + _COOLDOWN_TICKS) & _TICKS_MASK

    async def read(self, frame: bytearray, dest: bytearray, settle_ms: int, retry_zero: bool) -> None:
        """Send the read request ``frame``, wait ``settle_ms`` for the reply, and read it into ``dest``. Other tasks run during the waits.

        ``frame`` must not change while this runs: no other task may write to it. When ``retry_zero`` is true and the reply is all zero bytes,
        the read is made once more and the second reply is accepted (a stray zero angle; a real zero is read twice, which costs one more read).

        A read is a reply to exactly its own request, or it is discarded and made again. Raises ``MotorError`` when other code has disturbed
        it more than ``_INTERFERENCES`` times: another task that sends a command every few milliseconds would otherwise keep it waiting for ever.
        """
        # Maintainer: why the reply is right (``Notes/motor-async-read-plan.md``, section 4). Every frame that another task can send in the gap
        # between the request and the fetch increments ``_frames``, and the check after the gap sees it. No ``await`` follows the check until the
        # fetch has finished, so no frame can slip in between. The check of the cool-down runs before every request, also before the repeat after
        # an interrupting command: a command that lands inside a pending read of the same motor needs more than 2.6 ms before the next request.
        # Commands never take ``_readers``; a stop must not wait for a read.
        async with self._readers:
            interferences = 0
            zero_read = False
            while True:
                seen = self._read_after
                while _remaining(self._read_after):
                    await asyncio.sleep_ms(0)
                    if self._read_after != seen:  # a command moved the cool-down forward while this read waited
                        seen = self._read_after
                        interferences += 1
                        self.retries += 1
                        if interferences > _INTERFERENCES:
                            raise MotorError("could not read the motor: other code keeps sending commands")
                mark = self._frames  # no await between the last check of the cool-down and the request
                self._frames = mark + 1
                self._device.write(frame)
                await asyncio.sleep_ms(settle_ms)
                if self._frames != mark + 1:  # a frame went out in the gap: the reply may be lost; the request stays behind unread
                    interferences += 1
                    self.retries += 1
                    if interferences > _INTERFERENCES:
                        raise MotorError("could not read the motor: other code keeps sending commands")
                    continue
                self._device.readinto(dest)  # no await between the check and the fetch
                if retry_zero and not any(dest):
                    if not zero_read:
                        zero_read = True
                        continue
                elif zero_read:
                    self.stray_zeros += 1
                return

    def read_blocking(self, frame: bytearray, dest: bytearray, settle_ms: int, retry_zero: bool) -> None:
        """Like ``read``, but the waits block: nothing else runs meanwhile. For a plain method (``set_zero``) that cannot ``await``.

        First waits out the rest of the cool-down after the last command, if any (a blocking sleep of 6 ticks at most, also when another
        motor sent that command). The request counts as a frame, so an asynchronous read that is in its gap meanwhile sees it and makes its read again.
        """
        for attempt in range(2 if retry_zero else 1):
            left = _remaining(self._read_after)
            if left:
                time.sleep(left / 1000)
            self._frames += 1
            self._device.write_then_read(frame, dest, settle_s=settle_ms / 1000)
            if any(dest):
                if attempt:
                    self.stray_zeros += 1
                return


_controllers = {}  # (bus, address) -> ``_MotorController``; host tests replace it with an empty dict per test


def _controller_for(port: MotorPort) -> _MotorController:
    """The one controller object for the bus and address of ``port``, created at the first motor on it."""
    key = (port.i2c, port.motor_controller_address)
    controller = _controllers.get(key)
    if controller is None:
        controller = _MotorController(port.i2c, port.motor_controller_address)
        _controllers[key] = controller
    else:
        port.i2c.init()  # a later motor reopens a bus that was deinitialized; idempotent otherwise
    return controller


class PlanetXSmartMotor:
    """One PlanetX smart motor on NezhaV2 board's interface M1, M2, M3, or M4.

    Create one object per motor. A second ``PlanetXSmartMotor`` on a port that already has one raises ``ValueError``.
    ``deinit()`` stops the shaft and gives the port back (then you can create a new ``PlanetXSmartMotor`` on the same port).

    ``angle()`` tells where the shaft is, in degrees from its zero mark, as a whole number from 0° to 359°. Write ``await`` before it, and before
    ``encoder_tenths()``, ``speed()`` and ``angular_velocity()``: the motor needs a few milliseconds to prepare its answer, and other tasks run
    meanwhile. The angle grows while the shaft turns ``CLOCKWISE``. That is the direction in which the red disk moves when you look at the
    motor with the white motor body behind the red disk and the shaft pointing towards you. You are then at the shaft end, where the gear or
    wheel sits (see ``planetx.motor`` for the picture).

    The zero mark is initially the position the shaft has when the motor is powered on. Calling ``set_zero()`` changes the zero position to wherever
    the shaft is now, without turning the shaft. It also stops a move that is running, like ``stop``. ``go_home()`` drives the shaft to the
    motor's home, a pose built into the motor that stays the same when the power goes off; the zero mark stays where it was, and
    ``home_position()`` tells where the home is in your angles. ``go_to`` specifies the destination as an angle that is relative to this zero
    position. ``turn`` is a step from wherever the shaft is now.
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
        self._homed = False  # True once ``go_home`` has run: the motor's count then counts from its home (until the Nezha is switched off)
        self._token = Token()
        self._buf = bytearray(8)  # Pre-allocated 8-byte frame for the commands of this motor; ``_fill`` writes into it, ``_send`` sends it at once
        # The two read requests are filled once and never change: a read waits at an ``await`` while other code of this motor may refill ``_buf``.
        self._angle_request = bytearray(8)
        self._speed_request = bytearray(8)
        _fill(self._angle_request, self._index, 0, 0x46, 0, 0xF5, 0)
        _fill(self._speed_request, self._index, 0, 0x47, 0, 0xF5, 0)
        self._read4 = bytearray(4)
        self._read2 = bytearray(2)
        self._settle_ms = _SETTLE_MS  # between a read request and its reply, in milliseconds
        # How long, in whole milliseconds, a waiting ``turn`` or ``go_to`` sleeps between two reads of the angle while the end is far.
        self._poll_ms = 29
        # 29 is prime and apart from the other periodic tasks (button poll 17 ms, strip and display waits 47 ms). The real period is 29 ms plus one
        # read (about 7 ms, longer when another motor's read goes first), so it jitters, which also keeps it out of step with fixed-period tasks.
        self._controller = _controller_for(port)  # opens the bus; a failure raises and leaves the port free
        # Maintainer: the motor is stopped when the object is made, and the shaft counts as possibly moving (``_may_move``). A soft reboot of the
        # board (after a file copy, for example) does not stop a motor that the old program left running, and the new program's first command
        # may come much later (a button press). The stop is the first write to the controller. A switched-off Nezha fails earlier, in
        # ``_controller_for`` above: the Nezha powers the pull-up resistors of the bus, so ``busio.I2C`` refuses to open it with ``RuntimeError``
        # ("No pull up found on SDA or SCL"; board, 2026-12-21, ``Notes/hardware/EF05071_smart-brick-motor.md``, C28). A controller that does not
        # answer on a working bus raises ``OSError`` at the stop. Either way the port is not taken. A motor that is not plugged into the port
        # is not noticed: the controller answers for every port (reads of an empty port return 0; the same note, C12).
        # ``_may_move`` is True while the shaft may still turn: after ``start``, after a move was sent, while a stop coasts, and from here on.
        # It is False once a wait saw the shaft arrive or stand still. A ``turn`` or ``go_to`` that finds it True stops the shaft and waits for it
        # to stand still before it reads its start (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 6, item 6).
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._controller.command(self._buf)
        self._may_move = True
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

    def _send(self, frame: bytearray) -> None:
        """Write the command ``frame`` to the motor controller. Raises ``RuntimeError`` after ``deinit``.

        Every frame this class sends without a reply is a command: it goes out at once and sets the cool-down of the read requests (the
        zero-read bug, see ``_MotorController``).
        Callers pass ``self._buf`` after ``_fill``: one pre-allocated frame buffer for all commands, no allocation per command."""
        if self._closed:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")
        self._controller.command(frame)

    async def _read_into(self, opcode: int, dest: bytearray) -> None:
        """Send a read request ``opcode``, wait ``_settle_ms`` (4 ms) for the motor to prepare its answer, then read the answer into ``dest``.
        Raises ``RuntimeError`` after ``deinit()``. Only two opcodes are valid here (others are undefined behaviour), each requiring ``dest``
        to be a ``bytearray`` of the expected length (unchecked):
         - ``0x46`` (angle) replies with 4 bytes; the caller is recommended to provide ``self._read4``  as ``dest``to avoid repeated allocations.
           Use ``_firmware_tenths_from`` to decode the 4-byte value in ``dest``.
         - ``0x47`` (speed) replies with 2 bytes; recommended to provide ``self._read2`` as ``dest``. ``_read_speed_count`` decodes the result.
        Any other ``opcode`` is a command, not a read (for example ``0x5F`` stop or ``0x70`` move), and the motor sends no reply to it."""
        if self._closed:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")
        # The controller waits out the cool-down after the last command, if any, and checks that no other frame disturbed the read
        # (``_MotorController.read``).
        # The waits yield, so other tasks run meanwhile, and a command of theirs never waits for this read. A zero angle is read once more.
        request = self._angle_request if opcode == 0x46 else self._speed_request
        await self._controller.read(request, dest, self._settle_ms, opcode == 0x46)

    async def _motor_angle_tenths(self) -> int:
        """Read the shaft angle in tenths of a degree, 0..3599, as the controller counts it (before ``_zero_offset`` is applied)."""
        await self._read_into(0x46, self._read4)
        return _firmware_tenths_from(self._read4) % _FULL_TURN

    def _motor_angle_tenths_blocking(self) -> int:
        """``_motor_angle_tenths`` for a plain method: the waits block the event loop (about 7 to 14 ms). Used by ``set_zero()`` only."""
        if self._closed:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")
        self._controller.read_blocking(self._angle_request, self._read4, self._settle_ms, True)
        return _firmware_tenths_from(self._read4) % _FULL_TURN

    def _to_student_reference(self, motor: int) -> int:
        """Convert a motor angle into the student reference (tenths, 0..3599): ``(motor - zero_offset) % 3600``."""
        return (motor - self._zero_offset) % _FULL_TURN

    def _send_move(self, wire_direction: int, amount: int, unit: int, speed: int) -> None:
        """Send the target speed and then the relative move ``0x70``, back to back. Callers do not ``await`` between their start read and this."""
        # The target speed is one setting for every motor, and a relative move takes the one current when its frame arrives
        # (``Notes/hardware/EF05071_smart-brick-motor.md``, C23).
        # So the speed and the move go out back to back, with no ``await`` in between: no other task can send its own speed between them.
        self._send_limit(speed)
        _fill(self._buf, self._index, wire_direction, 0x70, (amount >> 8) & 0xFF, unit, amount & 0xFF)
        self._may_move = True
        self._send(self._buf)

    def _arrived(self, token: Token) -> None:
        """End a waited move: complete ``token`` unless it expired, and if it completed, count the shaft as standing at its target."""
        token._complete_unless_expired()
        if token.was_completed:
            self._may_move = False

    async def _read_until_still(self, token: Token | None, limit_ms: int) -> tuple[bool, int]:
        """Read the count back to back until the shaft stands still, ``token`` expires, or ``limit_ms`` have passed.

        Still means: the count has changed by at most ``_STILL_TENTHS`` over at least ``_STILL_MS``. Returns ``(still, count)`` with the last
        count read (tenths, not wrapped). ``still`` is False after an expired ``token`` (the caller checks it) and after ``limit_ms``."""
        started = _ticks_ms()
        await self._read_into(0x46, self._read4)
        count = _firmware_tenths_from(self._read4)
        quiet_count, quiet_since = count, _ticks_ms()
        while not (token is not None and token.is_expired):
            await self._read_into(0x46, self._read4)
            count = _firmware_tenths_from(self._read4)
            now = _ticks_ms()
            if abs(count - quiet_count) > _STILL_TENTHS:
                quiet_count, quiet_since = count, now
            elif ((now - quiet_since) & _TICKS_MASK) >= _STILL_MS:
                return True, count
            if ((now - started) & _TICKS_MASK) >= limit_ms:
                break
        return False, count

    async def _start_count(self, token: Token) -> int | None:
        """The count a move starts from (tenths, not wrapped), read once the shaft stands still; ``None`` when ``token`` expired meanwhile.

        If the shaft may still turn (``_may_move``), a stop goes out first, so that an older move does not go on, and the count is read back to
        back until the shaft stands still. Raises ``MotorError`` when it does not within ``_SETTLE_LIMIT_MS``."""
        # Maintainer: why the shaft has to stand still. The move frame reaches the controller about 4 to 6 ms after the count was taken; a
        # shaft that still turns then (a coasting stop, or a move this one replaces) moves on, by up to about 6 degrees at top speed. The move
        # ends at the true start plus the amount, and the wait, which compares with the read start plus the amount, would never end
        # (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 6, item 6). After a move that arrived, the count is final 20 to 50 ms
        # after the arrival and was at most 1.1 degrees behind it on the board (C23 of the hardware note), well inside ``_ARRIVED``: no settle.
        if not self._may_move:
            await self._read_into(0x46, self._read4)
            return None if token.is_expired else _firmware_tenths_from(self._read4)
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send(self._buf)
        still, count = await self._read_until_still(token, _SETTLE_LIMIT_MS)
        if token.is_expired:
            return None
        if not still:
            raise MotorError(f"motor M{self._index} did not stand still within {_SETTLE_LIMIT_MS // 1000} s after the stop")
        self._may_move = False
        return count

    async def wait_for_halt(self, timeout: float = 1.0) -> bool:
        """Wait until the shaft stands still, at most ``timeout`` seconds. Returns ``True`` once it stands still, ``False`` after the timeout.

        Sends nothing to the motor: it does not stop the shaft and does not replace a command that is running, like ``angle()``. After
        ``stop()`` the shaft coasts on for up to about 0.2 seconds; call this to wait for the end of it:
        ```
            motor.stop()
            if await motor.wait_for_halt():
                motor.set_zero()  # the zero mark goes exactly where the shaft came to rest
        ```
        Still means: the angle changed by at most 0.2 degrees in 20 ms. Write ``await`` before the call. Raises ``RuntimeError`` after
        ``deinit()``."""
        # It leaves ``_may_move`` as it is: a move sent just before may not have started yet (the shaft starts 6 to 47 ms after the frame), so a
        # still shaft here does not mean that no command drives it.
        if self._closed:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")
        still, _ = await self._read_until_still(None, int(timeout * 1000))
        return still

    def _send_limit(self, speed: int) -> None:
        """Send the target speed (percent of top speed) for later relative moves with opcode 0x77 to port 0, the setting for the whole controller.

        Sends nothing when the controller holds that value already (``_MotorController.target_speed``): the frame blocks the CPU for about 1 ms."""
        _check_speed(speed)
        value = speed * 9
        if self._controller.target_speed == value:
            return
        _fill(self._buf, 0, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)
        self._send(self._buf)

    async def _wait_turned(self, token: Token, start: int, target: int) -> None:
        """Poll the motor's own count until it is within ``_ARRIVED`` of ``target`` (tenths of a degree, not wrapped), or ``token`` expires.

        Far from the end the wait between polls is ``_poll_ms``; once the time to the end, estimated from the last two reads, is less than
        ``_NEAR_MS``, the polls follow each other at once. Call it right after the move frame: when the count has not moved by more than
        ``_STARTED_TENTHS`` from ``start`` within ``_START_LIMIT_MS``, the motor is stopped and ``MotorError`` raised.
        """
        # Maintainer: the count is cumulative and signed (``Notes/hardware/EF05071_smart-brick-motor.md``, C17), so the target is a plain number: one
        # and two turns are 3600 tenths apart, and no poll interval is too long. A reading a few tenths behind the start, against the direction
        # of the move, changes nothing; such readings came at the start of 7 of 18 turns on the board (C23 there), and a sum of steps modulo one
        # turn counted each as almost a full turn (C22 there). A relative move ended within 0.6 degrees of its target on the board, well inside ``_ARRIVED``.
        before = None  # (ticks, count) of the previous poll
        sent = _ticks_ms()
        started = False
        while not token.is_expired:
            await self._read_into(0x46, self._read4)
            count = _firmware_tenths_from(self._read4)
            left = abs(target - count)
            if left <= _ARRIVED:
                return
            wait = self._poll_ms
            now = _ticks_ms()
            if not started:
                if abs(count - start) > _STARTED_TENTHS:
                    started = True
                elif ((now - sent) & _TICKS_MASK) >= _START_LIMIT_MS:
                    self.stop()
                    raise MotorError(f"motor M{self._index} does not turn: is a motor plugged into M{self._index}? Is the shaft held, or the speed too low?")
            if before is not None:
                moved = abs(count - before[1])
                elapsed = (now - before[0]) & _TICKS_MASK
                if moved and left * elapsed < _NEAR_MS * moved:  # at the last speed, the end is less than _NEAR_MS away
                    wait = 0
            before = (now, count)
            await asyncio.sleep_ms(wait)

    async def _wait_home(self, token: Token) -> None:
        """Poll the motor's own count until it is within ``_ARRIVED`` of 0, or ``token`` expires."""
        # The count itself, not wrapped into one turn: the zero command makes it jump at once to the signed distance from home (capped near +1570 and
        # -1624 tenths) and run down to 0, so a count of a whole number of turns before the jump cannot end this wait by mistake. On the board, a read
        # right after the command already saw the jumped count (``code_stage4d.py`` M9).
        while not token.is_expired:
            await self._read_into(0x46, self._read4)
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

    async def angle(self) -> int:
        """Reads the current angular position of the motor, measured in degrees from the zero mark: 0°-359°. The angle grows while the shaft turns ``CLOCKWISE``.
        This takes a few milliseconds for the motor to prepare its answer. Write ``await`` before the call: ``degrees = await motor.angle()``, so other tasks can
        run while the motor prepares its answer. Does not stop or replace a move that is already running.
        """
        return _normalized_degrees_from_tenths(self._to_student_reference(await self._motor_angle_tenths()))

    async def encoder_tenths(self) -> int:
        """The motor's own angle count: a whole number of tenths of a degree, with a sign, and not wrapped into one turn.

        A tenth of a degree is the smallest step the motor reports, so 10 is one degree and 3600 is one full turn.
        ``angle()`` rounds this count to whole degrees and wraps it into one turn (0 to 359). This method does neither. It keeps the
        sign and the number of whole turns, so it tells how far the shaft is from the zero pose, in which direction, and how many turns away:

            await motor.encoder_tenths()  # 3600 + 555: one full turn and 55.5 degrees on from the zero pose
            await motor.encoder_tenths()  # -10: one degree back from the zero pose

        The zero of this count is the pose the shaft had when the motor was powered on, until ``go_home()``, which makes the motor's home 0.
        ``set_zero()`` and ``go_zero()`` do not change this count, because they only move the zero mark of ``angle()``.
        Write ``await`` before the call. Does not stop or replace a move that is already running. Raises ``RuntimeError`` after ``deinit()``.

        Checked on two motors: ``CLOCKWISE`` makes the count rise, and the count keeps growing past 3600 (it reached 8188) instead of
        starting again at 0 after one turn. Not yet checked: that ``COUNTERCLOCKWISE`` makes the count fall below 0 from the zero pose.
        """
        await self._read_into(0x46, self._read4)
        return _firmware_tenths_from(self._read4)

    async def _read_speed_count(self) -> int:
        """Read the raw speed reply: 2 bytes, little-endian, unsigned (degrees per second according to the vendor; E1 checks the unit)."""
        # The speed reply is 2 bytes. A 4-byte read here waits for bytes the motor does not send.
        await self._read_into(0x47, self._read2)
        return self._read2[0] | (self._read2[1] << 8)

    async def speed(self) -> float:
        """Reads how fast the shaft is turning, in rotations per second (rps).

        One rotation per second means the shaft makes one full turn each second.
        360 degrees per second is 1 rotation per second.
        The result changes in steps of 0.01 rotation per second. One such step is 3.6 degrees per second,
        so a smaller change does not show up here.
        ``angular_velocity`` is how many degrees the shaft turns each second, and it changes by 1 degree per second.
        Write ``await`` before the call. Does not stop or replace a move that is already running.

            await motor.angular_velocity()  # 100 degrees each second
            await motor.speed()             # 0.27 rotations each second, while the shaft stays at that 100
        """
        return laps_per_sec(await self._read_speed_count())

    async def angular_velocity(self) -> int:
        """Reads how fast the shaft is turning, in degrees per second.

        Angular velocity here is how many degrees the shaft turns each second.
        360 degrees per second is one full turn each second. ``speed`` reports that full turn as 1 rotation per second.
        ``speed`` changes in steps of 0.01 rotation per second, which is 3.6 degrees per second.
        This method changes by 1 degree per second, so it shows smaller changes than ``speed``.
        Write ``await`` before the call. Does not stop or replace a move that is already running.

            await motor.angular_velocity()  # 100 degrees each second
            await motor.speed()             # 0.27 rotations each second, while the shaft stays at that 100
        """
        return await self._read_speed_count()

    def stop(self) -> None:
        """Hold the shaft where it is.

        A ``turn``, ``go_to`` or ``go_home`` that was waiting ends, and its token's ``is_expired`` becomes true.
        The shaft coasts on a little after the stop: about 10 degrees at speed 30, up to about 40 degrees at speed 100, for up to about 0.2
        seconds. ``await motor.wait_for_halt()`` waits until it stands still. A ``turn`` or ``go_to`` right after a stop waits for that itself.
        During the drive of ``go_home`` the motor does not obey the stop: the shaft goes on home. A stop sent from another task while
        ``go_home`` has not returned yet is held back, and goes out when ``go_home`` returns.
        """
        # On the board a stop halts a running ``start``, an absolute move ``0x5D`` and a relative move (``turn`` in DEGREES, TURNS and SECONDS;
        # coasting 7 to 11 degrees at 30 percent, 23 to 41 at 100 percent, ``code_stage4d.py`` M16), and is ignored during the drive home
        # (``Notes/hardware/EF05071_smart-brick-motor.md``, C18).
        self._acquire()
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send(self._buf)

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
        This call blocks the event loop for about 10 to 20 ms (the read of the angle), so call it at a quiet moment, not in a fast loop.
        The pose is taken at the moment of the call, also while another task's ``go_home()`` is still driving the shaft home, and also while
        the shaft still coasts after a move: call it with the shaft at rest. After a move that was cut short:
        ```
            motor.stop()
            await motor.wait_for_halt()  # the shaft coasts for up to about 0.2 seconds
            motor.set_zero()
        ```
        """
        # Why the motor stops: a running ``go_to`` was sent for the old zero, so it would end at a pose that no longer has the angle asked for.
        # The stop and the expired token end that move and its wait.
        if degrees is not None:
            # The pose that reads ``degrees`` now has the motor angle ``zero_offset + 10 * degrees`` tenths. That motor angle is the new zero
            # offset, wrapped into 0..3599.
            zero_offset = (self._zero_offset + degrees * 10) % _FULL_TURN
        self._acquire()
        _fill(self._buf, self._index, 0, 0x5F, 0, 0xF5, 0)
        self._send(self._buf)
        if degrees is None:
            self._zero_offset = self._motor_angle_tenths_blocking()  # the pose the shaft is in now is the new zero, kept to the tenth
        else:
            self._zero_offset = zero_offset

    def start(self, speed: int, direction: int) -> Token:
        """Start turning and return immediately.

        ``speed`` is 8-100, a percent of top speed, or 0, which stops the shaft. 100 is the fastest speed this command can request; below 8
        the motor may not turn at all, so a speed from 1 to 7 raises ``ValueError``. The shaft keeps going until ``stop`` or another move. ``was_completed`` stays false, because the shaft is still turning.
        ``is_expired`` becomes true when ``stop`` or another move takes the motor.
        """
        wire_direction = _encode_direction_to_byte(direction)
        _check_speed(speed, True)
        token = self._acquire()
        _fill(self._buf, self._index, wire_direction, 0x60, speed, 0xF5, 0)
        self._may_move = True
        self._send(self._buf)
        return token

    async def turn(self, amount: int, direction: int, *, speed: int = 100, unit: int = DEGREES) -> Token:
        """Turn ``amount`` from the current pose, and wait until it finishes.

        ``unit`` is ``DEGREES``, ``TURNS``, or ``SECONDS``. ``amount`` is a whole number from 0 to 65535 in that unit.
        ``speed`` is 8-100, a percent of top speed; a lower value raises ``ValueError`` (below 8 the motor may not turn at all).
        Returns a token. ``was_completed`` is true when the wait ended on its own.
        ``is_expired`` means another command took over. A later command can set
        ``is_expired`` and leaves ``was_completed`` as it was.
        If the shaft may still be turning (after ``start``, after ``stop``, or while another move runs), the motor is stopped first and the
        turn starts once the shaft stands still, about a tenth of a second later. ``MotorError`` is raised when it does not stand still within
        1 second (the shaft is held or turned by hand), and when the shaft does not start to turn within half a second: then the motor is
        stopped first (no motor in that port, the shaft held, or a speed too low to turn it).
        """
        _check_amount(amount)
        if unit not in (DEGREES, TURNS, SECONDS):
            raise ValueError("unit must be DEGREES, TURNS, or SECONDS")
        wire_direction = _encode_direction_to_byte(direction)
        _check_speed(speed)
        token = self._acquire()
        await self._controller.wait_released(self._index)  # another task's ``go_home`` of this motor is still running: its commands wait
        if token.is_expired:
            return token
        if unit == SECONDS:
            self._send_move(wire_direction, amount, SECONDS, speed)
            await self._wait_seconds(token, amount)
            token._complete_unless_expired()
            return token
        tenths = amount * _FULL_TURN if unit == TURNS else amount * 10
        start = await self._start_count(token)  # the count before the move, not wrapped, with the shaft standing still
        if start is None:  # another task took the motor while this one waited for its first read: the move is not sent
            return token
        self._send_move(wire_direction, amount, unit, speed)
        # Clockwise makes the count rise (measured on two motors).
        await self._wait_turned(token, start, start + tenths if direction == CLOCKWISE else start - tenths)
        self._arrived(token)
        return token

    async def go_to(self, angle: int, direction: int = SHORTEST, *, speed: int = 100) -> Token:
        """Turn to ``angle`` degrees from the zero mark, and wait.

        ``direction`` defaults to the shortest way. Pass ``CLOCKWISE`` or ``COUNTERCLOCKWISE`` to force a direction; the shaft then turns up to
        almost a full turn. ``speed`` is 8-100, a percent of top speed, as on ``turn``. A shaft that already stands within half a degree of
        ``angle`` does not turn, and the call completes at once.
        ``was_completed`` and ``is_expired`` mean the same as on ``turn``, and so do the stop and wait for a shaft that may still be turning
        and the ``MotorError`` when the shaft does not start to turn.
        """
        if type(angle) is not int:
            raise TypeError(f"angle must be an integer, got '{angle}'")
        _check_speed(speed)
        if direction not in (SHORTEST, CLOCKWISE, COUNTERCLOCKWISE):
            raise ValueError("direction must be SHORTEST, CLOCKWISE, or COUNTERCLOCKWISE")
        token = self._acquire()
        await self._controller.wait_released(self._index)  # another task's ``go_home`` of this motor is still running: its commands wait
        if token.is_expired:
            return token
        # ``go_to`` is a relative move by the distance from the shaft's angle to ``angle``, so that it runs at ``speed``: the absolute move
        # ``0x5D`` has no speed (``Notes/hardware/EF05071_smart-brick-motor.md``, C23). It reads the count first and sends the move after it, like
        # ``turn``.
        start = await self._start_count(token)  # the count before the move, not wrapped, with the shaft standing still
        if start is None:
            return token
        # ``ahead``: how far ``angle`` lies from the shaft in the CLOCKWISE direction (count rising), in tenths, 0..3599.
        ahead = (self._zero_offset + angle * 10 - start) % _FULL_TURN
        if direction == CLOCKWISE:
            way = ahead
        elif direction == COUNTERCLOCKWISE:
            way = ahead - _FULL_TURN if ahead else 0
        else:
            way = ahead if ahead <= _HALF_TURN else ahead - _FULL_TURN
        degrees = (abs(way) + 5) // 10  # the frame carries whole degrees: this is the one place where the motor angle is rounded
        if degrees == 0:  # the shaft stands still at the angle already (``_start_count`` stopped anything that still turned): nothing to send
            token._complete_unless_expired()
            return token
        self._send_move(_encode_direction_to_byte(CLOCKWISE if way > 0 else COUNTERCLOCKWISE), degrees, DEGREES, speed)
        await self._wait_turned(token, start, start + degrees * 10 if way > 0 else start - degrees * 10)
        self._arrived(token)
        return token

    async def go_zero(self, direction: int = SHORTEST, *, speed: int = 100) -> Token:
        """Turn to the zero mark, and wait.

        Same direction and speed choices as ``go_to``.
        """
        return await self.go_to(0, direction, speed=speed)

    async def go_home(self) -> Token:
        """Drive the shaft to the motor's home, and wait. The zero mark stays where it was: ``angle()`` of the shaft's pose does not change.

        Every smart motor has the same home: a pose built into the motor and marked on it (a thin line on the white body and one on the red disk
        line up there). It stays the same when the power goes off. ``home_position()`` tells where the home is in your angles, so you can find it
        again after a restart.
        The shaft takes the short way, at most about half a turn (from just below half a turn it goes the long way round, clockwise), at the
        motor's own fast speed (about two turns per second; the speed of earlier moves does not apply), and gets there in about half a second.
        The call returns one second after it started, because the motor ignores a move that arrives sooner. Commands of this motor sent from
        other tasks meanwhile (``turn``, ``go_to``, ``start``, ``stop``, ``set_zero``) wait and go out in order when ``go_home`` returns; the
        other motors are not held.
        ``was_completed`` and ``is_expired`` mean the same as on ``turn``: a ``stop`` or another move while the shaft is on its way expires the
        token, but the shaft goes on home anyway: the motor does not obey a ``stop`` during the drive.
        Afterwards ``encoder_tenths()`` counts from the home.

        The zero mark stays exact when ``go_home`` has run before, and some degrees off the first time (the motor shows its distance from home
        short: about 9 degrees short from 120 degrees away, up to about 22 degrees when the shaft starts more than 155 degrees from home).
        The shaft itself stops within a few degrees of the home pose (by eye, up to about 4 degrees from the thin marks on the motor body
        and the red disk that show the home); the count then reads 0 there. Call ``set_zero()`` after the
        first ``go_home()`` when an exact zero matters. Start ``go_home`` with the shaft standing still: a shaft that is turning moves the zero
        mark by the distance it covers in the few milliseconds before the zero command goes out.
        """
        # Opcode 0x1D; what it does: ``_fill``. A stop during the drive home does not halt the shaft (``code_stage4d.py`` M9, M13); the token
        # expires anyway: the stop takes the motor. A move of the same motor sent during the drive home is lost, and a start parks the shaft just
        # past home until a stop (M15). A move 0 to 200 ms after the count reaches 0 is lost as well; from 400 ms on it acts (M20). So every
        # command of this motor waits in the controller object until ``_HOME_HOLD_MS`` after the zero command (``_MotorController.command``).
        token = self._acquire()
        controller = self._controller
        await controller.wait_released(self._index)  # another ``go_home`` of this motor may still hold it
        if token.is_expired:
            return token
        before = await self.encoder_tenths()  # the count just before the zero command
        if token.is_expired:  # another task took the motor while this one read
            return token
        _fill(self._buf, self._index, 0, 0x1D, 0, 0xF5, 0)
        self._may_move = True
        self._send(self._buf)
        started = _ticks_ms()
        controller.hold_commands_for(self._index)  # no await since the frame went out: no command of another task can have slipped in
        try:
            jump = await self._read_jump()
            if not self._closed:
                self._keep_student_zero(before, jump)
            await self._wait_home(token)
            left = _HOME_HOLD_MS - ((_ticks_ms() - started) & _TICKS_MASK)
            if left > 0:
                await asyncio.sleep_ms(left)
        finally:
            controller.release_commands(self._index)
        self._arrived(token)
        return token

    async def _read_jump(self) -> int:
        """The count the motor shows right after the zero command: about the shaft's signed distance from home, in tenths of a degree.

        The count jumps at once to that distance, a few degrees short and capped near +1570 and -1624. It stays there while the shaft rests, about
        40 ms, and then runs down to 0 as the shaft drives home. On the minus side near half a turn the first reads can show about -1020 before
        the cap. So this reads again and again and keeps the read of the largest size, until a read is clearly smaller (the count runs down)
        or about 80 ms are over (``Notes/hardware/EF05071_smart-brick-motor.md``, C17).
        """
        started = _ticks_ms()
        largest = 0
        while not self._closed:
            count = await self.encoder_tenths()
            if abs(count) > abs(largest):
                largest = count
            elif abs(largest) - abs(count) > _JUMP_MOVING:
                break
            if ((_ticks_ms() - started) & _TICKS_MASK) >= _JUMP_WINDOW_MS:
                break
        return largest

    def _keep_student_zero(self, before: int, jump: int) -> None:
        """After the zero command, move ``_zero_offset`` so that the student's zero mark stays at the same pose of the shaft.

        ``before`` is the count just before the command, ``jump`` the count right after it (``_read_jump``). Both are in tenths. The shaft's
        signed distance from home at the command is d; the motor's count was ``before`` and is d now, so a pose that had the count x before has
        the count x - before + d now, and the student's zero (the count ``_zero_offset`` before) is ``_zero_offset + d - before`` now.
        """
        distance = jump  # short: about 9 degrees at 120 degrees from home, up to about 22 degrees beyond 155 degrees (C28, C17)
        if self._homed:
            # The count already counts from home: d is the count before the command, wrapped to the side of the jump. That is exact, and it leaves
            # ``_zero_offset`` as it is, because ``before - d`` is a whole number of turns.
            wrapped = before % _FULL_TURN
            on_jump_side = wrapped - _FULL_TURN if jump < 0 and wrapped else wrapped
            if abs(on_jump_side - jump) <= _SAME_FRAME_TOLERANCE:
                distance = on_jump_side
        self._zero_offset = (self._zero_offset + distance - before) % _FULL_TURN
        self._homed = True

    def home_position(self) -> int | None:
        """Where the motor's home is in your angles, a whole number of degrees from 0° to 359°; ``None`` before the first ``go_home()``.

        Before ``go_home()`` the motor counts from the pose the shaft had when the motor was powered on, and no read tells where its home is.
        ``set_zero()`` moves your zero mark, so it changes this number too. Sends nothing and does not wait.
        If the Nezha is switched off and on while the program runs, the motor counts from its power-on pose again and this number is no longer
        right until the next ``go_home()``; the library cannot tell (a count of 0 is a normal reading).
        """
        if not self._homed:
            return None
        return _normalized_degrees_from_tenths(-self._zero_offset)
