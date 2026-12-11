"""Nezha2 jack map (``Nezha2.J1``–``Nezha2.J4`` + shared ``Nezha2.I2C``): host-checkable without ``board`` / ``keypad``."""

import types

from planetx.ports import I2CBus, Nezha2, Port
from planetx.button import PlanetXButtonSensor

import pytest


def test_ports_without_board_are_pinless():
    """In the test environment ``board`` is ``None``: ``Nezha2.J1``–``Nezha2.J4`` and ``Nezha2.I2C`` exist but have no pin objects.

    - Covers: the module import failing off-device, or a pin attribute being set without ``board``.
    - How: ``Nezha2.J1`` has neither ``pins`` nor ``analog_pin``; ``Nezha2.I2C`` has no ``scl``. Wiring data is still there.
    """
    assert Nezha2.J1.p_numbers == (1, 8)
    assert not hasattr(Nezha2.J1, "pins") and not hasattr(Nezha2.J1, "analog_pin")
    assert Nezha2.I2C.p_number_scl == 19 and not hasattr(Nezha2.I2C, "scl")


def test_ports_bind_the_board_pins_when_board_is_present(monkeypatch):
    """With a ``board``, a ``Port`` binds ``board.IO{n}`` for its P-numbers, and ``I2CBus`` binds IO19 / IO20.

    - Covers: the on-device binding branch (untested while ``board`` was never available), analog pin on a
      digital port, or SCL/SDA swapped.
    - How: fake ``board`` with ``IO1`` … ``IO20`` as labelled strings; build a J1-like and a J3-like port.
    """
    board = types.SimpleNamespace(**{f"IO{n}": f"pin{n}" for n in (1, 8, 13, 14, 19, 20)})
    monkeypatch.setattr("planetx.ports.board", board)
    analog = Port("T1", (1, 8), analog_p_number=1)
    digital = Port("T3", (13, 14))
    assert analog.pins == ("pin1", "pin8") and analog.analog_pin == "pin1"
    assert digital.pins == ("pin13", "pin14") and digital.analog_pin is None
    assert I2CBus().pins == ("pin19", "pin20")


def test_j_port_p_numbers_match_nezha_then_goldfinger():
    """Jack P-numbers are ElecFreaks order, analog on J1/J2 only.

    - Covers: swapped P13/P14, analog assigned to J3, or GPIO numbers stored as P-numbers.
    - How: ``J1.p_numbers == (1, 8)`` … ``J3.p_numbers == (13, 14)``; analog_p_number only on J1/J2.
    """
    assert Nezha2.J1.name == "J1" and Nezha2.J1.p_numbers == (1, 8) and Nezha2.J1.analog_p_number == 1
    assert Nezha2.J2.name == "J2" and Nezha2.J2.p_numbers == (2, 12) and Nezha2.J2.analog_p_number == 2
    assert Nezha2.J3.name == "J3" and Nezha2.J3.p_numbers == (13, 14) and Nezha2.J3.analog_p_number is None
    assert Nezha2.J4.name == "J4" and Nezha2.J4.p_numbers == (15, 16) and Nezha2.J4.analog_p_number is None


def test_i2c_bus_is_shared_p19_scl_p20_sda():
    """All Nezha2 IIC jacks are one bus: P19 = SCL, P20 = SDA.

    - Covers: treating IIC as four independent buses, or swapping SCL/SDA P-numbers.
    - How: ``Nezha2.I2C.p_number_scl == 19`` and ``Nezha2.I2C.p_number_sda == 20``; instance of ``I2CBus``.
    """
    assert isinstance(Nezha2.I2C, I2CBus)
    assert Nezha2.I2C.name == "I2C"
    assert Nezha2.I2C.p_number_scl == 19
    assert Nezha2.I2C.p_number_sda == 20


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
