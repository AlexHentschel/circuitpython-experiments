"""Host checks for the light sensor, rainbow ring, smart motor, and crash sensor.

Does not import ``board``, ``neopixel``, ``analogio``, or ``display.core``. In the test environment the
driver modules' ``analogio``, ``neopixel`` and ``busio`` are ``None``; tests that need them replace them
with fakes via ``monkeypatch.setattr("planetx.<module>.<name>", fake)``.
"""

import ast
import asyncio
import colorsys
import pathlib
import re
import textwrap
import types

import pytest

from planetx import (
    CLOCKWISE,
    COUNTERCLOCKWISE,
    DEGREES,
    SHORTEST,
    Nezha2,
    PlanetXCrashSensor,
    PlanetXLightSensor,
    PlanetXNeoPixel,
    RainbowRing,
    PlanetXSmartMotor,
)
import planetx.motor
from planetx.ports import Port
from planetx.motor import (
    _ensure_valid_amount,
    _encode_direction_to_byte,
    _encode_path_to_byte,
    _fill,
    _firmware_tenths_from,
    _normalized_degrees_from_tenths,
    laps_per_sec,
)
from planetx.neopixel import (
    CLOCKWISE as SCROLL_CLOCKWISE,
    COUNTERCLOCKWISE as SCROLL_COUNTERCLOCKWISE,
    LEFT,
    RAINBOW_RING_PIXELS,
    RIGHT,
    PixelSequence,
    _sleep,
    hsl,
)
from buttons import Button
from leds import Token
from planetx.ports import MotorPort


class FakeEvent:
    def __init__(self, key_number, pressed):
        self.key_number = key_number
        self.pressed = pressed


class FakeEventQueue:
    def __init__(self):
        self._pending = []
        self.overflowed = False

    def send(self, event):
        self._pending.append(event)

    def get(self):
        if not self._pending:
            return None
        return self._pending.pop(0)


class FakeBus:
    """A stand-in for ``busio.I2C``: records the frames written and answers reads from ``reads``, then with ``default`` (zero bytes if None)."""

    def __init__(self, reads=None, default=None):
        self.writes = []
        self.reads = list(reads or [])
        self.default = default
        self.read_sizes = []
        self.locked = False

    def try_lock(self):
        self.locked = True
        return True

    def unlock(self):
        self.locked = False

    def writeto(self, address, buf):
        assert self.locked, "write without the lock"
        self.writes.append(bytes(buf))

    def readfrom_into(self, address, buf):
        assert self.locked, "read without the lock"
        self.read_sizes.append(len(buf))
        payload = self.reads.pop(0) if self.reads else (self.default or b"\x00\x00\x00\x00")
        for i in range(len(buf)):
            buf[i] = payload[i] if i < len(payload) else 0


@pytest.fixture
def motor_on(monkeypatch, sleep_ms_shim):
    """``motor_on(bus, port=Nezha2.M4, *, settle_s=0.004, poll_s=0.02)`` builds a real ``PlanetXSmartMotor`` whose I2C bus is ``bus``.

    Tests pass ``settle_s=0`` and ``poll_s=0`` so the waits do not run (a wait of 0 still yields once). With ``at_rest`` (the default) the
    motor counts as standing still and ``bus.writes`` starts empty (the construction's stop is dropped); ``at_rest=False`` keeps both. ``bus`` is what ``busio.I2C(...)`` returns,
    so the motor goes through the same ``Nezha2.I2C`` bus and motor controller object as on the board. The fixture installs ``asyncio.sleep_ms``
    (``sleep_ms_shim``), which the motor's reads and polls need on the host. ``tests/conftest.py`` frees the motor ports and drops the motor
    controller objects after each test.
    """

    def make(bus, port=Nezha2.M4, *, settle_s=0.004, poll_s=0.02, at_rest=True):
        monkeypatch.setattr("planetx.ports.busio", types.SimpleNamespace(I2C=lambda scl, sda, *, frequency: bus))
        monkeypatch.setattr(Nezha2.I2C, "_bus", None)
        motor = PlanetXSmartMotor(port=port)
        motor._settle_ms = round(settle_s * 1000)
        monkeypatch.setattr("planetx.motor._POLL_MS", int(poll_s * 1000))
        if at_rest:
            # The scripted reads of a test do not include the settle after construction: the shaft counts as standing still, and the stop that
            # the construction sent is taken off the record.
            motor._at_rest_from = planetx.motor._ticks_ms()  # at rest from now on
            del bus.writes[:]
        return motor

    return make


class FakePixels:
    def __init__(self, count=0):
        self.count = count
        self.brightness = 0.2
        self.colors = {}
        self.shows = 0
        self.filled = None
        self.history = []
        self.stores = []
        self.deinits = 0

    def deinit(self):
        self.deinits += 1

    def fill(self, color):
        self.filled = color
        self.colors = dict.fromkeys(range(self.count), color)

    def show(self):
        self.shows += 1
        self.history.append(dict(self.colors))

    def __getitem__(self, index):
        return self.colors.get(index, (0, 0, 0))

    def __setitem__(self, index, color):
        self.stores.append(index)
        self.colors[index] = color


class StubPort(Port):
    def __init__(self):
        super().__init__("stub", ("analog", "digital"), analog_pin="analog")


def _analog_port():
    """A fresh analog ``Port`` so occupancy of one light sensor does not leak into the next construction."""
    return Port("light", ("analog", "other"), analog_pin="analog")


def _tenths(degrees):
    return (degrees * 10).to_bytes(4, "little", signed=True)


def test_lux_curve_matches_makecode_points(monkeypatch):
    """Integer lux curve at the MakeCode anchors, through one measurement.

    - Covers: a 100-sample average inside the map, a float curve, or the MicroPython dark floor of 45.
    - How: ``lux()`` at raw values whose rescaled counts are 0, 100, 200, and 1023.
    """

    class AnalogIn:
        def __init__(self, pin):
            self.value = 0

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())

    def at(raw: int) -> int:
        light._adc.value = raw
        return light.lux()

    assert at(0) == 0
    assert at(6407) == 800
    assert at(12813) == 1600
    assert at(65535) == 14000


def test_u16_full_scale_is_1023_counts(monkeypatch):
    """Raw 0 is 0 lux, and raw 65535 is 14000 lux.

    - Covers: treating AnalogIn.value as already 0..1023.
    - How: ``lux()`` at 0 and 65535. The default ``lux()`` of a steady 65535 is also 14000.
    """

    class AnalogIn:
        value = 65535

        def __init__(self, pin):
            self.pin = pin

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    assert light.lux() == 14000
    light._adc.value = 0
    assert light.lux() == 0
    light._adc.value = 65535
    assert light.lux() == 14000


def test_u16_clamps_and_steps_at_65(monkeypatch):
    """Samples outside 0..65535 clamp, and the first rescaled step is raw 65.

    - Covers: a negative sample left below 0, 65536 left above full scale, or raw 64 already one step.
    - How: ``lux()``. ``-1`` and ``64`` are 0 lux, ``65536`` is 14000, ``65`` is 8.
    """

    class AnalogIn:
        def __init__(self, pin):
            self.value = 0

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())

    def at(raw: int) -> int:
        light._adc.value = raw
        return light.lux()

    assert at(-1) == 0
    assert at(65536) == 14000
    assert at(64) == 0
    assert at(65) == 8


def test_counts_to_lux_neighbors_the_split(monkeypatch):
    """Raw 12812 stays on the low map. The next raw value that reaches count 201 takes one high-map step.

    - Covers: the split at 200 applied one count early or one count late.
    - How: ``lux()`` at 12812 is 1592. At 12877 (count 201) it is 1615.
    """

    class AnalogIn:
        def __init__(self, pin):
            self.value = 0

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    light._adc.value = 12812
    assert light.lux() == 1592
    light._adc.value = 12877
    assert light.lux() == 1615


def test_lux_maps_raw_zero_the_split_and_midscale(monkeypatch):
    """``lux()`` follows one raw sample through both maps.

    - Covers: raw 0 not staying dark, the 199/200 count split off by one raw unit, or mid-scale 32768 on the wrong slope.
    - How: one fake ``AnalogIn``, and ``lux()`` so the call is a single sample. Raw 0 → 0, 12812 → 1592, 12813 → 1600, 32768 → 6285.
    """

    class AnalogIn:
        def __init__(self, pin):
            self.pin = pin
            self.value = 0

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    assert light.lux() == 0
    light._adc.value = 12812
    assert light.lux() == 1592
    light._adc.value = 12813
    assert light.lux() == 1600
    light._adc.value = 32768
    assert light.lux() == 6285


def test_lux_reads_once(monkeypatch):
    """``lux()`` reads one sample and converts it.

    - Covers: a default that still averages several readings.
    - How: a fake ``AnalogIn`` of 65535 counts the reads. One read, result 14000 lux.
    """
    reads = []

    class AnalogIn:
        def __init__(self, pin):
            pass

        @property
        def value(self):
            reads.append(1)
            return 65535

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    assert light.lux() == 14000
    assert len(reads) == 1


def test_lux_uses_only_the_current_reading(monkeypatch):
    """``lux()`` converts the one reading it takes, not an average with the next one.

    - Covers: averaging 0 and 65535 into 6285 inside ``lux()``.
    - How: the fake returns 0, then 65535. ``lux()`` is 0 and leaves 65535 unread.
    """

    class AnalogIn:
        def __init__(self, pin):
            self._samples = [0, 65535]

        @property
        def value(self):
            return self._samples.pop(0)

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    assert light.lux() == 0
    assert light._adc._samples == [65535]


@pytest.mark.asyncio
async def test_average_lux_waits_between_readings_and_converts_once(monkeypatch, sleep_ms_shim):
    """``average_lux`` waits between readings and converts the raw average once.

    - Covers: waiting after the last reading, or averaging the lux of each sample.
    - How: two samples, 0 then 65535, ``pause_ms=20``. One wait of 20. Result 6285, not 7000.
    """

    class AnalogIn:
        def __init__(self, pin):
            self._samples = [0, 65535]

        @property
        def value(self):
            return self._samples.pop(0)

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    assert await light.average_lux(2, pause_ms=20) == 6285
    assert sleep_ms_shim == [20]


@pytest.mark.asyncio
async def test_average_lux_rejects_a_bad_sample_count(monkeypatch, sleep_ms_shim):
    """``measurements`` is an integer of at least 1.

    - Covers: ``measurements=0``, a negative count, or ``True``.
    - How: a fake ``AnalogIn``. ``0`` and ``-1`` raise ``ValueError``. ``True`` raises ``TypeError``.
    """

    class AnalogIn:
        value = 0

        def __init__(self, pin):
            pass

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    with pytest.raises(ValueError, match="measurements"):
        await light.average_lux(0)
    with pytest.raises(ValueError, match="measurements"):
        await light.average_lux(-1)
    with pytest.raises(TypeError, match="measurements"):
        await light.average_lux(True)


@pytest.mark.asyncio
async def test_average_lux_rejects_a_bad_pause(monkeypatch):
    """``pause_ms`` is an integer of at least 0.

    - Covers: ``True`` or ``1.5`` accepted as a pause, or a negative pause waiting.
    - How: a fake ``AnalogIn``. ``True`` and ``1.5`` raise ``TypeError``. ``-1`` raises ``ValueError``. ``0`` returns.
    """

    class AnalogIn:
        value = 0

        def __init__(self, pin):
            pass

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    with pytest.raises(TypeError, match="pause_ms"):
        await light.average_lux(1, pause_ms=True)
    with pytest.raises(TypeError, match="pause_ms"):
        await light.average_lux(1, pause_ms=1.5)
    with pytest.raises(ValueError, match="pause_ms"):
        await light.average_lux(1, pause_ms=-1)
    assert await light.average_lux(1, pause_ms=0) == 0


@pytest.mark.parametrize("jack", [Nezha2.J3, Nezha2.J4])
def test_light_sensor_rejects_digital_jack(jack):
    """J3 and J4 have no analog wire.

    - Covers: constructing a light sensor on J3 or J4.
    - How: ``PlanetXLightSensor(port=jack)`` raises ``ValueError``.
    """
    with pytest.raises(ValueError, match="J1 or J2"):
        PlanetXLightSensor(port=jack)


@pytest.mark.parametrize("bad", [Nezha2.I2C, Nezha2.M1])
def test_light_sensor_rejects_non_gpio_port(bad):
    """I2C and motor ports are not analog GPIO jacks.

    - Covers: ``AttributeError`` on ``analog_pin`` for ``Nezha2.I2C`` or a motor port.
    - How: ``PlanetXLightSensor(port=bad)`` raises ``ValueError`` naming J1 or J2.
    """
    with pytest.raises(ValueError, match="J1 or J2"):
        PlanetXLightSensor(port=bad)


def test_light_sensor_second_object_on_same_jack_raises(monkeypatch):
    """A second light sensor on the same jack raises until the first is deinited.

    - Covers: two ``PlanetXLightSensor`` objects claiming J1.
    - How: first construct succeeds; second raises ``already in use``; after ``deinit`` a new one constructs.
    """
    class AnalogIn:
        def __init__(self, pin):
            self.value = 0

        def deinit(self):
            pass

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    first = PlanetXLightSensor(port=Nezha2.J1)
    with pytest.raises(ValueError, match="already in use"):
        PlanetXLightSensor(port=Nezha2.J1)
    first.deinit()
    second = PlanetXLightSensor(port=Nezha2.J1)
    second.deinit()


def test_light_deinit_frees_the_jack_even_if_adc_deinit_fails(monkeypatch):
    """A firmware error while shutting the light sensor down does not keep the jack claimed.

    - Covers: ``deinit`` leaving the GPIO jack blocked after ``AnalogIn.deinit`` raises.
    - How: the fake ``deinit`` raises ``OSError``; ``light.deinit()`` returns; a new sensor on the same port constructs.
    """

    class AnalogIn:
        def __init__(self, pin):
            self.value = 0

        def deinit(self):
            raise OSError("pin busy")

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    port = _analog_port()
    light = PlanetXLightSensor(port=port)
    light.deinit()
    second = PlanetXLightSensor(port=port)
    second.deinit()


@pytest.mark.parametrize("bad", [Nezha2.I2C, Nezha2.M1])
def test_ring_rejects_non_gpio_port(bad):
    """The rainbow ring needs a GPIO jack.

    - Covers: ``AttributeError`` on ``pins`` for I2C or a motor port.
    - How: ``RainbowRing(port=bad)`` raises ``ValueError`` naming J1 to J4.
    """
    with pytest.raises(ValueError, match="J1 to J4"):
        RainbowRing(port=bad)


def test_ring_uses_second_wire_and_eight_pixels(monkeypatch):
    """The ring's data pin is ``port.pins[1]`` and the length is 8.

    - Covers: using the analog wire, or a strip length other than 8.
    - How: stub port; ``_pin`` is the second entry; ``pixel_count == RAINBOW_RING_PIXELS == 8``.
    J2's second P-number is 12.
    """
    made = []

    class NeoPixel(FakePixels):
        def __init__(self, pin, count, *, brightness, auto_write):
            super().__init__(count)
            made.append(self)

    monkeypatch.setattr("planetx.neopixel.neopixel", types.SimpleNamespace(NeoPixel=NeoPixel))
    ring = RainbowRing(port=StubPort())
    pixels = made[0]
    assert ring._pin == "digital"
    assert ring.pixel_count == 8
    assert RAINBOW_RING_PIXELS == 8
    assert Nezha2.J2.pins[1] == "IO12"
    assert Nezha2.J1.pins[1] == "IO8"
    ring.fill((255, 150, 0))
    assert pixels.filled == (255, 150, 0)
    assert pixels.shows == 1
    ring.clear()
    assert pixels.filled == (0, 0, 0)


def test_light_sensor_reads_the_analog_pin(monkeypatch):
    """The sensor opens ``analogio.AnalogIn`` on the port's analog pin and releases it.

    - Covers: reading a pin other than the port's analog pin, or a missing ``deinit``.
    - How: fake ``analogio`` whose ``AnalogIn`` reports 65535; ``lux()`` is 14000; ``deinit()`` reaches the pin.
    """
    opened = []

    class AnalogIn:
        value = 65535
        deinited = False

        def __init__(self, pin):
            opened.append(self)
            self.pin = pin

        def deinit(self):
            self.deinited = True

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    assert opened[0].pin == "analog"
    assert light.lux() == 14000
    light.deinit()
    assert opened[0].deinited is True


def test_lux_after_deinit_raises(monkeypatch):
    """After ``deinit``, ``lux()`` has no analog pin left. A second ``deinit`` is harmless.

    - Covers: a reading after the pin was released, or a second ``deinit`` raising.
    - How: fake ``analogio``; ``deinit``; ``lux()`` raises ``AttributeError``; ``deinit`` again returns.
    """

    class AnalogIn:
        value = 0

        def __init__(self, pin):
            pass

        def deinit(self):
            pass

    monkeypatch.setattr("planetx.light.analogio", types.SimpleNamespace(AnalogIn=AnalogIn))
    light = PlanetXLightSensor(port=_analog_port())
    light.deinit()
    with pytest.raises(AttributeError):
        light.lux()
    light.deinit()


def test_ring_builds_the_firmware_neopixel_on_the_second_wire(monkeypatch):
    """The strip is a firmware ``NeoPixel`` on ``port.pins[1]``, 8 pixels, default brightness.

    - Covers: the real-hardware construction path, wrong wire, or auto-writing every pixel change.
    - How: fake ``neopixel`` module recording its constructor arguments.
    """
    seen = []

    class NeoPixel(FakePixels):
        def __init__(self, pin, count, *, brightness, auto_write):
            super().__init__(count)
            seen.append((pin, count, brightness, auto_write))

    monkeypatch.setattr("planetx.neopixel.neopixel", types.SimpleNamespace(NeoPixel=NeoPixel))
    RainbowRing(port=StubPort())
    assert seen == [("digital", RAINBOW_RING_PIXELS, 0.20, False)]


@pytest.mark.asyncio
async def test_unreplaced_hardware_modules_fail_with_a_clear_message():
    """In the test environment ``analogio``, ``neopixel`` and ``busio`` are ``None`` and say so when used.

    - Covers: a test that forgot its fake failing with ``'NoneType' has no attribute ...``.
    - How: no fakes; each constructor or first bus use raises ``AssertionError`` naming the missing replacement.
    """
    with pytest.raises(AssertionError, match="light.analogio"):
        PlanetXLightSensor(port=_analog_port())
    with pytest.raises(AssertionError, match="planetx.neopixel.neopixel"):
        RainbowRing(port=StubPort())
    with pytest.raises(AssertionError, match="ports.busio"):
        await PlanetXSmartMotor(port=Nezha2.M4).start(10, CLOCKWISE)


def test_hsl_primary_colors():
    """``hsl`` builds one RGB tuple. Red at hue 0, green at hue 120.

    - Covers: a strip-wide hue mode, or channels left in 0..100.
    - How: full saturation, luminosity 50.
    """
    assert hsl(0, 100, 50) == (255, 0, 0)
    assert hsl(120, 100, 50) == (0, 255, 0)


@pytest.mark.parametrize(
    ("hue", "expected"),
    [
        pytest.param(0, (255, 0, 0), id="0-red"),
        pytest.param(30, (255, 127, 0), id="30-orange"),
        pytest.param(60, (255, 255, 0), id="60-yellow"),
        pytest.param(90, (127, 255, 0), id="90"),
        pytest.param(120, (0, 255, 0), id="120-green"),
        pytest.param(150, (0, 255, 127), id="150"),
        pytest.param(180, (0, 255, 255), id="180-cyan"),
        pytest.param(210, (0, 127, 255), id="210"),
        pytest.param(240, (0, 0, 255), id="240-blue"),
        pytest.param(270, (127, 0, 255), id="270"),
        pytest.param(300, (255, 0, 255), id="300-magenta"),
        pytest.param(330, (255, 0, 127), id="330"),
        pytest.param(359, (255, 0, 5), id="359-last-before-wrap"),
    ],
)
def test_hsl_each_sector_at_its_edge_and_middle(hue, expected):
    """Each 60° sector of the hue circle puts the right channel first, at the sector edge and in its middle.

    - Covers: two channels swapped in one sector (the hue lands on the wrong color), or the rising/falling channel wrong
      inside a sector while the edges are right.
    - How: full saturation, luminosity 50. Edges are the six pure colors; middles have one channel at half (127, rounded
      down). Hue 359 is the last hue before the circle wraps back to red.
    """
    assert hsl(hue, 100, 50) == expected


