# Zero-read bug (Nezha V2 motor controller) — pointer

Status: **fixed in `lib/planetx/motor.py`** (committed `a00cd0d`; `evidence-supported` on both Nezha V 1.0.2 and V 1.0.3; board checks `code_stage4c.py` and stress runs `code_stage4e.py` passed with `0` stray zeros and no dead reads).

**One-line mechanism.** A command frame for motor `p` (`0x70`, `0x5F`, `0x60`) followed immediately by a read request for the same motor `p` puts the Nezha motor controller (`0x10`) into a sticky state where every angle and speed read returns `0` until the Nezha is power-cycled while motors still obey commands. `_MotorController` in `lib/planetx/motor.py` prevents it with a 6-tick (> 3.9 ms) cool-down after every command, an `asyncio.Lock` around reads (single reply buffer), and a frame-counter retry for replies wiped by concurrent commands.

## Where the authoritative records live

| Question | Read |
|---|---|
| Full hardware record: conclusions C1–C29, run catalogue S1–S3, stats, reproduction | exp16 `Notes/hardware/EF05071_smart-brick-motor.md` |
| Design decisions (D-ZR1 to D-ZR38), rules R1–R8, controller architecture | exp16 `Notes/motor-zero-read-fix-plan.md` |
| Open motor work & deferred options (T9–T11, per-motor pause, dropping the zero retry) | exp16 `Notes/motor-review-todo.md` |
| Asynchronous read analysis & loop-capacity baseline | exp16 `Notes/motor-async-read-plan.md` |
| Board run logs (`code_stage4d.py` M0–M20; `code_stage4f/4c/4e/4g/4h/4i`) | exp16 `Notes/hardware/EF05071_bench-log.md` · `Notes/hardware/EF05071_speed-and-arrival-log.md` |
| Reproducing the bug (standalone probe + MakeCode trigger recipe) | exp16 `scripts/nezha_zero_read_probe/` (`README.md`, `MAKECODE.md`) |
| Cross-experiment domain summary (protocol, timings, firmware differences) | `../../concepts/nezha.md` |
