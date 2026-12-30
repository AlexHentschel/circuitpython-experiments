# CircuitPython runtime — Memory and allocation

Topic file of `circuitpython-runtime.md` (`[family:circuitpython]`, status per entry). Split from the hub 2026-12-09 with the text unchanged; index lines: `_INDEX.md § circuitpython-runtime`; edges: `_RELATIONS.md` (concept names unchanged).

### Heap structure on RP2040

Two-layer architecture [CPy-src, `ports/raspberrypi/supervisor/port.c`, 2026-04-20]:

1. **Outer allocator**: TLSF (`lib/tlsf/`) carved out of the SRAM region between `_ld_cp_dynamic_mem_start` and the stack limit. Called via `port_malloc` / `port_free`.
2. **Python GC heap**: split auto-grow, controlled by `MICROPY_GC_SPLIT_HEAP (1)` and `MICROPY_GC_SPLIT_HEAP_AUTO (1)` in `py/circuitpy_mpconfig.h` [CPy-src, 2026-04-20]. Starts at `CIRCUITPY_HEAP_START_SIZE` = 8 KB and **doubles** into TLSF until doubling fails, at which point it grows into the largest contiguous free block. Comment in source: "The VM heap starts at this size and doubles in size as needed until it runs out of memory in the outer heap."

RP2040-specific fixed overheads [CPy-src, `ports/raspberrypi/mpconfigport.h` + `circuitpy_mpconfig.h`, 2026-04-20]: 24 KB default stack (`CIRCUITPY_DEFAULT_STACK_SIZE`) + 1 KB exception stack + 2 KB pystack (`CIRCUITPY_PYSTACK_SIZE`, with `MICROPY_ENABLE_PYSTACK (1)`). Board-specific heap-free baseline on YD-RP2040 must be measured on-device — no single source gives a static figure [on-device-experiment, pending].

### `gc` module surface on CircuitPython

Present: `gc.enable()`, `gc.disable()`, `gc.isenabled()`, `gc.collect()`, `gc.mem_alloc()`, `gc.mem_free()` [CPy-src, `py/modgc.c`, 2026-04-20].

**Absent at runtime despite being listed on `docs.circuitpython.org/en/stable/docs/library/gc.html`**: `gc.threshold()`. The binding in `py/modgc.c` is wrapped in `#if MICROPY_GC_ALLOC_THRESHOLD`, and `py/circuitpy_mpconfig.h` sets `MICROPY_GC_ALLOC_THRESHOLD (0)` — so the function is compiled out of shipped CircuitPython builds. Calling `gc.threshold(...)` raises `AttributeError` at runtime [CPy-src, `py/modgc.c` + `py/circuitpy_mpconfig.h`, 2026-04-20]. The docs page is stale for this function; trust the source. Do not plan tuning around `gc.threshold()` on CircuitPython.

`gc.mem_free()` in CircuitPython 10.3.0 (`py/modgc.c`) returns `info.free + info.max_new_split` because `MICROPY_GC_SPLIT_HEAP_AUTO` is on. There is no `-1` branch. The library doc still says "or -1 if this amount is not known"; that sentence is wider than this build. `gc.threshold()` is the documented call that uses `-1`, and it is compiled out (see above).

`gc.mem_free()` reports only fully-free bytes after the last sweep, plus the split-heap headroom above. Stale phantom references (objects still pinned by locals, closures, or unbound attributes) still count as live until the next `gc.collect()`, so measurements are meaningless without an explicit `gc.collect()` immediately before reading [Adafruit-learn, "Measuring memory use", 2026-04-20].

### Preallocate; mutate in place

The CircuitPython Design Guide is first-party on this point: "prefer bytearray buffers that are created in `__init__` and used throughout the object", and "use `struct.pack_into` instead of `struct.pack`" [CPy-docs, Design Guide §"Avoid allocations in drivers", 2026-04-20]. "Advanced programmers: allocate a large memory buffer early in the life of your code and reuse the same memory buffer through your program" [Adafruit-learn, "Reducing memory fragmentation", 2026-04-20].

