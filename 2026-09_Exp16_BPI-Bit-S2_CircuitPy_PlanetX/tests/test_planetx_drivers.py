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
import types

import pytest

from planetx import (
    CLOCKWISE,
    COUNTERCLOCKWISE,
    DEGREES,
    J1,
    J2,
    J3,
    M1,
    M4,
    SHORTEST,
    PlanetXCrashSensor,
    PlanetXLightSensor,
    PlanetXNeoPixel,
    PlanetXRainbowRing,
    PlanetXSmartMotor,
)
from planetx.motor import _fill, _encode_path_to_byte, _firmware_degrees_from, laps_per_sec
from planetx.neopixel import (
    CLOCKWISE as SCROLL_CLOCKWISE,
    COUNTERCLOCKWISE as SCROLL_COUNTERCLOCKWISE,
    LEFT,
    RAINBOW_RING_PIXELS,
    RIGHT,
    PixelSequence,
    hsl,
)
from buttons import Button
from planetx.ports import M2, M3, MotorPort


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
    """Records 8-byte frames. ``reads`` are consumed by encoder reads."""

    def __init__(self, reads=None):
        self.writes = []
        self.reads = list(reads or [])
        self.read_sizes = []

    def write(self, buf):
        self.writes.append(bytes(buf))

    def readinto(self, buf):
        self.read_sizes.append(len(buf))
        payload = self.reads.pop(0) if self.reads else b"\x00\x00\x00\x00"
        for i in range(len(buf)):
            buf[i] = payload[i] if i < len(payload) else 0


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


class StubPort:
    def __init__(self):
        self.pins = ("analog", "digital")
        self.p_numbers = (2, 12)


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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))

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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))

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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
    with pytest.raises(ValueError, match="measurements"):
        await light.average_lux(0)
    with pytest.raises(ValueError, match="measurements"):
        await light.average_lux(-1)
    with pytest.raises(TypeError, match="measurements"):
        await light.average_lux(True)


def test_light_sensor_rejects_digital_jack():
    """J3 has no analog wire.

    - Covers: constructing a light sensor on J3/J4.
    - How: ``PlanetXLightSensor(port=J3)`` raises ``ValueError``.
    """
    with pytest.raises(ValueError, match="J1 or J2"):
        PlanetXLightSensor(port=J3)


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
    ring = PlanetXRainbowRing(port=StubPort())
    pixels = made[0]
    assert ring._pin == "digital"
    assert ring.pixel_count == 8
    assert RAINBOW_RING_PIXELS == 8
    assert J2.p_numbers[1] == 12
    assert J1.p_numbers[1] == 8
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
    light = PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
    assert opened[0].pin == "analog"
    assert light.lux() == 14000
    light.deinit()
    assert opened[0].deinited is True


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
    PlanetXRainbowRing(port=StubPort())
    assert seen == [("digital", RAINBOW_RING_PIXELS, 0.20, False)]


def test_motor_opens_the_shared_i2c_bus_once(monkeypatch):
    """Without ``bus=``, the first command opens ``busio.I2C`` on the shared SCL/SDA pins at 100 kHz, and reuses it.

    - Covers: the real-hardware bus path, a wrong frequency, or opening a new bus per command.
    - How: fake ``busio`` and a fake shared ``I2C`` pin pair; two ``start`` calls, one bus, two frames.
    """
    opened = []

    class I2C(FakeBus):
        def __init__(self, scl, sda, *, frequency):
            super().__init__()
            opened.append((scl, sda, frequency, self))

    monkeypatch.setattr("planetx.motor.busio", types.SimpleNamespace(I2C=I2C))
    monkeypatch.setattr("planetx.motor.I2C", types.SimpleNamespace(scl="scl", sda="sda"))
    motor = PlanetXSmartMotor(port=M4)
    motor.start(10, CLOCKWISE)
    motor.start(20, CLOCKWISE)
    assert [(scl, sda, frequency) for scl, sda, frequency, _bus in opened] == [("scl", "sda", 100000)]
    assert len(opened[0][3].writes) == 2


