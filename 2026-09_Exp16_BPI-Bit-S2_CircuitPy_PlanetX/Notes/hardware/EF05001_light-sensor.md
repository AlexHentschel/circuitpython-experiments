# EF05001 PlanetX light sensor

Ambient light sensor with an analog output. Library: `PlanetXLightSensor` (`lib/planetx/light.py`). Source tags: see [README.md](README.md).

## Identity and electrical

- SKU EF05001, connector RJ11, analog output, working voltage 3.3 V, size 55.8 x 23.8 mm [wiki].
- The analog signal is on the **first** wire of the port. Only J1 (P1) and J2 (P2) have an analog-capable first wire, so the sensor works on
  J1 and J2 only. The vendor driver accepts only J1 and J2 [vendor driver]; `Port.analog_pin` is `None` on J3 and J4 [library].
- Output range: the vendor docstring says 0 to 16000 lux, but its formula tops out at 14000 lux for the maximum reading [vendor driver].

## Raw reading to lux

The micro:bit analog read returns 0 to 1023. CircuitPython `AnalogIn.value` returns 0 to 65535, so the library rescales to 0 to 1023 first
(`r = raw * 1023 // 65535`) [library].

| Source | r below 200 | r at or above 200 |
|---|---|---|
| MakeCode (`pxt-PlanetX`, `basic.ts`, `lightSensor`), as reproduced by the library | `r * 8` lux | `1600 + (r - 200) * 12400 / 823` lux |
| Vendor MicroPython driver (`light.py`) | `(r - 45) * 1600 / 155` lux, negative values clamped to 0 | `1600 + (r - 200) * 12400 / 823` lux |

[library] `lib/planetx/light.py` follows the MakeCode formula (see the comment in `_to_lux`). The two sources agree from r = 200 up and differ
below it: at r = 100 MakeCode gives 800 lux and the vendor MicroPython driver about 568 lux; at r = 45 or less the vendor driver gives 0 lux.
Which one matches a calibrated lux meter has not been measured.

## Verification

[board] 2026-11-27: `lux 88` in ambient room light and `lux 3001` with a flashlight held on the sensor (`code_stage4.py`, J1).

[board] 2026-12-30: duration of `await light.average_lux(measurements=n)` on UID `0740D10F1BE9` (CircuitPython 10.3.0, library as `.mpy`, `pause_ms` 0; 7 repeats typed at the REPL; no light module plugged into J1, so the readings are of a floating pin and only the duration counts): 70 measurements 67, 70, 68, 68, 73, 69, 68 ms (about 1 ms per measurement, one yield each); 10 measurements 9 to 10 ms. The 300 ms wait of the `DarknessWatcher` example covers the first average with a wide margin. Raw: `Notes/hardware/logs/2026-12-30_20-40_code_stage4c_run43_V103_mpy.txt`, last section.
