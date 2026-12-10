"""On-device check for the Elecfreaks PlanetX RainbowRing. Auto-repeats the LED lighting patterns.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the
active one. Comment any other ``-> /code.py`` line first.

Wire the PlanetX RainbowRing to GPIO interface port J2. Each cycle prints a header, then walks the
public calls. Watch the ring. The log line explain what should be visible on the ring right now.

1. Only pixel 0, in red. Note which lamp lights. That lamp is pixel 0.
2. Only the last pixel, in blue. Note that lamp.
3. The other public calls, in order: ``pixel_count``, ``fill``, ``brightness`` (read)
   and ``set_brightness``, ``clear``, ``hsl``, ``render_sequence`` (one
   color, then a color dict, then ``start``), a ``scroll_sequence`` that keeps
   moving until a ``fill`` cuts it off after 0.5 s, a ``scroll_sequence`` that
   keeps moving while ``set_brightness`` dims and restores it, then two more
   scrolls of 8 and 4 steps from pixel 0. The same ring is used for every cycle.

Colors come from the shared ``leds`` module, and each portion uses its own color, so the log line
and the lit ring can be matched at a glance: red, blue, yellow, white, ``hsl`` green, purple,
red-green-blue, orange, gold (cut off by magenta), pink, teal, cyan.
"""

import asyncio

import leds
from planetx import J2, PixelSequence, RainbowRing, hsl

_HOLD_S = 2


async def hold() -> None:
    """Leave the current frame up long enough to look at the ring."""
    await asyncio.sleep(_HOLD_S)


ring = RainbowRing(port=J2)


async def main() -> None:
    last = ring.pixel_count - 1
    cycle = 0
    while True:
        cycle += 1
        print(f"\n=== cycle {cycle} ===")

        print("1 set_pixel 0 only, red. Which lamp is lit? That lamp is pixel 0.")
        ring.set_pixel(0, leds.RED)
        await hold()
        ring.clear()

        print("2 set_pixel", last, "only, blue. That lamp is the last pixel.")
        ring.set_pixel(last, leds.BLUE)
        await hold()
        ring.clear()

        print("3 pixel_count", ring.pixel_count)

        print("3 fill yellow")
        ring.fill(leds.YELLOW)
        await hold()

        print("3 brightness", ring.brightness, "-> set_brightness(0.05), then back to 0.20")
        ring.set_brightness(0.05)
        await hold()
        ring.set_brightness(0.20)
        await hold()

        print("3 clear")
        ring.clear()
        await hold()

        print("3 fill white, then clear")
        ring.fill(leds.WHITE)
        await hold()
        ring.clear()
        await hold()

        print("3 fill hsl green")
        ring.fill(hsl(120, 100, 50))
        await hold()
        ring.clear()

        print("3 render_sequence #.#.#.#, purple")
        ring.render_sequence(PixelSequence("#.#.#.#", color=leds.PURPLE))
        await hold()

        print("3 render_sequence R G B")
        ring.render_sequence(
            PixelSequence(
                "R . G . B",
                color={"R": leds.RED, "G": leds.GREEN, "B": leds.BLUE},
            )
        )
        await hold()

        print("3 render_sequence start=6, orange: cell 0 on pixel 6; cell 2 is past the last pixel, not shown")
        ring.render_sequence(PixelSequence("#.#", color=leds.ORANGE), start=6)
        await hold()
        ring.clear()

        print("3 scroll_sequence, gold, keeps moving; fill magenta after 0.5 s cuts it off")
        scroll = asyncio.create_task(  # the scroll starts now; return value is a Task, not a Token.
            ring.scroll_sequence(PixelSequence("####", color=leds.GOLD), start=0, steps=8, interval_ms=150, loop=True)
        )
        await asyncio.sleep(0.5)  # the scroll keeps moving during this wait
        ring.fill(leds.MAGENTA)  # takes the ring, so the scroll is expired and returns
        token = await scroll  # the Task's result is the Token ``scroll_sequence`` returned
        cut_off = (token.was_completed is False) and (token.is_expired is True)
        print(
            "   was_completed",
            token.was_completed,
            "is_expired",
            token.is_expired,
            "OK" if cut_off else "MISMATCH",
            "(expected was_completed False, is_expired True)",
        )
        await hold()

        print("3 set_brightness during a scroll, pink: the scroll keeps moving, dims, then brightens")
        scroll = asyncio.create_task(
            ring.scroll_sequence(PixelSequence("####", color=leds.PINK), start=0, steps=16, interval_ms=150)
        )
        await asyncio.sleep(0.6)
        ring.set_brightness(0.05)  # does not take the ring, so the scroll goes on
        await asyncio.sleep(0.6)
        ring.set_brightness(0.20)
        token = await scroll
        runs_on = (token.was_completed is True) and (token.is_expired is False)
        print(
            "   was_completed",
            token.was_completed,
            "is_expired",
            token.is_expired,
            "OK" if runs_on else "MISMATCH",
            "(expected was_completed True, is_expired False; the scroll moved on while dimmed)",
        )
        await hold()

        print("3 scroll_sequence, clockwise, 8 steps from pixel 0, teal")
        token = await ring.scroll_sequence(PixelSequence("####", color=leds.TEAL), start=0, steps=8, interval_ms=150)
        print("   was_completed", token.was_completed, "is_expired", token.is_expired)

        print("3 scroll_sequence, clockwise, 4 steps from pixel 0, cyan")
        token = await ring.scroll_sequence(
            PixelSequence("#.#.#.#.#.#", color=leds.CYAN),
            start=0,
            steps=4,
            interval_ms=150,
        )
        print("   was_completed", token.was_completed, "is_expired", token.is_expired)
        print(f"cycle {cycle} complete")


asyncio.run(main())
