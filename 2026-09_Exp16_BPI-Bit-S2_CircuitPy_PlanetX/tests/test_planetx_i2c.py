"""The shared Nezha2 I2C bus (``Nezha2.I2C``) and ``I2CDevice``: host checks with a fake ``busio``."""

import types

import pytest

from planetx import CLOCKWISE, I2CDevice, Nezha2, PlanetXSmartMotor
from planetx.ports import I2CBus, MotorPort


class LockingBus:
    """A stand-in for ``busio.I2C``: records the order of lock, write, read and unlock calls."""

    def __init__(self, scl=None, sda=None, *, frequency=None):
        self.args = (scl, sda, frequency)
        self.events = []
        self.locked = False
        self.deinited = False
        self.answers = [0x10, 0x3C]

    def try_lock(self):
        self.events.append("lock")
        self.locked = True
        return True

    def unlock(self):
        self.events.append("unlock")
        self.locked = False

    def writeto(self, address, buf):
        assert self.locked, "write without the lock"
        self.events.append(("write", address, bytes(buf)))

    def readfrom_into(self, address, buf):
        assert self.locked, "read without the lock"
        self.events.append(("read", address, len(buf)))
        for i in range(len(buf)):
            buf[i] = i + 1

    def scan(self):
        assert self.locked, "scan without the lock"
        return self.answers

    def deinit(self):
        self.deinited = True


@pytest.fixture
def fake_busio(monkeypatch):
    """Fake ``busio`` that counts the buses opened, and wire pins on ``Nezha2.I2C`` with a fresh, unopened bus."""
    opened = []

    def I2C(scl, sda, *, frequency):
        bus = LockingBus(scl, sda, frequency=frequency)
        opened.append(bus)
        return bus

    monkeypatch.setattr("planetx.ports.busio", types.SimpleNamespace(I2C=I2C))
    monkeypatch.setattr(Nezha2.I2C, "scl", "scl", raising=False)
    monkeypatch.setattr(Nezha2.I2C, "sda", "sda", raising=False)
    monkeypatch.setattr(Nezha2.I2C, "_bus", None)
    return opened


@pytest.mark.asyncio
async def test_all_motors_and_devices_share_one_bus(fake_busio):
    """Two motors and a sensor-style device open ``busio.I2C`` once, on the shared pins at 100 kHz.

    - Covers: each object opening its own bus and claiming the same two pins twice.
    - How: fake ``busio`` counts openings; two motors send their stop at construction and a frame each, a device writes.
    """
    m3 = PlanetXSmartMotor(port=Nezha2.M3)
    m4 = PlanetXSmartMotor(port=Nezha2.M4)
    sensor = I2CDevice(0x3C, port=Nezha2.I2C)
    m3.start(10, CLOCKWISE)
    m4.start(20, CLOCKWISE)
    sensor.write(b"\x01")
    assert [bus.args for bus in fake_busio] == [("scl", "sda", 100000)]
    writes = [e for e in fake_busio[0].events if isinstance(e, tuple)]
    assert [(e[0], e[1]) for e in writes] == [("write", 0x10)] * 4 + [("write", 0x3C)]


def test_every_motor_port_sits_on_the_nezha_bus():
    """``Nezha2.M1`` to ``Nezha2.M4`` all refer to ``Nezha2.I2C``.

    - Covers: a motor port wired to a different bus than the sensors.
    - How: identity check on ``MotorPort.i2c``.
    """
    assert all(port.i2c is Nezha2.I2C for port in (Nezha2.M1, Nezha2.M2, Nezha2.M3, Nezha2.M4))


@pytest.mark.asyncio
async def test_a_motor_uses_the_bus_of_its_own_port(fake_busio):
    """A motor port with its own bus and controller address sends there, and the Nezha2 bus is not opened.

    - Covers: a hard-coded ``Nezha2.I2C`` in the motor, which would block another board's motor ports.
    - How: a made-up ``MotorPort`` at address ``0x22`` on a second ``I2CBus`` whose real bus is a fake; the frame lands there, addressed to ``0x22``.
    """
    other = I2CBus("SCL2", "SDA2")
    other._bus = LockingBus()
    motor = PlanetXSmartMotor(port=MotorPort("M1", 1, other, 0x22))
    motor.start(10, CLOCKWISE)
    assert any(isinstance(e, tuple) and e[0] == "write" and e[1] == 0x22 for e in other._bus.events)
    assert fake_busio == []


def test_scan_lists_the_answering_addresses_under_the_lock(fake_busio):
    """``Nezha2.I2C.scan()`` returns a list of integers and releases the lock afterwards.

    - Covers: a scan that forgets to unlock, or returns the bus's own object.
    - How: ``init()``, then a scan; the fake bus answers ``0x10`` and ``0x3C``; the events show lock, then unlock.
    """
    Nezha2.I2C.init()
    assert Nezha2.I2C.scan() == [0x10, 0x3C]
    assert fake_busio[0].events == ["lock", "unlock"]


