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
  ``M1``-``M4`` below name those connectors. They are not GPIO pins.

    PlanetX sensor  ━━RJ11-cable━━▶  Nezha2 port  ━━edge-connector━━▶  BPI-Bit-S2

Plug a sensor into a port, then refer to that same port by name in code:
```
    from planetx import Nezha2, PlanetXButtonSensor

    buttons = PlanetXButtonSensor(port=Nezha2.J3)
```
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
# The ``Nezha2`` definitions below apply both steps by hand: each ``Port`` and the ``I2C`` bus receives the ``board.IOn`` pin objects, and
# the comment beside it names the P-numbers.
#
# All Nezha2 IIC ports are **one** shared I2C bus (P19=SCL, P20=SDA). To
# control all four IIC interfaces on the Nezha2, you only need a single
# `I2CBus` object. `board` exists only on CircuitPython. In the test environment it is a stand-in whose pin ``IOn`` is the string ``"IOn"``, so
# ``Nezha2.J1``-``Nezha2.J4`` and ``Nezha2.I2C`` exist and tests can check the wiring by pin name.

from __future__ import annotations

import sys

try:  # CircuitPython provides ``micropython.const``; mpy-cross replaces the ``_NAME = const(...)`` names below by their values.
    from micropython import const
except ImportError:  # host tests

    def const(value):
        return value


# Each GPIO port on the Nezha has two signal wires (and the power and ground wires).
# ``Port`` already supports claiming an individual wire of a port, so two devices each needing only a single signal
# wire could be attached to a single Nezha port, e.g. via the ELECFREAKS PlanetX GPIO Adapter EF05052. This GPIO Adapter
# (technically, it's a breakout board) labels the two signal wires as S1 and S2. We are using the same notation here.
# Whether a device is using a specific signal wire can be stored in ``Port._claimed``, encoded into an int:
#   bit 0 (``_S1_MASK`` = 1): S1, first signal wire, ``pins[0]``; digital and analog-capable on J1 and J2
#   bit 1 (``_S2_MASK`` = 2): S2, second signal wire, ``pins[1]``; always digital
# Binary: ``_claimed`` ≡ … 0 0 [S2] [S1]. 0 means both wires free.
_S1_MASK = const(1)
"""Bit 0 of ``Port._claimed``: S1, the first signal wire (``Port.pins[0]``); digital and analog-capable on J1 and J2."""
_S2_MASK = const(2)
"""Bit 1 of ``Port._claimed``: S2, the second signal wire (``Port.pins[1]``); digital."""

if sys.implementation.name == "circuitpython":
    import board
    import busio
else:

    class _HostBoard:
        """Test environment stand-in for ``board``: every pin name, such as ``IO19``, is the string of that name."""

        def __getattr__(self, name):
            return name

    board = _HostBoard()
    # ``busio`` exists only on CircuitPython. In the test environment it is ``None``, and tests that need it replace it with a fake.
    busio = None

# Type hints only. ``typing`` does not exist on CircuitPython, so nothing after it in this block runs there.
try:
    import typing  # noqa: F401  (guard: raises ImportError on CircuitPython)
    from microcontroller import Pin
except ImportError:
    pass


class Port:
    """One Nezha2 GPIO interface port (an RJ11 socket): two signal wires, voltage and ground. We only care about the
    signal wires, which are two pins of the board.

    ``Nezha2.J1`` to ``Nezha2.J4`` are ready-made instances; their wiring comes from ElecFreaks' Nezha v2 documentation (see ``Nezha2``).
    You can also create your own port by naming its two signal pins: ``pins`` is ``(pin_a, pin_b)``, board pin objects such as
    ``(board.IO1, board.IO8)``. ``analog_pin`` is the analog-capable one of the two on J1 and J2, and ``None`` on J3 and J4.
    A second module on the same jack raises ``ValueError`` until the first object's ``deinit()``.
    """

    def __init__(self, name: str, pins: tuple[Pin, Pin], analog_pin: Pin | None = None) -> None:
        self.name = name
        self.pins = pins
        self.analog_pin = analog_pin
        self._claimed = 0  # occupancy bits: bit 0 = S1 (``pins[0]``), bit 1 = S2 (``pins[1]``); 0 when free
        # Maintainer: whole-jack drivers call ``claim_jack`` / ``release_jack`` (both bits).
        # A splitter can claim one wire with ``claim_wire(_S1_MASK)`` or ``claim_wire(_S2_MASK)``.

    def claim_wire(self, wire: int) -> None:
        """Claim the S1/S2 bits in ``wire`` (``_S1_MASK``, ``_S2_MASK``, or both). Raises ``ValueError`` if any of those bits is already claimed."""
        if self._claimed & wire:
            raise ValueError(f"{self.name} is already in use; call deinit() on that object first")
        self._claimed |= wire

    def release_wire(self, wire: int) -> None:
        """Free the S1/S2 bits in ``wire``. Bits that are already free stay free."""
        self._claimed &= ~wire

    def claim_jack(self) -> None:
        """Claim both signal wires of this jack. Raises ``ValueError`` if either wire is already claimed."""
        self.claim_wire(_S1_MASK | _S2_MASK)

    def release_jack(self) -> None:
        """Free both signal wires. Idempotent: a jack that is already free stays free. Never raises."""
        self.release_wire(_S1_MASK | _S2_MASK)


