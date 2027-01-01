"""Hands-on smoke test for the Exp16 library stack (record B5). Copy to the board as /code.py; watch the serial log from the host.

Needs: ring on J2, onboard matrix, buttons A and B; the light sensor on J1 is optional. One person watches and presses.
Sequence (a serial line ``S,<name>,<verdict>,<detail>`` per step):

  1. Waits for button A (the start gate; the matrix shows a blinking A).
  2. Matrix: text OK in green, HEART in red, YES in green (1.5 s each). Ring: red, green, blue (1 s each), then off.
  3. Button B: the matrix shows a blinking B for 30 s; pressing it is the check.
  4. Light sensor: the matrix shows a blinking L for 10 s; cover the sensor with a finger for a few seconds of it, then uncover it. The lux readings are logged.
     The sensor's lowest reading is a floor of about 100 lx (covered: 96 to 112 lx), not 0 lx. PASS needs a reading at the floor and a rise above it.
  5. End: green YES if every check passed, otherwise red NO, for 3 s.
"""

import asyncio
import time

import display
import leds
from buttons import OnboardButtons
from display import Emojis
from planetx import Nezha2, PlanetXLightSensor, RainbowRing

d = display.display
d.set_brightness(0.10)
ring = RainbowRing(port=Nezha2.J2)
try:
    light = PlanetXLightSensor(port=Nezha2.J1)
except Exception as exc:  # noqa: BLE001  (a missing sensor is reported, not fatal)
    light = None
    print("S,light_init,INFO,%s: %s" % (type(exc).__name__, exc))

# The light sensor reads about 100 lx when covered (its floor). PASS: the lowest reading is at the floor and the highest is at least LIGHT_RISE_LX above it.
LIGHT_FLOOR_MAX_LX = 120
LIGHT_RISE_LX = 25

pressed = {"a": False, "b": False}
failed = []


def say(name, verdict, detail=""):
    print("S,%s,%s,%s" % (name, verdict, detail))
    if verdict == "FAIL":
        failed.append(name)


async def wait_for_press(key, letter, color, timeout_s):
    pressed[key] = False
    end = time.monotonic() + timeout_s
    while time.monotonic() < end and not pressed[key]:
        await d.show_string(letter, color, duration_ms=250)
        await asyncio.sleep_ms(250)
    return pressed[key]


async def main():
    buttons = OnboardButtons()
    buttons.button_a.on_pressed(lambda: pressed.__setitem__("a", True))
    buttons.button_b.on_pressed(lambda: pressed.__setitem__("b", True))
    runner = asyncio.create_task(buttons.run())
    print("SMOKE_BEGIN")
    say("start_gate", "INFO", "press A to start (waits up to 600 s)")
    if not await wait_for_press("a", "A", leds.CYAN, 600):
        say("button_a", "FAIL", "not pressed within 600 s")
        print("SMOKE_END")
        return
    say("button_a", "PASS", "pressed")

    say("matrix_text", "INFO", "OK green")
    await d.show_string("OK", leds.GREEN, duration_ms=1500)
    say("matrix_icon", "INFO", "HEART red")
    await d.show_icon(Emojis.HEART, leds.RED, duration_ms=1500)
    say("matrix_icon", "INFO", "YES green")
    await d.show_icon(Emojis.YES, leds.GREEN, duration_ms=1500)
    for name, color in (("red", leds.RED), ("green", leds.GREEN), ("blue", leds.BLUE)):
        say("ring", "INFO", name)
        ring.fill(color)
        await asyncio.sleep(1)
    ring.clear()

    if await wait_for_press("b", "B", leds.PURPLE, 30):
        say("button_b", "PASS", "pressed")
    else:
        say("button_b", "FAIL", "not pressed within 30 s")

    if light is None:
        say("light", "INFO", "no light sensor on J1")
    else:
        readings = []
        end = time.monotonic() + 10
        while time.monotonic() < end:
            await d.show_string("L", leds.WHITE, duration_ms=250)
            readings.append(light.lux())
        lo, hi = min(readings), max(readings)
        reached_floor = lo <= LIGHT_FLOOR_MAX_LX
        rose = hi - lo >= LIGHT_RISE_LX
        why = "" if reached_floor and rose else " (%s)" % ("not covered: the lowest reading is above the floor" if not reached_floor else "no rise above the floor: uncover it in brighter light")
        say("light", "PASS" if reached_floor and rose else "FAIL", "lux min %d max %d over %d readings%s: %s" % (lo, hi, len(readings), why, readings))

    if failed:
        await d.show_icon(Emojis.NO, leds.RED, duration_ms=3000)
    else:
        await d.show_icon(Emojis.YES, leds.GREEN, duration_ms=3000)
    say("summary", "PASS" if not failed else "FAIL", "failed: %s" % failed)
    print("SMOKE_END")
    runner.cancel()


asyncio.run(main())
