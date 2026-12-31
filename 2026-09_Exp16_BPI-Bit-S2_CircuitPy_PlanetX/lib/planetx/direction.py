"""``CLOCKWISE`` and ``COUNTERCLOCKWISE``: the two directions shared by the PlanetX motor and the PlanetX LED strip and ring.
```
    from planetx import CLOCKWISE, COUNTERCLOCKWISE
```
``CLOCKWISE`` is ``+1`` and ``COUNTERCLOCKWISE`` is ``-1``, so a direction can be multiplied by a number of steps:
``3 * CLOCKWISE`` is 3 steps one way, and ``3 * COUNTERCLOCKWISE`` is 3 steps the other way.

For the motor, ``CLOCKWISE`` is the way a clock hand turns when you look from the end of the shaft towards the motor,
that is, looking at the red disk with the white motor casing behind it (see ``planetx.motor``).
"""

CLOCKWISE = 1
COUNTERCLOCKWISE = -1
