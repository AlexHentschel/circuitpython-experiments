"""On-device check for the ElecFreaks PlanetX RainbowRing. Auto-repeats the LED lighting patterns.

``.vscode/cpfiles.txt`` copies this file to ``/code.py`` when its line is the
active one. Comment any other ``-> /code.py`` line first.

Wire the PlanetX RainbowRing to GPIO interface port J2. Each cycle prints a header, then walks the
public calls. Watch the ring. The log line explains what should be visible on the ring right now.

1. Only pixel 0, in red. Note which lamp lights. That lamp is pixel 0.
2. Only the last pixel, in blue. Note that lamp.
3. ``RainbowRing`` public calls, in order: ``pixel_count``, ``fill``, ``brightness`` (read)
   and ``set_brightness`` (also on a constant picture, dimmed in steps), ``clear``, ``hsl``, ``render_pattern`` (written directly from a string),
   ``render_sequence`` (specifying a set of colors via a ``color`` dict), ``show_sequence`` and
   ``show_pattern`` (each holds 3 s, then turns the ring off by itself, with ``start`` placing the picture).
4. Scrolling with ``scroll_sequence``: one that keeps moving until a ``fill`` cuts it off after 4.8 s (the loop
   restarts after 8 steps).
5. Rotating, clockwise and then counter-clockwise: a picture of eight colors goes once around the ring, first with
   ``rotate``, then with ``scroll_sequence`` of the picture written twice in a row (the "rotation similar to
   ``rotate``" example in the ``scroll_sequence`` docs), then with ``RainbowRing.scroll_rotate``, which does that in one
   call. All three should look the same to the human eye. Finally ``scroll_rotate(loop=True)`` turns until cut off.

The same RainbowRing is used for every cycle.

Color definitions are used from the shared ``leds`` module.
"""

import asyncio

import leds
from planetx import CLOCKWISE, COUNTERCLOCKWISE, Nezha2, PixelSequence, RainbowRing, hsl

_HOLD_S = 3

ring = RainbowRing(port=Nezha2.J2)


async def rotate_steps(steps: int, direction: int, duration_ms: int) -> None:
    """Rotate the colors on the ring by one pixel, ``steps`` times, waiting ``duration_ms`` milliseconds before each step.

    This function essentially emulates ``scroll_sequence`` for a rotation: ``ring.rotate`` is a plain call that moves the colors at once and
    does not wait, so the wait between the steps is done here. ``scroll_sequence`` does that by itself with its ``interval_ms`` parameter.
    One difference: a running ``scroll_sequence`` ends when another call (for example ``fill``) takes over the ring. This function does not
    notice that. It keeps going, and its next step rotates whatever colors are on the ring then. Only cancelling the task stops it.
    """
    for _ in range(steps):
        await asyncio.sleep(duration_ms / 1000)
        ring.rotate(direction)


