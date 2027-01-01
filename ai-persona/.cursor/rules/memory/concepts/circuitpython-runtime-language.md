# CircuitPython runtime — Language and module gaps

Topic file of `circuitpython-runtime.md` (`[family:circuitpython]`, status per entry). Split from the hub 2026-12-09 with the text unchanged; index lines: `_INDEX.md § circuitpython-runtime`; edges: `_RELATIONS.md` (concept names unchanged).

### Missing keyword-only argument, CircuitPython 10.3.0

A call that omits a required keyword-only parameter can raise `TypeError: function missing required keyword argument '__dir__'`. The quoted name is not the missing parameter. Seen on UID `0740D10F1BE9`, 2026-11-22: `show_icon(HEART)` with no `duration_ms`. Other bad-argument messages in that same run named the parameter (`duration_ms`, `interval_ms`, `start_col`). Detail: `projects/circuitpython-exp16-planetx/CONCLUSIONS.md` Stage 2 part C row.

### `__slots__` is not implemented on CircuitPython — declaring it is silently inert, not an error

Standard Python's `__slots__` (a class-level tuple of allowed instance-attribute names) replaces each instance's `__dict__` with a fixed-size slot layout: memory savings scale with instance count, plus marginally faster attribute access (no dict hash/probe per get/set) — general Python-language behavior, not CircuitPython-specific [general Python semantics; cross-checked against `docs.python.org/3/reference/datamodel.html#slots` and `wiki.python.org/moin/UsingSlots`, 2026-09-13].

**CircuitPython itself does not implement `__slots__`** — confirmed via an open upstream issue: `adafruit/circuitpython#10517` ("support for `__slots__`", opened 2025-07-28, labels `enhancement`/`micropython core`, milestone "Long term", still open as of 2026-09-13). The issue states plainly "CircuitPython does not use `__slots__` within class definitions," and a CircuitPython maintainer (`@dhalbert`) attributes this to upstream MicroPython, citing an unmerged MicroPython PR (`micropython/micropython#3392`) and issue (`micropython/micropython#6070`) [CPy-src (GitHub issue), 2026-09-13].

**Practical consequence**: declaring `__slots__ = (...)` on a class does **not** raise an error on CircuitPython — it's simply not recognized as special, so it becomes an ordinary (unused) class attribute. Every instance still gets a full per-instance `__dict__`; there is no memory saving and no attribute-lockdown (assigning an undeclared name still succeeds, unlike real `__slots__` under CPython, which would raise `AttributeError`). Host **CPython** pytest, by contrast, *does* honor `__slots__` fully — so a test suite passing is not evidence the optimization does anything on the actual board. Any class meant to run identically on both runtimes should not rely on `__slots__` for either its memory-saving or its attribute-lockdown behavior.

**Applied `[project:circuitpython-exp16-planetx]`:** considered for `lib/buttons.py`'s `Buttons` class (2026-09-13, Session 26) — declined for two independent reasons: (1) inert on the actual device per this finding; (2) even under CPython where it *would* work, `Buttons` is constructed exactly once per program run (not "lots of instances"), so the memory-saving case doesn't apply regardless of platform.

