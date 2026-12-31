# EF05015 PlanetX rainbow LED ring

Ring of 8 addressable RGB LEDs. Library: `RainbowRing` and the general `PlanetXNeoPixel` (`lib/planetx/neopixel.py`). Source tags: see [README.md](README.md).

## Identity and electrical

- SKU EF05015, connector RJ11, "digital input" connection, working voltage 3.3 V, WS2812 in the 3535 package, 8 pixels [wiki].
- The LEDs speak the WS2812 one-wire protocol: one data wire, the first LED keeps the first colour and passes the rest down the chain.
- The data wire is the **second** wire of the port: J1 to P8, J2 to P12, J3 to P14, J4 to P16. The vendor example builds the strip with
  `neopixel.NeoPixel(J1, 8)`, where its `enum.py` defines `J1 = pin8`, `J2 = pin12`, `J3 = pin14`, `J4 = pin16` [vendor driver].
  The first wire of the port is not used by the ring.
- The wiki example uses J1 [wiki]; `code_stage4.py` uses J2 [library].

## Layout

[library] Pixel 0 sits next to the cable connector; pixels 1 to 7 continue clockwise around the ring (diagram in the module docstring of
`lib/planetx/neopixel.py`).

## How the library drives it

- CircuitPython `neopixel.NeoPixel(pin, 8, brightness=..., auto_write=False)`; nothing reaches the LEDs until `show()` [library].
- No `pixel_order` is passed, so the CircuitPython default colour order applies [library].
- The default brightness cap is 0.20, chosen to match the onboard matrix so that a full-white ring draws a modest current from the 3.3 V port [library].

## Verification

[board] 2026-11-27: the ring on J2 lit yellow for about one second (`code_stage4.py`). The colour order beyond that one colour is not checked
separately.
