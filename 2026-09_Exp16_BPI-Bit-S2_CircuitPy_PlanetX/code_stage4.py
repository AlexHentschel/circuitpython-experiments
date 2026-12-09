"""On-device smoke for the light sensor, rainbow ring, and smart motor.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the
active one. Comment any other ``-> /code.py`` line first. After the run, point
the manifest back at the previous script.

Wire the light sensor to J1, the rainbow ring to J2, and a smart motor to M4.

``lux()`` is synchronous. Each call reads once and does not wait, so the script
calls it directly, 100 times, and prints the last reading and the elapsed time.

``average_lux`` is asynchronous. One call reads 100 times, waits ``pause_ms``
between readings (here 0, which still lets other tasks have a turn), and
returns one lux number. The script awaits that call and prints the same way.

It then lights the ring yellow for a moment, and turns the motor 10° and back
at a low speed.
"""

import asyncio

import supervisor

from planetx import (
    CLOCKWISE,
    COUNTERCLOCKWISE,
    J1,
    J2,
    M4,
    PlanetXLightSensor,
    PlanetXRainbowRing,
    PlanetXSmartMotor,
)

_READINGS = 100
_PAUSE_MS = 0


def time_lux(light_sensor: PlanetXLightSensor) -> None:
    """Time ``_READINGS`` calls of ``lux()``. Each call reads once and does not wait."""
    started = supervisor.ticks_ms()
    reading = 0
    for _ in range(_READINGS):
        reading = light_sensor.lux()
    elapsed = supervisor.ticks_ms() - started
    print("lux", reading, "calls", _READINGS, "ms", elapsed)


async def time_average_lux(light_sensor: PlanetXLightSensor) -> None:
    """Time one ``average_lux`` of ``_READINGS`` readings, waiting ``_PAUSE_MS`` between them."""
    started = supervisor.ticks_ms()
    reading = await light_sensor.average_lux(measurements=_READINGS, pause_ms=_PAUSE_MS)
    elapsed = supervisor.ticks_ms() - started
    print("average_lux", reading, "readings", _READINGS, "pause_ms", _PAUSE_MS, "ms", elapsed)


async def main() -> None:
    light_sensor = PlanetXLightSensor(port=J1)
    time_lux(light_sensor)
    await time_average_lux(light_sensor)

    ring = PlanetXRainbowRing(port=J2)
    ring.fill((255, 150, 0))
    await asyncio.sleep(1)
    ring.clear()

    motor = PlanetXSmartMotor(port=M4)
    await motor.turn(10, CLOCKWISE, speed=20)
    await motor.turn(10, COUNTERCLOCKWISE, speed=20)
    motor.stop()
    print("motor angle", motor.angle())


asyncio.run(main())
