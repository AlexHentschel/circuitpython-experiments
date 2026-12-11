# CircuitPython runtime — Bytecode, `.mpy` and measured performance

Topic file of `circuitpython-runtime.md` (`[family:circuitpython]`, status per entry). Split from the hub 2026-12-09 with the text unchanged; index lines: `_INDEX.md § circuitpython-runtime`; edges: `_RELATIONS.md` (concept names unchanged).

### `@micropython.native` and `@micropython.viper`

`[family:circuitpython]`. Open when any experiment compiles with `mpy-cross` or asks whether a hot function can be native or viper. The always-read cue is `concepts/_INDEX.md`. Board names below are the chips the tags were checked on, not a single project's library.

**Family rule.** With the 10.3.x `mpy-cross` (the binary is built from `adafruit/circuitpython`, not a separate project): no decorator in source that must also produce a bytecode `.mpy`. One decorated source cannot yield both a bytecode file and a native file until `optional=True`, which is on git `main` and in tag 11.0.0-alpha.3, not in any 10.3.x release. Applied to exp16: bytecode only, no decorator in `lib/`.

| Question | Answer for mpy-cross 10.3.x | Where it fails or loads |
|---|---|---|
| Decorator in a `.py` on a board whose emitter is off (stock 10.3.0 and 10.3.1, including every espressif board and RP2350) | No. `SyntaxError: invalid micropython decorator` | On-board compiler. `CIRCUITPY_ENABLE_MPY_NATIVE` defaults to 0, so `MICROPY_EMIT_NATIVE` is 0 (`py/compile.c`, tags 10.3.0 and 10.3.1) |
| Cross-compile with `-march=xtensawin`, deploy the `.mpy` to stock 10.3.0 espressif (BPI-Bit-S2 checked) | No. The compile succeeds. Import raises `ValueError: native code in .mpy unsupported` | 10.3.0 has no `CIRCUITPY_LOAD_NATIVE`. Firmware arch is `NONE` (`py/persistentcode.c`). 10.3.1 espressif port does not turn the loader on |
| Cross-compile with `-march=armv7emsp`, deploy to a stock RP2350 on **10.3.1** | Yes, that `.mpy` loads. A `.py` with the decorator still does not | Whole `raspberrypi` port: `CIRCUITPY_LOAD_NATIVE ?= 1` in `ports/raspberrypi/mpconfigport.mk`. Load body is on via `MICROPY_ENABLE_NATIVE_CODE` (10.3.1 `py/persistentcode.c`). Not run on a board. RP2040 on the same port wants `-march=armv6m` instead |
| One source → a bytecode `.mpy` and a native `.mpy` | No, on 10.3.x. No `-march` is `SyntaxError: invalid arch`. Any `-march` marks the whole file native | `@micropython.native(optional=True)` is that switch (`py/compile.c`). On git `main` and tag **11.0.0-alpha.3** (2026-11-12). Absent from 10.3.2, 10.4.0-alpha.2, and 11.0.0-alpha.1. A viper body that uses `ptr8` or `uint` is still illegal as bytecode |

Plain bytecode from one source is the path that does serve both boards: one `mpy-cross` run, no decorator, header arch `NONE`. mpy version 6, native sub-version 3, on 10.3.0, 10.3.1, and `main` as read 2026-11-17 (`py/persistentcode.h`).

Two different switches, often confused:

| Switch | What it builds | Stock 10.3.0 `bpi_bit_s2` |
|---|---|---|
| `CIRCUITPY_ENABLE_MPY_NATIVE` | On-board **compiler** that turns `@micropython.native` / `.viper` in a `.py` into machine code at import. In 10.3.0 this flag turns on the **Thumb** emitter only (`MICROPY_EMIT_THUMB`), which is the wrong instruction set for ESP32-S2. | Default **0**. Not set in `ports/espressif/mpconfigport.mk` or `boards/bpi_bit_s2/mpconfigboard.mk`. |
| `CIRCUITPY_LOAD_NATIVE` | **Loader** only: import a `.mpy` that `mpy-cross` already filled with machine code. No on-board compiler. A `.py` that contains the decorator still fails to import. | **Does not exist** in the 10.3.0 tree. 10.3.1 global default **0**. The 10.3.1 raspberrypi port sets it **1** for every RP2040 and RP2350 board (`ports/raspberrypi/mpconfigport.mk`). Espressif, including `bpi_bit_s2`, does not. |

**What the names mean** (so a later firmware bump is not read as "the library can be recompiled as-is"):

- `@micropython.native` — machine code for that function; values stay Python objects. Helps a tight arithmetic loop. Does not remove the cost of calling into C (`PixelBuf`, `neopixel_write`).
- `@micropython.viper` — a restricted dialect: typed locals (`int`, `uint`, `ptr8`, `ptr16`, `ptr32`, …) and raw pointer stores. Not a faster version of ordinary library Python (no general object allocation, no `asyncio` in the typed body).
- Both are **compile-time** decorators, not functions you call. With the emitter compiled out they are a syntax error, not a no-op.

**Runtime module surface, 10.3.0.** `py/modmicropython.c` exports `const` unconditionally. `opt_level`, `heap_lock`, `mem_info`, and the rest sit behind `CIRCUITPY_MICROPYTHON_ADVANCED`, which `py/circuitpy_mpconfig.h` sets to **0**. `schedule` / `RingIO` need ROM level extra features; the default ROM level is core features. There is no `micropython.native` attribute. `native` and `viper` are never runtime names on this firmware.

**On-device `.py` (emitter off).** `py/compile.c` `compile_built_in_decorator` only accepts `native` / `viper` inside `#if MICROPY_EMIT_NATIVE`. That macro is the OR of the arch emitters (`py/mpconfig.h`); all of them are 0 on this firmware, so the decorator falls through to `SyntaxError: invalid micropython decorator`. `@micropython.bytecode` remains legal and changes nothing (bytecode is already the default).

**Host `mpy-cross` on this Mac (confirmed 2026-11-15).** Binary `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/mpy-cross-macos-10.3.0-arm64`, `CircuitPython 10.3.0 on 2026-08-31; mpy-cross emitting mpy v6.3`. It is a cross-compiler: the M3's CPU is not a target. `-march=host` prints `unable to determine host architecture` (no Apple ARM64 emitter). `-march` accepts `x86`, `x64`, `armv6`, `armv6m`, `armv7m`, `armv7em`, `armv7emsp`, `armv7emdp`, `xtensa`, `xtensawin`, `rv32imc`, `rv64imc`, `debug`.