def test_hsl_hue_wraps_and_saturation_and_luminosity_clamp():
    """Hue goes around the circle in both directions. Saturation and luminosity outside 0–100 act like the nearest end.

    - Covers: a hue of 360 or more, or a negative hue, falling off the sector table; an out-of-range saturation or
      luminosity producing channels outside 0–255.
    - How: hue 360 and 720 equal 0, hue -120 equals 240, hue 420 equals 60. Saturation 0 is gray at every hue;
      -10 equals 0 and 150 equals 100. Luminosity 0 is black and 100 is white at any saturation; -5 and 120 act the same.
      Luminosity 25 and 75 are the dark and light red in between.
    """
    assert hsl(360, 100, 50) == hsl(0, 100, 50)
    assert hsl(720, 100, 50) == hsl(0, 100, 50)
    assert hsl(-120, 100, 50) == hsl(240, 100, 50)
    assert hsl(420, 100, 50) == hsl(60, 100, 50)
    assert hsl(200, 0, 50) == (127, 127, 127)
    assert hsl(200, -10, 50) == hsl(200, 0, 50)
    assert hsl(200, 150, 50) == hsl(200, 100, 50)
    assert hsl(200, 100, 0) == (0, 0, 0)
    assert hsl(200, 100, 100) == (255, 255, 255)
    assert hsl(200, 100, -5) == (0, 0, 0)
    assert hsl(200, 100, 120) == (255, 255, 255)
    assert hsl(0, 100, 25) == (127, 0, 0)
    assert hsl(0, 100, 75) == (255, 127, 127)


def test_hsl_matches_the_standard_conversion_across_the_grid():
    """Across a grid of hues, saturations and luminosities, ``hsl`` stays within 6 of Python's ``colorsys``.

    - Covers: a formula slip that is right at the tested points but wrong in between, a channel outside 0–255,
      or a float channel.
    - How: ``colorsys.hls_to_rgb`` is an independent reference. ``hsl`` works in whole hundredths and rounds down,
      which costs at most about 5.4 counts; a wrong sector or channel is off by tens or hundreds.
    """
    for hue in range(0, 360, 7):
        for saturation in (0, 10, 25, 50, 75, 100):
            for luminosity in (0, 5, 25, 50, 75, 95, 100):
                got = hsl(hue, saturation, luminosity)
                reference = colorsys.hls_to_rgb(hue / 360, luminosity / 100, saturation / 100)
                for channel, ideal in zip(got, reference):
                    assert type(channel) is int
                    assert 0 <= channel <= 255
                    assert abs(channel - ideal * 255) < 6, (hue, saturation, luminosity, got)


def test_motor_ports_carry_their_numbers():
    """M1–M4 carry motor numbers 1–4 and are not jacks.

    - Covers: storing a GPIO pin on a motor port.
    - How: ``number`` and ``isinstance(..., MotorPort)``.
    """
    assert (Nezha2.M1.number, Nezha2.M2.number, Nezha2.M3.number, Nezha2.M4.number) == (1, 2, 3, 4)
    assert isinstance(Nezha2.M4, MotorPort)
    assert not hasattr(Nezha2.M4, "pins")


