# EF05071 PlanetX Smart Brick Motor

Encoder motor with a built-in controller, driven over I2C through the Nezha2 board. Library: `PlanetXSmartMotor` (`lib/planetx/motor.py`).
Source tags: see [README.md](README.md). The wire protocol (frame layout and opcodes) is documented in the docstrings of `lib/planetx/motor.py`;
this note holds the hardware facts and board evidence around it (conclusions **C1–C32** across Nezha firmware **V 1.0.2** and **V 1.0.3**).

## Index — read selectively

Read this table and `### Digest: read this first` to decide whether you need deeper sections. Jump by heading or grep for `**C<n>.` (anchors are stable; avoid reading the ~90-line run catalogue unless auditing counts).

| Section / anchor | Covers (decide whether to read) | Role & size |
|---|---|---|
| `## Specification [wiki]` & `## Wiring` | Electrical/mechanical ratings, RJ11 M1–M4 → shared I2C `0x10` bus | Reference, ~25 lines |
| `### Digest: read this first` | Current-state takeaways across C1–C32 (bug, pacing, motion, speed, home, V 1.0.2 vs V 1.0.3); sufficient for most tasks | Summary, ~12 lines |
| `### Glossary` | Definitions of *frame, pause (`gr`/`gw`), pair, round, sticky vs transient zero, wiped reply, early fetch, canary, life* | Reference, ~17 lines |
| `#### C1–C10` (`**C1.`–`**C10.`) | Zero-read bug trigger (same-motor cmd→read), harmless pairs, pause curve, MakeCode 4 ms pre-wait, unexplained `GS` bus loss | Conclusions, ~35 lines |
| `#### C11–C14` (`**C11.`–`**C14.`) | Read settle (2–3 ms), 100 ms validity, 7.2 ms blocking cost, single reply buffer, late-cmd wipe, interrupted-read pause (> 2.6 ms), `0x5D` back-to-back kill | Conclusions, ~35 lines |
| `#### C15–C20` (`**C15.`–`**C20.`) | Zero/home command `0x1D` (marked home, drops turns, stop ignores it, lost moves), `0x5D` path bytes, unwrapped angle count & jump cap, `stop` coasting, MakeCode & MicroPython driver gaps | Conclusions, ~85 lines |
| `#### C21–C24` (`**C21.`–`**C24.`) | Controller-wide speed limit `0x77` (`0x5D` ignores it), turn arrival & polling, 3-tick (1.5 ms) cool-down failure vs 6-tick (> 3.9 ms) hold | Conclusions, ~45 lines |
| `#### C25–C31` (`**C25.`–`**C31.`) | Low-speed `start` weakness & 8 % floor, 20 ms stillness window, printed-dial check (count = true angle), switched-off Nezha `RuntimeError`, braked turn, V 1.0.3 full pass & ~3 % low-speed shift, moves of 1 to 3 degrees, the speed reply carries no sign, printing speed values in hundredths | Conclusions, ~65 lines |
| `#### C32` (`**C32.`) | Run-out after a fast short move: the move counts as arrived while the shaft still runs on 59 to 175 ms, a move started then misses its true start and could hang (7 of 40, V 1.0.3); the library fix and its board results | Conclusion, ~30 lines |
| `### Consequences for the library` | How `_MotorController` / `lib/planetx/motor.py` implements these rules + board pass summary (decisions live in `Notes/motor-zero-read-fix-plan.md`) | Design link, ~35 lines |
| `### Uncertainty` & `### Next steps` | Untested edges (e.g. `0x47` right after cmd, 400 kHz, heavy load, MakeCode raw reproduction) and remaining open checks | Open edges, ~30 lines |
| `## Open hardware questions` | Earlier hardware questions, now marked answered with source pointers | Archive/summary, ~20 lines |
| `### Rig and procedure` & `### Run catalogue` | Exact reproduction setup and raw run tables S1–S3, S5–S6 (S4 lives in `EF05071_bench-log.md`; S6+ in `EF05071_speed-and-arrival-log.md`) | **Audit-only**, ~115 lines |
| `### Statistics` & `### Hypotheses` | Failure-rate fit, BPI-Bit-S2 `ticks_ms`/`asyncio` wait costs, and `unverified` firmware hypotheses | **Audit / deep dive**, ~45 lines |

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

## Board findings: the zero-read bug, motion, speed, and firmware [board]

Observed 2026-12-11 through 2026-12-22 (series S1–S6 and deployments 1–25) on one BPI-Bit-S2 (CircuitPython 10.3.0) with two smart motors on M3 and M4 across **two Nezha boards** (firmware **V 1.0.2**, `01 00 02`, and **V 1.0.3**, `01 00 03`). Status: **evidence-supported** (many runs across two Nezha firmware versions, one MCU board, small counts per setting). Nothing here is `verified`. The project owner calls the sticky-zero effect the **zero-read bug**.

### Digest: read this first

- **The zero-read bug (C1, C6, C7).** A **command frame for motor p** (move `0x70`, stop `0x5F` or start `0x60`) followed with **no pause** by a **read of the same motor p** puts the controller (`0x10`) into a sticky state (`3/3` first pairs) where **every angle and speed read returns 0** while motors still obey commands. It survives MCU restarts; only **power-cycling the Nezha** clears it. Different-motor pairs (`559`) and speed-limit frames `0x77` (`400`) never triggered it (2 transient single zeros in 279 cross-motor checks, C2–C3).
- **Required cool-down (C4, C13, C24).** At rest, failure rate falls ~10× per 120 µs (0–250 µs failed, 500 µs passed 25 rounds), **but a turning shaft or interrupted read needs much more**: a command inside a pending same-motor read killed at 2.62 ms (safe ≥ 3.05 ms, `214/214`, C13), and a 3-tick (> 1.5 ms) cool-down after plain commands killed `2/2` runs on V 1.0.2 after stopping a turning shaft (C24). **6 ticks (> 3.9 ms)** after every command passed all `code_stage4c` and `code_stage4e` runs on both V 1.0.2 and V 1.0.3 with `0` stray zeros (C24, C29).
- **Single reply buffer & wiped replies (C8, C11, C12).** Replies are ready ~2 ms after the request (3 ms turning), stay valid ≥ 100 ms, and hold the angle at request time (blocking 4 ms read costs 7.2 ms). All 4 motors share one reply buffer (a second read overwrites the first, `60/60`), and a command arriving > 0.5–1.5 ms after a request still acts but wipes that single reply to `0` without sticky harm.
- **Speed limit `0x77` & `0x5D` (C14, C16, C21, C23).** `0x77` is one controller-wide setting (power-on default 100 %); relative moves (`0x70`) latch it at their frame (~9.2–10.6 deg/s per %); `start` (`0x60`) carries its own speed (~11.3 deg/s per %); absolute moves (`0x5D`) **ignore `0x77`** (~1030 deg/s), never unwind turns, follow MakeCode path bytes (`1` short, `2` CW, `3` CCW), and need ≥ 2 ms (vendor 4 ms) before a next frame (1 ms killed, C14). The library therefore implements `go_to` as a relative `0x70` move.
- **Angle count & zero/home command `0x1D` (C15, C17, C18, C28).** The count is an unwrapped signed 32-bit tenth-degree value that grows CLOCKWISE, starts at `0` at Nezha power-on, and **is the true shaft angle** (printed-dial check V1: within 1–3° in `7/7` moves, C28). `0x1D` drives the shaft the short way (~640 deg/s, ~0.5 s) to the **same fixed marked home pose on every motor** (thin lines on body and red disk), drops counted turns, and sets count to `0` within ~4° of the mark; its initial jump is short (~9° already at 120°) and capped near +157/-162° (split a few degrees below +180°). `0x1D` needs no pre-read pause, ignores `stop`, and drops moves sent during the drive or ≤ 200 ms after arrival (`go_home()` holds commands for 1 s).
- **Stopping, stillness & low-speed floor (C18, C22, C25–C27, C29).** `stop` halts `start`, `0x5D`, and `0x70` (coasting 7–41°). On V 1.0.2, low-speed `start` failed `36/100` at 5 % and `3/100` at 6 % (`0/200` at 7–8 %; weakness followed one motor across a port swap); V 1.0.3 shifted failures down ~3 % (`0/400` at 5–8 %, failing at 1–3 %). The library enforces a uniform **8 %** minimum speed and a **20 ms** stillness window (a shaft driven at 7 %, the measured speed nearest to that floor, was quiet for at most 9 ms, C25).
- **Small moves & the speed reply (C30).** A relative move of 2 and 3 degrees turned the shaft in `192/192` trials on V 1.0.2 and V 1.0.3 (half of the amount covered 25–54 ms after the frame); a move of 1 degree did not in `9/96` (V 1.0.3 `8/48`, V 1.0.2 `1/48`). The speed reply `0x47` is the magnitude only (467–471 in both directions at 50 %); the sign is in the count.
- **Run-out after a fast short move (C32).** `turn(45)` at full speed counts as arrived within 3 degrees while the shaft runs on for another 59 to 175 ms (median 119 to 139; V 1.0.2 and V 1.0.3). A relative move (`0x70`) ends at the shaft's true position at its frame plus the amount, so a move started inside that window and based on a count read then ended 3 to 5 degrees short and its wait never ended (V 1.0.3 without the fix: 7 of 40). The library now waits for stillness before such a start read (within 300 ms of an arrival) and ends a wait for a shaft that stands still (C32).
- **Printing speed values (C31).** On the BPI-Bit-S2 (CircuitPython 10.3.0, 32-bit floats) `n * 0.01` prints with extra digits for 1553 of the 18205 possible hundredths `n` (0.99 as `0.9899998`); `n / 100` prints the plain hundredths for all of them. `laps_per_sec` divides.
- **Switched-off Nezha & braked shaft (C28).** Because the Nezha powers the I2C pull-ups, opening `busio.I2C` while the Nezha is switched off raises `RuntimeError: No pull up found on SDA or SCL` (`2/2`). Light fingertip braking on a `turn` slows the shaft without tripping an error once it starts moving.
- **Vendor drivers (C10, C19, C20).** MakeCode `pxt-nezha2` avoids the bug with a built-in 4 ms busy-wait before `readAngle`/`readSpeed` and 4 ms after `0x5D`; MicroPython `Nezha_V2.py` omits both and reads negative angles 169.6° off. Raw MakeCode trigger recipe (not run): `scripts/nezha_zero_read_probe/MAKECODE.md`.
- **Reproduce & test hygiene.** Use `scripts/nezha_zero_read_probe/` (each kill costs one Nezha power cycle). Do not redo the 0–1 ms gap bracket, the same-motor first-pair control (`3/3`), or long identical forth-and-back move series (vary moves, stay below ~100 repeats).

