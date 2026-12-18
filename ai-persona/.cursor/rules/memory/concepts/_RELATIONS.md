# Concepts — Relations (typed concept↔concept edge list)

Read on placement (to find where a new concept connects) and on lateral traversal (rubric §0 capability (b): topic → concept → laterally-related concept). Distinct from `crossref/` — this is the concept↔concept axis; `crossref/BY_TOPIC|BY_PATTERN` is the cross-*project* axis. Edges are bidirectional; record once.

**Closed relation vocabulary**: `refines`/`generalizes` · `alternative-to` · `composes-with` · `instantiates`/`abstracts` · `pairs-with` · `conflicts-with` · `contradicts-in-context-X` · `complemented-by`.

Format: `<concept A>  —<relation>—  <concept B>   (note)`

> **2026-12-09**: `circuitpython-runtime` concepts now live in four topic files (`circuitpython-runtime-memory.md`, `circuitpython-runtime-asyncio.md`, `circuitpython-runtime-performance.md`, `circuitpython-runtime-language.md`); edge names below are unchanged and resolve through the hub's stub headings.

## Edges (as of 2026-09-15 — 8 edge-bearing domains: `circuitpython-runtime`, `fonts`, `power`, `i2c`, `git`, `tooling`, `led-driving`, `nezha`; the `[meta]` `ai-tooling` domain, seeded 2026-09-15, has no concepts/edges yet)