**Status:** `evidence-supported` (primary source: the CircuitPython repo's own open issue, not a third-party blog).

**On-board check, CircuitPython 11.0.1 (BPI-Bit-S2, 2026-12-31, `evidence-supported`):** still inert. With `__slots__ = ("a", "b")`: an extra attribute `s.c = 3` is accepted, the instance still has a `__dict__`, `__slots__` is just a class tuple (no member descriptors), memory per instance is equal (37 B with and without), and four attribute reads take 4684 ns against 4676 ns for a plain class (writes 5790 against 5783 ns). No fixed-layout class feature was found in 11.0.1; the bytecode-side levers remain locals, `@micropython.native` and `viper`.

### `keypad.Keys` lifetime is separate from `EventQueue` — hold the scanner

`keypad.Keys` owns `self->events`; `EventQueue` has no back-pointer to `Keys` (`shared-module/keypad/{Keys,EventQueue,__init__}.c`, CP **10.3.0**). Keeping only `keys.events` drops the last Python reference to the scanner.

Scanning still continues on this firmware because `keypad_register_scanner` puts `Keys` on `keypad_scanners_linked_list`, a GC root (`MP_REGISTER_ROOT_POINTER`). `Keys` has no `__del__`; `deinit()` (or context-manager `__exit__`) is explicit. That registry-as-GC-root is an implementation detail, not the documented contract — the docs treat `Keys` as the object you own; `events` is the queue associated with it.

**Act:** keep a Python reference to `Keys` whenever the scanner must stay alive or `deinit()` might be needed later. Same class of hold as keeping a `neopixel.NeoPixel` even if you only write its buffer.

**Applied `[project:circuitpython-exp16-planetx]`:** `lib/buttons.py` `self._keys = keypad.Keys(...)` — unread on purpose; comment on that assignment (2026-09-13).

**Status:** `evidence-supported` (CP 10.3.0 C sources + type definition, not inferred from examples).

### Keypad scan vs `EventQueue.clear` — CP 10.3.0

`EventQueue.overflowed` is read-only (`MP_PROPERTY_GETTER` only, `shared-bindings/keypad/EventQueue.c`). The C setter is not in the Python API. `clear()` sets the flag false and also `ringbuf_clear`s queued events (`shared-module/keypad/EventQueue.c`).

A scan records an event only from `keypad_tick` → `keypad_scan_maybe`, and only when `interval` has elapsed (default 20 ms). `keypad_tick` runs in `supervisor_tick`. On ESP32-S2 that is the `esp_timer` callback (`ports/espressif/supervisor/port.c`, `CONFIG_FREERTOS_UNICORE` calls it directly). That task can preempt the VM between bytecodes. `keypad_scan_maybe` scans once, then sets `next_scan_ticks = now + interval`. A late tick does not emit one event per missed interval. One `Keys` pin passes at most one key to `keypad_eventqueue_record` per scan (`keypad_debounce` returns true once per key per scan). Several events in one stretch require that stretch to last several intervals.

`await` is a separate, larger window: the VM is parked and the timer task runs many scans. Events from an `await` stay in the queue until the next `get()`. `clear()` after that drain does not drop them.

Every bytecode jump also runs `RUN_BACKGROUND_TASKS` (`MICROPY_VM_HOOK_LOOP` in `py/vm.c`, on both paths of `POP_JUMP_IF_*`). That hook is `background_callback_run_all`, not `keypad_tick`. The keypad scan is the timer path above, not this hook.

**Act:** read `overflowed` after each `get()` that returns an event, before its handler, and warn once (a local flag). An overflow leaves a full queue, so the next `get()` returns an event and this check sees it right after the stall. That `get()` freed one slot for the `print`. Call `clear()` only after the drain (`get()` is `None`), with no `print` and no `await` before it. `print` waits on USB and can span many scans; events from that wait stay queued if `print` is after `clear()`. A scan that lands between the empty `get()` and `clear()` can insert one event, and `clear()` drops it. No Python sequence closes that window. The gap bound is time, not CPU speed: about gap ÷ `interval` events, so a gap under 20 ms holds at most one. Only a VM pause (higher-priority task, GC on an allocating call) stretches it. One extra `get()` before `clear()` only trims the gap by one property read and branch (rough guess 5–20 µs, about 1 in 1000–4000 per overflow), so it is not used. Moving the `print` into its own `asyncio.create_task` does not help: `print` is synchronous native code, so it blocks the VM just as long inside a task. The task also runs only at the handler's yield, so the warning comes after the handler and the queue may be full again. Duration of a one-line `print` with a reading host, no host, or a host that opened the port but does not read: `unverified`.

**Applied:** exp16 `lib/buttons.py` `Button.run` overflow path (2026-10-20). On-device timing of the leftover one-event window: `unverified`.

**Status:** mechanism `evidence-supported` (10.3.0 sources named above). Not run on UID `0740D10F1BE9`.

### `strip()`, `split()` and `isspace()` treat only ASCII whitespace — CP 10.3.0, BPI-Bit-S2

On UID `0740D10F1BE9` (2026-12-10) these str methods differ from CPython 3.13 for non-ASCII whitespace. Run: the same 16 expressions on the board (raw REPL) and under CPython, results compared as code-point lists.

| Expression | Board | CPython |
|---|---|---|
| `(U+00A0 + "#").strip()`, `("#" + U+00A0).strip()` | keeps the U+00A0 | strips it |
| `(U+2003 + "#").strip()`, `("#" + U+2003).strip()` | keeps the U+2003 | strips it |
| `("#" + U+00A0 + "#").split()`, same with U+2003 | 3 pieces (`#`, the space, `#`) | 2 pieces (`#`, `#`) |
| `"\x1c#".strip()` (U+001C, a CPython whitespace) | keeps it | strips it |
| `U+00A0.isspace()`, `U+2003.isspace()` | `False` | `True` |
| ASCII space, `\x0b`, `\x0c` (the cases run: `strip()` of space and of `\x0b\x0c`, `split()` on spaces and on `\x0b`, `isspace()` of space and `\x0b`) | same as CPython | |

**Consequence:** text pasted from a document (no-break or em spaces at the ends of a pattern, or between cells) is one extra off cell or one extra character on the board but is ignored on the host. Host tests that assert the CPython behaviour for Unicode spaces (exp16 `test_whitespace_of_any_kind_at_the_ends_is_ignored`) do not describe the board. Keep this in mind for any host test of a string-cleaning function: restrict it to ASCII whitespace, or state that the non-ASCII cases are CPython only.

**Status:** `evidence-supported` (one board run against CPython, nine of sixteen cases differ). The cause in the CircuitPython source was not read. `[domain:circuitpython-runtime]` `[project:circuitpython-exp16-planetx]`. Raw lines: exp16 `ai-notes/2026-12-10_board-measurements/capture_A.log` (A1; local, may vanish).

## Syntax that CPython host tests pass but CircuitPython 10.3.0 rejects (2026-12-21)

- **`await` inside a list comprehension** (`[await m.read() for m in motors]`): `mpy-cross` stops with `SyntaxError: 'await' outside function`.
  Use a plain loop. Caught before deployment by compiling with `mpy-cross`.
- **An f-string nested in an f-string** (`f"{'a' if x else f'b({n})'}"`): `mpy-cross` compiles it, but on the board it raised
  `TypeError: 'str' object isn't callable` at run time. Build the inner text first. Not caught by host tests or `mpy-cross`.

**Status:** `evidence-supported` (one board run each; exp16 `code_stage4h.py`, experiment log `Notes/hardware/EF05071_speed-and-arrival-log.md`,
deployments 15 and 16). `[domain:circuitpython-runtime]` `[project:circuitpython-exp16-planetx]`.