### Glossary

- **Frame:** 8 bytes sent to `0x10`: `[0]=FF [1]=F9 [2]=port [3]=arg [4]=opcode [5]=high [6]=mode [7]=low`. **Command frame:** a frame with no reply
  (move, stop, start, speed limit `0x77`). **Read:** a request frame (`0x46` angle, `0x47` speed, an I2C write), a wait of 4 ms, then the **fetch**
  (an I2C read of 4 or 2 bytes). The angle is a signed 32-bit little-endian count of tenths of a degree, cumulative (11872 after 1187 degrees).
- **Pause (gap):** time between the end of one I2C transaction and the start of the next. In the probe `gr` is the pause after a read, `gw` the pause
  after a write. `0` means no deliberate pause (about 20 us of Python overhead remain; a back-to-back 8-byte write takes 1.09 ms in total, of which
  about 0.85 ms is wire time at 100 kHz).
- **Pair:** two frames with `gw` between them (for example a move for motor 3 and then an angle read of motor 3), followed by a rest of 0.05 to 0.35
  s. **Round:** M3 and M4 each turn 20 degrees out and back (4 turns, 6 command frames), the test bench's monitor reading both motors every 100 ms.
- **Zero-read bug, sticky zero:** reads stay 0 until the Nezha is power-cycled. **Transient zero:** one reply is 0 and the re-read 20 ms later is
  fine. **Wiped reply:** a reply that became 0 because a command arrived after the reply was ready (the harmless second effect). **Early
  fetch:** a fetch less than about 2 ms after the request; it returns 0 or a wrong nonzero value (C11), also harmless.
- **Canary:** the probe's liveness check with 20 ms pauses (always safe): version, then M3 and M4 each 20 degrees out and back. `ok` means all four
  moves arrived; `DEAD` means a move did not arrive within 4 s because every angle read was 0.
- **Life:** the time between two Nezha power cycles. A run that kills the reads ends the life.

### Conclusions

Each line states what the evidence supports, with the run IDs of the catalogue. Grouped into six topic blocks; C1–C32 numbering is unchanged.

#### C1–C10: Zero-read bug trigger, pause curve & MakeCode pre-wait

1. **C1. The trigger is a command for motor p followed directly by a read of the same motor p.** Move (`PAIR_RS`, S3-11), stop (`STOP_R`, S3-12) and
   start (`START_R`, S3-19): sticky zero in the first pair, 3 of 3. An earlier `PAIR_RS` run of 40 pairs also ended dead (the pair number was not
   logged, S3-4). Evidence-supported; the per-pair kill rate is at least about one in two (3 first-pair kills), not measured more finely.
2. **C2. Other pairs did not trigger the sticky state.** Move for p then read of the other motor (`PAIR_RO`, 319 pairs: S3-2, S3-5, S3-7) and then
   move for the other motor (`PAIR_MO`, 240 pairs: S3-3, S3-8): no sticky death (the first 40 pairs of each had no in-pair zero check). Speed-limit
   frame then read (`LIM_R`, 300 pairs, S3-9) or then move (`LIM_M`, 100 pairs, S3-10): no zero reply. Move for p then stop for p (`PAIR_MS`, 12
   pairs, S3-20): no kill. Writes only (`WW`, 300 frames, idle) and reads only (`RR`, 200 idle and 300 with M3 turning) at gap 0: no kill. Reads
   alternating with a stop for the other motor (`RW`, 150 and 150): no kill.
3. **C3. Three transient zeros:** two in the read of the other motor right after a move (pairs 79 and 108 of the 279 pairs with an in-pair check,
   S3-5, S3-7) and one in the `WIN_M` window test (1 of 30, S3-17): single lost replies, the Nezha healthy afterwards.
4. **C4. The pause needed after a command is of the order of a millisecond.** With a pause after command frames only (reads at gap 0), the full
   library pattern failed at 0 us (round 1, S1-5 and S2-7), 100 us (round 1, S2-9), 158 us (round 2, S2-11), 199 us (round 5, S2-12) and 250 us (round
   14 of 20, S2-13; an earlier 250 us run, S2-8, had passed 5 rounds), and passed 500 us in two runs (S2-8, 5 rounds; S2-10, 20 rounds). The direction
   split shows the pause matters after command frames: gap 0 after reads with 20 ms after commands survived 3 rounds (S2-6), 20 ms after reads and 0
   after commands failed in round 1 (S2-7). There is no sharp threshold (see Statistics).
5. **C5. A pause after reads is not needed.** Reads followed directly by anything were harmless in every run.
6. **C6. The failure does not depend on the library.** Bare I2C with the library's frames reproduces it (S1 and S2).
7. **C7. The sticky state lives in the Nezha.** It survives MCU soft reloads, MCU restarts and a well-paced run; only a Nezha power cycle clears it
   (S1 runs 3, 4a, 4b).
8. **C8. A stop frame arriving late in a read's window wipes the reply** (`WIN_*`, S3-13, S3-15 to S3-18; mixed with a delay in S3-6): a stop for the
   other motor 100, 250 or 500 us after the request left the reply intact (30 of 30 each); 1000, 2000, 3000, 5000 and 20000 us after it, the reply was
   0 (30 of 30 each). With no frame in the window (`WIN_N`) a fetch 4 to 24 ms after the request was correct (30 of 30 each). Frames sent right after
   the request (gap 0) left the reply intact: stop for the other motor 60 of 60, stop for the same motor 60 of 60. A second read request for the other
   motor at gap 0 replaced the reply (60 of 60 returned the other motor's value). The wipe was not sticky. It fits C11: a command wipes the reply only
   once the reply is ready.
9. **C9. Unexplained:** `GS` (S2-2: move 2 degrees then stop for M4, 100 pairs, 200 frames, no gap, no rest) was followed by the Nezha leaving the bus
   (`OSError 5`, then `No pull up found on SDA or SCL` although the blue power LEDs stayed on and the motors twitched). Twelve pairs of move-then-stop
   with a rest after each (`PAIR_MS`, S3-20) did not reproduce it.
10. **C10. The vendor's MakeCode code has the cool-down built in** (source `pxt-nezha2` `main.ts`, read 2026-12-16; `evidence-supported` as a reading,
    not tested on a board): `readAngle` and `readSpeed` start with a 4 ms busy-wait, `moveToAbsAngle` waits 4 ms after the command (comment: do not
    delete it, no other task may run, "otherwise there is a BUG"), `reset` is followed by a 1 s wait, `move` by an estimated motion time. The vendor's
    MicroPython driver (`Nezha_V2.py`) has no pre-wait: 4 ms (angle) and 3 ms (speed) only after the request. Consequence: a program of vendor blocks
    cannot produce the trigger pair; this fits a bug the vendor knew, and it explains why the library port, which kept only the wait after the
    request, triggers it.

#### C11–C14: Read timing, reply buffer & interrupted reads

11. **C11. The reply is ready about 2 ms after the request (3 ms while a motor turns) and then stays valid for at least 100 ms** (S4-M0, angle
    `0x46` of M3, 60 fetches per wait, no command near the reads). Wait = end of the request write to the start of the fetch. At rest every fetch from
    2 ms on was right (1.5 ms: 59 of 60); with M3 turning at 30 percent every fetch from 3 ms on (2 ms: 58 of 60, one 0 and one wrong value). At
    1 ms only 3 to 6 of 60 were right, the rest 0 or a wrong nonzero value; at 0.5 ms and less nearly all were 0. The value is the angle **at the
    request**, not at the fetch: while M3 turned, fetches 100 ms after the request deviated by about 1 tenth from the angle at the request time. An
    early fetch does not harm the controller (the reads stayed alive), so a single zero can also mean "fetched too early". The danger is the wrong
    nonzero value, which no check can tell from a real angle: the wait after the request is a hard lower bound. Measured cost of one blocking read as
    the library does it (request, `time.sleep(0.004)`, fetch; median of 40): request write 1.8 ms, sleep 4.06 ms, fetch 1.34 ms, **7.2 ms in total**
    (7.0 to 7.4); the wire calls take about 3.1 ms, more than the 1.3 ms computed from the bit rate (bus lock and driver overhead, not separated).
12. **C12. Commands in a read's window always act; the reply is consumed by its fetch** (S4-M1 to S4-M6). Every command sent between a request and
    its fetch took effect (stop, start, relative move and speed limit, other and same motor, 0 to 3 ms after the request, 90 of 90). The reply
    survived only a command sent right after the request (18 of 18); from 500 us on it was 0 (17 of 18 at 500 us). This differs from C8, where a
    stop 500 us after the request left the reply intact (30 of 30); here M3 turned and the fetch came 6 ms after the request, but the cause is not
    known. A second fetch without a new request, and a fetch with no request at all, return 0. Unread requests (1, or 20 in a row) do not disturb
    the next read. Polling every 25 or 100 ms does not change a 273 degree move (spread 3 tenths over 9 runs). An empty port (M1, M2) answers angle
    and speed with 0 and no error, accepts a stop, and the version reply does not depend on the port.
13. **C13. After a command for motor p that arrives inside a pending read of p, a new request for p needs more than 2.6 ms; 3.05 ms and more was
    safe** (S4-M7, runs 1 to 3; S4-M14, runs 5 and 6). Sequence: request for M3 (M3 turning), 2 ms, stop M3 or start M3, a pause, request for M3, 4
    ms, fetch. A pause of at least 2 ms with the lost reply not fetched killed the reads in runs 1 and 2; with the lost reply fetched first, a
    measured pause of 1.86 ms killed them in run 3 (trial 1). Pauses of 3.7 to 8 ms (measured) passed 40 of 40 (stop and start, fetched or not). The
    same sequence with a stop or start of M4 passed at 2 ms (20 trials). So the pause decides, not the fetch. Plain command-then-read pairs need much
    less (0.5 ms passed 25 rounds, S2; C4): a command that hits a pending same-motor read leaves the controller busy for longer. S4-M14 filled the gap
    with blocks of 6 trials per motor (M3 and M4, stop and start, measured pauses; two Nezha lives): 3.54 to 3.69 ms passed 60 of 60, 3.05 to 3.17 ms
    passed 114 of 114, 2.53 to 2.66 ms passed 40 of 41: the reads died once, at 2.62 ms (M4, stop). The kill rate falls with the pause, without a
    sharp edge; at about 3.1 ms it is below about 2.6 percent per trial (0 of 114, 95 percent confidence).