| Invocation | Result on this binary |
|---|---|
| `@micropython.native` or `.viper`, no `-march` | `SyntaxError: invalid arch` (dynamic-compiler table slot 0 is NULL) |
| `@micropython.viper(optional=True)`, no `-march` | Same `invalid arch`. The word `optional` does not occur in 10.3.0 or 10.3.1 `py/compile.c`. The call arguments are ignored because a built-in decorator is not compiled as a call. |
| `-march=xtensawin` with the decorator, or `-X emit=native` / `emit=viper` | Writes a native `.mpy`. Header byte 2 = `0x2b` = sub-version 3 \| arch `XTENSAWIN` (10). |
| `-march=xtensa` | Different machine code. Header byte 2 = `0x27` (arch `XTENSA`, 9). That is the non-windowed emitter, not the ESP32-S2 ABI. |
| Same file, one plain function and one `@micropython.native` | Whole module header is `0x2b`. One decorated function marks the `.mpy`. |
| No decorator | Header `43 06 00 1f` (`C`, version 6, arch none, 31-bit small int), same prefix as the vendored `lib/asyncio/*.mpy`. |

CircuitPython's magic byte is `C`, not MicroPython's `M` (`py/persistentcode.c`, comment `CIRCUITPY-CHANGE`). A file starting with `M` raises `MicroPython .mpy file; use CircuitPython mpy-cross`.

**Why ESP32-S2 would be `xtensawin` if a loader existed.** ESP32-S2 is windowed Xtensa (`XCHAL_HAVE_WINDOWED`). On `main` (read 2026-11-15) `py/persistentcode.h` maps that to `MP_NATIVE_ARCH_XTENSAWIN` / the `-march=xtensawin` name. `xtensa` (no `win`) is the other emitter. Stock 10.3.0 never consults that mapping.

**What the 10.3.0 firmware does with a native `.mpy`.** `mp_raw_code_load` (`py/persistentcode.c`) decodes the arch from header byte 2. Arch `NONE` loads as bytecode. Any other arch is tested against the firmware's own arch. With every emitter off, that arch is `NONE`, and the error is `ValueError: native code in .mpy unsupported` (the comment above it mentions enabling `MICROPY_EMIT_THUMB`, which would still be the wrong ISA here). A firmware that had a *different* emitter would say `incompatible .mpy arch` instead. The native-load body itself is inside `#if MICROPY_EMIT_MACHINE_CODE`, so this build has no loader behind the check. Not executed on UID `0740D10F1BE9`; the strings and the `#if` are the 10.3.0 tag that the board's UF2 was built from (`mpy-cross` version line `2026-08-31`, same date as that firmware).

**`optional=True` (CircuitPython repo `main`, first seen in tag 11.0.0-alpha.3, 2026-11-12).** There is no separate mpy-cross project. The host binary is built from `mpy-cross/` in `adafruit/circuitpython`, and it uses the same `py/compile.c` as the firmware. "Main" means that repo's `main` branch. `docs/troubleshooting.rst` on that branch: the board cannot compile these decorators from `.py`; `optional=True` runs the function as ordinary bytecode, and `mpy-cross` without `-march` does the same. With `-march=armv7emsp` the same source still emits native, because the dynamic-compiler table slot is filled. Viper-only types (`ptr8`, `uint`, …) then raise `NameError` if that function actually runs as bytecode. Checked absent: tags 10.3.0, 10.3.1, 10.3.2, 10.4.0-alpha.2, 11.0.0-alpha.1 (`py/compile.c` has no `optional=True`). 10.4.0 was dropped; the 11.0.0-alpha.1 note says 11.0.0 is the next stable after 10.3.x. No release date. Stable spacing just before this: 10.2.0 on 2026-04-22, 10.3.0 on 2026-08-31. 11 alphas: alpha.1 2026-09-24, alpha.2 2026-10-21, alpha.3 2026-11-12. mpy version on alpha.3 is still 6, sub-version 3. The `foo.<arch>.mpy` search is written up under § `mpy-cross` (first present in 11.0.0-alpha.3 `py/builtinimport.c`; absent from every 10.3.x tag checked).

**`main` / 11.0.0-alpha.3 espressif loader, not a 10.3.x release.** Tag 11.0.0-alpha.3 `ports/espressif/mpconfigport.mk` sets `CIRCUITPY_LOAD_NATIVE ?= 1` (confirmed 2026-11-17). Tag 10.3.2 has no such line. The global default in `py/circuitpy_mpconfig.mk` stays 0. `boards/bpi_bit_s2/mpconfigboard.mk` does not override it, so a future UF2 built from that alpha would load native `.mpy` on the Bit-S2 unless the board file opts out. Re-read the port mk and the board mk on the tag you actually flash. `MICROPY_PERSISTENT_CODE_LOAD_NATIVE` is that flag OR `CIRCUITPY_ENABLE_MPY_NATIVE`. Windowed Xtensa maps to `-march=xtensawin`. Viper remains a different language from ordinary library Python.

**RP2350 on CircuitPython 10.3.1 (source-read 2026-11-17, not run on a board).** The loader is on for the whole `raspberrypi` port, so a stock 10.3.1 RP2350 UF2 can import a native `.mpy`. The on-board compiler stays off (`CIRCUITPY_ENABLE_MPY_NATIVE` is still unset), and 10.3.1 `compile.c` has no `optional=True`, so a `.py` with either decorator is still `SyntaxError: invalid micropython decorator` on the RP2350. The path that works is host `mpy-cross -march=armv7emsp`, then copy that `.mpy` only onto the RP2350 drive. The load body in 10.3.1 `py/persistentcode.c` is compiled in when `MICROPY_ENABLE_NATIVE_CODE` is set, and that macro is `MICROPY_EMIT_NATIVE || MICROPY_PERSISTENT_CODE_LOAD_NATIVE`, so the loader is present even though the on-board emitter is not. A 10.3.0 RP2350 UF2, or a board file that sets `CIRCUITPY_LOAD_NATIVE = 0`, still raises `native code in .mpy unsupported`.

The RP2350 firmware is built `-march=armv8-m.main+fp+dsp -mcpu=cortex-m33 -mthumb -mfloat-abi=softfp` (`ports/raspberrypi/Makefile`, `CHIP_VARIANT=RP2350`). `py/persistentcode.h` turns `__thumb2__` plus single-precision `__ARM_FP` into `MP_NATIVE_ARCH_ARMV7EMSP`, and accepts any arch from `ARMV6M` up through that. The matching `mpy-cross` flag is `-march=armv7emsp`. There is no `armv8m` flag. RP2040 is `-march=armv6m` only; an `armv7emsp` file fails its arch test. One native `.mpy` cannot serve RP2040, RP2350, and ESP32-S2. mpy version is still 6, native sub-version still 3, so the 10.3.0 `mpy-cross` binary on this Mac emits a header 10.3.1 will accept. Not executed on hardware.

