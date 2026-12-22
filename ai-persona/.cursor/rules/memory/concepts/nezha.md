# Concept domain: nezha (ElecFreaks Nezha expansion board)

`[domain:nezha]` `[cross-experiment]` — **seeded 2026-09-14** (first concrete concept). Smart-motor / breakout I2C protocol for Nezha V2 (哪吒2), used by exp16 LightTower mast (later) and coding-tutor's Nezha2 target. Retrieval: `_INDEX.md` → here → `#concept`; lateral edges in `_RELATIONS.md`. **Not** general I2C-bus properties (`i2c.md`) and **not** PlanetX GPIO buttons (`lib/planetx/`). Map of all PlanetX / Nezha V2 knowledge, including what is still only in exp16: `planetx-nezha.md`.

**No CircuitPython driver existed until 2026-09-28.** Exp16 `lib/planetx/motor.py` (`PlanetXSmartMotor`) sends this frame. Host tests cover opcodes and the bookmark. On-device behavior is still `unverified` (`code_stage4.py`, not deployed). The student API is one motor with a bookmarked zero (`angle` / `go_to` / `set_zero` / `go_zero`), not a lighthouse `mast` class. Car combo blocks are not in the driver.

## Concepts

### Vendor names for the Nezha Pro connectors — `evidence-supported` (vendor wiki diagram, read 2026-10-20)

The wiki page `https://wiki.elecfreaks.com/en/microbit/expansion-board/nezha-v2/` titles the board **Nezha Pro Breakout Board (EF05070)**. MakeCode calls it "Nezha Breakout board V2", with extension `nezha2`. Its interface diagram (`nezha-v2-interface-diagram.png`) labels the connectors **"GPIO Interface"** (J1–J4), **"IIC Interface"** (the four blue-labelled I2C connectors), and **"Motor Interface"** (M1–M4). The prose headings say "IO Ports" and "IIC Connections", and the spec table says "Sensors Connectors: 8 Units". All of them are RJ11. **Act:** in student-facing docs, name J1–J4 "GPIO interface ports" and the I2C ones "IIC/I2C interface ports". "Jack" is our word, not the vendor's. Alex's direction (exp16 `lib/planetx/button.py`); the labels were checked against the diagram image. `[domain:nezha]`

### Nezha V2 smart-motor I2C protocol (8-byte frame @ `0x10`) — decode `evidence-supported`; on-device `unverified`

**Claim.** Nezha V2 intelligent motors (encoder servo-motor hybrids on ports M1–M4) are driven by **8-byte I2C writes** to 7-bit address **`0x10`**, header `0xFF 0xF9`. This is **not** Nezha V1 (`Nezha.py`: 4-byte DC-motor + 0–180° hobby-servo packets at the same address). Mixing V1/V2 frames is undefined.

**Bus on BPI-Bit-S2:** goldfinger P19/P20 = `board.SCL` / `board.SDA` (GPIO16/15). Every Nezha **IIC** jack is the **same** bus, not four independent I2C buses (`lib/planetx/ports.py` `Nezha2.I2C`). First on-device check: `0x10 in board.I2C().scan()`.

**Frame:**

```
[0]=0xFF  [1]=0xF9  [2]=motor(1–4 or 0=global)  [3]=arg_a
[4]=opcode  [5]=value_H  [6]=mode or filler 0xF5  [7]=value_L
```

16-bit values (move distance, target angle, speed-limit) are **split around byte 6** (high in `[5]`, low in `[7]`). Reads (position/speed/version) are little-endian.

