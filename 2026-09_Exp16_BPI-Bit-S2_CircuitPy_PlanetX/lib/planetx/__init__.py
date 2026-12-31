"""
ElecFreaks PlanetX sensors and the Nezha2 smart motor.

Each PlanetX module has its own class. When you create the object, you tell it with ``port=`` where the
module is plugged in: a GPIO interface port (``Nezha2.J1`` to ``Nezha2.J4``) or a motor port (``Nezha2.M1`` to ``Nezha2.M4``). After
that, you only call the object's methods; you do not name the port again:
```
    from planetx import Nezha2, RainbowRing

    ring = RainbowRing(port=Nezha2.J2)
    ring.fill((255, 150, 0))   # yellow
    ring.clear()
```
The other modules work the same way:
```
    from planetx import Nezha2
    from planetx import PlanetXButtonSensor, PlanetXCrashSensor, PlanetXLightSensor, PlanetXSmartMotor

    light = PlanetXLightSensor(port=Nezha2.J1)      # analog sensor: J1 or J2 only
    buttons = PlanetXButtonSensor(port=Nezha2.J3)
    crash = PlanetXCrashSensor(port=Nezha2.J4)
    motor = PlanetXSmartMotor(port=Nezha2.M4)
```
The ports belong to the board they are wired on: ``Nezha2.J1``-``Nezha2.J4``, ``Nezha2.M1``-``Nezha2.M4``, and the shared ``Nezha2.I2C`` bus
(class ``Nezha2`` in ``ports``). I2C sensors are built on ``I2CDevice(address, port=Nezha2.I2C)`` (see ``planetx.i2c``). Do not wrap Exp09 ``elecfreaks_planetx``.
"""

# Protocol sources (MicroPython / MakeCode — not drop-in CircuitPython):
# https://github.com/elecfreaks/PlanetX_MicroPython
# https://github.com/elecfreaks/EF_Produce_MicroPython
# https://github.com/elecfreaks/pxt-PlanetX
# https://github.com/elecfreaks/pxt-nezha2
# See the experiment README § Further reading.

from .button import PlanetXButtonSensor
from .crash import PlanetXCrashSensor
from .light import PlanetXLightSensor
from .direction import CLOCKWISE, COUNTERCLOCKWISE
from .i2c import I2CDevice
from .motor import (
    DEGREES,
    SECONDS,
    SHORTEST,
    TURNS,
    MotorError,
    PlanetXSmartMotor,
    Token,
)
from .neopixel import PixelSequence, PlanetXNeoPixel, RainbowRing, hsl
from .ports import I2CBus, MotorPort, Nezha2, Port

__all__ = [
    "PlanetXButtonSensor",
    "PlanetXLightSensor",
    "PixelSequence",
    "PlanetXNeoPixel",
    "RainbowRing",
    "PlanetXSmartMotor",
    "MotorError",
    "PlanetXCrashSensor",
    "Token",
    "hsl",
    "CLOCKWISE",
    "COUNTERCLOCKWISE",
    "SHORTEST",
    "DEGREES",
    "TURNS",
    "SECONDS",
    "Nezha2",
    "Port",
    "MotorPort",
    "I2CBus",
    "I2CDevice",
]