class MotorPort:
    """One Nezha2 motor connector, M1-M4.

    These are dedicated ports only for the PlanetX Smart Motors. ``number`` is the port number on the Nezha V2 board, where the motor is
    connected (expects 1 for M1 … 4 for M4). ``i2c`` is the I2C bus the board's motor controller sits on, and ``motor_controller_address``
    is the controller's address on that bus, so a motor object knows where to send its commands. A different expansion board may specify
    its own motor ports with its own bus and address. ``in_use`` is True while a ``PlanetXSmartMotor`` holds the port.
    ```
        from planetx import Nezha2, PlanetXSmartMotor

        motor = PlanetXSmartMotor(port=Nezha2.M4)
    ```
    """

    def __init__(self, name: str, number: int, i2c: I2CBus, motor_controller_address: int) -> None:
        self.name = name
        self.number = number
        self.i2c = i2c
        self.motor_controller_address = motor_controller_address
        self.in_use = False  # True while a ``PlanetXSmartMotor`` holds this port; ``PlanetXSmartMotor.deinit`` frees it


def _lock(bus) -> None:
    """Reserve ``bus`` for the caller. The caller releases it with ``bus.unlock()``.
    IMPORTANT CONVENTION: never keep the bus locked across an ``await``, so no other task can hold it while this task runs. A failed attempt means that
    other code broke this convention: it locked the bus and has not released it. Waiting could not help (nothing else runs while we wait), so this raises.
    """
    if not bus.try_lock():
        raise RuntimeError("the I2C bus is locked by other code; release it with unlock() before using the PlanetX modules")


class I2CBus:
    """An I2C bus: one clock wire (SCL) and one data wire (SDA) that many devices share. The expansion board that provides the bus says which
    board pins carry the two wires: ``scl`` and ``sda`` are board pin objects (``board.IO19`` and ``board.IO20`` on the Nezha2, see
    ``Nezha2.I2C``). ``frequency`` is the clock speed in Hz.

    ``Nezha2.I2C`` is the ready-made bus of the Nezha v2 board: every IIC port, and the motor controller, share it, so a sensor works the same
    in any of the four IIC ports. Every Nezha2 motor port refers to it as well. Pass it as ``port=`` to an I2C sensor, for example
    ``SomeSensor(port=Nezha2.I2C)`` (see ``planetx.i2c``).

    This is a low-level service object, which a student normally does not touch. Using it takes two steps. Creating the object only records the
    pins. ``init()`` then opens the CircuitPython bus (``busio.I2C``), and ``deinit()`` closes it again. Until the bus is open, ``bus`` is ``None``.
    Creating an ``I2CDevice`` on this bus, which every motor and I2C sensor does, calls ``init()`` for you. Calling ``init()`` again does nothing,
    so all motors and sensors share one open bus.

    ``scan()`` lists the addresses of the devices that answer on an open bus; the Nezha2's own motor controller always shows as ``0x10``:
    ```
        Nezha2.I2C.init()
        print([hex(address) for address in Nezha2.I2C.scan()])
    ```
    """

    name = "I2C"

    def __init__(self, scl: Pin, sda: Pin, frequency: int = 100000) -> None:
        self.scl = scl
        self.sda = sda
        self.frequency = frequency  # Hz
        self._bus = None

    @property
    def pins(self) -> tuple[Pin, Pin]:
        """``(scl, sda)`` in CircuitPython ``busio.I2C`` argument order."""
        return (self.scl, self.sda)

    @property
    def bus(self):
        """The one ``busio.I2C`` object for these pins, or ``None`` while the bus is not open (before ``init()``, or after ``deinit()``)."""
        return self._bus

    def init(self) -> None:
        """Open the bus on the two pins, unless it is open already."""
        if self._bus is None:
            assert busio is not None, "busio is CircuitPython-only; tests must replace ports.busio"
            self._bus = busio.I2C(self.scl, self.sda, frequency=self.frequency)

    def scan(self) -> list[int]:
        """The addresses of the devices that answer on this bus, as a list of integers. The bus has to be open (see ``init()``)."""
        bus = self._bus
        if bus is None:
            raise RuntimeError("the I2C bus is not open; call init() on it first")
        _lock(bus)
        try:
            return list(bus.scan())
        finally:
            bus.unlock()

    def deinit(self) -> None:
        """Close the bus and free the two pins. ``init()`` opens it again. Devices created earlier raise ``RuntimeError`` until then."""
        if self._bus is not None:
            self._bus.deinit()
            self._bus = None


