# CircuitPython runtime — Bytecode, `.mpy` and measured performance

Topic file of `circuitpython-runtime.md` (`[family:circuitpython]`, status per entry). Split from the hub 2026-12-09 with the text unchanged; index lines: `_INDEX.md § circuitpython-runtime`; edges: `_RELATIONS.md` (concept names unchanged).

### `@micropython.native` and `@micropython.viper`
Moved to `circuitpython-runtime-native.md` § `@micropython.native` and `@micropython.viper` (2026-12-16, memory-maintenance cycle 2026-12-16 split; text unchanged).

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

**`.mpy` header (10.3.0 `py/persistentcode.c` / `.h`, still the layout on 11.0.1: its release `mpy-cross` emits v6.3 with the same header, 2026-12-31).** Four bytes: `'C'`, `MPY_VERSION`, arch-and-subversion, small-int bit width. `MPY_VERSION` is 6 and `MPY_SUB_VERSION` is 3 on tags 10.3.0, 10.3.1, 10.3.2, and 11.0.0-alpha.3 (read 2026-11-17). A bytecode file stores arch 0, so byte 2 is 0 and byte 3 is `0x1f` (31). Same prefix as vendored `lib/asyncio/*.mpy`. Do not pass `-msmall-int-bits`; the default is 31, and `header[3] >` the firmware's small-int width raises `ValueError: incompatible .mpy file`.

| Header | Import result |
|---|---|
| First byte `'M'` | `ValueError: MicroPython .mpy file; use CircuitPython mpy-cross` |
| Not `'C'`, or version byte ≠ 6, or small-int bits too wide | `ValueError: incompatible .mpy file` |
| Arch 0 (bytecode) | Sub-version is not checked. One such file loads on every board of that `MPY_VERSION`, Espressif and RP2350 included |
| Arch ≠ 0, and the firmware's own arch is `NONE` (10.3.0, and 10.3.x espressif) | `ValueError: native code in .mpy unsupported` |
| Arch ≠ 0, firmware has a loader but for a different arch | `ValueError: incompatible .mpy arch`. Native sub-version must also equal 3 |

**Native / viper** (`-march`, `-X emit=`) is a different question from bytecode. Decision table: § `@micropython.native` and `@micropython.viper`. `-X emit=native` or `emit=viper` together with `-march` compiles the whole module that way, decorators or not.

**Import names, CircuitPython 11 only** (source read on tag 11.0.0-alpha.3; stated in the 11.0.0 release notes) (`py/builtinimport.c`, gated on `MICROPY_PERSISTENT_CODE_LOAD_NATIVE`). Search order is `foo.py`, then `foo.<arch>.mpy`, then `foo.mpy`. `<arch>` is the firmware's `mpy-cross -march` name (`MPY_FEATURE_ARCH_NAME`), for example `foo.armv7emsp.mpy` or `foo.xtensawin.mpy`. A `.py` wins. No 10.3.x tag has this probe (`builtinimport.c` has zero `MPY_FEATURE_ARCH_NAME` hits on 10.3.0, 10.3.1, 10.3.2). The 11.0.0-alpha.3 troubleshooting page: a `foo.<arch>.mpy` built for another architecture or CircuitPython version raises rather than falling through to `foo.mpy`. Espressif `CIRCUITPY_LOAD_NATIVE ?= 1` is in that alpha (`ports/espressif/mpconfigport.mk`) and absent from 10.3.2. 10.4.0, which announced the espressif loader, was dropped; the next stable is 11.0.0, no date.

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
- **What one call executes** (`py/vm.c`, `py/objfun.c::fun_bc_call`): `MP_BC_LOAD_METHOD` (`mp_load_method` finds the method without creating a bound-method object), `MP_BC_CALL_METHOD`, then `fun_bc_call` decodes the code-state size, allocates the frame (without pystack: `alloca` on the C stack when `state_size <= VM_MAX_STATE_ON_STACK`, else the heap), zeroes it, runs `mp_setup_code_state` (argument binding), and calls `mp_execute_bytecode` recursively; on return it frees a heap frame. `MICROPY_STACKLESS` defaults to 0 in `py/mpconfig.h` and the 10.3.0 espressif `mpconfigport.h` does not override it, so a call recurses the C VM. **CircuitPython 10.3.0 sets `MICROPY_ENABLE_PYSTACK` to 1** (`py/circuitpy_mpconfig.h` line 80; espressif does not override it): `fun_bc_call` then takes the frame from the pystack (`mp_pystack_alloc`, `CIRCUITPY_PYSTACK_SIZE` default 2048 bytes), the `alloca` / heap choice is compiled out, and a plain call does not touch the GC heap. A generator or coroutine (every `async def`) keeps its state in a heap object of `n_state * 4 + n_exc_stack * sizeof(mp_exc_stack_t)` bytes (`py/objgenerator.c`), allocated on every call of the `async def`. `n_state` of any function: `mpy-tool.py -d file.mpy`, field 1 of the `prelude` tuple (`-v` of `mpy-cross` prints nothing in the release build). `evidence-supported`: source read 2026-12-28 on the 10.3.0 tag, not observed on a board.
- **Consequence.** A call is a fixed per-call cost of that setup, paid again for every call regardless of the callee's size. Merging two always-paired helpers removes one such setup per use.
- **Measured 2026-11-16** on UID `0740D10F1BE9` only (§ On-device bytecode timings): one extra Python call was **9.4 µs** (`_ensure_integer_offset` then `_acquire` vs the merged function). A `_write_column` call was **9.5 µs** on a list stand-in and **24 µs** when the body wrote a real `NeoPixel`. A per-cell callback was **4.9 µs** above the inlined conditional. A `xy_to_index` call was **5.9 µs** per pixel above `lut[x_base + y]`.
- **Act.** A docstring may say "saves one method call" and may cite those microseconds with the board and date. Apply the 2026-11-16 compounding rule in § On-device bytecode timings: a local, low-risk rewrite of about 1% of a frame is worth taking. A once-per-frame merge of about 9 µs (0.5% of one `show()`) is already that kind of edit when it does not duplicate a body. Inlining `_write_column` is not: the call is 6.1% of one `show()`, and the edit copies the body at every site.

**Status:** `evidence-supported` for "no inlining" (source read, `10.0.x` branch; 10.3.0 tag not re-read) and for the 2026-11-16 call times on this one board.

### On-device bytecode timings (BPI-Bit-S2, CP 10.3.0, 2026-11-16)
Moved to `circuitpython-runtime-timings.md` § On-device bytecode timings (BPI-Bit-S2, CP 10.3.0, 2026-11-16) (2026-12-16, memory-maintenance cycle 2026-12-16 split; text unchanged).

### Strip, ring and wait costs (BPI-Bit-S2, CP 10.3.0, 2026-12-10)
Moved to `circuitpython-runtime-timings.md` § Strip, ring and wait costs (BPI-Bit-S2, CP 10.3.0, 2026-12-10) (2026-12-16, memory-maintenance cycle 2026-12-16 split; text unchanged).

### ulab whole-buffer fades vs a 25-LED blit (2026-11-28)
Moved to `circuitpython-runtime-timings.md` § ulab whole-buffer fades vs a 25-LED blit (2026-11-28) (2026-12-16, memory-maintenance cycle 2026-12-16 split; text unchanged).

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
