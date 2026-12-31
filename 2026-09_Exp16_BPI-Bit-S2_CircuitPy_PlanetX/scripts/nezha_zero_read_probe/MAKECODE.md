# Reproducing the zero-read bug with a micro:bit and MakeCode (not yet run)

Status: **untested recipe.** Nobody has run it on a micro:bit. It follows from the board results in the hardware note
(`Notes/hardware/EF05071_smart-brick-motor.md`, section "Board findings: the zero-read bug") and from reading the vendor's MakeCode source. The bug is
in the Nezha controller, not in the host, so any host that sends a command frame for a motor and then, within about a millisecond, a read request for
the same motor should trigger it. If a micro:bit run does not, that is a finding too (it would point at host timing or at the Nezha firmware version),
and the result should be recorded in the hardware note.

## Why the vendor's blocks do not trigger it

The vendor extension (`pxt-nezha2`, file `main.ts`, https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts, read 2026-12-16 [vendor driver]) has
these properties:

- `readAngle` (behind the block "M1 absolute angular value" and the relative-angle block) and `readSpeed` start with `delayMs(4)`, a 4 ms busy-wait
  **before** the request frame, then send the request, wait 4 ms again and read. Every read therefore starts at least 4 ms after any earlier command.
  This is a pause after commands of the kind the bug requires.
- `moveToAbsAngle` (`0x5D`) waits 4 ms after the command; the source comment says the wait must not be deleted and no other task may run, "otherwise
  there is a BUG".
- `move` sends the speed limit (`0x77`) and then the move (`0x70`) with no pause between them, then by default waits an estimated motion time
  (`motorDelay`, for example 833 ms for 90 degrees at 30 percent) unless "no delay" is chosen. `reset` waits one second. `stop` and `start` have no
  pause but any read after them has the 4 ms pre-wait.
- The combination blocks send a move or start to two motors back to back (two different motors, which the board runs showed to be harmless).
- `readVersion` has no waits (the version read still works in the dead state).

So the vendor blocks cannot produce a command-then-read pair closer than 4 ms. To trigger the bug you have to send the frames yourself (raw I2C
blocks) and leave out the pre-wait. The vendor's MicroPython driver (`Nezha_V2.py`) has no such pre-wait, but its Python call overhead between a
command and a read is much larger than on the board runs; it was not measured.

## Setup

micro:bit (v2 or v1) in the Nezha2 breakout (the I2C pins are the edge connector pins P19 and P20, address `0x10`), one smart motor on M1, nothing on
the shaft. Power the Nezha on first (it must be freshly switched on, or in a healthy state: check with the control run below), then the micro:bit.
Open https://makecode.microbit.org, create a project, and use the JavaScript view. No extension is needed (the program sends raw frames). If you use
the vendor extension for the control run, add `https://github.com/elecfreaks/pxt-nezha2`.

## Program (MakeCode JavaScript; the editor shows the Python and blocks equivalents)

```ts
const ADDR = 0x10

function frame(motor: number, arg: number, opcode: number, high: number, mode: number, low: number): Buffer {
    const b = pins.createBuffer(8)
    b[0] = 0xFF; b[1] = 0xF9; b[2] = motor; b[3] = arg; b[4] = opcode; b[5] = high; b[6] = mode; b[7] = low
    return b
}

// Built once, so no time is spent building frames between the two writes of a pair.
const limit30 = frame(0, 0, 0x77, 0x01, 0, 0x0E)       // speed limit 30 percent (30 * 9 = 270 = 0x010E), port 0
const move90 = frame(1, 1, 0x70, 0, 2, 90)             // M1, clockwise, 90 degrees
const stopM1 = frame(1, 0, 0x5F, 0, 0xF5, 0)           // stop M1: a command for motor 1
const askM1 = frame(1, 0, 0x46, 0, 0xF5, 0)            // angle request for motor 1

// Like the vendor's readAngle, but WITHOUT its 4 ms wait before the request.
function readAngleNoPrewait(): number {
    pins.i2cWriteBuffer(ADDR, askM1)
    control.waitMicros(4000)                           // the wait after the request, as the vendor has it
    const r = pins.i2cReadBuffer(ADDR, 4)
    return (r[3] << 24) | (r[2] << 16) | (r[1] << 8) | r[0]   // tenths of a degree, cumulative
}

let gap = 0   // microseconds between the two frames of a pair; 0 = none

input.onButtonPressed(Button.A, function () {          // A: give the motor a nonzero angle and show it
    pins.i2cWriteBuffer(ADDR, limit30)
    pins.i2cWriteBuffer(ADDR, move90)
    basic.pause(2000)
    serial.writeValue("angle", readAngleNoPrewait())   // expect about 900 (tenths of a degree) on a fresh Nezha
})

input.onButtonPressed(Button.B, function () {          // B: the bad pair, ten times
    for (let i = 0; i < 10; i++) {
        pins.i2cWriteBuffer(ADDR, stopM1)              // a command for motor 1 ...
        if (gap > 0) control.waitMicros(gap)
        serial.writeValue("pair" + i, readAngleNoPrewait())   // ... and at once a read of motor 1
        basic.pause(300)
    }
})
```

