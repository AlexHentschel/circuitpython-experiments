# Concept domain: circuitpython-runtime

> **Hub (split 2026-12-09, cycle 2026-12; provisional — D8 graduation).** Concept text lives in four topic files: `circuitpython-runtime-memory.md` (heap, `gc`, allocation), `circuitpython-runtime-asyncio.md` (asyncio and the scheduler), `circuitpython-runtime-performance.md` (bytecode, `.mpy`, measured timings, ulab, support matrix), `circuitpython-runtime-language.md` (language and module gaps). Each moved heading below keeps a stub so `§` references still resolve. Context, exp14 applicability, known gaps and the verification queue stay here. Watch-for: a reader lands on a stub and does not follow it → inline a one-line summary under each stub.

**Content scope**: `[domain:circuitpython-runtime]` `[family:circuitpython]` — applies across every CircuitPython project in this persona (exp09/11/13/14/15), with concrete-evidence anchors on the RP2040 port. Provenance: surfaced during the exp14 display-library refactor (`[project:circuitpython-exp14-display]`), but the knowledge is family-wide, so it lives centrally, not in a project folder (R-7 / *Don't guess an association into a deep, specific bucket*).
**Status**: `evidence-supported` for the source-tagged claims; `[inferred]` / Verification-Queue items are explicitly marked below.
**Concepts in this domain** (one `### …` section each): heap structure (RP2040 split-heap doubling) · `gc` module surface · preallocate-mutate-in-place · `memoryview` · `const()` · `@micropython.native` / `.viper` · name loading (LOAD_FAST vs LOAD_GLOBAL) · `neopixel.NeoPixel` allocation · import-time vs hot-path allocation · user-facing `asyncio` vs builtin `_asyncio` · **`asyncio.sleep(0)` still yields once** · **`mpy-cross` is CircuitPython’s binary, not PyPI MicroPython** · **`#` comments and docstrings are absent from `.mpy`** · **`__slots__` not implemented on CircuitPython**. Project-application notes + known gaps + a runtime Verification Queue follow.
**Related concepts** (`_RELATIONS.md`): `preallocate` / `neopixel allocation` will *compose-with* a future `led-driving` domain; `memoryview` *complemented-by* `fonts` (glyph-raster access). See `_RELATIONS.md`.
**Provenance / history**: produced 2026-04-20 (exp14 P1.7) via the Researcher + independent-Verifier + Editor loop; extended 2026-04-21 (LOAD_FAST/LOAD_GLOBAL). Reshaped from the monolithic `TECHNICAL.md § Memory Management on CircuitPython` into this concept-domain file at the 2026-06-14 warm reset (R-9 — content reproduced faithfully below; only the concept-graph wrapper is new). Source-tag legend: `[CPy-src]` = `github.com/adafruit/circuitpython` source tree, `[CPy-docs]` = `docs.circuitpython.org`, `[CPy-lib]` = Adafruit CircuitPython library repo, `[Adafruit-learn]` = learn.adafruit.com guide explicitly marked CircuitPython, `[inferred]` = reasoned from general-Python semantics or unverified MicroPython-adjacent evidence, `[on-device-experiment]` = measured on the project's YD-RP2040.

---

## Memory Management on CircuitPython

### Context

CircuitPython runs on RP2040 without OS-level memory protection or a compacting collector. Adafruit states plainly: "defragmentation is not feasible with the memory structure of CircuitPython" [Adafruit-learn, "Reducing memory fragmentation", 2026-04-20]. `MemoryError` with "Memory allocation failed" can therefore fire while `gc.mem_free()` reports plenty free — the free bytes are just not contiguous.

### Heap structure on RP2040
Moved to `circuitpython-runtime-memory.md` § Heap structure on RP2040 (2026-12-09, cycle 2026-12 split; text unchanged).

### `gc` module surface on CircuitPython
Moved to `circuitpython-runtime-memory.md` § `gc` module surface on CircuitPython (2026-12-09, cycle 2026-12 split; text unchanged).

### Missing keyword-only argument, CircuitPython 10.3.0
Moved to `circuitpython-runtime-language.md` § Missing keyword-only argument, CircuitPython 10.3.0 (2026-12-09, cycle 2026-12 split; text unchanged).

### Preallocate; mutate in place
Moved to `circuitpython-runtime-memory.md` § Preallocate; mutate in place (2026-12-09, cycle 2026-12 split; text unchanged).

### `memoryview`
Moved to `circuitpython-runtime-memory.md` § `memoryview` (2026-12-09, cycle 2026-12 split; text unchanged).

### `const()`
Moved to `circuitpython-runtime-memory.md` § `const()` (2026-12-09, cycle 2026-12 split; text unchanged).

### `@micropython.native` and `@micropython.viper`
Moved to `circuitpython-runtime-native.md` § `@micropython.native` and `@micropython.viper` (2026-12-16; first moved to `circuitpython-runtime-performance.md` 2026-12-09, cycle 2026-12 split; text unchanged).

### Name loading: LOAD_FAST vs LOAD_GLOBAL
Moved to `circuitpython-runtime-performance.md` § Name loading: LOAD_FAST vs LOAD_GLOBAL (2026-12-09, cycle 2026-12 split; text unchanged).

### `neopixel.NeoPixel` allocation behavior
Moved to `circuitpython-runtime-memory.md` § `neopixel.NeoPixel` allocation behavior (2026-12-09, cycle 2026-12 split; text unchanged).

### User-facing `asyncio` vs builtin `_asyncio`
Moved to `circuitpython-runtime-asyncio.md` § User-facing `asyncio` vs builtin `_asyncio` (2026-12-09, cycle 2026-12 split; text unchanged).

### `asyncio.sleep(0)` still yields once — a skip-the-call carve-out is not the same as a zero-duration sleep
Moved to `circuitpython-runtime-asyncio.md` § `asyncio.sleep(0)` still yields once — a skip-the-call carve-out is not the same as a zero-duration sleep (2026-12-09, cycle 2026-12 split; text unchanged).

### A wakeup does not collect
Moved to `circuitpython-runtime-asyncio.md` § A wakeup does not collect (2026-12-09, cycle 2026-12 split; text unchanged).

### `asyncio.run` from inside a running task raises
Moved to `circuitpython-runtime-asyncio.md` § `asyncio.run` from inside a running task raises (2026-12-09, cycle 2026-12 split; text unchanged).

### `asyncio.run` returns when its coroutine returns; other tasks are not cancelled
Moved to `circuitpython-runtime-asyncio.md` § `asyncio.run` returns when its coroutine returns; other tasks are not cancelled (2026-12-09, cycle 2026-12 split; text unchanged).

### Awaitable detection on CircuitPython: `async def` objects have `__await__`; plain generators do not
Moved to `circuitpython-runtime-asyncio.md` § Awaitable detection on CircuitPython: `async def` objects have `__await__`; plain generators do not (2026-12-09, cycle 2026-12 split; text unchanged).

### Risk: calling an `async def` without `await` does nothing, and the board is expected to say nothing
Moved to `circuitpython-runtime-asyncio.md` § Risk: calling an `async def` without `await` does nothing, and the board is expected to say nothing (2026-12-09, cycle 2026-12 split; text unchanged).

### Scheduler ordering and fairness (bundle `asyncio` 3.1.1, CP 10.3.0 `_asyncio`)
Moved to `circuitpython-runtime-asyncio.md` § Scheduler ordering and fairness (bundle `asyncio` 3.1.1, CP 10.3.0 `_asyncio`) (2026-12-09, cycle 2026-12 split; text unchanged).

### `hasattr` on a missing name does not allocate
Moved to `circuitpython-runtime-memory.md` § `hasattr` on a missing name does not allocate (2026-12-09, cycle 2026-12 split; text unchanged).

### `mpy-cross` is CircuitPython’s binary, not PyPI MicroPython
Moved to `circuitpython-runtime-performance.md` § `mpy-cross` is CircuitPython’s binary, not PyPI MicroPython (2026-12-09, cycle 2026-12 split; text unchanged).

### `#` comments and docstrings are absent from CircuitPython `.mpy` files
Moved to `circuitpython-runtime-performance.md` § `#` comments and docstrings are absent from CircuitPython `.mpy` files (2026-12-09, cycle 2026-12 split; text unchanged).

### Cost of extra (duplicated / specialized) code: bytes, not cycles
Moved to `circuitpython-runtime-performance.md` § Cost of extra (duplicated / specialized) code: bytes, not cycles (2026-12-09, cycle 2026-12 split; text unchanged).

### `__slots__` is not implemented on CircuitPython — declaring it is silently inert, not an error
Moved to `circuitpython-runtime-language.md` § `__slots__` is not implemented on CircuitPython — declaring it is silently inert, not an error (2026-12-09, cycle 2026-12 split; text unchanged).

### `keypad.Keys` lifetime is separate from `EventQueue` — hold the scanner
Moved to `circuitpython-runtime-language.md` § `keypad.Keys` lifetime is separate from `EventQueue` — hold the scanner (2026-12-09, cycle 2026-12 split; text unchanged).

### Keypad scan vs `EventQueue.clear` — CP 10.3.0
Moved to `circuitpython-runtime-language.md` § Keypad scan vs `EventQueue.clear` — CP 10.3.0 (2026-12-09, cycle 2026-12 split; text unchanged).

### Caching `module.attr` in a local — only for tight loops
Moved to `circuitpython-runtime-performance.md` § Caching `module.attr` in a local — only for tight loops (2026-12-09, cycle 2026-12 split; text unchanged).

### A Python function or method call is never inlined; merging two helpers saves one real call
Moved to `circuitpython-runtime-performance.md` § A Python function or method call is never inlined; merging two helpers saves one real call (2026-12-09, cycle 2026-12 split; text unchanged).

### On-device bytecode timings (BPI-Bit-S2, CP 10.3.0, 2026-11-16)
Moved to `circuitpython-runtime-timings.md` § On-device bytecode timings (BPI-Bit-S2, CP 10.3.0, 2026-11-16) (2026-12-16; first moved to `circuitpython-runtime-performance.md` 2026-12-09, cycle 2026-12 split; text unchanged).

### ulab whole-buffer fades vs a 25-LED blit (2026-11-28)
Moved to `circuitpython-runtime-timings.md` § ulab whole-buffer fades vs a 25-LED blit (2026-11-28) (2026-12-16; first moved to `circuitpython-runtime-performance.md` 2026-12-09, cycle 2026-12 split; text unchanged).

### Import-time vs. hot-path allocation
Moved to `circuitpython-runtime-memory.md` § Import-time vs. hot-path allocation (2026-12-09, cycle 2026-12 split; text unchanged).

### Applies to this project (exp14)

- **Ring-buffer scroll (Phase 2.5)**: current `show_string` does `scroll_buf = padding + buf + padding` — three `bytearray` allocations plus two concatenations per call. The plan's 3×WIDTH ring with a glyph-column feeder replaces that with one instance-level `bytearray` filled via slice assignment; Design Guide's preallocation recommendation directly supports this. `_pixels.show()` at the end of each frame does not allocate.
- **`build_lut` in-place (Phase 3.3)**: currently returns a fresh 64-byte `bytearray` and rotation does `_LUT[:] = build_lut(degrees)` — one transient 64-byte block per rotation. Add `build_lut(dest, rotation)` that writes into the existing `_LUT`. The block is small, but its lifecycle (short-lived inside a rotation call) is the worst-case shape for fragmentation.
- **Parser dedup (Phase 2.1)**: keep parser helpers at module scope (their bytecode and any `_`-prefixed `const()` values sit in one location); avoid instantiating parser classes inside render methods.
- **Icons-as-Images (Phase 2.2)**: materializing 48 `Image` wrappers at import is the right shape per the "large items early" guidance; the bulk `ICONS` / `ARROWS` bytes remain allocated once at import as they are now.
- **`color=WHITE` default (P1.2, done)**: immutable tuples go in the signature — no per-call remap, no `None` sentinel. Separate from fragmentation but same family of allocation-hygiene directives.

### Known gaps

- **Keypad scan context on non-ESP32 ports** (`unverified`): on ESP32-S2 the scan runs in the ESP-IDF timer service and can preempt the VM between any two statements (§ Keypad scan vs `EventQueue.clear`). RP2040 / RP2350 and other ports are assumed to call `supervisor_tick` → `keypad_tick` from a timer tick too, so the same "no `await` needed" conclusion should hold. Not checked in their `ports/*/supervisor/port.c`. Matters for comments in portable `buttons.py` that name the mechanism.

- **`memoryview` slicing zero-copy guarantees on CPy 10.x**: inferred from shared `py/objarray.c` between MPy and CPy, not re-verified against CPy sources this pass. Close with an on-device `gc.mem_free()` delta: before/after `mv[a:b]` inside a tight loop.
- **Native `adafruit_pixelbuf` C allocation** — closed 2026-09-29 against 10.3.0 `shared-module/adafruit_pixelbuf/PixelBuf.c`. Init buffer and the brightness buffer are one-shot; `show()` reuses the transmit buffer; `get_pixel` allocates a tuple every call. The earlier gap named `shared-module/_pixelbuf/PixelBuf.c`, which 10.3.0 no longer has.
- **YD-RP2040 free-heap baseline at clean boot**: "~192 KB to Python" is a working assumption from the project brief, not sourced. Measure once with `import gc; gc.collect(); gc.mem_free()` at `code.py` entry and record as `[on-device-experiment]`.
- **`bytes + bytes` vs. `bytearray` slice-assignment cost**: the principle is Design Guide–supported, but no CPy source quantifies the difference. Close opportunistically with on-device benchmarks if ring-buffer frame rate surfaces it as a bottleneck.

### When to open the support matrix and the tricks catalog (2026-11-28)
Moved to `circuitpython-runtime-performance.md` § When to open the support matrix and the tricks catalog (2026-11-28) (2026-12-09, cycle 2026-12 split; text unchanged).

### CircuitPython 11.0.x against 10.3.x: digest (BPI-Bit-S2, 2026-12-31 to 2027-01-01)  `evidence-supported` (one board unless marked)

The entry point for any CircuitPython 11 question. Each bullet names the file that holds the detail. Measured on board 2 (UID `0740D10F0B4B` in the 10.x form) with the
Exp16 library; 10.3.0, 10.3.2 and 11.0.1 on the same board.
- **Releases.** 11.0.0 (2026-12-08) replaced the planned 10.4.0; 11.0.1 (bugfix) 2026-12-21. Newest 10.x: 10.3.2. Prebuilt `bpi_bit_s2` builds exist for 10.3.0 to
  10.3.2 and 11.0.0-alpha.1 to 11.0.1.
- **Compatible.** `.mpy` format unchanged (6.3, header `43 06 00 1f`); `mpy-cross` 10.3.0, 10.3.2 and 11.0.1 write byte-identical bytecode files; the bundle's `10.x-mpy` and
  `11.x-mpy` zips hold identical `asyncio` and `adafruit_ticks`; the BPI-Bit-S2 pin stub is the same in `circuitpython-stubs` 11.0.1; the functional sections (whitespace,
  asyncio cancel and `wait_for`, `ticks` overflow, error wording) give the same verdicts on all three firmware versions. → `circuitpython-runtime-performance.md` § `mpy-cross`.
- **Breaks.** The Espressif UID string is in canonical byte order on 11: `cpu.uid`, the `boot_out.txt` UID line, the USB serial and the `/dev/cu.usbmodem…1` name change
  (→ `bpi-bit-s2.md` § Board identity). Release notes, not run here: `displayio.release_displays()` deprecated and display lifetime rules changed; `os.uname().sysname` is
  "CircuitPython"; `OnDiskBitmap` takes a filename only; `settings.toml` integers reject leading zeros (stub); ports broadcom, litex, renode removed.
- **New.** `.mpy` imports in place from `CIRCUITPY`; import order `x.py`, `x.<arch>.mpy`, `x.mpy`; `microcontroller.cpu.architecture` (`xtensawin`, also a `boot_out.txt`
  line); `microcontroller.internal_memory`; `@micropython.native(optional=True)`.
- **Upgrade path (4MB Espressif).** TinyUF2 ≥ 0.33 as for 10.x; a same-layout `.uf2` keeps the files; updating TinyUF2 erases the app, not the files → `tooling.md`.
- **Speed.** 11.0.1 bytecode is slower: median bench row 1.12 times 10.3.2, sum of rows +10.6 %. `NeoPixel.show()` of 25 pixels is 1.95 ms on all three, so a real frame
  (2.2 ms) costs the same. Running `.mpy` in place is not the cause; the cause is unknown. Judge a firmware by medians and sums: single rows move up to 45 % between 10.3.0
  and 10.3.2 → `circuitpython-runtime-timings.md`.
- **Memory.** Imports of the Exp16 library take about 8 KB more heap on 11.0.1 (88.3 against 80.3 KB), but more is free at start, so the free heap after imports is equal
  (about 1,988,100 B on all three).
- **Native code exists on 11 only.** 10.3.x has no code emitter on this board. On 11.0.1 a loop over locals runs 2.2 times faster; the display bench with 95 decorated
  functions is 5.5 % faster in total than 10.3.2 bytecode and slower on attribute loads and index arithmetic. → `circuitpython-runtime-native.md`.
- **Unchanged.** `__slots__` is still inert (→ `circuitpython-runtime-language.md`).
- **Open.** The slowdown's cause (a bisect by flashing the prebuilt builds is possible); whether `board.I2C()` is released at VM end (beta.0 notes and the 11.0.1 stub
  disagree, `unverified`; `busio.I2C` is not affected).
