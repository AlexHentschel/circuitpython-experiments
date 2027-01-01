# CircuitPython 11 against 10.3.2: digest (compatibility, upgrade path, speed, native code, when to look again)

Holds: the digest of the CircuitPython 11 evaluation: what stays compatible and what breaks (§ 5), the speed comparison of 10.3.0, 10.3.2 and 11.0.1 on one BPI-Bit-S2
(board 2) in one table per group of bench rows, what native code gains and costs, what a native build of the library would have to change, and the conditions for
looking at CircuitPython 11 again. Read
when: deciding whether to move the beta to CircuitPython 11, or planning any speed work on the library. The run-by-run evidence is
`2026-12-31_cp11-evaluation.md` (§ 0 the decision, § 6 runs 5, 12, 15, 17, 18, 22, 23, 26). Status: `evidence-supported` for one board, one bench
(74 rows, 72 with a non-zero time; the sums here come from the first capture of each run and differ from the record's by at most 0.2 %), CircuitPython 10.3.0, 10.3.2 and 11.0.1 on 2026-12-31 and 2027-01-01. The raw captures are not in the repository.

## 1. Result in five lines

1. **Bytecode, what the library runs today:** 11.0.1 is slower than 10.3.2. Median row 1.12 times, sum of all rows +10.6 % (64,552 against 58,350 µs; the record's run 22 gives +10.5 % from a repeat run).
   10.3.2 equals 10.3.0 (median 0.98) to within the noise between builds.
2. **Native code exists on CircuitPython 11 only.** 10.3.2 has no code emitter: `@micropython.native`, `@micropython.viper` and `@micropython.asm_xtensa`
   in source raise `SyntaxError: invalid micropython decorator`; a precompiled native `.mpy` raises `ValueError: native code in .mpy unsupported` (runs 23, 26).
3. **Native on 11.0.1 (95 functions decorated, no rewrite):** sum of all rows 55,111 µs, 5.5 % below 10.3.2 bytecode; median row 0.92 times. It is a mix: some
   groups much faster, some slower than 10.3.2 bytecode (§ 2).
4. **End to end nothing changes yet.** A real-library ring frame costs 2.2 ms on all three firmware versions, of which `show()` of 25 pixels takes
   1.95 ms, identical everywhere. The gain appears only in work done between frames.
5. **Decision (Alex, 2027-01-01): the beta stays on 10.3.2.** A gain of about 5 % is small and a stack without native compilation is simpler.

## 2. By group of bench rows (median of the row ratios; sums in µs)

Columns: `bc` bytecode, `nat` native. Ratios below 1 are faster. "11 bc / 10.3.2" is the cost of the firmware alone; "11 nat / 10.3.2" is what the beta would get.

| Group | What it times | Rows | 10.3.2 / 10.3.0 | 11 bc / 10.3.2 | 11 nat / 10.3.2 | Sum 10.3.2 | Sum 11 bc | Sum 11 nat |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| P1, P2 | clamps with `min`/`max` against comparisons | 4 | 1.10 to 1.24 | 1.18 to 1.24 | 0.74 to 0.87 | 305 | 355 | 260 |
| P3 | locals, attributes, globals, `const` (one 5×5 list frame) | 8 | 0.99 | 1.19 | 0.96 | 2102 | 3135 | 2956 |
| P4 | `_write_column`, inlined or called | 4 | 1.06 | 1.16 | 0.81 | 2738 | 2772 | 1719 |
| P5, P16 | index arithmetic (`x * HEIGHT`, `xy_to_index`) | 4 | 0.75 to 0.87 | 1.47 to 1.49 | 1.13 to 1.23 | 1819 | 2684 | 2134 |
| P6 | acquire checks, `type(x) is int` | 4 | 0.98 | 1.22 | 1.05 | 350 | 424 | 368 |
| P7 | pattern scan and `Image` render (list and NeoPixel) | 10 | 1.00 | 1.10 | 0.97 | 25,997 | 28,215 | 25,686 |
| P8 | scanner margins, `while` against `for` | 6 | 0.98 | 1.01 | 0.83 | 10,463 | 10,499 | 8664 |
| P9, P13 | three-loop column writes, ring window | 10 | 0.74 to 0.76 | 1.50 to 1.54 | 1.25 to 1.35 | 5733 | 7281 | 5343 |
| P10, P14, P15, P17, P18 | Image branch, per-cell write, width count, LUT fill, codec | 12 | 0.92 to 1.12 | 0.92 to 1.25 | 0.51 to 0.96 | 6531 | 6825 | 5712 |
| P0, P12 | start-up row; `.mpy` body against an `exec`-compiled body | 3 | 1.00 to 1.09 | 0.68 to 1.00 | 0.57 to 1.00 | 101 | 79 | 71 |
| P11 | baselines (empty loop, list store, `fill`, `show`) | 7 | 0.95 | 1.12 | 1.00 | 2211 | 2282 | 2199 |
| All | | 72 | 0.98 | 1.12 | 0.92 | 58,350 | 64,552 | 55,111 |

How to read it:

- **Single rows are noisy.** Between builds of the same minor version (10.3.0 and 10.3.2) single rows move by up to 45 % in both directions
  (run 22). Judge by group medians and sums, not by one row.
- **Where native wins:** NeoPixel column writes (`P9 three_x0_neo` −57 % against 10.3.0 bytecode, `P4 helper_neo` −415 µs), scanner margins (P8 −17 %),
  small integer functions (P15, P17, P1, P2). The `P7` group is large (45 % of all time) and gains only 1 % in total, because its `Image` rows are class methods that
  stayed bytecode; the scan rows gain 19 to 32 %.
- **Where native loses:** attribute loads are 63 % slower as native (`P3 attr`), and groups P5, P9, P13 and P16 (index arithmetic, ring window, three-loop writes)
  are slower as native than as 10.3.2 bytecode. Decorating blindly does not pay; each function has to be measured.
- **Cause of the 11 bytecode slowdown:** unknown. Not caused by running `.mpy` in place (run 12, row `P12`); the ESP-IDF submodule moved between the tags
  and no upstream report was found (search was narrow, absence is not proof). `__slots__` does not help on 11.0.1 (inert, run `slots`).

## 3. What a native build of the library would change

- **Decorate** the hot functions with `@micropython.native(optional=True)`. Built by `mpy-cross` 11 without `-march` it is bytecode that 10.3.2 and 11 both
  load; built with `-march=xtensawin` it is native for 11 only (runs 15, 23).
- **Restructure** so that the native functions are module-level helpers that take their data as local variables and buffers: class-method code stayed bytecode in
  the bench, and `self.x` access is slower as native. In the library this means the pixel-writing and scanning loops of `display/core.py` and `display/bitmap_codec.py`,
  the column writes in `planetx/neopixel.py` and the index helpers such as `xy_to_index`.
- **Build and test:** a per-board-family native build step (ESP32-S2 is `xtensawin`), an on-device equality check between the bytecode and native versions
  (the bench has one), and a measurement per function before keeping its decorator.
- **Cost of moving to 11:** bytecode code that is not converted runs about 10 % slower; the UID string and the serial port name change (every board-identity note
  and script); TinyUF2 0.36.0 is needed and the update erases the app once.

## 4. When to look at CircuitPython 11 again

- A later 11.x whose bytecode speed equals 10.3.2 (repeat the bench; the procedure and host phase of the evaluation record repeat unchanged).
- A measured need: a library path that computes between frames (text rendering, pattern generation) and is too slow on 10.3.2, so that a native conversion of
  that path is worth the cost above. Until then the frame rate is limited by `show()`, which no firmware version changes.
- A feature of 11 that the beta needs (none found; `evaluation.md` § 0 reason 5).
- **How to repeat:** the host checks are the record's § 4 (H1 to H6), the board plan its § 5 (B0 to B7); the scripts are in `2026-12-31_cp11-bench/` (its `README.md`).

## 5. Compatibility and upgrade path (record §§ 2, 4 and runs 2, 10, 19)

- **Compatible on 11.0.1:** `.mpy` format 6.3 unchanged; `mpy-cross` 10.3.0, 10.3.2 and 11.0.1 write byte-identical library files (`-O3 -s lib/<path>`, 23 files); the bundle
  `20261230` has identical `asyncio` and `adafruit_ticks` in its `10.x-mpy` and `11.x-mpy` zips; `circuitpython-stubs` 11.0.1 keeps the BPI-Bit-S2 pin stub; all Exp16
  modules import; the functional sections give the same verdicts on 10.3.0, 10.3.2 and 11.0.1; display, ring, buttons, light sensor and the beta copy script work.
- **Memory:** the imports take about 8 KB more heap on 11.0.1, but more is free at start; the free heap after imports is the same (about 1,988,100 B).
- **What changes on 11:** the UID string (the MAC bytes instead of the 10.x nibble-swapped form), the USB serial and therefore the serial port name; a new
  `architecture:xtensawin` line in `boot_out.txt`. Release notes, not run here: `displayio.release_displays()` deprecated, `os.uname().sysname` is "CircuitPython",
  `OnDiskBitmap` takes a filename only, `settings.toml` integers reject leading zeros.
- **Upgrade path on this board:** TinyUF2 0.33 or newer (the 11.0.1 app, 1,631,936 B, fits the 2816K slot); a CircuitPython `.uf2` keeps the `CIRCUITPY` files;
  updating TinyUF2 (drag `update-tinyuf2.uf2` onto `BITS2BOOT`) erases the app once, so the CircuitPython `.uf2` is dragged again. Into the UF2 bootloader without
  buttons: `microcontroller.on_next_reset(microcontroller.RunMode.UF2)`, then `microcontroller.reset()`.
- **What upgrading touches in this repository:** the stubs pin, the circup `--cpy-version`, the recommended-version values and the host-test fixtures (record § 3.1
  tracker). The library needs no rebuild.