MakeCode Python variant (hand-translated, **not checked** in the editor; if the editor complains, use its automatic conversion of the JavaScript above
and the autocomplete names):

```python
ADDR = 0x10

def frame(motor: number, arg: number, opcode: number, high: number, mode: number, low: number):
    b = pins.create_buffer(8)
    b[0] = 0xFF
    b[1] = 0xF9
    b[2] = motor
    b[3] = arg
    b[4] = opcode
    b[5] = high
    b[6] = mode
    b[7] = low
    return b

limit30 = frame(0, 0, 0x77, 0x01, 0, 0x0E)
move90 = frame(1, 1, 0x70, 0, 2, 90)
stopM1 = frame(1, 0, 0x5F, 0, 0xF5, 0)
askM1 = frame(1, 0, 0x46, 0, 0xF5, 0)
gap = 0

def read_angle_no_prewait():
    pins.i2c_write_buffer(ADDR, askM1)
    control.wait_micros(4000)
    r = pins.i2c_read_buffer(ADDR, 4)
    return (r[3] << 24) | (r[2] << 16) | (r[1] << 8) | r[0]

def on_button_a():
    pins.i2c_write_buffer(ADDR, limit30)
    pins.i2c_write_buffer(ADDR, move90)
    basic.pause(2000)
    serial.write_value("angle", read_angle_no_prewait())
input.on_button_pressed(Button.A, on_button_a)

def on_button_b():
    for i in range(10):
        pins.i2c_write_buffer(ADDR, stopM1)
        if gap > 0:
            control.wait_micros(gap)
        serial.write_value("pair" + str(i), read_angle_no_prewait())
        basic.pause(300)
input.on_button_pressed(Button.B, on_button_b)
```

Blocks, conceptually: from Advanced, Buffers: "create buffer 8" and "set buffer at index to" (eight of them per frame, in a function, or four constant
buffers); from Advanced, Pins: "i2c write buffer address 16 buffer ..." and "i2c read buffer address 16 size 4"; from Control: "wait (µs) 4000"; from
Serial: "write value". The essential block order of the bad pair is **i2c write buffer (stop M1), then immediately i2c write buffer (angle request
M1), no other block in between, then wait 4000 µs, then i2c read buffer 4**.

## Procedure and expected result

1. Control run with the vendor blocks (optional): add the extension, run "set M1 at 30 % to run clockwise 90 degrees", then "set M1 shutting down the
   motor", then show "M1 absolute angular value" right after. Expected: a normal angle (about 90.0), every time, because the read block waits 4 ms
   first.
2. Press A: the motor turns 90 degrees; the serial console shows `angle:900` (or close). If it shows 0 the Nezha is already in the dead state: switch
   the Nezha off and on.
3. Press B once: ten pairs of (stop M1, read M1). Prediction from the board runs: the first pair already returns 0, or an early one does, and **every
   later read returns 0 although the motor still obeys** (press A again: the motor turns, the angle stays 0). The version read still works. Only
   switching the Nezha off and on (the micro:bit may stay powered) cures it.
4. After that, the vendor block "M1 absolute angular value" also shows 0.0 (the pre-wait protects against causing the state, it does not cure it).
5. Gap scan (the micro:bit's own overhead between the two writes is unknown; measure it with `input.runningTimeMicros()` before and after if wanted):
   switch the Nezha off and on, set `gap` to 250, 500, 1000, press A, press B. The board runs failed at pauses up to 250 microseconds (rounds 1, 1, 2,
   5 and 14) and passed 500 microseconds in 25 rounds, plus the overhead of the host.

Report back: the Nezha firmware version (`readVersion` block), micro:bit version, gap used, the list of `pair<i>` values, and whether the motor still
moved. Add the result to the run catalogue of the hardware note. Keep the shaft clear; do not repeat the same 90 degree move hundreds of times.
