"""Host check of ``code_gpio_adapter.py`` (the multimeter bench for the GPIO adapter's S1 and S2 pads): the two wires of J4 are outputs that start
low, C and D set the selected wire high and low, selecting the other wire first puts the one left low, the display and the console say which wire
is selected and its level, A to D are connected to those actions, and ``deinit`` leaves both wires low."""

import importlib.util
import pathlib
import sys
import types

import pytest

from planetx import Nezha2

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_CYAN = (0, 255, 255)
_RED = (255, 0, 0)


class _FakeWire:
    """A ``digitalio.DigitalInOut``: the pin, the direction, the level, and whether it was released."""

    def __init__(self, pin):
        self.pin = pin
        self.direction = None
        self.value = None
        self.released = False

    def deinit(self):
        self.released = True


class _Screen:
    def __init__(self):
        self.shown = []  # (number, color) of every ``render_number`` call

    def render_number(self, number, color):
        self.shown.append((number, color))


class _Switch:
    def __init__(self):
        self.handler = None

    def on_pressed(self, handler):
        self.handler = handler


def _load(monkeypatch):
    digitalio = types.SimpleNamespace(DigitalInOut=_FakeWire, Direction=types.SimpleNamespace(OUTPUT="output"))
    monkeypatch.setitem(sys.modules, "digitalio", digitalio)
    monkeypatch.setitem(sys.modules, "display", types.SimpleNamespace(OnboardLedMatrix=_Screen))
    monkeypatch.setitem(sys.modules, "leds", types.SimpleNamespace(CYAN=_CYAN, RED=_RED))
    spec = importlib.util.spec_from_file_location("code_gpio_adapter", _ROOT / "code_gpio_adapter.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ImportError as error:  # a board-only module the host cannot provide
        pytest.skip(f"code_gpio_adapter.py does not import on the host: {error}")
    return module


def _bench(monkeypatch):
    module = _load(monkeypatch)
    screen = _Screen()
    return module, module.PinBench(module._PORT, screen), screen


def test_the_jack_under_test_is_j4_and_its_two_wires_are_outputs_that_start_low(monkeypatch):
    module, bench, _ = _bench(monkeypatch)
    assert module._PORT is Nezha2.J4
    assert [wire.pin for wire in bench.wires] == ["IO15", "IO16"]  # S1 = P15, S2 = P16 (``Nezha2.J4.pins``)
    assert [wire.direction for wire in bench.wires] == ["output", "output"]
    assert [wire.value for wire in bench.wires] == [False, False]
    assert bench.selected == 0


def test_c_puts_the_selected_wire_high_and_d_puts_it_low_and_the_other_wire_stays_low(monkeypatch):
    _, bench, _ = _bench(monkeypatch)
    bench.set_level(True)
    assert [wire.value for wire in bench.wires] == [True, False]
    bench.set_level(False)
    assert [wire.value for wire in bench.wires] == [False, False]
    bench.select(1)
    bench.set_level(True)
    assert [wire.value for wire in bench.wires] == [False, True]


def test_selecting_the_other_wire_puts_the_wire_it_leaves_low(monkeypatch):
    _, bench, _ = _bench(monkeypatch)
    bench.set_level(True)  # S1 high
    bench.select(1)
    assert [wire.value for wire in bench.wires] == [False, False]
    bench.set_level(True)  # S2 high
    bench.select(0)
    assert [wire.value for wire in bench.wires] == [False, False]
    assert bench.selected == 0


def test_selecting_the_wire_that_is_already_selected_keeps_its_level(monkeypatch):
    _, bench, _ = _bench(monkeypatch)
    bench.set_level(True)
    bench.select(0)
    assert [wire.value for wire in bench.wires] == [True, False]


def test_the_display_shows_the_number_of_the_selected_wire_cyan_when_low_and_red_when_high(monkeypatch):
    _, bench, screen = _bench(monkeypatch)
    bench.select(0)
    bench.set_level(True)
    bench.set_level(False)
    bench.select(1)
    bench.set_level(True)
    assert screen.shown == [(1, _CYAN), (1, _RED), (1, _CYAN), (2, _CYAN), (2, _RED)]


def test_the_console_names_the_wire_the_pin_and_both_levels_for_every_press(monkeypatch, capsys):
    _, bench, _ = _bench(monkeypatch)
    bench.report("start")
    bench.set_level(True)
    bench.select(1)
    bench.set_level(True)
    bench.set_level(False)
    lines = capsys.readouterr().out.splitlines()
    assert lines == [
        "[gpio] start: S1 (J4 pins[0] = IO15) is selected; S1 low, S2 low",
        "[gpio] high: S1 (J4 pins[0] = IO15) is selected; S1 high, S2 low",
        "[gpio] select: S2 (J4 pins[1] = IO16) is selected; S1 low, S2 low",
        "[gpio] high: S2 (J4 pins[1] = IO16) is selected; S1 low, S2 high",
        "[gpio] low: S2 (J4 pins[1] = IO16) is selected; S1 low, S2 low",
    ]


def test_the_buttons_a_b_c_d_select_s1_select_s2_set_high_and_set_low(monkeypatch):
    module, bench, _ = _bench(monkeypatch)
    buttons_ab = types.SimpleNamespace(button_a=_Switch(), button_b=_Switch())
    buttons_cd = types.SimpleNamespace(button_c=_Switch(), button_d=_Switch())
    module.connect_buttons(bench, buttons_ab, buttons_cd)
    buttons_cd.button_c.handler()  # S1 selected at the start
    assert [wire.value for wire in bench.wires] == [True, False]
    buttons_ab.button_b.handler()  # S2: S1 goes low
    buttons_cd.button_c.handler()
    assert [wire.value for wire in bench.wires] == [False, True]
    buttons_cd.button_d.handler()
    assert [wire.value for wire in bench.wires] == [False, False]
    buttons_cd.button_c.handler()
    buttons_ab.button_a.handler()
    assert bench.selected == 0 and [wire.value for wire in bench.wires] == [False, False]


def test_deinit_leaves_both_wires_low_and_releases_them(monkeypatch):
    _, bench, _ = _bench(monkeypatch)
    bench.select(1)
    bench.set_level(True)
    bench.deinit()
    assert [wire.value for wire in bench.wires] == [False, False]
    assert [wire.released for wire in bench.wires] == [True, True]
