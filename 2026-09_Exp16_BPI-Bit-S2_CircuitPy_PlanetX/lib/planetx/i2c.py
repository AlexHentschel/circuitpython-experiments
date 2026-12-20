"""One I2C device on an I2C bus, for drivers of I2C sensors and motor controllers.

I2C is a two-wire bus with a clock wire (SCL) and a data wire (SDA). Many devices share the same two wires, and each device can be reached under a
unique address. Usually an I2C device defines its own address (see its datasheet). ``Nezha2.I2C.scan()`` lists the addresses that answer on the Nezha2
bus, so you can check what is connected (the bus has to be open: creating a motor or an ``I2CDevice`` opens it, or call ``Nezha2.I2C.init()``).

An ``I2CDevice`` represents one device: to initialize, you specify the device's address and the bus the device is connected to. The bus is passed
as ``port=``. All PlanetX I2C devices connected to the blue IIC interface ports of the Nezha V2 are wired together internally as one bus,
``Nezha2.I2C``. The controller for the PlanetX Smart Motors is also connected to this same bus, at address ``0x10``. Each motor port of the Nezha2
(e.g. ``Nezha2.M3``) knows this bus, so a motor finds its controller without being told about the bus.

Users rarely create an ``I2CDevice`` directly. It is the building block inside a sensor or motor class: that class receives ``port`` from its caller
and hands it on to its ``I2CDevice``. Here is a template for such a sensor class (the address ``0x3C`` and the register ``0x01`` are made up):
```
    from planetx import I2CDevice, Nezha2

    class SomeSensor:
        def __init__(self, *, port):
            self._device = I2CDevice(0x3C, port=port)
            self._buf = bytearray(2)

        def read(self):
            self._device.write_then_read(b"\\x01", self._buf, settle_s=0.004)  # ask for register 0x01, wait 4 ms, read 2 bytes
            return self._buf[0] << 8 | self._buf[1]

    sensor = SomeSensor(port=Nezha2.I2C)
    print(sensor.read())
```
Two devices with the same address on the same bus cannot be told apart. All Nezha2 I2C ports share one bus, so the port a device is plugged into
does not separate them, and the motor controller already uses address ``0x10``.
"""

from __future__ import annotations

import time

from .ports import I2CBus, _lock

try:  # CircuitPython: a millisecond counter that costs about 4.5 us per call and allocates nothing (measured on the BPI-Bit-S2)
    from supervisor import ticks_ms as _ticks_ms
