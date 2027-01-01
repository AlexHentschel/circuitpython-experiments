"""Shared color names and the two-bit ``Token`` for the LED matrix and a PlanetX LED strip.

The matrix (``display``) and the strip (``planetx.neopixel``) both import this module.
The motor's token is a different class and stays in ``planetx.motor``.
"""

from __future__ import annotations

try:
    from micropython import const
except ImportError:  # host tests; CircuitPython always provides micropython.const

    def const(value):
        return value


# Type hints only — not loaded at runtime on device. See:
# https://learn.adafruit.com/creating-and-sharing-a-circuitpython-library/typing-information
# https://github.com/adafruit/Adafruit_CircuitPython_NTP/issues/18
try:
    from typing import TypeAlias

    # One ``(red, green, blue)`` color, each channel 0–255. ``ColorDict`` maps a pattern character to such a color.
    # Defined here, after the ``typing`` import, so that CircuitPython (no ``typing``) never evaluates ``tuple[...]``.
    RGBcolor: TypeAlias = tuple[int, int, int]
    ColorDict: TypeAlias = dict[str, RGBcolor]
except ImportError:
    pass


# ---------------------------------------------------------------------------
# Color constants -- Adafruit LED Animation standard + LED-tuned extras.
# One home for every color: the matrix library (``display``) and the PlanetX strip both use ``leds.RED``, ``leds.ORANGE`` and so on.
# ---------------------------------------------------------------------------
RED = (255, 0, 0)
YELLOW = (255, 150, 0)
ORANGE = (255, 40, 0)
GREEN = (0, 255, 0)
TEAL = (0, 255, 120)
CYAN = (0, 255, 255)
BLUE = (0, 0, 255)
PURPLE = (180, 0, 255)
MAGENTA = (255, 0, 20)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GOLD = (255, 222, 30)
PINK = (242, 90, 255)
AQUA = (50, 255, 255)
JADE = (0, 255, 40)
AMBER = (255, 100, 0)
OLD_LACE = (253, 245, 230)
RAINBOW = (RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE)

GRAY = (160, 160, 160)
DARKSLATEBLUE = (80, 0, 180)
YELLOWGREEN = (120, 230, 0)
DEEPPINK = (255, 0, 160)

OFF = BLACK


# ---------------------------------------------------------------------------
# Cancellation token. The two facts are bits in one small int (``_state``).
# ---------------------------------------------------------------------------
_EXPIRED_MASK = const(1)
_COMPLETED_MASK = const(2)


class Token:
    """Reports two facts about one display operation, such as a ``show_*``, ``scroll_*``, or ``hold`` call.
    An LED strip returns this same token from ``show_sequence`` and ``scroll_sequence``.

    ``Token.was_completed`` stays true once the call has run to its own end (a later operation taking over the display
    does not change it). ``Token.is_expired`` becomes true when a later display operation takes the display (no matter
    whether this call completed or was cancelled). After the ``await`` for a display operation returns, when
    ``Token.is_expired`` is False, the display is still as that operation left it.
    You can read ``Token.was_completed`` and ``Token.is_expired``, but not set them.

    The example below is for the display (LED matrix).
    ```
        token = await matrix.scroll_string("Hello", blank_edges=False)  # the scroll's last frame stays lit, with the text ending at the right display edge
        if token.was_completed and not token.is_expired:
            matrix.clear()
    ```
    ``clear()`` runs only when the scroll finished and that last frame is still up. Otherwise another display call has already
    overwritten the display, either during the scroll or after it finished.
    """

    # __slots__ = ("_state",)

    _state: int
    """Formally we use the trailing two bits of the integer ``_state`` to encode two boolean values ``COMPLETED`` and ``EXPIRED``;
    in binary representation:  _state ≡ … 0 0 0 [COMPLETED] [EXPIRED].
    State machine:
     - when a display operation successfully completes, it sets the COMPLETED bit of its own token to True, by calling ``Token._complete_unless_expired``.
       This should never happen if the display operation was already cancelled, i.e. the token expired. Therefore, ``_complete_unless_expired`` sets
       the COMPLETED bit to True, only if the EXPIRED bit is still clear. (Possible TODO: consider error in case the token is expired).
     - ``_acquire`` and the ``_ensure_*_and_acquire`` methods set the EXPIRED bit of the previous token always to True.
        (irrespective of whether the previous display operation was completed or not, thereby cancelling it if it is still ongoing).
    """

    def __init__(self) -> None:
        self._state = 0  # COMPLETED = EXPIRED ≡ False

    @property
    def was_completed(self) -> bool:
        """True once the display operation associated with this token has run to its own end. For a cancelled display operation,
        this remains False. Once it is True, a later operation taking over the display does not change it."""
        return (self._state & _COMPLETED_MASK) != 0

    @property
    def is_expired(self) -> bool:
        """True when a later operation has already taken control of the display, no matter whether the token's own operation was completed or
        cancelled. After the ``await`` for a display operation returns, False means the display is still as this call left it."""
        return (self._state & _EXPIRED_MASK) != 0

    def _expire(self) -> None:
        """Set the expired bit. A completed bit that is already set stays set. Idempotent."""
        self._state |= _EXPIRED_MASK

    def _complete_unless_expired(self) -> None:
        """Set the completed bit only when this Token's display operation was not already cancelled. A cancelled call already has the
        expired bit set and must stay ``was_completed`` false. Repeated calls are harmless."""
        if not (self._state & _EXPIRED_MASK):
            self._state |= _COMPLETED_MASK
