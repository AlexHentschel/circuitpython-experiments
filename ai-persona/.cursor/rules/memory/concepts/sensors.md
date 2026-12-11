# Concept domain: sensors (environmental / physical)

`[domain:sensors]` `[cross-experiment]` — **seeded 2026-09-28**. First concept: PlanetX light-sensor lux curve. Power-measurement devices stay in `power`. GPIO buttons stay in exp16 `lib/planetx/button.py` (not a sensing curve). Retrieval: `_INDEX.md` → here.

## Concepts

### PlanetX light sensor lux curve (`lux` one sample; `average_lux` default 10) — formula `evidence-supported`; on-device average `unverified`

**Claim.** ELECFREAKS PlanetX light sensor EF05001 is analog on Nezha2 J1 (P1) or J2 (P2) only. MakeCode `lightSensor` (`pxt-PlanetX` `basic.ts`) maps a 0–1023 analog reading to integer lux: below 200 counts, `counts * 8` (0..200 → 0..1600); otherwise `1600 + (counts - 200) * 12400 / 823` (200..1023 → 1600..14000). The LightTower tutorial’s “dark” check is `< 100` on that lux number.

CircuitPython 10.3.0 `AnalogIn.value` is 0..65535 and, on ESP32, constructs and destroys an ADC unit on every read (`NO_OF_SAMPLES` 2). Exp16 `PlanetXLightSensor.lux()` is one `AnalogIn.value`, then `(raw * 1023) // 65535` and the integer curve. `average_lux(measurements=10)` sums that many raw readings, integer-divides once, then converts once. Elecfreaks does not convert from 0..65535: both light functions start from `analogReadPin` or `read_analog()`, which already return 0..1023. MakeCode's block averages 100 reads; this default is 10.

**Why `average_lux` defaults to 10, not 100.** Each `AnalogIn.value` on ESP32 builds and frees an ADC unit. MakeCode's 100-read loop would repeat that path. The default of 10 still averages, and the caller can pass `100`. Two thresholds in the `lux` docstring remain the other way to quiet chatter near 100. `lux()` itself is one sample.

**Not this curve.** MicroPython `PlanetX_MicroPython/light.py` (`268740c`) `get_lightlevel` is one `read_analog()`. For a raw value `≤ 200` it uses `(raw - 45) * (1600 / (200 - 45))` (dark floor 45, floats), then the same high segment. At 100 counts that is about 568 lux, against MakeCode’s 800. `EF_Produce_MicroPython` has no light-sensor map. Exp16 follows MakeCode so 100 means the tutorial’s 100. The EF05001 wiki pages show `get_lightlevel()` and do not print either formula (older page fetched 2026-11-28; the `wiki.elecfreaks.com` URL returned HTTP 500).

**Driver.** exp16 `lib/planetx/light.py`. Notes: exp16 `ai-notes/planetx-drivers/sources.md` § Lux. On-device (2026-11-27, `code_stage4.py`): the reading moves with a flashlight. A numeric match to MakeCode was not measured.
