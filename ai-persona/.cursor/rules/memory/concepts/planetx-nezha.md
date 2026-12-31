# Concept hub: ElecFreaks PlanetX modules and the Nezha V2 board they plug into

`[domain:planetx-nezha]` `[cross-experiment]` — **hub, seeded 2026-12-18; consolidation pending.** Read this file for any task that
touches this hardware or its CircuitPython drivers, whatever the project: a smart motor (angle, speed, turning, zero reads), the
8-LED rainbow ring or an LED strip on an RJ11 port, a push-button, crash or light sensor module, the Nezha V2 / Nezha Pro expansion
board (ports J1–J4, M1–M4, the IIC ports and their shared I2C bus), a micro:bit-format host board (BPI-Bit-S2, RP2350 Bit) driving
them, or porting ElecFreaks' MakeCode / MicroPython packages to CircuitPython.

**What this file is.** A map, not the knowledge itself: for each subject it names where the facts live now. Most were found in
experiment 16 (project slug `circuitpython-exp16-planetx`), but they are facts about the hardware and hold in any project that uses
it. Two kinds of source:

- **Persona concept files** (this folder): durable, already consolidated.
- **Exp16 sources**: the exp16 repo folder `2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/` (below `<exp16>/`; a path in this git
  repository) and the exp16 project memory `../projects/circuitpython-exp16-planetx/` (below `<exp16-mem>/`). `<exp16>/Notes/hardware/`
  is the authoritative hardware reference: one note per module, every fact tagged with its source and how sure it is.

**Consolidation trigger.** Merge the exp16-only rows below into concept files (here or in the per-subject files) when the first of
these happens: exp16 is wrapped up; the coding-tutor project starts building on these modules; a second project uses them. Until
then read the exp16 sources directly. Backlog item: `../MAINTENANCE_BACKLOG.md` *PlanetX / Nezha V2 knowledge*.

## Subjects