**Opcodes — prefer MakeCode [`pxt-nezha2` `main.ts`](https://github.com/elecfreaks/pxt-nezha2/blob/master/main.ts) over MicroPython `Nezha_V2.py`:**

| Opcode | Job | Notes |
|--------|-----|--------|
| `0x70` | relative move | `[3]` dir CW=1 CCW=2; `[6]` Circle=1 Degree=2 Second=3; 16-bit value in `[5]`/`[7]` |
| `0x5D` | absolute angle 0–359 | `[6]` **ShortPath=1 CW=2 CCW=3** (MakeCode `ServoMotionMode`) |
| `0x60` | start at speed | `[5]` = abs(speed) 0–100; sign → `[3]` dir. Current MakeCode public `start()` |
| `0x5F` | stop | filler `0xF5` in `[6]` |
| `0x5E` | start, direction only | bak + MP `nezha2MotorStart`; **dropped from current MakeCode** |
| `0x77` | global speed-limit | `[2]=0x00`; limit = percent×9 (default 900 = 100%). MakeCode sends this **before** `0x70` |
| `0x46` | read position | wait ~4 ms; read 4 bytes LE; degrees = `(raw % 3600) * 0.1` |
| `0x47` | read speed | wait ~4 ms; read 2 bytes LE; MakeCode: `floor(raw/3.6)*0.01` laps/s |
| `0x1D` | encoder zero | MakeCode then host-delays 1 s |
| `0x88` | firmware version | read 3 bytes → `V x.y.z` |

**Do not copy MP blindly (`disputed` until on-device):**

| Axis | MakeCode (canonical) | `Nezha_V2.py` |
|------|----------------------|---------------|
| 0x5D path enum | ShortPath=1, CW=2, CCW=3 | clockwise=1, CCW=2, shortest=3 — MP “CW” is firmware ShortPath |
| start | `0x60` + speed | also public `0x5E` (no speed) |
| 0x70 | preceded by `0x77` | `0x77` omitted |
| 0x47 formula | `floor(raw/3.6)*0.01` laps/s | `raw * 0.0926` (not equivalent) |

**Host vs firmware:** MakeCode “wait until done” is an **estimated** `motorDelay` from `servoSpeedGlobal` (100% ≈ 900 deg/s + 500 ms fudge), not an encoder-done handshake. Absolute-move “sync” is a **fixed 0.5 s**. Relative-angle zero is a **host array**. Combo/diff-drive is two I2C writes + host wheelbase math — unused by LightTower.

**LightTower Watch II (M4):** 10°/240° nudges = `0x77` then `0x70` Degree; `parkposition` = `0x46` stored in a student variable; continuous spin = `0x60` until `0x5F`. Mounting decides which way is “West”.

**CircuitPython constraints (when a driver exists):** `board.I2C()` lock around write and around write+settle+read; **no yield** in the ~4 ms waits after 0x5D and after a 0x46/0x47 request (MakeCode busy-waits both; its “do not insert other tasks, otherwise there is a BUG” comment is at the 0x5D wait only). Do not wrap Exp09/`elecfreaks_planetx` (V1).

**How to check status:** on-device queue in the unpack digest §8 (`i2c.scan` → `0x88` → 0x60/0x5F smoke → 0x46 delta after 0x70 90° → 0x5D enum A/B). Until scan sees `0x10`, every on-device claim stays `unverified`.

### Back-to-back I2C frames put the Nezha V2 controller into a zero-read state — `evidence-supported` (one Nezha V 1.0.3, 2026-12-15)

When two I2C transactions to `0x10` follow each other with no pause (a 4 ms wait before the reply is not enough), the controller starts answering every angle and speed read with 0 while the motors still obey commands. The state outlasts a restart of the MCU board and clears only when the Nezha is power-cycled. A pause of 1 ms or more after each transaction (sweep 20, 10, 5, 2, 1 ms; 0 ms failed) did not trigger it in 3 rounds per gap. Open: whether the pause matters after commands, after reads or both, and whether 1 ms holds over long runs. Evidence and logs: exp16 `CONCLUSIONS.md` row dated 2026-12-15 (`[domain:nezha]`).

**Refinement, 2026-12-16 (`evidence-supported`, one Nezha V 1.0.3; Alex calls it the zero-read bug).** What triggers it: a command frame for a motor (move `0x70`, stop `0x5F`, start `0x60`) followed with no pause by a read of the SAME motor killed the reads at the first pair in 3 of 3 runs; the speed-limit frame (`0x77`, port 0) followed by a read or a move did not (400 pairs); a command for one motor followed by a read or a command for the OTHER motor gave no sticky death in 559 pairs and two transient zero replies (a single read returned 0, the next one was fine). Pause after a command before the next frame for any motor, whole library pattern: 100, 158, 199 and 250 us failed within 1 to 14 rounds, 500 us passed 25 rounds; the failure rate falls roughly by a factor 10 per 120 us. Separate effect, not sticky: a stop frame for the other motor that reaches the controller later than about 1.5 ms after a read request and before its fetch wipes that reply to zero (a frame arriving earlier does not; other commands and the same motor were not tested late), and a second read request replaces the pending reply (one reply buffer). The vendor MakeCode extension waits 4 ms before every angle and speed read request (and 4 ms after `0x5D`), which is a built-in cool-down; the vendor MicroPython driver does not (source reading, 2026-12-16). Start at exp16 `projects/circuitpython-exp16-planetx/ZERO_READ_BUG.md` (what to read for which question); counts and the experiment recipe: repo `Notes/hardware/EF05071_smart-brick-motor.md` and `scripts/nezha_zero_read_probe/`.

**Refinement, 2026-12-21 (`evidence-supported`, one Nezha V 1.0.2; exp16 experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`, deployments 5, 8, 9).** A read cool-down of only 3 ticks (more than 1.5 ms) after a plain command let the library drive the controller into the dead state within one pass of `code_stage4c.py` in 2 of 2 runs, both right after a stop of a turning shaft followed by reads; 6 ticks (more than 3.9 ms) after every command passed 26 of 26 experiments. So the 0.5 ms of the at-rest pairs above does not carry over to a turning shaft. In the dead state the controller still carries out commands (both shafts turned; Alex watched); only the replies are 0. After a power cycle the target speed `0x77` is 100 percent and the counts are 0.
**Vendor wait map, 2026-12-18 (`evidence-supported` as a source reading of `pxt-nezha2` `main.ts` commit `1f37a92`; not a board result).** MakeCode
busy-waits (no other fiber runs) 4 ms before every angle/speed request, 4 ms between request and fetch, and 4 ms after an absolute move `0x5D`
before ANY next frame; the "no other task may be inserted, otherwise there is a BUG" comment sits at the `0x5D` wait, not at the read waits. The
version read `0x88` has no wait before or after the request (its reply is ready at once). `0x77` is only ever sent directly before `0x70`. Pauses
after moves and the 1 s after `0x1D` yield (move-completion waits, not protocol pauses). Against the zero-read fix plan: the vendor waits more after
`0x5D` (commands too) and between reads (over-cautious: reads at gap 0 were harmless on the board); no board run has ever sent `0x5D` or `0x1D`.
Set comparison and verdicts: exp16 `ai-notes/2026-12-18_makecode-wait-sets/NOTES.md` (gitignored, may vanish; script re-derives it from the source).

**Read timing, 2026-12-19 (`evidence-supported`, board run `code_stage4d.py` M0, one Nezha V 1.0.3, 60 fetches per wait).** The reply to an angle
request is ready about 2 ms after the request (3 ms while a motor turns); an earlier fetch returns 0 or a wrong nonzero angle, without lasting harm.
Once ready, the reply stays right for at least 100 ms and holds the angle at the request time. A blocking read (request, `time.sleep(0.004)`,
fetch) costs 7.2 ms, of which the two I2C calls take about 3.1 ms. Details: repo `Notes/hardware/EF05071_smart-brick-motor.md`, C11 and S4-M0.

**More board results, 2026-12-19 (`evidence-supported`, `code_stage4d.py` runs 1 and 2, small counts).** A command inside a read's window always
acts, and the reply is lost from about 500 us on. Two absolute moves `0x5D` of one motor 1 ms apart killed the reads; 2 ms after `0x5D` every frame
kind was safe (the vendor's 4 ms "BUG" wait). The zero command `0x1D` drives the shaft home at up to ~640 deg/s and the count ends at 0 after ~0.5 s;
reads right after it stay alive. A request for motor p, a command for p in its window, the reply left unfetched, and a new request for p at least
2 ms later killed the reads in 2 of 2 lives (cause open: the unfetched reply or the pause). Empty ports read 0 with no error. Record: repo
`Notes/hardware/EF05071_bench-log.md` (C12 to C15 in the hardware note).
Run 3 (same day): the pause decides that last kill, not the unfetched reply (1.86 ms killed, 3.7 ms and more passed 40 of 40), so a read after
any command should wait about 4 ms when commands can land inside a read. `0x1D` drives the shaft the short way to a fixed home of each motor that
survives power cycles (not the power-on pose). An absolute move goes to the nearest pose with that angle and never unwinds the count (C13, C15,
C16 in the hardware note).
Run 4 by eye: the home is stored in each motor (motors swapped between ports keep it); it is the same marked pose on every motor (thin lines on
body and red disk; Alex corrected 2026-12-22 an earlier "different homes": those were left-over poses); a Nezha power-off
reads as a press of the PlanetX stop button on J3.
Runs 5 and 6 (M13, M14): `0x1D` drops the counted turns (5 of 5) and ignores a stop during its drive home (12 of 12); path byte 3 of `0x5D` forces
the falling direction (4 of 4). After a command inside a pending same-motor read, 2.62 ms killed once (1 of 41 near 2.5 ms) and 3.05 ms or more
passed 214 of 214, so the library keeps more than 3.9 ms.
The angle count never wraps, grows CLOCKWISE, is 0 at the power-on pose of every Nezha life and is normalized only by `0x1D`. Its jump is only
about the distance from home (a few degrees short, capped near +157 and -162 degrees; split a few degrees below +180, per motor). A stop halts
`0x60` runs, `0x5D` moves and `0x70` relative moves (with coasting), not the drive home; a move of the same motor sent during the drive home or up
to 200 ms after arrival is lost (runs 8 and 9; hardware note C17, C18).

### The Nezha V2 speed limit `0x77` is one controller setting; absolute moves ignore it; how a turn ends — `evidence-supported` (one Nezha V 1.0.2, 2026-12-20)

Board probes (exp16 `code_stage4f.py`, P1 to P4; record: exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md`, run 1; hardware note C21 to C23):
- **One setting for all motors**: a `0x77` frame addressed to port 3 or 4 sets the same limit as port 0 (last frame wins, 10 of 10 trials).
- **A relative move `0x70` takes the limit current at its frame and keeps it**: a limit sent 0 to 200 ms after the move frame never changed it
  (32 of 32). So code with several tasks must send limit and move back to back (no `await` between); a read between them lets another task's limit
  overtake (exp16 library defect, fixed).
- **An absolute move `0x5D` ignores the limit**: about 1030 degrees per second at 20, 50 and 100 percent; a relative move gives 191, 530, about 1050.
  `start` `0x60` carries its own speed (about 11.3 degrees per second per percent). Alex: matches his memory of earlier experiments (2026-12-20).
  Not tested: the value after power-on, survival across a power cycle, whether `0x60` or `go_home` changes the setting (probe exp16
  `code_stage4g.py` planned, experiment log section 6 item 3).
- **Around a turn**: at rest the count does not change; a relative move ends within 0.6 degrees of its target; the first reads of a turn can lie 3 to
  11 tenths behind the start (7 of 18 turns: settling from the move before, noise at low speed), so an end-of-turn rule must not add steps modulo one
  turn; compare the cumulative count with start plus the amount. The speed reply `0x47` lags the count by 200 to 300 ms at the end, and at 2 percent
  a third of neighbour counts 14 ms apart are equal: neither is a good "arrived" signal.
- **A relative move sent while the shaft still moves** (`[candidate]`, timing analysis only, 2026-12-21): the start count is taken about 4 to 6 ms
  before the move frame arrives, so after a stop (coasting 7 to 41 degrees) or over a running move the motor ends up to about 6 degrees from
  "read start + amount" at top speed; a wait for within 3 degrees of that never ends. Check: exp16 experiment log section 6, item 6.
- **A switched-off Nezha fails before any frame** (`evidence-supported`, one run, BPI-Bit-S2 + Nezha V 1.0.2, 2026-12-21): `busio.I2C` refuses
  the bus with `RuntimeError: No pull up found on SDA or SCL` (the bus pull-ups are powered by the Nezha), so the first motor's construction
  raises `RuntimeError`, not the `OSError` of a failed write. With the Nezha switched on again the same program constructs fine on retry.
- **The count is the true shaft angle; the zero-command jump is the error** (`evidence-supported`, by eye with a printed dial, M3, V 1.0.2,
  2026-12-22): moves of 120/170 degrees by the count land on the dial as expected; the jump is short by ~9 deg already at 120 deg from home
  (12-13 at 170, capped +157). The home pose is marked on the motor (thin lines on body and red disk); `go_home` stops within ~4 deg of it
  and the count reads 0.0 there (so later angles count from the actual stop). Vendor: positioning accuracy 3 deg. exp16 hardware note C28.
- **Low-speed `start` failures depend on the controller firmware** (`evidence-supported`, one life each, same two motors, 2026-12-22): V 1.0.2
  failed 36/100 starts at 5 % and 3/100 at 6 %; V 1.0.3 failed 0/100 at each of 5 to 8 %, with shorter start delays (median 37-44 ms vs
  52-69). Below 5 % V 1.0.3 fails too (1 %: 18/100, 2 %: 5/100, 3 %: 3/100, 4 %: 0; mostly counterclockwise): the firmware shifts the
  failing range down by ~3 %, it does not remove it; the weaker port was M4 here, but the motors may have been swapped by replugging (not
  logged), so one weaker motor (Alex's intuition) stays the likely reading. Label motors in future runs. exp16 hardware note C29.

### The opcodes do not identify a catalog motor-driver IC — chip `unverified`; frame mismatch `evidence-supported` (2026-12-02)

**Claim.** No published source names the IC at I2C `0x10`. The opcode set (absolute angle, encoder tenths, speed, firmware version `0x88`) is motion-controller firmware, not a TB6612 / DRV8833 / L298 / PCA9685 register map. Controllers that share only the address `0x10` or a `0xFF` header (Nezha V1, Rhino RMCS-220x, Mini-SSC, DFRobot SDB, M5Stack RoverC-Pro) use different frames. WRO's connector table labels M1–M4 UART and the blue jacks IIC. The H-bridge is then likely on the far side of that UART, in or behind the PlanetX Smart Brick Motor (EF05071). That split is not confirmed by a schematic.

**SKU conflict, same day.** Elecfreaks wiki title says EF05070; that page's spec table says EF02055. WRO says EF05070. Do not pick one until the board label is read. EF05071 no-load speed is 125 rpm (750 deg/s). MakeCode's 100% code is 900. Those numbers are both published and are not the same.

**Motor-port electrical spec, 2026-12-19 (`evidence-supported` by the WRO Nezha Pro spec table, one secondary source; not measured).** "Motor
Output Working Voltage 6.4~8.4V" (rated 7.4 V, 2-cell battery 900 mAh), motor port 1 A rated / 2 A max, "RJ11 Connection Output Voltage 3.3V";
motor EF05071 runs on 5.0–9.0 V. So a motor-jack conductor very likely carries battery voltage: meter every conductor before connecting a GPIO.
**Pin order, 2026-12-20 (`evidence-supported`, vendor "Nezha 2" pin diagram on the ElecFreaks wiki, Space Science Kit page "Nezha Breakout Board
V2 Introdution" § interface pins):** each motor jack M1–M4 is `RX, TX, VCC, GND` (four separate full-duplex UARTs); the USB-C port is labelled
and described as charging only (5 V 3 A); no firmware-update path is published. Signal level still unmeasured.
**USB-C is power-only, on the board (2026-12-20, `evidence-supported`, one Nezha V2, macOS host):** on a USB-A port (5 V, switch on, charging)
nothing enumerates and the kernel logs no attempt; with a C-to-C cable from a Mac the board gets no power at all (no Type-C sink pull-downs on CC,
inferred). Charge it from USB-A; the breakout firmware is not reachable over USB (chip markings or SWD would need the case open). Reverse-engineering plan (gitignored): exp16 `ai-notes/2026-12-19_motor-uart-sniffing/`.

**Act.** Do not add a chip register map to `lib/planetx/motor.py`. Keep the MakeCode frame. Source table: exp16 `ai-notes/digests/nezha-v2-motor-controller-identity.md`.

**Unpack (gitignored, may vanish):** exp16 `ai-notes/digests/nezha-v2-motor-protocol.md` — full source ranking, bak-vs-current names, combo math, verification steps. Durable facts are **this concept**; do not treat the notes folder as the only home. The 2026-12-02 identity search is exp16 `ai-notes/digests/nezha-v2-motor-controller-identity.md`.

**Vendor sources (not CircuitPython imports):**
- MakeCode: <https://github.com/elecfreaks/pxt-nezha2> (GitHub only — not in the local snapshot tree)
- MicroPython V2: <https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/Nezha_V2.py>
- MicroPython V1 (wrong protocol): <https://github.com/elecfreaks/EF_Produce_MicroPython/blob/master/Nezha.py>
- Exp16 README § *ElecFreaks PlanetX / Nezha — protocol sources*
- **Local alternate (may vanish; check freshness):** exp16 `ai-notes/Elecfreaks-Repos/EF_Produce_MicroPython/{Nezha_V2.py,Nezha.py}` — pin `c0b3a53`; PlanetX sensors: `…/PlanetX_MicroPython/` pin `268740c`. Procedure: exp16 CONTEXT *Local vendor snapshots*.

**Refinement, 2026-12-21, low speeds (`evidence-supported`, Nezha V 1.0.2, two motors; exp16 hardware note C25 to C27).** `start` (`0x60`) often does not turn a shaft below about 7 percent (36 of 100 at 5, 3 of 100 at 6, 0 of 200 at 7 and 8), mostly counterclockwise and mostly one motor (the weakness followed the motor across a port swap); a relative move turns down to 1 percent but in small jumps. The count moves in steps of about 0.25 and 0.55 degrees with about 0.25 degrees of noise, so stillness needs a window, not one equal pair: a shaft driven at 1 to 2 percent can stay within 0.2 degrees for up to 24 ms, at 7 percent for at most 9 ms. The exp16 library therefore refuses speeds 1 to 7 (`ValueError`) and keeps a 20 ms stillness window (decisions D-ZR34, D-ZR35 in `Notes/motor-zero-read-fix-plan.md`).
