# EF05017 PlanetX push-button module

Two push buttons on one RJ11 module. Library: `PlanetXButtonSensor` (`lib/planetx/button.py`). Source tags: see [README.md](README.md).

## Which button is which

| Label on the module | Colour | Code name | Signal wire (J3 shown) |
|---|---|---|---|
| **C** | **blue** | `button_c` | first wire, P13 |
| **D** | **red** | `button_d` | second wire, P14 |

[owner] C is blue and D is red. The wiki text does not state the colours. The ElecFreaks driver and wiki code are the source for which letter sits on
which wire: [vendor driver] `button.py` reads C on the first wire of the port and D on the second.

## Electrical

- Connector RJ11, digital output, 3.3 V [wiki].
- Each button pulls its wire to ground when pressed. The vendor driver enables the pull-up on both pins and treats the value 0 as pressed
  [vendor driver]. `lib/buttons.py` does the same with `keypad.Keys(..., value_when_pressed=False, pull=True)` [library].
- The module can sit on any of J1 to J4. Wire pairs per port: see the table in [README.md](README.md).

## Differences between sources

- The wiki's MicroPython example calls `A_is_pressed`, `B_is_pressed` and `AB_is_pressed`. The driver file it points to defines `C_is_pressed`,
  `D_is_pressed` and `CD_is_pressed` (the example is out of date) [wiki] [vendor driver]. The module itself is labelled C and D.
- The vendor driver reports "C pressed" only while D is not pressed, and a separate `CD_is_pressed` for both [vendor driver]. Our library reports each
  button on its own, so pressing both gives a press event on each [library].

## Verification

Button handling runs on the board (stage 3 script) [board]. The red/blue assignment is the owner's statement, not read from the wiki text.
