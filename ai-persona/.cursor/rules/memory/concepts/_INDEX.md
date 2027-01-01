# Concepts — Index (always read at session start)

One line per concept across all evidenced domains. This is the retrieval skeleton (rubric §0: topic → this index → `<domain>.md#concept` → full detail, one hop). Lateral concept↔concept traversal is in `_RELATIONS.md`. Domain knowledge is reshaped from the pre-warm-reset `TECHNICAL.md` (2026-06-14). Add the index line as part of writing the concept, not as a follow-up.

**Graduation rule (D8 = (c))**: each domain starts as one `concepts/<domain>.md` with a `### <concept>` section per concept (one-hop preserved). Split a domain into a folder of per-concept files only when it grows unwieldy or a concept accumulates enough refinement-history/relations to warrant its own file (accumulate-then-split). Seed only domains with ≥1 concrete concept now — do **not** pre-create empty domains.

> **Confirmed 2026-09-08.** Retrieval/placement (this index → domain → concept; deterministic home under the placement gate) held through post-reset additions (`power`, `i2c`, `git` — 15 concepts in new domains; five projects; no recorded wrong-bucket write or no-home finding). See `universal/CHANGELOG.md § 2026-09-08`. Dedicated-root attachment (2026-07-15) is a separate settled decision — not re-opened.

**Long summaries**: lines cut to one line here keep their full text in `_INDEX_DETAIL.md` (on demand, as of 2026-12-09).

## Concepts by domain

