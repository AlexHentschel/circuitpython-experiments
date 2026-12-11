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


class I2CDevice:
    """The device at ``address`` on the I2C bus ``port``, for example ``I2CDevice(0x10, port=Nezha2.I2C)``.

    ``port`` must be an I2C port such as ``Nezha2.I2C``; any other port (``Nezha2.J1`` for example) raises ``TypeError``.
    Creating the device opens the bus if it is not open yet (``port.init()``), so a problem with the pins shows up right here.

    Each of ``write``, ``readinto`` and ``write_then_read`` is one complete exchange with the device. The bus is reserved for the whole
    exchange, and no other task runs in the middle of it (there is no ``await`` inside). A reply that follows a request can therefore
    not be mixed up with the traffic of another task.
    If other code has locked the bus and not released it, these methods raise ``RuntimeError`` instead of waiting.
    """

    def __init__(self, address: int, *, port: I2CBus) -> None:
        if not isinstance(port, I2CBus):
            raise TypeError(f"I2CDevice(): 'port' must be an I2C port such as Nezha2.I2C, got '{getattr(port, 'name', port)}'")
        self._address = address
        self._port = port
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

    def readinto(self, buf) -> None:
        """Read from the device, filling ``buf`` completely."""
        bus = self._bus()
        _lock(bus)
        try:
            bus.readfrom_into(self._address, buf)
        finally:
            bus.unlock()

    def write_then_read(self, out, into, *, settle_s: float = 0) -> None:
        """Send ``out``, wait ``settle_s`` seconds for the device to prepare its answer, then read the answer into ``into``.

        CAUTION BLOCKING: The wait does not let other tasks run. That is deliberate: another command between the request and
        the read would be mixed up with this answer.
        """
        bus = self._bus()
        _lock(bus)
        try:
            bus.writeto(self._address, out)
            if settle_s:
                time.sleep(settle_s)
            bus.readfrom_into(self._address, into)
        finally:
            bus.unlock()