def test_scan_needs_an_open_bus(fake_busio):
    """Scanning a bus that is not open raises a ``RuntimeError`` that says what to do.

    - Covers: an obscure ``'NoneType' object has no attribute`` from a bus that was never opened.
    - How: no ``init()``; ``bus`` is ``None`` and ``scan()`` raises; nothing was opened.
    """
    assert Nezha2.I2C.bus is None
    with pytest.raises(RuntimeError, match="not open.*init"):
        Nezha2.I2C.scan()
    assert fake_busio == []


def test_deinit_closes_the_bus_and_init_opens_a_new_one(fake_busio):
    """``deinit()`` frees the pins and leaves ``bus`` as ``None``; devices created earlier refuse to work until ``init()`` opens a new bus.

    - Covers: pins staying claimed after ``deinit``, a closed bus being reused, or a silent reopen.
    - How: a device writes, ``deinit``, the same device raises ``RuntimeError``, ``init``, it writes again; two buses opened, the first one
      deinitialised; a second ``deinit`` is harmless.
    """
    device = I2CDevice(0x3C, port=Nezha2.I2C)
    device.write(b"\x00")
    Nezha2.I2C.deinit()
    assert Nezha2.I2C.bus is None and fake_busio[0].deinited
    with pytest.raises(RuntimeError, match="already deinitialized"):
        device.write(b"\x00")
    Nezha2.I2C.init()
    device.write(b"\x00")
    assert len(fake_busio) == 2
    Nezha2.I2C.deinit()
    Nezha2.I2C.deinit()


def test_write_then_read_holds_the_lock_for_the_whole_exchange(fake_busio):
    """The request, the pause and the read happen inside one lock; the reply is filled into the caller's buffer.

    - Covers: another command slipping between a read request and its reply.
    - How: events are exactly lock, write, read, unlock.
    """
    buf = bytearray(2)
    I2CDevice(0x3C, port=Nezha2.I2C).write_then_read(b"\x01", buf, settle_s=0)
    assert fake_busio[0].events == ["lock", ("write", 0x3C, b"\x01"), ("read", 0x3C, 2), "unlock"]
    assert bytes(buf) == b"\x01\x02"


def test_readinto_fills_the_buffer_under_the_lock(fake_busio):
    """``readinto`` fills the caller's buffer and holds the lock for that read.

    - Covers: a successful read that never fills ``buf``, or a read without the lock.
    - How: fake bus writes ``1, 2, 3``; events are lock, read, unlock.
    """
    buf = bytearray(3)
    I2CDevice(0x3C, port=Nezha2.I2C).readinto(buf)
    assert bytes(buf) == b"\x01\x02\x03"
    assert fake_busio[0].events == ["lock", ("read", 0x3C, 3), "unlock"]


def test_write_then_read_honours_settle(fake_busio, monkeypatch):
    """A non-zero ``settle_s`` waits while the lock is still held.

    - Covers: the wait happening after unlock, or a non-zero settle skipping ``time.sleep``.
    - How: fake ``time.sleep`` records the seconds and whether the bus is locked; then the same lock, write, read, unlock order.
    """
    seen = []

    def sleep(seconds):
        seen.append((seconds, fake_busio[0].locked))

    monkeypatch.setattr("planetx.i2c.time", types.SimpleNamespace(sleep=sleep))
    buf = bytearray(2)
    I2CDevice(0x3C, port=Nezha2.I2C).write_then_read(b"\x01", buf, settle_s=0.01)
    assert seen == [(0.01, True)]
    assert fake_busio[0].events == ["lock", ("write", 0x3C, b"\x01"), ("read", 0x3C, 2), "unlock"]
    assert bytes(buf) == b"\x01\x02"


def test_the_lock_is_released_when_a_write_fails(fake_busio):
    """An I2C error still unlocks the bus.

    - Covers: a failed write leaving the bus locked for everyone else.
    - How: the fake raises ``OSError`` on write; the last event is ``unlock``.
    """
    def broken(address, buf):
        raise OSError("no device")

    device = I2CDevice(0x3C, port=Nezha2.I2C)
    device.write(b"\x00")
    fake_busio[0].writeto = broken
    with pytest.raises(OSError):
        device.write(b"\x00")
    assert fake_busio[0].events[-1] == "unlock"


@pytest.mark.asyncio
async def test_a_bus_locked_by_other_code_raises_instead_of_waiting(fake_busio):
    """If other code holds the bus lock, a device, a motor and ``scan()`` raise ``RuntimeError`` at once and send nothing.

    - Covers: a spin on the lock that blocks the event loop, so the holder can never release it.
    - How: the fake refuses ``try_lock``; each call raises and the fake records no write and no unlock.
    """
    device = I2CDevice(0x3C, port=Nezha2.I2C)
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    bus = fake_busio[0]
    bus.events.clear()  # the stop that the motor sent at construction
    bus.try_lock = lambda: False
    for call in (lambda: device.write(b"\x00"), lambda: device.readinto(bytearray(2)), motor.stop, Nezha2.I2C.scan):
        with pytest.raises(RuntimeError, match="locked by other code"):
            call()
    with pytest.raises(RuntimeError, match="locked by other code"):
        motor.start(10, CLOCKWISE)
    assert bus.events == []