def test_unreplaced_hardware_modules_fail_with_a_clear_message():
    """In the test environment ``analogio``, ``neopixel`` and ``busio`` are ``None`` and say so when used.

    - Covers: a test that forgot its fake failing with ``'NoneType' has no attribute ...``.
    - How: no fakes; each constructor or first bus use raises ``AssertionError`` naming the missing replacement.
    """
    with pytest.raises(AssertionError, match="light.analogio"):
        PlanetXLightSensor(port=types.SimpleNamespace(analog_p_number=1, analog_pin="analog"))
    with pytest.raises(AssertionError, match="planetx.neopixel.neopixel"):
        PlanetXRainbowRing(port=StubPort())
    with pytest.raises(AssertionError, match="motor.busio"):
        PlanetXSmartMotor(port=M4).start(10, CLOCKWISE)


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


def test_motor_ports_are_indexes():
    """M1–M4 carry motor numbers 1–4 and are not jacks.

    - Covers: storing a GPIO pin on a motor port.
    - How: ``index`` and ``isinstance(..., MotorPort)``.
    """
    assert (M1.index, M2.index, M3.index, M4.index) == (1, 2, 3, 4)
    assert isinstance(M4, MotorPort)
    assert not hasattr(M4, "pins")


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
    """Students read the bookmarked coordinate with ``angle`` only.

    - Covers: a second ``relative_angle`` that repeats ``angle``.
    - How: the name is absent on the class.
    """
    assert not hasattr(PlanetXSmartMotor, "relative_angle")


def test_set_zero_shifts_bookmark_without_encoder_opcode():
    """``set_zero(45)`` stops the motor and does not send opcode 0x1D.

    - Covers: sending the firmware zero command from ``set_zero``.
    - How: the only write is opcode ``0x5F``.
    """
    bus = FakeBus(reads=[_tenths(55)])
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0, poll_s=0)
    motor.set_zero(45)
    assert bus.writes[-1][4] == 0x5F
    assert all(frame[4] != 0x1D for frame in bus.writes)


@pytest.mark.asyncio
async def test_go_to_adds_bookmark_to_firmware_angle():
    """``go_to(10)`` after ``set_zero(45)`` commands firmware angle 55.

    - Covers: sending the student angle straight to 0x5D.
    - How: the 0x5D frame's split 16-bit value is 55; the wait read reports 55°.
    """
    bus = FakeBus(reads=[_tenths(55)])
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0, poll_s=0)
    motor.set_zero(45)
    token = await motor.go_to(10)
    frame = next(item for item in reversed(bus.writes) if item[4] == 0x5D)
    assert frame[4] == 0x5D
    assert frame[6] == _encode_path_to_byte(SHORTEST)
    assert ((frame[5] << 8) | frame[7]) == 55
    assert token.was_completed is True
    assert token.is_expired is False
    motor.stop()
    assert token.was_completed is True
    assert token.is_expired is True


def test_stop_expires_start_token_with_one_stop_frame():
    """``stop`` expires the token from ``start`` and writes opcode 0x5F once.

    - Covers: ``stop`` returning a token, or a waiter sending a second stop.
    - How: one 0x60 frame, then one 0x5F frame; the start token is expired.
    """
    bus = FakeBus()
    motor = PlanetXSmartMotor._for_test(M1, bus, settle_s=0)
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
async def test_bad_argument_does_not_take_the_motor():
    """A rejected argument leaves the running command and sends nothing new.

    - Covers: claiming the motor, then raising, so a waiting move is told someone took over.
    - How: one ``start``. Bad speed, direction, amount, angle, and ``degrees`` raise.
      The start token stays current. The only frame is still the ``0x60``.
    """
    bus = FakeBus()
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0, poll_s=0)
    held = motor.start(10, CLOCKWISE)
    with pytest.raises(ValueError, match="speed"):
        motor.start(-1, CLOCKWISE)
    with pytest.raises(ValueError, match="direction"):
        motor.start(10, 9)
    with pytest.raises(ValueError, match="speed"):
        await motor.turn(10, CLOCKWISE, speed=101)
    with pytest.raises(TypeError):
        await motor.turn(1.5, CLOCKWISE)
    with pytest.raises(ValueError, match="direction"):
        await motor.go_to(10, direction=9, speed=40)
    with pytest.raises(TypeError):
        await motor.go_to("north")
    with pytest.raises(ValueError, match="direction"):
        await motor.go_zero(direction=9)
    with pytest.raises(TypeError):
        motor.set_zero("x")
    assert held.is_expired is False
    assert held.was_completed is False
    assert [frame[4] for frame in bus.writes] == [0x60]


