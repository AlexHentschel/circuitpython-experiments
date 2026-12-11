"""``CLOCKWISE`` and ``COUNTERCLOCKWISE``: the two directions shared by the PlanetX motor and the PlanetX LED strip and ring.

    from planetx import CLOCKWISE, COUNTERCLOCKWISE

``CLOCKWISE`` is ``+1`` and ``COUNTERCLOCKWISE`` is ``-1``, so a direction can be multiplied by a number of steps:
``3 * CLOCKWISE`` is 3 steps one way, and ``3 * COUNTERCLOCKWISE`` is 3 steps the other way.

Neither number is what the motor sends on its wire. ``planetx.motor`` translates a direction into the bytes the firmware expects.
"""

CLOCKWISE = 1
COUNTERCLOCKWISE = -1