**One source, two boards, 10.3.x `mpy-cross`.** This compiler will not ignore the decorator. No `-march` → `SyntaxError: invalid arch`. Any `-march` marks the whole module native, so a board whose loader is off (`native code in .mpy unsupported` on 10.3.0 espressif) refuses the file. `optional=True` is the ignore switch: without `-march`, or on a board whose emitter is off, the function stays bytecode; with `-march=armv7emsp` the same source emits native. It is on CircuitPython git `main` and tag 11.0.0-alpha.3, not in 10.3.x. Viper bodies that use `ptr8` / `uint` are not valid bytecode; ignoring the decorator then raises `NameError` when the function runs. A `@micropython.native` function whose body is ordinary Python can fall back. The bytecode artifact must contain zero native functions.

**Act.** For a 10.3.x deploy, compile with the matching CircuitPython `mpy-cross` and no `-march`, and do not put these decorators in that source. Bytecode-level levers remain `const`, `LOAD_FAST`, and preallocated buffers. A board on 10.3.1 raspberrypi (RP2040 or RP2350) can take a second artifact, `-march=armv6m` or `-march=armv7emsp`, from a separate compilation, and only that drive gets the native `.mpy`. Do not wait on `optional=True` before 11.0.0.

**Status:** `evidence-supported` for the 10.3.0, 10.3.1, 10.3.2, and 11.0.0-alpha.3 source flags, the decorator and `persistentcode` error strings, and the mpy-cross probes on this Mac (2026-11-15). On-device import of a native `.mpy` not run. `[family:circuitpython]`. Exp16 `lib/` is one application (bytecode only), recorded as a pointer in that project's `CONTEXT.md` and `CONCLUSIONS.md`. Supersedes the 2026-04-20 RP2040-only wording. Issues `#8902` (RP2040, open, long-term) and `#7966` (Thumb flag on ESP32-S3 crashes; that flag does not turn on Xtensa) stay the historical reports.

### Name loading: LOAD_FAST vs LOAD_GLOBAL

CircuitPython inherits MicroPython's bytecode VM unchanged — `py/vm.c`, `py/runtime.c`, and the opcode table carry over from the fork point with periodic merges. Relevant opcodes and their dispatch cost:

- `MP_BC_LOAD_FAST_N`: decodes a uint local-slot index, then does one C array subscript — `obj_shared = fastn[-unum]`, where `fastn` is the VM stack frame's local-variable region (`fastn[0]` is `local[0]`, `fastn[-1]` is `local[1]`, etc.) [CPy-src, `py/vm.c::MP_BC_LOAD_FAST_N`, lines 398-411, 2026-04-21].
- `MP_BC_LOAD_FAST_MULTI`: single-byte opcode covering the first N locals; same `fastn[...]` subscript mechanism, no uint decode on the critical path [CPy-src, `py/vm.c::MP_BC_LOAD_FAST_MULTI`, lines 1319-1322, 2026-04-21].
- `MP_BC_LOAD_GLOBAL`: decodes a qstr operand from bytecode, then calls `mp_load_global(qst)` which does `mp_map_lookup` on the module's globals dict, with fallback on miss to the builtins-override dict (if `MICROPY_CAN_OVERRIDE_BUILTINS`) and then to `mp_module_builtins_globals` [CPy-src, `py/vm.c::MP_BC_LOAD_GLOBAL` line 426 + `py/runtime.c::mp_load_global` lines 244-266, 2026-04-21].

Happy-path cost comparison: `LOAD_FAST_*` is one array subscript; `LOAD_GLOBAL` is one qstr decode plus one hash-map lookup (hash + probe) on the globals dict. The asymmetry is fully inherited from MicroPython, so the MicroPython speed-tuning guidance — "cache globally-scoped object references as function-locals at the top of hot functions" [MPy-docs, `docs.micropython.org/en/latest/reference/speed_python.html` § "Caching object references"] — applies to CircuitPython with the same underlying mechanism. The CPy file `py/vm.c` carries explicit `CIRCUITPY-CHANGE` markers elsewhere in the same file (e.g. line 1258), confirming the file is live CPy source rather than stale inherited-and-divergent code.

**Practical rule**: in any hot function, bind module-global references (`_pixels`, `_LUT`, module-scope constants, imported names) into function-local names once near the top. Every inner-loop use of those names then dispatches as `LOAD_FAST_*` rather than `LOAD_GLOBAL`. Applied example in this project: `lib/display/core.py::_render_colmajor` does `pixels = _pixels; lut = _LUT; off = OFF` before entering the `(x, y)` loops.

**Scope and caveat**: mechanism-verified (shared VM, identical opcode dispatch, identical `mp_map_lookup` in `mp_load_global`). Absolute speedup is workload-dependent. Stock 10.3.0 has no native emitter (§ `@micropython.native`). **Measured 2026-11-16** on UID `0740D10F1BE9` (ESP32-S2, CP 10.3.0 only; § On-device bytecode timings): a local copy beat a plain module global by 6.3 µs over 25 adds. Caching `OFF` on a 25-pixel list frame saved 3.7 µs, inside the noise. Caching `self.pixels` / `self.lut` / `self.off` saved 57 µs per frame, about the same size as that run's spread.

### `mpy-cross` is CircuitPython’s binary, not PyPI MicroPython