except ImportError:  # host tests

    def _ticks_ms() -> int:
        return (time.monotonic_ns() // 1000000) & _TICKS_MASK


# ``supervisor.ticks_ms()`` counts milliseconds modulo 2**29. All stamp arithmetic below is done modulo that period, so it survives the wrap.
_TICKS_MASK = 0x1FFFFFFF
# No pause is longer than this many ticks (``I2CDevice.command`` allows ``pause_ms`` up to 7). A stamp further ahead than this has passed: the
# subtraction wrapped. An old stamp can look due again only after a full period of the counter (about 6.2 days), and then costs one extra wait.
_MAX_PAUSE_TICKS = 8


def _remaining(stamp: int) -> int:
    """Ticks until ``stamp``, or 0 when it has passed."""
    left = (stamp - _ticks_ms()) & _TICKS_MASK
    if 0 < left <= _MAX_PAUSE_TICKS:
        return left
    return 0


class _DeviceState:
    """What all ``I2CDevice`` objects for one address on one bus share: when the next read request, or the next frame of any kind, may go.

    ``not_before`` holds one stamp per cool-down channel (a number the caller chooses, see ``I2CDevice.command``): no read request on that
    channel before it. Channel 0 is the whole device. A command on channel 0 stamps every channel, a command on channel ``n`` stamps only
    channel ``n``, and a read waits for its own channel. A caller that always uses channel 0, as the motor driver does, therefore gets one
    pause for the whole device. ``quiet_until`` is for the whole device: no frame at all before it, commands included.
    A new stamp never shortens a pause that is still running: the later of the two ends wins.
    """

    def __init__(self) -> None:
        passed = (_ticks_ms() - 1) & _TICKS_MASK  # a stamp one tick ago: nothing is due
        self.not_before = [passed]
        self.quiet_until = passed

    def stamp(self, channel: int, pause_ms: int, hold: bool) -> None:
        """Record that a command on ``channel`` has just been sent, with its pause (and with ``hold``, a pause for every frame)."""
        stamps = self.not_before
        while len(stamps) <= channel:  # a new channel starts with the last whole-device stamp; the list grows once, never on later calls
            stamps.append(stamps[0])
        ticks = pause_ms + 1  # one tick of margin for the irregular steps of the counter
        due = (_ticks_ms() + ticks) & _TICKS_MASK
        if channel == 0:
            for index in range(len(stamps)):
                if _remaining(stamps[index]) < ticks:
                    stamps[index] = due
        elif _remaining(stamps[channel]) < ticks:
            stamps[channel] = due
        if hold and _remaining(self.quiet_until) < ticks:
            self.quiet_until = due

    def read_wait_ms(self, channel: int) -> int:
        """Whole milliseconds a read request on ``channel`` still has to wait; 0 when it may go now."""
        stamps = self.not_before
        if channel >= len(stamps):
            channel = 0  # no command was sent on this channel yet; only a command for the whole device can be due
        return max(_remaining(stamps[channel]), _remaining(self.quiet_until))

    def frame_wait_ms(self) -> int:
        """Whole milliseconds any frame still has to wait (a command sent with ``hold``); 0 when it may go now."""
        return _remaining(self.quiet_until)


class I2CDevice:
    """The device at ``address`` on the I2C bus ``port``, for example ``I2CDevice(0x10, port=Nezha2.I2C)``.

    ``port`` must be an I2C port such as ``Nezha2.I2C``; any other port (``Nezha2.J1`` for example) raises ``TypeError``.
    Creating the device opens the bus if it is not open yet (``port.init()``), so a problem with the pins shows up right here.

    Each of ``write``, ``command``, ``readinto`` and ``write_then_read`` is one complete exchange with the device. The bus is reserved for
    the whole exchange, and no other task runs in the middle of it (there is no ``await`` inside). A reply that follows a request can
    therefore not be mixed up with the traffic of another task.
    If other code has locked the bus and not released it, these methods raise ``RuntimeError`` instead of waiting.

    Some devices need a short pause after a command before they can answer a read request. Send such a command with ``command`` instead
    of ``write``: ``write_then_read`` then waits out the pause first. All ``I2CDevice`` objects for the same address on the same bus share
    that pause, so it also holds when several driver objects talk to one device (the four motors share one motor controller).
    """

    def __init__(self, address: int, *, port: I2CBus) -> None:
        if not isinstance(port, I2CBus):
            raise TypeError(f"I2CDevice(): 'port' must be an I2C port such as Nezha2.I2C, got '{getattr(port, 'name', port)}'")
        self._address = address
        self._port = port
        state = port._device_states.get(address)
        if state is None:
            state = _DeviceState()
            port._device_states[address] = state
        self._state = state
        port.init()  # idempotent: repeated calls are no-ops

    def _bus(self):
        bus = self._port.bus
        if bus is None:
            raise RuntimeError("the I2C bus was already deinitialized")
        return bus

    def write(self, data) -> None:
        """Send the bytes in ``data`` to the device."""
        bus = self._bus()
        _lock(bus)
        try:
            bus.writeto(self._address, data)
        finally:
            bus.unlock()

    def command(self, data, *, channel: int = 0, pause_ms: int = 1, hold: bool = False) -> None:
        """Send the command bytes ``data`` to the device, then start the pause that the next read request has to wait out.

        ``write_then_read`` on the same ``channel`` waits for the rest of the pause before it sends its request. ``channel`` 0 (the
        default) means the whole device; a command on another channel delays only the reads on that channel.
        ``pause_ms`` (1 to 7) is the pause. It is counted in ticks of a clock that advances in irregular steps of 0.79 to 1.95 ms, with one
        tick of margin: ``pause_ms=1`` waits more than 0.79 ms, ``pause_ms=5`` more than 3.9 ms, each at most about 2 ms longer.
        With ``hold``, no frame at all goes to the device before the pause ends: a later ``command`` waits too. Without ``hold`` (the
        default), ``command`` itself waits only for such a held pause, so a command (a motor stop, for example) normally goes out at once.

        Why: the Nezha V2 motor controller returns 0 for every later angle and speed read, until it is switched off and on, when a read
        request for a motor follows a command for that motor with less than about 1 ms in between (measured on the board). The vendor's
        own code waits 4 ms after an absolute move before any next frame, and before every read request.
        """
        bus = self._bus()
        remaining = self._state.frame_wait_ms()
        if remaining:
            time.sleep(remaining / 1000)
        _lock(bus)
        try:
            bus.writeto(self._address, data)
        finally:
            bus.unlock()
            # The stamp is taken after the write, also after a failed one: a frame that partly went out may still have reached the device.
            self._state.stamp(channel, pause_ms, hold)

    def readinto(self, buf) -> None:
        """Read from the device, filling ``buf`` completely."""
        bus = self._bus()
        _lock(bus)
        try:
            bus.readfrom_into(self._address, buf)
        finally:
            bus.unlock()

    def write_then_read(self, out, into, *, settle_s: float = 0, channel: int = 0) -> None:
        """Send ``out``, wait ``settle_s`` seconds for the device to prepare its answer, then read the answer into ``into``.

        If a ``command`` on ``channel`` was sent less than its pause ago, this first waits for the rest of that pause.

        CAUTION BLOCKING: The waits do not let other tasks run. That is deliberate: another command between the request and
        the read would be mixed up with this answer.
        """
        bus = self._bus()
        remaining = self._state.read_wait_ms(channel)
        if remaining:
            time.sleep(remaining / 1000)
        _lock(bus)
        try:
            bus.writeto(self._address, out)
            if settle_s:
                time.sleep(settle_s)
            bus.readfrom_into(self._address, into)
        finally:
            bus.unlock()