14. **C14. An absolute move followed about 1 ms later by another absolute move of the same motor killed the reads** (S4-M8, one occurrence, 2 trials
    per cell). With 8, 4 and 2 ms between an absolute move of M3 and the next frame, every frame kind passed (version read, angle reads of M4 and M3,
    stops, a start, absolute moves of M4 and of M3; 48 trials); at 1 ms the version read and every frame for M4 passed (10 trials), then the second
    absolute move of M3 killed. A stop or read of M3 1 ms after the absolute move, and the 0 ms block, were not reached. This fits the vendor's
    warning at its 4 ms wait after `0x5D` ("otherwise there is a BUG"). A relative move then a stop of the same motor with no pause did not kill
    (S3-20).

#### C15–C20: Home command (0x1D), angle count, stop & vendor drivers

15. **C15. The zero command `0x1D` drives the shaft until the count is 0, and needs no pause before a read** (S4-M9). After the command the count
    jumped to about the signed distance from home (1149 and 1354 tenths after about 10 ms; the jump is short — ~9 degrees already at 120 degrees — and capped, C17, C28); the shaft
    rests about 40 ms (S4-M19), then turned at up to about 640 degrees per second (faster than the 30 percent limit) and rested at count 0 after about
    0.5 s; the count stayed 0. A second frame 8, 4, 2, 1 or 0 ms after the command (angle read of M4, a move of M4, a stop of M3, an angle read of M3;
    40 trials) left the reads alive, and the reads and the move of M4 acted (the stop of M3 did not halt the drive home, see below); an angle read of
    M3 right after the command returned the moving count (-389 to +61 tenths). **Home is a fixed pose of each motor, reached the short way** (S4-M11,
    three Nezha lives, two motors): the zero command right after a power cycle (count 0) moved the shaft in 6 of 6 motor-lives, so home is not the
    power-on pose; the motor's pose left before a power cycle predicted the next jump in 4 of 4 cases within 0.8 to 9 degrees; jumps were -132 to +155
    degrees and the shaft always took the short way (a count of -100 degrees went back up 100, not down 260). Confirmed by eye (S4-M12): a pointer on
    the shaft returned to the same mark after every power cycle (offsets of 135 and 60 degrees), also with the motors unplugged and the BPI-Bit-S2
    pulled out during the power cycle; two motors swapped between ports kept their home, so **the home is stored in the motor**, not in the
    controller. It is the same pose on every motor, marked by a thin line on the white body and one on the red disk (Alex, 2026-12-22: the "different
    homes" of the run-4 notes were the poses the motors had been left in). The count after power-on is measured from the arbitrary power-on pose; it starts at 0 after every Nezha power cycle (every life
    of S4). **The zero command drops the counted turns**: from -10372 tenths (S4-M9) and from plus and minus 18722 tenths (S4-M13, two lives: the
    count jumped to 668 to 713 tenths either way, the 72 degrees beyond the last whole turn, and ran down to 0) it ended at 0 after less than a turn
    of motion, 5 of 5. **A stop does not halt the drive home**: a stop of the same motor 0 to 8 ms after the command (S4-M9, 10 trials) and 100 ms
    after it (S4-M13, from 150 degrees, 2 of 2: 25 degrees from home 100 ms after the stop, then 0) left the shaft going home. A move of the same
    motor sent during the drive home is lost (C18). Near half a turn from home the drive can go the long way, clockwise (C17). Moves sent up to 200 ms
    after the count reaches 0 are lost as well (C18). The library's `go_home()` sends the command and waits until the count is 0.
16. **C16. An absolute move `0x5D` goes to the nearest pose with that angle and never unwinds the count** (S4-M10, one trial per row, speed limit 60
    percent). From counts of 2 turns, of 5 turns and 9 to 10 degrees and of minus 5 turns and 10 degrees, a move to 0 with path byte 1 (MakeCode:
    shortest) turned at most 10 degrees, to the nearest multiple of 3600 tenths. Path byte 2 (MakeCode: clockwise) went on to the next 0 with the
    count rising (+351 degrees); path byte 3 (counterclockwise) turned with the count falling. **Path byte 3 forces the falling direction** also where
    that is the long way (S4-M13, speed limit 60 percent): from 897 tenths to the angle 180 it ended at -1802 (270 degrees down, not 90 up), from 300
    to the angle 90 at -2700 (300 degrees down), 4 of 4 over two lives. So the board agrees with MakeCode's path bytes 1, 2 and 3.
17. **C17. The angle count accumulates and is normalized only by the zero command** (S4). The count is a signed 32-bit number of tenths of a degree
    that never wraps into one turn: M3 parked at 189018 tenths (52.5 turns) read back as such (S4-M1). It grows when the shaft turns CLOCKWISE (path
    byte 2, S4-M10) and falls COUNTERCLOCKWISE. It is 0 at the start of every Nezha life, whatever the pose (every life of S4), so until the first
    zero command it counts from the power-on pose, not from the motor's home; a restart of only the MCU board keeps the count. The zero command makes
    the count jump to about the shaft's signed distance from home, dropping the whole turns; the shaft rests for about 40 ms, then drives home while
    the count runs to 0 (C15). **The count is the true shaft angle; the jump is short** (S4-M11, M12, M18, M19; dial check V1 in C28): on a printed
    dial, relative moves of +170, +120 and -170 degrees by the count landed within about 1 to 3 degrees of the expected mark in 7 of 7 moves (C28),
    whereas the jump falls short by up to ~7 to 9 degrees already by 120 to 150 degrees from home (8.6 degrees at +120 in C28; 11 degrees once at 135
    in M12, while the pointer still returned onto the home mark by eye) and is **capped**: never beyond about +157 or -162 degrees (+157.0 to +157.3
    and -162.4 on both motors; -160.9 once), so from 170 degrees it is 8 to 13 degrees short (C28: 12.4 and 13.1 at +170, 8.4 at -170) and from 176 to
    184 degrees 14 to 22 short. On the minus side near half a turn the first 17 to 40 ms often read about -102 degrees before the cap (12 of 18 such
    trials in S4-M19, 13 of 18 in S4-M17). Once the shaft drives, the count is right, and the shaft ends where a second zero command finds it at home
    (S4-M19, 24 of 24; by eye within about 4 degrees of the home marks, with the count reading 0.0 there, C28). **The split between the two sides is a few degrees below +180**: M3 took the minus side from +175.9 degrees up, M4 the plus
    side up to +177.7 and the minus side from +176.7 (S4-M17, M19), so it differs per motor and is not sharp; from there to +180 the shaft drives home
    clockwise, the long way (up to about 184 degrees). No known read tells the distance to home before the zero command (the known reads are angle
    `0x46`, speed `0x47` and version `0x88`). The library wraps with Python's `%` instead, into 0 to 3599 tenths (0 to 359.9 degrees), also for a
    negative count. **So the count has only two possible origins**, per motor: the power-on pose until the first zero command, then the motor's home
    until the next Nezha power cycle. No other known command sets the count (moves, starts, stops and the speed limit change it only by the angle
    turned, S4-M10). A program that keeps its own frame across a zero command needs the shaft's distance from home at the command. If the count
    already counts from home (an earlier zero command in this Nezha life), that is the count C before the command, wrapped to the side the jump takes
    (the sign of the first read): exact. If the count still counts from the power-on pose, only the jump J tells it, with the error above: up to ~9
    degrees already at 120 degrees from home, up to about 22 degrees beyond 155 degrees, and near half a turn the -102 phase must be skipped (take the
    read of largest size before the count starts moving). Not tested: whether plugging a motor into a running Nezha starts its count at 0 as well.
18. **C18. A stop halts a running start, an absolute move and a relative move, but not the drive home of the zero command; a move sent during the
    drive home is lost** (S4). A stop of a motor running after `0x60` (S4-M2: stop M3 and stop M4, 0 to 3 ms after a read request, 15 trials each)
    halted it. A stop of M3 2 to 8 ms after an absolute move cut that move short (S4-M8, 6 trials). A stop 300 ms into a relative move `0x70` halted
    it in degrees, turns and seconds, both directions, at 30 and 100 percent, on both motors (S4-M16, 24 of 24); the shaft coasts on after the stop, 7
    to 11 degrees at 30 percent and 23 to 41 degrees at 100 percent, more on M3 than on M4. A stop 0 to 8 ms (S4-M9, 10 trials) or 100 ms (S4-M13, 2
    of 2) after the zero command did not halt the drive home: the shaft arrived. A relative move and an absolute move sent 100 ms into the drive home
    were lost, not queued (S4-M15, two lives, 4 of 4 each): the shaft went home and stayed. A second zero command then had no visible effect (2 of 2).
    A start sent then made the shaft pass home in the drive's direction and stop 3.6 to 15.6 degrees beyond it, not turning (3 of 3); a stop
    afterwards let the drive finish at count 0 (2 of 2), and a relative move after that acted. The reads stayed alive (run 8); the dead reads reported
    after this case in run 7 were most likely a move lost in the drive that the stop had let finish (bench log, M15). **Moves sent shortly after the
    drive are lost too** (S4-M20, from 150 degrees): the count came within 3 degrees of 0 after 267 to 290 ms; a relative move 0 to 200 ms later was
    lost (16 of 16), 400 or 800 ms later it acted (8 of 8). So the motor ignores moves until between about 0.5 and 0.7 s after the command; the
    vendor's 1 s wait covers that. A move of the other motor during the drive home acts (S4-M9).
