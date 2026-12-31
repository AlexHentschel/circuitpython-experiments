# EF05052 PlanetX GPIO Adapter, and the two RJ11 signal wires S1 and S2

Breakout of one PlanetX RJ11 socket to labelled pins. Alex, 2026-12-30: this adapter is the technically critical part of pairing two one-wire devices on one Nezha GPIO port; it is essentially the base of a cable splitter. The library does not drive this adapter. The names **S1** and **S2** are the vendor names for the two signal wires of every PlanetX GPIO jack. Source tags: see [README.md](README.md).

Alex named this adapter and the WRO Learn page as the source for S1/S2 (2026-12-30).

## Identity

- SKU EF05052 (shop.elecfreaks.com, Kiwi Electronics). Some resellers list EF476 for the same adapter [reseller: HWKitchen].
- RJ11 4P4C, 3.3 V. Connection types: digital, analog, IIC [vendor shop; WRO Learn GPIO Connector page, https://wro-learn.org/en_us/wiki/gpio-connector, read 2026-12-30].
- The adapter leads out all four wires of the RJ11 interface so a third-party sensor can be wired by hand [vendor shop; WRO Learn].

## Adapter header labels

Reseller pin list for the 2.54 mm header [reseller: HWKitchen, https://www.hwkitchen.cz/planetx-gpio-adapter/, read 2026-12-30]:

| Label | Role |
|---|---|
| G | GND, 0 V |
| V | VCC, 3.3 V |
| **S1** | SCL on an IIC jack; analog or digital on a GPIO jack |
| **S2** | SDA on an IIC jack; digital on a GPIO jack |
| G | GND, 0 V (second pad) |
| V | VCC, 3.3 V (second pad) |

The official shop page does not print this S1/S2 table. Treat the header order as reseller-documented until a board photo or the ElecFreaks wiki page is read.

## Mapping onto the library `Port`

On a Nezha2 GPIO jack J1–J4 the library stores two signal pins as `Port.pins = (first, second)`:

| Vendor name | Library | Role on a GPIO jack | Used by |
|---|---|---|---|
| **S1** | `port.pins[0]`; `port.analog_pin` on J1 and J2 | first signal wire; analog-capable on J1/J2 | light sensor (analog); button C |
| **S2** | `port.pins[1]` | second signal wire; digital | crash sensor; button D; LED ring / strip data |

This S1 = first wire / S2 = second wire mapping is **evidence-supported** by concordance: the adapter marks S1 as the analog-capable signal, and the light sensor’s analog output is the first wire of the jack [library notes EF05001, EF05017, EF05015]. It is not yet confirmed by a measurement on a physical adapter **[unverified on board]**. The bench for it is `code_gpio_adapter.py` (A and B select S1 or S2 of J4, C puts the wire high, D low; a multimeter on the adapter's pads); it has not run yet.

J1: S1 = P1/`IO1`, S2 = P8/`IO8`. J2: S1 = P2/`IO2`, S2 = P12/`IO12`. J3: S1 = P13/`IO13`, S2 = P14/`IO14`. J4: S1 = P15/`IO15`, S2 = P16/`IO16`. Full table: [README.md](README.md).

On an IIC jack the same labels are SCL (S1) and SDA (S2). Those four jacks share one bus, `Nezha2.I2C`. Occupancy there is the device address, not S1/S2.

## Occupancy bits in `lib/planetx/ports.py`

`Port._claimed` packs two bits, same idea as `motor.Token._state`:

- `_S1_MASK = 1` — S1 claimed
- `_S2_MASK = 2` — S2 claimed

`claim_wire(mask)` / `release_wire(mask)` set and clear those bits. `claim_jack()` / `release_jack()` are the convenience pair that claim and release both. Current PlanetX GPIO drivers call the convenience pair: one module occupies the whole jack.

## Not in this library

No driver class for the GPIO adapter. Pairing two one-wire devices on one jack uses this adapter as the splitter base; occupancy would then claim S1 and S2 separately: [../gpio-wire-occupancy.md](../gpio-wire-occupancy.md).
