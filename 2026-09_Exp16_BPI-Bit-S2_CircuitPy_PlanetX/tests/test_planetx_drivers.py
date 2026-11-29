"""Host checks for the light sensor, rainbow ring, smart motor, and crash sensor.

Does not import ``board``, ``neopixel``, ``analogio``, or ``display.core``. In the test environment the
driver modules' ``analogio``, ``neopixel`` and ``busio`` are ``None``; tests that need them replace them
with fakes via ``monkeypatch.setattr("planetx.<module>.<name>", fake)``.
"""

import ast
import asyncio
import pathlib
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
    PlanetXRainbowRing,
    PlanetXSmartMotor,
)
from planetx.motor import _fill, _path_byte, firmware_degrees_from, laps_per_sec
from planetx.neopixel import RING_PIXELS, hsl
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

    def write(self, buf):
        self.writes.append(bytes(buf))

    def readinto(self, buf):
        payload = self.reads.pop(0) if self.reads else b"\x00\x00\x00\x00"
        for i in range(len(buf)):
            buf[i] = payload[i] if i < len(payload) else 0


class FakePixels:
    def __init__(self):
        self.brightness = 0.2
        self.colors = {}
        self.shows = 0
        self.filled = None

    def fill(self, color):
        self.filled = color

    def show(self):
        self.shows += 1

    def __setitem__(self, index, color):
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


def test_ring_uses_second_wire_and_eight_pixels():
    """The ring's data pin is ``port.pins[1]`` and the length is 8.

    - Covers: using the analog wire, or a strip length other than 8.
    - How: stub port; ``_pin`` is the second entry; ``count == RING_PIXELS == 8``.
    J2's second P-number is 12.
    """
    pixels = FakePixels()
    ring = PlanetXRainbowRing(port=StubPort(), pixels=pixels)
    assert ring._pin == "digital"
    assert ring.count == 8
    assert RING_PIXELS == 8
    assert J2.p_numbers[1] == 12
    assert J1.p_numbers[1] == 8
    ring.fill((255, 150, 0))
    assert pixels.filled == (255, 150, 0)
    assert pixels.shows == 1
    ring.off()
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
    """Without ``pixels=``, the strip is a firmware ``NeoPixel`` on ``port.pins[1]``, 8 pixels, default brightness.

    - Covers: the real-hardware construction path, wrong wire, or auto-writing every pixel change.
    - How: fake ``neopixel`` module recording its constructor arguments.
    """
    seen = []

    class NeoPixel(FakePixels):
        def __init__(self, pin, count, *, brightness, auto_write):
            super().__init__()
            seen.append((pin, count, brightness, auto_write))

    monkeypatch.setattr("planetx.neopixel.neopixel", types.SimpleNamespace(NeoPixel=NeoPixel))
    PlanetXRainbowRing(port=StubPort())
    assert seen == [("digital", RING_PIXELS, 0.20, False)]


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
    - How: ``_path_byte(CLOCKWISE) == 2`` and ``_path_byte(SHORTEST) == 1``.
    """
    assert _path_byte(SHORTEST) == 1
    assert _path_byte(CLOCKWISE) == 2
    assert _path_byte(COUNTERCLOCKWISE) == 3
    buf = bytearray(8)
    _fill(buf, 4, 0, 0x5D, 0, _path_byte(CLOCKWISE), 90)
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
    motor = PlanetXSmartMotor(port=M4, bus=bus, settle_s=0, poll_s=0)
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
    motor = PlanetXSmartMotor(port=M4, bus=bus, settle_s=0, poll_s=0)
    motor.set_zero(45)
    token = await motor.go_to(10)
    frame = next(item for item in reversed(bus.writes) if item[4] == 0x5D)
    assert frame[4] == 0x5D
    assert frame[6] == _path_byte(SHORTEST)
    assert ((frame[5] << 8) | frame[7]) == 55
    assert token.is_expired is False


def test_stop_expires_start_token_with_one_stop_frame():
    """``stop`` expires the token from ``start`` and writes opcode 0x5F once.

    - Covers: ``stop`` returning a token, or a waiter sending a second stop.
    - How: one 0x60 frame, then one 0x5F frame; the start token is expired.
    """
    bus = FakeBus()
    motor = PlanetXSmartMotor(port=M1, bus=bus, settle_s=0)
    token = motor.start(10, CLOCKWISE)
    assert token.is_expired is False
    assert bus.writes[-1][4] == 0x60
    assert bus.writes[-1][3] == CLOCKWISE
    assert bus.writes[-1][5] == 10
    motor.stop()
    assert token.is_expired is True
    assert bus.writes[-1][4] == 0x5F
    assert [frame[4] for frame in bus.writes] == [0x60, 0x5F]
    assert motor.stop() is None


def test_firmware_tenths_round_and_speed_formula():
    """Encoder tenths round to degrees. Speed uses the MakeCode laps/sec formula.

    - Covers: truncating tenths, treating a negative encoder word as a large unsigned value, or the MicroPython ``raw * 0.0926`` speed.
    - How: 555 tenths → 56°; −10 tenths → 359°; raw 360 → 1.0 laps/s.
    """
    assert firmware_degrees_from((555).to_bytes(4, "little", signed=True)) == 56
    assert firmware_degrees_from((-10).to_bytes(4, "little", signed=True)) == 359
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