async def main() -> None:
    last = ring.pixel_count - 1
    cycle = 0
    while True:
        cycle += 1
        print(f"\n=== cycle {cycle} ===")
        ring.clear()  # the previous cycle ends with a lit frame, and set_pixel below changes one pixel only

        print("1 set_pixel 0 only, red: LED with index 0 (next to cable socket)")
        ring.set_pixel(0, leds.RED)
        await asyncio.sleep(_HOLD_S)
        ring.clear()

        print("2 set_pixel", last, "only, blue. That pixel is one step counter-clockwise from the prior red pixel")
        ring.set_pixel(last, leds.BLUE)
        await asyncio.sleep(_HOLD_S)
        ring.clear()

        print("3 pixel_count", ring.pixel_count)

        print("3 fill yellow")
        ring.fill(leds.YELLOW)
        await asyncio.sleep(_HOLD_S)

        print("3 brightness", ring.brightness, "-> set_brightness(0.05), then back to 0.20")
        ring.set_brightness(0.05)
        await asyncio.sleep(_HOLD_S)
        ring.set_brightness(0.20)
        await asyncio.sleep(_HOLD_S)

        print("3 clear")
        ring.clear()
        await asyncio.sleep(1)

        print("3 fill white, then clear")
        ring.fill(leds.WHITE)
        await asyncio.sleep(2)
        ring.clear()
        await asyncio.sleep(1)

        print("3 fill hsl green")
        ring.fill(hsl(120, 100, 50))
        await asyncio.sleep(_HOLD_S)
        ring.clear()

        print('3 render_pattern "#.#.#.#", purple: the string is written directly, no PixelSequence is built')
        ring.render_pattern("#.#.#.#", leds.PURPLE)
        await asyncio.sleep(_HOLD_S)

        print("3 render_sequence R G B W")
        ring.render_sequence(
            PixelSequence(
                "R . G . B . W",
                color={"R": leds.RED, "G": leds.GREEN, "B": leds.BLUE, "W": leds.WHITE},
            )
        )
        await asyncio.sleep(_HOLD_S)

        print("3 show_sequence '#.#' on start=6, orange: cell 0 on pixel 6; cell 2 is past the last pixel, not shown. Held 3 s, then off")
        token = await ring.show_sequence(PixelSequence("#.#", color=leds.ORANGE), start=6, duration_ms=_HOLD_S * 1000)
        shown = (token.was_completed is True) and (token.is_expired is False)
        print("   was_completed", token.was_completed, "is_expired", token.is_expired, "OK" if shown else "MISMATCH", "(expected True, False)")
        await asyncio.sleep(1)  # the ring is dark here: nobody called clear()

        print("3 show_pattern 'Y.##.Y', yellow-green and gray, start=-1: the first cell falls before pixel 0 and is cut off. Held 3 s, then off")
        token = await ring.show_pattern("Y.##.Y", {"Y": leds.YELLOWGREEN, "#": leds.GRAY}, start=-1, duration_ms=_HOLD_S * 1000)
        shown = (token.was_completed is True) and (token.is_expired is False)
        print("   was_completed", token.was_completed, "is_expired", token.is_expired, "OK" if shown else "MISMATCH", "(expected True, False)")
        await asyncio.sleep(1)

        print("4 scroll_sequence '####', gold: start=0, steps=8, loop=True; operation 'fill' with magenta after 4.8 s cuts off the scroll")
        scroll = asyncio.create_task(  # the scroll starts now; return value is a Task, not a Token.
            ring.scroll_sequence(PixelSequence("####", color=leds.GOLD), start=0, steps=8, interval_ms=500, loop=True)
        )
        await asyncio.sleep(4.8)  # the scroll keeps moving during this wait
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
        await asyncio.sleep(_HOLD_S)

        print("3 set_brightness on a constant picture '##.##.##', light pink: dims in steps (0.05, 0.10, 0.15), then back to 0.20; twice")
        ring.render_pattern("##.##.##", leds.PINK)
        for _ in range(2):
            await asyncio.sleep(1)
            ring.set_brightness(0.05)
            await asyncio.sleep(1)
            ring.set_brightness(0.10)
            await asyncio.sleep(0.8)
            ring.set_brightness(0.15)
            await asyncio.sleep(0.8)
            ring.set_brightness(0.20)
        await asyncio.sleep(1)

        # rotate and scroll_sequence give the same frames. The picture goes once around the ring, one step every 0.5 s. For the scroll,
        # the picture is written twice in a row (see "rotation similar to rotate" in the scroll_sequence docs), and ``start`` picks the direction.
        n = ring.pixel_count
        picture = "A a B b C c D d"  # 8 cells for the 8 pixels of the ring, each in its own color
        color_codes = {
            "A": leds.RED,
            "a": leds.ORANGE,
            "B": leds.YELLOW,
            "b": leds.GREEN,
            "C": leds.CYAN,
            "c": leds.BLUE,
            "D": leds.PURPLE,
            "d": leds.DEEPPINK,
        }
        doubled = PixelSequence(picture + picture, color=color_codes)  # doubled pattern for scroll_sequence, to create the illusion of a continuous loop around the ring
        parsed = PixelSequence(picture, color=color_codes)  # parsed once; ``scroll_rotate`` needs only these 8 cells, not the doubled picture

        for name, direction, start in (("CLOCKWISE", CLOCKWISE, -n), ("COUNTERCLOCKWISE", COUNTERCLOCKWISE, 0)):
            print(f'5 rotate({name}) {n} times, one every 0.5 s, starting from the picture "{picture}"')
            ring.render_pattern(picture, color_codes)
            rotation = asyncio.create_task(rotate_steps(n, direction, 500))  # a Task, like the scrolls above
            await rotation
            await asyncio.sleep(_HOLD_S)
            ring.clear()
            await asyncio.sleep(0.8)

            print(f"5 scroll_sequence of the picture twice in a row, start={start}, {name}: same frames, same pace as the rotate above")
            token = await ring.scroll_sequence(doubled, start=start, steps=n, direction=direction, interval_ms=300)
            print("   was_completed", token.was_completed, "is_expired", token.is_expired)
            await asyncio.sleep(_HOLD_S)
            ring.clear()
            await asyncio.sleep(0.8)

            print(f"5 scroll_rotate({name}): the RainbowRing method that does all of the above in one call, same frames, same pace")
            token = await ring.scroll_rotate(parsed, direction=direction, interval_ms=100)
            print("   was_completed", token.was_completed, "is_expired", token.is_expired)
            await asyncio.sleep(_HOLD_S)
            ring.clear()
            await asyncio.sleep(2)

        print("5 scroll_rotate COUNTERCLOCKWISE with loop=True: keeps turning (no repeated frame) until clear() cuts it off after 8 s")
        turning = asyncio.create_task(ring.scroll_rotate(parsed, direction=COUNTERCLOCKWISE, interval_ms=150, loop=True))
        await asyncio.sleep(8)
        ring.clear()  # takes the ring, so the turning is expired and returns
        token = await turning
        cut_off = (token.was_completed is False) and (token.is_expired is True)
        print("   was_completed", token.was_completed, "is_expired", token.is_expired, "OK" if cut_off else "MISMATCH", "(expected False, True)")
        await asyncio.sleep(1)

        print(f"cycle {cycle} complete")


asyncio.run(main())