def test_a_port_that_is_not_an_i2c_port_is_refused():
    """``I2CDevice`` and ``PlanetXSmartMotor`` name the wrong kind of port in a ``TypeError``.

    - Covers: a GPIO port given to an I2C sensor, or an I2C port given to a motor, failing later with an obscure message.
    - How: ``Nezha2.J1`` for the device, ``Nezha2.I2C`` for the motor.
    """
    with pytest.raises(TypeError, match="I2C port.*J1"):
        I2CDevice(0x3C, port=Nezha2.J1)
    with pytest.raises(TypeError, match="motor port.*I2C"):
        PlanetXSmartMotor(port=Nezha2.I2C)


def test_creating_a_device_opens_the_bus_once(fake_busio):
    """The bus is not open before a device exists; creating devices and motors opens it exactly once.

    - Covers: opening the bus at import time, or once per device.
    - How: ``bus`` is ``None`` at first; a device and a motor are created; one bus was opened and ``bus`` is that object.
    """
    assert Nezha2.I2C.bus is None
    I2CDevice(0x3C, port=Nezha2.I2C)
    PlanetXSmartMotor(port=Nezha2.M4)
    assert len(fake_busio) == 1 and Nezha2.I2C.bus is fake_busio[0]


def test_creating_a_device_without_busio_names_the_missing_replacement(monkeypatch):
    """On the host without a fake ``busio``, creating a device or a motor fails right away and names what is missing.

    - Covers: a test that forgot its fake failing late or with an obscure message; a claimed port after a failed construction.
    - How: no fake ``busio`` (``None`` on the host): ``AssertionError`` naming ``ports.busio``; the motor port stays free.
    """
    monkeypatch.setattr(Nezha2.I2C, "_bus", None)
    with pytest.raises(AssertionError, match="ports.busio"):
        I2CDevice(0x3C, port=Nezha2.I2C)
    with pytest.raises(AssertionError, match="ports.busio"):
        PlanetXSmartMotor(port=Nezha2.M4)
    assert not Nezha2.M4.in_use



def test_a_second_motor_on_the_same_port_is_refused(fake_busio):
    """Two motor objects on one port would each track their own zero mark and command for one shaft, so the second is refused.

    - Covers: accidental construction of two ``PlanetXSmartMotor`` on the same port; other ports stay free.
    - How: two motors on ``Nezha2.M4`` raise ``ValueError`` naming the port and ``deinit``; a motor on ``Nezha2.M3`` works.
    """
    first = PlanetXSmartMotor(port=Nezha2.M4)
    with pytest.raises(ValueError, match="M4 is already in use.*deinit"):
        PlanetXSmartMotor(port=Nezha2.M4)
    PlanetXSmartMotor(port=Nezha2.M3)
    assert first is not None


def test_a_failed_construction_leaves_the_port_free(fake_busio):
    """The port is claimed as the last step of the constructor.

    - Covers: a constructor that fails half way and blocks the port for the rest of the run.
    - How: a wrong port type raises ``TypeError``; the real port is still free afterwards.
    """
    with pytest.raises(TypeError):
        PlanetXSmartMotor(port=Nezha2.I2C)
    assert not Nezha2.M4.in_use
    PlanetXSmartMotor(port=Nezha2.M4)


@pytest.mark.asyncio
async def test_deinit_stops_the_shaft_frees_the_port_and_retires_the_object(fake_busio):
    """``deinit()`` sends a stop frame, expires the running token, frees the port and makes the old object unusable.

    - Covers: a port that stays claimed after ``deinit``, a motor left running, and a retired object still sending frames.
    - How: ``start``, then ``deinit``; the last frame on the bus is the stop opcode ``0x5F``, the token is expired, a new motor on the
      same port is accepted, the old one raises ``RuntimeError``, and a second ``deinit`` does nothing.
    """
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    token = motor.start(10, CLOCKWISE)
    motor.deinit()
    writes = [e for e in fake_busio[0].events if isinstance(e, tuple) and e[0] == "write"]
    assert writes[-1][2][4] == 0x5F
    assert token.is_expired
    assert not Nezha2.M4.in_use
    with pytest.raises(RuntimeError, match="deinitialized"):
        motor.start(10, CLOCKWISE)
    motor.deinit()
    PlanetXSmartMotor(port=Nezha2.M4)


@pytest.mark.asyncio
async def test_deinit_frees_the_port_even_if_the_stop_frame_fails(fake_busio):
    """A bus error while stopping does not keep the port claimed.

    - Covers: ``deinit`` leaving the port blocked when the motor is unplugged.
    - How: the fake bus raises ``OSError`` on write; ``deinit`` raises it, and the port is free.
    """
    motor = PlanetXSmartMotor(port=Nezha2.M4)
    motor.start(10, CLOCKWISE)

    def broken(address, buf):
        raise OSError("no device")

    fake_busio[0].writeto = broken
    with pytest.raises(OSError):
        motor.deinit()
    assert not Nezha2.M4.in_use
