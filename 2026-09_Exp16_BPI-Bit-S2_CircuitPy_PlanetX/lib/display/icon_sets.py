"""The built-in icon sets ``Emojis`` (40 emojis) and ``Arrows`` (8 compass arrows) for the 5x5 matrix, e.g. ``Emojis.HEART``.

Each name is an ``Icon`` built once at import from the bulk ``EMOJIS`` / ``ARROWS`` bytes in ``icons.py``. The names are written out, not
set in a loop, so that an editor (which reads the code without running it) can offer them for completion and hovers. The slot number of each
name is its position in ``EMOJI_NAMES`` / ``ARROW_NAMES`` in ``icons.py``; the host test ``tests/test_display_core_host.py`` checks both
against each other, so a name added, removed or moved in ``icons.py`` must be changed here too. ``bytes`` slicing copies, so each ``Icon``
owns its own ``WIDTH``-byte block: the bulk arrays in ``icons.py`` exist to keep the slots in a fixed order, not to share bytes. Needs
``core`` (for ``Icon``), so it loads only on the board, like ``core``.
"""

from ._constants import WIDTH
from .core import Icon
from .icons import ARROWS, EMOJIS


def _icon(data: bytes, slot: int) -> Icon:
    """Return the Icon in slot ``slot`` of the bulk bytes ``data`` (``EMOJIS`` or ``ARROWS``)."""
    start = slot * WIDTH
    return Icon._from_columns(data[start : start + WIDTH])


class Emojis:
    """The built-in 5x5 emoji icons, for example ``HEART``. You can shorten your code by importing the class explicitly, then write the icon name after ``Emojis.``:
    ```
        from display import Emojis

        matrix.show_icon(Emojis.HEART, duration_ms=1000)
    ```
    Without the explicit ``from ... import``, you must write the package name in front: ``display.Emojis.HEART``."""

    HEART = _icon(EMOJIS, 0)
    SMALL_HEART = _icon(EMOJIS, 1)
    YES = _icon(EMOJIS, 2)
    NO = _icon(EMOJIS, 3)
    HAPPY = _icon(EMOJIS, 4)
    SAD = _icon(EMOJIS, 5)
    CONFUSED = _icon(EMOJIS, 6)
    ANGRY = _icon(EMOJIS, 7)
    ASLEEP = _icon(EMOJIS, 8)
    SURPRISED = _icon(EMOJIS, 9)
    SILLY = _icon(EMOJIS, 10)
    FABULOUS = _icon(EMOJIS, 11)
    MEH = _icon(EMOJIS, 12)
    TSHIRT = _icon(EMOJIS, 13)
    ROLLERSKATE = _icon(EMOJIS, 14)
    DUCK = _icon(EMOJIS, 15)
    HOUSE = _icon(EMOJIS, 16)
    TORTOISE = _icon(EMOJIS, 17)
    BUTTERFLY = _icon(EMOJIS, 18)
    STICK_FIGURE = _icon(EMOJIS, 19)
    GHOST = _icon(EMOJIS, 20)
    SWORD = _icon(EMOJIS, 21)
    GIRAFFE = _icon(EMOJIS, 22)
    SKULL = _icon(EMOJIS, 23)
    UMBRELLA = _icon(EMOJIS, 24)
    SNAKE = _icon(EMOJIS, 25)
    RABBIT = _icon(EMOJIS, 26)
    COW = _icon(EMOJIS, 27)
    QUARTER_NOTE = _icon(EMOJIS, 28)
    EIGHTH_NOTE = _icon(EMOJIS, 29)
    PITCHFORK = _icon(EMOJIS, 30)
    TARGET = _icon(EMOJIS, 31)
    TRIANGLE = _icon(EMOJIS, 32)
    LEFT_TRIANGLE = _icon(EMOJIS, 33)
    CHESSBOARD = _icon(EMOJIS, 34)
    DIAMOND = _icon(EMOJIS, 35)
    SMALL_DIAMOND = _icon(EMOJIS, 36)
    SQUARE = _icon(EMOJIS, 37)
    SMALL_SQUARE = _icon(EMOJIS, 38)
    SCISSORS = _icon(EMOJIS, 39)


class Arrows:
    """The eight compass arrows, for example ``NORTH``. You can shorten your code by importing the class explicitly, then write the arrow name after ``Arrows.``:
    ```
        from display import Arrows

        matrix.show_arrow(Arrows.NORTH, duration_ms=1000)
    ```
    Without the explicit ``from ... import``, you must write the package name in front: ``display.Arrows.NORTH``."""

    NORTH = _icon(ARROWS, 0)
    NORTH_EAST = _icon(ARROWS, 1)
    EAST = _icon(ARROWS, 2)
    SOUTH_EAST = _icon(ARROWS, 3)
    SOUTH = _icon(ARROWS, 4)
    SOUTH_WEST = _icon(ARROWS, 5)
    WEST = _icon(ARROWS, 6)
    NORTH_WEST = _icon(ARROWS, 7)