19. **C19. The vendor's MakeCode blocks expose both origins of the count, without saying so** (source reading of `pxt-nezha2` `main.ts`, commit
    `1f37a92026cc`, 2026-08-05; `evidence-supported` as a reading, the wiki's block help not checked). "absolute angular value" is the raw count
    wrapped into 0 to 359.9 degrees, and "rotate ... at angle" sends the absolute move `0x5D` with the target in the raw frame; both count from the
    power-on pose until the first "set servo ... to zero", and from the motor's home afterwards, with no block that tells which frame is in use. "set
    servo ... to zero" is the zero command `0x1D` followed by a 1 s wait, which C18 explains (a move sent during the drive home, about 0.5 s, is
    lost); it also sets the "relative angular value" offset to 0. The relative value is the raw count minus an offset kept in the micro:bit (not
    wrapped, in degrees); "set servo ... relative angular to zero" sets that offset to the current count, which is the same idea as the library's
    `set_zero()`. So a student's relative zero is lost at every "set servo ... to zero" (and at every restart of the micro:bit program), and no block
    moves the shaft to the relative zero: the absolute move ignores the offset. The block name "set servo to zero" and the MicroPython driver's
    description of the same command ("reset the position to the initial state", `Nezha_V2.py` `servoPostionReset`) suggest a return to the start pose,
    which explains the belief that home is the power-on pose (refuted on the board, C15).
