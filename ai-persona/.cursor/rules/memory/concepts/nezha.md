# Concept domain: nezha (ElecFreaks Nezha V2 / Pro expansion board)

`[domain:nezha]` `[cross-experiment]` — **seeded 2026-09-14; rewritten as current-state claims 2026-12-26.** Smart-motor and breakout I2C protocol for Nezha V2 / Nezha Pro (哪吒2), used by exp16 and the coding-tutor Nezha2 target. General I2C bus physics live in `i2c.md`; all PlanetX / Nezha hardware pointers are mapped in `planetx-nezha.md`.

**Reference driver & full board evidence:** exp16 `lib/planetx/motor.py` (`PlanetXSmartMotor`, `_MotorController`; committed `a00cd0d`), `Notes/hardware/EF05071_smart-brick-motor.md` (conclusions C1–C29), `Notes/motor-zero-read-fix-plan.md` (decisions D-ZR1 to D-ZR38), and `Notes/motor-review-todo.md` (open items).

## Concepts

### Vendor names for the Nezha Pro connectors — `evidence-supported` (vendor wiki diagram, 2026-10-20)

ElecFreaks' wiki titles the board **Nezha Pro Breakout Board (EF05070)** (MakeCode calls it "Nezha Breakout board V2", extension `nezha2`). Its interface diagram labels the RJ11 connectors **"GPIO Interface"** (J1–J4), **"IIC Interface"** (the four blue I2C connectors, all wired to one shared bus), and **"Motor Interface"** (M1–M4). In student-facing docs, call J1–J4 "GPIO interface ports" and the I2C connectors "IIC/I2C interface ports" ("jack" is internal shorthand, not vendor wording).

### Nezha V2 smart-motor I2C protocol (8-byte frame @ `0x10`) — `evidence-supported` (board-confirmed on V 1.0.2 & V 1.0.3)

Nezha V2 intelligent motors (EF05071 encoder servo-motor hybrids on ports M1–M4) share one controller at 7-bit I2C address **`0x10`**, driven by **8-byte writes** with header `0xFF 0xF9`. This is **not** Nezha V1 (`Nezha.py`: 4-byte DC/servo packets at the same address; do not mix V1/V2 frames).

- **Shared bus:** all four IIC ports and the motor controller sit on one 100 kHz I2C bus (`P19` SCL / `P20` SDA = `board.IO19`/`board.IO20` on BPI-Bit-S2; `Nezha2.I2C`). The Nezha powers the bus pull-ups: opening `busio.I2C` while the Nezha is switched off raises `RuntimeError: No pull up found on SDA or SCL` before any frame (`2/2`, C28).
- **Exclusive sockets vs shared I2C (Alex, 2026-12-30):** one device per GPIO jack J1–J4 and per motor connector M1–M4. Those eight ports are the occupancy grain. The four IIC jacks are not exclusive; I2C occupancy is the device address on the shared bus, including the motor controller at `0x10`.
- **GPIO signal wires S1 and S2:** ELECFREAKS GPIO Adapter EF05052 labels the two RJ11 signal wires S1 (analog/digital, library `Port.pins[0]`) and S2 (digital, `Port.pins[1]`). Occupancy bits `_S1_MASK` / `_S2_MASK` in exp16 `lib/planetx/ports.py`. Detail: exp16 `Notes/hardware/EF05052_gpio-adapter.md`. S1=first wire is concordant with the light sensor on the analog wire; not yet a continuity check.
- **Frame layout:** `[0]=0xFF  [1]=0xF9  [2]=motor(1–4 or 0=global)  [3]=arg_a  [4]=opcode  [5]=value_H  [6]=mode or 0xF5  [7]=value_L`. 16-bit values split across `[5]` (high) and `[7]` (low); reads are little-endian.

