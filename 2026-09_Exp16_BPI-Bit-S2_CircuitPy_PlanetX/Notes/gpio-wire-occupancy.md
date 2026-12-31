# GPIO jack occupancy, and a later per-wire split

**Status:** whole-jack occupancy is implemented. Per-wire claim/release exists as `Port.claim_wire` / `release_wire` with masks `_S1_MASK` and `_S2_MASK`. Current drivers still call the convenience pair `claim_jack` / `release_jack`. Student API for choosing one wire is still later.
**Audience:** a maintainer or cold AI. Student docs stay in the driver docstrings.
**Find this record from:** `lib/planetx/ports.py` (`Port` occupancy methods); `Notes/hardware/EF05052_gpio-adapter.md` (S1/S2 names); `Notes/library-review-todo.md`; experiment `README.md` § Further reading.

## Hardware grain

Each Nezha2 GPIO jack J1–J4 is one RJ11 socket with **two** signal wires: **S1** = `Port.pins[0]`, **S2** = `Port.pins[1]`. Vendor names: ELECFREAKS PlanetX GPIO Adapter EF05052, [hardware/EF05052_gpio-adapter.md](hardware/EF05052_gpio-adapter.md). Many PlanetX modules use only one of those wires (crash sensor, LED ring: S2; light sensor: analog S1). Two one-wire devices can share one jack via the ELECFREAKS GPIO Adapter EF05052, which Alex treats as the base of a cable splitter (2026-12-30).

Motor connectors M1–M4 stay one motor per connector. The four IIC jacks are one shared bus (`Nezha2.I2C`); occupancy there is the device address, not the jack (Alex, 2026-12-30).

## Occupancy store

Bits packed into `Port._claimed`, not a `set` (CircuitPython heap) and not a boolean. Same packing as `motor.Token._state`.

```python
_S1_MASK = const(1)  # bit 0, pins[0]
_S2_MASK = const(2)  # bit 1, pins[1]
```

- `claim_wire(mask)` / `release_wire(mask)` — one wire or both
- `claim_jack()` / `release_jack()` — convenience: both wires (Alex, 2026-12-30: keep these names)

## Now (whole jack)

One driver object occupies the whole jack via `claim_jack()`. A second object on the same `Nezha2.J1`…`J4` raises. `deinit()` calls `release_jack()`. Motor ports already do this with `MotorPort.in_use`.

## Later (student API for one wire)

A splitter driver would call `claim_wire(_S1_MASK)` or `claim_wire(_S2_MASK)`. Two one-wire devices could then share J4. A button module still claims both, so it cannot share the jack.

## Out of this note

I2C address collisions. Button `c_pin`/`d_pin` construction that bypasses `port=`. Those pins are not a `Port` object.