20. **C20. The board findings explain every wait in the vendor's MakeCode extension; the vendor's MicroPython driver has four defects** (source
    reading of `pxt-nezha2` `main.ts`, commit `1f37a92026cc`, and of `Nezha_V2.py`, against C1 to C19; `evidence-supported` as a reading).
    MakeCode: the 1 s after "set servo ... to zero" covers the drive home and the time after it in which moves are lost (C18), but it lets other
    event handlers run, and their moves for that motor are then lost (the library's `go_home` holds them instead). The 4 ms before a read is the
    pause after a command (C1, C4); because a MakeCode read blocks every other task, a command can never land inside a pending read, so the longer
    pause of C13 is never needed there. The 4 ms after the request covers the reply's 2 to 3 ms (C11), the 4 ms after an absolute move guards
    against C14, and no wait follows the zero command, as C15 allows. The move-time estimate assumes 9 degrees per second per percent, which S4-M16
    fits (259 to 271 degrees per second at 30 percent and 862 to 944 at 100 percent over the first 300 ms, start-up included), plus 500 ms of margin.
    The fixed 0.5 s after an absolute move is a shortcut: a long absolute move at low speed still turns when the block returns, and the next command
    cuts it short (S4-M8). Re-sending the speed limit before every move keeps one setting for all motors right (harmless: S3-9, S3-10); the
    two-motor blocks send frames for different motors back to back (harmless, C2). The loop that lifts a negative count into one turn costs one pass
    per turn below 0. `Nezha_V2.py`: no wait before a read (it can trigger C1), none after an absolute move (C14), path bytes labelled differently
    from the board (C16), and the angle assembled as an unsigned number, so a negative count c reads as `(c + 2**32) % 3600` tenths, 169.6 degrees
    off (negative counts follow every net counterclockwise turn, C17). Not checked on the board and not needed by the library: opcode `0x5E`, a speed
    read with the driver's 3 ms wait, a version read with no wait, the power-on speed limit.

#### C21–C24: Speed limit (0x77), turn arrival & 3.9 ms cool-down

21. **C21. The speed limit `0x77` is one setting of the controller: the library's `turn` lets another task's limit overtake its own, so concurrent
    turns share the last speed** (S5-E3, E4, E5, E7, E9; one Nezha, V 1.0.2; `evidence-supported` for `turn`, `unverified` for `go_to`). Two `turn`s
    started together at 30 and 80 percent both ran at the speed of the limit frame sent last, in both orders, twice (E3). The cause is in the library:
    `turn` sends the limit, then awaits its first read (at least the 4 ms pause), then sends the move; the other task's limit frame goes out in that
    gap, so the first move starts under the second limit. The 1345 ms of a 360 degree turn at 100 percent in E9 (345 ms alone) is the same overtaking.
    A limit frame does not change a move already running (E4: the second `turn` started two seconds after the first; E5, with the limit addressed to
    port 4). A limit frame addressed to a motor number is accepted (E5); whether it then applies to that motor only is not tested, because E5 sent it
    after the other motor's move had started. Two gathered `go_to`s of about 170 degrees at 30 and 80 percent ended in 258 and 276 ms (E7):
    absolute moves ignore the limit altogether (C23). `start` carries its own speed and is independent (E2). Speeds: a `turn` gives about 9.3
    degrees per second per percent (30 percent 275, 80 percent 760, 90 percent 859), `start` about 11.3 (226 at 20 percent, about 1050 at 100 percent;
    the read-back `0x47` agrees); the vendor's move-time estimate uses 9 (C20). A `start` frame for port 0 moved only M4 and a `stop` frame for port 0
    halted only M4 (E6, one trial each): port 0 does not mean "all motors" for these two (the library does not use it for them).
22. **C22. A `turn` can end before the shaft has moved** (S5-E8, E9; cause `evidence-supported` by S6-P4, C23). Turns of 270 and 360 degrees ended after 35 to 51
    ms (M3 270 degrees at 90 percent after a 720 degree counterclockwise turn, twice; M4 360 degrees at 90 percent after a 720 degree
    counterclockwise turn), where 300 ms is the least the shaft needs; E8's `turn(1, TURNS)` after a `go_to` travelled only 116 and 174 degrees. The
    next move then cut the running move short, which explains E9's totals (-966 instead of -360, +1033 instead of +1350). Probable cause, from the
    code: `_wait_delta` adds each poll's step modulo one turn, so one reading even 0.1 degree behind the start, in the direction opposite to the
    commanded one (the shaft still settling from the move before, or noise at rest: E0 ended 1 degree from where it began), adds 359.9 degrees and the
    wait ends at once. S6-P4 saw such readings at the start of 7 of 18 turns (3 to 11 tenths behind, C23).
23. **C23. The speed limit and the signals around a turn** (series S6: `code_stage4f.py` probes P1 to P4, Nezha V 1.0.2, one run, 2026-12-20;
    experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`; `evidence-supported`). (1) **An absolute move `0x5D` ignores the speed limit**
    and runs at about 1030 degrees per second at limits 20, 50 and 100 percent (12 moves, both motors); a relative move follows it (191, 530 to 535,
    1030 to 1063 degrees per second). (2) **A relative move takes the limit when its frame arrives**: a limit sent 0 to 200 ms after the move frame
    never changed the running move (32 of 32). (3) **A limit frame addressed to port 3 or 4 is not private**: it sets the one limit of the controller,
    the last frame wins (10 of 10 trials of 5 variants). (4) Around a turn: at rest the count does not change; a turn ends 0.6 degrees or less from
    its target (12 turns at rest, -3 to +6 tenths); the first reads of a turn lay 3 to 11 tenths behind the start in 7 of 18 turns (settling from the
    turn before, noise of about 3 tenths at low speed); the speed reply `0x47` lags the count by about 200 to 300 ms at the end (filtered); at 2 percent
    a third of neighbour counts 14 ms apart are equal. (5) **No other frame changes the setting** (`code_stage4g.py` P6, deployment 7 of the
    experiment log, runs A and B, 2026-12-21): after a limit of 30 percent, a `start` at 80 percent and its stop, a stop alone, `go_home` (`0x1D`),
    an absolute move `0x5D`, and angle, speed and version reads were each followed by a relative move at 29 percent, on both motors (24 of 24). A
    restart of the program with the Nezha on keeps the setting (run B: 36 percent after 37 was left). (6) An empty port (M1, M2) reads 0 for angle
    and speed before and 0.5 s after a stop and a relative move of 90 degrees, with no error (P7; agrees with C12). (7) **After a power cycle the
    setting is 100 percent** (run C: 99 and 101 percent after 37 had been left; the angle counts also start at 0).
24. **C24. A read cool-down of 1.5 ms after a plain command is too short; 3.9 ms holds** (experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`,
    deployments 5, 8 and 9, Nezha V 1.0.2, 2026-12-21; `evidence-supported`, one run each way). With a cool-down of 3 ticks (more than 1.5 ms) after
    a command sent while no read request was open, `code_stage4c.py` (E0 to E10, E7, E10) drove the controller into the zero-read state within one
    pass in 2 of 2 runs, both times right after a stop of a turning shaft followed by reads (a `go_to` right after a timed `turn`; `wait_for_halt`
    after a stop at 100 percent). With 6 ticks (more than 3.9 ms) after every command the same library passed that order twice, 26 of 26
    experiments, reads alive. Not measured: the pause a plain command for a turning motor needs (C4's 0.5 ms comes from commands sent at rest; the
    nearest measured case, a command inside a pending read, needs more than 2.6 ms, C13). The stress script passed once with the short cool-down
    (314 stops among polls). In the zero-read state the controller still acts on commands: both shafts turned on relative moves, starts and stops
    while every reply was 0 (Alex watched).

#### C25–C31: Low-speed 8 % floor, dial check, firmware V 1.0.3, moves of 1 to 3 degrees & printing speed values

25. **C25. The count at low speed and after a stop from it** (`code_stage4c.py` E11, experiment log deployment 13, Nezha V 1.0.2, 2026-12-21; 40
    traces of 1 s read back to back, about every 8 ms; `evidence-supported`; analysis `scripts/analysis/e11_traces.py`). (1) Low speeds run faster
    than proportional: 1 and 2 percent gave 23 to 34 degrees per second, 4 percent 44 to 57, 7 percent 82 to 88, 11 percent 118 to 130; at 1
    percent M3 did not turn at all with `start` (2 of 2) while M4 did; a relative move at target speed 1 percent turned both at about 10.5
    degrees per second (`turn(30, speed=1)` in 2.86 s, run 14). (2) The count moves in steps of about 2 to 3 and 5 to 6 tenths, with noise of 2 to 3
    tenths: at 1 and 2 percent it stayed within 2 tenths of one read for up to 24 ms while the shaft was driven (within 3 tenths, 32 ms); at 4
    percent and more for at most 17 ms. Per speed, the longest stretch within 2 tenths was 16 to 24 ms at 1 and 2 percent, 9 to 16 ms at 4
    percent, 8 to 9 ms at 7 percent and 0 ms at 11 percent (2 motors, 2 passes; the 17 ms is the 4 percent value within 3 or 4 tenths; 8 percent
    was not traced; `scripts/analysis/e11_traces.py`). (3) After a stop at 11 percent or less the shaft coasts 1.1 degrees or less; the last step of the count
    came at most 61 ms into the trace (which begins about 13 ms after the stop frame), once 31 ms after the previous change. (4) No change 1 s
    after the trace in 40 of 40. Consequence for the library: with the lowest speed of 8 percent (C27, D-ZR34 of
    `Notes/motor-zero-read-fix-plan.md`) the stillness rule keeps 20 ms (D-ZR35).
26. **C26. `start` and a relative move at 1 to 10 percent, by hand** (`code_stage4h.py`, experiment log deployment 16, Alex at the bench, Nezha
    V 1.0.2, 2026-12-21; `evidence-supported`; a shaft counts as not turned when its count moved less than 1 degree). (1) `start` (`0x60`): M4
    did not turn in 14 of 21 runs at 1 percent, 8 of 13 at 2, 7 of 13 at 3, 2 of 11 at 4, 1 of 3 at 5 and 0 of 4 at 6; M3 failed only at 1
    percent (5 of 21). Speeds when it turned: 1 percent 20 to 35 degrees per second, 2 percent 21 to 47, 3 percent 33 to 57, 4 percent 39 to
    68, 5 percent 54 to 77, 6 percent 66 to 87, 10 percent 109 to 124 (faster than proportional at the low end, and M4 slower than M3). (2) A
    relative move after target speed `0x77`: both shafts turned in every run (19 runs per motor over 1, 2, 3, 4 and 10 percent), at 9 to 10, 15 to
    18, 26 to 27, 32 to 36 and 78 to 86 degrees per second; by eye the shaft moves in small jumps with short pauses at 1 and 2 percent (Alex).
    (3) The count of not turned runs misses late starts: a run counts as turned once its count moved 1 degree before D. Some `start` runs
    started late: at 2 percent M3 turned 794 degrees in 24.3 s (33 degrees per second against 47 in its fastest run: about 7 s late), at 1
    percent M3 106 degrees in 28.2 s (about 25 s late). Alex saw M3 not turn at 2 percent, possibly in runs after the capture ended
    (about 12:31; not recorded), and M3 not turning much more rarely than M4. A late
    start shorter than about 1 s cannot be told from a slower run with these data (one travel and one time per run).
27. **C27. The start delay of `start` at 5 to 8 percent** (`code_stage4c.py` E13, experiment log deployment 17, Nezha V 1.0.2, 2026-12-21;
    `evidence-supported`; after Alex swapped the motors between M3 and M4, so the motor that was on M4 in C25 and C26 is on M3 here). 50
    rounds per speed, both motors started at once, the direction alternating; not started = the count did not move 1 degree within 2 s.
    Not started, M3 / M4: 5 percent 28 / 8 of 50, 6 percent 3 / 0, 7 percent 0 / 0, 8 percent 0 / 0. Direction: at 5 percent M3 failed in
    25 of 25 counterclockwise starts and 3 of 25 clockwise, M4 in 7 of 25 and 1 of 25; at 6 percent all 3 failures were counterclockwise.
    The weak motor of C26 (then on M4) is the weak one here on M3: the cause follows the motor, not the port (one swap). Started shafts
    moved 1 degree after 36 to 114 ms (median 52 to 69 ms), one at 5 percent after 1.8 s.
28. **C28. The hands-on checks: a switched-off Nezha, the count against a dial, back to the mark, a braked turn** (`code_stage4i.py`,
    experiment log deployments 19 to 21, Nezha V 1.0.2, motor M3, 2026-12-21 and 22; Alex's eyes and hands; `evidence-supported`).
    (1) **Nezha switched off at the start** (2 of 2): creating the first motor raised `RuntimeError: No pull up found on SDA or SCL; check your
    wiring` from `busio.I2C`, before any frame: the Nezha powers the pull-up resistors of the bus. With the Nezha switched on, the same program
    created both motors on the next try. (2) **The count is the true shaft angle; the jump is short** (V1; a pointer on M3 and a printed dial,
    0 set at the home pose): relative moves of +170, +120 and -170 degrees by the count landed on the dial within about 1 to 3 degrees of the
    expected mark, in each of 7 moves; meanwhile the jump after the zero command was short of the count by 12.4 and 13.1 degrees from +170
    (jumps +157.3 and +157.1, the cap), 8.6 degrees from +120 (+111.4) and 8.4 degrees from -170 (-161.3). So the jump, not the count, is off,
    and by about 9 degrees already at 120 degrees from home. (3) **The home pose** is marked on the motor, the same on every motor: a thin line
    on the white body and one on the red disk line up there. `go_home` stopped by eye within about 4 degrees of that pose: 0 to 3 degrees past it in one series (counts
    0.0 after every drive), 3 to 4 degrees past it arriving counterclockwise and about 1 degree arriving clockwise in an earlier series (not
    logged); the count read 0.0 after each drive home, and later moves kept the offset, so `angle()` counts from where the shaft stopped, not from
    the marks. The vendor gives a positioning accuracy of 3 degrees. (4) **A second task reading the count every 100 ms during `go_home`**
    did not change the jump (+157.1 against +157.3 without it, from about +170; one run). (5) **Back to the mark** (V2): 14 turns of one turn at
    30 percent and two turns at 100 percent, both directions, all ended within 0.5 degrees of the target by the count, and by eye the pointer came
    back onto its mark within a few degrees every time, with no error that built up over repeats. (6) **A braked turn** (V3, gentle only: Alex
    judged a firm hold a risk to the gears): a fingertip brake during `turn(1080, speed=20)` slowed the shaft from about 180 to about 15 to 25
    degrees per second for about 0.3 s; after release the shaft went on at its normal speed (no catch-up: 6.4 s instead of about 6.0), and
    the turn ended 0.5 degrees from its target. Braking even this much took a firm press (vendor: stall torque at least 29 N·cm, protection
    against heat, blocking and voltage claimed without details).
29. **C29. The library on the other Nezha, firmware V 1.0.3** (experiment log deployments 22 to 24, 2026-12-22, freshly switched on, the same
    two motors in the same ports as C27; `evidence-supported`, one Nezha life). (1) `code_stage4c.py` E0 to E10, E7 and E10 again, E12: every
    experiment PASS (E6 INFO as expected: a start for port 0 moved 1 of 2 motors, a stop for port 0 halted 1 of 2); E1 k = 11.29 degrees per
    second per percent (V 1.0.2: 10.82 and 10.92); the settle after a stop 109 to 187 ms (V 1.0.2: 99 to 185); no dead reads. (2) The stress
    script: `RESULT STRESS PASS` in 29 s, 297 stops, 287 retries, **0 stray zeros**, 0 read errors (V 1.0.2, run 11: 0 stray zeros too).
    (3) **E13, the start delay: 0 of 400 starts failed, also at 5 percent** (V 1.0.2, C27: 36 of 100 at 5 percent, 3 of 100 at 6), with the
    same motors, so the weak low-speed start of C26 and C27 needs both the weaker motor and the V 1.0.2 controller; the delay was shorter too
    (median 37 to 44 ms against 52 to 69 ms on V 1.0.2; slowest 62 ms). (4) **Below 5 percent V 1.0.3 fails too** (E13 at 1 to 4 percent,
    deployment 25): not started within 2 s, M3 / M4: 1 percent 1 / 17 of 50, 2 percent 0 / 5, 3 percent 0 / 3, 4 percent 0 / 0; on M4 at 1
    percent 15 of the 17 failures were counterclockwise starts, at 2 and 3 percent all 8. So V 1.0.3 lowers the failing range by about 3 percent (V 1.0.2: up to 6
    percent; V 1.0.3: up to 3), it does not remove it. Here the motor on M4 is the weaker one. Which motor sat in which port is not known for
    runs 24 and 25: Alex unplugged and replugged the motors for charging and for the change of Nezha and may have swapped them. So this fits
    one weaker motor (Alex has seen one motor weaker before; with the deliberate swap of C27 the weakness followed the motor), but it does not
    show it. The lowest speed of 8 percent keeps a margin on both. For later runs: label the motors, and log which one is in which port.
30. **C30. Moves of 1 to 3 degrees, and the speed reply has no sign** (`code_stage4j.py`, experiment log deployments 26 to 28, 2026-12-28, motors C on
    M3 and D on M4; `evidence-supported`; analysis `scripts/analysis/small_moves_4j.py`; raw logs `Notes/hardware/logs/2026-12-28_*_code_stage4j_run2[678]*.txt`).
    `turn` of 1, 2 and 3 degrees at 8, 10, 50 and 100 percent, both directions, 3 repetitions: 72 moves per motor, 144 per run. After `turn` returned,
    the count was read back to back for 250 ms, with times counted from the move frame (`0x70`). Run 26 on the Nezha V 1.0.3 (on for an unknown time,
    not power-cycled before), run 28 on the Nezha V 1.0.2 (power-cycled before); run 27 (V 1.0.2) was captured only in part (the first 84 moves) and
    ended with the script's PASS verdict. (1) **2 and 3 degrees: 0 of 192 moves failed** (runs 26 and 28; none in the 56 more of run 27's log): the
    count ended 14 to 28 tenths from the start for 2 degrees and 25 to 39 tenths for 3 degrees, and the shaft had covered half of the amount 25 to 54
    ms after the move frame (runs 27 and 28), at every speed down to 8 percent, in both directions, on both motors. The count stood still 19 to 159 ms
    after the frame; a second read 400 ms later differed by 0.3 degree once. (2) **1 degree: 9 of 96 moves did not turn the shaft** (the count stayed
    within the noise of 3 tenths from the start): V 1.0.3 8 of 48 (M3 2, M4 6; counterclockwise 6, clockwise 2; at 8, 10, 50, 100 percent 1, 5, 2, 0),
    V 1.0.2 1 of 48 (M4, counterclockwise, 100 percent), and 2 of 28 in run 27's partial log. The moves that turned ended 0.5 to 1.9 degrees from the
    start. The difference between the two runs is not separated into firmware and power state (run 26 was not power-cycled). (3) **The speed reply
    `0x47` carries the magnitude only:** 10 sets of 5 reads while the shaft turned 3 turns at 50 percent, in each direction, on both motors, on both
    firmware versions, read 467 to 471 degrees per second counterclockwise and clockwise alike, while the count fell or rose by 20.2 to 21.7 degrees
    over the reads. Two's-complement values (about 65 000) never appeared. So the direction comes from two count reads, not from the speed reply.
    Consequence for the library (Alex, 2026-12-28): a move of 2 or 3 degrees is awaited until half of it is covered; a move of 1 degree is sent and
    not awaited; `speed()` and `angular_velocity()` stay unsigned (a separate signed velocity method is an option, built from two count reads).

31. **C31. Printing a speed value in hundredths: `n * 0.01` shows extra digits on the board, `n / 100` does not** (serial REPL, no deployment, 2026-12-29,
    BPI-Bit-S2 with CircuitPython 10.3.0, `_mpy=774`; `[board]` `evidence-supported`, one board and one run; raw log `Notes/hardware/logs/2026-12-29_repl_float-print_BPI-Bit-S2.txt`).
    `speed()` returns the speed reply `0x47` in whole hundredths `n = raw * 10 // 36` of a rotation per second (`laps_per_sec`). `str(value)` was compared with the decimal text
    built from the integers (`n // 100`, `n % 100`, trailing zeros dropped, `.0` for whole numbers) for every `n` from 0 to 18204 (the largest 2-byte reply, 65535, gives
    `n = 18204`). (1) **`n * 0.01`: 1553 of 18205 values printed with extra digits**, 26 of the 306 values up to 3.05 rotations per second (first ones `n = 9, 18, 36, 49, 72, 73,
    97, 98, 99`; `n = 99` (`raw` 357) printed `0.9899998`; `n = 10` (`raw` 36) and `n = 27` (`raw` 100) printed `0.1` and `0.27`). (2) **`n / 100`: 0 of 18205** (`0.1`, `0.27`,
    `0.99`). A host emulation of IEEE 32-bit multiplication with 7-digit output had predicted only 2 affected values (`n = 10` and `99`), so the board's `str()` of a float shows
    more digits than that emulation assumed. Consequence for the library (Alex, 2026-12-29): `laps_per_sec` returns `(raw * 10 // 36) / 100`. MakeCode prints such values as plain hundredths (`Notes/MakeCode/number-to-text.md`).

#### C32: Run-out after a fast short move

32. **C32. A fast short move counts as arrived while the shaft still runs on; a move started then can miss its true start and end short** (`code_stage4c.py` E15, Nezha V 1.0.3 runs 42 to 44 and V 1.0.2 run 47, 2026-12-30, motors C on M3 and D on M4;
    `evidence-supported`, one rig; raw logs `Notes/hardware/logs/2026-12-30_03-02_code_stage4c_run42_E15_V103_mpy.txt` and `2026-12-30_*_code_stage4c_run4[347]_*.txt`; record `Notes/motor-turn-after-arrival-hang.md`).
    E15 runs `turn(45, speed=100)` and at once `turn(720, speed=30)` in the same direction, 10 transitions per motor and direction, 40 per run. (1) **Without the fix
    (run 42, V 1.0.3): 7 of 40 long turns never ended.** Each stood still 3.1 to 5.0 degrees short of its target, none overshot; the count read as the long turn's start
    lay -4.5 to +9.1 degrees from the count at the short turn's arrival. (2) **Cause:** the library counts a move as arrived within 3 degrees of its target, which a fast short move
    reaches while the shaft still runs on. The controller ends a relative move (`0x70`) at the shaft's true position when the frame arrives plus the amount, so a start read taken
    while the shaft moves differs from that position; when the difference is more than 3 degrees against the direction of the move, the shaft stops outside the arrival window and
    the wait, which had no time limit, polled for ever. (3) **The run-out lasts 59 to 175 ms** (the wait for stillness before the long turn's start read, 20 ms with at most 0.2 degree:
    V 1.0.3 runs 43 and 44 median 139, V 1.0.2 run 47 63 to 174 ms, median 119); the 20 to 50 ms of C23 do not hold for this move, and the run-out is not specific to V 1.0.3. The
    longest pause of the shaft inside any move was 0 ms, so a stillness window cannot fire early. (4) **After the library fix** (below): 40 of 40 long turns ended by arrival on V 1.0.3
    (runs 43, 44) and on V 1.0.2 (run 47), end count -0.8 to +1.1 degrees from the target, no hang; stress (runs 45, 48) and small moves (runs 46, 49) pass on both versions. The hang
    itself was not measured on V 1.0.2 without the fix. (5) **The stall exit ran once on the board** (run 52, `code_stage4i.py` step 5, V 1.0.2, motor D on M3, 20 percent; Alex's grip let the shaft slip 35 degrees and then held it):
    the count stood at 35.3 degrees for 444 ms in steady reads, the library raised the stall error at 862 ms, about 0.53 s after the shaft stood still, and stopped the motor; the count fell 3.4 degrees right after the stop frame.
    Alex reported the shaft turning about 30 degrees after he let go; no read covers that (the trace ended 0.3 s after the error). One event, by accident: Alex declined further holding tests (risk to the motor).
    Consequence for the library (Alex, 2026-12-30): a move that starts within 300 ms of an arrival first waits until the shaft stands still, without a stop frame (if it does not rest
    within 1 s it is stopped and settled as before); and `_wait_turned` ends a wait for a shaft that has started and then stands still: within 10 degrees of the target after 40 ms the
    turn completes, farther away after 500 ms the motor is stopped and `MotorError` is raised (so a shaft held or blocked far from its target no longer waits for ever).

### Rig and procedure (reproduction)

**Hardware.** BPI-Bit-S2 in the Nezha2 expansion board; a smart motor on M3 and one on M4 (no load, nothing on the shafts); the Nezha powered by its
own supply (blue power LEDs) and the BPI-Bit-S2 by USB. I2C bus: `busio.I2C(board.IO19, board.IO20, frequency=100000)`, controller `0x10`. The
controller version is read with `FF F9 00 00 88 00 00 00` (3 bytes).

**Files** (`scripts/nezha_zero_read_probe/`): `pacing_probe.py` (board script, deploy as `/code.py`), `pause_tools_bench.py` (board script, costs of
timing tools, no bus traffic), `probe_ctl.py` (host: sends one command over USB serial and prints the answer), `probe_host_dry_run.py` (host: runs `pacing_probe.py` against a fake controller to check the script logic), `MAKECODE.md` (recipe to trigger the bug from a micro:bit, not yet run), `README.md`.

**Procedure for every series.**
1. Power the Nezha and connect the motors first, then give the BPI-Bit-S2 USB power. Copy `pacing_probe.py` to the board as `code.py` (`cp` and
   `sync`; the board restarts by itself).
2. `python scripts/nezha_zero_read_probe/probe_ctl.py "ping"` answers `pong`. `reset` scans the bus (`['0x10']`) and runs the canary; it must print
   `ok`.
3. Before pair tests turn both motors so the angle is nonzero and the shafts rest at a new position: `rot 3 1187 1` and `rot 4 1187 1` (3 full turns
   plus 107 degrees; repeating the rotation does not return to the same position soon). The pair tests abort if a motor reads exactly 0.
4. Run the experiments of the catalogue, one command at a time; every `pat` and `sweep` runs the canary before and after. A `RESULT` that says KILLED
   or FAILED, or an `ERROR` with `No pull up found`, ends the life: switch the Nezha off and on (the BPI-Bit-S2 may stay on USB power), then send
   `reset`. Put the non-killing tests first in a life, the killers last.
5. Healthy output looks like `[canary reset] ok: V 1.0.3, M3out 179ms 200t, M3back 179ms 198t, M4out 179ms 197t, M4back 179ms 195t`; a dead one
   `[canary after] DEAD: V 1.0.3, M3out 4143ms 0t`. The `t` values are tenths of a degree counted by the probe (about 195 to 204 for 20 degrees).
6. Keep the shafts clear (they turn up to 1187 degrees in `rot`) and spread the wear: no hundreds of identical small forth-and-back moves (the pair
   kinds already vary amount and direction).

**Raw logs** of series S1 to S3 are not stored in the repository; the catalogue below holds the digested outcome of each run and the exact command
that reproduces it. Series S4 keeps its raw logs in `Notes/hardware/logs/`.

### Run catalogue

Series S1 (2026-12-15, first scripts, per-transaction `SETTLE` = wait between request and fetch, `GAP` = pause after every transaction; the same
frames and library order as the test bench's E0):

| # | Nezha state | SETTLE | GAP | Result |
|---|---|---|---|---|
| S1-1 | power-cycled | 20 ms | 20 ms | all four moves ok: M3 out 276 ms (200 tenths), back 275 (198), M4 out 276 (200), back 277 (200); `V 1.0.3` |
| S1-2 | same Nezha, healthy | 4 ms | 0 | **failed**: the first read after the first move returned 0 (a false "arrived" after 6 ms); M3 back false-arrived; M4 never arrived; motors moved; version readable |
| S1-3 | left by S1-2 | 20 ms | 20 ms | all dead, angle and speed 0 on both ports |
| S1-4a | S1-3 state; two runs (soft reload; then a reported power cycle of only the BPI-Bit-S2, not confirmed by the log) | 4 ms | 20 ms | both all dead |
| S1-4b | Nezha off and on, BPI-Bit-S2 kept running | 4 ms | 20 ms | all four ok (181, 179, 179, 179 ms) |
| S1-5 | the S1-4b Nezha | 4 ms | 20, 10, 5, 2, 1 ms, then 0 ms; 3 rounds each | 20 to 1 ms ok; 0 ms failed in round 1 at M4 out |

Library bench `code_stage4c.py` E0 on a power-cycled Nezha (library timing: 4 ms settle, no gap): M3 `turn(20)` out 111 ms and back 51 ms, then M4
never arrived and every later step read 0 (E0 to E4 FAIL). The first Nezha (V 1.0.2) showed the same first-ok-then-dead pattern on 2026-12-11.

Series S2 (2026-12-15 and 2026-12-16, `pacing_probe.py` `sweep` and the early kinds; reads gap `gr`, writes gap `gw`, in microseconds; a life is the
time between Nezha power cycles). All sweeps: 100 kHz, 4 ms settle.

| # | Life | Command | Result |
|---|---|---|---|
| S2-1 | L1 | `pat WW 0 0 300 0` | survived (1093 us per frame); canary ok |
| S2-2 | L1 | `pat GS 0 0 200 0` | pattern ran, then `OSError 5`, then `No pull up found on SDA or SCL` (C9); the Nezha needed a power cycle |
| S2-3 | L2 | `pat RR 0 0 200 0` | survived; 100 of 100 angle reads nonzero |
| S2-4 | L2 | `pat RR 0 0 300 1` | survived (M3 turning; speed reads of M3 nonzero 75 of 75) |
| S2-5 | L2 | `pat RW 0 0 150 0` and `pat RW 0 0 150 1` | both survived |
| S2-6 | L2 | `sweep 0 20000 3` | survived (3 rounds) |
| S2-7 | L2 | `sweep 20000 0 3` | **failed** round 1 at M3 direction 2 |
| S2-8 | L3 | `sweep 0 500 5`, `sweep 0 250 5` | both survived |
| S2-9 | L3 | `sweep 0 100 5` | **failed** round 1 at M4 direction 1 |
| S2-10 | L4 | `sweep 0 500 20` | survived (80 turns) |
| S2-11 | L4 | `sweep 0 158 10` | **failed** round 2 at M3 direction 1 |
| S2-12 | L5 | `sweep 0 199 10` | **failed** round 5 at M3 direction 1 |
| S2-13 | L6 | `rot 3 1170 1`, `rot 4 1170 1`, then `sweep 0 250 20` | **failed** round 14 at M4 direction 2 (13 clean rounds) |

Series S3 (2026-12-15 and 2026-12-16, pair kinds of `pacing_probe.py`; every `pat` run has the canary before and after, a rest of 0.05 to 0.35 s after
each pair, and `gr` = `gw` = 0 unless the command says otherwise). The pair engine changed between lives in two ways that matter for reading the rows:
the first version used fixed 20 degree moves and ended the run at the first zero reply or none at all (S3-2 to S3-6); later versions re-read a zero
after 20 ms (sticky or transient) and vary the move amount and direction (from S3-12 on).

| # | Life | Command | Result |
|---|---|---|---|
| S3-1 | L7 | `rot 3 1187 1`, `rot 4 1187 1` | arrived (11872 tenths counted each) |
| S3-2 | L7 | `pat PAIR_RO 0 0 40 0` | survived (no in-pair zero check; the canary after is ok) |
| S3-3 | L7 | `pat PAIR_MO 0 0 40 0` | survived (same version) |
| S3-4 | L7 | `pat PAIR_RS 0 0 40 0` | **canary DEAD** after the run (the pair number was not logged); L7 ends |
| S3-5 | L8 | `pat PAIR_RO 0 0 200 0` (first zero ends the run) | stopped at pair 79 on a zero reply; the canary after was ok, so a transient zero |
| S3-6 | L8 | `pat INWIN 0 20000 2 0` | both replies 0 (request, 20 ms, stop M4, 4 ms, fetch); Nezha alive afterwards. Delay and frame are mixed in this run; S3-15 and S3-16 separate them |
| S3-7 | L8 | `pat PAIR_RO 0 0 200 0` (a zero is re-read after 20 ms) | survived; 1 transient zero at pair 108 |
| S3-8 | L8 | `pat PAIR_MO 0 0 200 0` | survived; the check read after each pair never returned 0 |
| S3-9 | L8 | `pat LIM_R 0 0 300 0` | survived; no zero |
| S3-10 | L8 | `pat LIM_M 0 0 100 0` | survived; no zero |
| S3-11 | L8 | `pat PAIR_RS 0 0 100 0` | **died at pair 1**; L8 ends |
| S3-12 | L9 | `rot` both, `pat STOP_R 0 0 80 0` (varied amounts 15 to 60 degrees, mixed directions) | **died at pair 1**; L9 ends |
| S3-13 | L10 | `rot` both, `pat WIN_S 0 0 60 0`, `pat WIN_R 0 0 60 0`, `pat WIN_SS 0 0 60 0` | all survived; the reply is p's value 60 of 60 for `WIN_S` and `WIN_SS`, the other motor's value 60 of 60 for `WIN_R` |
| S3-14 | L10 | `pat WIN_M 0 0 40 0` | survived; its classification used stale reference angles (no information) |
| S3-15 | L10 | `pat WIN_N 0 0 30 0`, `... 0 5000 30 0`, `... 0 10000 30 0`, `... 0 20000 30 0` (after loading `pacing_probe.py` with the delay-only mode and fresh references) | reply is p's value 30 of 30 each (fetch about 4, 9, 14 and 24 ms after the request) |
| S3-16 | L10 | `pat WIN_S 0 20000 30 0`, `pat WIN_S 0 5000 30 0` | reply 0 in 30 of 30 each; Nezha healthy |
| S3-17 | L10 | `pat WIN_M 0 0 30 0` (fresh references) | reply is p's value in 29 of 30, one zero |
| S3-18 | L10 | `pat WIN_S 0 g 30 0` for g = 100, 250, 500, 1000, 2000, 3000 | g up to 500: p's value 30 of 30 each; g from 1000: reply 0, 30 of 30 each |
| S3-19 | L10 | `pat START_R 0 0 25 0` (run last in L10) | **died at pair 1**; L10 ends |
| S3-20 | L11 | `rot` both, `pat PAIR_MS 0 0 12 0`, then `reset` | survived; no zero; `reset` ok |

Series S4 (2026-12-19 and 2026-12-20, the raw-frame bench `code_stage4d.py`, experiments M0 to M20): method, every run with its code version and Nezha
lives, and the results of each experiment are in the experiment log `Notes/hardware/EF05071_bench-log.md`; raw serial logs in `Notes/hardware/logs/`.
Run IDs S4-M<n> in the conclusions refer to its section 3.

Series S6 (2026-12-20, run by the AI under Alex's deployment grant, Nezha V 1.0.2): the probe `code_stage4f.py` (P1 to P4), then `code_stage4c.py`
(run 2, through `code_stage4c_autorun.py`) and `code_stage4e.py` (twice) on the fixed library. Every run, its code version and results are in the
experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`; raw logs in `Notes/hardware/logs/`. Findings: C22, C23.

Series S5 (2026-12-20 17:37, the library bench `code_stage4c.py`, experiments E0 to E9, first run on the refactored library; raw log
`Notes/hardware/logs/2026-12-20_17-37_code_stage4c_run1.txt`). One power-cycled Nezha with firmware V 1.0.2, a different board from the V 1.0.3 Nezha of
series S3 and S4 (owner, 2026-12-20; its first run in this work), motors on M3 and M4, the BPI-Bit-S2 kept running. E3, E8 and E9 ran twice and failed twice. Every angle
and speed read stayed right through all experiments, concurrent turns of both motors included: no zero-read state.

| Experiment | Verdict | What the board showed |
|---|---|---|
| S5-E0 | PASS | rest readings 0 on both motors; a 20 degree turn out and back ended 0 to 1 degree from the start |
| S5-E1 | PASS | `start` at 20, 50 and 100 percent: 226 to 230, 559 to 583 and 1045 to 1065 degrees per second, clockwise up, speed read-back equal; 11.34 degrees per second per percent at 50 percent |
| S5-E2 | PASS | `start` at different speeds on both motors at once: each kept its own (30 and 80 percent: +344.5 and +921.4; 40 percent opposite directions: +464.0 and -470.2) |
| S5-E3 | FAIL (twice, the same) | two `turn`s started together with `gather`, 30 and 80 percent, both ran at the speed of the last limit frame: +769 and +753, and with the speeds swapped +276 and +278 (about 9.3 degrees per second per percent) |
| S5-E4 | PASS | a later `turn` at 90 percent did not change a running `turn` at 30 percent: M3 +274 then +280 while M4 ran +859 (the second started two seconds later) |
| S5-E5 | PASS | a speed-limit frame addressed to a motor number (port 3, port 4) is accepted; the running move of M3 stayed at +272 while M4 ran +842 |
| S5-E6 | INFO | a `start` frame for port 0 moved only M4 (M3 +0.0, M4 +471); after both started, a `stop` frame for port 0 halted only M4 (one trial each) |
| S5-E7 | CHECK | a stop of M3 left M4 running (tokens independent, as expected); two gathered `go_to`s of about 170 degrees at 30 and 80 percent took 258 and 276 ms, both near the speed of 80 percent (30 percent would take about 630 ms) |
| S5-E8 | FAIL (twice) | only the one-turn check failed: `turn(1, TURNS)` travelled +116 and +174 degrees instead of 360 (the log's "ok" is the token). Passed: `go_to` with path bytes shortest, clockwise, counterclockwise (4 of 4 as expected), `turn` in SECONDS (2.02 and 2.03 s), `go_home` 1.01 s with count 0 and `angle()` equal to `home_position()` (223 and 1), raw count `D4 FE FF FF` = -300 decoded as 330 degrees |
| S5-E9 | FAIL (twice) | independent turn sequences: every move ended, but M3 travelled -966 instead of -360 (run 1) and M4 +1033 instead of +1350 (run 2); durations of 35 to 51 ms for turns of 270 and 360 degrees, and 1345 ms for a 360 degree turn at 100 percent (about 345 ms alone) |

### Statistics

Rounds to the first failure of the full library pattern, as a function of the pause after command frames (reads at gap 0; one failure observation per
run):

| Pause after commands | Rounds survived before the failing round | Runs |
|---|---|---|
| 0 us | 0 (round 1) | S1-5, S2-7 (gap after reads 20 ms), the original bench |
| 100 us | 0 (round 1) | S2-9 |
| 158 us | 1 (failed in round 2) | S2-11 |
| 199 us | 4 (failed in round 5) | S2-12 |
| 250 us | 13 (failed in round 14); an earlier 250 us run: 5 clean rounds | S2-13, S2-8 |
| 500 us | 25 clean rounds in two runs | S2-8, S2-10 |

A log-linear fit of the failure rate per round (points at 100, 158, 199 us and the pooled 250 us rate of 1 failure in 18.5 rounds) gives a factor of e
per about 51 us of pause (a factor of 10 per about 120 us). Extrapolated mean rounds to the first failure (a round has 4 turns and 6 command frames):
250 us about 15 to 19, 300 us about 40 (about 250 command frames), 350 us about 110, 400 us about 290, 500 us about 2000 (about 12000 command frames),
1 ms effectively none. Limits: five points, one failure per point, one Nezha, the exponential shape assumed (a fixed minimum time inside the
controller would look different); the 95% interval of the 250 us point alone is about 3 to 700 rounds, so each figure can be off by a factor of 3 to
5, more far from the data.

Measured costs of the timing tools on the board (`pause_tools_bench.py`, 200 samples each): `supervisor.ticks_ms()` 4.5 us per call, no heap
allocation, wraps at 2**29 ms (6.2 days), steps of 0.79 to 1.95 ms; `time.monotonic_ns()` 13.9 us, about 12 bytes of heap per call, 30.5 us
resolution; `time.sleep(0.001)` 0.98 to 2.2 ms (mean 1.04), `time.sleep(0.0003)` about 0 to 150 us; `await asyncio.sleep_ms(0)` about 0.5 ms alone
(1.5 to 3.4 ms with three other busy tasks, at least 6.1 ms next to a task that blocks 5 ms), `sleep_ms(1)` 0.67 to 2.0 ms.

### Hypotheses (all `unverified`; ranked by how well they explain the observations)

1. **The controller processes a command in its main loop for some time (tens to hundreds of microseconds for a plain command, more than 2.6 ms for one
   that arrives while a read of the same motor is pending, C13) and keeps per-motor state while it does.** A read request for the same motor that
   arrives in that window corrupts the state that serves that motor's encoder and speed values, and the corruption is never repaired (only a reset
   clears it). It explains: the per-motor trigger, that any command type triggers it, that the speed-limit frame (a global setting) does not, the
   exponential decay of the failure rate with the pause, the transient zeros for other motors (a smaller overlap), and why the version request still
   works.
2. **The reply is produced about 2 ms after a request (3 ms while a motor turns; measured, C11), in a single latch;** a command that arrives after
   that clears the latch (C8). Same family as hypothesis 1: command handling touches the reply state.
3. **A protection feature** (blocking, temperature or voltage protection from the wiki specification) switches off the encoder service after an event.
   It does not explain the dependence on the pause, so it ranks last.

The vendor MakeCode and MicroPython drivers wait 4 ms after a read request (3 ms for the speed in the MicroPython one); MakeCode busy-waits there, so
no other task can send a frame between request and read, which also avoids the wiped reply of C8. The MakeCode warning that no other task may run
("otherwise there is a BUG") sits at the 4 ms wait after the absolute move (`0x5D`), not at the read waits, so it is no evidence about C8; it matches
C14 (two absolute moves of one motor 1 ms apart killed the reads). The MakeCode extension additionally waits 4 ms before every read request (C10),
which is the cool-down after commands that C1 and C4 call for; the MicroPython driver does not.

### Consequences for the library

The rules, the design and the work order are in `Notes/motor-zero-read-fix-plan.md`; the read algorithm and the board experiments that tune it are in
`Notes/motor-async-read-plan.md`. In short:

1. **One pause for the whole controller.** After every command frame (the speed limit `0x77` included), no read request for about 4 ms
   (`ticks_ms() + 6`: more than 3.9 ms with the measured tick steps), because a command can land inside a pending read and then 2.6 ms killed and
   3.05 ms and more passed (C13); it is also the vendor's wait before every read (C10). After an absolute move `0x5D` no frame at all for about 4 ms
   (C14: 1 ms killed, 2 ms passed). The zero command `0x1D` needs no extra pause (C15), but it starts a move home of about 0.5 s during which, and for
   up to 400 ms after which, every move of that motor is lost (C18), so `go_home` holds later commands for that motor until 1 s after the command.
   Commands themselves do not wait (a stop starts at once), except for the hold after an absolute move (a blocking sleep of 6 ticks at most) and the
   hold during the drive home (a command of a plain method is kept and sent when `go_home` returns; `turn` and `go_to` wait with `await`). A pause per
   motor would also fit the data (no lasting failure across motors, C2) but saves little; it is deferred.
2. **Read exclusivity for asynchronous reads.** Every frame to the controller is counted; a read compares the count at its request and at its fetch
   and discards a reply that another frame may have wiped (C8), then retries after the pause, at most 3 interferences per read (a fourth raises
   `RuntimeError`). One read at a time (one reply buffer). A zero angle is read once more as a second line of defence (C3).
3. **No detection of the dead state in the student library.** A zero angle is a legitimate reading (after a power cycle, after the zero command),
   so prevention is the deliverable; the probe's canary is the development tool for "library or Nezha".
4. A limit-then-read reorder in `turn` is not needed (`LIM_R`, 300 pairs, no zero).

Status (2026-12-20): the refactoring round is implemented and host-tested against a model of the controller that follows these findings
(`tests/test_planetx_zero_read_gate.py`): the controller object `_MotorController` in `lib/planetx/motor.py` holds the stamps, the frame counter, the
reader lock and the hold of `go_home`; `I2CDevice` is generic again; the reads of `PlanetXSmartMotor` are coroutines.

Status (2026-12-20, series S5 and S6, Nezha V 1.0.2): the asynchronous read, the hold of `go_home` and the student zero kept across `go_home` work on
the board. The first run found two defects of `turn`, both fixed: `turn` now reads its start count first and then sends limit and move back to
back (C21, C23), and it waits until the motor's own count, not wrapped, is within 3 degrees of start plus the amount, polling back to back near the
end (C22, C23). After the fixes `code_stage4c.py` passed E0 to E9 except E6 (informative) and E7 (`go_to`'s speed, below), and the stress script
passed twice (two pollers, two drivers, about 300 random stops in 28 s, about 220 disturbed reads made again, no read error, no zero-read state).
Because an absolute move ignores the limit (C23), `go_to` is built from a relative move at its speed (D-ZR22).

Status (2026-12-22, commit `a00cd0d`, Nezha V 1.0.2 and V 1.0.3): settled `go_to` (relative move), 6-tick (> 3.9 ms) cool-down (C24), 8 % minimum speed (C25–C27), 20 ms stillness window, `wait_for_halt`, `MotorError`, and `0x77` caching all passed `code_stage4c.py` and `code_stage4e.py` on both V 1.0.2 and V 1.0.3 (C29). Open library work lives in `Notes/motor-review-todo.md`.

### Uncertainty and what is not known

- The raw probe counts (S1–S4) come from one Nezha (V 1.0.3); the library itself has now passed on both V 1.0.2 and V 1.0.3 (C24, C29), and V 1.0.2 also triggered the zero-read bug `2/2` with a 1.5 ms cool-down (C24). Whether timing margins differ across additional boards of the same firmware version is unknown.
- The per-pair kill rate for the same motor is about "at least one in two" from 3 first-pair kills; the exact pause needed is a smooth curve, not a
  threshold.
- Not tested: a speed read (`0x47`) as the read after a command (all same-motor pairs used the angle read); a stop or read of the same motor 1 ms or
  less after an absolute move (C14); a pause between 2.66 and 3.05 ms after a command inside a pending read (C13); the exact end of the time after the
  drive home in which moves are lost (200 to 400 ms after arrival, C18); a command to one
  motor and the read of the same motor with a pause below 100 us; pauses after a command for pairs other than the full pattern; 400 kHz; supply
  voltage and motor load (no load throughout); long idle periods; the second life of the same Nezha after many power cycles.
- The `GS` bus loss (C9) is not reproduced; its cause is unknown (a sustained command stream, a power dip or chance).
- In the dead state the controller still acts on relative moves, starts and stops (C24). Sending `go_home` (`0x1D`) to M3 in the dead state did
  not restore angle reads (one run: `Notes/hardware/logs/2026-12-21_10-36_code_stage4c_run8.txt` lines 138–143, V 1.0.2; E8 step 9 and E9/E10
  stayed `00 00 00 00` until power cycle); whether the shaft physically drove home during that `go_home`, or whether `0x5D` acts in the dead state,
  was not observed.

### Next steps for whoever continues

1. (Done 2026-12-21/22: `go_to` uses relative move `0x70`, D-ZR22; library runs repeated and passed on V 1.0.3, C29.) Open motor review and refinement items live in `Notes/motor-review-todo.md`.
2. Optional replication on additional Nezha units if available: `PAIR_RS` once (expect a first-pair kill), `PAIR_RO` 100 pairs, `sweep 0 1000 20`.
3. Reproduce the bug from a micro:bit with raw MakeCode I2C blocks (`scripts/nezha_zero_read_probe/MAKECODE.md`): it would confirm that the bug does
   not depend on the MCU board, the language or the host timing, and a gap scan would give a second pause curve. Not run yet.
4. If a run reads zeros: record the version reply, whether the motors moved, and whether the Nezha was power-cycled since the last run; then
   power-cycle the Nezha before the next trial. A bare script with 20 ms pauses is the control for "library or Nezha".

## Open hardware questions

[unverified] unless marked answered; `code_stage4c.py` is the planned test bench.

- (Answered [board], S5, S6) Whether motors at different speeds can run at the same time: `start` yes (S5-E2); `turn` yes since the fix (S6 run 2,
  E3), because the one limit of the controller is sent right before each move and a running move keeps it (C23); `go_to` no, every absolute move
  runs at top speed (C23). A limit frame addressed to one motor sets the limit for all.
- (Answered [board], S5, S6) How the speed percent relates to degrees per second: a relative move about 9.2 to 10.6 degrees per second per percent
  (191 at 20, 530 at 50, about 1030 to 1060 at 100 percent), `start` about 11.3 (C21, C23); the no-load figure of 750 in the table is low.
- (Answered [board], S4-M15, S4-M16) A stop halts a relative move (`turn`) in every unit; a move sent during the drive home of `go_home` is lost, and
  a start parks the shaft just past home until a stop (C18).
- (Answered [board], S4-M17, S4-M19, S4-M20) The jump's split lies a few degrees below +180 degrees, per motor and not sharp; the jump is capped near
  +157 and -162 degrees and is not the pose beyond that; the shaft still reaches home; moves are ignored until 200 to 400 ms after the drive arrives
  (C17, C18).
- (Answered [board]) The speed read-back (opcode `0x47`) is in degrees per second: it plateaued near 300 at a speed limit of 30 percent
  (about 10 degrees per second per percent), in the bare-I2C runs of 2026-12-11.
- Whether two `PlanetXSmartMotor` objects can move at the same time on the one shared bus. The library opens one `busio.I2C` for all of them
  (`Nezha2.I2C`); host tests pass, and two objects (M3, M4) were read side by side on the board (S4-M5). (Answered [board], S5-E2 to E9) Moves of
  both at once run: reads stayed right, also under the stress script with two pollers and random stops (S6, twice); the two defects of `turn`
  (C21, C22) are fixed.
