# CircuitPython 11 evaluation: bench scripts

The scripts that produced the board runs of `../2026-12-31_cp11-evaluation.md` § 6. Use them to repeat the evaluation on a later CircuitPython version: the
host checks are § 4 of the record (H1 to H6), the board plan is § 5 (B0 to B7), and the conditions for looking at CircuitPython 11 again are
`../2026-12-31_cp11-speed-and-native-tradeoff.md` § 4. Results are in the record, not here.

## What is where

| Folder | Record step | Scripts | Runs where |
|---|---|---|---|
| `perf/` | B2 (speed) | `bench_all.py`: 74 timed rows of display-library hot paths, inline copies (no library import), onboard matrix only. `make_native.py`: writes `bench_native.py` (the same bench with `@micropython.native` on the library-shaped and `p*_` functions) and compiles it with `-march=xtensawin`. `run_bench.py`: runs the compiled bench and streams its output to a log. `compare.py`: per-row medians of two captures. `run_serial.py`: the raw-REPL helper the other host scripts use | bench on the board as `.mpy`; the rest on the host |
| `mem/` | B1 (imports and heap) | `mem_probe.py`: free heap before and after importing each Exp16 library module, one soft reboot per repetition | host, board needs Exp16 `lib/` |
| `functional/` | B3 (language and runtime behaviour) | `functional.py`: sections A1 to A6, A2v, B1D, GAP, marked `#@@ NAME TIMEOUT_S`; `run_A.py` sends each section through the raw REPL and compares A1 with CPython; `catch_repl.py` reaches the REPL right after a reset | host, board needs Exp16 `lib/` and the ring on J2 |
| `smoke/` | B5 (hands-on smoke) | `smoke.py`: copy as `/code.py`; button A starts it; matrix, ring on J2, button B, light sensor on J1; one line `S,<step>,<verdict>,<detail>` per step. `capture.py`: serial capture to an end marker. `light_probe.py`: 50 light readings over the raw REPL | one person watches and presses |
| `motor/` | B6 (motor bench, no stall steps) | `code_autorun.py` (experiments E0, E1, E2, E9, E10) and `code_autorun_E0E1.py`: copy one as `/code.py` together with Exp16's `code_stage4c.py` as `/code_stage4c.py` | Nezha with motors on M3 and M4; the wiring is in `code_stage4c.py` |

## How to run

- Host: Python 3 with `pyserial` (the runs used Python 3.13 and pyserial 3.5). Every host script reads the board's serial port from `BOARD_PORT` (on macOS `/dev/cu.usbmodem<id>1`; the id changes with
  the CircuitPython major version, see the record § 2). Example: `BOARD_PORT=/dev/cu.usbmodem<id>1 python perf/run_bench.py <log outside the repository>`.
- Compile with the `mpy-cross` of the firmware under test (Adafruit's binary, not the PyPI package): the bench is compiled with no flags (`mpy-cross bench_all.py`
  gives `bench_all.mpy`; no `-O`, no `-march`), the Exp16 library with `-O3 -s lib/<path>`; copy `bench_all.mpy` to the drive root. `BENCH_MODULE=bench_native` runs the native build instead.
- Library-dependent steps (B1, B3, B5, B6) need Exp16's `lib/` on the board, compiled from the commit the record names.
- Keep `code.py` an idle program whenever someone handles the wiring: a motor program as `code.py` starts by itself at the next replug.
- Judge a firmware by group medians and the sum of all rows, not by one row: single rows move by up to 45 % between two builds of the same minor version.
- Logs: pass a path outside this folder (`run_A.py` takes `RUN_LOG`); `.gitignore` here keeps logs and compiled files out of git.
