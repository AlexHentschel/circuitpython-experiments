"""On-device smoke for the light sensor, rainbow ring, and smart motor.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the
active one. Comment any other ``-> /code.py`` line first. After the run, point
the manifest back at the previous script.

Wire the light sensor to J1, the rainbow ring to J2, and a smart motor to M4.
The script prints how long 100 ``lux()`` calls take. Each call reads once.
It then lights the ring yellow for a moment, and turns the motor 10° and back at a low speed.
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


async def main() -> None:
    light_sensor = PlanetXLightSensor(port=J1)
    started = supervisor.ticks_ms()
    last = 0
    for _ in range(100):
        last = light_sensor.lux()
    elapsed = supervisor.ticks_ms() - started
    print("lux", last, "100 calls ms", elapsed)

    ring = PlanetXRainbowRing(port=J2)
    ring.fill((255, 150, 0))
    await asyncio.sleep(1)
    ring.off()

    motor = PlanetXSmartMotor(port=M4)
    await motor.turn(10, CLOCKWISE, speed=20)
    await motor.turn(10, COUNTERCLOCKWISE, speed=20)
    motor.stop()
    print("motor angle", motor.angle())


asyncio.run(main())