| Subject | Persona concept (consolidated) | Exp16 source (detail, not yet consolidated) |
|---|---|---|
| Ports and wiring: RJ11 ports J1–J4 → edge-connector pins; signal wires S1 (`pins[0]`) and S2 (`pins[1]`); whole-jack occupancy (`claim_jack`); motor ports M1–M4; IIC ports = one I2C bus on P19 (SCL) / P20 (SDA) at 100 kHz, one shared `busio.I2C` | `nezha.md` § Vendor names for the Nezha Pro connectors; `led-driving.md` § PlanetX RJ11 NeoPixel data wire | `<exp16>/Notes/hardware/README.md` § Wiring shared by all elements; `<exp16>/Notes/hardware/EF05052_gpio-adapter.md` (S1/S2; on J4 the S1 pad follows `pins[0]` and the S2 pad `pins[1]`, multimeter, 2026-12-31, `evidence-supported`);  `<exp16>/Notes/gpio-wire-occupancy.md`; `<exp16>/README.md` § Port mapping; `<exp16>/lib/planetx/ports.py`, `i2c.py`; `<exp16-mem>/CONCLUSIONS.md` row *All motors and I2C devices now share one `busio.I2C`…* |
| Smart Brick Motor EF05071: I2C frame and opcodes, angle and speed reads | `nezha.md` § Nezha V2 smart-motor I2C protocol; § The opcodes do not identify a catalog motor-driver IC | `<exp16>/Notes/hardware/EF05071_smart-brick-motor.md`; `<exp16>/lib/planetx/motor.py` |
| Smart motor moves of 1 to 3 degrees (2 and 3 turn the shaft reliably, 1 does not in about 1 of 10), the 0x47 speed reply has no sign (magnitude only), time to half of a small move | — | `<exp16>/Notes/hardware/EF05071_smart-brick-motor.md` C30; `<exp16>/Notes/hardware/EF05071_speed-and-arrival-log.md` runs 26 to 28; `<exp16>/scripts/analysis/small_moves_4j.py` |
| Motor reads of 0 angle and 0 speed (zero-read bug): back-to-back I2C frames, the vendor's built-in cool-down | `nezha.md` § Back-to-back I2C frames put the Nezha V2 controller into a zero-read state | `<exp16-mem>/ZERO_READ_BUG.md` (digest); `<exp16>/Notes/motor-zero-read-fix-plan.md`, `motor-async-read-plan.md`; `<exp16-mem>/CONCLUSIONS.md` § Unverified, the rows on gap-0 pair tests and the MakeCode cool-down |
| Link between the breakout motor ports M1–M4 and the smart motor (believed UART; jack carries battery 6.4–8.4 V; sniffing / reverse engineering) | `nezha.md` § The opcodes do not identify a catalog motor-driver IC | `<exp16>/ai-notes/2026-12-19_motor-uart-sniffing/INDEX.md` (gitignored, may vanish); `<exp16-mem>/SESSION_LOG.md` entry 2026-12-19 *motor-port link reverse engineering* |
| Motor turning sense, speed limit, measured speeds; IEC 60034-8 rotation definition | — | `<exp16-mem>/CONCLUSIONS.md` § Unverified, rows *Physical turning sense*, *The Nezha V2 speed limit (`0x77`…) is global*, *Measured on the Nezha V2 with PlanetX Smart Motors*, *IEC 60034-8*; `<exp16>/Notes/PlanetX-Smart-Motor-Turn-Convention.jpg`; `<exp16>/lib/planetx/direction.py` |
| Rainbow LED ring EF05015 (8 pixels): pixel order, `show()` cost, rotation | `led-driving.md` (NeoPixel peripheral, RJ11 data wire) | `<exp16>/Notes/hardware/EF05015_rainbow-ring.md`; `<exp16>/lib/planetx/neopixel.py`; `<exp16-mem>/CONCLUSIONS.md` § Evidence-Supported, the rows on the ring (pixel 0 beside the cable, `show()` 1943 µs, `rotate`, `scroll_rotate`) |
| Light sensor EF05001: raw-to-lux curve, sampling | `sensors.md` § PlanetX light sensor lux curve | `<exp16>/Notes/hardware/EF05001_light-sensor.md`; `<exp16>/lib/planetx/light.py`; `<exp16-mem>/CONCLUSIONS.md` row *The vendor MicroPython light formula and the MakeCode one agree from raw 200 up…* |
| Push-button module EF05017 (buttons C and D), crash sensor; event API | — | `<exp16>/Notes/hardware/EF05017_push-button.md`; `<exp16>/lib/planetx/button.py`, `crash.py`; `<exp16>/Notes/Button_chat.md`; `<exp16-mem>/CONCLUSIONS.md` row *Button ordering contract* |
| Vendor reference code (MakeCode `pxt-nezha2`, `PlanetX_MicroPython`) | `nezha.md` (sources named per concept) | `<exp16>/Notes/hardware/README.md` § Source tags; `<exp16>/README.md` |
| Driver API shape (one motor with a bookmarked zero; directions as ±1) and porting it to other boards | — | `<exp16>/Notes/student-api-portability.md`; `<exp16>/lib/planetx/__init__.py` |
| Host board BPI-Bit-S2 (ESP32-S2) on CircuitPython 10.3.0: `Pn` edge-connector naming, `ulab` built in, `int.from_bytes(..., signed=True)` missing, `str.strip()` keeps U+00A0, waiting-tool costs | `bpi-bit-s2.md` (pin map, onboard parts); `microbit-compat.md` (`Pn` naming); `circuitpython-runtime*.md` (general runtime); `led-driving.md` (5×5 matrix) | `<exp16-mem>/CONCLUSIONS.md` rows *`Pn` is the BBC micro:bit edge-connector pin-naming standard…*, *Stock CircuitPython 10.3.0 for `bpi_bit_s2` is built with `ulab`*, *`int.from_bytes(..., signed=True)` is not implemented…*, *`strip()` / `split()` / `isspace()` on the board keep U+00A0…*, *Waiting tools on the BPI-Bit-S2…*; `../crossref/BY_TOPIC.md` row *Boards: ESP32-S2 / BPI-Bit-S2* |

Rows are found by their title text (search the file for it), not by line number: the exp16 files are still changing.
