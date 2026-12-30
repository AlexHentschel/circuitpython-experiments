# GPIO jack occupancy, and a later per-wire split (pending)

**Status:** pending. Not implemented. Occupancy of a whole GPIO jack is in the L2/L3 apply (`Notes/l2-l3-execution-plan.md`); this note is the later design.
**Audience:** a maintainer or cold AI. Student docs stay in the driver docstrings.
**Find this record from:** `lib/planetx/ports.py` (`Port.__init__` maintainer comment); `Notes/library-review-todo.md` L3; `Notes/l2-l3-execution-plan.md`; experiment `README.md` § Further reading.

## Hardware grain

Each Nezha2 GPIO jack J1–J4 is one RJ11 socket with **two** signal wires (`Port.pins`). Many PlanetX modules use only one of those wires (crash sensor, LED ring: second wire; light sensor: analog first wire). A home-built cable splitter can put two one-wire devices on one jack. That splitter is assumed available later; it is not part of the current library.

Motor connectors M1–M4 stay one motor per connector. The four IIC jacks are one shared bus (`Nezha2.I2C`); occupancy there is the device address, not the jack (Alex, 2026-12-30).

## Now (whole jack)

One driver object occupies the whole jack. A second object on the same `Nezha2.J1`…`J4` raises. `deinit()` frees the jack. Motor ports already do this with `MotorPort.in_use`.

## Later (per wire) — do not implement now

Keep the occupancy store as a **set of claimed pins** on the `Port`, not a single boolean. Whole-jack drivers claim both pins. A later one-wire driver claims one pin.

```python
# Port: claimed pins, empty when free
self._claimed = set()

def claim(self, pins):
    taken = self._claimed.intersection(pins)
    if taken:
        raise ValueError(f"{self.name} is already in use; call deinit() on the object that holds it first")
    self._claimed.update(pins)

def release(self, pins):
    self._claimed.difference_update(pins)
```

Whole-jack claim (current rule):

```python
port.claim(port.pins)          # both wires
# deinit:
port.release(port.pins)
```

Later splitter, two one-wire devices on J4:

```python
# crash uses the second wire; a home-built sensor uses the first
crash = PlanetXCrashSensor(port=Nezha2.J4)     # claims pins[1] only, after the API grows a wire selector
home = OneWireSensor(pin=Nezha2.J4.pins[0])    # claims pins[0]
```

A whole-jack module (button C+D) still claims both pins, so it cannot share the jack with a second device.

## Why this shape

- A boolean `Port.in_use` matches today's rule and fights the later split: every driver would need a second occupancy path.
- Claiming pins from the start lets the later split add a wire argument without rewriting the store.
- Student API for choosing a wire is **not** designed here. Open until a splitter is actually used.

## Out of this note

I2C address collisions. Button `c_pin`/`d_pin` construction that bypasses `port=`. Those pins are not a `Port` object.