@pytest.mark.asyncio
async def test_stop_during_turn_leaves_was_completed_false():
    """``stop`` during ``turn`` expires that token and does not mark it finished.

    - Covers: a cut-off move reporting ``was_completed``.
    - How: the first wait sleep calls ``stop``. The shaft read stays at 0°.
    """
    bus = FakeBus(reads=[_tenths(0), _tenths(0)])
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0, poll_s=0)

    async def sleep_ms(ms):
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
async def test_a_clock_jump_does_not_finish_a_position_turn(monkeypatch):
    """A position ``turn`` does not finish because the clock jumped. It ends when another command takes the motor.

    - Covers: a host deadline that marks the token completed without arrival.
    - How: the clock jumps 10 s on the first sleep, and that sleep calls ``stop``. The encoder stays at 0°.
    """
    now = {"t": 0.0}
    monkeypatch.setattr("planetx.motor.time.monotonic", lambda: now["t"])

    bus = FakeBus()
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0, poll_s=0)

    async def sleep_ms(ms):
        now["t"] += 10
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


def test_speed_reads_two_bytes_and_angle_reads_four():
    """``speed`` reads the 2-byte reply. ``angle`` reads the 4-byte reply.

    - Covers: both reads using a 4-byte buffer.
    - How: raw 360 is 1.0 laps/s. The following angle read is 12°.
    """
    bus = FakeBus(reads=[(360).to_bytes(2, "little"), (360).to_bytes(2, "little"), _tenths(12)])
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0)
    assert motor.angular_velocity() == 360
    assert motor.speed() == pytest.approx(1.0)
    assert motor.angle() == 12
    assert bus.read_sizes == [2, 2, 4]


def test_angular_velocity_keeps_degrees_per_second():
    """``angular_velocity`` is the raw degree count. ``speed`` steps by 0.01 rotation per second.

    - Covers: returning the coarse rotations value from ``angular_velocity``.
    - How: raw 100 is 100 degrees per second and 0.27 rotations per second.
    """
    bus = FakeBus(reads=[(100).to_bytes(2, "little"), (100).to_bytes(2, "little")])
    motor = PlanetXSmartMotor._for_test(M4, bus, settle_s=0)
    assert motor.angular_velocity() == 100
    assert motor.speed() == pytest.approx(0.27)


