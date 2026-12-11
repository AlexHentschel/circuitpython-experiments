"""PlanetX sensors, connected through the Nezha2 expansion board.

Sensors plug into Nezha2, a small white box that the BPI-Bit-S2 plugs into
via its edge connector — BananaPi calls this connector the "goldfinger". The
individual pins on that connector are named after the BBC micro:bit standard
this board is shaped like: P0, P1, P2, ... P20 ("P" for "pin"). Nezha2 box
houses the RJ11 sockets that sensors and motors actually plug into:

- Four **GPIO interface ports**, J1-J4, on the right side.
- Four **IIC interface ports** (blue marking) on the left side — wired together
  internally as one shared bus, so a sensor works the same in any of the four.
- Four **motor connectors**, M1-M4 (red marking) at the bottom of the Nezha2.
  ``M1``–``M4`` below name those connectors. They are not GPIO pins.

    PlanetX sensor  ━━RJ11-cable━━▶  Nezha2 port  ━━edge connector━━▶  BPI-Bit-S2

Plug a sensor into a port, then refer to that same port by name in code:

    from planetx import Nezha2, PlanetXButtonSensor

    buttons = PlanetXButtonSensor(port=Nezha2.J3)

The ports are attributes of ``Nezha2`` (``Nezha2.J1`` to ``Nezha2.J4``, ``Nezha2.M1`` to ``Nezha2.M4``, ``Nezha2.I2C``), because
the wiring belongs to that expansion board. Another board that takes PlanetX modules would get its own class beside ``Nezha2``.

J1 and J2 accept analog sensors (yellow marking — e.g. light, sound) as well
as digital ones; J3 and J4 are digital-only (red marking).
"""

# --- Maintainer notes (not needed to use this module) ---
#
# Two-step translation, hard-coded for the BPI-Bit-S2 + Nezha2 pairing:
# 1. Nezha2 port -> P-number (the BBC micro:bit edge-connector standard;
#    ELECFREAKS' Nezha2 interface diagrams document Nezha2's own port wiring
#    in that same micro:bit namespace).
# 2. Same P-number -> BPI-Bit-S2 goldfinger pad -> `board.IOn`
#    (`Notes/bpi_bit_v2_goldfinger.jpg` — "goldfinger" is this board's own
#    implementation of that same edge-connector standard). `board.IOn` is
#    goldfinger Pn, **not** ESP32 GPIO n (`IO13` is GPIO36) — do not conflate
#    those two when extending this file.
#
# All Nezha2 IIC ports are **one** shared I2C bus (P19=SCL, P20=SDA). To
# control all four IIC interfaces on the Nezha2, you only need a single
# `I2CBus` object. `board` exists only on CircuitPython; in the test environment
# it is `None` and the constructors skip binding pins, so `Nezha2.J1`-`Nezha2.J4` and `Nezha2.I2C` still
# exist for tests that only check port wiring, not live pins.

from __future__ import annotations

import sys

if sys.implementation.name == "circuitpython":
    import board
else:
    board = None

# Type hints only. ``typing`` does not exist on CircuitPython, so nothing after it in this block runs there.
try:
    import typing  # noqa: F401  (guard: raises ImportError on CircuitPython)
    from microcontroller import Pin
except ImportError:
    pass


class Port:
    """One Nezha2 GPIO interface port (an RJ11 socket): two signal wires, voltage and ground. We only care about the
    signal wires, identified by their P-numbers on the micro:bit edge connector (wiring per
    ElecFreaks' Nezha v2 documentation; see module docstring).

    The wiring from a port to the edge connector is provided by ElecFreaks in their
    Nezha v2 documentation. ``Nezha2.J1`` to ``Nezha2.J4`` are ready-made instances. But you can also
    create your own instances by configuring the pair of signal wires: the parameter
    ``p_numbers`` has the format ``(p_a, p_b)`` where p_a, p_b are integers corresponding
    to the P-numbers in the ElecFreaks documentation. The parameter ``analog_p_number`` is
    the analog-capable P-number on J1/J2, or None on J3/J4.
    """

    def __init__(self, name: str, p_numbers: tuple[int, int], analog_p_number: int | None = None) -> None:
        # p_numbers = (p_a, p_b): P-numbers per ElecFreaks' Nezha v2 wiring (sources
        # at the ``Nezha2`` definitions below). analog_p_number: the analog-capable
        # P-number on J1/J2, None on J3/J4. Binds board.IO{n} for those numbers
        # as self.pins / self.analog_pin.
        self.name = name
        self.p_numbers = p_numbers
        self.analog_p_number = analog_p_number
        if board is None:
            # Test environment: ``board`` exists only on CircuitPython, which always provides it, so this
            # return is never taken on the device. Construction still succeeds so the module-level
            # ``Nezha2.J1``–``Nezha2.J4`` objects can exist; ``p_numbers``/``analog_p_number`` attrs remain; pin objects
            # stay unbound.
            return
        self.pins = (getattr(board, f"IO{p_numbers[0]}"), getattr(board, f"IO{p_numbers[1]}"))
        if analog_p_number is None:
            self.analog_pin = None
        else:
            self.analog_pin = getattr(board, f"IO{analog_p_number}")