- `fonts: outline-fonts-unsuitable`  —complemented-by—  `circuitpython-runtime: memoryview`   (glyph raster access goes through buffer-protocol views / `displayio.Bitmap`).
- `circuitpython-runtime: name loading (LOAD_FAST)`  —composes-with—  `circuitpython-runtime: neopixel allocation`   (both are hot-path render-loop optimizations applied together in `_render_colmajor`).
- `circuitpython-runtime: on-device bytecode timings (BPI-Bit-S2 2026-11-16)`  —composes-with—  `circuitpython-runtime: name loading (LOAD_FAST)`   (the timings measure the local-vs-global and local-vs-attr gaps on UID `0740D10F1BE9`; the opcode mechanism stays in name loading).
- `circuitpython-runtime: on-device bytecode timings (BPI-Bit-S2 2026-11-16)`  —composes-with—  `circuitpython-runtime: neopixel allocation`   (`show()` of 25 pixels is the 1954 µs anchor; allocation of the buffer stays in the NeoPixel concept).
- `circuitpython-runtime: on-device bytecode timings (BPI-Bit-S2 2026-11-16)`  —composes-with—  `circuitpython-runtime: a Python call is never inlined`   (the timings give the per-call microseconds; the no-inlining mechanism stays in the call concept).
- `i2c: back-feeding (ESD-diode)`  —pairs-with—  `power: power-domain isolation & powered-off protection (Ioff)`   (same ESD-diode mechanism; `i2c` = the SDA/SCL-bus instantiation, `power` = the general domain-boundary framing + Ioff part-selection. Read both; neither duplicates the other).
- `i2c: open-drain / wired-AND`  —composes-with—  `power: fuel gauge (MAX17048)`   (the MAX17048 SDA/SCL-low sleep entry is a direct consequence of open-drain line behaviour).
- `i2c: pull-up sizing`  —pairs-with—  `power: standby current budgeting`   (held-low / idle-high pull-up current is a standby-power line item).
- `tooling: Espressif 4MB CircuitPython upgrade`  —composes-with—  `circuitpython-runtime: mpy-cross is CircuitPython’s binary`   (host flash version must match the Adafruit `mpy-cross` / stub pin; exp16 lock = CP 10.3.0).
- `tooling: TinyUF2 4MB partitions`  —refines—  `tooling: Espressif 4MB CircuitPython upgrade`   (CSV rows / arithmetic; stream `tooling-4mb-partitions.md`).
- `tooling: on-device restart/reload (auto-run filenames)`  —composes-with—  `tooling: circuitpythonsync cpfiles.txt mapping`   (a frozen `code_stageN.py` only executes if mapped onto `code.py`/`main.py`/`code.txt`/`main.txt`, or via `supervisor.set_next_code_file`).
- `circuitpython-runtime: asyncio.sleep(0) still yields once`  —refines—  `circuitpython-runtime: user-facing asyncio vs builtin _asyncio`   (same bundle scheduler; the yield-once behavior is a property of `await` itself, applies once the bundle `asyncio` is on-device).
- `circuitpython-runtime: asyncio.run returns without cancelling other tasks`  —pairs-with—  `circuitpython-runtime: asyncio.run from inside a running task raises`   (same `run` / `run_until_complete`; one is the nested call, the other is shutdown when the outer coroutine returns. CPython cancels leftover tasks; the bundle scheduler returns).
- `circuitpython-runtime: scheduler ordering and fairness`  —refines—  `circuitpython-runtime: asyncio.sleep(0) still yields once`   (the busy-spin finding gets its ordering rule: a 0 ms re-queue sits behind every due task; correction: the zero-timeout I/O poll still runs each lap).
- `circuitpython-runtime: scheduler ordering and fairness`  —pairs-with—  `circuitpython-runtime: asyncio.run returns without cancelling other tasks`   (both are `run_until_complete` behavior: what runs next, and what is left unrun when the main task returns).
- `circuitpython-runtime: awaitable detection (__await__ vs send)`  —pairs-with—  `circuitpython-runtime: hasattr on a missing name does not allocate`   (both: what `hasattr(x, "__await__")` means on CP; the first says when it is true, the second what a miss costs).
- `circuitpython-runtime: a wakeup does not collect`  —refines—  `circuitpython-runtime: gc module surface`   (threshold collection compiled out; a sleep/wakeup is not an extra trigger).
- `circuitpython-runtime: a wakeup does not collect`  —composes-with—  `circuitpython-runtime: heap structure (RP2040 split-heap doubling)`   (same non-moving collector on every port, including ESP32-S2: a collection returns holes, it does not slide live objects together).
- `circuitpython-runtime: neopixel allocation`  —composes-with—  `led-driving: WS2812/NeoPixel output peripheral (PIO vs RMT)`   (the allocation concept = the one-time pixel *buffer*; this concept = the hardware peripheral that *clocks that buffer out*. `led-driving` seeded 2026-09-12, discharging the anticipated edge that was here).
- `circuitpython-runtime: keypad.Keys lifetime vs EventQueue`  —pairs-with—  `circuitpython-runtime: neopixel allocation`   (both: keep the hardware object even if Python only uses a derived queue/buffer; dropping the parent is not a documented lifetime).
- `tooling: CIRCUITPY deploy hygiene (lib-wipe edge case)`  —composes-with—  `tooling: on-device restart/reload mechanisms`   (auto-reload fires on every host write to the mounted volume — the reason batched syncs and no-mid-flight-cancels matter; an active serial REPL *suspends* auto-reload, the third incident differentiator).
- `tooling: CIRCUITPY deploy hygiene (lib-wipe edge case)`  —pairs-with—  `tooling: two similarly-named CircuitPython extensions`   (the hygiene rules operationalize that concept's verified extension behavior: unfiltered copy paths + the post-copy full-volume `dot_clean` sweep).
- `bpi-bit-s2: pin map`  —instantiates—  `microbit-compat: Pn edge-connector naming`   (one board's GPIO behind each standard `Pn`)
- `microbit-compat: Pn edge-connector naming`  —composes-with—  `led-driving: PlanetX RJ11 NeoPixel data wire`   (the RJ11 port tables are written in `Pn`; the board maps `Pn` to its own GPIO)
- `planetx-nezha: hub`  —generalizes—  `nezha: V2 smart-motor I2C protocol` / `sensors: PlanetX light sensor lux curve` / `led-driving: PlanetX RJ11 NeoPixel data wire`   (hub, 2026-12-18: the kit-level map; each concept stays in its own domain file)
- `nezha: V2 smart-motor I2C protocol`  —instantiates—  `i2c: 7-bit addressing`   (device at `0x10` on the goldfinger SCL/SDA bus; general bus rules stay in `i2c.md`, this concept is the device command set).
- `led-driving: BananaPi 5×5 sequential index shared`  —pairs-with—  `led-driving: WS2812/NeoPixel output peripheral (PIO vs RMT)`   (same strip geometry across BananaPi bit generations; data pin + MCU peripheral still re-derived per silicon).
- `fonts: BananaPi CharData is not DAL pendolino3`  —alternative-to—  `fonts: DAL pendolino3 row-bytes`   (two 5×5 bitmap encodings; Exp16 uses DAL only).
- `tooling: circup does not pin per-library versions`  —pairs-with—  `circuitpython-runtime: mpy-cross is CircuitPython’s binary`   (both are version-pinning for a *reproducible* on-device deploy: circup pins the library **bundle tag**, mpy-cross pins the **bytecode/firmware** version — think of them together when a fresh checkout must restore the exact same board state).
- `tooling: Cursor syntax completion for CircuitPython`  —pairs-with—  `tooling: circup does not pin per-library versions`   (completion of a bundle library is only as current as the `.py` Sync extracted for that bundle tag; a tag pin that does not match the stub pin completes the wrong API).
- `tooling: Cursor syntax completion for CircuitPython`  —composes-with—  `tooling: two similarly-named CircuitPython extensions`   (Sync writes the extraPaths; `wmerkens` is the VS Code/Pylance path. Copy-to-board `workspaceFolders[0]` is a different bug from the shared extraPaths array).

## Anticipated edges (record when the target concept is seeded — do not pre-create the target)

- `fonts: DAL pendolino3 row-bytes`  —alternative-to—  `fonts: glyph coordinate model`   (5×5 table lookup vs PCF metrics; same `_glyph_columns` hook).
- `fonts: glyph coordinate model`  —pairs-with—  `display: matrix render` (when a `display` domain is seeded; the concept currently lives in `fonts.md`).
- `circuitpython-runtime: preallocate` / `neopixel allocation`  —composes-with—  `led-driving: WS2812 timing` (still anticipated — a *timing/current* concept, distinct from the peripheral concept now seeded; accrues from exp11/13 external-strip work).