class Nezha2:
    """The ElecFreaks Nezha2 (Nezha V2) expansion board: its jacks and its shared I2C bus, as ready-made objects. The class is only a
    namespace; you never create a ``Nezha2``.
    ```
        from planetx import Nezha2, PlanetXButtonSensor, PlanetXSmartMotor

        buttons = PlanetXButtonSensor(port=Nezha2.J3)
        motor = PlanetXSmartMotor(port=Nezha2.M4)
    ```
    ``J1`` to ``J4`` are the GPIO interface ports, ``M1`` to ``M4`` the motor connectors, and ``I2C`` the bus shared by all four IIC
    ports.
    """

    # Which micro:bit edge-connector ("goldfinger") pins the Nezha2 connects to each of its GPIO interface ports (a port has two signal wires):
    #   J1: P1, P8     J2: P2, P12     J3: P13, P14     J4: P15, P16
    # P1 and P2 are the analog-capable pins, so only J1 and J2 take analog sensors.
    # Source: the interface-pin image in the Nezha V2 wiki, section "Introduction to interface pins":
    #   https://wiki.elecfreaks.com/en/microbit/expansion-board/nezha-v2/#introduction-to-interface-pins
    # ElecFreaks' PlanetX_MicroPython drivers encodes also these pairs (``button.py``, ``enum.py``).
    #
    # Below, each port names its two board pins, and the comment beside it gives the same two P-numbers: ``board.IOn`` is the Goldfinger pin Pn on the BPI-Bit-S2.
    J1 = Port("J1", (board.IO1, board.IO8), analog_pin=board.IO1)  # P1, P8; P1 is analog
    J2 = Port("J2", (board.IO2, board.IO12), analog_pin=board.IO2)  # P2, P12; P2 is analog
    J3 = Port("J3", (board.IO13, board.IO14))  # P13, P14
    J4 = Port("J4", (board.IO15, board.IO16))  # P15, P16

    # The IIC ports and the motor controller are one I2C bus. Its wires run through the goldfinger to P19 (SCL) and P20 (SDA), which are
    # ``board.IO19`` / ``board.IO20`` (also ``board.SCL`` / ``board.SDA``) on the BPI-Bit-S2. Source: the Nezha V2 wiki's IIC figure.
    I2C = I2CBus(board.IO19, board.IO20)

    # The Nezha V2 motor controller answers at 7-bit I2C address 0x10 (source: ElecFreaks ``pxt-nezha2`` ``main.ts`` and ``Nezha_V2.py``; frame layout in ``planetx.motor``).
    _MOTOR_CONTROLLER_ADDRESS = 0x10
    M1 = MotorPort("M1", 1, I2C, _MOTOR_CONTROLLER_ADDRESS)
    M2 = MotorPort("M2", 2, I2C, _MOTOR_CONTROLLER_ADDRESS)
    M3 = MotorPort("M3", 3, I2C, _MOTOR_CONTROLLER_ADDRESS)
    M4 = MotorPort("M4", 4, I2C, _MOTOR_CONTROLLER_ADDRESS)


# Pin names used in this file (documentation only; the code uses the ``board.IOn`` names). Three numberings name the same physical pins:
#   Pn         the micro:bit edge-connector numbering (the "goldfinger" convention). Nezha2 wiring is documented in these numbers.
#   board.IOn  CircuitPython's name for goldfinger pin Pn on the BPI-Bit-S2. ``IOn`` is goldfinger Pn, NOT ESP32 GPIO n.
#   GPIOn      the pin of the ESP32-S2 chip that the BPI-Bit-S2 board wires to goldfinger pin Pn.
# This table is specific to the BPI-Bit-S2. It lists the pins this library uses:
#
#   goldfinger  board.IOn  ESP32-S2   used for
#   P1          IO1        GPIO1      J1, first wire (analog)
#   P8          IO8        GPIO8      J1, second wire
#   P2          IO2        GPIO2      J2, first wire (analog)
#   P12         IO12       GPIO21     J2, second wire
#   P13         IO13       GPIO36     J3, first wire
#   P14         IO14       GPIO37     J3, second wire
#   P15         IO15       GPIO35     J4, first wire
#   P16         IO16       GPIO34     J4, second wire
#   P19         IO19       GPIO16     I2C SCL (also ``board.SCL``)
#   P20         IO20       GPIO15     I2C SDA (also ``board.SDA``)
#
# Sources: Notes/bpi_bit_v2_goldfinger.jpg (goldfinger pin to ESP32-S2 IO) and CircuitPython's board definition
# https://github.com/adafruit/circuitpython/blob/main/ports/espressif/boards/bpi_bit_s2/pins.c (``board.IOn`` to GPIO).
