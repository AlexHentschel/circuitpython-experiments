"""Nezha2 jack map (``Nezha2.J1``–``Nezha2.J4`` + shared ``Nezha2.I2C``): host-checkable without ``board`` / ``keypad``."""

from planetx.ports import I2CBus, Nezha2, Port, _S1_MASK, _S2_MASK
from planetx.button import PlanetXButtonSensor

import pytest


def test_a_port_holds_the_pins_it_is_given():
    """``Port`` and ``I2CBus`` store the pin objects they receive, and an analog pin only when one is given.

    - Covers: pins being looked up, reordered or dropped on the way in; an analog pin on a digital port.
    - How: labelled strings stand in for pins; an analog and a digital ``Port``, and an ``I2CBus``.
    """
    analog = Port("T1", ("pin1", "pin8"), analog_pin="pin1")
    digital = Port("T3", ("pin13", "pin14"))
    assert analog.pins == ("pin1", "pin8") and analog.analog_pin == "pin1"
    assert digital.pins == ("pin13", "pin14") and digital.analog_pin is None
    bus = I2CBus("pinSCL", "pinSDA")
    assert bus.pins == ("pinSCL", "pinSDA") and bus.frequency == 100000


def test_j_port_wiring_matches_nezha_then_goldfinger():
    """Jack pins follow the ElecFreaks order (P-numbers in the comments of ``Nezha2``); analog on J1 and J2 only.

    - Covers: swapped P13/P14, analog assigned to J3, or GPIO numbers used instead of the goldfinger pin names.
    - How: the test environment's stand-in ``board`` names pin ``IOn`` as the string ``"IOn"``; J1 is ``("IO1", "IO8")`` and so on.
    """
    assert Nezha2.J1.name == "J1" and Nezha2.J1.pins == ("IO1", "IO8") and Nezha2.J1.analog_pin == "IO1"
    assert Nezha2.J2.name == "J2" and Nezha2.J2.pins == ("IO2", "IO12") and Nezha2.J2.analog_pin == "IO2"
    assert Nezha2.J3.name == "J3" and Nezha2.J3.pins == ("IO13", "IO14") and Nezha2.J3.analog_pin is None
    assert Nezha2.J4.name == "J4" and Nezha2.J4.pins == ("IO15", "IO16") and Nezha2.J4.analog_pin is None


def test_i2c_bus_is_shared_p19_scl_p20_sda():
    """All Nezha2 IIC jacks are one bus: P19 = SCL, P20 = SDA.

    - Covers: treating IIC as four independent buses, or swapping SCL and SDA.
    - How: ``Nezha2.I2C.scl == "IO19"`` and ``sda == "IO20"`` (stand-in ``board``); instance of ``I2CBus``.
    """
    assert isinstance(Nezha2.I2C, I2CBus)
    assert Nezha2.I2C.name == "I2C"
    assert Nezha2.I2C.scl == "IO19"
    assert Nezha2.I2C.sda == "IO20"


def test_port_instances_are_port():
    """J1–J4 are ``Port`` objects, not raw tuples.

    - Covers: exporting bare pin tuples that drivers cannot share.
    - How: ``isinstance(Nezha2.J3, Port)``.
    """
    for jack in (Nezha2.J1, Nezha2.J2, Nezha2.J3, Nezha2.J4):
        assert isinstance(jack, Port)


def test_button_rejects_port_and_pins_together():
    """``port=`` and ``c_pin``/``d_pin`` together raise.

    - Covers: silently ignoring one of the two wiring sources.
    - How: dummy pins plus ``port=``; ``ValueError`` before any scanner is built.
    """
    with pytest.raises(ValueError, match="not both"):
        PlanetXButtonSensor(c_pin=object(), d_pin=object(), port=Nezha2.J3)


def test_claim_wire_uses_s1_s2_masks_and_claim_jack_takes_both():
    """Occupancy bits follow Token-style masks: S1 bit 0, S2 bit 1; ``claim_jack`` claims both.

    - Covers: claiming one wire blocking the other, or ``claim_jack`` leaving a wire free.
    - How: claim S1; S2 still claims; ``claim_jack`` then raises; ``release_jack`` frees both.
    """
    jack = Port("T4", ("pin15", "pin16"))
    jack.claim_wire(_S1_MASK)
    jack.claim_wire(_S2_MASK)
    with pytest.raises(ValueError, match="already in use"):
        jack.claim_jack()
    jack.release_wire(_S1_MASK)
    jack.claim_wire(_S1_MASK)
    jack.release_jack()
    jack.claim_jack()
    jack.release_jack()


def test_the_flat_port_names_are_gone_from_the_package():
    """The ports are reached through ``Nezha2`` only, so another expansion board could own its own set.

    - Covers: a port name left importable straight from ``planetx`` or ``planetx.ports``, beside ``Nezha2``.
    - How: none of ``J1``–``J4``, ``M1``–``M4``, ``I2C`` is an attribute of either module; ``Nezha2`` is exported.
    """
    import planetx
    import planetx.ports

    for name in ("J1", "J2", "J3", "J4", "M1", "M2", "M3", "M4", "I2C"):
        assert not hasattr(planetx, name) and not hasattr(planetx.ports, name)
        assert name not in planetx.__all__
        assert hasattr(Nezha2, name)
    assert "Nezha2" in planetx.__all__