@pytest.mark.asyncio
async def test_directions_are_shared_and_the_motor_translates_them_to_wire_bytes(motor_on):
    """``CLOCKWISE`` and ``COUNTERCLOCKWISE`` are one pair for motor and strip. Only the motor turns them into wire bytes.

    - Covers: the strip and the motor disagreeing on the constants; a wire byte leaking out as the student constant.
    - How: the package, motor and strip modules expose the same objects (+1 / -1). ``_encode_direction_to_byte`` gives 1 and 2.
      ``SHORTEST``, 0, 2 and -2 raise ``ValueError``. A relative ``start`` writes the wire byte at ``[3]``.
    """
    import planetx.direction
    import planetx.motor
    import planetx.neopixel

    assert (CLOCKWISE, COUNTERCLOCKWISE) == (1, -1)
    assert planetx.motor.CLOCKWISE is planetx.neopixel.CLOCKWISE is planetx.direction.CLOCKWISE
    assert planetx.motor.COUNTERCLOCKWISE is planetx.neopixel.COUNTERCLOCKWISE is planetx.direction.COUNTERCLOCKWISE
    assert _encode_direction_to_byte(CLOCKWISE) == 1
    assert _encode_direction_to_byte(COUNTERCLOCKWISE) == 2
    for bad in (SHORTEST, 0, 2, -2):
        with pytest.raises(ValueError, match="direction"):
            _encode_direction_to_byte(bad)
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0)
    motor.start(10, COUNTERCLOCKWISE)
    assert bus.writes[-1][3] == 2


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "direction, first_read, second_read",
    [
        pytest.param(CLOCKWISE, 100, 190, id="clockwise-count-rises-90"),
        pytest.param(COUNTERCLOCKWISE, 100, 10, id="counterclockwise-count-falls-90"),
    ],
)
async def test_turn_counts_only_travel_in_the_asked_direction(direction, first_read, second_read, motor_on):
    """A turn of 100° in one direction is not finished after 90° in that direction.

    - Covers: ``turn`` waiting with the wrong direction's arithmetic, which reads 90° one way as 270° the other way.
    - How: the encoder moves 90° the asked way, then the first wait after that poll calls ``stop``. ``was_completed`` stays false.
    """
    bus = FakeBus(reads=[_tenths(first_read), _tenths(second_read)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0.007)

    async def sleep_ms(ms):
        if not bus.reads:  # both scripted reads are used: this is the wait after the poll that saw 90° (7 ms, or 0 when the end looks near)
            motor.stop()
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        token = await motor.turn(100, direction, speed=20)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert token.was_completed is False
    assert token.is_expired is True


def test_absolute_path_cw_is_not_relative_cw():
    """Clockwise on an absolute move is path byte 2, not 1.

    - Covers: copying the MicroPython absolute-move enum (CW=1).
    - How: ``_encode_path_to_byte(CLOCKWISE) == 2`` and ``_encode_path_to_byte(SHORTEST) == 1``.
    """
    assert _encode_path_to_byte(SHORTEST) == 1
    assert _encode_path_to_byte(CLOCKWISE) == 2
    assert _encode_path_to_byte(COUNTERCLOCKWISE) == 3
    buf = bytearray(8)
    _fill(buf, 4, 0, 0x5D, 0, _encode_path_to_byte(CLOCKWISE), 90)
    assert bytes(buf) == bytes([0xFF, 0xF9, 4, 0, 0x5D, 0, 2, 90])


def test_relative_move_frame_is_cw_then_degrees():
    """A 10° clockwise move is opcode 0x70, direction 1, mode degrees.

    - Covers: swapped direction, or mode numbering from the absolute command.
    - How: ``_fill`` of motor 4, dir 1, opcode 0x70, mode ``DEGREES``, value 10.
    """
    buf = bytearray(8)
    _fill(buf, 4, CLOCKWISE, 0x70, 0, DEGREES, 10)
    assert bytes(buf) == bytes([0xFF, 0xF9, 4, 1, 0x70, 0, DEGREES, 10])


def test_no_relative_angle_method():
    """Students read the angle from the zero mark with ``angle`` only.

    - Covers: a second ``relative_angle`` that repeats ``angle``.
    - How: the name is absent on the class.
    """
    assert not hasattr(PlanetXSmartMotor, "relative_angle")


@pytest.mark.asyncio
async def test_set_zero_shifts_the_zero_offset_without_encoder_opcode(motor_on):
    """``set_zero(45)`` on a resting motor shifts the offset without sending opcode 0x1D (and sends no stop or read when already at rest).

    - Covers: sending the firmware zero command from ``set_zero``.
    - How: ``set_zero(45)`` returns a completed, live token and sends no ``0x1D``.
    """
    bus = FakeBus(reads=[_tenths(55)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    token = await motor.set_zero(45)
    assert token.was_completed is True
    assert token.is_expired is False
    assert all(frame[4] != 0x1D for frame in bus.writes)


@pytest.mark.asyncio
async def test_set_zero_stops_a_running_move_and_expires_its_token(motor_on, sleep_ms_shim):
    """Both forms of ``set_zero`` with default ``stop_settle=True`` stop a running move, wait for stillness, expire the previous token, and
    return a completed token.

    - Covers: ``set_zero`` leaving a move running while the zero moves under it (a waiting ``go_to`` would then never end).
    - How: after ``start`` the token is current. ``set_zero(45)`` and then ``set_zero()`` (which reads 55°) each send ``0x5F``, settle,
      expire the token that was current before them, and return a completed token.
    """
    bus = FakeBus(default=_tenths(55))
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    first = motor.start(10, CLOCKWISE)
    z1 = await motor.set_zero(45)
    assert first.is_expired is True
    assert first.was_completed is False
    assert z1.was_completed is True and z1.is_expired is False
    assert 0x5F in [frame[4] for frame in bus.writes]
    second = motor.start(10, CLOCKWISE)
    writes_before = len(bus.writes)
    z2 = await motor.set_zero()
    assert second.is_expired is True
    assert z2.was_completed is True and z2.is_expired is False
    assert 0x5F in [frame[4] for frame in bus.writes[writes_before:]]


@pytest.mark.asyncio
async def test_set_zero_raises_after_deinit(motor_on):
    """``set_zero`` raises ``RuntimeError`` on a motor that was given back, in both forms.

    - Covers: a closed motor changing its zero.
    - How: ``deinit()``, then ``set_zero(45)`` and ``set_zero()`` raise (for both ``stop_settle=True`` and ``stop_settle=False``).
    """
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    motor.deinit()
    with pytest.raises(RuntimeError):
        await motor.set_zero(45)
    with pytest.raises(RuntimeError):
        await motor.set_zero()
    with pytest.raises(RuntimeError):
        await motor.set_zero(45, stop_settle=False)
    with pytest.raises(RuntimeError):
        await motor.set_zero(stop_settle=False)


def _move_of(bus):
    """The last relative move ``0x70`` written: (direction byte, whole degrees)."""
    frame = next(item for item in reversed(bus.writes) if item[4] == 0x70)
    assert frame[6] == 2  # DEGREES
    return frame[3], (frame[5] << 8) | frame[7]


@pytest.mark.asyncio
async def test_go_to_adds_the_zero_offset_to_the_motor_angle(motor_on):
    """``go_to(10)`` after ``set_zero(45)`` goes to motor angle 55, by a relative move from the angle read first.

    - Covers: ignoring the zero offset; sending the absolute move ``0x5D``, which has no speed.
    - How: the start read is 10°, so the move is 45° clockwise; the wait read reports 55°. No ``0x5D`` goes out.
    """
    bus = FakeBus(reads=[_raw_tenths(100), _raw_tenths(550)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    await motor.set_zero(45)
    token = await motor.go_to(10)
    assert _move_of(bus) == (1, 45)
    assert all(frame[4] != 0x5D for frame in bus.writes)
    assert token.was_completed is True
    assert token.is_expired is False
    motor.stop()
    assert token.was_completed is True
    assert token.is_expired is True


def _raw_tenths(tenths):
    return tenths.to_bytes(4, "little", signed=True)


async def test_angles_inside_the_motor_keep_tenths_and_round_only_in_angle(motor_on):
    """``set_zero()`` keeps the exact motor angle, so ``angle()`` rounds once, from tenths, and never from a rounded zero.

    - Covers: rounding the motor angle or the zero offset to whole degrees before they are subtracted.
    - How: ``set_zero()`` reads 55.5°. Then reads of 56.0°, 105.5°, 55.8° and 55.4° give 1°, 50°, 0° and 0° (the last is -0.1°, which wraps
      to 359.9° and rounds to 0).
    """
    reads = [555, 560, 1055, 558, 554]
    bus = FakeBus(reads=[_raw_tenths(count) for count in reads])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    await motor.set_zero()
    assert [await motor.angle() for _ in range(4)] == [1, 50, 0, 0]


@pytest.mark.asyncio
async def test_go_to_rounds_only_the_distance_and_waits_on_the_count_not_wrapped(motor_on, sleep_ms_shim):
    """``go_to`` sends the distance in whole degrees and waits on the motor's own count, several turns from its zero.

    - Covers: rounding the zero offset or the start; wrapping the count into one turn for the wait.
    - How: the zero offset is 55.5°, so ``go_to(10)`` is motor angle 65.5°. The start count is two turns and 10°, so the way is 55.5°
      clockwise and the frame carries 56. A reading 4° short does not end the wait (the margin is 3°); the reading at start + 56° does.
    """
    start = 2 * 3600 + 100
    bus = FakeBus(reads=[_raw_tenths(555), _raw_tenths(start), _raw_tenths(start + 520), _raw_tenths(start + 560)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    await motor.set_zero()
    token = await motor.go_to(10)
    assert _move_of(bus) == (1, 56)
    assert token.was_completed is True
    assert bus.reads == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("start", "angle", "direction", "move"),
    [
        (100, 350, SHORTEST, (2, 20)),  # 10° to 350°: 20° counterclockwise is the short way
        (100, 350, CLOCKWISE, (1, 340)),  # forced the long way round
        (3500, 10, SHORTEST, (1, 20)),  # 350° to 10° across the zero
        (3500, 10, COUNTERCLOCKWISE, (2, 340)),
        (-900, 0, SHORTEST, (1, 90)),  # a negative count: -90° is 270°
        (1000, 280, SHORTEST, (1, 180)),  # exactly half a turn goes clockwise
    ],
)
async def test_go_to_picks_the_way_and_its_direction(motor_on, sleep_ms_shim, start, angle, direction, move):
    """The way of ``go_to``: the short way, or the forced direction, also across the zero and from a negative count.

    - Covers: a wrong sign or a wrong wrap in the distance.
    - How: zero offset 0; the start read is ``start`` tenths; the wait read reports the end. The relative move carries ``move``.
    """
    sign = 1 if move[0] == 1 else -1
    bus = FakeBus(reads=[_raw_tenths(start), _raw_tenths(start + sign * move[1] * 10)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    token = await motor.go_to(angle, direction)
    assert _move_of(bus) == move
    assert token.was_completed is True


@pytest.mark.asyncio
async def test_go_to_sends_its_speed_before_the_move_and_full_speed_by_default(motor_on, sleep_ms_shim, monkeypatch):
    """``go_to`` sends the target speed ``0x77`` right before its move: the given speed, or 100 percent when none is given.

    - Covers: a ``go_to`` without its own speed running at the speed of an earlier command.
    - How: ``go_to(90, speed=30)`` and then ``go_to(0)``; the frame before each ``0x70`` is ``0x77`` with 270 and then 900. The scripted reads
      have no stillness to wait for, so the wait after an arrival is off.
    """
    monkeypatch.setattr("planetx.motor._ARRIVAL_SETTLE_MS", 0)
    bus = FakeBus(reads=[_raw_tenths(10), _raw_tenths(900), _raw_tenths(900), _raw_tenths(0), _raw_tenths(0)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    await motor.go_to(90, speed=30)
    await motor.go_to(0)
    limits = [(bus.writes[k - 1][5] << 8) | bus.writes[k - 1][7] for k, frame in enumerate(bus.writes) if frame[4] == 0x70]
    assert limits == [270, 900]
    assert all(bus.writes[k - 1][4] == 0x77 for k, frame in enumerate(bus.writes) if frame[4] == 0x70)


@pytest.mark.asyncio
async def test_go_to_at_the_angle_after_a_start_stops_settles_and_sends_no_move(motor_on, sleep_ms_shim):
    """After ``start`` the shaft may still turn: ``go_to`` stops it, waits until it stands still, and sends nothing more when it stands within
    half a degree of the angle.

    - Covers: a ``start`` that keeps running past ``go_to``; a relative move of 0 degrees (its effect on the board is not known).
    - How: ``start``, then ``go_to(45)`` with every read at 45.3°: one ``0x5F`` after the ``0x60``, no ``0x70``, and the token completes.
    """
    bus = FakeBus(default=_raw_tenths(453))
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    motor.start(10, CLOCKWISE)
    token = await motor.go_to(45)
    assert [frame[4] for frame in bus.writes if frame[4] not in (0x46, 0x47)] == [0x60, 0x5F]  # the commands, without the reads
    assert token.was_completed is True


@pytest.mark.asyncio
async def test_go_to_at_the_angle_with_the_shaft_at_rest_sends_nothing(motor_on, sleep_ms_shim):
    """A shaft at rest within half a degree of the angle: ``go_to`` reads once and completes, with no frame at all."""
    bus = FakeBus(reads=[_raw_tenths(453)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    token = await motor.go_to(45)
    assert bus.writes == [bytes([0xFF, 0xF9, 4, 0, 0x46, 0, 0xF5, 0])]
    assert token.was_completed is True


@pytest.mark.asyncio
async def test_turn_adds_up_steps_of_a_fraction_of_a_degree(motor_on, sleep_ms_shim):
    """``turn`` counts the distance in tenths, so steps of 0.4° add up.

    - Covers: rounding each reading to whole degrees before the steps are summed.
    - How: ``turn(10, CLOCKWISE)`` reads the start (0.4°; a start of exactly 0 would be read twice) and then every 0.4°. It is done when the sum
      plus the 3° accuracy reaches 10°, which is at 7.2° (the 18th step): 19 reads.
    """
    reads = [_raw_tenths(4 * k) for k in range(1, 41)]
    bus = FakeBus(reads=reads)
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    token = await motor.turn(10, CLOCKWISE)
    assert token.was_completed is True
    assert len(reads) - len(bus.reads) == 19


@pytest.mark.asyncio
async def test_stop_expires_start_token_with_one_stop_frame(motor_on):
    """``stop`` expires the token from ``start`` and writes opcode 0x5F once.

    - Covers: ``stop`` returning a token, or a waiter sending a second stop.
    - How: one 0x60 frame, then one 0x5F frame; the start token is expired.
    """
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M1, settle_s=0)
    token = motor.start(10, CLOCKWISE)
    assert token.is_expired is False
    assert token.was_completed is False
    assert bus.writes[-1][4] == 0x60
    assert bus.writes[-1][3] == CLOCKWISE
    assert bus.writes[-1][5] == 10
    motor.stop()
    assert token.is_expired is True
    assert token.was_completed is False
    assert bus.writes[-1][4] == 0x5F
    assert [frame[4] for frame in bus.writes] == [0x60, 0x5F]
    assert motor.stop() is None


@pytest.mark.asyncio
@pytest.mark.parametrize("speed", [1, 7])
async def test_a_speed_below_the_lowest_raises_and_sends_nothing(motor_on, speed):
    """The lowest speed is 8 percent: below it ``start`` often does not turn the shaft (hardware note C27). ``start``, ``turn``, ``go_to``
    and ``go_zero`` raise ``ValueError`` before anything is sent, and the running command keeps the motor."""
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    held = motor.start(10, CLOCKWISE)
    sent = len(bus.writes)
    with pytest.raises(ValueError, match="at least 8"):
        motor.start(speed, CLOCKWISE)
    with pytest.raises(ValueError, match="at least 8"):
        await motor.turn(90, CLOCKWISE, speed=speed)
    with pytest.raises(ValueError, match="at least 8"):
        await motor.go_to(90, speed=speed)
    with pytest.raises(ValueError, match="at least 8"):
        await motor.go_zero(speed=speed)
    assert len(bus.writes) == sent
    assert not held.is_expired


@pytest.mark.asyncio
async def test_start_and_the_moves_take_the_lowest_speed_but_not_0(motor_on):
    """``start(8)`` turns the shaft; a speed of 0 raises in ``start`` (``stop()`` stops the shaft), ``turn`` and ``go_to`` (a move at speed 0 would never arrive)."""
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    motor.start(8, CLOCKWISE)
    assert bus.writes[-1][5] == 8
    with pytest.raises(ValueError, match="at least 8"):
        motor.start(0, CLOCKWISE)
    with pytest.raises(ValueError, match="at least 8"):
        await motor.turn(90, CLOCKWISE, speed=0)
    with pytest.raises(ValueError, match="at least 8"):
        await motor.go_to(90, speed=0)


def test_motor_speed_must_be_an_integer(motor_on):
    """``True`` and ``1.5`` are not speeds.

    - Covers: ``bool`` passing as speed 1, or a float being truncated.
    - How: a running ``start``; ``start(True)`` and ``start(1.5)`` raise ``TypeError``; no new frame; the start stays current.
    """
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    held = motor.start(10, CLOCKWISE)
    sent = len(bus.writes)
    with pytest.raises(TypeError, match="integer"):
        motor.start(True, CLOCKWISE)
    with pytest.raises(TypeError, match="integer"):
        motor.start(1.5, CLOCKWISE)
    assert len(bus.writes) == sent
    assert not held.is_expired


@pytest.mark.asyncio
async def test_bad_argument_does_not_take_the_motor(motor_on):
    """A rejected argument leaves the running command and sends nothing new.

    - Covers: claiming the motor, then raising, so a waiting move is told someone took over.
    - How: one ``start``. Bad speed, direction, amount, angle, and ``degrees`` raise.
      The start token stays current. The only frame is still the ``0x60``.
    """
    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0)
    held = motor.start(10, CLOCKWISE)
    with pytest.raises(ValueError, match="speed"):
        motor.start(-1, CLOCKWISE)
    with pytest.raises(ValueError, match="direction"):
        motor.start(10, 9)
    with pytest.raises(ValueError, match="speed"):
        await motor.turn(10, CLOCKWISE, speed=101)
    with pytest.raises(TypeError):
        await motor.turn(1.5, CLOCKWISE)
    with pytest.raises(ValueError, match="amount"):
        await motor.turn(65536, CLOCKWISE)
    with pytest.raises(ValueError, match="direction"):
        await motor.go_to(10, direction=9, speed=40)
    with pytest.raises(TypeError):
        await motor.go_to("north")
    with pytest.raises(ValueError, match="direction"):
        await motor.go_zero(direction=9)
    with pytest.raises(TypeError):
        await motor.set_zero("x")
    with pytest.raises(TypeError):
        await motor.set_zero(True)
    with pytest.raises(TypeError):
        await motor.set_zero(stop_settle=1)
    assert held.is_expired is False
    assert held.was_completed is False
    assert [frame[4] for frame in bus.writes] == [0x60]


def test_turn_amount_must_fit_the_two_bytes_of_the_frame():
    """``amount`` runs from 0 to 65535: a bigger number cannot be sent, and a wrong type or a negative number is rejected too.

    - Covers: ``turn`` sending a frame whose amount differs from the amount the wait expects (a 65536 degree turn would
      be sent as 0 and then waited for until another command takes the motor).
    - How: ``_ensure_valid_amount`` accepts 0 and 65535, raises ``ValueError`` for -1 and 65536, and ``TypeError`` for ``True`` and 1.5.
    """
    _ensure_valid_amount(0)
    _ensure_valid_amount(65535)
    for bad in (-1, 65536):
        with pytest.raises(ValueError, match="amount must be in the range 0 to 65535"):
            _ensure_valid_amount(bad)
    for bad in (True, 1.5):
        with pytest.raises(TypeError):
            _ensure_valid_amount(bad)


@pytest.mark.asyncio
async def test_stop_during_turn_leaves_was_completed_false(motor_on):
    """``stop`` during ``turn`` expires that token and does not mark it finished.

    - Covers: a cut-off move reporting ``was_completed``.
    - How: the first wait between two polls calls ``stop``. The shaft read stays at 0° (a zero angle is read twice, so two replies are queued).
    """
    bus = FakeBus(reads=[_tenths(0), _tenths(0)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0.007)

    async def sleep_ms(ms):
        if ms == 7:  # the wait between two polls; the waits inside the reads (0 ms) stay untouched
            motor.stop()
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        token = await motor.turn(90, CLOCKWISE, speed=20)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert token.is_expired is True
    assert token.was_completed is False
    assert 0x5F in [frame[4] for frame in bus.writes]


@pytest.mark.asyncio
async def test_a_clock_jump_does_not_finish_a_position_turn(monkeypatch, motor_on):
    """A position ``turn`` does not finish because the clock jumped. It ends when another command takes the motor.

    - Covers: a host deadline that marks the token completed without arrival.
    - How: the library's clock (``_ticks_ms``) jumps 10 s on the first wait between two polls, and that wait calls ``stop``. The encoder stays at 0°.
    """
    import planetx.motor as motor_module

    jump_ms = {"t": 0}
    real_ticks = motor_module._ticks_ms
    monkeypatch.setattr(motor_module, "_ticks_ms", lambda: (real_ticks() + jump_ms["t"]) & motor_module._TICKS_MASK)

    bus = FakeBus()
    motor = motor_on(bus, Nezha2.M4, settle_s=0, poll_s=0.007)

    async def sleep_ms(ms):
        if ms == 7:  # the wait between two polls; the waits inside the reads (0 ms) stay untouched
            jump_ms["t"] += 10_000
            motor.stop()
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        token = await motor.turn(30, CLOCKWISE, speed=10)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert token.was_completed is False
    assert token.is_expired is True


async def test_speed_reads_two_bytes_and_angle_reads_four(motor_on):
    """``speed`` reads the 2-byte reply. ``angle`` reads the 4-byte reply.

    - Covers: both reads using a 4-byte buffer.
    - How: raw 360 is 1.0 laps/s. The following angle read is 12°.
    """
    bus = FakeBus(reads=[(360).to_bytes(2, "little"), (360).to_bytes(2, "little"), _tenths(12)])
    motor = motor_on(bus, Nezha2.M4, settle_s=0)
    assert await motor.angular_velocity() == 360
    assert await motor.speed() == pytest.approx(1.0)
    assert await motor.angle() == 12
    assert bus.read_sizes == [2, 2, 4]


async def test_motor_count_tenths_is_the_signed_unwrapped_count_and_set_zero_does_not_change_it(motor_on):
    """``motor_count_tenths`` returns the motor's own count, with its sign and whole turns, at full resolution.

    - Covers: wrapping or rounding the public count like ``angle()``; ``set_zero`` shifting it; reading with the wrong buffer size.
    - How: replies for -10, 3 turns + 55.5° and -2 turns - 0.7° come back unchanged; after ``set_zero`` the same reply still reads the same,
      while ``angle()`` shows the wrapped, rounded and shifted value. Every read is a 4-byte read of opcode ``0x46``.
    """
    counts = [-10, 3 * 3600 + 555, -2 * 3600 - 7]
    bus = FakeBus(reads=[count.to_bytes(4, "little", signed=True) for count in counts])
    motor = motor_on(bus, Nezha2.M4, settle_s=0)
    assert [await motor.motor_count_tenths() for _ in counts] == counts
    assert bus.read_sizes == [4, 4, 4]
    assert [frame[4] for frame in bus.writes] == [0x46, 0x46, 0x46]

    bus = FakeBus(reads=[_tenths(100), (3 * 3600 + 555).to_bytes(4, "little", signed=True), _tenths(100)])
    motor = motor_on(bus, Nezha2.M3, settle_s=0)  # a second motor in this test needs its own port
    await motor.set_zero()  # reads 100 degrees and makes that the zero mark of ``angle()``
    assert await motor.motor_count_tenths() == 3 * 3600 + 555
    assert await motor.angle() == 0


async def test_angular_velocity_keeps_degrees_per_second(motor_on):
    """``angular_velocity`` is the raw degree count. ``speed`` steps by 0.01 rotation per second.

    - Covers: returning the coarse rotations value from ``angular_velocity``.
    - How: raw 100 is 100 degrees per second and 0.27 rotations per second.
    """
    bus = FakeBus(reads=[(100).to_bytes(2, "little"), (100).to_bytes(2, "little")])
    motor = motor_on(bus, Nezha2.M4, settle_s=0)
    assert await motor.angular_velocity() == 100
    assert await motor.speed() == pytest.approx(0.27)


def test_firmware_tenths_round_and_speed_formula():
    """Encoder tenths round to degrees. Speed uses the MakeCode laps/sec formula.

    - Covers: truncating tenths, treating a negative encoder word as a large unsigned value, or the MicroPython ``raw * 0.0926`` speed.
    - How: 555 tenths → 56°; −10 tenths → 359°; the raw count keeps its sign and whole turns (−10, 3 turns + 55.5°, −2 turns − 0.7°); raw 360 → 1.0 laps/s.
    """
    assert _normalized_degrees_from_tenths(555) == 56
    assert _normalized_degrees_from_tenths(-10) == 359
    # Just below one full turn the rounding reaches 360, which must read as 0, never 360.
    assert [_normalized_degrees_from_tenths(t) for t in (3594, 3595, 3599, -5, -6)] == [359, 0, 0, 0, 359]
    # The raw count keeps its sign, its tenths and its whole turns; only ``_normalized_degrees_from_tenths`` wraps it into one turn.
    assert _firmware_tenths_from((-10).to_bytes(4, "little", signed=True)) == -10
    assert _firmware_tenths_from((3 * 3600 + 555).to_bytes(4, "little", signed=True)) == 3 * 3600 + 555
    assert _firmware_tenths_from((-2 * 3600 - 7).to_bytes(4, "little", signed=True)) == -2 * 3600 - 7
    assert _normalized_degrees_from_tenths(3 * 3600 + 555) == 56
    assert laps_per_sec(360) == pytest.approx(1.0)


def test_laps_per_sec_prints_as_plain_hundredths_for_every_raw_reply():
    """``str(laps_per_sec(raw))`` is the plain hundredths text for every 2-byte reply, so a student who prints ``speed()`` sees no extra digits.

    - Covers: a return of ``n * 0.01`` instead of ``n / 100``. The multiplication prints extra digits on the board for 1553 of the 18205 possible
      hundredths (0.99 as ``0.9899998``, hardware note C31) and on CPython too (0.35000000000000003).
    - How: every ``raw`` from 0 to 65535; the expected text is built from the integer hundredths ``n = raw * 10 // 36`` (trailing zeros dropped, ``.0`` added to
      a whole number), the way CircuitPython and CPython print a float with at most two decimals.
    """
    for raw in range(65536):
        n = raw * 10 // 36
        expected = (str(n // 100) + "." + "%02d" % (n % 100)).rstrip("0").rstrip(".")
        if "." not in expected:
            expected += ".0"
        assert str(laps_per_sec(raw)) == expected, raw


@pytest.mark.asyncio
@pytest.mark.usefixtures("sleep_ms_shim")
async def test_crash_press_fires():
    """A press on the crash sensor runs the handler.

    - Covers: the sensor not forwarding to ``Button.run``.
    - How: fake event queue; one press; handler appends ``"hit"``.
    """
    queue = FakeEventQueue()
    crash = PlanetXCrashSensor._from_queue(queue)
    fired = []
    crash.on_pressed(lambda: fired.append("hit"))
    queue.send(FakeEvent(0, pressed=True))
    task = asyncio.create_task(crash.run())
    await asyncio.sleep(0)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert fired == ["hit"]


@pytest.mark.asyncio
@pytest.mark.usefixtures("sleep_ms_shim")
async def test_crash_on_pressed_replaces():
    """A second ``on_pressed`` replaces the first. The sensor is a ``Button``.

    - Covers: a handler list, or a wrapper that is not a ``Button``.
    - How: ``isinstance``; register two press handlers; ``_on_event(True)``; only the second ran.
    """
    crash = PlanetXCrashSensor._from_queue(FakeEventQueue())
    assert isinstance(crash, Button)
    fired = []
    crash.on_pressed(lambda: fired.append("old"))
    crash.on_pressed(lambda: fired.append("new"))
    await crash._on_event(True)
    assert fired == ["new"]


def test_crash_sensor_source_uses_second_wire():
    """The crash sensor is a ``Button`` and constructs with ``port.pins[1]``.

    - Covers: binding the analog wire, or a ``digitalio`` poller.
    - How: AST of ``crash.py``; base ``Button``; ``super().__init__(port.pins[1])``.
      J3's second P-number is 14.
    """
    path = pathlib.Path(__file__).resolve().parent.parent / "lib" / "planetx" / "crash.py"
    tree = ast.parse(path.read_text())
    crash_class = next(
        node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "PlanetXCrashSensor"
    )
    assert any(isinstance(base, ast.Name) and base.id == "Button" for base in crash_class.bases)
    found = False
    for node in ast.walk(crash_class):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        arg = node.args[0]
        if not isinstance(arg, ast.Subscript) or not isinstance(arg.slice, ast.Constant):
            continue
        if arg.slice.value != 1 or not isinstance(arg.value, ast.Attribute):
            continue
        if arg.value.attr == "pins" and isinstance(arg.value.value, ast.Name) and arg.value.value.id == "port":
            found = True
    assert found
    assert Nezha2.J3.pins[1] == "IO14"


def _install_neopixel(monkeypatch):
    made = []

    class NeoPixel(FakePixels):
        def __init__(self, pin, count, *, brightness, auto_write):
            super().__init__(count)
            made.append(self)

    monkeypatch.setattr("planetx.neopixel.neopixel", types.SimpleNamespace(NeoPixel=NeoPixel))
    return made


def _lamps(pixel):
    return [pixel.colors[index] for index in range(pixel.count)]


_WHITE = (255, 255, 255)
_OFF = (0, 0, 0)
_RED = (255, 0, 0)
_GREEN = (0, 255, 0)
_BLUE = (0, 0, 255)


def test_pixel_sequence_is_one_row():
    """A strip pattern is one row. Spaces in that row are not cells. A second row raises.

    - Covers: joining two lines into one sequence, or counting a blank line as a lamp.
    - How: ``" . # . # "`` and a triple-quoted row with blank lines around it are four cells.
      ``".#\\n#."`` raises ``ValueError``.
    """
    assert PixelSequence(" . # . # ")._cells == (_OFF, _WHITE, _OFF, _WHITE)
    assert PixelSequence("\n . # . # \n")._cells == (_OFF, _WHITE, _OFF, _WHITE)
    with pytest.raises(ValueError, match="single row"):
        PixelSequence(".#\n#.")


def test_pixel_sequence_dict_colors_and_unknown_marks_are_off():
    """A dict colors listed characters. Any other mark is off.

    - Covers: ``R`` meaning red with no dict, or an unknown letter left lit.
    - How: ``"R.XG"`` with R, G, and B in the dict.
    """
    cells = PixelSequence("R.XG", color={"R": _RED, "G": _GREEN, "B": _BLUE})
    assert cells._cells == (_RED, _OFF, _OFF, _GREEN)


def test_strip_render_clips_past_either_end(monkeypatch):
    """On a strip, cell 0 lands on ``start`` and cells past either end are not shown.

    - Covers: wrapping a strip, or drawing only the marks that fit without clearing the rest.
    - How: four lamps, ``start=-1``, pattern ``"#.#"``.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.render_sequence(PixelSequence("#.#"), start=-1)
    assert _lamps(made[0]) == [_OFF, _WHITE, _OFF, _OFF]
    assert made[0].shows == 1


def test_ring_clips_a_negative_start(monkeypatch):
    """On the ring, ``start=-1`` leaves cell 0 off pixel 0. The last lamp stays off.

    - Covers: folding ``-1`` onto the last lamp.
    - How: one ``#``. Every lamp is off.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    ring.render_sequence(PixelSequence("#"), start=-1)
    assert _lamps(made[0]) == [_OFF] * 8
    assert made[0].shows == 1


def test_ring_clips_past_the_last_lamp(monkeypatch):
    """On the ring, a cell past the last lamp is off. ``start=8`` is entirely off.

    - Covers: continuing the tail at lamp 0, or treating ``start=8`` as ``start=0``.
    - How: ``start=7`` and ``#.#``. Cell 0 is on lamp 7. Cells 1 and 2 are past the end.
      ``start=8`` and one ``#`` lights nothing.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    ring.render_sequence(PixelSequence("#.#"), start=7)
    lamps = _lamps(made[0])
    assert lamps[7] == _WHITE
    assert lamps[:7] == [_OFF] * 7
    ring.render_sequence(PixelSequence("#"), start=8)
    assert _lamps(made[0]) == [_OFF] * 8
    assert made[0].shows == 2


_CELL_COLORS = {"R": _RED, "G": _GREEN, "B": _BLUE, "W": _WHITE}

_PLACEMENT_CASES = [
    pytest.param("RGBWRG", 0, [_RED, _GREEN, _BLUE, _WHITE], id="0-start0-longer-than-strip"),
    pytest.param("RG", 0, [_RED, _GREEN, _OFF, _OFF], id="1-start0-ends-on-strip"),
    pytest.param("RGBW", 2, [_OFF, _OFF, _RED, _GREEN], id="2-start-positive-runs-off-end"),
    pytest.param("RG", 1, [_OFF, _RED, _GREEN, _OFF], id="3-start-positive-ends-on-strip"),
    pytest.param("RGBW", -2, [_BLUE, _WHITE, _OFF, _OFF], id="4-start-negative-ends-on-strip"),
    pytest.param("RGBWRGBW", -2, [_BLUE, _WHITE, _RED, _GREEN], id="5-start-negative-runs-off-the-end"),
    pytest.param("RG", -2, [_OFF] * 4, id="6-entirely-before-pixel-0"),
    pytest.param("RG", 4, [_OFF] * 4, id="6-entirely-at-pixel-count"),
    pytest.param("RG", 99, [_OFF] * 4, id="6-far-past-the-end"),
    pytest.param("", 2, [_OFF] * 4, id="6-empty-sequence-on-the-strip"),
    pytest.param("RG", -1, [_GREEN, _OFF, _OFF, _OFF], id="edge-last-cell-on-pixel-0"),
    pytest.param("RG", 3, [_OFF, _OFF, _OFF, _RED], id="edge-first-cell-on-last-pixel"),
]


@pytest.mark.parametrize(("pattern", "start", "expected"), _PLACEMENT_CASES)
def test_strip_render_places_cells_as_documented(monkeypatch, pattern, start, expected):
    """Cell ``i`` lands on pixel ``start + i``. Cells outside the strip are not shown and every other pixel is off.

    - Covers: an off-by-one at either end of the covered range, a wrong cell on a pixel, a sequence that is empty or
      entirely outside the strip leaving old colors, or a pixel written twice or not at all.
    - How: four lamps, all red before the call. Each case is one of the documented placements: ``start`` at 0, positive or
      negative, a sequence that ends on or runs off the strip, one that is entirely outside, and one with no cells.
      Afterwards every lamp has the expected color, every pixel was stored once, and the strip was shown once.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    shows = made[0].shows
    strip.render_sequence(PixelSequence(pattern, color=_CELL_COLORS), start=start)
    assert _lamps(made[0]) == expected
    assert sorted(made[0].stores) == [0, 1, 2, 3]
    assert made[0].shows == shows + 1


_PATTERN_SAMPLES = [
    "",
    "#",
    ".#.",
    "#.#.#",
    "##..",
    "R.GB",
    "RGBWRG",
    "RGBWRGBWRG",
    " R . G\tB \r W ",
    "\n  #.# \r\n",
]


@pytest.mark.parametrize("colors", [_RED, _CELL_COLORS], ids=["single-color", "color-dict"])
def test_render_pattern_leaves_the_frame_render_sequence_leaves(monkeypatch, colors):
    """A pattern string drawn directly gives the same frame as the parsed ``PixelSequence``.

    - Covers: an off-by-one in the direct scan at either end, a margin pixel left with old colors, a pattern longer than the strip
      read past the last LED, or a color form handled differently from ``PixelSequence``.
    - How: four lamps, all green before each call. Every sample pattern (empty, shorter than, as long as, and longer than the strip;
      with spaces, tabs, carriage returns and blank lines) at every ``start`` from ``-n - 2`` to ``n + 2``. The lamps match
      ``render_sequence(PixelSequence(pattern, colors), start=start)``. Each call stores every pixel once and shows once.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    n = strip.pixel_count
    for pattern in _PATTERN_SAMPLES:
        for start in range(-n - 2, n + 3):
            strip.fill(_GREEN)
            strip.render_sequence(PixelSequence(pattern, colors), start=start)
            expected = _lamps(made[0])
            strip.fill(_GREEN)
            made[0].stores.clear()
            shows = made[0].shows
            strip.render_pattern(pattern, colors, start=start)
            assert _lamps(made[0]) == expected, (pattern, start)
            assert sorted(made[0].stores) == [0, 1, 2, 3], (pattern, start)
            assert made[0].shows == shows + 1, (pattern, start)


def test_render_pattern_default_color_is_white_and_other_marks_are_off(monkeypatch):
    """Without ``color``, every ``#`` is ``leds.WHITE`` and every other character is off.

    - Covers: a different default color, or a mark other than ``#`` lit.
    - How: ``"#.x#"`` on four lamps.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.render_pattern("#.x#")
    assert _lamps(made[0]) == [_WHITE, _OFF, _OFF, _WHITE]


def test_render_pattern_ring_clips_like_the_strip(monkeypatch):
    """``RainbowRing`` inherits ``render_pattern`` and clips at pixel 8 and before pixel 0.

    - Covers: wrapping a long pattern around the ring.
    - How: ten ``#`` on the ring: pixels 0..7 lit. ``start=7`` lights only pixel 7. ``start=-9`` lights only pixel 0 (cell 9). ``start=-10`` lights nothing.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    ring.render_pattern("##########")
    assert _lamps(made[0]) == [_WHITE] * 8
    ring.render_pattern("##########", start=7)
    assert _lamps(made[0]) == [_OFF] * 7 + [_WHITE]
    ring.render_pattern("##########", start=-9)
    assert _lamps(made[0]) == [_WHITE] + [_OFF] * 7
    ring.render_pattern("##########", start=-10)
    assert _lamps(made[0]) == [_OFF] * 8


def test_render_pattern_blank_patterns_turn_every_pixel_off(monkeypatch):
    """An empty pattern, or one of only blanks and newlines, has no cells, so every pixel is off.

    - Covers: old colors left on the strip.
    - How: four red lamps, then ``""`` and ``" \\t\\r\\n\\n "``.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    for pattern in ("", " \t\r\n\n "):
        strip.fill(_RED)
        strip.render_pattern(pattern)
        assert _lamps(made[0]) == [_OFF] * 4


def test_render_pattern_accepts_blank_lines_and_windows_line_ends(monkeypatch):
    """Blank lines around the row and ``\\r\\n`` line ends are not a second row.

    - Covers: rejecting a pattern written inside a triple-quoted string.
    - How: ``"\\r\\n#.#\\r\\n\\r\\n"`` lights pixels 0 and 2.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.render_pattern("\r\n#.#\r\n\r\n")
    assert _lamps(made[0]) == [_WHITE, _OFF, _WHITE, _OFF]


def test_render_pattern_form_feed_is_a_cell_unlike_pixel_sequence(monkeypatch):
    """Only space, tab and carriage return are skipped. A form feed is one cell, off unless the dict names it.

    - Covers: skipping every whitespace character, as ``PixelSequence`` does.
    - How: ``"#\\f#"`` puts the second ``#`` on pixel 2.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.render_pattern("#\f#")
    assert _lamps(made[0]) == [_WHITE, _OFF, _WHITE, _OFF]
    strip.render_pattern("#\f#", {"#": _RED, "\f": _BLUE})
    assert _lamps(made[0]) == [_RED, _BLUE, _RED, _OFF]


@pytest.mark.parametrize(("pattern", "row"), [("\f#.#\v", "#.#"), ("#.#\n\f", "#.#"), (" \n # \n", "#"), ("\f", "")])
def test_whitespace_of_any_kind_at_the_ends_is_ignored(monkeypatch, pattern, row):
    """ASCII whitespace of any kind before the first and after the last cell is not a cell, for ``PixelSequence`` and ``render_pattern``.

    - Covers: a form feed or vertical tab at an end counted as a cell, a whitespace-only line next to the row
      counted as a second row, or ``PixelSequence`` and ``render_pattern`` using different end rules.
    - How: each ``pattern`` gives the same cells and the same frame as its plain ``row``.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    assert PixelSequence(pattern)._cells == PixelSequence(row)._cells
    strip.render_pattern(row)
    expected = _lamps(made[0])
    strip.fill(_RED)
    strip.render_pattern(pattern)
    assert _lamps(made[0]) == expected


@pytest.mark.parametrize("pattern", ["#\n\f\n#", ".#\n \n#."])
def test_a_whitespace_only_line_between_two_rows_is_still_two_rows(monkeypatch, pattern):
    """Cells on two lines raise ``ValueError`` in both classes, even when the line between them holds only an odd whitespace character.

    - Covers: ``PixelSequence`` and the strip methods disagreeing on what makes a second row.
    - How: ``"#\\n\\f\\n#"`` and a space-only line, through ``PixelSequence`` and ``render_pattern``.
    """
    _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    with pytest.raises(ValueError, match=r"PixelSequence\(\): the pattern must be a single row"):
        PixelSequence(pattern)
    with pytest.raises(ValueError, match=r"render_pattern\(\): the pattern must be a single row"):
        strip.render_pattern(pattern)


@pytest.mark.parametrize("pattern", [".#\n#.", ".#\n\n#.", " #\r\n . ", "#\n \n.\n"])
def test_render_pattern_second_row_raises_before_anything_changes(monkeypatch, pattern):
    """A second row of cells raises ``ValueError`` naming the method. No pixel is stored and the display is not shown again.

    - Covers: a half-written frame, or a failed call that still takes over the strip.
    - How: four red lamps and a ``show_pattern`` hold running. After the rejected call, no store or ``show()`` happened,
      the lamps are red, and the running hold's token is not expired.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    made[0].stores.clear()
    shows = made[0].shows
    token = strip._token
    with pytest.raises(ValueError, match=r"render_pattern\(\): the pattern must be a single row"):
        strip.render_pattern(pattern)
    assert made[0].stores == []
    assert made[0].shows == shows
    assert _lamps(made[0]) == [_RED] * 4
    assert strip._token is token
    assert token.is_expired is False


def test_render_pattern_checks_start_before_taking_the_strip(monkeypatch):
    """A float or a bool for ``start`` raises ``TypeError`` and leaves the pixels and the running token alone.

    - Covers: acquiring the strip before validating.
    - How: ``start=1.0`` and ``start=True``.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = strip._token
    for bad in (1.0, True):
        with pytest.raises(TypeError, match="render_pattern"):
            strip.render_pattern("#", start=bad)
    assert made[0].stores == []
    assert made[0].shows == 0
    assert token.is_expired is False


def test_render_pattern_after_deinit_raises(monkeypatch):
    """A drawing call on a shut-down strip raises, like every other drawing call.

    - Covers: drawing into a freed buffer.
    - How: ``deinit()``, then ``render_pattern("#")``.
    """
    _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.deinit()
    with pytest.raises(AttributeError):
        strip.render_pattern("#")


@pytest.mark.asyncio
async def test_render_pattern_takes_over_a_running_scroll(monkeypatch, sleep_ms_shim):
    """``render_pattern`` stops a running ``scroll_sequence`` and its token reports ``is_expired``.

    - Covers: a pattern drawn while an animation keeps overwriting it.
    - How: a looping scroll runs as a task. ``render_pattern`` draws ``"##"``. The scroll's token is expired and the lamps show the pattern.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    task = asyncio.ensure_future(strip.scroll_sequence(PixelSequence("#"), steps=3, interval_ms=5, loop=True))
    await asyncio.sleep(0.02)
    strip.render_pattern("##")
    token = await task
    assert token.is_expired is True
    assert token.was_completed is False
    assert _lamps(made[0]) == [_WHITE, _WHITE, _OFF, _OFF]


@pytest.mark.asyncio
async def test_show_pattern_draws_holds_then_turns_the_lamps_off(monkeypatch, sleep_ms_shim):
    """``show_pattern`` draws, waits ``duration_ms``, then turns every lamp off and completes its token.

    - Covers: leaving the picture lit, or turning off before the hold.
    - How: ``"#.#"`` for 20 ms. The first shown frame has the picture, the last is off, the token was completed.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await strip.show_pattern("#.#", _RED, start=1, duration_ms=20)
    assert token.was_completed is True
    assert token.is_expired is False
    assert made[0].history[0] == {0: _OFF, 1: _RED, 2: _OFF, 3: _RED}
    assert made[0].filled == _OFF
    assert made[0].shows == 2
    assert sleep_ms_shim == [20]


@pytest.mark.asyncio
async def test_show_pattern_zero_draws_yields_once_then_turns_off(monkeypatch, sleep_ms_shim):
    """``duration_ms=0`` draws, yields once, then turns the lamps off. The default color is white.

    - Covers: skipping the yield, or leaving the picture lit.
    - How: one ``#``. The recorded sleep is ``0``. The first frame has a white lamp 0.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await strip.show_pattern("#", duration_ms=0)
    assert token.was_completed is True
    assert sleep_ms_shim == [0]
    assert made[0].history[0][0] == _WHITE
    assert made[0].filled == _OFF
    assert made[0].shows == 2


@pytest.mark.asyncio
async def test_show_pattern_keeps_a_fill_that_takes_the_lamps(monkeypatch):
    """A ``fill`` during the hold ends ``show_pattern``; the fill stays lit and the token is expired.

    - Covers: wiping the lamps after a later call has taken them.
    - How: the stand-in sleep fills red.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    async def sleep_ms(ms):
        strip.fill(_RED)
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        token = await strip.show_pattern("#", duration_ms=20)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert token.was_completed is False
    assert token.is_expired is True
    assert made[0].filled == _RED


@pytest.mark.asyncio
async def test_show_pattern_errors_come_before_any_change(monkeypatch):
    """Argument errors and a second row raise before any pixel changes and before the strip is taken.

    - Covers: a rejected call changing pixels or expiring a running token, and the order of the checks.
    - How: ``duration_ms`` as float, bool and negative; ``start`` as float; a two-row pattern. A missing ``duration_ms`` is a ``TypeError``.
      A bad ``duration_ms`` is reported before a bad ``start`` and a bad ``start`` before a two-row pattern.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = strip._token
    with pytest.raises(TypeError, match="'duration_ms'"):
        await strip.show_pattern("#", duration_ms=1.5)
    with pytest.raises(TypeError, match="'duration_ms'"):
        await strip.show_pattern("#", duration_ms=True)
    with pytest.raises(ValueError, match="'duration_ms' must be >= 0"):
        await strip.show_pattern("#", duration_ms=-1)
    with pytest.raises(TypeError, match="'start'"):
        await strip.show_pattern("#", start=1.0, duration_ms=1)
    with pytest.raises(ValueError, match=r"show_pattern\(\): the pattern must be a single row"):
        await strip.show_pattern("#\n#", duration_ms=1)
    with pytest.raises(TypeError, match="'duration_ms'"):
        await strip.show_pattern("#\n#", start=1.0, duration_ms="1")
    with pytest.raises(TypeError, match="'start'"):
        await strip.show_pattern("#\n#", start=1.0, duration_ms=1)
    with pytest.raises(TypeError):
        await strip.show_pattern("#")
    assert made[0].stores == []
    assert made[0].shows == 0
    assert token.is_expired is False


@pytest.mark.asyncio
async def test_rejected_show_pattern_leaves_a_running_hold_alone(monkeypatch, sleep_ms_shim):
    """A rejected two-row call does not expire a running ``show_pattern``; that hold completes.

    - Covers: validating after ``_acquire``.
    - How: a 40 ms hold runs as a task. A two-row call raises. The hold's token is completed, not expired.
    """
    _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    task = asyncio.ensure_future(strip.show_pattern("#", duration_ms=40))
    await asyncio.sleep(0.01)
    with pytest.raises(ValueError, match="single row"):
        strip.render_pattern("#\n#")
    token = await task
    assert token.was_completed is True
    assert token.is_expired is False


@pytest.mark.parametrize("method", ["render_sequence", "show_sequence", "scroll_sequence"])
@pytest.mark.asyncio
async def test_a_wrong_sequence_object_raises_before_it_takes_the_strip(monkeypatch, sleep_ms_shim, method):
    """A ``pixels`` argument that is not a ``PixelSequence`` raises ``AttributeError`` and leaves a running hold alone.

    - Covers: reading ``pixels._cells`` after ``_acquire``, which cancels the running animation before the call fails.
    - How: a 40 ms ``show_sequence`` hold runs as a task. Each sequence method is then called with a plain string and raises. The
      hold's token is completed, not expired, and the strip never turns off early.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    task = asyncio.ensure_future(strip.show_sequence(PixelSequence("#"), duration_ms=40))
    await asyncio.sleep(0.01)
    kwargs = {"steps": 1} if method == "scroll_sequence" else {}
    if method != "render_sequence":
        kwargs = {**kwargs, **({"duration_ms": 5} if method == "show_sequence" else {})}
    with pytest.raises(AttributeError):
        result = getattr(strip, method)("#", **kwargs)
        if asyncio.iscoroutine(result):
            await result
    token = await task
    assert token.was_completed is True
    assert token.is_expired is False
    assert _lamps(made[0]) == [_OFF] * 4  # the hold ended by itself and turned the lamps off


@pytest.mark.asyncio
async def test_show_zero_draws_then_turns_the_lamps_off(monkeypatch, sleep_ms_shim):
    """``duration_ms=0`` draws, yields once, then turns the lamps off.

    - Covers: leaving the picture lit, or skipping the yield.
    - How: one ``#`` on four lamps. The recorded sleep is ``0``. The lamps end off.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await strip.show_sequence(PixelSequence("#"), duration_ms=0)
    assert token.was_completed is True
    assert token.is_expired is False
    assert sleep_ms_shim == [0]
    assert made[0].filled == _OFF
    assert made[0].shows == 2


@pytest.mark.asyncio
async def test_show_keeps_a_fill_that_takes_the_lamps(monkeypatch):
    """A ``fill`` during the hold ends ``show`` and the fill stays lit.

    - Covers: ``show`` wiping the lamps after a later call has taken them.
    - How: the stand-in sleep fills red. The lamps stay red. The token is expired.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    async def sleep_ms(ms):
        strip.fill(_RED)
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        token = await strip.show_sequence(PixelSequence("#"), duration_ms=20)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert token.was_completed is False
    assert token.is_expired is True
    assert made[0].filled == _RED


def test_set_brightness_updates_the_pixels_once_and_brightness_is_read_only(monkeypatch):
    """``set_brightness`` sets the scale and shows once. ``brightness`` can be read but not assigned.

    - Covers: a setter that skips the ``show``, a second ``show``, or assigning ``brightness`` still working.
    - How: a strip and a ring (it inherits the method). ``set_brightness(0.05)`` changes the fake's brightness and
      its show count by one. ``strip.brightness = 0.5`` raises ``AttributeError`` and changes nothing.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    ring = RainbowRing(port=StubPort())
    shows = made[0].shows
    strip.set_brightness(0.05)
    assert made[0].brightness == 0.05
    assert strip.brightness == 0.05
    assert made[0].shows == shows + 1
    with pytest.raises(AttributeError):
        strip.brightness = 0.5
    assert made[0].brightness == 0.05
    ring.set_brightness(0.1)
    assert made[1].brightness == 0.1
    assert ring.brightness == 0.1


@pytest.mark.asyncio
async def test_set_brightness_does_not_end_a_running_show_or_scroll(monkeypatch):
    """Dimming while a show or a scroll waits leaves that call running. Its token stays live.

    - Covers: ``set_brightness`` taking over the strip like ``fill`` does, or expiring the token.
    - How: the stand-in sleep calls ``set_brightness(0.05)``. A ``show_sequence`` and a two-step ``scroll_sequence`` both
      run to their own end: ``was_completed`` is true and ``is_expired`` is false. The new brightness is on the pixels.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    async def sleep_ms(ms):
        strip.set_brightness(0.05)
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        shown = await strip.show_sequence(PixelSequence("#"), duration_ms=20)
        shown_state = (shown.was_completed, shown.is_expired)  # read before the scroll takes the strip
        scrolled = await strip.scroll_sequence(PixelSequence("#"), steps=2, interval_ms=10)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert shown_state == (True, False)
    assert (scrolled.was_completed, scrolled.is_expired) == (True, False)
    assert made[0].brightness == 0.05


def test_negative_time_raises_before_drawing(monkeypatch):
    """A negative hold or interval raises before any lamp changes.

    - Covers: clamping a negative time to 0 and still drawing.
    - How: ``duration_ms=-1`` and ``interval_ms=-1``. The fake ``show`` count stays 0.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    with pytest.raises(ValueError, match="duration_ms"):
        asyncio.run(strip.show_sequence(PixelSequence("#"), duration_ms=-1))
    with pytest.raises(ValueError, match="interval_ms"):
        asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, interval_ms=-1))
    assert made[0].shows == 0


@pytest.mark.asyncio
async def test_scroll_steps_move_cell_0_by_one_pixel(monkeypatch, sleep_ms_shim):
    """``steps`` is how many times cell 0 moves after the frame at ``start``.

    - Covers: walking the whole trip automatically, or skipping the start frame.
    - How: one ``#``, ``start=0``, ``steps=2``. Lamps of the lit pixel are 0, then 1, then 2.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    await strip.scroll_sequence(PixelSequence("#"), start=0, steps=2, interval_ms=0)
    assert [frame.get(0, _OFF) for frame in made[0].history] == [_WHITE, _OFF, _OFF]
    assert [frame.get(1, _OFF) for frame in made[0].history] == [_OFF, _WHITE, _OFF]
    assert [frame.get(2, _OFF) for frame in made[0].history] == [_OFF, _OFF, _WHITE]
    assert sleep_ms_shim == [0, 0]


@pytest.mark.asyncio
async def test_scroll_left_moves_toward_pixel_0(monkeypatch, sleep_ms_shim):
    """``LEFT`` moves cell 0 toward pixel 0.

    - Covers: ``LEFT`` using the same frames as ``RIGHT``.
    - How: one ``#``, ``start=2``, ``steps=2``. The lit lamp is 2, then 1, then 0.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    await strip.scroll_sequence(PixelSequence("#"), start=2, steps=2, interval_ms=0, direction=LEFT)
    assert [next(index for index, color in frame.items() if color == _WHITE) for frame in made[0].history] == [2, 1, 0]
    assert sleep_ms_shim == [0, 0]


def test_scroll_rejects_a_bad_direction(monkeypatch):
    """``direction`` is the integer ``1`` or ``-1``. The motor's ``2`` is not a scroll step.

    - Covers: treating ``True`` as ``1``, or accepting a number other than ``1`` and ``-1``.
    - How: ``True`` raises ``TypeError``. ``2`` (the motor's wire byte for counterclockwise) raises ``ValueError``. No lamp changes.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    with pytest.raises(TypeError, match="direction"):
        asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, direction=True))
    with pytest.raises(ValueError, match="direction"):
        asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, direction=2))
    assert made[0].shows == 0
    assert RIGHT == 1 and LEFT == -1
    assert SCROLL_CLOCKWISE is RIGHT
    assert SCROLL_COUNTERCLOCKWISE is LEFT


@pytest.mark.asyncio
async def test_ring_clockwise_steps_off_the_last_lamp(monkeypatch, sleep_ms_shim):
    """On the ring, ``CLOCKWISE`` is ``+1`` and the next pixel past the last lamp is off.

    - Covers: bringing the cell back at pixel 0.
    - How: one ``#``, ``start=7``, ``steps=1``. The lit lamp is 7, then none.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    await ring.scroll_sequence(
        PixelSequence("#"), start=7, steps=1, interval_ms=0, direction=SCROLL_CLOCKWISE
    )

    def lit(frame):
        return [index for index in range(8) if frame.get(index, _OFF) == _WHITE]

    assert [lit(frame) for frame in made[0].history] == [[7], []]
    assert sleep_ms_shim == [0]


def test_rotate_moves_the_colors_already_showing(monkeypatch):
    """``rotate`` turns the current lamps in one step and wraps past the end.

    - Covers: rotating the picture instead of the buffer, or leaving the end dark.
    - How: lamps red, white, off, blue. ``CLOCKWISE`` moves red to lamp 1. ``3 * COUNTERCLOCKWISE`` from there.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.set_pixel(0, _RED)
    strip.set_pixel(1, _WHITE)
    strip.set_pixel(3, _BLUE)
    strip.rotate(SCROLL_CLOCKWISE)
    assert _lamps(made[0]) == [_BLUE, _RED, _WHITE, _OFF]
    strip.rotate(SCROLL_COUNTERCLOCKWISE)
    assert _lamps(made[0]) == [_RED, _WHITE, _OFF, _BLUE]
    wide = PlanetXNeoPixel(port=StubPort(), pixel_count=8)
    wide.set_pixel(0, _RED)
    wide.rotate(3 * SCROLL_COUNTERCLOCKWISE)
    assert made[1].colors[5] == _RED
    assert made[1].colors.get(0, _OFF) == _OFF


def test_set_pixel_outside_the_strip_cancels_without_drawing(monkeypatch):
    """An index outside the strip draws nothing and still takes the pixels.

    - Covers: raising ``ValueError`` and leaving a running scroll untouched, or writing a pixel anyway.
    - How: fill red, then ``set_pixel(-1)``. The red fill is still the recorded color. No new pixel write. The token of the
      fill is expired, and the strip holds a new live one.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    shows = made[0].shows
    token_of_fill = strip._token
    strip.set_pixel(-1, _WHITE)
    assert made[0].shows == shows
    assert made[0].filled == _RED
    assert _lamps(made[0]) == [_RED] * 4
    assert token_of_fill.is_expired is True
    assert strip._token is not token_of_fill
    assert strip._token.is_expired is False


def test_show_rejects_a_bool_before_drawing(monkeypatch):
    """A bool ``duration_ms`` raises before any lamp changes.

    - Covers: drawing first and then raising, or treating ``True`` as 1.
    - How: ``duration_ms=True``. The fake ``show`` count stays 0.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    with pytest.raises(TypeError, match="duration_ms"):
        asyncio.run(strip.show_sequence(PixelSequence("#"), duration_ms=True))
    assert made[0].shows == 0


@pytest.mark.asyncio
async def test_scroll_loop_stops_when_another_call_takes_the_lamps(monkeypatch):
    """``loop=True`` repeats until a later call takes the lamps, and that picture stays.

    - Covers: the loop ignoring ``is_expired``, or wiping after the later call.
    - How: the first sleep between repeats fills red.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    async def sleep_ms(ms):
        strip.fill(_RED)
        await asyncio.sleep(0)

    previous = getattr(asyncio, "sleep_ms", None)
    asyncio.sleep_ms = sleep_ms
    try:
        token = await strip.scroll_sequence(PixelSequence("#"), steps=0, interval_ms=0, loop=True)
    finally:
        if previous is None:
            del asyncio.sleep_ms
        else:
            asyncio.sleep_ms = previous
    assert token.was_completed is False
    assert token.is_expired is True
    assert made[0].filled == _RED


# ---------------------------------------------------------------------------
# Strip and ring: construction, PixelSequence parsing, every drawing call at its boundaries, take-over, hold timing,
# the scroll pictures in the docstrings, and deinit.
# ---------------------------------------------------------------------------


def _letters(frame, count, names):
    """The colors of pixels ``0 … count-1`` in ``frame``, as the letters ``names`` gives them; ``.`` for off."""
    return "".join(names.get(frame.get(index, _OFF), ".") for index in range(count))


class _Clock:
    """Stand-in for ``ticks_ms`` and ``asyncio.sleep_ms``. Each sleep moves the clock by the time asked plus ``overshoot_ms``.

    The clock wraps at 2**29 ms, as ``adafruit_ticks`` does. ``during_sleep(n)`` runs inside the ``n``-th sleep.
    """

    def __init__(self, now=0, overshoot_ms=0, during_sleep=None):
        self.now = now
        self.overshoot_ms = overshoot_ms
        self.during_sleep = during_sleep
        self.slept = []

    def ticks_ms(self):
        return self.now % (1 << 29)

    async def sleep_ms(self, ms):
        self.slept.append(ms)
        if self.during_sleep is not None:
            self.during_sleep(len(self.slept))
        self.now += ms + self.overshoot_ms
        await asyncio.sleep(0)


def _install_clock(monkeypatch, clock):
    monkeypatch.setattr("planetx.neopixel.ticks_ms", clock.ticks_ms)
    monkeypatch.setattr(asyncio, "sleep_ms", clock.sleep_ms, raising=False)


@pytest.mark.parametrize(
    ("pixel_count", "error"),
    [
        pytest.param(0, ValueError, id="0-boundary"),
        pytest.param(-1, ValueError, id="minus-1"),
        pytest.param(4.0, TypeError, id="float-whole"),
        pytest.param(0.5, TypeError, id="float-below-1"),
        pytest.param(True, TypeError, id="True-would-be-1"),
        pytest.param(False, TypeError, id="False-would-be-0"),
        pytest.param("4", TypeError, id="string"),
        pytest.param(None, TypeError, id="None"),
    ],
)
def test_strip_rejects_a_bad_pixel_count_before_taking_the_pin(monkeypatch, pixel_count, error):
    """``pixel_count`` must be an ``int`` of 1 or more; anything else raises before the firmware ``NeoPixel`` is built.

    - Covers: ``True`` building a 1-pixel strip, a float building a strip that fails later in ``range``, an empty or
      negative strip that later divides by zero in ``rotate``, or a pin claimed and never released.
    - How: 0 (the boundary) and -1 raise ``ValueError``; a whole float, a float below 1, both bools, a string and
      ``None`` raise ``TypeError``. The message quotes the parameter and the value. The fake ``NeoPixel`` was never built.
    """
    made = _install_neopixel(monkeypatch)
    with pytest.raises(error, match=f"'pixel_count'.*got '{pixel_count}'"):
        PlanetXNeoPixel(port=StubPort(), pixel_count=pixel_count)
    assert made == []


@pytest.mark.parametrize(
    ("build", "expected"),
    [
        pytest.param(lambda: PlanetXNeoPixel(port=StubPort(), pixel_count=1), ("digital", 1, 0.20, False), id="strip-1"),
        pytest.param(lambda: PlanetXNeoPixel(port=StubPort(), pixel_count=24), ("digital", 24, 0.20, False), id="strip-24"),
        pytest.param(
            lambda: PlanetXNeoPixel(port=StubPort(), pixel_count=4, brightness=0.5), ("digital", 4, 0.5, False), id="strip-dim"
        ),
        pytest.param(lambda: RainbowRing(port=StubPort(), brightness=1.0), ("digital", 8, 1.0, False), id="ring-full"),
    ],
)
def test_strip_builds_the_firmware_neopixel_with_its_length_and_brightness(monkeypatch, build, expected):
    """A strip passes the second wire, its length, its brightness and ``auto_write=False`` to the firmware ``NeoPixel``.

    - Covers: a fixed length of 8 for every strip, a brightness argument that is dropped, or a ring that ignores it.
    - How: the smallest strip (1), a longer one (24), a strip and a ring with their own brightness. ``pixel_count`` and
      ``brightness`` read back what was built.
    """
    seen = []

    class NeoPixel(FakePixels):
        def __init__(self, pin, count, *, brightness, auto_write):
            super().__init__(count)
            self.brightness = brightness
            seen.append((pin, count, brightness, auto_write))

    monkeypatch.setattr("planetx.neopixel.neopixel", types.SimpleNamespace(NeoPixel=NeoPixel))
    strip = build()
    assert seen == [expected]
    assert strip.pixel_count == expected[1]
    assert strip.brightness == expected[2]


@pytest.mark.parametrize(
    "build",
    [
        pytest.param(lambda: PlanetXNeoPixel(StubPort(), 4), id="strip-positional"),
        pytest.param(lambda: PlanetXNeoPixel(port=StubPort()), id="strip-without-pixel_count"),
        pytest.param(lambda: RainbowRing(StubPort()), id="ring-positional"),
        pytest.param(lambda: RainbowRing(port=StubPort(), pixel_count=8), id="ring-with-pixel_count"),
    ],
)
def test_constructors_take_named_arguments_only(monkeypatch, build):
    """``port`` and ``pixel_count`` must be named; the ring has no ``pixel_count``.

    - Covers: a positional ``port`` that a later parameter change would silently re-bind, or a ring whose length can be
      changed from 8.
    - How: each wrong call raises ``TypeError`` before a firmware ``NeoPixel`` is built.
    """
    made = _install_neopixel(monkeypatch)
    with pytest.raises(TypeError):
        build()
    assert made == []


@pytest.mark.parametrize(
    ("pattern", "cells"),
    [
        pytest.param("", (), id="empty-string"),
        pytest.param("   ", (), id="only-spaces"),
        pytest.param("\n \t \n\n", (), id="only-blank-lines"),
        pytest.param("#", (_WHITE,), id="one-cell"),
        pytest.param("#\t.\r#", (_WHITE, _OFF, _WHITE), id="tab-and-carriage-return-are-not-cells"),
        pytest.param("\r\n.#\r\n", (_OFF, _WHITE), id="windows-line-endings-around-one-row"),
        pytest.param("R.#", (_OFF, _OFF, _WHITE), id="letters-are-off-without-a-dict"),
    ],
)
def test_pixel_sequence_cells_and_length(pattern, cells):
    """Every non-whitespace character is one cell; whitespace of any kind and blank lines are not; ``len`` counts cells.

    - Covers: a tab, ``\\r`` or blank line counted as a lamp, an empty pattern raising instead of giving 0 cells,
      ``len`` counting the raw characters, or a letter lit when no color dict is given.
    - How: empty and whitespace-only patterns (0 cells), one cell, mixed whitespace, Windows line endings,
      and ``R`` with the one-color default.
    """
    sequence = PixelSequence(pattern)
    assert sequence._cells == cells
    assert len(sequence) == len(cells)


@pytest.mark.parametrize(
    "pattern",
    [
        pytest.param(".#\n\n#.", id="blank-line-between-rows"),
        pytest.param(".#\r\n#.", id="windows-line-ending"),
        pytest.param("#\n#\n#", id="three-rows"),
    ],
)
def test_pixel_sequence_rejects_a_second_row(pattern):
    """A second line with cells raises ``ValueError``, even with a blank line or ``\\r\\n`` between.

    - Covers: skipping blank lines and then joining the next row onto the first.
    - How: two rows split by a blank line, two rows split by ``\\r\\n``, and three rows.
    """
    with pytest.raises(ValueError, match="single row"):
        PixelSequence(pattern)


def test_pixel_sequence_one_color_and_dict_edges():
    """One color lights only ``#``. A dict colors only its listed characters, and a whitespace key never makes a cell.

    - Covers: one color applied to every character, ``#`` lit when a dict without ``#`` is given, or a space key turning
      spaces into cells.
    - How: ``"#.R#"`` in orange; ``"#R"`` with a dict that has only ``R``; ``"R R"`` with a dict that also maps ``" "``.
    """
    orange = (255, 100, 10)
    assert PixelSequence("#.R#", color=orange)._cells == (orange, _OFF, _OFF, orange)
    assert PixelSequence("#R", color={"R": _RED})._cells == (_OFF, _RED)
    assert PixelSequence("R R", color={"R": _RED, " ": _BLUE})._cells == (_RED, _RED)


def test_pixel_sequence_docstring_example_draws_as_described(monkeypatch):
    """The ``PixelSequence`` docstring example: 9 cells, ``start=-5``, 6 pixels. Cells 5 to 8 show; pixels 4 and 5 are off.

    - Covers: the student example drifting from what the code draws.
    - How: the example's own calls. The dict example has 8 cells in the documented colors.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=6)
    cells = PixelSequence(".....####")
    strip.render_sequence(cells, start=-5)
    assert _lamps(made[0]) == [_WHITE] * 4 + [_OFF] * 2
    colors = PixelSequence(" . R . . B G . G", color={"R": _RED, "G": _GREEN, "B": _BLUE})
    assert colors._cells == (_OFF, _RED, _OFF, _OFF, _BLUE, _GREEN, _OFF, _GREEN)


@pytest.mark.parametrize(
    ("index", "expected"),
    [
        pytest.param(0, [_BLUE, _RED, _RED, _RED], id="first-pixel"),
        pytest.param(2, [_RED, _RED, _BLUE, _RED], id="middle-pixel"),
        pytest.param(3, [_RED, _RED, _RED, _BLUE], id="last-pixel"),
    ],
)
def test_set_pixel_on_the_strip_changes_only_that_pixel(monkeypatch, index, expected):
    """An index on the strip changes that one pixel and shows once; the rest of the frame stays.

    - Covers: an off-by-one at either end, clearing the rest of the frame, or a missing ``show``.
    - How: four red lamps, then blue at the first, a middle, and the last index. One store, one show.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    shows = made[0].shows
    strip.set_pixel(index, _BLUE)
    assert _lamps(made[0]) == expected
    assert made[0].stores == [index]
    assert made[0].shows == shows + 1


@pytest.mark.parametrize("index", [4, 99, -1, -4])
def test_set_pixel_outside_the_strip_writes_nothing(monkeypatch, index):
    """An index at ``pixel_count`` or past it, or below 0, writes no pixel and shows nothing.

    - Covers: Python's negative indexing lighting a pixel from the end, or an ``IndexError`` past the end.
    - How: four red lamps. ``4`` is the first index past the end, ``-1`` the first before pixel 0, ``99`` and ``-4``
      further out (``-4`` would be pixel 0 with negative indexing).
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    shows = made[0].shows
    strip.set_pixel(index, _BLUE)
    assert _lamps(made[0]) == [_RED] * 4
    assert made[0].stores == []
    assert made[0].shows == shows


def test_clear_turns_every_pixel_off_and_shows_once(monkeypatch):
    """``clear`` turns a drawn picture off with one ``show``.

    - Covers: clearing only the buffer, or a second ``show``.
    - How: render ``"#.#"`` on four lamps, then ``clear``.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.render_sequence(PixelSequence("#.#"))
    shows = made[0].shows
    strip.clear()
    assert _lamps(made[0]) == [_OFF] * 4
    assert made[0].shows == shows + 1


@pytest.mark.parametrize(
    ("positions", "expected"),
    [
        pytest.param(0, "RW.B", id="0-unchanged"),
        pytest.param(1, "BRW.", id="1"),
        pytest.param(2, ".BRW", id="2-half-way"),
        pytest.param(3, "W.BR", id="3"),
        pytest.param(4, "RW.B", id="pixel_count-full-turn"),
        pytest.param(5, "BRW.", id="pixel_count+1-same-as-1"),
        pytest.param(-1, "W.BR", id="minus-1"),
        pytest.param(-4, "RW.B", id="minus-pixel_count-full-turn"),
        pytest.param(-5, "W.BR", id="minus-5-same-as-minus-1"),
        pytest.param(-10, ".BRW", id="minus-10-same-as-2"),
    ],
)
def test_rotate_wraps_any_whole_number_of_positions(monkeypatch, positions, expected):
    """``rotate`` moves every color by ``positions`` and wraps, for any whole number, with one store per pixel and one ``show``.

    - Covers: no wrap past the end, a full turn that is not the identity, a negative or large value that indexes out of
      range, or rotating the wrong way.
    - How: lamps red, white, off, blue (``RW.B``). 0, the full turn ``±pixel_count``, one more than a turn, and interim
      values both ways. The expectations are written out by hand.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.render_sequence(PixelSequence("RW.B", color={"R": _RED, "W": _WHITE, "B": _BLUE}))
    made[0].stores.clear()
    shows = made[0].shows
    strip.rotate(positions)
    assert _letters(made[0].colors, 4, {_RED: "R", _WHITE: "W", _BLUE: "B"}) == expected
    assert sorted(made[0].stores) == [0, 1, 2, 3]
    assert made[0].shows == shows + 1


@pytest.mark.parametrize("pixel_count", range(1, 101))
def test_rotate_covers_every_cycle_for_every_shift(monkeypatch, pixel_count):
    """``rotate`` matches a plain wrapped shift for every shift, including shifts that split the pixels into several cycles.

    - Covers: an in-place rotation that walks only the cycle through pixel 0 (8 pixels: shifts 2, 4, 6; 16 pixels: shift 4 gives
      four cycles), a wrap off by one, or a pixel written twice or never.
    - How: every strip length from 1 to 100 (about the most pixels the supply can power), so every length / shift pair with
      a common divisor occurs. A distinct color per pixel; positions from ``-2 * pixel_count`` to ``2 * pixel_count``. Expected colors come from
      ``expected[(i + shift) % pixel_count] = before[i]``; every pixel is stored exactly once and ``show`` runs once.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=pixel_count)
    before = [(i, 0, 0) for i in range(pixel_count)]
    for positions in range(-2 * pixel_count, 2 * pixel_count + 1):
        for i, color in enumerate(before):
            made[0][i] = color
        made[0].stores.clear()
        shows = made[0].shows
        strip.rotate(positions)
        shift = positions % pixel_count
        expected = [None] * pixel_count
        for i, color in enumerate(before):
            expected[(i + shift) % pixel_count] = color
        assert [made[0][i] for i in range(pixel_count)] == expected, positions
        assert sorted(made[0].stores) == list(range(pixel_count)), positions
        assert made[0].shows == shows + 1


def test_one_pixel_strip_rotates_and_scrolls(monkeypatch, sleep_ms_shim):
    """A strip of one pixel (the smallest allowed) rotates onto itself and scrolls a cell off its only pixel.

    - Covers: ``rotate`` dividing by the strip length incorrectly, or placement assuming at least two pixels.
    - How: ``rotate(1)`` and ``rotate(-3)`` keep the red pixel. A one-step scroll of ``#`` lights pixel 0, then nothing.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=1)
    strip.fill(_RED)
    strip.rotate(1)
    strip.rotate(-3)
    assert _lamps(made[0]) == [_RED]
    asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, interval_ms=0))
    assert [frame[0] for frame in made[0].history[-2:]] == [_WHITE, _OFF]


_TAKES_OVER = True
_LEAVES_IT_RUNNING = False

_OPERATIONS = [
    pytest.param(lambda strip: strip.fill(_RED), _TAKES_OVER, id="fill"),
    pytest.param(lambda strip: strip.set_pixel(1, _RED), _TAKES_OVER, id="set_pixel-on-the-strip"),
    pytest.param(lambda strip: strip.set_pixel(4, _RED), _TAKES_OVER, id="set_pixel-past-the-end"),
    pytest.param(lambda strip: strip.set_pixel(-1, _RED), _TAKES_OVER, id="set_pixel-before-pixel-0"),
    pytest.param(lambda strip: strip.rotate(1), _TAKES_OVER, id="rotate"),
    pytest.param(lambda strip: strip.rotate(0), _TAKES_OVER, id="rotate-0"),
    pytest.param(lambda strip: strip.clear(), _TAKES_OVER, id="clear"),
    pytest.param(lambda strip: strip.render_sequence(PixelSequence("##")), _TAKES_OVER, id="render_sequence"),
    pytest.param(lambda strip: strip.render_pattern("##"), _TAKES_OVER, id="render_pattern"),
    pytest.param(lambda strip: strip.show_pattern("##", duration_ms=0), _TAKES_OVER, id="show_pattern"),
    pytest.param(lambda strip: strip.show_sequence(PixelSequence("##"), duration_ms=0), _TAKES_OVER, id="show_sequence"),
    pytest.param(
        lambda strip: strip.scroll_sequence(PixelSequence("##"), steps=1, interval_ms=0), _TAKES_OVER, id="scroll_sequence"
    ),
    pytest.param(lambda strip: strip.deinit(), _TAKES_OVER, id="deinit"),
    pytest.param(lambda strip: strip.set_brightness(0.0), _LEAVES_IT_RUNNING, id="set_brightness-0"),
    pytest.param(lambda strip: strip.set_brightness(1.0), _LEAVES_IT_RUNNING, id="set_brightness-1"),
    pytest.param(lambda strip: strip.pixel_count, _LEAVES_IT_RUNNING, id="read-pixel_count"),
    pytest.param(lambda strip: strip.brightness, _LEAVES_IT_RUNNING, id="read-brightness"),
]

_ENDS_ON_ITS_OWN = True

_RUNNING_CALLS = [
    pytest.param(lambda strip: strip.show_sequence(PixelSequence("#"), duration_ms=20), _ENDS_ON_ITS_OWN, id="show"),
    pytest.param(lambda strip: strip.show_pattern("#", duration_ms=20), _ENDS_ON_ITS_OWN, id="show_pattern"),
    pytest.param(
        lambda strip: strip.scroll_sequence(PixelSequence("#"), steps=2, interval_ms=10), _ENDS_ON_ITS_OWN, id="scroll"
    ),
    pytest.param(
        lambda strip: strip.scroll_sequence(PixelSequence("#"), steps=0, interval_ms=10, loop=True),
        not _ENDS_ON_ITS_OWN,
        id="loop",
    ),
]

# A loop never ends on its own, so it pairs only with the operations that take over.
_RUNNING_CALL_CASES = [
    pytest.param(call.values[0], operation.values[0], operation.values[1], id=f"{operation.id}-during-{call.id}")
    for call in _RUNNING_CALLS
    for operation in _OPERATIONS
    if call.values[1] or operation.values[1]
]


@pytest.mark.parametrize(("running_call", "operation", "takes_over"), _RUNNING_CALL_CASES)
async def test_every_drawing_call_ends_a_running_call_and_nothing_else_does(
    monkeypatch, sleep_ms_shim, running_call, operation, takes_over
):
    """Each call that changes the LEDs ends a running ``show_sequence`` / ``scroll_sequence``; brightness and reads do not.

    - Covers: a drawing call that forgets ``_acquire`` (the old call keeps drawing over it), ``set_pixel`` outside the strip
      or ``rotate(0)`` not cancelling, a stopped call drawing once more after it wakes (or crashing after ``deinit``), a
      pattern call (``render_pattern``, ``show_pattern``) that does not take over or does not hold its own token, and
      ``set_brightness`` or a property read cancelling.
    - How: the running call is a task that has drawn its first frame and is waiting. The operation runs (awaited when it
      is a second ``show_sequence`` / ``scroll_sequence``). A take-over leaves the running token expired and not completed,
      and the pixels exactly as the operation left them. Otherwise the running call ends on its own: completed, not expired.
      ``loop=True`` never ends on its own, so it pairs only with take-overs.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    running = asyncio.create_task(running_call(strip))
    await asyncio.sleep(0)  # the running call draws its first frame and starts waiting
    assert made[0].shows == 1
    result = operation(strip)
    if asyncio.iscoroutine(result):
        await result
    after_operation = (made[0].shows, dict(made[0].colors))
    token = await running
    if takes_over:
        assert (token.was_completed, token.is_expired) == (False, True)
        assert (made[0].shows, made[0].colors) == after_operation
    else:
        assert (token.was_completed, token.is_expired) == (True, False)
        assert made[0].shows > after_operation[0]


async def test_a_call_on_one_strip_does_not_end_a_call_on_another(monkeypatch, sleep_ms_shim):
    """Each strip has its own token: drawing on one strip leaves a running call on another strip alone.

    - Covers: one token shared by every strip (a class attribute in place of one per object).
    - How: a show on strip A is waiting; strip B fills and renders. A's show completes and turns A off.
    """
    made = _install_neopixel(monkeypatch)
    strip_a = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip_b = RainbowRing(port=StubPort())
    running = asyncio.create_task(strip_a.show_sequence(PixelSequence("#"), duration_ms=10))
    await asyncio.sleep(0)
    strip_b.fill(_RED)
    strip_b.render_sequence(PixelSequence("#"))
    token = await running
    assert (token.was_completed, token.is_expired) == (True, False)
    assert _lamps(made[0]) == [_OFF] * 4


def _show(**kwargs):
    return lambda strip: strip.show_sequence(PixelSequence("#"), **kwargs)


def _scroll(**kwargs):
    return lambda strip: strip.scroll_sequence(PixelSequence("#"), **kwargs)


def _show_pattern(**kwargs):
    return lambda strip: strip.show_pattern("#", **kwargs)


_BAD_CALLS = [
    pytest.param(lambda strip: strip.set_pixel(1.0, _RED), TypeError, "'index'", id="set_pixel-index-float"),
    pytest.param(lambda strip: strip.set_pixel(True, _RED), TypeError, "'index'", id="set_pixel-index-bool"),
    pytest.param(lambda strip: strip.rotate(1.0), TypeError, "'positions'", id="rotate-float"),
    pytest.param(lambda strip: strip.rotate(True), TypeError, "'positions'", id="rotate-bool"),
    pytest.param(lambda strip: strip.render_sequence(PixelSequence("#"), start=1.0), TypeError, "'start'", id="render-start-float"),
    pytest.param(lambda strip: strip.render_sequence(PixelSequence("#"), start=True), TypeError, "'start'", id="render-start-bool"),
    pytest.param(lambda strip: strip.render_sequence(PixelSequence("#"), 2), TypeError, None, id="render-start-positional"),
    pytest.param(_show(duration_ms=1.5), TypeError, "'duration_ms'", id="show-duration-float"),
    pytest.param(_show(duration_ms=True), TypeError, "'duration_ms'", id="show-duration-bool"),
    pytest.param(_show(duration_ms=-1), ValueError, "'duration_ms'", id="show-duration-minus-1"),
    pytest.param(_show(duration_ms=10, start=1.0), TypeError, "'start'", id="show-start-float"),
    pytest.param(_show(duration_ms=10, start=False), TypeError, "'start'", id="show-start-bool"),
    pytest.param(lambda strip: strip.show_sequence(PixelSequence("#"), 10), TypeError, None, id="show-duration-positional"),
    pytest.param(_show(), TypeError, None, id="show-without-duration"),
    pytest.param(_scroll(steps=1, start=1.0), TypeError, "'start'", id="scroll-start-float"),
    pytest.param(_scroll(steps=1, start=True), TypeError, "'start'", id="scroll-start-bool"),
    pytest.param(_scroll(steps=1.0), TypeError, "'steps'", id="scroll-steps-float"),
    pytest.param(_scroll(steps=True), TypeError, "'steps'", id="scroll-steps-bool"),
    pytest.param(_scroll(steps=-1), ValueError, "'steps'", id="scroll-steps-minus-1"),
    pytest.param(_scroll(steps=1, interval_ms=1.5), TypeError, "'interval_ms'", id="scroll-interval-float"),
    pytest.param(_scroll(steps=1, interval_ms=False), TypeError, "'interval_ms'", id="scroll-interval-bool"),
    pytest.param(_scroll(steps=1, interval_ms=-1), ValueError, "'interval_ms'", id="scroll-interval-minus-1"),
    pytest.param(_scroll(steps=1, loop=1), TypeError, "'loop'", id="scroll-loop-int"),
    pytest.param(_scroll(steps=1, loop=None), TypeError, "'loop'", id="scroll-loop-none"),
    pytest.param(_scroll(steps=1, direction=1.0), TypeError, "'direction'", id="scroll-direction-float"),
    pytest.param(_scroll(steps=1, direction=True), TypeError, "'direction'", id="scroll-direction-bool"),
    pytest.param(_scroll(steps=1, direction=0), ValueError, "'direction'", id="scroll-direction-0"),
    pytest.param(_scroll(steps=1, direction=2), ValueError, "'direction'", id="scroll-direction-2"),
    pytest.param(_scroll(steps=1, direction=-2), ValueError, "'direction'", id="scroll-direction-minus-2"),
    pytest.param(lambda strip: strip.scroll_sequence(PixelSequence("#"), 0, 4), TypeError, None, id="scroll-positional"),
    pytest.param(lambda strip: strip.scroll_sequence(PixelSequence("#")), TypeError, None, id="scroll-without-steps"),
    pytest.param(lambda strip: strip.render_pattern("#", start=1.0), TypeError, "'start'", id="render_pattern-start-float"),
    pytest.param(lambda strip: strip.render_pattern("#", start=True), TypeError, "'start'", id="render_pattern-start-bool"),
    pytest.param(lambda strip: strip.render_pattern("#", _RED, 2), TypeError, None, id="render_pattern-start-positional"),
    pytest.param(lambda strip: strip.render_pattern("#\n#"), ValueError, "single row", id="render_pattern-two-rows"),
    pytest.param(lambda strip: strip.render_pattern(5), AttributeError, None, id="render_pattern-not-a-string"),
    pytest.param(_show_pattern(duration_ms=1.5), TypeError, "'duration_ms'", id="show_pattern-duration-float"),
    pytest.param(_show_pattern(duration_ms=True), TypeError, "'duration_ms'", id="show_pattern-duration-bool"),
    pytest.param(_show_pattern(duration_ms=-1), ValueError, "'duration_ms'", id="show_pattern-duration-minus-1"),
    pytest.param(_show_pattern(duration_ms=10, start=1.0), TypeError, "'start'", id="show_pattern-start-float"),
    pytest.param(_show_pattern(duration_ms=10, start=False), TypeError, "'start'", id="show_pattern-start-bool"),
    pytest.param(lambda strip: strip.show_pattern("#", _RED, 10), TypeError, None, id="show_pattern-duration-positional"),
    pytest.param(_show_pattern(), TypeError, None, id="show_pattern-without-duration"),
    pytest.param(lambda strip: strip.show_pattern("#\n#", duration_ms=10), ValueError, "single row", id="show_pattern-two-rows"),
    pytest.param(lambda strip: strip.show_pattern(5, duration_ms=10), AttributeError, None, id="show_pattern-not-a-string"),
]


@pytest.mark.parametrize(("bad_call", "error", "names"), _BAD_CALLS)
async def test_a_bad_argument_raises_before_drawing_or_taking_over(monkeypatch, sleep_ms_shim, bad_call, error, names):
    """A wrong argument type, a negative time or step count, a bad direction, or a missing name raises before anything changes.

    - Covers: drawing first and raising after, a bad call cancelling the running show (``_acquire`` before the checks),
      ``True``/``False`` accepted as 1/0, a float accepted, a negative time clamped, or a parameter that can be passed
      without its name.
    - How: a show is waiting as a task. The bad call raises the documented error, whose message names the parameter. The
      waiting show then completes (it was not cancelled), and the only new ``show`` is its own turn-off.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    running = asyncio.create_task(strip.show_sequence(PixelSequence("#"), duration_ms=5))
    await asyncio.sleep(0)
    with pytest.raises(error, match=names):
        result = bad_call(strip)
        if asyncio.iscoroutine(result):
            await asyncio.wait_for(result, timeout=1)  # a wrongly accepted ``loop`` would never return
    token = await running
    assert (token.was_completed, token.is_expired) == (True, False)
    assert made[0].shows == 2


_HOLDS = [
    pytest.param(lambda strip, **kwargs: strip.show_sequence(PixelSequence("#"), start=1, **kwargs), id="show_sequence"),
    pytest.param(lambda strip, **kwargs: strip.show_pattern("#", start=1, **kwargs), id="show_pattern"),
]


@pytest.mark.parametrize("hold", _HOLDS)
@pytest.mark.parametrize(
    ("duration_ms", "now", "overshoot_ms", "sleeps"),
    [
        pytest.param(1, 0, 0, [1], id="1"),
        pytest.param(46, 0, 0, [46], id="one-below-poll"),
        pytest.param(47, 0, 0, [47], id="exactly-poll"),
        pytest.param(48, 0, 0, [47, 1], id="one-above-poll"),
        pytest.param(94, 0, 0, [47, 47], id="two-polls"),
        pytest.param(95, 0, 0, [47, 47, 1], id="two-polls-plus-1"),
        pytest.param(1000, 0, 0, [47] * 21 + [13], id="1000"),
        pytest.param(100, (1 << 29) - 60, 0, [47, 47, 6], id="clock-wraps-during-hold"),
        pytest.param(100, 0, 30, [47, 23], id="late-wake-shortens-the-last-piece"),
        pytest.param(60, 0, 30, [47, 0], id="late-wake-past-the-deadline"),
    ],
)
async def test_show_hold_waits_in_pieces_of_at_most_47_ms_and_ends_at_the_deadline(
    monkeypatch, hold, duration_ms, now, overshoot_ms, sleeps
):
    """A hold is slept in pieces of at most 47 ms, measured against the clock, then the pixels turn off. ``show_pattern`` holds the same way.

    - Covers: one long sleep that a take-over cannot interrupt, a piece off by one at the 47 ms boundary, adding up the
      pieces instead of reading the clock (a late wake-up would then stretch the hold), a negative last piece, and a
      deadline that breaks when the millisecond clock wraps at 2**29.
    - How: a fake clock moved by each fake sleep (plus a late wake-up of 30 ms in two cases). Durations around the 47 ms
      piece, a long hold, and a hold that starts 60 ms before the clock wraps (the deadline has wrapped, the clock has
      not yet at the first check). The token completes and the strip ends off.
    """
    clock = _Clock(now=now, overshoot_ms=overshoot_ms)
    _install_clock(monkeypatch, clock)
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await hold(strip, duration_ms=duration_ms)
    assert clock.slept == sleeps
    assert made[0].history[0] == {0: _OFF, 1: _WHITE, 2: _OFF, 3: _OFF}
    assert _lamps(made[0]) == [_OFF] * 4
    assert made[0].shows == 2
    assert (token.was_completed, token.is_expired) == (True, False)


@pytest.mark.parametrize("hold", _HOLDS)
async def test_a_take_over_during_a_long_hold_is_noticed_within_one_piece(monkeypatch, hold):
    """A long hold notices a take-over at the end of the current 47 ms piece and returns at once.

    - Covers: waiting out the whole hold after being cancelled, a last piece that is not shortened to 0, or a hold that
      waits on a token other than its own (``show_pattern`` and ``show_sequence`` both).
    - How: a 1000 ms hold; a ``fill`` inside the second piece. The pieces are 47, 47, then 0. The fill stays.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    def take_over(sleep_number):
        if sleep_number == 2:
            strip.fill(_RED)

    clock = _Clock(during_sleep=take_over)
    _install_clock(monkeypatch, clock)
    token = await hold(strip, duration_ms=1000)
    assert clock.slept == [47, 47, 0]
    assert (token.was_completed, token.is_expired) == (False, True)
    assert _lamps(made[0]) == [_RED] * 4


@pytest.mark.parametrize("hold", _HOLDS)
async def test_a_cancelled_hold_turns_the_lamps_off(monkeypatch, hold):
    """Cancelling the task that runs a ``show_*`` call during its hold turns the lamps off and lets the cancellation through.

    - Covers: a cancelled show that leaves its picture lit, or one that swallows the cancellation.
    - How: a 1000 ms hold runs as a task; the fake clock cancels it inside the second piece. The task ends with
      ``CancelledError``. The first frame was the picture, the last is off, and ``was_completed`` of the strip's token is false.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    clock = _Clock(during_sleep=lambda n: task.cancel() if n == 2 else None)
    _install_clock(monkeypatch, clock)
    task = asyncio.create_task(hold(strip, duration_ms=1000))
    with pytest.raises(asyncio.CancelledError):
        await task
    assert clock.slept == [47, 47]
    assert made[0].history[0] == {0: _OFF, 1: _WHITE, 2: _OFF, 3: _OFF}
    assert _lamps(made[0]) == [_OFF] * 4
    assert made[0].shows == 2
    assert strip._token.was_completed is False


@pytest.mark.parametrize("hold", _HOLDS)
async def test_a_hold_that_times_out_turns_the_lamps_off(monkeypatch, sleep_ms_shim, hold):
    """``asyncio.wait_for`` timing out on a ``show_*`` call turns the lamps off, as a student would meet it.

    - Covers: a timeout that leaves the picture lit.
    - How: a 1000 ms hold with a timeout of 0.02 s raises ``TimeoutError``. The lamps are off.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    with pytest.raises(asyncio.TimeoutError):
        await asyncio.wait_for(hold(strip, duration_ms=1000), timeout=0.02)
    assert _lamps(made[0]) == [_OFF] * 4


@pytest.mark.parametrize("hold", _HOLDS)
async def test_a_cancel_after_a_take_over_leaves_the_other_picture(monkeypatch, hold):
    """A hold that was already superseded and is then cancelled does not wipe the other call's picture.

    - Covers: the cancel path turning the lamps off without looking at the token.
    - How: inside the second piece a ``fill`` takes the strip and the task is cancelled. The lamps stay red.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    def take_over_and_cancel(n):
        if n == 2:
            strip.fill(_RED)
            task.cancel()

    clock = _Clock(during_sleep=take_over_and_cancel)
    _install_clock(monkeypatch, clock)
    task = asyncio.create_task(hold(strip, duration_ms=1000))
    with pytest.raises(asyncio.CancelledError):
        await task
    assert _lamps(made[0]) == [_RED] * 4


async def test_a_cancelled_scroll_leaves_the_frame_it_drew(monkeypatch):
    """Cancelling the task that runs a looped ``scroll_sequence`` leaves the frame on the strip and lets the cancellation through.

    - Covers: a scroll that wipes the strip on cancellation (the scroll's contract is that its last frame stays lit).
    - How: a looped one-cell scroll is cancelled inside its third wait. The strip shows the third frame, pixel 2.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    clock = _Clock(during_sleep=lambda n: task.cancel() if n == 3 else None)
    _install_clock(monkeypatch, clock)
    task = asyncio.create_task(strip.scroll_sequence(PixelSequence("#"), steps=3, interval_ms=10, loop=True))
    with pytest.raises(asyncio.CancelledError):
        await task
    assert _lamps(made[0]) == [_OFF, _OFF, _WHITE, _OFF]


@pytest.mark.parametrize(
    ("total_ms", "poll_ms", "sleeps"),
    [
        pytest.param(0, 47, [0], id="0-still-yields-once"),
        pytest.param(-1, 47, [0], id="minus-1-acts-like-0"),
        pytest.param(-100000, 47, [0], id="far-below-0-acts-like-0"),
        pytest.param(10, 47, [10], id="shorter-than-a-piece"),
        pytest.param(10, 3, [3, 3, 3, 1], id="pieces-of-3"),
        pytest.param(9, 3, [3, 3, 3], id="pieces-of-3-ending-exactly"),
    ],
)
async def test_sleep_always_yields_and_waits_the_whole_time_in_pieces(monkeypatch, total_ms, poll_ms, sleeps):
    """``_sleep`` waits ``total_ms`` in pieces of at most ``poll_ms``, and always yields at least once, also for 0 and negative times.

    - Covers: a zero or negative time that never yields (a hot loop in a caller), a negative time passed on to ``sleep_ms``, or
      a last piece that is missing or off by one.
    - How: a fake clock that moves by each fake sleep. A fresh token stays unchanged: not completed, not expired. The public
      methods reject a negative time, so the helper is called directly.
    """
    clock = _Clock()
    _install_clock(monkeypatch, clock)
    token = Token()
    await _sleep(token, total_ms, poll_ms)
    assert clock.slept == sleeps
    assert (token.was_completed, token.is_expired) == (False, False)


async def test_sleep_with_an_expired_token_on_entry_yields_once_without_waiting(monkeypatch):
    """A token that is already expired shortens the wait to one yield of 0 ms and stays expired, not completed.

    - Covers: waiting out the time for a call that was already superseded, or ``_sleep`` changing the token it only reads.
    - How: an expired token and a 1000 ms wait. A public method never gets an expired token on entry (it acquires a fresh one
      right before), so the helper is called directly. The only sleep is 0 ms.
    """
    clock = _Clock()
    _install_clock(monkeypatch, clock)
    token = Token()
    token._expire()
    await _sleep(token, 1000)
    assert clock.slept == [0]
    assert (token.was_completed, token.is_expired) == (False, True)


async def test_sleep_stops_waiting_in_pieces_once_the_token_expires_and_never_completes_it(monkeypatch):
    """The token expiring in a piece ends the wait with one last yield of 0 ms. The helper never marks the token completed.

    - Covers: a wait that goes on in 47 ms pieces after the take-over, or ``_sleep`` completing the token it only reads.
    - How: the token is expired inside the third fake sleep of a 1000 ms wait. The pieces are 47, 47, 47, then 0.
    """
    token = Token()
    clock = _Clock(during_sleep=lambda n: token._expire() if n == 3 else None)
    _install_clock(monkeypatch, clock)
    await _sleep(token, 1000)
    assert clock.slept == [47, 47, 47, 0]
    assert (token.was_completed, token.is_expired) == (False, True)


@pytest.mark.parametrize("direction", [RIGHT, LEFT], ids=["RIGHT", "LEFT"])
async def test_scroll_of_an_empty_sequence_blanks_the_strip_in_every_frame(monkeypatch, sleep_ms_shim, direction):
    """A sequence with no cells draws ``steps + 1`` blank frames, waits between them, and completes.

    - Covers: an empty sequence that leaves old colors, indexes ``cells[0]``, or ends the trip early.
    - How: four red lamps, then ``PixelSequence("")`` scrolled three steps from ``start=1`` in both directions. Every frame of
      the scroll has all four pixels off, there are three waits, and the token is completed.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    shows = made[0].shows
    token = await strip.scroll_sequence(PixelSequence(""), start=1, steps=3, direction=direction, interval_ms=0)
    assert made[0].history[shows:] == [{0: _OFF, 1: _OFF, 2: _OFF, 3: _OFF}] * 4
    assert sleep_ms_shim == [0, 0, 0]
    assert (token.was_completed, token.is_expired) == (True, False)


async def test_was_completed_stays_true_after_a_later_call(monkeypatch, sleep_ms_shim):
    """A finished call keeps ``was_completed``; a later call only adds ``is_expired``.

    - Covers: a take-over clearing the completed bit, or a finished call that never expires.
    - How: a show and a scroll each finish; a ``fill`` follows each.
    """
    _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    shown = await strip.show_sequence(PixelSequence("#"), duration_ms=0)
    strip.fill(_RED)
    assert (shown.was_completed, shown.is_expired) == (True, True)
    scrolled = await strip.scroll_sequence(PixelSequence("#"), steps=1, interval_ms=0)
    strip.fill(_RED)
    assert (scrolled.was_completed, scrolled.is_expired) == (True, True)


async def test_scroll_with_zero_steps_draws_once_and_leaves_it_lit(monkeypatch, sleep_ms_shim):
    """``steps=0`` draws the sequence at ``start``, does not wait, and leaves the frame lit.

    - Covers: an extra frame or wait for 0 steps, or turning the pixels off at the end as ``show_sequence`` does.
    - How: ``"#.#"`` at ``start=1`` on four lamps. One ``show``, no sleep, lamps 1 and 3 lit, token completed.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await strip.scroll_sequence(PixelSequence("#.#"), start=1, steps=0, interval_ms=10)
    assert made[0].shows == 1
    assert sleep_ms_shim == []
    assert _lamps(made[0]) == [_OFF, _WHITE, _OFF, _WHITE]
    assert (token.was_completed, token.is_expired) == (True, False)


async def test_scroll_loop_restarts_at_start_after_one_interval(monkeypatch):
    """With ``loop=True``, the trip starts again at ``start`` one interval after its last frame.

    - Covers: a repeat that continues from the last position, a repeat without the wait (two frames at once), or a
      repeat that skips the first frame.
    - How: one ``#``, ``start=1``, ``steps=2``, ``interval_ms=10`` on four lamps. A ``fill`` inside the fifth wait ends it.
      Lit lamps 1, 2, 3, then 1, 2; every wait is 10 ms.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    slept = []

    async def sleep_ms(ms):
        slept.append(ms)
        if len(slept) == 5:
            strip.fill(_RED)
        await asyncio.sleep(0)

    monkeypatch.setattr(asyncio, "sleep_ms", sleep_ms, raising=False)
    token = await strip.scroll_sequence(PixelSequence("#"), start=1, steps=2, interval_ms=10, loop=True)
    lit = [[index for index in range(4) if frame.get(index) == _WHITE] for frame in made[0].history]
    assert lit == [[1], [2], [3], [1], [2], []]
    assert slept == [10] * 5
    assert (token.was_completed, token.is_expired) == (False, True)


@pytest.mark.parametrize(
    ("start", "direction", "lit"),
    [
        pytest.param(7, SCROLL_CLOCKWISE, [[7], []], id="clockwise-off-the-last-pixel"),
        pytest.param(0, SCROLL_COUNTERCLOCKWISE, [[0], []], id="counterclockwise-off-pixel-0"),
        pytest.param(-1, SCROLL_CLOCKWISE, [[], [0]], id="clockwise-onto-pixel-0"),
        pytest.param(8, SCROLL_COUNTERCLOCKWISE, [[], [7]], id="counterclockwise-onto-the-last-pixel"),
    ],
)
async def test_ring_scroll_enters_and_leaves_at_both_ends_without_wrapping(monkeypatch, sleep_ms_shim, start, direction, lit):
    """On the ring a cell leaving one end is gone, and a cell enters from outside at either end, in both directions.

    - Covers: a cell wrapping around the ring, or a cell just outside either end not shown when it steps on.
    - How: one ``#`` and one step: leaving past pixel 7 and before pixel 0, entering from ``-1`` and from ``8``.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    await ring.scroll_sequence(PixelSequence("#"), start=start, steps=1, interval_ms=0, direction=direction)
    assert [[index for index in range(8) if frame.get(index) == _WHITE] for frame in made[0].history] == lit


_PICTURE_HEADER = re.compile(r"start = (-?\d+), steps = (\d+)")


def _scroll_pictures(doc):
    """Each scroll picture in ``doc`` as ``(direction, start, steps, frames)``. A frame is its row of symbols, spaces removed."""
    pictures = []
    direction = None
    lines = doc.splitlines()
    for number, line in enumerate(lines):
        if "is set to ``RIGHT``" in line:
            direction = RIGHT
        elif "is set to ``LEFT``" in line:
            direction = LEFT
        header = _PICTURE_HEADER.search(line)
        if header:
            frames = [frame.replace(" ", "") for frame in lines[number + 2].strip().split("━━━▶")]
            pictures.append((direction, int(header[1]), int(header[2]), frames))
    return pictures


def _docstring_scroll_pictures():
    import planetx.neopixel as module

    pictures = []
    for where, doc in (("module", module.__doc__), ("scroll_sequence", PlanetXNeoPixel.scroll_sequence.__doc__)):
        found = _scroll_pictures(doc)
        assert len(found) == 4, f"expected 4 scroll pictures in the {where} docstring, found {len(found)}"
        for direction, start, steps, frames in found:
            name = f"{where}-{'RIGHT' if direction == RIGHT else 'LEFT'}-start{start}-steps{steps}"
            pictures.append(pytest.param(direction, start, steps, frames, id=name))
    return pictures


@pytest.mark.parametrize(("direction", "start", "steps", "frames"), _docstring_scroll_pictures())
async def test_scroll_draws_the_docstring_pictures(monkeypatch, sleep_ms_shim, direction, start, steps, frames):
    """Every scroll picture in the module and ``scroll_sequence`` docstrings is what the code draws, cell by cell.

    - Covers: a picture whose arrow, cut-off cells or direction disagrees with the code, the two copies of the pictures
      drifting apart, or a scroll that shows the right lamps lit but the wrong cells on them.
    - How: each picture is read from the docstring. ``▪`` before ``[`` counts cells before pixel 0, ``☐`` is an uncovered
      pixel, and the frame count must be ``steps + 1``. The sequence gets one distinct color per cell, so each lit pixel
      must show the cell the picture puts there: pixel ``j`` shows cell ``j + (▪ before [) - (☐ before the first ▣)``.
    """
    assert len(frames) == steps + 1
    cell_count = frames[0].count("▪") + frames[0].count("▣")
    strip_length = len(frames[0].split("[")[1].split("]")[0])
    letters = "ABCDEFGHIJ"[:cell_count]
    palette = {letter: (index + 1, 0, 0) for index, letter in enumerate(letters)}
    names = {color: letter for letter, color in palette.items()}
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=strip_length)
    await strip.scroll_sequence(
        PixelSequence(letters, color=palette), start=start, steps=steps, interval_ms=0, direction=direction
    )
    assert len(made[0].history) == len(frames)
    for frame, drawn in zip(frames, made[0].history):
        before, rest = frame.split("[")
        inside, after = rest.split("]")
        assert before.count("▪") + inside.count("▣") + after.count("▪") == cell_count
        uncovered_before = len(inside) - len(inside.lstrip("☐"))
        expected = "".join(
            letters[index + len(before) - uncovered_before] if symbol == "▣" else "."
            for index, symbol in enumerate(inside)
        )
        assert _letters(drawn, strip_length, names) == expected, frame


_ROTATION_COLORS = {"A": (255, 0, 0), "B": (0, 255, 0), "C": (0, 0, 255), "D": (255, 255, 0)}
_ROTATION_NAMES = {color: letter for letter, color in _ROTATION_COLORS.items()}


@pytest.mark.parametrize(
    ("start", "direction", "frames"),
    [
        pytest.param(0, LEFT, ["ABCD", "BCDA", "CDAB", "DABC", "ABCD"], id="LEFT-from-start-0"),
        pytest.param(-4, RIGHT, ["ABCD", "DABC", "CDAB", "BCDA", "ABCD"], id="RIGHT-from-start-minus-4"),
    ],
)
async def test_scroll_of_a_doubled_sequence_looks_like_rotate(monkeypatch, sleep_ms_shim, start, direction, frames):
    """The ``scroll_sequence`` docstring's rotation example: 8 cells ``ABCDABCD`` on 4 pixels match ``rotate`` frame by frame.

    - Covers: the example's frames (or its ``start=-4`` for ``RIGHT``) disagreeing with the code, or ``rotate`` and the
      scroll turning opposite ways for the same direction constant.
    - How: the docstring's ``PixelSequence``. The scroll frames are compared with the letters written out by hand and
      with a second strip that renders ``ABCD`` and calls ``rotate(direction)`` once per step.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    sequence = PixelSequence("A B C D   A B C D", color=_ROTATION_COLORS)
    await strip.scroll_sequence(sequence, start=start, steps=4, direction=direction, interval_ms=0)
    assert [_letters(frame, 4, _ROTATION_NAMES) for frame in made[0].history] == frames
    rotated = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    rotated.render_sequence(PixelSequence("ABCD", color=_ROTATION_COLORS))
    for _ in range(4):
        rotated.rotate(direction)
    assert [_letters(frame, 4, _ROTATION_NAMES) for frame in made[1].history] == frames


async def test_looped_rotation_with_steps_3_never_repeats_a_frame(monkeypatch):
    """The docstring's endless rotation, ``loop=True`` with ``steps=3``, never shows the same frame twice in a row.

    - Covers: the advice ``steps = pixel_count - 1`` being wrong, so the loop would pause on ``ABCD``.
    - How: ``ABCDABCD`` on 4 pixels, ``LEFT`` from ``start=0``. A ``fill`` inside the tenth wait ends the loop.
      The frames go ``ABCD BCDA CDAB DABC`` and around again.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    slept = []

    async def sleep_ms(ms):
        slept.append(ms)
        if len(slept) == 10:
            strip.fill(_RED)
        await asyncio.sleep(0)

    monkeypatch.setattr(asyncio, "sleep_ms", sleep_ms, raising=False)
    sequence = PixelSequence("ABCDABCD", color=_ROTATION_COLORS)
    await strip.scroll_sequence(sequence, start=0, steps=3, direction=LEFT, interval_ms=40, loop=True)
    frames = [_letters(frame, 4, _ROTATION_NAMES) for frame in made[0].history[:-1]]
    assert frames == ["ABCD", "BCDA", "CDAB", "DABC"] * 2 + ["ABCD", "BCDA"]
    assert all(first != second for first, second in zip(frames, frames[1:]))


_RING_COLORS = {
    "a": (255, 0, 0),
    "b": (0, 255, 0),
    "c": (0, 0, 255),
    "d": (255, 255, 0),
    "e": (0, 255, 255),
    "f": (255, 0, 255),
    "g": (255, 128, 0),
    "h": (128, 0, 255),
}
_RING_NAMES = {color: letter for letter, color in _RING_COLORS.items()}


def _ring_frames(ring_pixels):
    """The frames a fake ring buffer showed, one string of 8 letters per frame (``.`` is off)."""
    return [_letters(frame, RAINBOW_RING_PIXELS, _RING_NAMES) for frame in ring_pixels.history]


@pytest.mark.parametrize(
    ("direction", "second_frame"),
    [
        pytest.param(CLOCKWISE, "habcdefg", id="CLOCKWISE"),
        pytest.param(COUNTERCLOCKWISE, "bcdefgha", id="COUNTERCLOCKWISE"),
    ],
)
async def test_scroll_rotate_shows_the_frames_of_rotate_and_of_a_scroll_of_the_doubled_picture(monkeypatch, sleep_ms_shim, direction, second_frame):
    """``scroll_rotate`` by default turns the picture once around the ring: the same 9 frames as 8 calls of ``rotate``.

    - Covers: a wrong start for one direction, a missing wrap-around, a turn of 7 or 9 steps, or a direction that is the wrong way round.
    - How: three rings. ``scroll_rotate`` with ``interval_ms=0``; ``render_sequence`` then ``rotate(direction)`` 8 times; and ``scroll_sequence``
      of the picture written twice in a row (``start=-8`` clockwise, ``0`` counter-clockwise). All three show the same frames, the second
      frame is written out by hand, and the last frame equals the first.
    """
    made = _install_neopixel(monkeypatch)
    picture = PixelSequence("abcdefgh", color=_RING_COLORS)
    ring = RainbowRing(port=StubPort())
    token = await ring.scroll_rotate(picture, direction=direction, interval_ms=0)
    turned = RainbowRing(port=StubPort())
    turned.render_sequence(picture)
    for _ in range(RAINBOW_RING_PIXELS):
        turned.rotate(direction)
    scrolled = RainbowRing(port=StubPort())
    doubled = PixelSequence("abcdefghabcdefgh", color=_RING_COLORS)
    start = -RAINBOW_RING_PIXELS if direction == CLOCKWISE else 0
    await scrolled.scroll_sequence(doubled, start=start, steps=RAINBOW_RING_PIXELS, direction=direction, interval_ms=0)
    frames = _ring_frames(made[0])
    assert len(frames) == 9
    assert frames[0] == frames[-1] == "abcdefgh"
    assert frames[1] == second_frame
    assert frames == _ring_frames(made[1]) == _ring_frames(made[2])
    assert (token.was_completed, token.is_expired) == (True, False)


@pytest.mark.parametrize("direction", [pytest.param(CLOCKWISE, id="CLOCKWISE"), pytest.param(COUNTERCLOCKWISE, id="COUNTERCLOCKWISE")])
async def test_scroll_rotate_pads_a_short_picture_with_off_cells(monkeypatch, sleep_ms_shim, direction):
    """A picture of 2 cells turns like the same picture followed by six off cells.

    - Covers: a short picture leaving old colors on the uncovered pixels, or the off cells not travelling with the picture.
    - How: ``"ab"`` through ``scroll_rotate`` and through ``render_sequence`` plus 8 ``rotate`` calls give the same frames; the first frame
      is ``ab......``.
    """
    made = _install_neopixel(monkeypatch)
    picture = PixelSequence("ab", color=_RING_COLORS)
    ring = RainbowRing(port=StubPort())
    ring.fill((9, 9, 9))  # old colors that the picture must not leave behind
    await ring.scroll_rotate(picture, direction=direction, interval_ms=0)
    turned = RainbowRing(port=StubPort())
    turned.render_sequence(picture)
    for _ in range(RAINBOW_RING_PIXELS):
        turned.rotate(direction)
    assert _ring_frames(made[0])[1:] == _ring_frames(made[1])
    assert _ring_frames(made[0])[1] == "ab......"


@pytest.mark.parametrize("direction", [pytest.param(CLOCKWISE, id="CLOCKWISE"), pytest.param(COUNTERCLOCKWISE, id="COUNTERCLOCKWISE")])
async def test_scroll_rotate_with_more_steps_than_one_turn_keeps_turning(monkeypatch, sleep_ms_shim, direction):
    """``steps=19`` (two turns and three pixels) shows the frames of 19 calls of ``rotate``.

    - Covers: a window that runs off the doubled picture after one turn (the ring going dark), or a frame index that is not counted modulo 8.
    - How: ``scroll_rotate(steps=19)`` against ``render_sequence`` plus 19 ``rotate`` calls, frame by frame (20 frames).
    """
    made = _install_neopixel(monkeypatch)
    picture = PixelSequence("abcdefgh", color=_RING_COLORS)
    ring = RainbowRing(port=StubPort())
    await ring.scroll_rotate(picture, steps=19, direction=direction, interval_ms=0)
    turned = RainbowRing(port=StubPort())
    turned.render_sequence(picture)
    for _ in range(19):
        turned.rotate(direction)
    frames = _ring_frames(made[0])
    assert len(frames) == 20
    assert frames == _ring_frames(made[1])


async def test_scroll_rotate_with_zero_steps_shows_the_picture_and_stays(monkeypatch, sleep_ms_shim):
    """``steps=0`` draws the picture once and returns a completed token.

    - Covers: a step happening although none was asked for.
    - How: one frame, ``abcdefgh``; ``was_completed`` is ``True``.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    token = await ring.scroll_rotate(PixelSequence("abcdefgh", color=_RING_COLORS), steps=0, interval_ms=0)
    assert _ring_frames(made[0]) == ["abcdefgh"]
    assert (token.was_completed, token.is_expired) == (True, False)


@pytest.mark.parametrize("direction", [pytest.param(CLOCKWISE, id="CLOCKWISE"), pytest.param(COUNTERCLOCKWISE, id="COUNTERCLOCKWISE")])
async def test_scroll_rotate_loop_goes_around_without_repeating_a_frame(monkeypatch, direction):
    """``loop=True`` without ``steps`` turns endlessly, 8 different frames per turn, until another call takes over the ring.

    - Covers: a turn of 8 steps repeating the first frame twice in a row at the wrap, a loop that does not restart, or a loop that
      the ``fill`` does not end.
    - How: ``abcdefgh`` with a ``fill`` during the 20th wait. The 20 frames drawn before it are the 8 rotations, repeated 2.5 times;
      no two frames in a row are equal; the token is expired and not completed.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    slept = []

    async def sleep_ms(ms):
        slept.append(ms)
        if len(slept) == 20:
            ring.fill(_RED)
        await asyncio.sleep(0)

    monkeypatch.setattr(asyncio, "sleep_ms", sleep_ms, raising=False)
    token = await ring.scroll_rotate(PixelSequence("abcdefgh", color=_RING_COLORS), direction=direction, interval_ms=40, loop=True)
    picture = "abcdefgh"
    turn = [picture[-k:] + picture[:-k] if direction == CLOCKWISE else picture[k:] + picture[:k] for k in range(8)]
    frames = _ring_frames(made[0])[:-1]
    assert frames == (turn * 3)[:20]
    assert all(first != second for first, second in zip(frames, frames[1:]))
    assert (token.was_completed, token.is_expired) == (False, True)
    assert slept == [40] * 20


@pytest.mark.parametrize(
    ("argument", "value", "error"),
    [
        pytest.param("start", 1.5, TypeError, id="start-float"),
        pytest.param("start", True, TypeError, id="start-bool"),
        pytest.param("steps", -1, ValueError, id="steps-negative"),
        pytest.param("steps", 1.5, TypeError, id="steps-float"),
        pytest.param("steps", True, TypeError, id="steps-bool"),
        pytest.param("interval_ms", -1, ValueError, id="interval-negative"),
        pytest.param("interval_ms", 0.5, TypeError, id="interval-float"),
        pytest.param("loop", 1, TypeError, id="loop-not-bool"),
        pytest.param("direction", 0, ValueError, id="direction-zero"),
        pytest.param("direction", 2, ValueError, id="direction-two"),
        pytest.param("direction", 1.0, TypeError, id="direction-float"),
        pytest.param("direction", True, TypeError, id="direction-bool"),
    ],
)
async def test_scroll_rotate_rejects_a_bad_argument_before_the_ring_changes(monkeypatch, argument, value, error):
    """A bad argument raises with ``scroll_rotate()`` and the argument's name in the message, and leaves the lit picture alone.

    - Covers: a check that is missing, a message that names ``scroll_sequence()``, or a rejected call that still takes over the ring.
    - How: ``abcdefgh`` is lit; the call raises ``TypeError`` or ``ValueError``; the fake buffer saw no further store or ``show()``.
    """
    made = _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    picture = PixelSequence("abcdefgh", color=_RING_COLORS)
    ring.render_sequence(picture)
    shows, stores = made[0].shows, len(made[0].stores)
    with pytest.raises(error, match=rf"scroll_rotate\(\): '{argument}'"):
        await ring.scroll_rotate(picture, **{argument: value})
    assert (made[0].shows, len(made[0].stores)) == (shows, stores)


@pytest.mark.parametrize("direction", [pytest.param(CLOCKWISE, id="CLOCKWISE"), pytest.param(COUNTERCLOCKWISE, id="COUNTERCLOCKWISE")])
@pytest.mark.parametrize(
    ("letters", "start", "first_frame"),
    [
        pytest.param("abcdefghij", 0, "abcdefgh", id="longer-picture-truncated"),
        pytest.param("abc", 2, "..abc...", id="start-inside"),
        pytest.param("abcdef", 5, ".....abc", id="start-runs-off-the-end"),
        pytest.param("abcdef", -2, "cdef....", id="start-before-pixel-0"),
        pytest.param("abc", 8, "........", id="start-beyond-the-ring"),
        pytest.param("abc", -3, "........", id="picture-entirely-before-pixel-0"),
    ],
)
async def test_scroll_rotate_clips_the_picture_at_start_and_turns_only_what_is_shown(monkeypatch, sleep_ms_shim, direction, letters, start, first_frame):
    """The first frame is the picture clipped at ``start`` like ``render_sequence``; the turn moves exactly those colors.

    - Covers: a longer picture raising or wrapping around, a cell that is clipped away coming back during the turn, a wrong ``start`` sign,
      and a first frame that differs from ``render_sequence``.
    - How: the first frame is written out by hand, equals ``render_sequence(picture, start=start)``, and the next frames equal 8 calls of ``rotate``.
    """
    made = _install_neopixel(monkeypatch)
    picture = PixelSequence(letters, color=_RING_COLORS)
    ring = RainbowRing(port=StubPort())
    await ring.scroll_rotate(picture, start=start, direction=direction, interval_ms=0)
    turned = RainbowRing(port=StubPort())
    turned.render_sequence(picture, start=start)
    shown = [_ring_frames(made[1])[-1]]
    for _ in range(RAINBOW_RING_PIXELS):
        turned.rotate(direction)
        shown.append(_ring_frames(made[1])[-1])
    frames = _ring_frames(made[0])
    assert frames[0] == first_frame
    assert frames == shown


async def test_scroll_rotate_takes_its_options_by_name(monkeypatch):
    """``start``, ``steps``, ``direction``, ``interval_ms`` and ``loop`` are keyword-only, as on ``scroll_sequence``.

    - Covers: a call such as ``scroll_rotate(picture, 3)`` that would be read differently by two people.
    - How: the positional call raises ``TypeError``.
    """
    _install_neopixel(monkeypatch)
    ring = RainbowRing(port=StubPort())
    with pytest.raises(TypeError):
        await ring.scroll_rotate(PixelSequence("#"), 3)


def _lit_pixels(frame, count):
    """The indexes of the pixels of ``frame`` that show white, for a strip of ``count`` pixels."""
    return [index for index in range(count) if frame.get(index) == _WHITE]


def _expected_scroll_frames(start, steps, direction, frame_count):
    """Lit pixels of the first ``frame_count`` frames of a (repeated) scroll of one ``#`` on a 4-pixel strip.

    Frame ``j`` is trip frame ``j % (steps + 1)``. Its cell 0 lands on ``start + (j % (steps + 1)) * direction``; the pixel is
    lit only when it is on the strip. This multiplies where the code adds ``direction`` frame by frame.
    """
    frames = []
    for j in range(frame_count):
        pixel = start + (j % (steps + 1)) * direction
        frames.append([pixel] if 0 <= pixel < 4 else [])
    return frames


def _record_sleeps(monkeypatch, made, during_sleep=None):
    """Install an ``asyncio.sleep_ms`` stand-in and return the list it fills with ``(ms, shows so far)`` per sleep.

    ``shows so far`` is the ``show`` count of the newest fake pixel buffer, so it says how many frames were drawn when
    the sleep began. ``during_sleep(n)`` runs inside the ``n``-th sleep (counting from 1).
    """
    seen = []

    async def sleep_ms(ms):
        seen.append((ms, made[-1].shows))
        if during_sleep is not None:
            during_sleep(len(seen))
        await asyncio.sleep(0)

    monkeypatch.setattr(asyncio, "sleep_ms", sleep_ms, raising=False)
    return seen


@pytest.mark.parametrize("interval_ms", [0, 7])
@pytest.mark.parametrize("direction", [RIGHT, LEFT], ids=["RIGHT", "LEFT"])
@pytest.mark.parametrize("steps", [0, 1, 2, 3, 10])
async def test_scroll_draws_steps_plus_1_frames_and_waits_before_each_but_the_first(monkeypatch, steps, direction, interval_ms):
    """One trip draws ``steps + 1`` frames, ``direction`` apart, and waits ``interval_ms`` before every frame except the first.

    - Covers: a first frame that waits, a last frame that is missing or doubled, a wait after the last frame, a step of the wrong
      size or sign, a frame order that depends on where ``start`` is (before, on, and past the strip), or the interval not
      reaching the sleep (0 and 7 ms).
    - How: one white cell on 4 pixels, nine values of ``start`` from -12 to 12, ``steps`` 0 to 10, both directions. Lit pixels
      of every frame (interim values included) are compared with ``start + j * direction``. Each sleep records how many frames
      were drawn when it began: before the ``k``-th wait there are exactly ``k``. The token is completed, not expired.
    """
    made = _install_neopixel(monkeypatch)
    waits = _record_sleeps(monkeypatch, made)
    for start in (-12, -3, -1, 0, 1, 3, 4, 6, 12):
        waits.clear()
        strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
        pixels = made[-1]
        token = await strip.scroll_sequence(
            PixelSequence("#"), start=start, steps=steps, direction=direction, interval_ms=interval_ms
        )
        where = f"start={start}"
        assert [_lit_pixels(frame, 4) for frame in pixels.history] == _expected_scroll_frames(start, steps, direction, steps + 1), where
        assert waits == [(interval_ms, shows) for shows in range(1, steps + 1)], where
        assert pixels.shows == steps + 1, where
        assert (token.was_completed, token.is_expired) == (True, False), where


_TAKE_OVER_CASES = [
    pytest.param(steps, direction, loop, id=f"steps{steps}-{name}-{'loop' if loop else 'one-trip'}")
    for steps in (0, 1, 2, 3)
    for direction, name in ((RIGHT, "RIGHT"), (LEFT, "LEFT"))
    for loop in (False, True)
    if steps > 0 or loop  # ``steps=0`` without ``loop`` never waits, so there is nothing to take over in
]


@pytest.mark.parametrize(("steps", "direction", "loop"), _TAKE_OVER_CASES)
async def test_a_take_over_in_any_wait_ends_the_scroll_before_its_next_frame(monkeypatch, steps, direction, loop):
    """A call that takes the strip during any wait ends the scroll at once: no later frame, a ``Token`` expired, not completed.

    - Covers: a frame drawn after the take-over (a missing check after the sleep), a take-over in the very last wait of a trip
      that still draws that frame, one that does not stop a looped scroll, a repeated trip that does not start again at
      ``start`` or that skips its wait, or a looped trip of the wrong length.
    - How: the stand-in sleep calls ``fill`` during wait ``n``, for every ``n`` from 1 to the last wait of the trip (``steps``),
      or, with ``loop=True``, to one wait past three full trips. Three values of ``start``, both directions. The drawn lit pixels
      must be the first ``n`` frames of the expected sequence (a trip restarts at ``start``), then the fill. The sleeps are
      exactly ``n``, each ``interval_ms`` long, and wait ``k`` began after ``k`` frames.
    """
    made = _install_neopixel(monkeypatch)
    current = {}
    waits = _record_sleeps(monkeypatch, made, during_sleep=lambda n: current["strip"].fill(_RED) if n == current["n"] else None)
    last_wait = 3 * (steps + 1) + 1 if loop else steps
    for start in (-2, 0, 2):
        for n in range(1, last_wait + 1):
            waits.clear()
            strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
            current.update(strip=strip, n=n)
            pixels = made[-1]
            token = await strip.scroll_sequence(
                PixelSequence("#"), start=start, steps=steps, direction=direction, interval_ms=5, loop=loop
            )
            where = f"start={start}, take-over in wait {n}"
            drawn = [_lit_pixels(frame, 4) for frame in pixels.history]
            assert drawn == _expected_scroll_frames(start, steps, direction, n) + [[]], where
            assert pixels.filled == _RED, where
            assert waits == [(5, shows) for shows in range(1, n + 1)], where
            assert (token.was_completed, token.is_expired) == (False, True), where


async def test_a_take_over_by_another_task_ends_a_running_scroll(monkeypatch):
    """A second task that takes the strip while a long looped scroll runs ends the scroll, and its picture stays.

    - Covers: a scroll that ignores a take-over made between two of its awaits, or that draws once more afterwards.
    - How: the stand-in sleep only yields. A second task yields five times, then calls ``set_pixel(0, red)``. The scroll
      (50 steps, ``loop=True``) returns with an expired token after a few frames, and the red pixel is the newest frame.
    """
    made = _install_neopixel(monkeypatch)
    _record_sleeps(monkeypatch, made)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    async def take_over():
        for _ in range(5):
            await asyncio.sleep(0)
        strip.set_pixel(0, _RED)

    other = asyncio.create_task(take_over())
    token = await strip.scroll_sequence(PixelSequence("#"), steps=50, interval_ms=1, loop=True)
    await other
    frames = made[0].history
    assert 1 < len(frames) < 50
    assert frames[-1][0] == _RED
    assert (token.was_completed, token.is_expired) == (False, True)


@pytest.mark.parametrize("steps", [0, 1])
async def test_a_looped_scroll_that_misses_its_take_over_fails_instead_of_hanging(monkeypatch, steps):
    """A looped scroll ends at a take-over; a scroll that does not end fails here after a few draws instead of hanging the run.

    - Covers: a loop that ignores expiry (it keeps waiting after the take-over), or a repeated trip that skips its wait (at
      ``steps=0`` it never awaits, so it never yields). Either one would hang the test run with no failure to read.
    - How: the stand-in sleep fills the strip during wait 3, so the scroll must end after three frames and the fill (4 draws,
      3 waits). Two caps turn a runaway into a failure: ``show`` raises ``AssertionError`` on the 10th draw, and the stand-in
      sleep on the 10th wait.
    - Maintainer: the caps are this test's only guard against a hang. Keep both, and keep ``steps=0`` among the cases.
    """
    made = _install_neopixel(monkeypatch)
    real_show = FakePixels.show

    def capped_show(self):
        real_show(self)
        assert self.shows < 10, "runaway scroll: it kept drawing after the take-over"

    monkeypatch.setattr(FakePixels, "show", capped_show)

    def take_over_in_wait_3(n):
        assert n < 10, "runaway scroll: it kept waiting after the take-over"
        if n == 3:
            strip.fill(_RED)

    _record_sleeps(monkeypatch, made, during_sleep=take_over_in_wait_3)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await strip.scroll_sequence(PixelSequence("#"), start=0, steps=steps, direction=RIGHT, interval_ms=5, loop=True)
    assert [_lit_pixels(frame, 4) for frame in made[0].history] == _expected_scroll_frames(0, steps, RIGHT, 3) + [[]]
    assert (token.was_completed, token.is_expired) == (False, True)


async def test_a_scroll_waits_in_pieces_of_at_most_47_ms_between_frames(monkeypatch):
    """A long ``interval_ms`` is slept in pieces of at most 47 ms, with the clock deciding where each wait ends.

    - Covers: a wait of the whole interval in one sleep, which a take-over cannot interrupt, or an interval that is added up
      from the pieces instead of read from the clock.
    - How: a fake clock; two steps with ``interval_ms=100``. Each wait is 47, 47 and 6 ms, and the token completes.
    """
    made = _install_neopixel(monkeypatch)
    clock = _Clock()
    _install_clock(monkeypatch, clock)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    token = await strip.scroll_sequence(PixelSequence("#"), steps=2, interval_ms=100)
    assert clock.slept == [47, 47, 6] * 2
    assert made[0].shows == 3
    assert (token.was_completed, token.is_expired) == (True, False)


@pytest.mark.parametrize("loop", [False, True], ids=["one-trip", "loop"])
async def test_a_take_over_during_a_long_interval_ends_the_scroll_within_one_piece(monkeypatch, loop):
    """A call that takes the strip during a long wait ends the scroll at the end of the current 47 ms piece, with no further frame.

    - Covers: a scroll that sleeps the whole ``interval_ms`` before it notices the take-over (a late return), or one that draws
      once more after it.
    - How: ``interval_ms=10_000``; a ``fill`` inside the second piece of the first wait. The pieces are 47, 47, then 0. Only the
      first frame was drawn, then the fill stays. The token is expired, not completed.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    clock = _Clock(during_sleep=lambda n: strip.fill(_RED) if n == 2 else None)
    _install_clock(monkeypatch, clock)
    token = await strip.scroll_sequence(PixelSequence("#"), steps=3, interval_ms=10_000, loop=loop)
    assert clock.slept == [47, 47, 0]
    assert [_lit_pixels(frame, 4) for frame in made[0].history] == [[0], []]
    assert made[0].filled == _RED
    assert (token.was_completed, token.is_expired) == (False, True)


def _scroll_docstring_program():
    """The code of the one example program in the ``scroll_sequence`` docstring, without its indentation."""
    blocks = PlanetXNeoPixel.scroll_sequence.__doc__.split("```")[1::2]
    programs = [textwrap.dedent(block) for block in blocks if "from planetx import" in block]
    assert len(programs) == 1
    return programs[0]


async def test_the_scroll_docstring_example_rotates_the_four_colors_toward_pixel_0(monkeypatch):
    """The program in the ``scroll_sequence`` docstring runs as written and turns ``ABCD`` toward pixel 0 until stopped.

    - Covers: an example with a wrong import, name, direction or step count, or one that stops after one trip.
    - How: the example's text is run inside an ``async def`` with ``J1`` replaced by a stub port. The seventh wait cancels
      the task. The frames are ``ABCD BCDA CDAB DABC`` and around again (seven of them), each wait is the default 150 ms, slept
      in pieces of 47, 47, 47 and 9 ms.
    """
    made = _install_neopixel(monkeypatch)
    monkeypatch.setattr(Nezha2, "J1", StubPort())
    namespace = {}
    exec("async def main():\n" + textwrap.indent(_scroll_docstring_program(), "    "), namespace)
    holder = {}
    clock = _Clock(during_sleep=lambda n: holder["task"].cancel() if n == 25 else None)  # first piece of the seventh wait
    _install_clock(monkeypatch, clock)
    holder["task"] = asyncio.create_task(namespace["main"]())
    with pytest.raises(asyncio.CancelledError):
        await holder["task"]
    assert [_letters(frame, 4, _ROTATION_NAMES) for frame in made[0].history] == ["ABCD", "BCDA", "CDAB", "DABC", "ABCD", "BCDA", "CDAB"]
    assert clock.slept == [47, 47, 47, 9] * 6 + [47]


def test_deinit_releases_the_firmware_strip_once_and_later_drawing_raises(monkeypatch):
    """``deinit`` calls the firmware ``deinit`` once; calling it again is harmless; a later drawing call raises.

    - Covers: a pin never released, a second ``deinit`` crashing, or a drawing call after ``deinit`` silently doing nothing,
      in particular ``set_pixel`` outside the strip, which never touches the pixel buffer.
    - How: the fake counts ``deinit`` calls. ``deinit`` leaves ``_pixels`` and ``_token`` as ``None`` (the documented
      convention). After it, ``fill``, ``set_pixel`` on, past and before the strip, ``rotate``, ``clear``, ``render_sequence``,
      ``show_sequence``, ``scroll_sequence``, ``render_pattern``, ``show_pattern`` and ``set_brightness`` each raise.
      ``pixel_count`` is still readable.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.deinit()
    assert (strip._pixels, strip._token) == (None, None)
    strip.deinit()
    assert made[0].deinits == 1
    for draw in (
        lambda: strip.fill(_RED),
        lambda: strip.set_pixel(0, _RED),
        lambda: strip.set_pixel(4, _RED),
        lambda: strip.set_pixel(-1, _RED),
        lambda: asyncio.run(strip.show_sequence(PixelSequence("#"), duration_ms=0)),
        lambda: asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, interval_ms=0)),
        lambda: strip.rotate(1),
        lambda: strip.clear(),
        lambda: strip.render_sequence(PixelSequence("#")),
        lambda: strip.render_pattern("#"),
        lambda: asyncio.run(strip.show_pattern("#", duration_ms=0)),
        lambda: strip.set_brightness(0.1),
    ):
        with pytest.raises((AttributeError, TypeError)):
            draw()
    assert strip.pixel_count == 4


def test_deinit_frees_the_jack_even_if_pixel_deinit_fails(monkeypatch):
    """A firmware error while shutting the strip down does not keep the jack claimed.

    - Covers: ``deinit`` leaving the GPIO jack blocked after ``NeoPixel.deinit`` raises.
    - How: the fake ``deinit`` raises ``OSError``; ``strip.deinit()`` returns; a new strip on the same port constructs.
    """
    made = _install_neopixel(monkeypatch)
    port = Port("strip", ("analog", "digital"), analog_pin="analog")
    strip = PlanetXNeoPixel(port=port, pixel_count=2)

    def broken():
        raise OSError("pin busy")

    made[0].deinit = broken
    strip.deinit()
    second = PlanetXNeoPixel(port=port, pixel_count=2)
    second.deinit()