Concretely, for a same-sized `bytearray`, `buf[:] = src` writes into the existing heap block while `buf = a + b` allocates a new one — this is general Python semantics rather than a CPy-specific documented claim [inferred]. The Design Guide's preallocation recommendation is what is CPy-first-party; the specific `buf[:] = src` vs. concat contrast derives from language semantics.

A function-local list is still a GC-heap object. `snap = [OFF] * n` inside a function allocates the list header and its pointer slots on the GC heap; the local name is one reference in the Python frame (the pystack when `MICROPY_ENABLE_PYSTACK` is on). CircuitPython has no stack allocation for Python containers. `[inferred]` for the pystack half; the heap half is now source-checked below.

**In-range index store does not allocate list storage** (`evidence-supported`, CircuitPython 10.3.0 `py/objlist.c` `mp_obj_list_store`, 2026-09-29). `lst[i] = value` with `i` inside `len` is `self->items[i] = value` — one pointer write. No `m_malloc` / `m_renew` / `mp_obj_new_*` on that path. The value is whatever the right-hand side already produced. Slice assignment that grows past `alloc`, and `append` when `len >= alloc`, do call `m_renew` (append doubles `alloc`).

Applied `[project:circuitpython-exp16-planetx]`: `Display._frame` (`[OFF] * NUM_PIXELS`, 25 slots) is created in `__init__`. `set_rotation`'s `snap[i] = pixels[...]` does not grow that list. It does allocate: each `pixels[k]` is `PixelBuf.get_pixel`, which returns `mp_obj_new_tuple` (10.3.0 `shared-module/adafruit_pixelbuf/PixelBuf.c` `common_hal_adafruit_pixelbuf_pixelbuf_get_pixel`; tuple body is `mp_obj_malloc_var` in `py/objtuple.c`). The NeoPixel buffer holds bytes, not color tuples. One `set_rotation` therefore builds 25 new 3-tuples. A list created inside `set_rotation` would add one more heap block per call on top of those tuples.