### `circuitpython-runtime.md` — `[family:circuitpython]` (RP2040-anchored), `evidence-supported`
- **Topic files** — `circuitpython-runtime-memory.md`, `circuitpython-runtime-asyncio.md`, `circuitpython-runtime-performance.md`, `circuitpython-runtime-language.md` (split 2026-12-09); `circuitpython-runtime-timings.md` (measured board timings) and `circuitpython-runtime-native.md` (`@micropython.native` / `.viper`), split from the performance file 2026-12-16; the hub keeps a stub per moved heading.
- **Heap structure (RP2040 split-heap doubling)** — two-layer TLSF + auto-doubling Python GC heap; non-compacting ⇒ fragmentation, `MemoryError` with free bytes reported.
- **`gc` module surface** — what's present; `gc.threshold()` compiled out (docs stale); `gc.mem_free()` on 10.3.0 returns a byte count (no `-1`) and needs a preceding `gc.collect()`.
- **Keyword-only TypeError wording (10.3.0)** — a missing keyword-only argument can be reported as `function missing required keyword argument '__dir__'`, not the parameter name.
- **Preallocate; mutate in place** — `buf[:] = src` vs concat; `struct.pack_into`.
- **`memoryview`** — zero-copy view + indexed writes; slicing zero-copy `[inferred]` (Verification Queue).
- **`const()`** — parser-folded; leading-underscore hides from globals dict.
- **`@micropython.native` / `.viper`** — `[family:circuitpython]`. 10.3.x `mpy-cross` (same repo as the firmware, not a separate tool) will not ignore these decorators.
- **Name loading: LOAD_FAST vs LOAD_GLOBAL** — bind globals as function-locals in hot loops.
- **`neopixel.NeoPixel` allocation** — one-time transmit buffer and one-time brightness buffer.
- **Import-time vs hot-path allocation** — allocate large items early on a contiguous heap.
- **User-facing `asyncio` vs builtin `_asyncio`** — bundle library + `adafruit_ticks` on CIRCUITPY; `_asyncio` is compiled-in helper; host CPython `asyncio` ≠ device.
- **`asyncio.sleep(0)` still yields once** — not a true no-op (one `await` hands control to the loop once).
- **A wakeup does not collect** — CP 10.3.0 has allocation-threshold GC compiled out.
- **`asyncio.run` from inside a running task raises** — asyncio 3.1.1 `run()` raises `RuntimeError` when `cur_task` is already set.
- **`asyncio.run` returns when its coroutine returns; other tasks are not cancelled** — `run_until_complete` returns on that turn (`if t is main_task`).
- **Scheduler ordering and fairness** — pairing heap ordered by wake-up ms, stable FIFO on ties.
- **Awaitable detection: `async def` objects have `__await__`, plain generators do not** — CP 10.3.0 `objgenerator.c` (`mp_type_coro_instance` adds `__await__`.
- **`hasattr` on a missing name does not allocate** — `mp_load_method_maybe` returns null.
- **`mpy-cross` is CircuitPython’s binary, not PyPI MicroPython** — Adafruit build from the same repo and tag as the firmware.
- **`#` comments and docstrings are absent from `.mpy`** — lexer drops `#` text; `MICROPY_ENABLE_DOC_STRING` is 0, so docstrings and other unused string statements are discarded.
- **Cost of extra / duplicated code: bytes, not cycles** — `.mpy` is copied into the RAM heap at import (frozen code runs in place).
- **A Python call is never inlined on CircuitPython** — each user-function/method call sets up a code state and re-enters the VM. On UID `0740D10F1BE9` (2026-11-16) one extra call was 9.4 µs.
- **On-device bytecode timings (BPI-Bit-S2, CP 10.3.0, 2026-11-16)** — open before editing an exp16 `lib/display/` hot path.
- **ulab 10× fade vs a 25-LED blit (2026-11-28)** — Todbot's 40 ms → 4 ms is a 256-LED numeric fade on RP2040, `show()` excluded.
- **Support matrix and tricks catalog — when to open (2026-11-28)** — Open the board×module matrix when an import might be missing on this image (`ulab`, `wifi`, `keypad`, `asyncio` vs `_asyncio`, frozen `neopixel`).
- **`__slots__` is not implemented on CircuitPython** — silently inert (no error, no `__dict__` savings, no attribute lockdown).
- **`keypad.Keys` lifetime is separate from `EventQueue`** — queue has no back-pointer; hold `Keys` (deinit handle + documented owner).
- **Strip, ring and wait costs (BPI-Bit-S2, CP 10.3.0, 2026-12-10)** — ring `show()` = matrix (1943 µs); a ring frame by window copy 244 µs, 0 B; a single `%` beats a running offset; open before editing the strip's wait or scroll code (`circuitpython-runtime-timings.md`). `evidence-supported`. Full line: `_INDEX_DETAIL.md`.
- **CircuitPython 11.0.1 is slower than 10.3.0 on Python hot paths (2026-12-31)** — 53 of 74 bench rows more than 5 % slower, frame-level +150 to +380 µs; `show()` unchanged; `circuitpython-runtime-timings.md`. `evidence-supported`, one board.
- **`strip()` / `split()` / `isspace()` keep non-ASCII whitespace on the board (2026-12-10)** — U+00A0, U+2003, U+001C stay in the string; CPython strips them. `evidence-supported`; host tests of string cleaning differ from the board.
- **Cancellation and `wait_for` timeouts run `finally` on the board's asyncio (2026-12-10)** — 15/15 cases; `CancelledError`, `TimeoutError`; take-over latency 33 ms with 47 ms wait pieces. `evidence-supported`.
- **`adafruit_ticks.ticks_add` raises `OverflowError` for a delta of 2**28 ms or more (2026-12-10)** — a wait that long raises on the board; a host clock fake that does not raise misreports it. `evidence-supported`.

### `fonts.md` — `[domain:fonts]` `[cross-experiment]`, `evidence-supported`
- **Outline fonts unsuitable at small pixel sizes** — TTF/OTF auto-raster below ~10 px loses Latin stroke topology; use hand-designed bitmap fonts (candidates listed).
- **Glyph coordinate model (metrics y-up, raster y-down)** — why `_glyph_columns`'s `display_row = ascent - height - dy + cy` is correct; verified against `adafruit_bitmap_font/pcf.py`.
- **DAL pendolino3 row-bytes vs column-major** — MakeCode 5×5 font is five row bytes (bit4=left).
- **BananaPi original-bit `CharData` is not DAL pendolino3** — 25-int sequential 0/1 glyphs in `MicroPython-Samples/microbit/display.py`; do not vendor into Exp16.

### `power.md` — `[domain:power]` `[cross-experiment]`, `evidence-supported` (≥2 sources each, verified 2026-06-15)
- **Battery self-discharge = standby floor** — LiPo ~2–5 %/mo room temp (≈165–420 µA-equiv for 6000 mAh).
- **Standby current budgeting** — runtime≈capacity/avg current; sum quiescent contributors + self-discharge floor; anything ≪ floor is noise.
- **Power-domain isolation & powered-off protection (Ioff)** — live signal into an unpowered IC back-powers it via the pin→VDD ESD diode (~Vsig−0.4 V).
- **Power gating & fail-off default** — high-power rails default OFF (active-high EN + pull-down).
- **Fuel gauge MAX17048** — voltage-based ModelGauge (no sense-R/coulomb-count/learn/accumulated-error).
- **COTS indicator-LED standby dominance** (heuristic) — module LEDs often dominate µA budgets; audit/disable first. Anchor: Pololu 2808 on-state ~210 µA/V, LED-dominated.

### `i2c.md` — `[domain:i2c]` `[cross-experiment]`, `evidence-supported` (≥2 authority sources each, verified 2026-06-15)
- **Open-drain / wired-AND** — devices only sink LOW or release high-Z; never drive HIGH (pull-ups make HIGH).
- **Ratiometric logic levels** — VIL=0.3·VDD, VIH=0.7·VDD; VOL≤0.4 V@3 mA → mixed-VDD buses need level translation.
- **Pull-up sizing** — Rp(min)=(VDD−0.4)/3 mA (~1 kΩ@3.3 V).
- **7-bit addressing** — 128 slots, 16 reserved → 112 usable; collisions common → re-strap / mux (TCA9548A) / 2nd bus; 10-bit rare.
- **Clock stretching** — target holds SCL low for flow control; optional, unbounded, not all hosts support it (interop hazard).
- **Back-feeding (ESD-diode)** — bus-high forward-biases a dead device's pin→VDD diode, back-powers it to ~Vbus−0.4 V. Mitigate: pull-ups on the switched rail (free) / series-R (partial) / pulldown …

### `git.md` — `[domain:git]` `[cross-experiment]`, `evidence-supported` (verified 2026-07-15)
- **History rewrite ≠ removal via merged-PR refs** — `filter-repo`+force-push can't touch server-side `refs/pull/*`.
- **Scrub-a-file-from-history recipe** — `clone --mirror` → `git filter-repo --path … --invert-paths` → `push --force --mirror`; re-sync working clones after.
- **`git rm --cached` is all-or-nothing** — aborts (removes nothing) if any pathspec is untracked; `.gitignore` doesn't untrack already-tracked files.

### `led-driving.md` — `[domain:led-driving]` `[cross-experiment]`, `evidence-supported` (seeded 2026-09-12)
- **WS2812/NeoPixel output peripheral is MCU-family-specific (RP2 → PIO; ESP32 → RMT)** — CircuitPython `neopixel_write` uses a PIO state machine on RP2040/RP2350 (`ports/raspberrypi`) vs the RMT peripheral on ESP32-S2/S3 (`ports/espressif`).
- **BananaPi 5×5 WS2812 sequential index is shared; the data GPIO is not** — original bpi:bit (ESP32, GPIO **4**) and Bit-S2 (ESP32-S2, GPIO **18**/`board.NEOPIXEL`) share the `20 15 10 5 0` … `24 19 14 9 4` strip order (`index = row + 20 - …
- **PlanetX RJ11 NeoPixel data wire is the jack's second pin** — J1=P8, J2=P12, J3=P14, J4=P16 (`Port.pins[1]`).

### `tooling.md` — `[domain:tooling]` `[cross-experiment]`, `evidence-supported` (seeded 2026-09-11)
- **Sidecar notes** — `tooling-circuitpythonsync.md`, `tooling-sync-files-to-board.md`, `tooling-sync-lib-to-board.md`, `tooling-4mb-partitions.md` (read from *Where the tools live*).
- **Topic files** — `tooling-cursor.md` (rules discovery, workspace file, syntax completion), `tooling-host-testing.md` (pytest invocation, coverage and mutation check, board-only imports), `tooling-on-device.md` (restart mechanisms, CIRCUITPY deploy hygiene, miniterm port lock) (split 2026-12-16); the hub keeps a stub per moved heading.
- **Where the tools live** — start here for deploy/sync. Which experiment has the extension, which has the exp16 scripts, what the current one supersedes.
- **Espressif 4MB CircuitPython upgrade (TinyUF2 + ROM/esptool)** — three layers (ROM / TinyUF2 ≥0.33 / CircuitPython).
- **Two similarly-named CircuitPython extensions do different jobs** — `padgettholdings.circuitpythonsync` 2.2.2 syncs files.
- **`circuitpythonsync`'s "Copy Files/Libs to Board" only works for `workspaceFolders[0]`** — not multi-root-aware (verified in its own bundled source).
- **`cpfiles.txt` trailing inline comments corrupt destination filenames** — the extension's `split("->")`-then-trim keeps a trailing `# comment` as part of the board name (recurred twice, 2026-09-13).
- **Determining which `.code-workspace` file backs a Cursor session** — check `~/Library/.../Cursor/User/workspaceStorage/*/workspace.json` (most-recently-modified entry), don't assume by in-repo file location.
- **On-device restart/reload mechanisms for CircuitPython test automation** `unverified` — 4 compared (auto-reload-on-write, `supervisor.reload()`, `supervisor.set_next_code_file()` chaining, DTR/RTS hardware reset).
- **Cursor's own `.cursor/rules/` discovery is NOT gated by folder order** in multi-root workspaces (unlike the extension above) — every root is scanned independently.
- **Host-test coverage and mutants** (`evidence-supported`; `coverage` 7.18.1 since 2026-12-30) — branch coverage, or stdlib `trace`; scratch-copy mutants.
- **Host-testing board-only imports (`keypad`/`board`) — lazy import vs conftest stub vs scanner injection** (`unverified`, 2026-11-06, survey only; Blinka unusable in exp16 venv; prior art: MagicMock conftests, circuitpython-mocks, mockro) — see …
- **TinyUF2 4MB partition CSVs** (`tooling-4mb-partitions.md`) — dual-OTA vs no-OTA; `ffat` 960K both; `ota_0` 1408K→2816K. Stream on demand.
- **Enter the UF2 bootloader (`BITS2BOOT`) from the REPL, no buttons** (`evidence-supported`, 2026-12-31) — `microcontroller.on_next_reset(RunMode.UF2)` + `reset()`; a Boot press during Reset lands in the ROM bootloader (no drive); `tooling-on-device.md`.
- **CIRCUITPY deploy hygiene & the 2026-09-13 lib-wipe edge case** — never cancel a board copy mid-flight.
- **`circup` does not pin per-library versions — only whole-bundle snapshots** — `requirements.txt`/`freeze -r` specifiers are cosmetic (stripped.
- **Host-testing many tasks that sleep for different times — a virtual-time event loop** (`evidence-supported`, 2026-12-20) — a shared additive clock makes every task cycle at loop speed; subclass the loop so it jumps to the next timer (`tooling-host-testing.md`).
- **Host pytest invocation (venv binary; collection ignores `.gitignore`)** — this Mac's agent PATH has no `python`; `python -m pytest` fails in an experiment whose root `code.py` shadows the standard-library `code` that `pdb` imports (2026-12-10).
- **Cursor syntax completion for CircuitPython** — member list is Cursor Pyright (`cursorpyright.analysis.extraPaths`), not Pylance and not Cursor Tab.

### `planetx-nezha.md` — `[domain:planetx-nezha]` `[cross-experiment]`, hub (seeded 2026-12-18; consolidation pending)
- **Start here for ElecFreaks PlanetX modules and the Nezha V2 board, in any project** — smart motor (angle, speed, turning, zero reads), rainbow LED ring, buttons, crash and light sensors, RJ11 ports J1–J4 / M1–M4 / IIC bus, micro:bit-format host boards, porting MakeCode / MicroPython drivers. Maps each subject to its concept section or exp16 source.

### `bpi-bit-s2.md` — `[domain:bpi-bit-s2]` `[family:circuitpython]`, `evidence-supported` (seeded 2026-12-18)
- **BPI-Bit-S2 pin map (ESP32-S2)** — edge pin `Pn` = `board.IOn` ≠ GPIO n (P13 = `IO13` = GPIO36; GPIO13 is light sensor `LUM2`); onboard buttons, light/temperature sensors, buzzer, NeoPixel; full table.

### `microbit-compat.md` — `[domain:microbit-compat]`, `evidence-supported` (seeded 2026-12-18)
- **Pin names `P0`–`P20` on micro:bit-format boards and accessories ("goldfinger")** — one standard edge connector; the MCU pin behind a `Pn` differs per board (BPI-Bit-S2: `P13` = `board.IO13` = ESP32 `GPIO36`).

### `nezha.md` — `[domain:nezha]` `[cross-experiment]`, `evidence-supported` (V 1.0.2 & V 1.0.3; 2026-12-26)
- **Nezha Pro connector names** — J1–J4 "GPIO Interface", blue I2C "IIC Interface", M1–M4 "Motor Interface".
- **Smart-motor I2C (`0x10`, `FF F9`)** — confirmed opcodes, shared bus, `0x47`=deg/s, turning sense, IC/UART/USB-C. Exclusive sockets: one device per J1–J4 and M1–M4; IIC jacks share the bus.
- **Zero-read bug & pacing** — same-motor cmd→read kills reads until power cycle; 6-tick (> 3.9 ms) cool-down + lock + counter.
- **Speed limit `0x77`, home & 8 % floor** — one limit (`0x5D` ignores it); count=true angle; V 1.0.2 vs V 1.0.3 shift; run-out after a fast short move (48–182 ms) and its fix.

### `sensors.md` — `[domain:sensors]` `[cross-experiment]`, formula `evidence-supported` / on-device `unverified` (seeded 2026-09-28)
- **PlanetX light sensor lux curve (default 10 AnalogIn samples)** — MakeCode map 0..200 → 0..1600 and 200..1023 → 1600..14000, integer.

### `ai-tooling.md` — `[domain:ai-tooling]` `[meta]`, **seeded 2026-09-15 (anticipatory — human-directed exception to C7)**; evidenced concepts since 2026-10-20
- **Claude Code memory loading** `evidence-supported` (docs, 2026-10-20) — `@path` imports in `CLAUDE.md`/`CLAUDE.local.md` inline disk contents at launch (no copy).
- **Claude Code hook output limit** `evidence-supported` (probe, 2026-12-23) — hook output over ~10,000 chars reaches the model as a 2 KB preview; split into parts < 9 KB; this persona's start hook is ~8 KB.
- **Headless `claude -p`: model aliases and budget** `evidence-supported` (probes, 2026-12-23) — alias `haiku` = Haiku 4.5, pin full IDs; stream-json `rate_limit_event` gives five-hour and seven-day utilization and reset times.
- **Headless tests vs a real install: permissions, local plugins** `evidence-supported` (2026-12-26) — untrusted folders ignore project allow rules; plugin `bin/` on PATH; local marketplace install works with a fresh config folder.
- **Reviewing Claude Code edits in Cursor** `evidence-supported` (docs, 2026-10-20) — no Cursor-style inline review; pre-apply diff only in Manual mode (per-change accept/reject).
- **Claude Diff & Edit** (`dfarkash.claude-edits-scm`) `evidence-supported` (review 2026-11-06) — VS Code add-on: native diffs + per-hunk Keep/Undo of Claude Code edits; security-reviewed, not installed here.
- **Scheduling a continuation of local work** `evidence-supported` (tool contracts + one real limit exhaustion, 2026-12-22) — cloud `/schedule` cannot read local gitignored files; use session-local `CronCreate` (window stays open, fires when idle) with self-guarding continuation prompts; at the usage limit all in-flight sub-agents fail with 429, finished files survive.
- **Cursor agent inline diff** `evidence-supported` (staff forum posts, 2026-10-23) — red/green Keep/Undo is the review overlay on native file-edits, independent of git.
- **Cold-AI retrieval probes: reach saturates** `evidence-supported` (n=2, 2026-09-15 + 2026-12-09) — "key file reached" ceilings out even on a weak model; score answer correctness first, tokens second; vague-subject questions (no project, no exact terms) test discoverability.
- **Memory-maintenance cycle** `evidence-supported` (n=3) — runs the high-assurance persona's method (referenced, not copied); adds size budgets, card + evidence split, two probe arms, section-anchor checks.
- **Staging persona learnings during a maintenance window** `unverified` (n=1) — per-chat entry files pre-routed to the new layout; `ACTIVE` mode read by the hooks; live writers folded in by git diff.
- **Distilling a source corpus into persona rules** `evidence-supported` (n=1, 2026-12-22) — Haiku first pass misreads, a judge per digest catches it; targeted re-read pass converges; fidelity, consistency and cold-AI scenario reviewers find different defect classes; check added text, especially code, against the source.
- **Generated directive index instead of whole-catalog reads** `evidence-supported` (n=1) — session start reads `universal/DIRECTIVES_INDEX.md` and opens matching cards; no regression in 36 probe runs, tokens −10%; read order confirmed 2026-12-16.
- Candidate concepts still `[anticipated]` in `ai-tooling.md` (cold-AI probe harness; harness permissions gotcha; stale expected-reach keys; additive-first structural wins) — discoverability only, not findings. Active workstream: `projects/ai-tooling/`; process discipline: `../../reference/*` + `00-memory-system.mdc`.

## Candidate domains (NOT yet seeded — no concrete concept in evidence)

Per seed-on-evidence (C7): create a domain when its first concrete concept arrives. Remaining unseeded: `display`, `deep-sleep`. Rubric, seeding history and what stays in existing domains: `_INDEX_DETAIL.md § Candidate domains`.


**Seeded since the warm reset:** `i2c`, `power` (2026-06-15), `git` (2026-07-15), `tooling` (2026-09-11), `led-driving` (2026-09-12), `nezha` (2026-09-14), `ai-tooling` (2026-09-15, anticipatory seed at Alex's direction), `sensors` (2026-09-28), `planetx-nezha` (hub), `microbit-compat` and `bpi-bit-s2` (2026-12-18). `fuel-gauge` is folded into `power`; power-measurement devices → `power`, environmental sensors → `sensors`; a device spanning domains lives in its primary domain. Full text: `_INDEX_DETAIL.md § Candidate domains`.