Host bytecode compile for a CircuitPython board must use **Adafruit’s** `mpy-cross` matching the firmware series (S3 `bin/mpy-cross/macos/`, e.g. `mpy-cross-macos-10.3.0-arm64`). Adafruit: do **not** use `pip install mpy-cross` / pypi.org — that tool is MicroPython and emits the wrong `.mpy` ([Adafruit-learn] “Creating an .mpy file”; [CPy-src] issue #10032). CP **10.3.0** emits **mpy v6.3** (binary `--version`, 2026-09-04). Installed binary, located 2026-09-27: `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/mpy-cross-macos-10.3.0-arm64`. Compiling `.py` → `.mpy` catches CP-rejected syntax; it is not an on-device run. The binary is built from `mpy-cross/` inside `adafruit/circuitpython` and shares `py/compile.c` with the firmware of that tag. There is no separate mpy-cross release line.

**`.mpy` header (10.3.0 `py/persistentcode.c` / `.h`, still the layout on 11.0.0-alpha.3).** Four bytes: `'C'`, `MPY_VERSION`, arch-and-subversion, small-int bit width. `MPY_VERSION` is 6 and `MPY_SUB_VERSION` is 3 on tags 10.3.0, 10.3.1, 10.3.2, and 11.0.0-alpha.3 (read 2026-11-17). A bytecode file stores arch 0, so byte 2 is 0 and byte 3 is `0x1f` (31). Same prefix as vendored `lib/asyncio/*.mpy`. Do not pass `-msmall-int-bits`; the default is 31, and `header[3] >` the firmware's small-int width raises `ValueError: incompatible .mpy file`.

| Header | Import result |
|---|---|
| First byte `'M'` | `ValueError: MicroPython .mpy file; use CircuitPython mpy-cross` |
| Not `'C'`, or version byte ≠ 6, or small-int bits too wide | `ValueError: incompatible .mpy file` |
| Arch 0 (bytecode) | Sub-version is not checked. One such file loads on every board of that `MPY_VERSION`, Espressif and RP2350 included |
| Arch ≠ 0, and the firmware's own arch is `NONE` (10.3.0, and 10.3.x espressif) | `ValueError: native code in .mpy unsupported` |
| Arch ≠ 0, firmware has a loader but for a different arch | `ValueError: incompatible .mpy arch`. Native sub-version must also equal 3 |

**Native / viper** (`-march`, `-X emit=`) is a different question from bytecode. Decision table: § `@micropython.native` and `@micropython.viper`. `-X emit=native` or `emit=viper` together with `-march` compiles the whole module that way, decorators or not.

**Import names, tag 11.0.0-alpha.3 only** (`py/builtinimport.c`, gated on `MICROPY_PERSISTENT_CODE_LOAD_NATIVE`). Search order is `foo.py`, then `foo.<arch>.mpy`, then `foo.mpy`. `<arch>` is the firmware's `mpy-cross -march` name (`MPY_FEATURE_ARCH_NAME`), for example `foo.armv7emsp.mpy` or `foo.xtensawin.mpy`. A `.py` wins. No 10.3.x tag has this probe (`builtinimport.c` has zero `MPY_FEATURE_ARCH_NAME` hits on 10.3.0, 10.3.1, 10.3.2). The 11.0.0-alpha.3 troubleshooting page: a `foo.<arch>.mpy` built for another architecture or CircuitPython version raises rather than falling through to `foo.mpy`. Espressif `CIRCUITPY_LOAD_NATIVE ?= 1` is in that alpha (`ports/espressif/mpconfigport.mk`) and absent from 10.3.2. 10.4.0, which announced the espressif loader, was dropped; the next stable is 11.0.0, no date.

**Status:** `evidence-supported` for the PyPI warning, 10.3.0 → v6.3 on this Mac, the header checks on the 10.3.1 `persistentcode.c` (same checks as 10.3.0), and the version / import-name probes on the tags above. `[family:circuitpython]`.

### `#` comments and docstrings are absent from CircuitPython `.mpy` files

`mpy-cross` compiles `.py` to bytecode (`.mpy`). The lexer drops a `#` comment at the `#`; the text never becomes a token. CircuitPython sets `MICROPY_ENABLE_DOC_STRING` to 0 (`py/mpconfig.h` default, also `py/circuitpy_mpconfig.h`), so a docstring is an unused string expression and is discarded. Same for any bare string statement. A string that is bound or otherwise used is stored in the `.mpy` constant pool, roughly one source byte per string byte.

`-O` does not change that. Default is `-O0`. `-O1` and above omit `assert` and treat `__debug__` as false. `-O3` also omits source line numbers ([MicroPython `opt_level`](https://docs.micropython.org/en/latest/library/micropython.html#micropython.opt_level)). The embedded source name (`-s`, default = the input path) is stored; pass a short `-s` when the path is long.

On-device import of a `.py` uses the same compiler flags, so comments and docstrings are also absent from the RAM bytecode. They still occupy CIRCUITPY if the `.py` itself is the file on the volume. The BPI-Bit-S2 user volume is the TinyUF2 `ffat` partition: **983040 bytes** (960K), separate from the firmware slot.

**Measured 2026-10-20** with `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode/bin/mpy-cross-macos-10.3.0-arm64` (`-O0`, `-s` = basename): 526033 bytes of `#` comments → 53-byte `.mpy` (49-byte file with no comments); 84039-byte module docstring and a 57009-byte bare string statement → a few dozen bytes; a 38010-byte assigned string → 38037-byte `.mpy`. Bare annotations added nothing; `from __future__ import annotations` added the import only (48 → 94 bytes on a one-function file). Exp16 `lib/display/core.py` is 72083 bytes (~72% comments + docstrings) → 6916-byte `.mpy`. `lib/buttons.py` 15955 → 1870. The eighteen `lib/**/*.py` files sum to 163963 source bytes and 24496 compiled bytes.

**Status:** `evidence-supported` (10.3.0 binary size probe + `MICROPY_ENABLE_DOC_STRING` in the 10.3.0 tag). `[domain:circuitpython-runtime]` `[project:circuitpython-exp16-planetx]` for the file sizes.

### Cost of extra (duplicated / specialized) code: bytes, not cycles

Question (Alex, 2026-11-06): does trading source length for fewer per-iteration operations (split loops, duplicated inner loop) cost flash or interpretation time? `[domain:circuitpython-runtime]`.

| Cost axis | Finding | Status |
|---|---|---|
| Source file on CIRCUITPY (flash) | Comments and docstrings are the bulk of it; the `.mpy` is ~10x smaller (see previous concept). Volume is 983040 bytes; whole exp16 `lib/` is ~24 KB compiled. | evidence-supported |
| Bytecode size of the change | Measured with mpy-cross 10.3.0 on isolated functions: `_draw_text` two stepped loops vs one loop with `if col < start`: **355 → 372 bytes (+17)**. `_render_ring_window` split into two loops (inner pixel loop duplicated): **233 → 277 bytes (+44)**. Whole `core.py` HEAD 6921 → working tree 6982 (**+61 bytes**, both edits). | evidence-supported (host measurement; function snippets, not the on-device layout) |
| Where the bytecode lives at run time | A `.mpy` read from the filesystem is **copied to the RAM heap** (`py/persistentcode.c`: `fun_data = mp_reader_try_read_rom(...)`; if NULL, `m_new(uint8_t, fun_data_len)` + `read_bytes`). Only memory-mapped sources (frozen modules) are referenced in place. A `.py` is compiled on import into the same RAM form. So extra code costs **heap bytes, once, at import**, not flash execution space. Read against CP 10.0.x source; 10.3.0 not re-read. | evidence-supported (source) |
| Heap placement on `bpi_bit_s2` | `ports/espressif/supervisor/port.c` `port_malloc` tries `MALLOC_CAP_SPIRAM` first when `CONFIG_SPIRAM`; board has 2 MB PSRAM, so the VM heap, and the bytecode, are probably in cached PSRAM (slower than internal RAM on a cache miss). That the VM heap itself goes through `port_malloc` is `[inferred]`, not re-read. | partly unverified |
| Cost per executed iteration | The VM executes only the bytecode on the path taken. A second copy of a loop body that is not entered adds **no** per-call or per-iteration time. Splitting at a known boundary executes the same inner bodies as before and drops the per-column test. | mechanism (follows from the interpreter) |
| Cache / locality | The VM's C code runs from flash through the instruction cache; bytecode is data in the heap. The hot loops here are a few hundred bytes of bytecode, so cache footprint is not a plausible constraint. | `[inferred]`, not measured |
| Import time | Proportional to bytecode size (read + copy + GC allocation), plus on-device compilation if the file is `.py`. +61 bytes on a 6982-byte module is under 1%. Not timed on the board. | `unverified` |

**Conclusion.** For this class of change (tens of bytes of bytecode, hot loop untouched in size) the code-size cost is negligible on every axis, and the readable-source cost (a reader must keep two copies in sync) is the real cost. The larger effect on RAM and import time is deploying `core.py` as `.py` (compiled on the board, peak RAM during compilation) versus `.mpy`; unmeasured on the device. Rule of thumb: duplicate only a short inner loop, comment why, and have a test that exercises both copies.

Verification queue: time `import display` on UID `0740D10F1BE9` with `.py` vs `.mpy` and report `gc.mem_free()` before/after; measure frame time for one `render_string` with `time.monotonic_ns()` (see exp16 plan § 6.3 note for the `_draw_text` test).

### Caching `module.attr` in a local — only for tight loops

`f = asyncio.sleep_ms` turns a global lookup plus an attribute lookup into one local read. That is the MicroPython speed-guide trick for tight loops. In a loop that `await`s a 10 ms sleep on every pass (exp16 `Button.run` idle poll), it saves an estimated 1–3 µs per pass, about 100 passes/s per button. That is well under 0.2 % CPU, and the scheduler work inside `sleep_ms` costs more. **Act:** do not add the alias in sleep-paced loops; prefer plain `asyncio.sleep_ms(...)`. A captured alias also ignores a later monkeypatch of `asyncio.sleep_ms` in host tests. **Status:** the 1–3 µs estimate for one `module.attr` alias in a sleep loop was not re-measured. A related on-device figure (UID `0740D10F1BE9`, 2026-11-16, § On-device bytecode timings): caching three attributes across a 25-pixel frame saved 57 µs versus reading them per pixel. `[domain:circuitpython-runtime]`

### A Python function or method call is never inlined; merging two helpers saves one real call

`[domain:circuitpython-runtime]` Question (Alex, 2026-11-15, exp16 `Display._ensure_integer_offset_and_acquire`, which merges an offset check and `_acquire`): is there compiler inlining, and what does a call cost?

- **No inlining of Python calls.** `py/compile.c` / `py/emitbc.c` (adafruit/circuitpython `10.0.x`) contain "inline" only for the inline *assembler* (`@asm_thumb` etc., not available here, see § `@micropython.native`). The compiler does constant folding (`MICROPY_COMP_CONST_FOLDING`) but never substitutes a function body at a call site.
- **What one call executes** (`py/vm.c`, `py/objfun.c::fun_bc_call`): `MP_BC_LOAD_METHOD` (`mp_load_method` finds the method without creating a bound-method object), `MP_BC_CALL_METHOD`, then `fun_bc_call` decodes the code-state size, allocates the frame (`alloca` on the C stack when `state_size <= VM_MAX_STATE_ON_STACK`, else the heap), zeroes it, runs `mp_setup_code_state` (argument binding), and calls `mp_execute_bytecode` recursively; on return it frees a heap frame. `MICROPY_STACKLESS` defaults to 0 in `py/mpconfig.h`, so a call recurses the C VM; whether the espressif port overrides that was not checked.
- **Consequence.** A call is a fixed per-call cost of that setup, paid again for every call regardless of the callee's size. Merging two always-paired helpers removes one such setup per use.
- **Measured 2026-11-16** on UID `0740D10F1BE9` only (§ On-device bytecode timings): one extra Python call was **9.4 µs** (`_ensure_integer_offset` then `_acquire` vs the merged function). A `_write_column` call was **9.5 µs** on a list stand-in and **24 µs** when the body wrote a real `NeoPixel`. A per-cell callback was **4.9 µs** above the inlined conditional. A `xy_to_index` call was **5.9 µs** per pixel above `lut[x_base + y]`.
- **Act.** A docstring may say "saves one method call" and may cite those microseconds with the board and date. Apply the 2026-11-16 compounding rule in § On-device bytecode timings: a local, low-risk rewrite of about 1% of a frame is worth taking. A once-per-frame merge of about 9 µs (0.5% of one `show()`) is already that kind of edit when it does not duplicate a body. Inlining `_write_column` is not: the call is 6.1% of one `show()`, and the edit copies the body at every site.

**Status:** `evidence-supported` for "no inlining" (source read, `10.0.x` branch; 10.3.0 tag not re-read) and for the 2026-11-16 call times on this one board.

### On-device bytecode timings (BPI-Bit-S2, CP 10.3.0, 2026-11-16)

**Platform limit.** One board: BPI-Bit-S2, ESP32-S2, UID `0740D10F1BE9`, CircuitPython 10.3.0 built 2026-08-31, 25 onboard WS2812, brightness 0.02. These numbers are for that platform. They are not a measurement of RP2040, RP2350, or any other firmware. Repeat recipe, compiler, and raw CSV: exp16 `ai-notes/2026-11-16_perf-benchmark/EXPERIMENT.md` (gitignored; if absent, the table below is the record). Verdicts for the display library: `RESULTS.md` in that same folder.

**How a number was taken.** `mpy-cross` 10.3.0 bytecode, header `43 06 00 1f`, no `-march`. `time.monotonic_ns` step on this board was **30504 ns** (one 32768 Hz tick). `gc.collect()` before every sample. Per-call µs = (work loop − empty `while` loop) / n. Seven rounds, median. Samples aimed at 250 ms. The figure still includes one outer Python call; paired deltas cancel that when both functions have the same shape. `show()` was timed alone.

**Anchor.** `NeoPixel.show()` of 25 pixels: **1954 µs** (min 1949). One empty `while` step 1.94 µs. One list store 18.7 µs. One `monotonic_ns()` call 21.1 µs. One `NeoPixel` store 40.2 µs. `NeoPixel.fill` of 25: 69.6 µs.

**Yardstick (Alex, 2026-11-16).** State every cost in µs and as a fraction of one `show()` of 25 pixels (1954 µs), the base cost every frame pays anyway. Icon/pattern frames were tried as a yardstick and dropped. Fractions in the table below are of that `show()`. The same figures, with hardware and firmware named, sit in the code as the maintainer note on performance numbers at the top of exp16 `lib/display/core.py` (after the module docstring); the cost notes there say "benchmarked". Update both places if a run is repeated.

**Deltas that clear the noise**, as a fraction of that 1954 µs `show()`:

| What | Delta | Fraction of one `show()` |
|---|---|---|
| Single pattern scan vs `Image` + window render, list, x=0 mono | scan faster by 1559 µs. NeoPixel: 1916 µs. x=2 and dict color match this shape | 80% list, 98% NeoPixel |
| `"".join(raw.split())` vs space/tab/CR `replace`, 4 short rows | join slower by 422 µs. Design-time codec. `join` still strips every whitespace class | 22% |
| `xy_to_index` call vs `lut[x_base + y]`, 25 pixels | call slower by 148 µs (5.9 µs/pixel) | 7.6% |
| Per-cell function vs inlined conditional, 25 cells | call slower by 122 µs (4.9 µs/cell) | 6.2% |
| `_write_column` call vs inlined body, 5 columns | +48 µs on a list (9.5 µs/call), +119 µs on NeoPixel (24 µs/call) | 2.4%, 6.1% |
| `min`/`max` clamp vs two compares | `min`/`max` slower by 91 µs per clamp | 4.7% |
| New `x` scanner vs pre-change scanner, x=0 | new slower by 83 µs | 4.3% |
| Early column-count exit vs full count, long text, limit 5 | early faster by 63 µs. Short text under the limit: tie (39 vs 41 µs) | 3.2% |
| Ring `%` vs two loops | modulo slower by 44 µs/frame | 2.2% |
| Three column loops vs the pre-change single loop, x=0 | three loops slower by 25 µs list, 41 µs NeoPixel | 1.3%, 2.1% |
| `isinstance` vs `type(x) is int` | `isinstance` slower by 25 µs | 1.3% |
| `min` vs one compare | `min` slower by 27 µs | 1.4% |
| Second Python call around the token swap | +9.4 µs | 0.5% |
| Per-column multiply vs `x_base += HEIGHT` | multiply slower by 14–16 µs/frame | under 1% |
| Fresh 25-byte LUT vs in-place fill | fresh +18 µs and 48 bytes temporary, 0 bytes retained after `gc.collect` | 0.9% |

**Ties (do not cite a winner).** `const` vs a plain module int over 25 adds (83.4 vs 83.2 µs). Local `OFF` vs global `OFF` on a 25-pixel frame (3.7 µs). `while` margin loops vs `for` (24 µs at x=0, inside that run's spread; tie at x=2). Three loops vs one loop with a per-column branch at x=0 (0.4 µs). `.mpy` function vs the same source `exec`'d on device (0.4 µs). Import time of a `.py` file was not measured.

**Heap, one call, then `gc.collect`.** `Image` construction: 720 bytes temporary for a mono pattern, 976 for a dict pattern, 0 retained. The scan's own allocation was not measured; the raw CSV repeats the Image figures on the scan row.

**Decision rule (Alex, 2026-11-16).** A hot-path saving of about 1% of one `show()` (1954 µs) or of one full frame (icon 2733 µs, pattern scan 3552 µs) is worth taking when the edit is a local rewrite, low risk, and adds very little code. Ten such edits are about 10%. A tie, inside the run's median-to-min spread, is not a saving. Copying a helper into every call site, or narrowing which characters count as whitespace, fails that test even when the percent is larger. Open this section before editing an exp16 display hot path.

**Act for this display library.** The fast local forms are already in the source: compares instead of `min`/`max`, running add instead of a per-column multiply, `type(x) is int`, the merged offset check, the in-place LUT, the early column count, the two ring loops, the inlined index, the pattern scan, and the duplicated cell loops. They stay, including the ones near 1%. Do not inline `_write_column` (6.1% of one `show()`; the edit copies the body). Do not split out an `x == 0` scanner to win back 83 µs (4.3% of one `show()`). Do not switch `while`/`for` (a tie). Correct the `bitmap_codec` sentence that calls `join` overhead negligible; keep `join` because it strips every whitespace class. No algorithm was changed from this run. Comments only (2026-11-16 later): the stale "speed gain is unmeasured" and "builtin call costs more" notes in `core.py`, and "Join only adds negligible overhead" in `bitmap_codec.py` (measured +422 µs for four rows), now cite these numbers.

**Status:** `evidence-supported` for this board and this firmware on 2026-11-16. `[domain:circuitpython-runtime]` `[project:circuitpython-exp16-planetx]`.

Ring and strip numbers (8-pixel `show()`, `try/finally`, `_sleep`, `render_pattern` break-even, scroll throughput) are in the next section.

### Strip, ring and wait costs (BPI-Bit-S2, CP 10.3.0, 2026-12-10)

**Platform limit.** Same board and firmware as the section above (UID `0740D10F1BE9`, CircuitPython 10.3.0), plus a PlanetX RainbowRing of 8 pixels on J2. Method as above (7 rounds, median, `gc.collect()` before each sample, empty loop subtracted); each figure includes one outer call (a zero-argument lambda is 4.36 µs), so compare variants by their difference. Repeat recipe, raw CSV and verdicts: exp16 `ai-notes/2026-12-10_board-measurements/` (`EXPERIMENT.md`, `RESULTS.md`, `capture_B.log`; gitignored, may vanish). Variants of a pair were text copies of the library bodies compiled together with stub pixels that do nothing.

**Anchors (µs).** `NeoPixel.show()`: 8-pixel ring **1943.0**, 25-pixel matrix **1950.5** (1954 on 2026-11-16): the pixel count does not move it. `NeoPixel.fill`: ring 54.1, matrix 65.3. One `NeoPixel` store 51 to 53. `adafruit_ticks.ticks_ms` 3.1 (C), `ticks_add` about 9.4 (Python function). One fake-clock read written as a Python function 7.4. 1 % of a `show()` is 19.4 µs.

**Ring frame by copying a window versus rotating by one pixel (2026-12-10, 3 cycles of 6 alternating runs of 32 frames, no `show()`, brightness 0.2, ring on J2; `evidence-supported`).** Copying 8 cells from a prebuilt tuple with `_write_cells`: about **244 µs** per frame (idle loop 6.7), 0 heap bytes per frame. The `rotate` cycle algorithm with shift 1 (8 reads + 8 writes): about **888 µs**, 256 bytes per frame (8 new 3-tuples, 32 bytes each). A third variant, a five-run writer (`_write_turned` at the time: branch-free runs whose bounds are computed once per frame from the clip and the turn, reading `cells` directly, no list built), measured in a second run: **189 to 211 µs**, 0 B per frame (the 211 level in cycle 1 and one later round, 189 otherwise; the 22 µs step is unexplained; the clock ticks at 30.5 µs, so each figure is good to about 1 µs per frame), the window copy 244 µs, rotate 856 µs. So the per-pixel branches of an earlier sketch were not needed: computing run bounds saves 33 to 55 µs per frame over the window copy (net of the 6.7 µs idle loop, about 17 to 23 %, 1.7 to 2.8 % of a `show()`); my pre-run guess of 15 to 25 µs was low. The library now uses a simpler four-run successor, `_write_wrapped` (copies a sub-sequence `cells[first:last]` to an LED offset around the ring), which has not been timed on the board. The window copy is about 3.7 times faster than rotate, 640 µs per frame, which is 33 % of a `show()`; a 20 ms scroll frame gains 3 %, an interval-0 frame about 23 %. Garbage cost is small: `gc.collect()` takes 5.2 ms on this heap (about 2.0 MB free) whatever the garbage, plus about 0.2 ms for 32 frames of rotate garbage; a collection fires only when the heap is full, so rotate would trigger one about every 7800 frames. The first estimate (a gap of tens of µs, "below 1 %") was wrong: reading a pixel back (one new tuple, brightness undone) is the expensive part. Applies to brightness 0.2 only; not re-run at other brightness values. Script and results table: exp16 `ai-notes/2026-12-10_window_vs_rotate/` (gitignored, may vanish; the figures here are the durable record). **Generalizes** (`[family:circuitpython]`, `unverified` beyond this board): in a per-frame loop over a `neopixel.NeoPixel` / `PixelBuf`, every `pixels[i]` read allocates a tuple (mechanism, source-read: `circuitpython-runtime-memory.md` § `neopixel.NeoPixel` allocation behavior) and, here, made reading the dominant cost, so keep the frame's colors in prebuilt tuples and only store them (`pixels[i] = cells[j]`, no allocation). Rotating or shifting colors that are read back from the strip pays that read per pixel, per frame. A comparable board (RP2040/RP2350 with the PIO-driven strip) would likely show the same shape, not the same microseconds.

**Ring offset per frame: `%` versus a running offset (2026-12-10, `scroll_rotate`, 8-LED ring, 10 cycles of 3000 frames per variant, spread under 0.2 µs; `evidence-supported`).** Cost of computing the next frame's LED offset, in µs per frame net of the frame loop alone (4.6 µs): `(lo + direction * frame) % N` **2.3** (the fastest); a running `offset += direction` with `== N` / `< 0` compares and a reset at the end of each trip 2.8 to 3.5 (clockwise 2.8 to 3.2, counterclockwise 3.1 to 3.5); `lo + direction * frame` then one `if` / `elif` wrap fix 4.0 clockwise, 4.6 counterclockwise (valid only up to N steps); the same with `while` 5.4 to 5.9 at 7 to 8 steps and 6.7 to 14.1 at 15 to 64 steps. So on this firmware a `%` of small integers is cheap: one bytecode, a C call. Each extra compare and branch costs about as much, so replacing a `%` by compares loses. My earlier inference of about 5 µs per `%` (from the 44 µs per frame row of the table below, a per-pixel `%` in an older ring writer) was wrong; that row measured a different construct. **Generalizes** (`[family:circuitpython]`, `unverified` beyond this board): do not replace a single `%` by compare-and-adjust code on CircuitPython to save time; measure first. Script: exp16 `ai-notes/2026-12-10_window_vs_rotate/bench_offset_update.py` (gitignored, may vanish; the figures here are the durable record). The library keeps `%` there. **Same finding inside a cycle loop (`rotate`'s juggling kernel, 8 LEDs, 14 cycles, `evidence-supported`):** `src = (src + back) % N` against `src += back; if src >= N: src -= N`. On a plain list of tuples (index arithmetic only) `%` is faster by 4.7 to 11.2 µs per rotation (shift 1: 80.6 to 69.4 µs; shift 7: 74.2 to 69.4 µs; spread 0.4 µs), 6 to 14 %. On the real `neopixel.NeoPixel`, where each read builds a tuple, `%` is faster by 8.6 µs ± 1.2 on about 930 µs (0.9 %; single shifts scatter by 6 to 14 µs). Both variants leave the same colors. Script: exp16 `ai-notes/2026-12-10_window_vs_rotate/bench_rotate_wrap.py`. `rotate` now uses `%` (applied 2026-12-10). Every design decision that depends on the cost of `%`, with the alternatives built, and the tests to repeat on a new board (RP2350 and others): exp16 `Notes/modulo-and-wrap-decisions.md`.

**Costs, as a fraction of one ring `show()` (1943 µs):**

| What | Cost | Fraction |
|---|---|---|
| `try/finally` around the hold in `show_sequence`, token live | +12.9 µs per call | 0.66 % |
| same, token expired (wipe skipped) | +5.3 µs per call | 0.27 % |
| same in the `Display._hold_then_blank` shape, live or expired | +3.7 µs per call (near the run's spread) | 0.19 % |
| `_sleep` in the scroll loop (V1) over a bare `sleep_ms` (V0), per frame | +237 to +248 µs | 12.2 to 12.8 % |
| `_sleep` with a fast path for a wait of one piece or less (V2, a proposal, not in the library) vs V1, interval 0 / 10 / 40 ms / 10 ms with expired token | saves 12.3 / 28.5 / 18.2 / 20.8 µs per frame; nothing at 150 ms (tie) | 0.64 / 1.47 / 0.94 / 1.07 % |
| `render_pattern` path vs drawing a built `PixelSequence`, no `show()`, 8 to 16 cells | pattern slower by 224 to 693 µs per draw; building costs 627 to 1293 µs | break-even 1.75 to 3.04 draws |
| `scroll_sequence`, interval 0, per frame | 2172 µs (460 frames/s), +229 µs over one `show()` | 11.8 % |
| `scroll_sequence`, interval 20 ms, per frame | 21.76 ms (46 frames/s) | |

**Reading.** The `finally` is below 1 % of a `show()` and runs once per call: no edit. The V2 fast path sits at about 1 % and only matters for scroll intervals of 0 to 40 ms. A picture drawn once or twice is cheaper through `render_pattern`; from the third draw a built `PixelSequence` is cheaper. A scroll shows no per-frame heap growth (a constant 32 bytes per call, the same for 500 and for 100 frames).

**`show()` pacing (one probe, 9 points, mechanism `unverified`, firmware source not read).** `busy(x)` then `show()` on the 8-pixel ring, µs per iteration: x = 0: 1947; 300: 1949; 600: 1976; 900: 2087; 1200: 2412; 1800: 2993; 3000: 4427. Up to about 300 µs of work before `show()` is free and beyond about 750 µs each extra µs adds one, so `show()` itself costs about 1190 µs and the rest of the 1947 is a wait for a minimum gap since the previous write. Consequence to check before relying on a draw saving: a back-to-back frame may not get shorter, while a frame spaced by `sleep` pays work plus about 1190 µs, so the 1 % yardstick is about 12 µs for spaced frames and 19 µs for back-to-back ones. The end-to-end rows agree: `render_pattern` with `show()` 1953 µs vs a built `render_sequence` 1949 µs, though the draws differ by 269 µs without `show()`.

**Predicted `RainbowRing.scroll_rotate` run time (2026-12-10, derived from the rows above, no board run; `unverified`).** Every frame has the same shape for both directions and every `steps`: one `_write_wrapped` (a 16-cell window always takes four runs, so the same count of stores) + `show()` + `_sleep`; so `direction` and `steps` only scale the frame count. Total ≈ first draw (about 2.4 ms; the one-time build of the doubled first frame is estimated at 0.1 to 0.2 ms) + `steps` × frame, with a frame of 2172 µs at interval 0 and about interval + 1.1 to 1.2 ms from 100 ms up (21.76 ms at 20 ms). For `steps` 7 / 8 / 16 / 32: interval 0 about 15 / 17 / 35 / 69 ms; 20 ms about 152 / 174 / 348 / 696 ms; 100 ms about 708 / 809 / 1618 / 3237 ms; 150 ms about 1058 / 1209 / 2418 / 4837 ms. Not measured: the first-frame build and a `scroll_rotate` frame as a whole; the per-frame window write was measured at 189 to 211 µs (§ above). A measurement would matter only for intervals of 0 to 20 ms (below the 1 % bar of 19.4 µs at human intervals); Alex has not asked for one.

**Act.** Before editing `_sleep`, `show_*` or the scroll loop of the strip, read this section and the 2026-11-16 one. Leave the `try/finally`. Treat V2 as Alex's decision. Do not quote a draw saving of under about 750 µs as a shorter back-to-back frame without a measurement.

**Status:** `evidence-supported` for this board and firmware on 2026-12-10 (one run; ties named above). The pacing mechanism is `unverified`. `[domain:circuitpython-runtime]` `[project:circuitpython-exp16-planetx]`.

### ulab whole-buffer fades vs a 25-LED blit (2026-11-28)

Todbot, 2022-10-21 (https://todbot.com/blog/2022/10/21/speed-up-circuitpython-led-animations-10x/): a fire fade on 256 LEDs, RP2040, dropped from about 40 ms to about 4 ms by adding a fade in `ulab` and copying into the NeoPixel buffer at the end. The timer wraps the fade, not `show()`. The Python kernel allocates a new 3-list per LED and calls `min`/`max` per channel (`fire_no_ulab.py` in https://github.com/todbot/circuitpython_led_effects/tree/main/ulab_speedup).

That 10× does not carry to the Exp16 5×5. `show()` of 25 pixels on UID `0740D10F1BE9` is 1954 µs (section above), and icon/pattern drawing is bit unpack plus LUT scatter. Stock 10.3.0 for `bpi_bit_s2` builds with `ulab` (`CIRCUITPY_ULAB` follows `CIRCUITPY_FULL_BUILD`; the board makefile does not clear it). `import ulab` on that UID is unverified. Before assuming `ulab` on any other board, open § *When to open the support matrix and the tricks catalog*. A numeric bound and the "no board probe yet" decision: exp16 `ai-notes/2026-11-28_ulab-fade-bound/EXPERIMENT.md`. **Status:** the published RP2040 numbers and the build flag are sourced; the "not 10× on this matrix" claim is an analytical bound, `unverified` until the gated probe in that note. `[domain:circuitpython-runtime]` `[project:circuitpython-exp16-planetx]`.

### When to open the support matrix and the tricks catalog (2026-11-28)

Two external pages. A stock model already knows that CircuitPython is a MicroPython fork, that `board` / `digitalio` / `neopixel` / `displayio` exist, and that boards differ. It does not reliably know which of those names is compiled into **this** image, or which short recipe matches a task without pulling in the wrong API. Open the page for the decision below. Do not copy its snippets into `lib/`.

**Support matrix.** https://docs.circuitpython.org/en/latest/shared-bindings/support_matrix.html — one row per board, cell = built-in module names, then a "Frozen Modules:" tail. The filter box takes a module name, `-name` to exclude boards that have it, or a regex. Read 2026-11-28. The URL is **`en/latest`**, a moving docs build, not the 10.3.0 image on UID `0740D10F1BE9`. A row agrees with a firmware tag only where we have also read that tag. On-device truth is `help("modules")` at the REPL (the tricks README shows that command).

Open it when the task is about to `import` a module that is not on every board (`ulab`, `wifi`, `keypad.Keys`, `displayio`, `canio`, `audiopwmio`, `memorymap`, `dualbank`, `_bleio`, `usb_hid`), or when comparing this board to a later one (the 5×5 → 8×8 / RP2350 portability note). Skip it for pure-Python in our own `lib/` and for bundle libraries that are copied onto CIRCUITPY.

Spot-check of the **BPI-Bit-S2** row on that page, 2026-11-28, against what this persona already uses: `ulab`, `keypad` / `keypad.Keys`, `wifi`, `neopixel_write`, `adafruit_pixelbuf`, `rainbowio`, `displayio`, `usb_hid` are listed. `_asyncio` is listed and **`asyncio` is not** (user-facing `asyncio` stays a bundle copy; see § user-facing `asyncio`). `_bleio` and `dualbank` are absent. Frozen tail is `neopixel` only. The `ulab` cell matches the 10.3.0 board makefile (`CIRCUITPY_ULAB` follows `CIRCUITPY_FULL_BUILD`). The rest of the row was not checked against tag 10.3.0. **Status:** `evidence-supported` for that spot-check of the latest page; not a substitute for `help("modules")` on the board.

**Tricks catalog.** https://github.com/todbot/circuitpython-tricks — one README (about 86 KB on `main`, blob `42aec7df`, read 2026-11-28) of short boilerplate, plus `larger-tricks/` for whole programs. An older copy is the Adafruit Learn guide "Todbot's CircuitPython Tricks"; the repo is the one to open. The README says the snippets favor brevity over style. Treat them as a reminder of which call to look up, then check the API doc and this file before adopting a pattern.

Open the README when the task is one of these and this persona has no tighter note:

| Task | Section heading in the README |
|---|---|
| Which modules this board actually has | Using the REPL → Display built-in modules (`help("modules")`) |
| ESP32-S2 USB MIDI, which costs a HID endpoint and a power cycle | USB MIDI → Enable USB MIDI in `boot.py` |
| `settings.toml` versus old `secrets.py` | WiFi / Networking |
| I2C address scan, or a faster I2C clock | I2C |
| `ticks_ms` timing, or `gc.collect` around a timed stretch | Timing |
| Free RAM, `board_id`, pin-name map, one `code.py` for two boards | Board Info |
| CIRCUITPY free space, disable auto-reload, UF2 reboot | USB, and System error handling |
| Non-blocking USB serial input | USB Serial |

Leave it closed for the Exp16 display and button libraries. Those already have a measured hot path and `keypad.Keys`. The README's "Fade all LEDs by amount" is the allocating `min`/`max` list comprehension timed in § *ulab whole-buffer fades*; it is the slow form, not a pattern to copy. `larger-tricks/` is audio mixers, `vectorio` sprites, MIDI forward, and SD-card WAV players (`audiomixer_demo.py`, `bouncy_balls_vectorio.py`, `midi_forward.py`, and similar). Open a file there only when the task names that kind of program. `synthio` is a different repo, linked from the Audio section.

**Status:** the headings and the BPI-Bit-S2 spot-check were read 2026-11-28. The snippets were not run. `[domain:circuitpython-runtime]` `[family:circuitpython]`.