A packed RGB int (`(r << 16) | (g << 8) | b`, max `0xFFFFFF`) fits a small int on this 32-bit port, so the int itself is not a heap object. `PixelBuf.__setitem__` accepts that int and writes bytes (`pixelbuf_parse_color`'s int branch). There is no packed-int read: `__getitem__` always returns a new tuple. Alex, 2026-09-29: do not keep a parallel logical buffer updated on every render so rotation can skip those tuples — rotation is the rare call. Pack once where a tuple enters a loop; store ints in `_frame` after the unavoidable read. The 25 tuples stay on `set_rotation` / `get_pixel`. Packing does not notably speed the non-rotation path: a render already passes one shared tuple into `pixels[i] = color` (no per-pixel alloc). The int form only swaps `pixelbuf_parse_color`'s tuple-slot reads for three shifts, 25 times, beside the Python loop and `show()`.

**A tuple is always a GC-heap object; two plain locals avoid it** (`[domain:circuitpython]`, `evidence-supported` from the shared VM source `py/objtuple.c` `mp_obj_new_tuple`, which allocates on the heap except for the empty tuple; the 10.3.0 tag was not re-read, bytecode not checked with `mpy-cross`). The pystack holds call frames and local state, not objects, so `before = (now, count)` allocates about 16 bytes at every execution. Applied `[project:circuitpython-exp16-planetx]` (2026-12-29, `PlanetXSmartMotor._wait_turned`, `_read_until_still`): `last_ticks` and `last_count` as two locals, and `a = x` / `b = y` as two statements; whether the compiler turns `a, b = x, y` into a rotate with no tuple was not checked. Small ints (below 2**30, for example a tick count masked to 29 bits) are not heap objects. Per poll the loop still allocates the coroutine objects of the read and of `asyncio.sleep_ms`, which are larger, so the tuple is the smallest of about five. A constant tuple in a membership test (`x in (A, B, C)` with `const()` names) may be built at run time too; whether the 10.3.0 compiler folds it into a constant was not checked, so `PlanetXSmartMotor.turn` and `go_to` (2026-12-30) compare with `!=` chains; the cost is one tuple per call, not per poll.

### `memoryview`

`MICROPY_PY_BUILTINS_MEMORYVIEW (1)` is enabled [CPy-src, `py/circuitpy_mpconfig.h`, 2026-04-20]. Construction of `memoryview(bytearray(...))` is zero-copy and indexed writes through a `memoryview` propagate to the backing `bytearray`. For `displayio.Bitmap` specifically, the buffer-protocol view is documented as direct only when bit-depth ∈ {8, 16, 32} and row-bytes are a multiple of 4 [CPy-docs, `shared-bindings/displayio/Bitmap`, 2026-04-20].

`memoryview` *slicing* (`mv[a:b]`) is widely believed to be zero-copy on both runtimes, but there is no CircuitPython-specific docs statement confirming this; the behavior is inherited from MicroPython's `py/objarray.c` [inferred]. Treat as zero-copy at the read-end, but verify with on-device `gc.mem_free()` deltas before relying on it in a hot loop. See "Known gaps" below.

### `const()`

`micropython.const(expr)` is **parser-recognized**, folded at bytecode compile time. Enabled on CPy by `MICROPY_COMP_CONST (1)` + `MICROPY_COMP_MODULE_CONST (1)` [CPy-src, `py/circuitpy_mpconfig.h`, 2026-04-20]. A leading underscore makes the constant hidden from the module's global dict, so it takes no runtime dict slot [CPy-docs, `shared-bindings/micropython`, 2026-04-20]. Design Guide rules: "Always use via an import", "Limit use to global (module level) variables only", "Only used when the user will not need access to variable and prefix name with a leading underscore" [CPy-docs, Design Guide §"Use of MicroPython const()", 2026-04-20].

**An underscore `const` cannot be imported on the board (2026-12-28).** Because the name is not in the module's dict, `from module import _NAME` raises `ImportError` on CircuitPython, while host tests pass: the host stand-in for `const` returns the value and the name exists as a normal global. Seen in exp16 board run 32 (a bench script importing `_`-prefixed constants of `lib/planetx/motor.py`; no motor moved). `evidence-supported` (one run). Act: a script or test that needs such a value defines its own copy or imports a public name; a host test cannot catch this unless it checks for `_`-prefixed imports.

**A plain `NAME = 2` is not folded (2026-10-20).** `mpy-cross` substitutes the value only for `micropython.const`. After compile, three forms:

| Source | Bytecode at each use | Runtime |
|---|---|---|
| `_STATE_DEINIT = 2` | `LOAD_GLOBAL` of the name | one globals-dict lookup per compare |
| `self._state == 2` | `LOAD_CONST` of the small int | no name lookup |
| `_STATE_DEINIT = const(2)` | same `LOAD_CONST` as writing `2` | no name lookup; a leading underscore also omits the name from the module dict |

`const(2)` is more efficient than the plain assignment. It is not more efficient than the literal. It is that literal, and the source still has the name.

**Scale, exp16 `Button.run`.** The loop compares `_state` once per 10 ms empty wake and a few times per delivered event. One `LOAD_GLOBAL` against a 10 ms `sleep_ms` does not move the ~5 ms average wait after an event is queued. Mechanism `evidence-supported`. A 25-add loop on UID `0740D10F1BE9` (2026-11-16, § On-device bytecode timings) did not separate `const` from a plain module int (83.4 vs 83.2 µs). A local copy of that int was 6.3 µs faster per 25 adds. The fold is still the compile-time mechanism above; that loop did not show a run-time gap between the const name and the plain global.

### `neopixel.NeoPixel` allocation behavior

`neopixel.NeoPixel` subclasses `adafruit_pixelbuf.PixelBuf`. In the pure-Python fallback (`adafruit_pypixelbuf`), `__init__` allocates `bytearray(bpp * n)` once and stores it in `self._post_brightness_buffer`; `show()` calls `_transmit(self._post_brightness_buffer)` with no per-call allocation [CPy-lib, `adafruit_pypixelbuf.py`, 2026-04-20]. NeoPixel's `_transmit` invokes the native `neopixel_write(self.pin, buffer)` [CPy-lib, `neopixel.py`, 2026-04-20]. If `brightness < 1.0`, a second `bytearray(self._post_brightness_buffer)` is allocated once on first setter access — one-shot, not per-frame.

Native C checked 2026-09-29 on the 10.3.0 tag at `shared-module/adafruit_pixelbuf/PixelBuf.c` (the old `_pixelbuf` path is gone). `construct` allocates the transmit `bytearray` once. `set_brightness` below 1.0 allocates `pre_brightness_buffer` once via `m_malloc_without_collect`. `show()` passes that existing buffer to `_transmit`. This closes the "native C not retrieved" gap for those three. `get_pixel` is the path that still allocates every call — see the next paragraph.

`PixelBuf.__getitem__` allocates one tuple per read. CircuitPython 10.3.0 `common_hal_adafruit_pixelbuf_pixelbuf_get_pixel` (`shared-module/adafruit_pixelbuf/PixelBuf.c`) fills a stack array of small ints from the byte buffer, then `return mp_obj_new_tuple(bpp, elems)`. NeoPixel bpp is 3, so each `pixels[i]` is a fresh 3-tuple. The channel values are `MP_OBJ_NEW_SMALL_INT` (not heap objects). `__setitem__` parses that tuple and writes bytes into the existing buffer (`pixelbuf_set_pixel_color`); it does not allocate another tuple. `auto_write` False skips `show()` on that store. Iterating `for p in pixels:` pays the same per-element tuple. Timed cost of reads versus stores in a ring frame loop: `circuitpython-runtime-performance.md` § Strip, ring and wait costs (2026-12-10). Confirmed 2026-09-29; the earlier "inferred" tag on this sentence is superseded. Exp16 `set_rotation` pays 25 of these tuples per call — see § Preallocate.

### `hasattr` on a missing name does not allocate

`hasattr` (CircuitPython 10.3.0 `py/modbuiltins.c`) calls `mp_load_method_protected` (`py/runtime.c`), which calls `mp_load_method_maybe`. A missing name leaves `dest[0] == NULL`. It does not call the raising `mp_load_method`, so the usual miss does not build an `AttributeError`. `nlr_push` / `nlr_pop` still wrap the lookup. `NoneType` (`py/objnone.c`) has no attribute slot and no locals dict, so `hasattr(None, "__await__")` is that miss: a type-pointer check, then false. The name `"__await__"` is a compiled qstr. `True` / `False` are singletons. Applied: exp16 `Button._on_event` once per event. Not timed on UID `0740D10F1BE9`.

**Status:** `evidence-supported` for the control flow (10.3.0 tag, read 2026-09-28). Duration `unverified`.

### Import-time vs. hot-path allocation

"Allocate large items early while memory space is relatively wide open" [Adafruit-learn, "Reducing memory fragmentation", 2026-04-20]. Allocating, e.g., 48 `Image` wrapper objects at import time produces one burst on a still-contiguous heap. Allocating them lazily scatters small blocks between later runtime allocations and is the textbook path to fragmentation. As a minor but often-believed myth: `from foo import bar` does NOT save RAM versus `import foo` — the whole module is loaded either way [Adafruit-learn, "Optimizing memory use: Importing Libraries", 2026-04-20].