def test_firmware_tenths_round_and_speed_formula():
    """Encoder tenths round to degrees. Speed uses the MakeCode laps/sec formula.

    - Covers: truncating tenths, treating a negative encoder word as a large unsigned value, or the MicroPython ``raw * 0.0926`` speed.
    - How: 555 tenths → 56°; −10 tenths in a 4-byte word and in a 2-byte word → 359°; raw 360 → 1.0 laps/s.
    """
    assert _firmware_degrees_from((555).to_bytes(4, "little", signed=True)) == 56
    assert _firmware_degrees_from((-10).to_bytes(4, "little", signed=True)) == 359
    assert _firmware_degrees_from((-10).to_bytes(2, "little", signed=True)) == 359
    assert laps_per_sec(360) == pytest.approx(1.0)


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
    assert J3.p_numbers[1] == 14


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
    ring = PlanetXRainbowRing(port=StubPort())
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
    ring = PlanetXRainbowRing(port=StubPort())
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
    ring = PlanetXRainbowRing(port=StubPort())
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

    - Covers: treating ``True`` as ``1``, or accepting the motor ``COUNTERCLOCKWISE``.
    - How: ``True`` raises ``TypeError``. ``2`` raises ``ValueError``. No lamp changes.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    with pytest.raises(TypeError, match="direction"):
        asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, direction=True))
    with pytest.raises(ValueError, match="direction"):
        asyncio.run(strip.scroll_sequence(PixelSequence("#"), steps=1, direction=COUNTERCLOCKWISE))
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
    ring = PlanetXRainbowRing(port=StubPort())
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
    - How: fill red, then ``set_pixel(-1)``. The red fill is still the recorded color. No new pixel write.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)
    strip.fill(_RED)
    shows = made[0].shows
    strip.set_pixel(-1, _WHITE)
    assert made[0].shows == shows
    assert made[0].filled == _RED
    assert _lamps(made[0]) == [_RED] * 4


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
        pytest.param(lambda: PlanetXRainbowRing(port=StubPort(), brightness=1.0), ("digital", 8, 1.0, False), id="ring-full"),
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
        pytest.param(lambda: PlanetXRainbowRing(StubPort()), id="ring-positional"),
        pytest.param(lambda: PlanetXRainbowRing(port=StubPort(), pixel_count=8), id="ring-with-pixel_count"),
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
      or ``rotate(0)`` not cancelling, a stopped call drawing once more after it wakes (or crashing after ``deinit``), and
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
    strip_b = PlanetXRainbowRing(port=StubPort())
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
    monkeypatch, duration_ms, now, overshoot_ms, sleeps
):
    """A hold is slept in pieces of at most 47 ms, measured against the clock, then the pixels turn off.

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
    token = await strip.show_sequence(PixelSequence("#"), start=1, duration_ms=duration_ms)
    assert clock.slept == sleeps
    assert made[0].history[0] == {0: _OFF, 1: _WHITE, 2: _OFF, 3: _OFF}
    assert _lamps(made[0]) == [_OFF] * 4
    assert made[0].shows == 2
    assert (token.was_completed, token.is_expired) == (True, False)


async def test_a_take_over_during_a_long_hold_is_noticed_within_one_piece(monkeypatch):
    """A long hold notices a take-over at the end of the current 47 ms piece and returns at once.

    - Covers: waiting out the whole hold after being cancelled, or a last piece that is not shortened to 0.
    - How: a 1000 ms hold; a ``fill`` inside the second piece. The pieces are 47, 47, then 0. The fill stays.
    """
    made = _install_neopixel(monkeypatch)
    strip = PlanetXNeoPixel(port=StubPort(), pixel_count=4)

    def take_over(sleep_number):
        if sleep_number == 2:
            strip.fill(_RED)

    clock = _Clock(during_sleep=take_over)
    _install_clock(monkeypatch, clock)
    token = await strip.show_sequence(PixelSequence("#"), duration_ms=1000)
    assert clock.slept == [47, 47, 0]
    assert (token.was_completed, token.is_expired) == (False, True)
    assert _lamps(made[0]) == [_RED] * 4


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
    ring = PlanetXRainbowRing(port=StubPort())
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
    await strip.scroll_sequence(sequence, start=0, steps=3, direction=LEFT, interval_ms=100, loop=True)
    frames = [_letters(frame, 4, _ROTATION_NAMES) for frame in made[0].history[:-1]]
    assert frames == ["ABCD", "BCDA", "CDAB", "DABC"] * 2 + ["ABCD", "BCDA"]
    assert all(first != second for first, second in zip(frames, frames[1:]))


def test_deinit_releases_the_firmware_strip_once_and_later_drawing_raises(monkeypatch):
    """``deinit`` calls the firmware ``deinit`` once; calling it again is harmless; a later drawing call raises.

    - Covers: a pin never released, a second ``deinit`` crashing, or a drawing call after ``deinit`` silently doing nothing,
      in particular ``set_pixel`` outside the strip, which never touches the pixel buffer.
    - How: the fake counts ``deinit`` calls. ``deinit`` leaves ``_pixels`` and ``_token`` as ``None`` (the documented
      convention). After it, ``fill``, ``set_pixel`` on, past and before the strip, ``rotate``, ``clear``, ``render_sequence``,
      ``show_sequence``, ``scroll_sequence`` and ``set_brightness`` each raise.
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
        lambda: strip.set_brightness(0.1),
    ):
        with pytest.raises((AttributeError, TypeError)):
            draw()
