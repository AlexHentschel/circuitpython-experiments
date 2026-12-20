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

The whole sequence repeats every few seconds, so the motor can be connected after the
program started. If the motor is missing or fails, the error is printed and the next
cycle tries again. The loop has no exit; stop it with Ctrl-C or a reset.
"""

import time

import asyncio

import supervisor

from planetx import (
    CLOCKWISE,
    COUNTERCLOCKWISE,
    Nezha2,
    PlanetXLightSensor,
    RainbowRing,
    PlanetXSmartMotor,
)

_READINGS = 100
_PAUSE_MS = 0
_CYCLE_PAUSE_S = 5

time.sleep(5)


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


async def run_motor(motor: PlanetXSmartMotor) -> None:
    """Turn the motor 10° clockwise and back at a low speed, then print its angle."""
    await motor.turn(10, CLOCKWISE, speed=20)
    await motor.turn(10, COUNTERCLOCKWISE, speed=20)
    motor.stop()
    print("motor angle", await motor.angle())


async def main() -> None:
    light_sensor = PlanetXLightSensor(port=Nezha2.J1)
    ring = RainbowRing(port=Nezha2.J2)
    motor = None
    cycle = 0
    while True:
        cycle += 1
        print("cycle", cycle)
        time_lux(light_sensor)
        await time_average_lux(light_sensor)

        ring.fill((255, 150, 0))
        await asyncio.sleep(1)
        ring.clear()

        # The motor is created inside the loop, so it can be plugged in after the program started.
        # A failure is printed and the next cycle tries again.
        try:
            if motor is None:
                motor = PlanetXSmartMotor(port=Nezha2.M4)
            await run_motor(motor)
        except Exception as error:  # noqa: BLE001
            print("motor failed:", type(error).__name__, error)

        await asyncio.sleep(_CYCLE_PAUSE_S)


asyncio.run(main())
