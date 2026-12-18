# Concept domain: microbit-compat (boards and accessories in the BBC micro:bit format)

`[domain:microbit-compat]` — **seeded 2026-12-18** from an exp16 finding (2026-09-20). Read for any board or accessory that uses the
micro:bit edge connector: pin names `P0`…`P20`, "goldfinger" pins, which MCU GPIO sits behind a `Pn`, whether an accessory's pin
labels match the board's. Boards in this workspace: BPI-Bit-S2 (ESP32-S2, exp16), RP2350-Bit-Board (exp15); accessories: ElecFreaks
Nezha V2 and PlanetX modules (`planetx-nezha.md`). Retrieval: `_INDEX.md` → here → `### concept`.

## Concepts

### `Pn` names a contact of the standard micro:bit edge connector, not a vendor label — `evidence-supported` (micro:bit docs, 2026-09-20)

The BBC micro:bit edge connector is a fixed 25-pin standard (`https://tech.microbit.org/hardware/edgeconnector/`, pin table also in
`https://tech.microbit.org/hardware/schematic/`). `P13` on a BPI-Bit-S2 "goldfinger" and `P13` in ElecFreaks' Nezha2 jack figure name
the same standard contact; they are not two vendor labels that happen to match. On a real micro:bit V2, `P13` is nRF52833 `P0.17` and
`P14` is `P0.01`.

**What differs per board is the MCU pin behind each `Pn`**: the BPI-Bit-S2 puts an ESP32-S2 behind the connector, so `P13` is ESP32
`GPIO36` there, not `P0.17`. Its CircuitPython firmware names that pin `board.IO13`, after the goldfinger number, not the GPIO
(`board.IO14` = `P14` = `GPIO37`; exp16 `lib/planetx/ports.py` keeps the table). The pitfall to check is `Pn` / `board.IOn` versus
ESP32 `GPIOn`, never one vendor's `Pn` versus another's.
Accessories (Nezha2 RJ11 ports J1–J4 → P8/P12/P14/P16) document their wiring in the same `Pn` namespace, so their tables apply to any
board that implements the connector.

**Applies to** any micro:bit-format board that claims edge-connector compatibility: expect the same `Pn` at the same physical position,
whatever MCU and GPIO numbering sit underneath. Scope: content found and cross-checked in exp16 only (the board's `pins.c` goldfinger
row, exp16 `../projects/circuitpython-exp16-planetx/CONCLUSIONS.md` row *`Pn` is the BBC micro:bit edge-connector pin-naming
standard…*). Mark it `[cross-experiment]` when a second project's own pin work (exp15 RP2350-Bit-Board, or a micro:bit) confirms it.
