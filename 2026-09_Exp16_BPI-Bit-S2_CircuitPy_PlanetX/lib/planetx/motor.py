"""PlanetX Smart Motor on a Nezha Pro motor connector (M1-M4).

The motor turns on its own after you send a command. ``turn``, ``go_to`` and ``go_home`` wait until that motion finishes,
and other tasks keep running during the wait. ``stop`` holds the motor shaft immediately where it is.

Convention of ``CLOCKWISE`` direction:
Look at the PlanetX smart motor's red disk, with the white motor body behind the red disk and the shaft pointing towards you.
The shaft has two ends. One end sits in the motor. The other end is where the motor's power goes to the driven equipment, for example a gear
or a wheel. In engineering that end is called the "shaft end" or "drive end". You are at the shaft end, looking along the shaft towards the motor.
```
    motor's home
      position                       ↺ COUNTERCLOCKWISE rotation
       ┆                                        angle decreases
   ╭───────╮                                                   ↖ //
   │ ◜ ● ◝ │                                                    // ↘ ↻ CLOCKWISE rotation: angle increases
   │ ● + ●⋯│⋯ student-defined zero point                      ⋯⨂⋯⋯⋯⋯⋯⋯⋯⋯
   │ ◟ ● ◞ │  (can be changed with `set_zero()`)
   │       │
   │       │
   ╰───────╯
```
``CLOCKWISE`` and ``COUNTERCLOCKWISE`` are the directions when looking at the motor's red disk, with the white motor body behind the red disk.
Right-hand rule: point your right thumb along your line of sight, from the shaft end into the motor. You will notice that fingers curl ``CLOCKWISE``.
This right-hand rule is the common way to say which direction of a rotation is "positive". With the thumb along our line of sight, positive is
``CLOCKWISE``: ``angle()`` grows while the shaft turns ``CLOCKWISE``.
```
    import asyncio

    from planetx import CLOCKWISE, Nezha2, PlanetXSmartMotor

    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.start(10, CLOCKWISE)  # set motor in motion at 10% of the motor's top speed; returns as soon as the command goes out and the shaft keeps turning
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

try:  # CircuitPython / MicroPython have ``sys.print_exception``; CPython does not.
    from sys import print_exception as _print_exception
except ImportError:
    from traceback import print_exception as _print_exception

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
        """Host fallback for ``supervisor.ticks_ms()``: monotonic ms modulo 2**29 (``_TICKS_MASK``)."""
        return (time.monotonic_ns() // 1000000) & _TICKS_MASK


# Student facing parameters: ``CLOCKWISE`` (+1) and ``COUNTERCLOCKWISE`` (-1) are shared with the LED strip (``planetx.direction``).
# Caution: The motor firmware encodes the direction with 1 and 2, so with a different convention.
# ``_encode_direction_to_byte`` and ``_encode_path_to_byte`` translate. ``SHORTEST`` (0) is only for ``go_to`` / ``go_zero``.
SHORTEST = const(0)

DEGREES = const(2)
TURNS = const(1)
SECONDS = const(3)

# ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────── #
# The motor internally tracks the cumulative signed tenths of a degree turned from its own zero point; below we refer to this value as the motor's
# angle count (or simply "count"). # Consequently, internally we work in UNITS of TENTHS of a DEGREE (0.1°).
#
# Attention: Motor's own zero point may change as a side effect of sending the motor to its home position (opcode 0x1D, also used by ``go_home()``):
#  - Motor reference frame (the motor's count, 0 at the motor's zero point): after a Nezha power-on, count 0 is the pose the shaft had when
#    the Nezha was switched on (a restart of only the MCU board keeps the count as long as the motor and Nezha stay powered on). Sending the
#    go-home command (opcode 0x1D, sent by ``go_home()``) changes the motor's zero point to the motor's home position. Thus count 0 has only
#    two possible positions, i.e. the Nezha power-on pose until the first go-home command, then the motor's home until the next Nezha power cycle
#    (no other known command resets the count).
#  - Home position: a marked pose fixed inside each motor (thin lines on the body and red disk line up there) that survives Nezha power
#    cycles; the target of the go-home command (``0x1D``).
#
# Maintainer note on the motor's angle count (board runs of ``code_stage4d.py``; ``Notes/hardware/EF05071_smart-brick-motor.md``, C15–C17, C28):
#  - Range and sign: the count is not reduced modulo 360° (not restricted to [0, 3600) tenths); it records the _cumulative_ signed rotation
#    (e.g. a motor that rotated about 52.5 turns clockwise from its zero position reports 189018 tenths). It grows CLOCKWISE and falls
#    COUNTERCLOCKWISE, as a signed 32-bit integer (about 596000 turns).
#  - Effect of the go-home command (``0x1D``): drops whole turns and makes the count jump at once to about the signed distance from home;
#    the shaft rests about 40 ms, then drives home the short way while the count runs to 0. The jump is not exact (about 9° short already at
#    120° from home, capped near +157° and -162°). The split between the motor driving home clockwise or counterclockwise lies a few degrees
#    below +180° (per motor, not sharp), so in that ~4° band up to +180° the shaft drives home clockwise the long way (up to about 184°).
#    (For evidence see board runs 8–9, ``code_stage4d.py`` M17–M19.)
#  - Keeping the student's zero across ``go_home()`` (``_keep_student_zero``): needs the shaft's signed distance d from home when the go-home
#    command is issued: new count = old count + d - C (with C the count just before the go-home command), so ``_zero_offset`` moves by d - C.
#    Implication: on the first ``go_home()`` after a Nezha power-on, the motor was counting from the unknown power-on pose, so d can only be
#    estimated imprecisely and the student's zero mark can shift by up to about 22°; on every later ``go_home()``, the motor already counts
#    from home, so the student's zero mark stays exact (see ``_keep_student_zero`` for details).
#  - Note that the motor and this file wrap differently. The motor normalizes into roughly -180° to +180°, and only in the go-home command.
#    This file wraps with Python's modulo operator ``%``, which maps every count (a negative one as well) into 0 to 3599 tenths, that is 0 to
#    359.9 degrees. Code that needs the motor's own value (``go_home``, ``motor_count_tenths``) uses the signed count unwrapped.
#
# IMPORTANT: we independent reference frames for the motor and the student:
#  - Motor reference frame: the motor's own angle count (described above; 0 at the Nezha power-on pose until the first ``go_home()``, then at home).
#  - Student reference frame: the student has their own zero point. Its location in the motor's reference frame is ``_zero_offset``. This is a
#    reference frame the student can explicitly reset (with ``set_zero()``).
#
# Both reference frames count the angle in the same direction. Seen from the shaft end (the motor sits behind the shaft, furthest away
# from the viewer), the angle grows CLOCKWISE. This is the direction that the firmware, MakeCode and this library consistently call CLOCKWISE.
#
#   motor's home
#     position                       ↺ COUNTERCLOCKWISE rotation
#        ┆                                        angle decreases
#    ╭───────╮                                                   ↖ //
#    │ ◜ ● ◝ │                                                    // ↘ ↻ CLOCKWISE rotation: angle increases
#    │ ● + ●⋯│⋯ student zero point `_zero_offset`               ⋯⨂⋯⋯⋯⋯⋯⋯⋯⋯
#    │ ◟ ● ◞ │
#    │       │
#    │       │
#    ╰───────╯
#
# The student zero point is wherever ``set_zero()`` put it. In the diagram, ``_zero_offset`` is 90° (900 tenths): the student angle 0° lies at
# the motor angle 90°, and a shaft at the motor angle 135° reads 45° for the student. Seen from behind the motor, every direction in the diagram flips.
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

_FULL_TURN = const(3600)
"""tenths of a degree in one full turn. All angles inside the class are counted in tenths of a degree."""
_HALF_TURN = const(1800)
"""Tenths of a degree in half a turn. All angles inside the class are counted in tenths of a degree."""

_MIN_SPEED = const(8)
"""The lowest speed, in percent of top speed, that ``start``, ``turn`` and ``go_to`` accept (one value for all of them). Below it ``start``
often does not turn the shaft at all. On the Nezha with firmware V 1.0.2 it did not move within 2 s in 36 of 100 starts at 5 percent and in
3 of 100 at 6 percent, mostly counterclockwise and mostly one of the two motors (``Notes/hardware/EF05071_smart-brick-motor.md``, C27). In
comparison, 0 of 100 starts failed at 7 percent and 0 of 100 at 8 percent; firmware V 1.0.3 failed only below 5 percent (C29). A relative move
turned at 1 percent too, but in small jumps (C26 there)."""

_MAX_AMOUNT = const(65535)
"""the frame holds the amount of a relative move in two bytes (``[5]`` high, ``[7]`` low), so 0xFFFF is the largest"""

_ARRIVED_TOLERANCE = const(30)
"""A move counts as arrived within this many tenths of a degree (3°) of its target: the motor's stated accuracy is about 3°, and a relative
move ended within 0.6° of its target on the board (``Notes/hardware/EF05071_smart-brick-motor.md``, C23). A move of 2 to 5 degrees counts as
arrived once the shaft has covered half of it. A move of 2 and 3 degrees turned the shaft in 192 of 192 trials and covered half of its amount
within 54ms (``Notes/hardware/EF05071_smart-brick-motor.md``, C30). A move of 1 degree or less is not awaited (see ``_SENT_ONLY``)."""

_SENT_ONLY = const(10)
"""A move of this many tenths of a degree (1°) or less is sent and not awaited: on the board it did not turn the shaft in 9 of 96 trials (V 1.0.2 and
V 1.0.3, runs 26 and 28 of ``Notes/hardware/EF05071_speed-and-arrival-log.md``), and a wait for half of it would then end in ``MotorError``. A longer
move is awaited (see ``_ARRIVED_TOLERANCE``)."""

_POLL_MS = const(29)
"""How long, in whole milliseconds, a waiting command sleeps between two checks:
  • ``turn`` and ``go_to``: between two reads of the angle while the end is far (nearer to it, see ``_NEAR_MS``);
  • ``go_home``: between two reads of the angle while it waits for the arrival;
  • ``turn`` with parameter ``unit=SECONDS``: between two checks whether another command took the motor (it reads nothing).