| Opcode | Job | Board-confirmed behavior (V 1.0.2 & V 1.0.3) |
|--------|-----|----------------------------------------------|
| `0x70` | relative move | `[3]` dir CW=1 CCW=2; `[6]` Turn=1 Degree=2 Second=3; 16-bit value in `[5]`/`[7]`. Latches the active `0x77` speed limit at its frame (~9.2–10.6 deg/s per %; ends within 0.6°). |
| `0x5D` | absolute angle 0–359 | `[6]` ShortPath=1, CW=2, CCW=3 (MakeCode enum confirmed; MicroPython's `Nezha_V2.py` enum is wrong). Moves to nearest matching angle without unwinding turns; **ignores `0x77`** (~1030 deg/s). Needs ≥ 2 ms (vendor 4 ms) before any next frame (C14). |
| `0x60` | start at speed | `[5]` = abs(speed) 0–100; `[3]` dir CW=1 CCW=2. Carries its own speed (~11.3 deg/s per %). |
| `0x5F` | stop | `[6]=0xF5`. Halts `0x60`, `0x5D`, and `0x70` moves (coasting 7–41° depending on speed); **does not halt `0x1D` drive home** (C18). |
| `0x5E` | start (legacy) | No speed byte; present in MicroPython `Nezha_V2.py`, dropped from current MakeCode. Unused by exp16. |
| `0x77` | speed limit | `[2]=0x00` (port byte ignored — one controller-wide setting); value = `percent * 9` (power-on default 100 %). Unaffected by any other library frame (C23). |
| `0x46` | read angle | Wait ≥ 3 ms turning / ≥ 2 ms idle (use 4 ms); read 4 bytes signed LE = cumulative tenths of a degree (no wrap). Preserved across MCU soft reboot; resets to `0` on Nezha power cycle. |
| `0x47` | read speed | Wait 4 ms; read 2 bytes LE. **Raw value is degrees per second** (neither MakeCode `floor(raw/3.6)*0.01` nor MicroPython `raw*0.0926` gives deg/s). Lags angle count by 200–300 ms at move end. |
| `0x1D` | drive home / zero | Drives shaft the short way to the motor's fixed marked home (~640 deg/s, ~0.5 s), drops counted turns, sets count to `0` there. Moves sent during drive or ≤ 200 ms after arrival are lost; hold commands for 1 s (C15, C18). |
| `0x88` | firmware version | Read 3 bytes immediately (no wait) → `V x.y.z` (controller-wide, e.g. `01 00 02` = V 1.0.2, `01 00 03` = V 1.0.3). |

- **Turning sense:** viewed facing the shaft end (red disk, per DIN EN / IEC 60034-8 drive-end definition), `CLOCKWISE` (byte 1) turns clockwise and increases the angle count; IEC 60034-8 defines viewing direction and clockwise default, not angle sign.
- **Vendor code pitfalls:** MakeCode `pxt-nezha2` is the canonical protocol reference (its "wait until done" is an estimated host timer, not encoder feedback); MicroPython `Nezha_V2.py` has wrong `0x5D` path values, no `0x77`, no pre-read wait, and reads negative angles `169.6°` off (C20).

### Back-to-back I2C frames trigger the zero-read bug; read pacing & exclusivity — `evidence-supported` (V 1.0.2 & V 1.0.3)

- **Sticky zero-read bug (C1–C7, C13, C24):** a command for motor `p` (`0x70`, `0x5F`, `0x60`) followed immediately by a read of the **same** motor `p` puts the controller into a sticky state (`3/3` first pairs) where every angle and speed read returns `0` while motors still obey commands. Only power-cycling the Nezha clears it (an MCU reboot does not). Speed-limit pairs (`0x77`, 400 pairs) and cross-motor pairs (559 pairs, 2/279 transient single zeros) did not trigger sticky death.
- **Required cool-down:** failure rate drops ~10× per 120 µs at rest (0–250 µs failed, 500 µs passed 25 rounds), **but a turning shaft or interrupted read needs much more**: a command inside a pending same-motor read killed at 2.62 ms (safe ≥ 3.05 ms, 214/214, C13), and a 3-tick (> 1.5 ms) cool-down after plain commands killed `2/2` runs after stopping a turning shaft (C24). **Rule:** wait **`_COOLDOWN_TICKS = 6` (> 3.9 ms)** after every command before any read request (matches MakeCode's 4 ms pre-read busy-wait, C10). Passed all board tests and stress runs on V 1.0.2 and V 1.0.3 with `0` stray zeros.
- **Single reply buffer & wiped replies (C8, C11, C12):** all four motors share one reply buffer (a second read request overwrites the first, `60/60`). A command arriving > ~0.5–1.5 ms after a read request still acts on the motor but wipes that single reply to `0` without sticky harm. Once ready (~2 ms idle, ~3 ms turning), a reply stays valid for ≥ 100 ms and captures the angle at request time.
- **Async driver rule:** serialize reads with an `asyncio.Lock`, count every frame sent to the controller, discard and retry any read whose frame count changed between request and fetch (bounded retries), and never block commands behind reads. Full record: exp16 `Notes/hardware/EF05071_smart-brick-motor.md` and `Notes/motor-zero-read-fix-plan.md`.
- **Unexplained bus loss (`unverified`, C9):** 200 back-to-back gap-0 move/stop frames on M4 caused the Nezha to vanish from I2C once; not reproduced in 12 paced pairs.

### Speed limit `0x77`, turn arrival, home pose & low-speed limits — `evidence-supported` (V 1.0.2 & V 1.0.3)

- **Multi-motor speeds (C21, C23):** because `0x77` is one controller setting latched by `0x70` at its frame, send `0x77` (only when `target_speed` changed) and `0x70` back to back with no `await` between them; read the start angle before both. Because `0x5D` ignores `0x77`, `go_to(angle, speed=...)` is implemented as a relative `0x70` move.
- **End-of-turn detection & settling (C22, C25):** initial reads of a turn can sit 3–11 tenths behind start (7/18 turns), `0x47` speed lags by 200–300 ms, and low speeds produce equal consecutive counts. Compare the unwrapped cumulative count against `start ± amount` (3° arrival margin; board ends within 0.6°), polling faster near arrival. Before a new move from a possibly moving shaft, stop and wait until the count moves ≤ 0.2° over **20 ms** (`_STILL_MS`, valid at ≥ 8 % where driven quiet stretches are ≤ 9 ms). Empty ports read `0` without error; a start check (no > 1° move within 0.5 s → stop + `MotorError`) catches unplugged or blocked shafts at start.
- **A move right after an arrived fast short move (V 1.0.3 runs 42 to 44, V 1.0.2 runs 47 and 50, 2026-12-30/31; `evidence-supported`, one rig):** a relative move `0x70` ends at the shaft's true position when its frame arrives plus the amount. A fast short move (`turn(45)` at 100 %) counts as arrived within 3° while the shaft runs on for **48–182 ms (median 119–140)**; a start count read in that run-out made the next move end 3.1–5.0° short, and 7 of 40 `turn(720, 30 %)` hung (V 1.0.3, unfixed). Fix in exp16 `motor.py`: wait for stillness (20 ms still, no stop frame) before the start read when the last arrival is < 300 ms old, plus an exit for a shaft that stands still (near its target: arrived; far: stop and `MotorError` after 0.5 s). With the fix 40 of 40 ended by arrival on both firmware versions (end within -0.8..+1.1° of target); the stall exit also fired once by accident on a held shaft (0.53 s after it stood still, count steady). C23's "final 20–50 ms" was for other moves; the unfixed hang was not measured on V 1.0.2. Record: exp16 `Notes/motor-turn-after-arrival-hang.md`, hardware note C32.
- **True angle vs `0x1D` jump & marked home (C15, C17, C18, C28):** the printed-dial check confirmed the angle count is the true shaft angle (within 1–3° across 7 moves of ±120°/±170°). Every EF05071 motor shares the same fixed marked home pose (thin lines on white body and red disk), preserved across power cycles and port swaps. `go_home` stops within ~4° of the marks with count `0.0` there. Its initial count jump is inaccurate — already ~9° short at 120° from home, capped near `+157°`/`-162°`, often starting near `-102°` on the negative side near half a turn, with a non-sharp split a few degrees below `+180°` per motor. Keeping a student zero across `go_home` uses the pre-command count `C` once already referenced to home (exact) and falls back to the jump `J` only on the first `go_home` after power-on.
- **Low-speed `start` weakness & firmware shift (C26, C27, C29):** V 1.0.2 failed `36/100` starts at 5 % and `3/100` at 6 % (`0/200` at 7–8 %; weakness followed one weaker motor across a port swap); V 1.0.3 shifted failures down ~3 % (`0/400` at 5–8 %, failing at 1–3 %, mostly CCW). Exp16 enforces a uniform **8 %** minimum speed (`ValueError` for 1–7 %) across both firmwares.

### Controller identity, electrical spec & USB-C — IC `unverified`; electrical/USB `evidence-supported` (2026-12-02..20)

- **No catalog driver IC:** no published source names the IC at `0x10`; the opcodes are motion-controller firmware, not a TB6612/DRV8833/L298/PCA9685 register map. Do not add a chip register map to `motor.py`.
- **Motor ports M1–M4:** ElecFreaks' Nezha V2 pin diagram labels each motor jack `RX, TX, VCC, GND` (four separate full-duplex UARTs; H-bridge likely inside EF05071). WRO Nezha Pro spec table gives motor output **6.4–8.4 V** (7.4 V 2-cell 900 mAh battery; 1 A rated / 2 A max; EF05071 runs 5.0–9.0 V) vs RJ11 GPIO 3.3 V — meter every conductor before attaching a GPIO.
- **SKU conflict:** ElecFreaks wiki title says `EF05070` (agrees with WRO), spec table says `EF02055`; EF05071 wiki lists 125 rpm (750 deg/s) no-load while measured 100 % reaches ~1030–1130 deg/s.
- **USB-C is power-only (`evidence-supported`, 2026-12-20):** nothing enumerates over USB-A on macOS, and a Mac C-to-C cable supplies no power (no CC pull-downs inferred); charge from USB-A. No published firmware-update path.

**Vendor sources (not CircuitPython imports):**
- MakeCode (canonical): <https://github.com/elecfreaks/pxt-nezha2> (`main.ts`)
- MicroPython V2: <https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/Nezha_V2.py> (V1 `Nezha.py` is the wrong protocol)
- Local `source.txt`-pinned snapshot (check freshness before relying on it): exp16 `ai-notes/Elecfreaks-Repos/EF_Produce_MicroPython/` (pin `c0b3a53`).
