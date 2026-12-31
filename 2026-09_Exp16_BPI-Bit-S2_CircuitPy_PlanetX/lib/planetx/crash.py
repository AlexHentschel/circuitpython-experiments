"""PlanetX crash sensor: one switch on a Nezha2 GPIO interface port.

The switch is on the signal wire the Nezha2 board routes out from the microcontroller: P8 → J1, P12 → J2, P14 → J3, and P16 → J4.
Pressed means the contacts are closed.
```
    import asyncio
    from planetx import Nezha2, PlanetXCrashSensor

    def on_hit():
        print("hit")

    async def main():
        crash = PlanetXCrashSensor(port=Nezha2.J4)
        crash.on_pressed(on_hit)
        await crash.run()

    asyncio.run(main())
```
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

    _port: Port | None = None
    """GPIO jack this sensor claimed. ``None`` when it holds none: after ``deinit()``, or when construction never claimed a jack (fringe usage
    for testing). Button ``_state`` marks the switch deinitialized; ``_port`` only tracks the jack. REQUIREMENT: ``deinit()`` must leave ``_port``
    as ``None``, so a second ``deinit()`` does not call ``release_jack()`` on a jack a new sensor may already have claimed."""

    def __init__(self, *, port: Port) -> None:
        # Tests build a sensor with ``PlanetXCrashSensor._from_queue(queue)``, inherited from ``buttons``.
        # Second RJ11 wire. Same pin a button uses for one switch.
        if not isinstance(port, Port):
            raise ValueError("The crash sensor needs a GPIO port: J1 to J4.")
        port.claim_jack()
        try:
            super().__init__(port.pins[1])
            self._port = port
        except Exception:
            port.release_jack()
            raise

    def _deinit(self) -> None:
        """Releases the port currently occupied by this crash sensor (if any). Never raises."""
        super()._deinit()  # never raises (see ``_Switch._deinit`` documentation)
        if self._port is not None:
            self._port.release_jack()
            self._port = None
