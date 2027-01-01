"""Round-1 LED-matrix on-device test, Stage 1 (Tier 1 sync, broader).

Sync rendering only. This script does not import ``asyncio`` and does not
use the button modules.

Stage 0 tested ``render_filled``, ``clear``, ``set_pixel``, ``render_icon``
(``Emojis.HEART``), ``set_brightness``, ``set_rotation(90)``, and the
brightness-floor edge case. We assume that works, and use those calls here
as setup. This script adds the calls Stage 0 did not walk.

What runs:

  1. ``render_pattern`` — a green diamond from a grid string, written
     directly (no ``Image``).
  2. ``render_arrow(Arrows.NORTH)``.
  3. ``set_pixel`` then ``get_pixel`` at (2, 2). Serial prints ``[OK]``
     when the read-back matches ``MAGENTA``.
  4. ``render_icon(Emojis.HAPPY)`` at rotations 0, 90, 180, and 270.
  5. ``Icon(pattern)`` of a ring, then ``render_icon`` of that icon.
     ``Icon(pattern)`` decoded it; step 1 writes the grid directly.
  6. ``render_filled(colorwheel(hue))`` at hues 0, 85, and 170.
  7. ``render_string("A")`` — four columns, so one dark column on the right.
     The letter stays lit.
  8. ``render_string("7")`` — exactly ``WIDTH`` columns, no crop. Stays lit.
  9. ``render_string("HELLO")`` — wider than the screen. The window is a
     dark column, then the first ``L``. ``H``, ``E``, the second ``L``, and
     ``O`` are off the screen. Stays lit.
  10. ``render_string("")`` — a red fill goes blank and stays blank.
  11. ``render_number(42)`` — the extra lost column is on the right, and it stays lit.
      Stage 2's ``show_number(42)`` scrolls and ends blank.

Each cycle starts at rotation 0 and brightness 0.20 (the library default).
The sequence repeats so the script does not fall through to the REPL.
"""

import time

import display
import leds
from display import Emojis, Arrows

d = display.OnboardLedMatrix()

print("Stage 1: import display OK")

# Constants for steps 1 and 5 -- built once, not per-cycle, matching the
# module-level Emojis/Arrows singletons' own allocate-once pattern. Multiline
# triple-quoted form, one row per line, columns aligned -- matches
# bitmap_codec.py's own docstring convention; render_pattern/Image(pattern)
# ignore all whitespace, so this is purely for human readability.
_DIAMOND = """
. . # . .
. # # # .
# # # # #
. # # # .
. . # . .
"""
_RING_PATTERN = """
# # # # #
# . . . #
# . # . #
# . . . #
# # # # #
"""
_ring_icon = display.Icon(_RING_PATTERN)

cycle = 0
while True:
    cycle += 1
    # Each cycle starts at rotation 0 and brightness 0.20 (the library
    # default), independent of what the previous cycle left set.
    d.set_rotation(0)
    d.set_brightness(0.20)
    print(f"\n=== cycle {cycle} ===")

    # 1) render_pattern writes the grid string directly. No Image object.
    d.clear()
    d.render_pattern(_DIAMOND, leds.GREEN, start_col=0)
    print("1/11: render_pattern(diamond) -- direct grid string, green diamond")
    time.sleep(2)

    # 2) render_arrow(Arrows.NORTH). The arrow table is separate from icons.
    d.clear()
    d.render_arrow(Arrows.NORTH, leds.CYAN, start_col=0)
    print("2/11: render_arrow(Arrows.NORTH) -- arrow pointing up")
    time.sleep(2)

    # 3) set_pixel then get_pixel. [OK] means the read-back equals MAGENTA.
    d.clear()
    d.set_pixel(2, 2, leds.MAGENTA)
    _readback = d.get_pixel(2, 2)
    _match = "OK" if _readback == leds.MAGENTA else "MISMATCH"
    print(f"3/11: set_pixel(2,2,MAGENTA) -> get_pixel(2,2) = {_readback} [{_match}] -- center LED")
    time.sleep(2)

    # 4) Emojis.HAPPY at 0, 90, 180, and 270, then back to 0.
    #    Stage 0 used HEART at 0 and 90; we assume that path works.
    d.clear()
    for _deg in (0, 90, 180, 270):
        d.set_rotation(_deg)
        d.render_icon(Emojis.HAPPY, color=leds.YELLOW, start_col=0)
        print(f"4/11: render_icon(Emojis.HAPPY) at rotation {_deg}deg")
        time.sleep(1.5)
    d.set_rotation(0)

    # 5) The ring Icon was built once above. render_icon draws it.
    #    Icon(pattern) decoded it; step 1's render_pattern does not.
    d.clear()
    d.render_icon(_ring_icon, color=leds.ORANGE, start_col=0)
    print("5/11: Icon(ring pattern) + render_icon -- Icon decode path")
    time.sleep(2)

    # 6) colorwheel(hue) returns an RGB tuple; render_filled paints the matrix with it.
    #    Hues 0, 85, 170 are the wheel's red, green, and blue. Brightness is still 0.20.
    d.clear()
    for _hue, _name in ((0, "red"), (85, "green"), (170, "blue")):
        _c = display.colorwheel(_hue)
        d.render_filled(_c)
        print(f"6/11: render_filled(colorwheel({_hue})) -> {_c} -- solid {_name}, brightness 0.20")
        time.sleep(1.5)
    d.clear()
    print("6/11: colorwheel sweep done")

    # 7) "A" is 4 columns. The spare column is dark, on the right. Stays lit.
    d.clear()
    d.render_string("A", start_col=0)
    print("7/11: render_string('A') -- letter stays lit, dark column on the right")
    time.sleep(2)

    # 8) "7" is exactly WIDTH columns. No pad, no crop. Stays lit.
    d.clear()
    d.render_string("7", start_col=0)
    print("8/11: render_string('7') -- digit fills the screen and stays lit")
    time.sleep(2)

    # 9) "HELLO" is wider than the screen. The lit window is a dark column,
    #    then the first L. H, E, the second L, and O are off the screen.
    #    Stays lit.
    d.clear()
    d.render_string("HELLO", start_col=0)
    print("9/11: render_string('HELLO') -- dark column, then the first L")
    time.sleep(2)

    # 10) An empty string draws a blank screen and leaves it blank.
    d.render_filled(leds.RED)
    d.render_string("", start_col=0)
    print("10/11: fill display red and right away render_string('') -- red goes blank and stays blank")
    time.sleep(2)

    # 11) render_number(42) is render_string("42"). The extra lost column is
    #     on the right, and the number stays lit. Stage 2's show_number(42)
    #     scrolls and ends blank.
    d.clear()
    d.render_number(42, start_col=-3)
    print("11/11: render_number(42) -- cropped number stays lit")
    time.sleep(2)

    print("Cycle complete (Tier 1 sync only, no asyncio).")
    time.sleep(1)
