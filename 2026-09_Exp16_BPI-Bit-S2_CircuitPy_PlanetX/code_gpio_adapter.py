"""On-device bench: which pad of the ELECFREAKS PlanetX GPIO Adapter (EF05052) follows which signal wire of a Nezha2 jack? A multimeter check by hand.

Copied to the board as ``/code.py`` (one write batch). ``Notes/hardware/EF05052_gpio-adapter.md`` says that the adapter's pad ``S1`` is the first
signal wire of a jack (``Port.pins[0]``) and ``S2`` the second (``Port.pins[1]``). A run of this script on J4 with a multimeter confirmed it (the
note has the readings). The script drives one wire of ``_PORT`` high or low and prints which wire it is, so that the multimeter shows which pad
follows: run it again for another jack or adapter. On J4 the wires are S1 = P15 = ``board.IO15`` and S2 = P16 = ``board.IO16`` (``Nezha2.J4``).

Wiring: the GPIO adapter alone on J4 (an RJ11 cable from the Nezha's J4 socket to the adapter; nothing plugged into the adapter's header pads), the
PlanetX button module (C and D) on J3, the Nezha switched on (it powers the button module). A and B are the board's own buttons.

  A  select S1 (``pins[0]``)         B  select S2 (``pins[1]``)
  C  the selected wire goes high     D  the selected wire goes low

At most one wire is high: selecting the other wire first puts the wire you leave low. Both wires are low at the start and when the program ends. The
5x5 display shows the number of the selected wire (1 or 2), cyan while the wire is low and red while it is high. The console prints a line for every
press, with both levels, so the serial log records what the multimeter should show.

Measure with the multimeter on DC volts (20 V range), black lead on a G pad of the adapter, red lead on the S1 pad and then on the S2 pad:

  state                      S1 pad          S2 pad
  start, both wires low      0 V             0 V
  S1 selected, after C       about 3.3 V     0 V
  S1 selected, after D       0 V             0 V
  S2 selected, after C       0 V             about 3.3 V

Also read a V pad (about 3.3 V when the Nezha is on) and the second G pad (0 V): the adapter's pad list (G, V, S1, S2, G, V) is a reseller's, not
ELECFREAKS'. If the table holds, the first wire of J4 is the S1 pad and the second wire the S2 pad. If the two pads follow the other wire, the labels
are swapped against the library's names. If neither pad follows, ``Nezha2.J4`` names the wrong pins or the adapter is wired differently.

Safety: keep the multimeter on volts, never on a current (A) range: there it is a short circuit across the pin. Do not connect the pads to each
other or to V or G. ``_PORT`` is the one place to change the jack: J1 and J2 work the same way, J3 holds the button module.
"""

import asyncio

import digitalio
import display
import leds

from buttons import OnboardButtons
from planetx import Nezha2, PlanetXButtonSensor

_PORT = Nezha2.J4  # the jack under test
_BUTTON_PORT = Nezha2.J3  # the button module (C and D)
_BRIGHTNESS = 0.10
_NAMES = ("S1", "S2")  # the adapter's names of the first and the second signal wire (``_PORT.pins[0]`` and ``_PORT.pins[1]``)


class PinBench:
    """The two signal wires of a jack as outputs, the selected wire, and the display."""

    def __init__(self, port, screen):
        self.port = port
        self.screen = screen
        self.selected = 0  # index into ``port.pins`` and ``_NAMES``
        self.wires = []
        for pin in port.pins:
            wire = digitalio.DigitalInOut(pin)
            wire.direction = digitalio.Direction.OUTPUT
            wire.value = False
            self.wires.append(wire)

    def levels(self):
        """``"S1 low, S2 high"``: the level of each wire."""
        return ", ".join(name + (" high" if wire.value else " low") for name, wire in zip(_NAMES, self.wires))

    def show(self):
        self.screen.render_number(self.selected + 1, leds.RED if self.wires[self.selected].value else leds.CYAN)

    def report(self, event):
        index = self.selected
        print(f"[gpio] {event}: {_NAMES[index]} ({self.port.name} pins[{index}] = {self.port.pins[index]}) is selected; {self.levels()}")

    def select(self, index):
        """Select the wire ``index`` (0 = S1, 1 = S2); the wire that was selected goes low."""
        if index != self.selected:
            self.wires[self.selected].value = False
            self.selected = index
        self.report("select")
        self.show()

    def set_level(self, high):
        self.wires[self.selected].value = high
        self.report("high" if high else "low")
        self.show()

    def deinit(self):
        """Both wires low, then released."""
        for wire in self.wires:
            wire.value = False
            wire.deinit()


def connect_buttons(bench, buttons_ab, buttons_cd):
    """A selects S1, B selects S2, C puts the selected wire high, D puts it low."""
    buttons_ab.button_a.on_pressed(lambda: bench.select(0))
    buttons_ab.button_b.on_pressed(lambda: bench.select(1))
    buttons_cd.button_c.on_pressed(lambda: bench.set_level(True))
    buttons_cd.button_d.on_pressed(lambda: bench.set_level(False))


async def main():
    screen = display.OnboardLedMatrix()
    screen.set_brightness(_BRIGHTNESS)
    print(f"Bench: the GPIO adapter on {_PORT.name}: {_NAMES[0]} = pins[0] = {_PORT.pins[0]}, {_NAMES[1]} = pins[1] = {_PORT.pins[1]}.")
    bench = PinBench(_PORT, screen)
    buttons_ab = OnboardButtons()
    buttons_cd = PlanetXButtonSensor(port=_BUTTON_PORT)
    connect_buttons(bench, buttons_ab, buttons_cd)
    print("[gpio] A selects S1, B selects S2, C puts the selected wire high, D puts it low; at most one wire is high. Both wires are low now.")
    bench.report("start")
    bench.show()
    try:
        await asyncio.gather(buttons_ab.run(), buttons_cd.run())
    finally:
        bench.deinit()


if __name__ == "__main__":
    asyncio.run(main())