class MotorPort:
    """One Nezha2 motor connector, M1–M4.

    These are not GPIO interface ports. ``index`` is the motor number the Nezha board
    expects (1 for M1 … 4 for M4).

        from planetx import Nezha2, PlanetXSmartMotor

        motor = PlanetXSmartMotor(port=Nezha2.M4)
    """

    def __init__(self, name: str, index: int) -> None:
        self.name = name
        self.index = index


class I2CBus:
    """Shared Nezha2 IIC bus: every I2C port is wired to the same SCL/SDA pair.

    ``Nezha2.I2C`` is the ready-made instance for the Nezha v2 board. Pass its ``pins``
    to build an I2C sensor's bus. Works the same regardless of which of the four IIC
    ports a sensor is plugged into.
    """

    name = "I2C"
    # P19 = SCL, P20 = SDA on the micro:bit edge connector (Nezha 202 IIC figure).
    p_number_scl = 19  # goldfinger P19 -> board.IO19 (SCL)
    p_number_sda = 20  # goldfinger P20 -> board.IO20 (SDA)

    def __init__(self) -> None:
        # Binds board.IO{n} for p_number_scl / p_number_sda as self.scl / self.sda.
        # On this firmware IO19 / IO20 are board.SCL / board.SDA.
        if board is None:
            # Test environment: ``board`` exists only on CircuitPython, which always provides it, so this
            # return is never taken on the device. Construction still succeeds so
            # ``Nezha2.I2C`` can exist; ``p_number_scl``/``p_number_sda`` class attrs remain;
            # ``scl`` / ``sda`` stay unbound.
            return
        self.scl = getattr(board, f"IO{self.p_number_scl}")
        self.sda = getattr(board, f"IO{self.p_number_sda}")

    @property
    def pins(self) -> tuple[Pin, Pin]:
        """``(scl, sda)`` in CircuitPython ``busio.I2C`` argument order."""
        return (self.scl, self.sda)


class Nezha2:
    """The ElecFreaks Nezha2 (Nezha V2) expansion board: its jacks and its shared I2C bus, as ready-made objects. The class is only a
    namespace; you never create a ``Nezha2``.

        from planetx import Nezha2, PlanetXButtonSensor, PlanetXSmartMotor

        buttons = PlanetXButtonSensor(port=Nezha2.J3)
        motor = PlanetXSmartMotor(port=Nezha2.M4)

    ``J1`` to ``J4`` are the GPIO interface ports, ``M1`` to ``M4`` the motor connectors, and ``I2C`` the bus shared by all four IIC
    ports.
    """

    # Mapping from the Nezha2 GPIO ports to their P-numbers on the micro:bit edge
    # connector (this board's "goldfinger" — see the module docstring). Sources
    # • Nezha V2 wiki page, section "Introduction to interface pins":
    #   https://wiki.elecfreaks.com/en/microbit/expansion-board/nezha-v2/#introduction-to-interface-pins
    # • ElecFreaks' own PlanetX_MicroPython driver hard-codes mapping
    #   J1=pin1/pin8, J2=pin2/pin12, J3=pin13/pin14, J4=pin15/pin16 in
    #   button.py's BUTTON.__init__ (commit 268740c):
    J1 = Port("J1", (1, 8), analog_p_number=1)
    J2 = Port("J2", (2, 12), analog_p_number=2)
    J3 = Port("J3", (13, 14))
    J4 = Port("J4", (15, 16))

    M1 = MotorPort("M1", 1)
    M2 = MotorPort("M2", 2)
    M3 = MotorPort("M3", 3)
    M4 = MotorPort("M4", 4)

    I2C = I2CBus()


# Goldfinger ESP32-S2 GPIO (documentation only; drivers use board.IOn / SCL / SDA):
# P1=GPIO1  P2=GPIO2  P8=GPIO8   P12=GPIO21
# P13=GPIO36 P14=GPIO37 P15=GPIO35 P16=GPIO34
# P19=GPIO16 (SCL)  P20=GPIO15 (SDA)