29 is prime, different from the poll constants of other periodic tasks (button poll 17 ms, strip and display waits 47 ms). The real period is 29ms plus
one read (about 7 ms, longer when another motor's read goes first), so it jitters, which also keeps it out of step with fixed-period tasks."""
_NEAR_MS = const(50)
"""``turn`` and ``go_to`` poll every ``_POLL_MS`` while the move is far from the end, and back to back (each read takes about 7 ms) once the
estimated time to the end is less than ``_NEAR_MS`` milliseconds."""

_TICKS_MASK = const(0x1FFFFFFF)
"""``supervisor.ticks_ms()`` counts milliseconds modulo 2**29. All tick arithmetic in this file is done modulo that period, so it survives the wrap."""

_COOLDOWN_TICKS = const(6)
"""The cool-down of the read requests. At the end of every command the controller object sets a cool-down that applies only to read requests: a read
request that would go out within it waits until it has passed; a read that comes after the cool-down has passed does not wait at all (simplified:
a command sent while a read waits, or between a read's request and its fetch, makes that read wait or start again; see ``_MotorController.read``).
The cool-down lasts ``_COOLDOWN_TICKS`` ticks of ``supervisor.ticks_ms()``, which advances in irregular steps of 0.79 to 1.95 ms, so n ticks
last more than (n - 1) x 0.79 ms: 6 ticks, more than 3.9 ms.
The binding cases, all in ``Notes/hardware/EF05071_smart-brick-motor.md``:
- a command for a turning motor that went out while a read request of that motor waited for its fetch: the next request needs more than 2.6ms
  (2.62ms killed the reads once, 3.05 to 3.17ms passed 114 of 114, 3.5ms and more every trial; see C13 in `Notes/hardware/EF05071_smart-brick-motor.md`);
- a plain command for a turning motor, such as a stop, then a read: a cool-down of more than 1.5ms (3 ticks) let the reads die in 2 of 2 runs
  of ``code_stage4c.py``, 6 ticks passed (C24);
- a command for a motor at rest, then a read: about 0.5ms is enough (250 us killed the reads, 500 us passed 25 rounds; C4).
The go-home command ``0x1D`` does not need a longer read cool-down(C15). The absolute move ``0x5D`` would need abroader rule (blocking commands too,
not just reads; see its entry in the frame list below), but this library does not send opcode ``0x5D``."""
_MAX_COOLDOWN_TICKS = const(8)
"""A cooldown expiry further ahead than this many ticks has passed: the subtraction wrapped. An old cooldown expiry can look due again only after a
full period of the counter (about 6.2 days), and then costs one extra wait."""

_SETTLE_MS = const(4)
"""Between a read request and its fetch: the reply is ready after 2ms (3ms while the motor turns), and ``sleep_ms(4)`` lasts at least 3.7ms."""
_INTERFERENCES = const(5)
"""a read gives up when other code has disturbed it more than this many times"""

_STILL_TENTHS = const(2)
"""The shaft counts as still when every read since the start of a quiet stretch has stayed within ``_STILL_TENTHS`` of that stretch's first read
for at least ``_STILL_MS`` (reads back to back, about every 8 ms; a read further away starts a new stretch). One pair of equal reads is not
enough: the count moves in steps of 2 to 3 and 5 to 6 tenths with noise of 2 to 3 tenths (``Notes/hardware/EF05071_smart-brick-motor.md``,
C23 and C25). Why 20ms suffices: a shaft driven at 7 percent stayed within 2 tenths for at most 9 ms, at 11 percent never, and nothing drives
a shaft below ``_MIN_SPEED`` (8 percent); at 1 and 2 percent, which the library refuses, it stayed so for up to 24ms (C25 there). What 20 ms
can miss is the tail of a coast: in 1 of 20 stops the count stayed flat for more than 20ms before a last step of 0.6 degrees, harmless for
``turn`` and ``go_to`` (``_ARRIVED_TOLERANCE`` is 3 degrees) and small for ``set_zero``; 50ms would catch it, at about 30ms more per wait after
a stop (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 6, item 10). The speed reply ``0x47`` is no better signal: it fell to
0 only 190 to 330ms after the count had stopped (C23 of the hardware note)."""
_STILL_MS = const(20)
"""How long, in milliseconds, the reads must stay within ``_STILL_TENTHS`` for the shaft to count as still."""
_SETTLE_LIMIT_MS = const(1000)
"""A ``turn`` or ``go_to`` that has to wait for the shaft to stand still before it starts (after an unfinished move) gives up after this long and
raises ``MotorError``. A stop coasts 7 to 11 degrees at 30% top speed and 23 to 41 degrees at 100% (``code_stage4d.py`` M16); the wait
for stillness after it took 91 to 195ms on the board, the 20ms quiet window included (``code_stage4c.py`` E10,
``Notes/hardware/EF05071_speed-and-arrival-log.md``, deployments 9 and 10), so only a shaft that is held, turned by hand or driven by a load
reaches this."""

_STARTED_TENTHS = const(10)
"""If the shaft has not moved by more than ``_STARTED_TENTHS`` within ``_START_LIMIT_MS`` after the move frame of a ``turn`` (in any unit) or ``go_to``,
the library stops the motor and raises ``MotorError``: no motor in the port, a held shaft, a speed too low to turn it, or dead reads, all of which would
otherwise make the wait hang. The slowest turning shaft on the board moved 1 degree in about 45ms (1 percent; at 1 percent one motor did not turn at all;
``Notes/hardware/EF05071_smart-brick-motor.md``, C25). A shaft that has started and later stands still is handled by ``_NEAR_STOP_TENTHS``
and ``_STALL_MS``."""
_START_LIMIT_MS = const(500)
"""How long, in milliseconds, after a move frame the shaft may stay within ``_STARTED_TENTHS`` of its start before the library stops the
motor and raises ``MotorError``."""

_NEAR_STOP_TENTHS = const(100)
"""Tenths of a degree (10°). A shaft that has started and then stands still (for ``_NEAR_STOP_MS``) at most ``_NEAR_STOP_TENTHS`` far from its target,
or at most half of the move's amount if that is less, ends the wait: the move counts as arrived. The largest miss of a move that the library started
from a count read while the shaft still moved was 5 degrees, on the short side (``Notes/motor-turn-after-arrival-hang.md``)."""
_NEAR_STOP_MS = const(40)
"""How long, in milliseconds, the reads must stay within ``_STILL_TENTHS`` for a shaft within ``_NEAR_STOP_TENTHS`` of its target to count as
standing still there. A shaft driven at 7 percent (just below the library's lowest permissible of 8% top speed) stood within ``_STILL_TENTHS``
for at most 9ms, one driven at 4 percent for at most 17ms (C25 of the hardware note), so 40ms is more than twice the longest pause of a driven
shaft. While the window runs the reads follow each other at once (about every 8ms), so the exit comes 40 to 50ms after the shaft stopped. The
window starts at the first read of the quiet stretch, so a late read can only delay the exit."""
_STALL_MS = const(500)
"""How long, in milliseconds, a shaft that has started may stand still (within ``_STILL_TENTHS``) farther than ``_NEAR_STOP_TENTHS`` from its
target before the library stops the motor and raises ``MotorError``: the shaft is held or blocked. The same span as ``_START_LIMIT_MS``,
so that a finger on the shaft for a moment does not end the turn."""
_ARRIVAL_SETTLE_MS = const(300)
"""A ``turn``, ``go_to`` or ``set_zero`` that starts less than this many milliseconds after a move arrived first waits until the shaft stands
still (no stop frame), then reads its start count. A fast short move counts as arrived (``_ARRIVED_TOLERANCE``) while the shaft still moves,
and a relative move ends at the true position when its frame arrives plus the amount, so a start read taken during that run-out can lie up to
9 degrees from where the controller starts; the move then ends outside the arrival window. A move that starts later reads its start at once.
300 is about twice the time the shaft needs to come to rest: after a fast short move the wait took 59 to 175 ms, the 20 ms of stillness
included (``Notes/hardware/EF05071_speed-and-arrival-log.md``, deployment 43)."""

_HOME_MIN_DURATION_MS = const(1000)
"""After ``go_home`` (``0x1D``), the motor drops moves during the drive home and shortly after arrival (estimated worst case ~0.9s after sending
``0x1D``; see ``Notes/hardware/EF05071_smart-brick-motor.md``, C17-C19). Therefore ``go_home`` holds back further commands for that same motor
(other motors and reads are unaffected) until the shaft reaches home and at least ``_HOME_MIN_DURATION_MS`` (1000ms, matching the vendor's 1s wait)
have elapsed since ``0x1D`` was sent."""
_HOME_TIMEOUT_MS = const(2000)
"""Maximum time ``go_home`` waits for the shaft to reach home after ``0x1D`` before raising ``MotorError`` (unless closed via ``deinit``). Unloaded
worst-case duration to reach home is ~0.5-0.6s, so 2000ms leaves generous headroom under mechanical load or low battery while catching a jammed shaft."""

_JUMP_WINDOW_MS = const(80)
"""After the go-home command the count jumps at once to about the shaft's distance from home and stays there while the shaft rests, about 40 ms
(``Notes/hardware/EF05071_smart-brick-motor.md``, C17). ``go_home`` reads it for at most this long, and stops as soon as a read is smaller than the
largest one by more than ``_JUMP_MOVING`` tenths of a degree: the count runs down to 0 from then on."""
_JUMP_MOVING = const(50)
"""Tenths of a degree: ``go_home`` stops reading the jump once a read is smaller than the largest one by more than this (see ``_JUMP_WINDOW_MS``)."""
_SAME_FRAME_TOLERANCE = const(300)
"""If ``go_home()`` has run earlier, the motor's internal zero position is equal to its home position. If the approximate difference between the
internal zero position and the home position exceeds ``_SAME_FRAME_TOLERANCE`` (30°, in tenths; the ``go_home`` jump under-reports by up to
~22°), we assume the Nezha was power-cycled in between and its internal zero position may now differ from home (see ``_keep_student_zero``)."""

_HOMING_POLL_MS = const(11)
"""poll interval while waiting for a motor to finish driving home (prime, avoids wake-up bunching with 10/20/50ms timers)"""

_EXPIRED_MASK = const(1)
"""Bit 0 of ``Token._state``: a later command has taken the motor (``Token`` has two bits, the same convention as ``leds.Token``; the other is ``_COMPLETED_MASK``)."""
_COMPLETED_MASK = const(2)
"""Bit 1 of ``Token._state``: the command completed on its own (the other bit is ``_EXPIRED_MASK``)."""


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

    ``was_completed`` stays true once a command has finished on its own: the shaft arrived, the seconds passed to ``turn`` elapsed, or
    ``set_zero`` updated the zero mark. A later command does not change it. ``start`` leaves ``was_completed`` false, because the shaft
    keeps turning until stopped or replaced.

    ``is_expired`` becomes true when a later ``stop``, ``start``, ``turn``, ``go_to``, ``go_zero``, ``go_home``, or ``set_zero`` takes the
    motor. That can still happen after the command has finished. Check both right after ``await``.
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
    - Most async commands (``turn``, ``go_to``, ``go_zero``, ``set_zero`` with ``stop_settle=True``) set COMPLETED on their own token
      by calling ``_complete_unless_expired``, and only while EXPIRED is still clear.
    - Completion criteria: the shaft arrives (``go_to``, ``go_zero``, ``go_home``), has turned the requested amount (``turn`` in ``DEGREES``
      or ``TURNS``), the requested seconds have elapsed (``turn`` in ``SECONDS``), or the zero mark has been updated (``set_zero``).
      Waiting for arrival in ``turn``, ``go_to``, and ``go_zero`` has no timeout deadline (ends only on arrival or takeover); ``go_home``
      times out with ``MotorError`` after ``_HOME_TIMEOUT_MS`` once ``0x1D`` is sent (unless closed via ``deinit``).
    - ``set_zero`` with ``stop_settle=False`` does not take ``PlanetXSmartMotor._token`` (another command may still own the motor, and
      later commands hold no reference to expire it), so it returns a standalone token with both COMPLETED and EXPIRED set.
    - ``go_home`` is special once its opcode ``0x1D`` has been sent over I2C: the hardware cannot be stopped mid-drive, so once the
      shaft reaches home it sets COMPLETED via ``_complete`` even if a later command already expired the token (preempting ``go_home``
      before ``0x1D`` still leaves COMPLETED clear). When ``go_home`` returns with both COMPLETED and EXPIRED already set, that means
      another command took ownership during the drive: either a ``stop``/``deinit`` (no frame is sent while the motor is homing, nothing
      waiting) or an async command queued via ``wait_not_homing`` that will run once ``go_home`` ends the homing.
    - ``start`` never reaches a completed state, because the shaft keeps turning until cancelled.
    - ``_acquire`` sets EXPIRED on the previous token, whether that command completed or not.
      ``stop`` (synchronous call) returns no token and only expires the previous token.
    """

    def __init__(self) -> None:
        self._state = 0

    @property
    def was_completed(self) -> bool:
        """True once this command finished on its own. Stays true if a later command takes the motor.
        Stays false when the command was cut off, and for ``start``, which turns until cancelled."""
        return (self._state & _COMPLETED_MASK) != 0

    @property
    def is_expired(self) -> bool:
        """True once a later command has taken the motor. A finished command can still become expired."""
        return (self._state & _EXPIRED_MASK) != 0

    def _expire(self) -> None:
        """Set the expired bit. A completed bit that is already set stays set."""
        self._state |= _EXPIRED_MASK

    def _complete(self) -> None:
        """Set the completed bit even if already expired (used by ``go_home``, whose physical drive cannot be cut off once sent)."""
        self._state |= _COMPLETED_MASK

    def _complete_unless_expired(self) -> None:
        """Set the completed bit only when this command was not already cut off."""
        if not (self._state & _EXPIRED_MASK):
            self._state |= _COMPLETED_MASK


def _fill(buf: bytearray, motor: int, arg_a: int, opcode: int, high: int, mode: int, low: int) -> bytearray:
    """Write one 8-byte Nezha V2 frame into ``buf`` and return a reference to ``buf``. Every command for the motor is represented by one of these
    frames, sent to the I2C address of the motor controller: ``0x10`` on the Nezha V2, which the board definition supplies through the ``MotorPort``
    (``motor_controller_address``). This function only builds frames for the I2C protocol of the Nezha V2 motor controller. The WRO page for
    the Nezha Pro breakout labels M1-M4 as UART to the smart motor (the link between the controller and the motor; the BPI-Bit still reaches
    the controller over I2C) and the blue jacks as I2C (https://wro-learn.org/en_us/wiki/nezha-pro-breakout-board-ef05070).

    Source of the bytes this file sends: MakeCode ``pxt-nezha2`` ``main.ts`` (https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts).
    The opcode list below is every opcode in current MakeCode ``main.ts``, plus ``0x5E`` from the older MakeCode file.

    ``[0]`` ``0xFF`` and ``[1]`` ``0xF9`` are the header on every frame.
    ``[2]`` is the motor port: 1 is M1, 2 is M2, 3 is M3, 4 is M4. 0 is used as dummy value for commands that apply controller-wide (such as ``0x77``).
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
      MakeCode code waits 4ms right after it, with the comment "otherwise there is a BUG". On the board, two absolute moves of one motor 1 ms
      apart put the controller into the zero-read state (every read returns 0 until the Nezha is switched off and on), and 2, 4 and 8ms apart
      did not; every frame kind passed at 2ms and more (``Notes/hardware/EF05071_smart-brick-motor.md``, C14; run S4-M8 of ``code_stage4d.py``).
      The 6 ticks of ``_COOLDOWN_TICKS`` (more than 3.9 ms) are long enough, if they hold back every frame and not only read requests.
    - ``0x60`` starts the shaft and leaves it turning. ``[3]`` is the direction (specified above).
      ``[5]`` is the speed 0 … 100 (percent of top speed), stored in one byte. Set ``[6] = 0xF5`` and ``[7] = 0``.
    - ``0x5F`` stops the motor at its current position. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
    - ``0x46`` retrieves the motor's current angle and does not command a move. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      The reply is a signed 32-bit little-endian integer (unwrapped cumulative count, in tenths of a degree).
    - ``0x47`` asks how fast the shaft is turning. Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``. The angular velocity is returned as 2 little-endian
      bytes, in units of degrees per second. ``angular_velocity`` returns that count. ``speed`` converts it to rotations per second with ``floor(raw / 3.6) * 0.01``,
      since 360 degrees per second is 1 rotation per second.
    - ``0x1D`` drives the shaft to the motor's home and sets the angle count to 0 there (``go_home``). Set ``[3] = [5] = [7] = 0`` and ``[6] = 0xF5``.
      Board runs: the home is a pose fixed inside the motor, the same marked pose on every motor (a thin line on the body and one on the red
      disk line up there), and it survives power cycles; it is not the power-on pose. The shaft takes the short way (from about +176 to +180
      degrees the long way, clockwise), at up to about 700 degrees per second whatever the target speed, and arrives in about 0.5 s, within about
      4 degrees of the marks. The count jumps at once to about the signed distance from home (the turns counted so far are dropped; short by
      about 9 degrees at 120 degrees from home, capped near +157 and -162 degrees) and runs down to 0. The motor ignores a stop during the drive, and
      a move of the same motor sent during it or up to 200ms after it arrives is lost.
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
    return buf


def _encode_path_to_byte(direction: SHORTEST | CLOCKWISE | COUNTERCLOCKWISE) -> int:
    """Byte ``[6]`` (the path) for absolute-move opcode 0x5D: 1 for ``SHORTEST``, 2 for ``CLOCKWISE``, 3 for ``COUNTERCLOCKWISE``.
    This function uses the convention from MakeCode. Caution, MicroPython ``Nezha_V2.py`` ``modePostion`` assigns different
    bytes to that same opcode: clockwise=1, counterclockwise=2, shortest=3. Its clockwise byte is MakeCode's shortest.
    The motor and the board are the same, so one mapping is likely a bug. The board agrees with MakeCode for 1, 2 and 3, with 3 turning
    ``COUNTERCLOCKWISE`` also where that is the long way (``code_stage4d.py`` M10 and M13).
    A relative move is opcode ``0x70``. Its direction bytes are 1 for ``CLOCKWISE`` and 2 for ``COUNTERCLOCKWISE``."""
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


def _ensure_valid_speed(speed: int) -> None:
    """Raise ``TypeError`` unless ``speed`` is an int, and ``ValueError`` unless it is in ``_MIN_SPEED``..100 (limits inclusive). The number is a percent
    of top speed: 100 is the fastest speed a command can request. Unlike a signed angular velocity, it carries no direction. A speed of 0 is rejected
    too: ``stop()`` stops the shaft. The check should run before ``_acquire``, so a rejected value does not expire the previous command."""
    if type(speed) is not int:  # ``type(speed) is int`` is exact, also rejecting ``bool`` which is a subclass of ``int``.
        raise TypeError(f"Motor speed must be an integer, got '{speed}'")
    if speed < 0 or speed > 100:
        raise ValueError(
            f"Motor speed must be {_MIN_SPEED}..100 (percent of top speed), but got '{speed}'. A negative number is not the other direction. "
            "Pass CLOCKWISE or COUNTERCLOCKWISE as the direction"
        )
    if speed < _MIN_SPEED:
        raise ValueError(
            f"Got motor speed '{speed}', but speed must be at least {_MIN_SPEED} (percent of top speed; if slower, the motor may not turn at all)"
            + (". To stop the shaft, call stop()" if speed == 0 else "")
        )


def _ensure_valid_amount(amount: int) -> None:
    """Raise ``TypeError`` if ``amount`` is not an int, or ``ValueError`` if it is outside 0..``_MAX_AMOUNT`` (65535), both inclusive. A larger number
    does not fit into the two bytes of a motor control frame. The type check is strict, i.e. also ``bool`` is rejected despite being a subclass of
    ``int``. The check should run before ``_acquire``, so a rejected value does not expire the previous command."""
    if type(amount) is not int:
        raise TypeError(f"amount must be an integer, got '{amount}'")
    if amount < 0 or amount > _MAX_AMOUNT:
        raise ValueError(f"amount must be in the range 0 to {_MAX_AMOUNT}, got '{amount}'")


def _firmware_tenths_from(buf: bytes | bytearray) -> int:
    """Computes signed angle count in tenths of a degree from a 4-byte little-endian raw reading returned by the motor controller.
    This is the motor's cumulative angle count, not wrapped into one turn, so it keeps the full resolution and the number of whole turns away
    from the zero pose (+3600 is one full turn). ``_normalized_degrees_from_tenths`` normalizes it into whole degrees 0..359."""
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
    A negative count, and a count of more than one turn, wrap into 0..359.9 before rounding to the nearest degree."""
    # Python's ``%`` has the sign of the divisor, so 0 <= tenths < 3600 also for a negative count: no extra branch needed
    tenths = tenths % _FULL_TURN
    # Maintainer: ``(tenths + 5) // 10`` rounds to the nearest whole degree. The floor division by 10 cuts off the last digit, so adding 5 first carries a last digit
    # of 5 to 9 into the next degree (a half degree rounds up). The largest inputs, 3595 to 3599, give 360, which is the  same pose as 0, so the next ``if`` returns 0.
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
    # Maintainer: the floor keeps the result at a whole number of hundredths (0.08, 0.27), as in MakeCode (``Notes/MakeCode/number-to-text.md``), so a
    # student who prints it sees a short number. ``raw / 360`` is exact but prints long, for example 0.2777778 for ``raw`` 100. A hundredths value is no
    # exact binary float either: the division by 100 gives the float nearest to it, which prints as the plain hundredths on the board for every ``raw``,
    # while a multiplication by 0.01 does not (``Notes/hardware/EF05071_smart-brick-motor.md``, C31). ``angular_velocity()`` returns the raw degrees per
    # second for finer steps.
    if raw < 0:  # Not expected: the reply is unsigned. A speed in laps per second is never negative here, so a bad value reads as "standing still".
        return 0.0
    return (raw * 10 // 36) / 100


def _cooldown_remaining(expiry: int) -> int:
    """Remaining cool-down ticks  (value in ``1.._MAX_COOLDOWN_TICKS``) until ``expiry``, or ``0`` if ``expiry`` has passed.
    Only valid for short cool-down deadlines at most ``_MAX_COOLDOWN_TICKS`` ticks ahead; larger differences are treated as wrapped past (``0``)."""
    # Maintainer: ``_ticks_ms()`` counts modulo 2**29 (~6.2 days); ``_TICKS_MASK = 0x1FFFFFFF = 2**29 - 1`` (29 one-bits), so ``& _TICKS_MASK``
    # computes exact modulo 2**29 (also for negative differences), mapping ``left`` into [0, 536_870_911].
    left = (expiry - _ticks_ms()) & _TICKS_MASK
    if 0 < left <= _MAX_COOLDOWN_TICKS:  # 1..8 → real cool-down still active
        return left
    # ``left > _MAX_COOLDOWN_TICKS`` means ``expiry`` is in the past and unsigned subtraction wrapped (~536M), so return 0
    return 0


class _MotorController:
    """Sole bridge to one Nezha V2 hardware motor controller (one I2C address, shared by motors M1..M4).

    Every I2C transaction with the hardware controller is either
     • a motion command (an I2C frame sent to the hardware controller without any expected reply, via ``motion_async()`` from async code or
       ``motion_now()`` from sync code: start ``0x60``, relative move ``0x70``, stop ``0x5F``, go home ``0x1D``, set target speed ``0x77``)
     • or a read (a request frame followed by fetching a reply, via ``read()``: angle ``0x46``, speed ``0x47``).

    The Nezha V2's onboard motor controller has three hardware limitations:

    1. Single shared reply buffer: the hardware controller has one reply buffer for all four motors. Any I2C frame sent
       to the hardware motor controller between a read request and fetching its reply can overwrite or zero that reply.
    2. Zero-read bug (command-to-read cool-down): if a read request follows a motion command too soon (within ~0.5ms
       at rest, up to ~2.6ms while moving), every later angle and speed read returns 0 until the Nezha V2 is
       power-cycled (``Notes/hardware/EF05071_smart-brick-motor.md``, "Board findings: the zero-read bug").
    3. Homing quiet window: after ``go_home`` (``0x1D``), the motor firmware ignores or lightly mishandles motion commands
       for that motor while driving home and shortly after arrival (estimated worst case ~0.9s after sending ``0x1D``; see
       ``Notes/hardware/EF05071_smart-brick-motor.md``, C17-C19). Reads and other motors are unaffected.

    ``_MotorController`` is the only code path that talks to the hardware controller. It guards against those three limitations with three
    corresponding defenses:

    1. Reply-buffer protection (``_io_lock`` and ``_frames``, controller-wide, ~4ms per read): protects the single shared reply buffer across M1..M4:
       - Async synchronization (``_io_lock``): every ``read`` call and every ``motion_async`` call holds ``_io_lock`` while it writes, so only one async
         I2C transaction accesses the hardware controller at a time. For example, an async motion command waits for an in-flight read instead of
         wiping its reply. In essence, ``motion_async`` sends one or more motion command frames to the hardware controller as one atomic transaction: no
         other frame and no read request goes out in between. It takes the caller's token and sends nothing when the token expired while it waited.
       - Sync bypass and frame counter (``_frames``): synchronous commands (``start``, ``stop``, ``deinit``) cannot ``await`` release of
         ``_io_lock`` (``stop`` should go out immediately, and ``start`` is a plain call). Every frame written to the hardware (motion command or
         read request) increments ``_frames``. ``read`` records ``_frames`` before sending its request and re-checks it right before fetching
         the reply (after ``settle_ms``): if a sync command went out in between, the reply may be wiped, so ``read`` retries (up to
         ``_INTERFERENCES`` times, then raises ``MotorError``; this should only happen if the controller is bombarded with rapid ``start()`` or
         ``stop()`` calls every few milliseconds).

    2. Cool-down (≳ 3.9ms controller-wide after any motion command, implemented through ``_cooldown_expiry``): prevents the zero-read bug. Every
       sent motion command sets ``_cooldown_expiry`` to current time plus ``_COOLDOWN_TICKS`` (≳ 3.9ms into the future), and every read waits until
       ``_cooldown_expiry`` has passed before sending its request. ``read`` holds ``_io_lock`` during this wait, so incoming async motion commands
       queue behind it; sync ``start``/``stop``/``deinit`` preempts immediately and extends ``_cooldown_expiry`` (capped at ``_INTERFERENCES`` interruptions
       before raising ``MotorError``). The cool-down by itself prevents the zero-read bug (Caution: this only works for commands other than opcode
       ``0x5D``, which this library never sends; see ``Notes/hardware/EF05071_smart-brick-motor.md`` C14).

    3. Per-motor homing state (~1s per motor, implemented via ``_homing``): ``motion_async`` sets bit m in ``_homing`` (``begin_homing``) when it
       sends ``0x1D`` for motor m ∈ [1,..,4]. ``go_home`` flips it back to 0 with ``end_homing(m)``: once the motor arrived and
       ``_HOME_MIN_DURATION_MS`` elapsed, or at once when ``go_home`` ends abnormally (``MotorError`` after ``_HOME_TIMEOUT_MS`` without arrival,
       any other exception, or a cancellation). Reads for all motors and motion commands for the other three motors run freely meanwhile. In
       essence, while bit m is set, any frame for motor m raises ``RuntimeError`` (in ``_write_frame``): the Nezha V2's hardware always runs a
       ``go_home`` to completion and ignores or mishandles motion commands for that motor meanwhile. What a caller does about it is its own policy.
       The higher-level logic can use ``wait_not_homing`` to wait for the homing to end or the pending operation's token to expire.

    REQUIREMENT on CALLER: an async motion command must await ``wait_not_homing`` (defense 3) before it calls ``motion_async`` (defense 1).
    ``motion_async`` raises ``RuntimeError`` for a frame of a homing motor (bug in caller), unless the token expired: then it returns ``False``,
    sending nothing. Internal rule: ``read`` and ``motion_async`` never await ``wait_not_homing`` while holding ``_io_lock``, because holding it
    across a ~1s homing wait would deadlock ``go_home`` (which needs ``_io_lock`` for its arrival reads) and stall the other three motors.

    The only public ways to reach the hardware controller (``_write_frame`` is private and only these three call it):
    - ``read`` (async; angle ``0x46``, speed ``0x47``, version ``0x88``): defenses 1 and 2 (acquire ``_io_lock``, wait until ``_cooldown_expiry`` has passed,
      and retry on ``_frames`` mismatch). Ignores ``_homing``, because the homing limitation 2. concerns motion commands, not reads (``go_home`` itself needs
      reads to detect arrival).
    - ``motion_async`` (async; stop ``0x5F``, relative move ``0x70``, target speed ``0x77``, go home ``0x1D``): defense 3 (the call raises
      ``RuntimeError`` if the motor is currently homing, which the caller prevents by calling ``wait_not_homing`` first), then defense 1
      (``motion_async`` takes ``_io_lock``). Ignores ``_cooldown_expiry`` (motion commands do not trigger the zero-read bug).
    - ``motion_now`` (sync; stop ``0x5F``, start ``0x60``): never waits and bypasses ``_io_lock`` on purpose, because ``stop`` must go out at once
      and ``start`` is a plain call. Reads compensate: ``_write_frame`` increments ``_frames``, so any in-flight read retries. If the motor's bit
      in ``_homing`` is set (i.e. the motor is currently driving home), ``_write_frame`` raises ``RuntimeError``, so callers check ``is_homing`` first.
      Otherwise ``_write_frame`` writes the frame and restarts ``_cooldown_expiry``. Stop ``0x5F`` is the one opcode with two entry points:
      ``motion_async`` for the stop before a settle (it waits behind a read), ``motion_now`` for ``stop()`` (it must not wait)."""

    # Reasoning on why the cool-down is for the whole controller and not per motor (2026-12-19): The only gain of one cooldown per motor is a read of one
    # motor that comes within about 4ms after a stop, start or relative move of another motor: it could go at once instead of waiting up to about 4 ms. Nothing
    # else improves. Two reads of different motors still take turns, because the controller has one reply buffer. The 4ms wait for the reply stays shared,
    # because a frame for any motor during that wait can wipe the reply. ``turn`` sends the target speed with its move, a frame for the whole controller. If
    # a program ever needs a cool-down per motor, it requires one expiry per motor in addition to ``_cooldown_expiry``, which controller-wide frames such as
    # ``0x77`` would still restart: a motor's frames restart that motor's expiry in ``_write_frame``, and a read waits for its motor's cooldowns and for the
    # global ``_cooldown_expiry`` (``Notes/motor-review-todo.md``, "Deferred: a pause per motor").

    def __init__(self, bus: I2CBus, address: int) -> None:
        self._device = I2CDevice(address, port=bus)  # opens the bus; a failure raises before anything is shared
        passed = (_ticks_ms() - 1) & _TICKS_MASK  # an expiry one tick in the past: no cool-down is running
        # The tick count (``supervisor.ticks_ms()``, mod 2**29, wrap-safe via ``_cooldown_remaining``) at which the read cool-down ends.
        self._cooldown_expiry = passed
        self._frames = 0  # count of I2C frames written (motion commands + read requests); detects sync interference during read()
        self._io_lock = asyncio.Lock()  # serializes async reads and async motion commands over the single reply buffer
        self.retries = 0  # how many reads have been discarded and made again so far, for tests and benches
        # How many angle reads had an all-zero first reply and a nonzero second one: a stray zero that the zero retry caught. Kept to decide
        # whether the retry is still needed (``Notes/motor-review-todo.md``, "Deferred: drop the zero-angle retry once the library is mature").
        self.stray_zeros = 0
        # The target speed (``0x77``) the controller holds, as sent (percent times 9), or ``None`` while it is not known: at the start of the
        # program and after a failed write. No other frame this file sends changes the setting: after a target speed of 30 percent, a start,
        # a stop, the go-home command, an absolute move and angle, speed and version reads each left it at 30 percent (``code_stage4g.py`` P6,
        # ``Notes/hardware/EF05071_speed-and-arrival-log.md``, deployment 7). ``motion_async`` skips a speed frame that would send the same value.
        self.target_speed = None
        self._homing = 0  # bitmask (bit 1 << motor, for motors 1..4) of motors currently driving home

    def _restart_cooldown(self) -> None:
        """Restart the cool-down of the read requests after a command: it ends ``_COOLDOWN_TICKS`` from now, also when one was running."""
        self._cooldown_expiry = (_ticks_ms() + _COOLDOWN_TICKS) & _TICKS_MASK

    def _write_frame(self, frame: bytearray) -> None:
        """Write a frame that expects no reply. This method itself never awaits. On the happy path, the call also
         - increments ``_frames``, which tells a read in flight that a frame went out that may have wiped its reply;
         - restarts the read cool-down (``_cooldown_expiry``) to ``_COOLDOWN_TICKS`` ticks ahead (> 3.9ms) and, for a ``0x77`` frame, records the
           target speed.

        A ``frame`` for a motor marked in ``_homing`` raises ``RuntimeError`` and sends nothing. This is because the motor's firmware ignores
        ``stop`` and drops or misbehaves on other commands while homing, so no caller may send one (see REQUIREMENT on CALLER in the class docstring).
        Byte ``frame[2]`` holds the motor number in 1..4. Dummy value 0 is for controller-wide commands, and never references a motor."""
        if self._homing & (1 << frame[2]):
            raise RuntimeError(f"motor M{frame[2]} is driving home: no frame may be sent to it")
        self._frames += 1
        try:
            self._device.write(frame)
        except OSError:
            # The cool-down also restarts after a failed write: a frame that partly went out may still have reached the controller. For the same
            # reason the target speed is no longer known.
            self._restart_cooldown()
            self.target_speed = None
            raise
        self._restart_cooldown()
        if frame[4] == 0x77:
            self.target_speed = (frame[5] << 8) | frame[7]  # memorize latest set target speed for motor

    def motion_now(self, frame: bytearray) -> None:
        """Send the motion command ``frame`` at once, without waiting for ``_io_lock``. IMPORTANT: this method is only for ``stop`` ``0x5F`` and
        ``start`` ``0x60`` commands; every other motion command goes through ``motion_async``, which takes the lock.

        The lock is bypassed on purpose: ``stop`` must go out immediately and ``start`` is a plain call (not ``async``). A read in flight can lose
        its reply to this frame: ``_write_frame`` increments ``_frames``, the read notices and retries. A frame for a motor that is driving home raises
        ``RuntimeError`` (``_write_frame``): the caller must check ``is_homing`` first. Returns when the frame has been written; the write blocks."""
        self._write_frame(frame)

    def begin_homing(self, motor: int) -> None:
        """Mark ``motor`` (1 to 4) as driving home, until ``end_homing``. Reads and other motors are not affected."""
        self._homing |= 1 << motor

    def end_homing(self, motor: int) -> None:
        """Mark ``motor`` as no longer driving home."""
        self._homing &= ~(1 << motor)  # inverted with all bits set to 1 except the bit with index `motor`

    def is_homing(self, motor: int) -> bool:
        """True from the moment ``go_home`` sends the home command until ``go_home`` ends: the drive home and a subsequent brief hold for the motor to
        finish its calibration (about 1s in total).
        ``go_home``, which the motor considers a recalibration step, cannot be interrupted or aborted. During the drive to its home position, the
        motor does not properly obey other motion commands. Although sending other motion operations during ``go_home`` expires ``go_home``'s token,
        the shaft goes on towards home and only stops there."""
        return bool(self._homing & (1 << motor))

    async def wait_not_homing(self, motor: int, token: Token | None = None) -> None:
        """Wait until ``motor`` is no longer driving home (or until ``token``, if given, expires).
        If the motor is not homing when called, this returns at once. Otherwise it polls every ``_HOMING_POLL_MS``.
        It returns without another ``await`` as soon as the motor is not homing, so no other coroutine can run in between
        and the caller can rely on the motor still not homing upon return (unless it returned because ``token`` expired)."""
        mask = 1 << motor
        if token is None:
            while self._homing & mask:
                await asyncio.sleep_ms(_HOMING_POLL_MS)
        else:
            while (self._homing & mask) and not token.is_expired:
                await asyncio.sleep_ms(_HOMING_POLL_MS)

    async def motion_async(self, token: Token, frame: bytearray, speed_limit_frame: bytearray | None = None) -> bool:
        """Send the motion command ``frame`` once no read is in flight: this waits for ``_io_lock`` and sends nothing if ``token`` expired
        meanwhile. IMPORTANT:
         - This method is only for frames of stop ``0x5F``, relative move ``0x70`` and go home ``0x1D``; ``start`` ``0x60``
           and ``stop()`` go through ``motion_now``.
         - ``frame`` and ``speed_limit_frame`` must be filled before this call and stay unchanged while ``token`` is unexpired, because
           this call may wait for ``_io_lock`` before it reads them. Once ``token`` expired, it reads neither.
         - Returns True when the frame went out, and False (nothing sent) when token expired while this call waited for _io_lock.

        The lock makes the frames one atomic transaction: no read request and no other task's frame goes out in between. ``speed_limit_frame``
        (opcode ``0x77`` setting target speed controller-wide) goes out first in the same lock hold, unless ``target_speed`` holds that
        value already: a relative move takes the target speed that is current when its frame arrives, so no other task's ``0x77`` may come between
        the two.

        A ``0x1D`` frame also marks its motor as homing (calling ``begin_homing``) in the same step, with no ``await`` between the frame and the mark.

        A ``frame`` for a motor marked in ``_homing`` raises ``RuntimeError`` and sends nothing, unless ``token`` expired (the ``token`` check comes first
        and returns ``False`` if expired). The error is raised because the motor's firmware ignores ``stop`` and drops or misbehaves on other
        commands while homing, so no caller may send one (see REQUIREMENT on CALLER in the class docstring). Byte ``frame[2]`` holds the motor number
        in 1..4. Dummy value 0 is for controller-wide commands, and never references a motor."""
        async with self._io_lock:  # awaits if busy
            if token.is_expired:
                return False
            if self._homing & (1 << frame[2]):  # the caller skipped ``wait_not_homing``: a library bug, not a student mistake
                raise RuntimeError(f"motion_async: motor M{frame[2]} is driving home; the caller must await wait_not_homing first")
            if speed_limit_frame is not None:
                new_speed = (speed_limit_frame[5] << 8) | speed_limit_frame[7]
                if self.target_speed != new_speed:
                    self._write_frame(speed_limit_frame)
            self._write_frame(frame)
            if frame[4] == 0x1D:
                self.begin_homing(frame[2])
            return True

    async def read(self, frame: bytearray, dest: bytearray, settle_ms: int, retry_zero: bool) -> None:
        """Send the read request ``frame``, wait ``settle_ms`` for the reply, and read it into ``dest``. Other tasks run during the waits.

        ``frame`` must not change while this runs: no other task may write to it. When ``retry_zero`` is true and the reply is all zero bytes,
        the read is made once more and the second reply is accepted (a stray zero angle; a real zero is read twice, which costs one more read).

        A read is a reply to exactly its own request, or it is discarded and made again. Raises ``MotorError`` when other code has disturbed
        it more than ``_INTERFERENCES`` times: another task that sends a command every few milliseconds would otherwise keep it waiting for ever.
        """
        # Reasoning for why ``dest`` is guaranteed to be the uncorrupted reply to this request (``Notes/motor-async-read-plan.md``, section 4):
        # 1) ``_io_lock`` guarantees at most one ``read()`` runs at a time.
        # 2) Every I2C write on ``self._device`` (both this read's request frame and any ``_write_frame()`` call) increments ``_frames``, and
        #    ``_write_frame()`` advances ``_cooldown_expiry``. Before writing the request, ``read()`` increments ``_frames`` and records the incremented
        #    value as ``mark``; checking ``self._frames != mark`` after ``sleep_ms(settle_ms)`` detects any intervening ``_write_frame()`` call (even if
        #    its caller bypassed ``_io_lock``) and retries after waiting out the cool-down (a frame sent during a pending read needs > 2.6ms before
        #    the next request to not trigger the zero-bug).
        # 3) No ``await`` sits between the ``_frames`` check and ``readinto(dest)``, so nothing can interleave before the reply is fetched.
        async with self._io_lock:
            interferences = 0
            zero_read = False
            while True:
                seen = self._cooldown_expiry
                while _cooldown_remaining(self._cooldown_expiry):
                    await asyncio.sleep_ms(0)
                    if self._cooldown_expiry != seen:  # a command moved the cool-down forward while this read waited
                        seen = self._cooldown_expiry
                        interferences += 1
                        self.retries += 1
                        if interferences > _INTERFERENCES:
                            raise MotorError("could not read the motor: other code keeps sending commands")
                self._frames += 1  # no await between the last check of the cool-down and the request
                mark = self._frames
                self._device.write(frame)
                await asyncio.sleep_ms(settle_ms)
                if self._frames != mark:  # a frame went out in the gap: the reply may be lost; the request stays behind unread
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
    ``motor_count_tenths()``, ``speed()`` and ``angular_velocity()``: the motor needs a few milliseconds to prepare its answer, and other tasks run
    meanwhile. The angle grows while the shaft turns ``CLOCKWISE``. That is the direction in which the red disk moves when you look at the
    motor with the white motor body behind the red disk and the shaft pointing towards you. You are then at the shaft end, where the gear or
    wheel sits (see ``planetx.motor`` for the picture).

    Your zero mark starts at the shaft's position when the Nezha is powered on. Calling ``set_zero()`` moves your zero mark to wherever the shaft
    is now (by default stopping any running move first). ``go_to`` turns to a target angle relative to your zero mark, while ``turn`` turns by a
    relative amount from wherever the shaft is now. Separately, ``go_home()`` drives the shaft to the motor's built-in home position, a fixed
    physical pose that survives power cycles; your zero mark stays at the same shaft pose, and ``home_position()`` reports where that home position
    sits in your reference frame.
    ```
        motor = PlanetXSmartMotor(port=Nezha2.M4)
        motor.start(10, CLOCKWISE)  # set motor in motion at 10% of the motor's top speed; returns as soon as the command goes out and the shaft keeps turning
        await asyncio.sleep(2)      # let it run for 2 seconds
        motor.stop()                # then stop it; without the wait the motor would stop right away and the shaft would barely move

        token = await motor.turn(340, CLOCKWISE) # 340 is how far to turn: 340 degrees, at full speed
        if token.was_completed and not token.is_expired:
            # this move finished, and the shaft is still where that move left it
    ```
    Commands like ``turn`` and ``go_to`` return a ``Token``:
    - ``Token.was_completed`` is true once the command finished on its own (always false for ``start``, which keeps turning until another command takes over).
    - ``Token.is_expired`` becomes true once another command takes over the motor (either cutting the original command short, or later after
      the original command finished).
    Check ``token.was_completed and not token.is_expired`` right after ``await`` to know the command finished and no later command has moved
    the motor since (see ``Token`` for details).
    """

    _at_rest_from: int | None
    """``_at_rest_from`` says whether the controller may still drive the shaft, and from when on the shaft can be expected to be standing still.
    ``None``: the controller may still drive it, e.g. a command may still be running, or the shaft is settling after a stop (the motor still coasts a little until it settles).
    A ``turn`` or ``go_to`` that finds ``None`` stops the shaft and waits for it to stand still before it reads its start (``Notes/hardware/EF05071_speed-and-arrival-log.md``,
    section 6, item 6). A tick of ``supervisor.ticks_ms()``: the controller has finished its last move, so no stop is needed, and the shaft is expected to be at
    rest from that tick on; before it, the shaft could potentially still be coasting (see ``_ARRIVAL_SETTLE_MS``). A tick in the past means: at rest.
    Tick arithmetic is modulo ``_TICKS_MASK``: after the 6.2 days wrap an old tick can look recent, which costs one extra wait for stillness."""

    def __init__(self, *, port: MotorPort) -> None:
        if not isinstance(port, MotorPort):
            raise TypeError(f"PlanetXSmartMotor(): 'port' must be a motor port such as Nezha2.M4, got '{getattr(port, 'name', port)}'")
        if port.in_use:
            raise ValueError(f"PlanetXSmartMotor(): {port.name} is already in use by another PlanetXSmartMotor; call deinit() on that one first")
        self._port = port
        self._deinitialized = False
        self._motor_number = port.number
        # The zero offset links the motor reference and the student reference; see the comment at the top of this file.
        self._zero_offset = 0  # tenths of a degree, 0..3599: the motor angle that is 0 for the student; ``set_zero()`` changes it
        self._homed = False  # True once ``go_home`` has run: the motor's count then counts from its home (until the Nezha is switched off, which we can't detect)
        self._token = Token()
        # Two pre-allocated 8-byte frame buffers; ``_fill`` writes into one, then the controller sends it. ``stop`` and ``start`` fill and send in one
        # synchronous step (no ``await`` in between), so nothing interleaves. A command that holds a ``token`` hands its frame to ``motion_async``, which
        # may wait for ``_io_lock``; ``motion_async`` sends the frame only if the token is not expired. Therefore no frame is overwritten before it is
        # sent, provided that every command that calls ``motion_async`` first acquires a new token (which expires the previous one) and fills its frame only
        # after a ``token.is_expired`` check, with no ``await`` between the check and the fill (``_send_move``, ``_halt_and_read_tenths``, ``go_home``).
        self._sync_command_buf = bytearray(8)
        self._async_command_buf = bytearray(8)
        self._speed_limit_frame = bytearray(8)  # frame for opcode ``0x77`` (target speed); bytes [5] (high) and [7] (low) vary, as they hold the speed
        # The two read requests depend only on the motor and the opcode (no variable parameters), so each is pre-computed and kept as a constant. This is
        # necessary, because a read waits for the cool-down via ``await`` and another task may refill ``_async_command_buf`` meanwhile, so reads do not use it
        self._angle_request = _fill(bytearray(8), self._motor_number, 0, 0x46, 0, 0xF5, 0)  # motor-specific CONSTANT frame for requesting the motor position
        self._speed_request = _fill(bytearray(8), self._motor_number, 0, 0x47, 0, 0xF5, 0)  # motor-specific CONSTANT frame for requesting the motor speed
        self._read4 = bytearray(4)
        self._read2 = bytearray(2)
        self._settle_ms = _SETTLE_MS  # between a read request and its reply, in milliseconds
        self._controller = _controller_for(port)  # opens the bus; a failure raises and leaves the port free
        # A soft reboot of the board (e.g. after a file copy) does not stop motors that the old program left running, and the new program's first command may
        # come much later (a button press). For safety we stop the motor first at the point of initialization. The stop is the first write to the controller.
        # Furthermore, we assume that the motor is still in the process of coming to rest after receiving our stop, hence setting ``_at_rest_from`` to ``None``.
        # A switched-off Nezha fails earlier, in ``_controller_for`` above: the Nezha powers the pull-up resistors of the bus, so ``busio.I2C`` refuses to
        # open it with ``RuntimeError`` ("No pull up found on SDA or SCL"; board, 2026-12-21, ``Notes/hardware/EF05071_smart-brick-motor.md``, C28). A
        # controller that does not answer on a working bus raises ``OSError`` at the stop. Either way the port is not taken in case the stop fails. A motor
        # that is not plugged into the port is not noticed: the controller answers for every port (reads of an empty port return 0; the same note, C12).
        self._send_stop()
        self._at_rest_from = None
        # The following marks the ``MotorPort`` object (singleton, e.g. ``Nezha2.M3``) as taken. A second motor on it raises ``ValueError``
        # in the check at the top of ``__init__``, until ``deinit()`` frees the port:
        port.in_use = True

    def _acquire(self) -> Token:
        """Expire the previous token and return a new one.
        After acquiring a new token, the caller can send its own motion command to the motor. An ongoing operation (e.g. ``turn`` or ``go_to``
        that is still waiting for its move to end) that sees its token expired must not send ``stop`` or otherwise interfere with new commands."""
        # The previous token expires before the caller's frame is sent. If that send then fails, the old move may still be running on the motor although its
        # token reads expired, and the new token belongs to a command that never arrived. Accepted as unhandled edge case: it needs a failing bus mid-run.
        self._token._expire()
        self._token = Token()
        return self._token

    def _ensure_not_deinitialized(self) -> None:
        """Raise ``RuntimeError`` after ``deinit()``."""
        if self._deinitialized:
            raise RuntimeError("PlanetXSmartMotor: this motor was deinitialized; create a new one")

    def _send_stop(self) -> None:
        """Send the stop frame ``0x5F`` for this motor, unless it is driving home (it ignores the stop and stops at home on its own).
        Raises ``RuntimeError`` after ``deinit``."""
        self._ensure_not_deinitialized()
        if not self._controller.is_homing(self._motor_number):
            self._controller.motion_now(_fill(self._sync_command_buf, self._motor_number, 0, 0x5F, 0, 0xF5, 0))

    async def _read_into(self, opcode: int, dest: bytearray) -> None:
        """Send a read request ``opcode``, wait ``_settle_ms`` (4ms) for the motor to prepare its answer, then read the answer into ``dest``.
        Raises ``RuntimeError`` after ``deinit()``. Only two opcodes are valid here (others are undefined behaviour), each requiring ``dest``
        to be a ``bytearray`` of the expected length (unchecked):
         - ``0x46`` (angle) replies with 4 bytes; the caller is recommended to provide ``self._read4`` as ``dest`` to avoid repeated allocations.
           Use ``_firmware_tenths_from`` to decode the 4-byte value in ``dest``.
         - ``0x47`` (speed) replies with 2 bytes; recommended to provide ``self._read2`` as ``dest``. ``_read_speed_count`` decodes the result.
        Any other ``opcode`` is a command, not a read (for example ``0x5F`` stop or ``0x70`` move), and the motor sends no reply to it."""
        self._ensure_not_deinitialized()
        # The controller waits out the cool-down after the last command, if any, and checks that no other frame disturbed the read (``_MotorController.read``).
        # The waits yield, so other tasks run meanwhile. Another task's async motion command waits for this read (``_io_lock``); ``stop()`` and ``start()`` do not,
        # and a read they disturb is made again. A zero angle is read once more.
        request = self._angle_request if opcode == 0x46 else self._speed_request
        await self._controller.read(request, dest, self._settle_ms, opcode == 0x46)

    async def _send_move(self, token: Token, wire_direction: int, amount: int, unit: int, speed: int) -> bool:
        """Send the target speed (opcode ``0x77``, skipped when the controller holds it already) and then the relative move ``0x70``.
        Returns ``False`` without sending if ``token`` expired (on entry or while waiting for an in-flight read to finish). ``speed`` must be
        valid (passing ``_ensure_valid_speed``); this method does not check speed. The caller must pass the ``token`` it got from ``_acquire``: only the
        command that holds the current ``token`` may write the buffers ``_async_command_buf`` and ``_speed_limit_frame``, so an expired ``token`` returns
        ``False`` before this method writes them."""
        # The target speed is one setting for every motor (controller-wide frame, using dummy value 0 for motor port). A relative move uses the
        # most-recently set speed when its frame arrives (``Notes/hardware/EF05071_smart-brick-motor.md``, C23). ``motion_async`` sends both frames in one
        # lock hold. By design of ``_MotorController`` only ``motion_async`` sends ``0x77``, so no other speed setting can come between the two frames.
        if token.is_expired:  # no ``await`` between this check and the two fills below: the buffers are written only while ``token`` is the current one
            return False
        value = speed * 9
        _fill(self._speed_limit_frame, 0, 0, 0x77, (value >> 8) & 0xFF, 0, value & 0xFF)
        _fill(self._async_command_buf, self._motor_number, wire_direction, 0x70, (amount >> 8) & 0xFF, unit, amount & 0xFF)
        # ``motion_async`` requires both frames to stay unchanged while ``token`` is unexpired. When another command writes these buffers, its
        # ``_acquire`` has expired our ``token`` first and ``motion_async`` sends nothing.
        if not await self._controller.motion_async(token, self._async_command_buf, self._speed_limit_frame):
            return False
        self._at_rest_from = None
        return True

    def _finish_move(self, token: Token, tenths: int) -> None:
        """Finish a position-tracked move of ``tenths`` tenths of a degree (unsigned): set ``token`` to completed unless expired. If it completed
        and the movement amount ``tenths`` was more than ``_ARRIVED_TOLERANCE``, the controller has finished: no stop is needed, and the shaft stands
        still ``_ARRIVAL_SETTLE_MS`` from now (a move that starts before that has to wait for stillness first, see ``_halt_and_read_tenths``). The wait
        of a smaller move ends early, so ``_at_rest_from`` stays ``None``."""
        # Maintainer: if ``_at_rest_from`` were set after a small move, the next ``turn`` or ``go_to`` would read its start while the shaft may still turn.
        # Its move then ends up to about 1 degree (estimate, not measured) away from the expected end position, because the shaft moved on after the read.
        # A small move accepts only half of its amount as tolerance for arrival, which this shift can exceed for a move in the opposite direction of the
        # previous one, so that move is never detected as arrived (a move has no time limit once it runs). The stop costs about 0.1 s after a small move only.
        token._complete_unless_expired()
        if token.was_completed and tenths > _ARRIVED_TOLERANCE:
            self._at_rest_from = (_ticks_ms() + _ARRIVAL_SETTLE_MS) & _TICKS_MASK

    async def _read_until_still(self, token: Token | None, limit_ms: int) -> tuple[bool, int]:
        """Read the angle count back to back until the shaft stands still, ``token`` expires, or ``limit_ms`` have passed.
        Still means: the count has changed by at most ``_STILL_TENTHS`` over at least ``_STILL_MS``. Returns ``(still, count)`` with the last
        count read (tenths, not wrapped). ``still`` is False after an expired ``token`` as well as after ``limit_ms`` ran out:
        a caller that passes a ``token`` must check ``token.is_expired`` first to tell the two apart."""
        started = _ticks_ms()
        count = await self.motor_count_tenths()
        # A quiet stretch begins with this read and lasts while reads stay within ``_STILL_TENTHS`` of it. Two statements, not ``a, b = x, y``: no tuple.
        quiet_count = count
        quiet_since = _ticks_ms()
        while not (token is not None and token.is_expired):
            count = await self.motor_count_tenths()
            now = _ticks_ms()
            if abs(count - quiet_count) > _STILL_TENTHS:
                quiet_count = count
                quiet_since = now
            elif ((now - quiet_since) & _TICKS_MASK) >= _STILL_MS:
                return True, count
            if ((now - started) & _TICKS_MASK) >= limit_ms:
                break
        return False, count

    async def _halt_and_read_tenths(self, token: Token) -> int | None:
        """Ensure the shaft stands still and return its raw encoder count (tenths, not wrapped), or ``None`` if and only if ``token`` expired.

        The case depends on time ``until_rest = (_at_rest_from - now) & _TICKS_MASK``, the milliseconds until the shaft is expected to be at rest:
        (i) ``_at_rest_from is None`` (the controller may still drive the shaft): a stop goes out first, so that an older move does not go on, and the motor's
        angle count is read back to back until the shaft is at rest. Raises ``MotorError`` when the shaft is not at rest within ``_SETTLE_LIMIT_MS`` after a stop.
        (ii) ``0 < until_rest <= _ARRIVAL_SETTLE_MS`` (the last move finished less than ``_ARRIVAL_SETTLE_MS`` ago): no stop goes out; but the angle count is read
        back to back until the shaft is confirmed to be at rest. Formula: read until still, for at most ``_SETTLE_LIMIT_MS``. A shaft that does not do so
        (e.g. it is turned by hand) is then handled as in (i).
        (iii) otherwise (the last move finished longer ago): the count is read once. Formula: one read."""
        # Reasoning for why the shaft has to stand still before its start count is read:
        # (a) A relative move means "turn by this amount from where the shaft is when the controller receives the frame". The library reads the start
        # count first; the frame reaches the controller a few milliseconds later. The library then waits until the count reaches the start count plus
        # the amount.
        # (b) If the shaft still moves between the read of the start count and the arrival of the frame, the controller starts from a different angle
        # than the one the library read. The shaft then ends at a different position than the move expects and checks for, and the wait would never end
        # (``Notes/hardware/EF05071_speed-and-arrival-log.md``, section 6, item 6). Delays, distances and settle times are in that note and in
        # ``Notes/motor-turn-after-arrival-hang.md``; each case below says why it treats the shaft as it does.
        if self._at_rest_from is not None:  # cases (ii) and (iii): the controller has finished its last move: no stop frame is needed
            if not 0 < ((self._at_rest_from - _ticks_ms()) & _TICKS_MASK) <= _ARRIVAL_SETTLE_MS:  # case (iii)
                # ``_ARRIVAL_SETTLE_MS`` is about twice the longest settle seen on the board (59 to 175 ms): the shaft is taken to be at rest, one read.
                count = await self.motor_count_tenths()
                return None if token.is_expired else count
            # Case (ii): a fast short move counts as arrived while the shaft may still coast on (``Notes/motor-turn-after-arrival-hang.md``). A stop would
            # freeze the shaft wherever it is, so the shaft is only watched until it comes to rest.
            at_rest, count = await self._read_until_still(token, _SETTLE_LIMIT_MS)
            if token.is_expired:  # no ``await`` between this check and a return below: ``None`` if and only if ``token`` expired
                return None
            if at_rest:
                return count
            self._at_rest_from = None  # the shaft did not come to rest by itself: explicitly stop it and settle below
        # Case (i): the controller may still drive the shaft, e.g. after a stop that coasts on or under a move that this one replaces: stop it first, so that
        # an older move does not go on, then wait for rest (also the fallback from case (ii)).
        if token.is_expired:  # no ``await`` between this check and the fill below: ``_async_command_buf`` is written only while ``token`` is not expired
            return None
        # When another command writes ``_async_command_buf`` while ``motion_async`` waits, its ``_acquire`` has expired ``token`` first and nothing is sent.
        if not await self._controller.motion_async(token, _fill(self._async_command_buf, self._motor_number, 0, 0x5F, 0, 0xF5, 0)):  # opcode ``0x5F``: stop
            return None
        at_rest, count = await self._read_until_still(token, _SETTLE_LIMIT_MS)
        # Do not ``await`` hereafter, to not compromise the guarantee that ``None`` is returned if and only if ``token`` expired.
        # The following check is important, because it guarantees that an expired token always leads to None being returned (expired token ⇒ None):
        if token.is_expired:
            return None
        if not at_rest:  # token is not expired, but shaft has not stopped after ``_SETTLE_LIMIT_MS``, i.e. something is off
            raise MotorError(f"motor M{self._motor_number} did not stand still within {_SETTLE_LIMIT_MS} ms after the stop")
        # for an unexpired token and a motor that has arrived at ``at_rest``, ``_read_until_still`` should never produce None
        if count is None:  # this sanity check guarantees that (not expired token ⇒ no None return):
            raise RuntimeError(f"motor M{self._motor_number}: internal error: the shaft stands still but no count was read")
        self._at_rest_from = _ticks_ms()
        return count

    async def wait_for_halt(self, timeout_ms: int = 1000) -> bool:
        """Wait until the shaft stands still, at most ``timeout_ms`` milliseconds. Returns ``True`` once it stands still, ``False`` after
        the timeout. Only reads the angle, like ``angle()``: it does not stop the shaft and does not replace a command that is running.

        Usage example: After ``stop()`` the shaft coasts on for up to about 0.2 seconds; call ``wait_for_halt`` to wait for the end of its movement:
        ```
            motor.stop()
            if await motor.wait_for_halt():
                pos = await motor.angle()  # the angle where the shaft actually came to rest
        ```
        Still means: the angle changed by at most 0.2 degrees in 20ms. Write ``await`` before the call. Raises ``RuntimeError`` after
        ``deinit()``, ``TypeError`` if ``timeout_ms`` is not an integer, and ``ValueError`` if ``timeout_ms < 0``."""
        # It leaves ``_at_rest_from`` as it is: a move sent just before may not have started yet (the shaft starts 6 to 47ms after the frame),
        # so a still shaft here does not mean that no command drives it.
        self._ensure_not_deinitialized()
        if type(timeout_ms) is not int:
            raise TypeError(f"wait_for_halt(): 'timeout_ms' must be an integer, got '{timeout_ms}'")
        if timeout_ms < 0:
            raise ValueError(f"wait_for_halt(): 'timeout_ms' must be >= 0, got '{timeout_ms}'")
        still, _ = await self._read_until_still(None, timeout_ms)
        return still

    async def _wait_turned(self, token: Token, start: int, target: int) -> None:
        """Poll the motor's own count until it is within ``_ARRIVED_TOLERANCE`` of ``target`` (tenths of a degree, not wrapped), or ``token`` expires.

        A move of ``_SENT_ONLY`` or less is not waited for. A move of less than twice ``_ARRIVED_TOLERANCE`` counts as arrived once the shaft has covered half of it.

        Far from the end the wait between polls is ``_POLL_MS``; once the time to the end, estimated from the last two reads (for the first poll:
        from ``start`` and the start of the wait), is less than ``_NEAR_MS``, the polls follow each other at once. Call it right after the move
        frame: when the count has not moved by more than ``_STARTED_TENTHS`` from ``start`` within ``_START_LIMIT_MS``, the motor is stopped and
        ``MotorError`` raised.

        Once the shaft has started, a shaft that stops turning also ends this call (it returns or raises), so that a shaft that stops away from its target is not
        waited for without end. Two terms, as this library defines them:
        - We define the shaft as "still" if it has never moved farther than ``_STILL_TENTHS`` (0.2°) from its first position during a minimum time
          duration (e.g. ``_NEAR_STOP_MS`` or ``_STALL_MS``). The duration is counted from the read that shows the shaft has started, and restarts
          with every read that leaves that 0.2° band.
        - We define "near the target" as the shaft being within ``_NEAR_STOP_TENTHS`` (10°) of ``target``, or within half of the total movement amount if that is less.
        The rules:
        (i) Still and near the target for ``_NEAR_STOP_MS`` (40ms): the move counts as arrived and the call returns. While the shaft is still
            near the target, the polls follow each other at once.
        (ii) Still and not near the target for ``_STALL_MS`` (500ms): the motor is stopped and ``MotorError`` raised (the shaft is held or blocked).
        """
        # Maintainer: the count is cumulative and signed (``Notes/hardware/EF05071_smart-brick-motor.md``, C17), so the target is a plain number: one
        # and two turns are 3600 tenths apart, and no poll interval is too long. A reading a few tenths behind the start, against the direction of the
        # move, changes nothing; such readings came at the start of 7 of 18 turns on the board (C23 there), and a sum of steps modulo one turn counted
        # each as almost a full turn (C22 there). A relative move ended within 0.6 degrees of its target on the board, well inside ``_ARRIVED_TOLERANCE``.
        amount = abs(target - start)
        if amount <= _SENT_ONLY:
            return
        arrived = amount // 2
        if arrived > _ARRIVED_TOLERANCE:
            arrived = _ARRIVED_TOLERANCE
        # A shaft that stands still near its target, a few degrees short of the arrival window, must not be waited for without end: a start read
        # taken while the shaft still ran on makes the target miss (``Notes/motor-turn-after-arrival-hang.md``). ``near`` is capped at half the move,
        # like ``arrived``, so that a small move never ends at its start.
        near = amount // 2
        if near > _NEAR_STOP_TENTHS:
            near = _NEAR_STOP_TENTHS
        waiting_since = _ticks_ms()
        last_ticks = waiting_since  # ticks and count of the previous poll; before the first poll: the start of the wait and the start count
        last_count = start
        started = False
        # ``quiet_count`` and ``quiet_since``: the first position and the start of the time window in which we hope to observe no movement beyond 0.2° ("quiet"). Both
        # are set at the read that shows the shaft has started, and again at every read farther than ``_STILL_TENTHS`` from ``quiet_count``.
        quiet_count = start
        quiet_since = waiting_since
        while not token.is_expired:
            count = await self.motor_count_tenths()
            if token.is_expired:  # another command took the motor during the read: it is not ours to stop
                return
            left = abs(target - count)
            if left <= arrived:
                return
            wait = _POLL_MS
            now = _ticks_ms()
            if not started:
                if abs(count - start) > _STARTED_TENTHS:
                    started = True
                    quiet_count = count
                    quiet_since = now
                elif ((now - waiting_since) & _TICKS_MASK) >= _START_LIMIT_MS:
                    self.stop()  # a held shaft must not start to turn after the error
                    raise MotorError(f"motor M{self._motor_number} does not turn: is a motor plugged into M{self._motor_number}? Is the shaft held, or the speed too low?")
            elif abs(count - quiet_count) > _STILL_TENTHS:
                quiet_count = count
                quiet_since = now
            else:
                quiet_ms = (now - quiet_since) & _TICKS_MASK
                if left <= near:
                    if quiet_ms >= _NEAR_STOP_MS:  # rule (i): still and near the target for ``_NEAR_STOP_MS``, i.e. the move counts as arrived
                        return
                    wait = 0
                elif quiet_ms >= _STALL_MS:  # rule (ii): still and not near the target for ``_STALL_MS``, e.g. shaft held or blocked
                    self.stop()  # a held shaft must not start to turn again when it is let go (best effort; no guarantees that the motor really accepts the stop command)
                    raise MotorError(f"motor M{self._motor_number} stopped {left // 10}.{left % 10} degrees from its target: is the shaft held or blocked?")
            moved = abs(count - last_count)
            elapsed = (now - last_ticks) & _TICKS_MASK
            if moved and left * elapsed < _NEAR_MS * moved:  # at the last speed, the end is less than _NEAR_MS away
                wait = 0
            last_ticks = now
            last_count = count
            await asyncio.sleep_ms(wait)

    async def _wait_ms(self, token: Token, duration_ms: int) -> None:
        """Wait ``duration_ms`` milliseconds, or until ``token`` expires.

        ``duration_ms`` must be below the period of the tick counter, 2**29 ms or about 6.2 days (``_TICKS_MASK``): up to there the wait is reliable,
        because it polls every ``_POLL_MS`` and stops at ``duration_ms``."""
        started = _ticks_ms()
        while not token.is_expired:
            if ((_ticks_ms() - started) & _TICKS_MASK) >= duration_ms:
                return
            await asyncio.sleep_ms(_POLL_MS)

    async def angle(self) -> int:
        """Reads the current angular position of the motor, measured in degrees from the zero mark: 0° - 359°.
        The angle grows while the shaft turns ``CLOCKWISE``. It takes a few milliseconds for the motor to prepare its answer. Write ``await`` before
        the call: ``degrees = await motor.angle()``, so other tasks can run while the motor prepares its answer. Does not interfere with a move that
        is already running."""
        # convert reference frame from motor (angle α) → student reference (angle σ): σ = (α - _zero_offset) % 3600, where the motor angle α is the
        # motor's count modulo 3600. ``_normalized_degrees_from_tenths`` applies the modulo to the whole difference, so the count goes in unwrapped.
        motor_tenths = await self.motor_count_tenths()  # cumulative angular count, NOT taken modulo 3600!
        return _normalized_degrees_from_tenths(motor_tenths - self._zero_offset)

    async def motor_count_tenths(self) -> int:
        """How far the shaft has turned in total, in tenths of a degree (0.1°). Example: 10 corresponds to one degree and 3600 is one full rotation.

        Mental model: think of the motor's red disk as a wheel that has rolled many mini-steps of 0.1° along a straight line. Turning ``CLOCKWISE`` adds to
        the count, turning ``COUNTERCLOCKWISE`` takes away from it, so a rotation and the same rotation back add to zero. After a full rotation (reaching
        3600), the count does not start again at 0, but instead continues increasing as the motor continues to turn. Turning counterclockwise, the count
        will (eventually) cross zero and go into the negative numbers -1, -2, ... For example, -3600 mini-steps of 0.1° amount to one full rotation
        counterclockwise.

        In a nutshell, the count is a signed number tracking rotation in mini-steps of 0.1°, so it tells how far the shaft is from the zero pose,
        in which direction, and how many rotations away:
        ```
            await motor.motor_count_tenths()  # 3600 + 555: one full rotation and 55.5 degrees on from the zero pose
            await motor.motor_count_tenths()  # -10: one degree back from the zero pose
        ```
        The zero of this count is the pose the shaft had when the motor was powered on, until ``go_home()``, which makes the motor's home 0.
        ``set_zero()`` and ``go_zero()`` do not change this count, because they only move the zero mark of ``angle()``.
        Write ``await`` before the call. Does not interfere with a move that is already running. Raises ``RuntimeError`` after ``deinit()``.
        """
        # It was experimentally confirmed on the board (``Notes/hardware/EF05071_smart-brick-motor.md``, C16, C17): the count rises CLOCKWISE,
        # falls COUNTERCLOCKWISE (also below 0) and never wraps into one rotation (reaching 189018 in one experiment).
        await self._read_into(0x46, self._read4)
        return _firmware_tenths_from(self._read4)

    async def _read_speed_count(self) -> int:
        """Read the raw speed reply: 2 bytes, little-endian, unsigned (!), in degrees per second."""
        # The speed reply is 2 bytes. A 4-byte read here waits for bytes the motor does not send.
        # Confirmed on the board (``Notes/hardware/EF05071_smart-brick-motor.md``): the unit is degrees per second (S5-E1, ``code_stage4c.py`` E1: the reply
        # equals the speed measured from the count) and the reply has no sign (C30, ``code_stage4j.py``: 467 to 471 in both directions at 50 percent).
        await self._read_into(0x47, self._read2)
        return self._read2[0] | (self._read2[1] << 8)

    async def speed(self) -> float:
        """Reads how fast the shaft is turning, in rotations per second [rps]. Does not interfere with a move that is already running.

        The result is never negative: it says how fast the shaft turns, not in which direction. One rotation per second means the shaft makes one full
        turn each second. 360 degrees per second is 1 rotation per second. The result changes in steps of 0.01 rotation per second. One such step is
        3.6 degrees per second, so a smaller change does not show up here. ``angular_velocity`` is how many degrees the shaft turns each second, and
        it changes by 1 degree per second. Write ``await`` before the call.
        ```
            await motor.angular_velocity()  # 100 degrees each second
            await motor.speed()             # 0.27 rotations each second, while the shaft stays at that 100
        ```
        To find the direction, read ``motor_count_tenths()`` twice and see whether the count grew (``CLOCKWISE``) or fell (``COUNTERCLOCKWISE``). Wait
        a moment between the two reads, for example 100 ms with ``await asyncio.sleep(0.1)``: a slow shaft might need some time until you can measure
        a different position. At the slowest speed the library drives (8 percent) the shaft turns about 0.08 degrees per millisecond, so 100 ms are
        about 8 degrees. Two reads right after each other may show no change, or only the count's jitter of a few tenths of a degree, which can point
        the wrong way.
        """
        return laps_per_sec(await self._read_speed_count())

    async def angular_velocity(self) -> int:
        """Reads how fast the shaft is turning, in degrees per second [°/s]. Does not interfere with a move that is already running.

        The result is never negative: it says how fast the shaft turns, not in which direction. Angular velocity here is how many degrees the shaft
        turns each second. 360 degrees per second is one full turn each second. ``angular_velocity`` is more precise than ``speed``.
        Write ``await`` before the call.
        ```
            await motor.angular_velocity()  # 100 degrees each second
            await motor.speed()             # 0.27 rotations each second, while the shaft stays at that 100
        ```
        To find the direction, read ``motor_count_tenths()`` twice and see whether the count grew (``CLOCKWISE``) or fell (``COUNTERCLOCKWISE``). Wait
        a moment between the two reads, for example 100 ms with ``await asyncio.sleep(0.1)``: a slow shaft might need some time until you can measure
        a different position. At the slowest speed the library drives (8 percent) the shaft turns about 0.08 degrees per millisecond, so 100 ms are
        about 8 degrees. Two reads right after each other may show no change, or only the count's jitter of a few tenths of a degree, which can point
        the wrong way.
        """
        return await self._read_speed_count()

    def stop(self) -> None:
        """Stop the shaft. The function returns at once (do not use ``await``). The shaft coasts on a little after the stop: up to around 40° at top speed,
        for up to about 0.2 seconds (generally decreasing at lower speeds). You can use ``await motor.wait_for_halt()`` to wait until the motor stands still.

        An ongoing ``start``, ``turn`` or ``go_to`` terminates its motion, its token expires, and an awaited ``turn`` or ``go_to`` returns.

        The only exception is ``go_home``, which the motor considers a recalibration step that it does not interrupt. During the drive to its home position,
        the motor does not obey the stop; the shaft goes on home and stops there. Calling ``stop()`` during ``go_home`` expires ``go_home``'s token.
        Raises ``RuntimeError`` after ``deinit()``.
        """
        # On the board a stop halts a running ``start``, an absolute move ``0x5D`` and a relative move (``turn`` in DEGREES, TURNS and SECONDS;
        # coasting 7 to 11 degrees at 30 percent, 23 to 41 at 100 percent, ``code_stage4d.py`` M16), and is ignored during the drive home
        # (``Notes/hardware/EF05071_smart-brick-motor.md``, C18).
        self._acquire()
        self._send_stop()

    def deinit(self) -> None:
        """Stop the shaft and give the motor port back, so a new ``PlanetXSmartMotor`` can be created on it. The function returns at once
        (do not use ``await``).

        An ongoing ``start``, ``turn`` or ``go_to`` terminates its motion, its token expires, and an awaited ``turn`` or ``go_to`` returns.
        During the drive of ``go_home`` the motor does not obey the stop and the shaft goes on home, but ``go_home``'s token expires.
        Afterwards this object raises ``RuntimeError`` when you use it. Calling ``deinit`` again on the same object does no harm: an object
        that is already deinitialized stays deinitialized. If the stop cannot be sent, the error is printed and ``deinit`` still returns.
        """
        if self._deinitialized:
            return
        try:
            self.stop()
        except Exception as error:
            _print_exception(error)
        self._deinitialized = True
        self._port.in_use = False

    async def set_zero(self, degrees: int | None = None, *, stop_settle: bool = True) -> Token:
        """Move the zero mark. The shaft is not driven to a new pose.

        With no argument, the pose the shaft settles at (or is in right now when ``stop_settle=False``) becomes 0°. ``set_zero(45)`` makes the pose
        that currently reads 45° the new zero. Afterwards ``angle()`` counts from the new zero, and the next ``go_to`` uses it. ``degrees`` must be
        an integer. Raises ``RuntimeError`` after ``deinit()`` and ``TypeError`` if ``degrees`` is not an integer.

        By default (``stop_settle=True``), stops any current motion and waits for the shaft to settle before updating the zero mark. When the motor is
        already at rest, settling adds no extra wait. Returns a ``Token``: ``was_completed`` is true once the zero mark has been updated;
        ``is_expired`` means another command took over while ``set_zero`` was waiting for the motor to settle, in which case the zero mark is left
        unchanged and ``was_completed`` stays false. Raises ``MotorError`` if a moving shaft does not come to rest within 1 second (held, turned by
        hand, or driven by a load).

        Expert mode (``stop_settle=False``): sets the zero mark on the fly without stopping or interrupting an ongoing move. Because reading the
        encoder takes a few milliseconds, zeroing while the shaft is moving has an inaccuracy of up to about 5° to 10° at full speed (proportionally
        smaller at lower speeds, e.g. about 1° to 2° at 20%). A concurrent ``go_to(angle)`` still finishes at its original physical target (now reading
        a different angle) with ``was_completed`` true. Because ``stop_settle=False`` does not take ownership of the motor, the returned token has
        ``was_completed`` true and ``is_expired`` true (meaning the zeroing was completed but the motor might have already moved on).
        """
        # Maintainer Note: When ``degrees is not None`` and ``stop_settle=False``, updating ``_zero_offset`` is pure arithmetic with zero I2C
        # traffic and zero read latency (intentionally omitted from the student docstring for brevity and clarity/simplicity).
        # When ``stop_settle = True`` and ``_at_rest_from ≠ None``, no stop frame or settle loop runs (``degrees ≠ None`` sends zero I2C
        # frames; ``degrees is None`` does one async angle read).
        if degrees is not None and type(degrees) is not int:
            raise TypeError(f"degrees must be an integer or None, got {degrees!r}")
        if type(stop_settle) is not bool:
            raise TypeError(f"stop_settle must be a bool, got {stop_settle!r}")
        self._ensure_not_deinitialized()
        if not stop_settle:  # Expert mode
            if degrees is None:
                # The zero mark becomes the motor's current physical angle α, modulo 360°
                self._zero_offset = await self.motor_count_tenths() % _FULL_TURN
            else:
                # convert reference frame from student (angle σ) → motor reference (angle α): α = (_zero_offset + σ) % 3600
                self._zero_offset = (self._zero_offset + degrees * 10) % _FULL_TURN
            token = Token()
            token._expire()
            token._complete()
            return token
        token = self._acquire()
        await self._controller.wait_not_homing(self._motor_number, token)
        if token.is_expired:
            return token
        if degrees is None:
            count = await self._halt_and_read_tenths(token)
            if count is None:
                return token
            self._zero_offset = count % _FULL_TURN
        else:
            if self._at_rest_from is None:
                if await self._halt_and_read_tenths(token) is None:
                    return token
            # convert reference frame from student (angle σ) → motor reference (angle α): α = (_zero_offset + σ) % 3600
            self._zero_offset = (self._zero_offset + degrees * 10) % _FULL_TURN
        # ``token`` cannot be expired at this point, because if that was the case, we would have exited earlier after the
        # last awaited call of ``_halt_and_read_tenths`` returning ``None`` (see its documentation).
        token._complete_unless_expired()
        return token

    def start(self, speed: int, direction: int) -> Token:
        """Command the motor to start turning at a given speed and direction and return immediately after the command has been sent.
        Hence, no ``await`` goes before the call. The motor will continue turning until ``stop()`` is called or another motion takes over.

        ``speed`` must be an integer in 8-100, a percent of top speed. Below 8 the motor may not turn at all, so a speed below 8 raises ``ValueError``;
        to stop the shaft, call ``stop()``. A negative speed is not allowed: the ``direction`` is explicitly set to ``CLOCKWISE`` or ``COUNTERCLOCKWISE``.

        Returns a ``Token``: ``Token.was_completed`` stays false, because the shaft keeps turning, and ``is_expired`` becomes true when ``stop()``
        or another command takes the motor, interrupting the motion.

        Raises ``TypeError`` if ``speed`` is not an integer, and ``ValueError`` if ``speed`` is below 8 or above 100, or if ``direction`` is not
        ``CLOCKWISE`` or ``COUNTERCLOCKWISE`` (``SHORTEST`` does not work here). Raises ``MotorError`` while another task's ``go_home()`` is still
        driving this motor home. Raises ``RuntimeError`` after ``deinit()``."""
        wire_direction = _encode_direction_to_byte(direction)
        _ensure_valid_speed(speed)
        self._ensure_not_deinitialized()
        # ``start`` is synchronous like ``stop``: it takes no lock, so its frame can go out while a read is waiting for its reply. The controller counts
        # every frame it sends to the motor (``_frames``) and repeats a read that a frame has disturbed.
        # A ``start`` during ``go_home`` raises ``MotorError``. This check comes before ``_acquire``, because ``_acquire`` would expire ``go_home``'s token
        # although ``go_home`` keeps driving.
        if self._controller.is_homing(self._motor_number):
            raise MotorError(f"motor M{self._motor_number} is driving home: wait for go_home() to finish before start()")
        token = self._acquire()
        self._at_rest_from = None
        self._controller.motion_now(_fill(self._sync_command_buf, self._motor_number, wire_direction, 0x60, speed, 0xF5, 0))
        return token

    async def turn(self, amount: int, direction: int, *, speed: int = 100, unit: int = DEGREES) -> Token:
        """Turn ``amount`` from the current pose, in the specified ``direction`` (``CLOCKWISE`` or ``COUNTERCLOCKWISE``), and wait until it finishes.

        ``unit`` is ``DEGREES``, ``TURNS``, or ``SECONDS`` (a timed turn: the shaft runs for ``amount`` seconds). ``amount`` is a whole number from 0 to 65535
        in that unit. ``speed`` is 8-100, a percent of top speed; a lower value raises ``ValueError`` (below 8 the motor may not turn at all). The motor is
        accurate to about 3°. The call returns when the shaft is close to its target, and the shaft may still be coasting to rest for some milliseconds (this
        rarely matters in practice). A move of 1 degree is sent and the call returns at once; the shaft turns a moment later, and about 1 time in 10 it does not
        turn at all.

        If the shaft may still be turning (after ``start``, after ``stop``, or while another move runs), the motor is stopped first and the turn starts once the
        shaft is at rest. If the shaft does not come to rest within 1 second of that stop (e.g. the shaft is turned by hand), the call raises ``MotorError`` and
        sends no movement command to the motor. An ``amount`` of 0 turns nothing: the call completes at once and does not stop a shaft that is turning.

        Once the move is sent, the call checks that the shaft starts to turn. If it does not start within half a second (no motor in that port, the shaft is
        held, or the speed is too low), the motor is stopped and the call raises ``MotorError``. Once the shaft turns, a call with ``DEGREES`` or ``TURNS`` waits
        until the shaft is close to its target. If the shaft stops close to its target (within 10°, or half of the move if that is less) the call returns.
        If it stops farther away and stays still for half a second (the shaft is held or blocked), the motor is stopped and the call raises ``MotorError``.
        With ``SECONDS`` the call returns after the time is over.

        Raises ``TypeError`` if ``amount`` or ``speed`` is not an integer, and ``ValueError`` if ``amount`` is outside 0 to 65535, ``speed`` is outside 8 to
        100, ``unit`` is not ``DEGREES`` or ``TURNS`` or ``SECONDS``, or ``direction`` is not ``CLOCKWISE`` or ``COUNTERCLOCKWISE``. Raises ``RuntimeError``
        after ``deinit()``.
        """
        _ensure_valid_amount(amount)
        if unit != DEGREES and unit != TURNS and unit != SECONDS:
            raise ValueError("unit must be DEGREES, TURNS, or SECONDS")
        wire_direction = _encode_direction_to_byte(direction)
        _ensure_valid_speed(speed)
        self._ensure_not_deinitialized()
        token = self._acquire()
        await self._controller.wait_not_homing(self._motor_number, token)  # another task's ``go_home`` of this motor is still running: its commands wait
        if token.is_expired:
            return token
        if amount == 0:  # zero degrees, zero turns and zero seconds are nothing to turn: no frame goes out, and the call completes at once
            token._complete_unless_expired()
            return token
        start = await self._halt_and_read_tenths(token)  # the count before the move, not taken modulo 3600, with the shaft standing still
        if start is None:  # another task took the motor while this one waited for its first read: the move is not sent
            return token
        if unit == SECONDS:  # a timed turn has no target count: the shaft runs for ``amount`` seconds, with a start check similar to ``_wait_turned``
            if not await self._send_move(token, wire_direction, amount, SECONDS, speed):
                return token
            moved_at = _ticks_ms()  # right after the move frame; ``amount`` is at least 1 second, so the start check below fits into the turn
            await self._wait_ms(token, _START_LIMIT_MS)
            if token.is_expired:
                return token
            count = await self.motor_count_tenths()
            if token.is_expired:  # another command took the motor during the read: it is not ours to stop
                return token
            if abs(count - start) <= _STARTED_TENTHS:
                self.stop()  # a held shaft must not start to turn after the error
                raise MotorError(f"motor M{self._motor_number} does not turn: is a motor plugged into M{self._motor_number}? Is the shaft held, or the speed too low?")
            # at most 65,535,000 ms (about 18.2 hours): far below the limit of ``_wait_ms``
            await self._wait_ms(token, amount * 1000 - ((_ticks_ms() - moved_at) & _TICKS_MASK))
            token._complete_unless_expired()
            # Note: ``self._at_rest_from`` stays ``None``: the end of a timed turn is done by the motor autonomously; a few milliseconds jitter might result in the
            # motor still coasting when the next motion command takes over. Leaving ``self._at_rest_from`` as ``None`` informs the subsequent command. Usually, the
            # motor will already be at rest when the next motion command takes over, and confirming that the shaft is already at rest is somewhat cheap for that
            # subsequent command.
            return token
        tenths = amount * _FULL_TURN if unit == TURNS else amount * 10
        if not await self._send_move(token, wire_direction, amount, unit, speed):
            return token
        # Clockwise makes the count rise (measured on two motors).
        await self._wait_turned(token, start, start + tenths if direction == CLOCKWISE else start - tenths)
        self._finish_move(token, tenths)
        return token

    async def go_to(self, angle: int, direction: int = SHORTEST, *, speed: int = 100) -> Token:
        """Turn to ``angle`` degrees from the zero mark, and wait until it finishes.

        ``angle`` can be any whole number; 370 is the same as 10 (modulo 360). ``direction`` is ``SHORTEST`` (the default, the shorter way round), ``CLOCKWISE``
        or ``COUNTERCLOCKWISE``; with the last two the shaft turns that way even if the other way is shorter, up to almost a full turn. ``speed`` is 8-100, a
        percent of top speed; a lower value raises ``ValueError`` (below 8 the motor may not turn at all). The motor is accurate to about 3°. The call returns
        when the shaft is close to ``angle``, and the shaft may still be coasting to rest for some milliseconds (this rarely matters in practice). A shaft that
        already stands within half a degree of ``angle`` does not turn, whatever the direction, and the call completes at once. A move of 1 degree is sent and
        the call returns at once; the shaft turns a moment later, and about 1 time in 10 it does not turn at all.

        If the shaft may still be turning (after ``start``, after ``stop``, or while another move runs), the motor is stopped first and the move starts once the
        shaft is at rest. If the shaft does not come to rest within 1 second of that stop (e.g. the shaft is turned by hand), the call raises ``MotorError`` and
        sends no movement command to the motor.

        Once the move is sent, the call checks that the shaft starts to turn. If it does not start within half a second (no motor in that port, the shaft is
        held, or the speed is too low), the motor is stopped and the call raises ``MotorError``. Once the shaft turns, the call waits until the shaft is close to
        ``angle``. If the shaft stops close to it (within 10°, or half of the move if that is less) the call returns. If it stops farther away and stays still
        for half a second (the shaft is held or blocked), the motor is stopped and the call raises ``MotorError``.

        Raises ``TypeError`` if ``angle`` or ``speed`` is not an integer, and ``ValueError`` if ``speed`` is outside 8 to 100 or ``direction`` is not one of the
        three. Raises ``RuntimeError`` after ``deinit()``.
        """
        if type(angle) is not int:
            raise TypeError(f"angle must be an integer, got '{angle}'")
        _ensure_valid_speed(speed)
        if direction != SHORTEST and direction != CLOCKWISE and direction != COUNTERCLOCKWISE:
            raise ValueError("direction must be SHORTEST, CLOCKWISE, or COUNTERCLOCKWISE")
        self._ensure_not_deinitialized()
        token = self._acquire()
        await self._controller.wait_not_homing(self._motor_number, token)  # another task's ``go_home`` of this motor is still running: its commands wait
        if token.is_expired:
            return token
        # ``go_to`` is implemented as a relative move by the distance from the shaft's current position to ``angle``. We implement it that way, so that the user
        # can set a speed (for comparison, the absolute move ``0x5D`` always runs at the same fixed speed; see ``Notes/hardware/EF05071_smart-brick-motor.md``, C23).
        # So we read the count first, compute the required relative angular change to reach the target ``angle`` and send the move after it, like ``turn``.
        start = await self._halt_and_read_tenths(token)  # the count before the move, not taken modulo 3600, with the shaft at rest
        if start is None:  # ``token`` expired (``_halt_and_read_tenths`` returns ``None`` if and only if it did); the move command was not sent
            return token
        # ``ahead``: how far ``angle`` lies from the shaft in the CLOCKWISE direction (count rising), in tenths, 0..3599.
        # convert reference frame from student (angle σ) → motor reference (angle α): α = (_zero_offset + σ) % 3600
        ahead = (self._zero_offset + angle * 10 - start) % _FULL_TURN
        nearest = ahead if ahead <= _HALF_TURN else ahead - _FULL_TURN  # the signed distance of the shortest way, in tenths
        if abs(nearest) < 5:  # within half a degree: the shaft stands at the angle already, whatever the direction; nothing to send
            token._complete_unless_expired()
            return token
        if direction == CLOCKWISE:
            way = ahead
        elif direction == COUNTERCLOCKWISE:
            way = ahead - _FULL_TURN
        else:  # direction == SHORTEST
            way = nearest
        degrees = (abs(way) + 5) // 10  # the frame carries whole degrees: this is the one place where the motor angle is rounded
        if not await self._send_move(token, _encode_direction_to_byte(CLOCKWISE if way > 0 else COUNTERCLOCKWISE), degrees, DEGREES, speed):
            return token
        d = degrees * 10  # units of tenths of a degree
        await self._wait_turned(token, start, start + d if way > 0 else start - d)
        self._finish_move(token, d)
        return token

    async def go_zero(self, direction: int = SHORTEST, *, speed: int = 100) -> Token:
        """Turn to the zero mark, and wait. Same direction and speed choices as ``go_to``.

        The zero mark is initially the position the shaft had when the Nezha was switched on. That is generally not the home position, but
        ``set_zero()`` can make them coincide: ``await motor.go_home()`` followed by ``await motor.set_zero()``.
        Caution: the zero mark is kept in the program, not in the motor. It is forgotten when the program restarts or the microcontroller
        resets, and it points at a different pose of the shaft if the Nezha is switched off and on again.
        """
        return await self.go_to(0, direction, speed=speed)

    async def go_home(self) -> Token:
        """Drive the shaft to the motor's home, and wait. Your zero mark stays where it was
        (on the first call only, it can shift by up to about 22°; see below).

        Every smart motor has a built-in home position, marked by thin lines on the white body and red disk lining up. Because this physical
        mark never changes when the power goes off, calling ``go_home()`` at startup always returns the motor shaft to that same position
        after a restart. Afterwards, ``home_position()`` reports that home angle in your reference frame (set by ``set_zero()``).
        The shaft usually takes the short way at a fixed fast speed (about two turns per second; the speed of earlier moves does not
        apply) and is ready to accept new commands when ``go_home`` returns (typically in about 1s). Meanwhile, other tasks' ``turn``, ``go_to``,
        ``go_zero``, ``go_home`` and ``set_zero`` on this motor wait until ``go_home`` returns, but start cannot wait, so it raises ``MotorError``.
        Note: ``stop`` does not interrupt the drive home (the motor ignores ``stop`` and other motion commands while homing).

        Returns a ``Token``: once the drive home starts, the motor cannot be interrupted, so ``Token.was_completed`` becomes true when the shaft
        arrives; ``Token.was_completed`` stays false only if another command took over before the drive home started (or ``deinit()`` was called).
        Raises ``MotorError`` if the shaft does not reach home within 2s (for example, if the shaft is blocked or held), and ``RuntimeError``
        after ``deinit()``. Afterwards ``motor_count_tenths()`` counts from the home.

        Calibrating your zero mark: if you want an exact zero mark in relation to the home position, run ``go_home()`` before calling ``set_zero()``:
        ```
            await motor.go_home()
            await motor.set_zero()  # home is now 0° (or turn to your chosen start pose first, then call set_zero())
        ```
        Reason: the first ``go_home()`` in your program calibrates the motor to its home position. The library tries to keep your zero mark in
        place across this calibration, though it can still shift by up to about 22° (smaller when the shaft is close to home, largest near half
        a turn). Later ``go_home()`` calls keep your zero mark exact.
        The shaft itself stops within about 4° of the thin home marks on the motor body and red disk, and ``motor_count_tenths()`` reads 0 there.
        Call ``go_home()`` when the motor is stopped (otherwise your zero mark can shift slightly).
        """
        # Maintainer Note: hardware behavior of opcode ``0x1D`` (``Notes/hardware/EF05071_smart-brick-motor.md``, C18): ``stop`` does not halt
        # the drive home (calling ``stop`` still expires the token by taking ownership), and other commands for this motor sent during the
        # drive or 0 to 200ms after arrival are lost or misbehave (new commands are accepted reliably from 400ms onwards again). Therefore
        # ``motion_async`` marks this motor as homing when the ``0x1D`` frame goes out, and ``go_home`` ends it in its ``finally`` (see
        # ``_MotorController``). This motor's policy while it is homing: its async commands (``turn``, ``go_to``, ``set_zero``, ``go_home``) await
        # ``wait_not_homing`` first, ``start`` raises ``MotorError``, and ``_send_stop`` sends nothing, because the motor stops at home on its own.
        self._ensure_not_deinitialized()
        token = self._acquire()
        # Another ``go_home`` of this motor may still be in progress; wait for it to complete.
        await self._controller.wait_not_homing(self._motor_number, token)
        if token.is_expired:
            return token
        before = await self.motor_count_tenths()  # the count just before the go-home command
        if token.is_expired:  # another task took the motor while this one read
            return token
        # Invariant: bit ``self._motor_number`` of ``_homing`` is 0 when ``motion_async`` sends command ``0x1D``, and ``motion_async`` sets it in the same step.
        # 1) When ``wait_not_homing`` returned (with ``token`` unexpired), bit ``self._motor_number`` was 0.
        # 2) Only ``go_home`` sets ``_homing`` (inside ``motion_async``), and only while its own token is unexpired.
        # 3) ``motion_async`` sends only while our ``token`` is still unexpired, so no other ``go_home`` held an unexpired token since our ``_acquire``: calls
        #    started before had their token expired by ours; calls started after (or via ``deinit`` + new motor) would have expired our token.
        # The ``0x1D`` frame is filled in the argument, with no ``await`` since the ``token.is_expired`` check above. Only a command that holds the current
        # ``token`` writes ``_async_command_buf``, so when another command writes it, its ``_acquire`` has expired ``token`` and ``motion_async`` sends nothing.
        if not await self._controller.motion_async(token, _fill(self._async_command_buf, self._motor_number, 0, 0x1D, 0, 0xF5, 0)):
            return token
        # Now, bit ``self._motor_number`` of ``_homing`` is 1, so ``motion_async`` raises ``RuntimeError`` for any frame of this motor, a second
        # ``0x1D`` included, until ``end_homing`` clears it.
        started = _ticks_ms()
        self._at_rest_from = None
        try:
            jump = await self._read_jump()
            if not self._deinitialized:
                self._keep_student_zero(before, jump)
            # Poll the raw unwrapped count until ``|count| <= _ARRIVED_TOLERANCE`` (3°): ``0x1D`` dropped whole turns, reset the count to the signed
            # distance from home in roughly [-180°, +180°], and drives the count to 0 (``code_stage4d.py`` M9). Because ``0x1D`` cannot be
            # stopped mid-drive, ``token.is_expired`` does not change this loop: arrival sets COMPLETED and ``_at_rest_from`` either way,
            # and failing to arrive within ``_HOME_TIMEOUT_MS`` (2000ms) raises ``MotorError`` either way.
            while not self._deinitialized:
                count = await self.motor_count_tenths()  # the raw unwrapped angle count (tenths of degrees)
                if self._deinitialized:
                    break  # token is not completed, but expired (by deinit)
                if abs(count) <= _ARRIVED_TOLERANCE:
                    token._complete()
                    self._at_rest_from = _ticks_ms()
                    break
                if ((_ticks_ms() - started) & _TICKS_MASK) >= _HOME_TIMEOUT_MS:
                    raise MotorError(f"motor M{self._motor_number} did not reach home within {_HOME_TIMEOUT_MS}ms (is the shaft blocked or held?)")
                await asyncio.sleep_ms(_POLL_MS)
            # Wait out any remainder of the 1000ms hardware quiet window before releasing ``_homing`` (also after ``deinit``).
            left = _HOME_MIN_DURATION_MS - ((_ticks_ms() - started) & _TICKS_MASK)
            if left > 0:
                await asyncio.sleep_ms(left)
        finally:
            self._controller.end_homing(self._motor_number)
        return token

    async def _read_jump(self) -> int:
        """Read the shaft's signed angle from home (in tenths of a degree) right after opcode ``0x1D`` is sent.

        When the motor receives the opcode ``0x1D``, the angle count jumps at once to the angle of the current position measured from home.
        The angle count stays at this value while the shaft rests for about 40ms, and then runs down to 0 as the shaft drives home.
        ``_read_jump`` polls until the count starts dropping (or ``_JUMP_WINDOW_MS`` elapses) and returns the largest magnitude seen, because
        early reads near -180° can transiently show a smaller value before settling at the peak."""
        # Maintainer (see ``Notes/hardware/EF05071_smart-brick-motor.md``, C17): the reported jump reading is approximate (undershoots up to ~22° for physical
        # angles near ±180°, saturating near -162.4° / +157.0°); for physical angles near -180°, early reads often show ~-102° before settling at the saturated peak.
        started = _ticks_ms()
        largest = 0
        while not self._deinitialized:
            count = await self.motor_count_tenths()
            if abs(count) > abs(largest):
                largest = count
            elif abs(largest) - abs(count) > _JUMP_MOVING:
                break
            if ((_ticks_ms() - started) & _TICKS_MASK) >= _JUMP_WINDOW_MS:
                break
        return largest

    def _keep_student_zero(self, before: int, jump: int) -> None:
        """After the go-home command, move ``_zero_offset`` so that the student's zero mark stays at the same pose of the shaft.

        ``before`` and ``jump`` (in tenths of a degree) both measure the same shaft pose, immediately before and immediately after opcode ``0x1D``
        resets the motor's reference frame so that 0 aligns with home. Both measurements are taken before the shaft starts moving, because the shaft
        waits for about 40ms after receiving opcode ``0x1D`` before driving home.
        As ``before`` and ``jump`` represent the same pose, we know that position p in the old reference frame (before receiving opcode ``0x1D``)
        has angle count ``p + jump - before`` in the new reference frame (after receiving opcode ``0x1D``). Therefore, adding ``jump - before``
        to ``_zero_offset`` keeps the student's zero mark at the same physical pose."""
        # CAUTION: ``jump`` is commonly short: about 9° at 120° from home, up to about 22° beyond 155°
        # (see ``Notes/hardware/EF05071_smart-brick-motor.md``, C28, C17). We therefore use ``_SAME_FRAME_TOLERANCE`` (30°) below.
        if self._homed:
            # The motor was homed before, so its count should still measure from home — unless the motor lost power while the MCU kept running
            # (Nezha toggled off/on while BPI-Bit-S2 stayed on USB, or motor cable replugged), which resets count 0 to the latest power-on pose.
            # Check by comparing the shortest circular distance between ``before`` and ``jump`` (modulo one full turn, mapped into [-180°, +180°)).
            # If they agree within 30°, the reference frame did not change: keep ``_zero_offset`` exact.
            diff = (before - jump + _HALF_TURN) % _FULL_TURN - _HALF_TURN  # result in [-180°, +180°]
            if abs(diff) <= _SAME_FRAME_TOLERANCE:
                return
        # First ``go_home`` (or after a Nezha power cycle): shift ``_zero_offset`` by ``jump - before`` to match the home-aligned frame.
        self._zero_offset = (self._zero_offset + jump - before) % _FULL_TURN
        self._homed = True  # this is the only place outside the constructor where _homed is set

    def home_position(self) -> int | None:
        """Where the motor's home is in your reference frame (set by ``set_zero()``). Produces an angle in 0°..359° or ``None`` before the first ``go_home()``.

        Before the first ``go_home()``, the motor measures angles from the pose the shaft had when the Nezha was powered on, so the library does not
        yet know where the built-in home is. Note: if the Nezha is switched off and back on while your program keeps running, the motor forgets its
        home until the next ``go_home()``, so ``home_position()`` will be stale until you call ``go_home()`` again.

        Calling ``set_zero()`` moves your zero mark, which updates the angle returned by ``home_position()`` too. Returns immediately without talking
        to the motor (no ``await`` needed)."""
        if not self._homed:
            return None
        # convert reference frame from motor (angle α) → student reference (angle σ): σ = (α - _zero_offset) % 3600, for the home α = 0
        return _normalized_degrees_from_tenths(-self._zero_offset)
