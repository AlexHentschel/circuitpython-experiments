# PlanetX hardware notes (for maintainers and AI assistants)

One file per PlanetX element that `lib/planetx/` supports. They hold the low-level facts the student-facing docstrings leave out: wiring, pins,
electrical levels, protocol, vendor-versus-library differences, and how sure we are about each fact. Student documentation stays in the
docstrings; these notes are the place to look up a hardware fact.

| Element | SKU | Library class | Note |
|---|---|---|---|
| Push-button module (buttons C and D) | EF05017 | `PlanetXButtonSensor` in `lib/planetx/button.py` | [EF05017_push-button.md](EF05017_push-button.md) |
| Light sensor | EF05001 | `PlanetXLightSensor` in `lib/planetx/light.py` | [EF05001_light-sensor.md](EF05001_light-sensor.md) |
| Rainbow LED ring (8 pixels) | EF05015 | `RainbowRing` in `lib/planetx/neopixel.py` | [EF05015_rainbow-ring.md](EF05015_rainbow-ring.md) |
| Smart Brick Motor | EF05071 | `PlanetXSmartMotor` in `lib/planetx/motor.py` | [EF05071_smart-brick-motor.md](EF05071_smart-brick-motor.md) |
| GPIO Adapter (RJ11 breakout; names S1 and S2) | EF05052 | none (wiring names only) | [EF05052_gpio-adapter.md](EF05052_gpio-adapter.md) |

Board experiments on the motor controller: [EF05071_bench-log.md](EF05071_bench-log.md) (the run-by-run log of `code_stage4d.py`) and
[EF05071_speed-and-arrival-log.md](EF05071_speed-and-arrival-log.md) (the probe `code_stage4f.py` on the speed limit and the end of a turn, and the
library runs of `code_stage4c.py` and `code_stage4e.py` after it), raw serial logs in [logs/](logs/).

## Source tags

Every fact carries the strength of its source:

- **[wiki]** the ElecFreaks wiki page of the element, `https://wiki.elecfreaks.com/en/microbit/sensor/planet-x-sensors/Plant_X_<SKU>` (read 2026-12-11).
  The wiki pages are short. Their pictures are not read here, so anything only visible in a picture is not tagged [wiki].
- **[vendor driver]** ElecFreaks' MicroPython package, `https://github.com/elecfreaks/PlanetX_MicroPython` (branch `master`, files read 2026-12-11).
- **[owner]** stated by the project owner, who has the hardware in hand.
- **[library]** what `lib/planetx/` does. This is our choice, not a hardware fact.
- **[board]** observed on the BPI-Bit-S2 board running CircuitPython.
- **[unverified]** believed, but not yet confirmed on the board.

## Wiring shared by all elements: the Nezha2 ports

The elements plug into the Nezha2 expansion board with RJ11 cables. The board has four GPIO interface ports (J1 to J4), four IIC ports that share one bus,
and four motor connectors (M1 to M4). The IIC ports and the motor controller are one I2C bus: P19 (SCL) and P20 (SDA) run through the edge connector
("goldfinger") at 100 kHz, and `Nezha2.I2C` holds the one open bus for everything (opened by `init()`, which creating a motor or an `I2CDevice` calls). Each `MotorPort` carries that bus as `.i2c`. The code names are `Nezha2.J1` to `Nezha2.J4`, `Nezha2.I2C` and `Nezha2.M1` to `Nezha2.M4` (`lib/planetx/ports.py`).

One PlanetX cable occupies one GPIO jack or one motor connector, so J1–J4 and M1–M4 are exclusive sockets [owner, 2026-12-30]. The four IIC jacks are not exclusive: they are the same two wires, shared with the motor controller. Occupancy of an I2C device is its address, not which IIC jack it uses [library: `lib/planetx/i2c.py`].

| Port | S1, first signal wire (P-number, `board` name) | S2, second signal wire | Analog-capable S1 |
|---|---|---|---|
| J1 | P1, `board.IO1` | P8, `board.IO8` | yes |
| J2 | P2, `board.IO2` | P12, `board.IO12` | yes |
| J3 | P13, `board.IO13` | P14, `board.IO14` | no |
| J4 | P15, `board.IO15` | P16, `board.IO16` | no |
| IIC (any of 4) | P19 SCL, `board.SCL` | P20 SDA, `board.SDA` | n/a |

S1 and S2 are the ELECFREAKS GPIO Adapter labels for those two signal wires: [EF05052_gpio-adapter.md](EF05052_gpio-adapter.md). On J4 a multimeter on the adapter's pads confirmed that the S1 pad follows the first wire and the S2 pad the second **[board]**, 2026-12-31; J1 to J3 are not measured.

Sources for the J1 to J4 pairs: [vendor driver] (`button.py` maps J1 to pin1/pin8, J2 to pin2/pin12, J3 to pin13/pin14, J4 to pin15/pin16) and the
`Nezha2` definitions in `lib/planetx/ports.py`. All GPIO levels are 3.3 V [wiki, every element page].
