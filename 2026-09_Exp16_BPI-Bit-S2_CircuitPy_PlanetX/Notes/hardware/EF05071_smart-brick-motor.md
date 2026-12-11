# EF05071 PlanetX Smart Brick Motor

Encoder motor with a built-in controller, driven over I2C through the Nezha2 board. Library: `PlanetXSmartMotor` (`lib/planetx/motor.py`).
Source tags: see [README.md](README.md). The wire protocol (frame layout and opcodes) is documented in the docstrings of `lib/planetx/motor.py`;
this note holds the hardware facts around it.

## Specification [wiki]

| Item | Value |
|---|---|
| Operating voltage | 5.0 to 9.0 V |
| No-load speed | 125 rpm (750 degrees per second) |
| Stall torque | at least 29 Ncm |
| Accuracy | 3 degrees or better |
| Operating travel angle | 360 degrees times N |
| Connector | RJ11, building-block pin holes |
| Weight | 31 g |
| Features | speed read-back, angle read-back, colour recognition, temperature / blocking / voltage protection |

The wiki block list shows the run-at-speed range as -100 to 100 (signed), a speed read-back in turns per second, an angle read-back, a
go-to-zero block and a firmware-version read-back. Colour recognition has no library support.

## Wiring

- The motor plugs into one of the motor connectors M1 to M4 of the Nezha Pro breakout board (the wiki calls the board "Nezha Breakout Board Pro";
  the MakeCode extension is `nezha2`). The code names are `Nezha2.M1` to `Nezha2.M4` [wiki] [library].
- The motors are not separate I2C devices. All four are addressed through one controller at 7-bit address `0x10` on the shared Nezha2 bus
  (P19 SCL, P20 SDA, see [README.md](README.md)); the motor number goes in byte 2 of the 8-byte frame [library].

## Open hardware questions

[unverified] None of these has been confirmed on a board; `code_stage4c.py` is the planned test bench.

- Whether motors at different speeds can run at the same time. `turn` and `go_to` set the speed with opcode `0x77` on port 0, which MakeCode treats as
  one global setting.
- How the speed percent relates to degrees per second. The `0x77` frame carries percent times 9, so 100 percent is 900, while the no-load
  speed in the table is 750 degrees per second. Experiment 1 in `code_stage4c.py` measures it.
- The meaning of the unit of the speed read-back (opcode `0x47`) and what `encoder_zero` does to the shaft.
- Whether two `PlanetXSmartMotor` objects work at the same time on the one shared bus. The library opens one `busio.I2C` for all of them (`Nezha2.I2C`); host tests
  pass, a board run has not happened.