- **Applied.** The coding-tutor beta pins 10.3.2 (`projects/coding-tutor/CONCLUSIONS.md`). Numbers, the native trade-off and when to look at 11 again:
  `CodingTutor/tutor-build/experiments/2026-12-31_cp11-speed-and-native-tradeoff.md`; runs: `…/2026-12-31_cp11-evaluation.md` § 6; bench scripts: `…/2026-12-31_cp11-bench/`.

## Verification Queue (runtime / memory)

<!-- Items recorded as `unverified` that matter enough to confirm on code before promotion. FIFO is fine; no strict priority. -->

| Item | Why it matters | Pointer | Added |
|------|----------------|---------|-------|
| ulab fade vs in-place fade on the 5×5 | Only if a shipped effect is a numeric pass over every pixel. Until then the 2026-11-28 bound stands and the board stays on Stage 4/5 | exp16 `ai-notes/2026-11-28_ulab-fade-bound/EXPERIMENT.md` § Why not the board yet | 2026-11-28 |
| `memoryview` slicing zero-copy on CPy 10.x | Ring-buffer perf claim depends on this; currently `[inferred]` from shared MPy source | `gc.mem_free()` delta before/after `mv[a:b]` in a tight loop on YD-RP2040 | 2026-04-20 |
| Native `adafruit_pixelbuf` C module allocation shape | Closed 2026-09-29: 10.3.0 `shared-module/adafruit_pixelbuf/PixelBuf.c`. One-time transmit buffer, one-time brightness buffer, `show()` reuses it, `get_pixel` allocates a tuple per read | was `shared-module/_pixelbuf/PixelBuf.c` (path gone on 10.3.0) | 2026-04-20 |
| YD-RP2040 clean-boot free heap | Anchor the "~192 KB" assumption | `gc.collect(); print(gc.mem_free())` at `code.py` entry | 2026-04-20 |
