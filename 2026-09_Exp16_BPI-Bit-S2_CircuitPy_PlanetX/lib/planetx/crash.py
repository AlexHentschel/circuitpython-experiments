"""PlanetX crash sensor: one switch on a Nezha2 GPIO interface port.

The switch is on the signal wire the Nezha2 board routes out from the microcontroller: P8 → J1, P12 → J2, P14 → J3, and P16 → J4.
Pressed means the contacts are closed.

    import asyncio
    from planetx import Nezha2, PlanetXCrashSensor

    def on_hit():
        print("hit")

    async def main():
        crash = PlanetXCrashSensor(port=Nezha2.J3)
        crash.on_pressed(on_hit)
        await crash.run()

    asyncio.run(main())
"""

from buttons import Button

from .ports import Port


class PlanetXCrashSensor(Button):
    """One PlanetX crash sensor.

    This is a ``Button``. Register ``on_pressed`` / ``on_released``, then
    ``await crash.run()`` (usually inside ``asyncio.gather`` with the rest
    of the program). ``port=`` selects the GPIO interface port; the sensor uses that port's
    second wire.
    """

    def __init__(self, *, port: Port) -> None:
        # Tests build a sensor with ``PlanetXCrashSensor._from_queue(queue)``, inherited from ``buttons``.
        # Second RJ11 wire. Same pin a button uses for one switch.
        super().__init__(port.pins[1])
