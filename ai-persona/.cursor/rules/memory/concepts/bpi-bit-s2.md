# Concept domain: bpi-bit-s2 (BananaPi BPI-Bit-S2 board, ESP32-S2, micro:bit format)

`[domain:bpi-bit-s2]` `[family:circuitpython]` — **seeded 2026-12-18.** Read for any work on this board in any project: which pin is
which (edge-connector `Pn`, CircuitPython `board.*` name, ESP32-S2 GPIO), its onboard parts (5×5 LED matrix, buttons A/B, light
sensors, temperature sensor, buzzer), and accessories plugged into it (Nezha V2 expansion board, PlanetX modules: `planetx-nezha.md`).
The edge-connector standard itself is `microbit-compat.md`. Used by exp16 (active) and exp09 (residue); vendor names BIT-Lite /
BIT-V2 (`../crossref/BY_TOPIC.md` row *Boards: ESP32-S2 / BPI-Bit-S2* for schematic and wiki links).

## Concepts

### Pin map: edge connector `Pn`, CircuitPython name, ESP32-S2 GPIO — `evidence-supported` (two sources agree, read 2026-12-18)

On this board's CircuitPython firmware `board.IOn` **is edge-connector pin `Pn`**, not ESP32-S2 `GPIOn`. Three numberings name the same
pin; `IOn` and `GPIOn` coincide only for P1–P11. Sources, which agree on every row: CircuitPython's board definition
`ports/espressif/boards/bpi_bit_s2/pins.c` (`https://github.com/adafruit/circuitpython/blob/main/ports/espressif/boards/bpi_bit_s2/pins.c`;
identical at tag `10.3.0`) for `board.*` → GPIO, and the vendor's goldfinger diagram (exp16 repo
`2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/Notes/bpi_bit_v2_goldfinger.jpg`) for `Pn` → GPIO. On the board: P13/P14 as `board.IO13` /
`IO14` read the PlanetX buttons on Nezha port J3 (exp16 stage 3).

| Edge pin | CircuitPython names | ESP32-S2 | Onboard / accessory use |
|---|---|---|---|
| P0 | `IO0`, `A0`, `D0`, `DAC1`, `BUZZER` | GPIO17 | shared with the onboard buzzer |
| P1 | `IO1`, `A1`, `D1` | GPIO1 | Nezha J1 first wire (analog) |
| P2 | `IO2`, `A2`, `D2` | GPIO2 | Nezha J2 first wire (analog) |
| P3–P11 | `IO3`…`IO11`, `A3`…`A11`, `D3`…`D11` | GPIO3…GPIO11 | P8: Nezha J1 second wire |
| P12 | `IO12`, `D12` | GPIO21 | Nezha J2 second wire |
| P13 | `IO13`, `D13`, `SCK` | GPIO36 | Nezha J3 first wire |
| P14 | `IO14`, `D14`, `MISO` | GPIO37 | Nezha J3 second wire |
| P15 | `IO15`, `D15`, `MOSI` | GPIO35 | Nezha J4 first wire |
| P16 | `IO16`, `D16`, `CS` | GPIO34 | Nezha J4 second wire |
| P19 | `IO19`, `SCL` (bus `board.I2C()`) | GPIO16 | I2C clock: Nezha IIC ports and motor controller |
| P20 | `IO20`, `SDA` | GPIO15 | I2C data |
| (no pin) | `BUTTON_A` / `BUTTON_B` | GPIO38 / GPIO33 | onboard buttons |
| (no pin) | `LUM1` / `LUM2` | GPIO12 / GPIO13 | onboard light sensors |
| (no pin) | `TEMPERATURE` | GPIO14 | onboard temperature sensor |
| (no pin) | `NEOPIXEL` | GPIO18 | 5×5 WS2812 matrix data (`led-driving.md`) |
| (no pin) | `LED`, `BOOT0` | GPIO0 | boot strap pin |
| (no pin) | `TX` / `RX` | GPIO43 / GPIO44 | UART |

The pads between P16 and P19 are +3V3 (no P17/P18), then GND; `pins.c` defines no `IO17` / `IO18`.

**Traps.** `board.IO13` is GPIO36, while GPIO13 is the light sensor `LUM2`: code or a datasheet that says "GPIO13" means a different
pin from "P13". P13–P16 double as the SPI pins (`SCK`, `MISO`, `MOSI`, `CS`), so a PlanetX module on Nezha J3 or J4 and an SPI device
cannot share them. Accessory tables (Nezha, PlanetX, MakeCode) give `Pn`; translate with this table, never by reading `Pn` as GPIO n.
The exp16 driver keeps the same table as code comments (`2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/lib/planetx/ports.py`, class
`Nezha2`).

### Board identity across firmware: UID string, MAC line, `boot_out.txt` — `evidence-supported` (one board, UID `0740D10F0B4B` on 10.x, read 2026-12-31)

- **UID on 10.x is the MAC with the two nibbles of each byte swapped**; on CircuitPython 11.0.1 it is the MAC bytes as they are. The same board printed `0740D10F0B4B` (10.0.3 and 10.3.0) and `70041DF0B0B4` (11.0.1); the MAC line read `70:04:1D:F0:B0:B4` on 10.3.0 and 11.0.1. Key a board by the MAC or by both UID forms; the main board `0740D10F1BE9` (MAC `70:04:1D:F0:B1:9E`) becomes `70041DF0B1E9` on 11 (derived, `unverified`).
- **The MAC line of 10.0.3 differed** for the same board: `28:C8:FD:3F:10:F1` on 10.0.3, `70:04:1D:F0:B0:B4` on 10.3.0. Cause not established; do not key a board by the 10.0.3 MAC.
- **11.0.1 adds an `architecture:xtensawin` line** to `boot_out.txt` and `microcontroller.cpu.architecture` (absent on 10.3.0).
- **USB names per mode** (Alex's Mac): CircuitPython 10.x `usbmodem<UID>1`; CircuitPython 11.0.1 `usbmodem<MAC bytes>1`; TinyUF2 mode shares the MAC-based name (`usbmodem70041DF0B0B41`, also seen on 10.3.0); the ROM bootloader `usbmodem01` with USB name `ESP32-S2`. Scripts and watchers keyed to one port name break across a firmware change.
- Source: the coding-tutor CircuitPython 11 evaluation (`CodingTutor/tutor-build/experiments/2026-12-31_cp11-evaluation.md` § 6).
