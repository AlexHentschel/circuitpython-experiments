# Context — circuitpython-exp16-planetx

**Family**: `circuitpython` · **Repo**: `/Users/alex/Development/VsCode/CircuitPython/2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/` · **Goal note**: `Notes/overall_goal.md`

**Status digest** — current state is § Resumption point. Completed-session narrative is compacted in `SESSION_LOG.md` (through 2026-09-26; recap 2026-09-27; display+buttons audit 2026-09-28).

- **Headline**: first milestone (async 5×5 display + async buttons) confirmed on-device for the 2026-09-13 code (K1/K2/K3). Display verb grid M1–M3 committed (`1416661`, M3 `4c3d644`); human review of `lib/display/` finished 2026-11-20; display audit closed 2026-11-22 (`99f0697`): F1–F4 closed, F5 outside the specification (not a bug), F6 (~75 h duration) is a maintainer comment, not a scheduled fix (the one host xfail expects it). Current API on UID `0740D10F1BE9`: Stages 0–2 confirmed 2026-11-22, Stage 3 (`"loop"` and `"repeat"`) 2026-11-27. Open device work: Stage 4 (light and ring confirmed; motor sign-extend in source, not re-run after Sync Lib), then Stage 5 (polished glyphs). Board `deinit` check: still the 2026-11-18 item. Full earlier text: `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-09)`.
- **Open threads** (as listed before the 2026-12-11 motor work; verbatim in `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-16)`): Stage 4 and Stage 5 scripts; the 2026-09-29 switch lanes and `set_rotation` redraw, built but not run on the board.
- **Board**: UID `0740D10F1BE9`, CircuitPython **10.3.0**. **Brightness floor (authoritative, Alex)**: 0.01 off, 0.02 lowest lit; library default `core.py BRIGHTNESS = 0.20`.

## Scope & goal

Prove a CircuitPython stack on the **BPI-Bit-S2** (ESP32-S2, micro:bit form factor, onboard 5×5 WS2812) can run the **LightTower challenge** as a PoC. Stack to build; LightTower is the demonstration, not production firmware. Library-level code should be upgradable to production with moderate effort.

**First major milestone (interim):**
1. Async LED-matrix library — fork Exp14 `lib/display/` onto 5×5 (brightness cap 20%). **Hardware scope (locked):** square WS2812 / NeoPixel only, max 8 on a side; realistic sizes **5×5** and **8×8**. Charlieplexed matrices out of scope. **5×5 ↔ 8×8 via file replacement and/or localized edits**: geometry/LUT, icons, arrows, font. Not a second library. Exp14: arrows live in `icons.py` beside icons; font is `font_*/` + `_FONT_PATH` in `core.py`.
2. Async button library — onboard A/B (`buttons.OnboardButtons`) and PlanetX C/D (`planetx.PlanetXButtonSensor`).

**Portability (design goal, not a Hardware Abstraction Layer [HAL]):** student-facing LightTower **operations** should survive a later RP2350+8×8 switch. Constructor parameters and config may change in student code and in the library. Spec: exp16 `Notes/student-api-portability.md`. Realistic for display+buttons now; motor/light later as semantic APIs.

**End demonstration:** `/Users/alex/Development/Isana/LightTower-challenge` requirements (`2026-05-15_lighthouse-keeper_requirements_v1.0.md`). Needs more than LED+buttons (servo sweep, light sensor) — later.

## Constraints (Alex, 2026-09-03)

- Experiments human-conducted; agent writes software. Overnight independent iteration is the aim; physical reset of a stuck board is acceptable.
- Host Python: `/Users/alex/Development/PythonVEs/CircuitPython_3.13_VsCode` (Mac/Cursor; pytest).
- Focus: **asynchronous** programming.
- **Target group for student-facing docs (Alex, 2026-12-06):** teenagers, about 12–15. Prior Python experience is mostly self-taught through side-scroller mini-games on PixelPad. They met some structured instruction on language-native commands versus libraries, and on loops and ifs, but with too little repetition, and little dedicated computer-science teaching. Concurrency was entirely handled under the hood, so `await`, tasks and tokens need an introduction. Write for this reader: define a project term where it first appears, use short concrete sentences, name what a pronoun or "each" refers to.
- **What the library docs explain, and what they leave to teaching (Alex, 2026-12-06):** library docstrings are largely stand-alone, so they define project terms where they first appear (cell, pixel, `Token`, "parsing"). They do not explain core language concepts such as `await`. Reasons: a minimal explanation would have to be repeated in many places, and `await` is subtle enough that a short note cannot cover it properly. Docstrings state the rule the student must follow ("write `await` before these calls") and what the call gives back, and leave the concept to lessons. Do not propose adding an `await` primer to a docstring.
- Do not change Alex's working setup without explicit permission. Workspace-level CircuitPythonSync currently still points at Exp14's YD-RP2040 / 10.1.3 — override per-experiment, do not rewrite the shared workspace settings without asking. **Which file is "the shared workspace settings" — corrected 2026-09-13**: the actually-active multi-root workspace for this Cursor session is `~/Development/Cursor Workspaces/circuitpython.code-workspace`, **not** the in-repo `CircuitPy_VSCode.code-workspace` (a separate, similarly-populated-but-not-identical file) — verified via `workspaceStorage`, not assumed by location. See `../../concepts/tooling.md` § *Determining which `.code-workspace` file actually backs a Cursor session*. Re-verify per session if this matters again.
- **Destructive ops hard gate** (persona-wide, Exp16 reminder): never delete/overwrite/rewrite-history without a ledger grant. Protocol: `/Users/alex/Git/rnd-ai-skills/generalized-agent-learnings/destructive-operations.md`. Ledger: `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md`. Always-on stub: `06-destructive-operations.mdc`. Local reminder banners: exp16 `ai-notes/NOTES.md` + `INDEX.md` (gitignored working store).
- **Standing §4 park (confirmed 2026-09-04):** `…/2026-09_Exp16_…/ai-notes/_parked/` — move here instead of delete. Policy `_parked/README.md`; index `_parked/MANIFEST.md`. Deleting parked copies still gated. Exp16 only.
- Working notes: local gitignored `ai-notes/` in the exp16 folder (untracked 2026-09-08). Durable claims: `Notes/` + this persona folder. Chat stays high-level.
- Coarse git commits on working branches when a chunk is done or enters revision. History of *reasoning* → `ai-notes/`, not git messages alone.

## Entry points (links, not copies)

| What | Path |
|------|------|
| Project README (goal, hardware, tests, deploy) | `…/2026-09_Exp16_…/README.md` |
| Host-test redundancy analysis (2026-12-30) | `…/2026-09_Exp16_…/Notes/test-redundancy-analysis.md` |
| Host-test coverage-gap analysis (2026-12-30; tests added the same day) | `…/2026-09_Exp16_…/Notes/test-coverage-gap-analysis.md` |
| Orchestrator overview (2026-12-30): done, open, priorities, human time | `…/2026-09_Exp16_…/Notes/orchestrator-overview.md` |
| L2/L3 execution plan (2026-12-30; applied, committed `f5ecc26`) | `…/2026-09_Exp16_…/Notes/l2-l3-execution-plan.md` |
| L2/L3 board check (after the apply) | `…/2026-09_Exp16_…/Notes/l2-l3-board-check.md` |
| Non-motor library TODOs, including L5 `average_lux(70)` board timing | `…/2026-09_Exp16_…/Notes/library-review-todo.md` |
| GPIO per-wire occupancy (pending) | `…/2026-09_Exp16_…/Notes/gpio-wire-occupancy.md` |
| Goal / working prefs | `…/2026-09_Exp16_…/Notes/overall_goal.md` |
| Goldfinger pinout (CC BY-SA, unmodified) | `…/Notes/bpi_bit_v2_goldfinger.jpg` + `bpi_bit_v2_goldfinger.jpg.license` — silk / marketing; electrical schematic is the next row |
| BPI-Bit-S2 schematic (vendor names **BIT-Lite** / **BIT-V2** / wiki **Bit_Lite**) | Official BananaPi Bit-S2 docs link [BPI-BIT-Lite-Doc `sch/BPI-BIT-Lite-V0.2.pdf`](https://github.com/BPI-STEAM/BPI-BIT-Lite-Doc/blob/main/sch/BPI-BIT-Lite-V0.2.pdf) (repo MIT; README is one line). **This generation (ESP32-S2FN4R2), not** original-bit `BPI-BIT-Hardware`. Title block: `ESP32-S2-BIT Lite` / `BPi-Webduino-Bit`; KiCad `BPI-BIT-Lite-ESP32-S2.sch` + `Sensor.sch`; 25× WS2812B, BTN-A/B, LUM, buzzer, USB-C, goldfinger `BIT-P0`…`P20`. File renamed from `BPI-BIT-V2-V0.2.pdf` (commit `775cf99`, 2022-08-02). Pin-level SoT remains CP `pins.c` + goldfinger JPEG until a schematic net is independently decoded. **Local alternate (may vanish, no `source.txt`):** exp16 `ai-notes/BPI-Bit-S2_Hardware/BPI-BIT-Lite-V0.2.pdf` — blob `ea1335e` size **183103** bytes; last checked **2026-09-14** matches `main`. How-to-check: `GET /repos/BPI-STEAM/BPI-BIT-Lite-Doc/contents/sch/BPI-BIT-Lite-V0.2.pdf` size/sha vs local file; if different, notify Alex (do not silently replace). |
| Board interface photo (CC BY-SA, unmodified; README eye-catcher) | `…/Notes/bpi_bit_v2_interface_en.jpg` + `bpi_bit_v2_interface_en.jpg.license` |
| Button brainstorm (ChatGPT, micro:bit v2 then RP2350) | `…/Notes/Button_chat.md` |
| Alternate button sketch | `…/CodingTutor/mini-project-scatches/button-library.md` |
| Display library under edit | Exp16 `lib/display/core.py` (and the rest of Exp16 `lib/display/`). **Do not open Exp14's `lib/display/core.py` for this work.** Exp14's `…/2026-04_Exp14_…/lib/display/` is the 2026-09 fork origin only. The copies have diverged (verb grid, M2). A bare `lib/display/core.py` in the multi-root workspace is ambiguous and can resolve to the Exp14 file. |
| 5×5 LUT / orientation (formula `index = row + 20 - column * 5`) | `…/2026-02_Exp09_…/lib/display_v0.py`, `lib/microbit.py` |
| Micro:bit 5×5 pictograms (already in Exp09 `Image.*`) | `…/2026-02_Exp09_…/lib/microbit.py` (~line 245+) |
| LightTower requirements | `…/Isana/LightTower-challenge/2026-05-15_lighthouse-keeper_requirements_v1.0.md` |
| Portability spec (student operations across 5×5 → 8×8) | `…/2026-09_Exp16_…/Notes/student-api-portability.md` |
| Strip pattern-string methods plan (`render_pattern` / `show_pattern`) | `…/2026-09_Exp16_…/Notes/strip-pattern-plan.md` |
| Modulo and wrap decisions (D1–D10, with alternatives and board figures) and the T0–T8 test plan for a new board such as the RP2350 | `…/2026-09_Exp16_…/Notes/modulo-and-wrap-decisions.md` |
| ElecFreaks PlanetX / Nezha protocol sources (MicroPython + MakeCode; not CPy) | exp16 `README.md` § *ElecFreaks PlanetX / Nezha — protocol sources* — `PlanetX_MicroPython`, `EF_Produce_MicroPython`, `pxt-PlanetX`, `pxt-nezha2`. **Local snapshot (gitignored, may vanish):** next row. |
| BPI-STEAM predecessor (original **bpi:bit** ESP32 / Webduino) — not CPy, not Bit-S2 pin-compatible | **`../../concepts/led-driving.md`** (shared 5×5 index vs GPIO trap); `../../crossref/BY_TOPIC.md` row *BPI-STEAM predecessor*. Repos: [BPI-BIT-Hardware](https://github.com/BPI-STEAM/BPI-BIT-Hardware), [MicroPython-Samples](https://github.com/BPI-STEAM/MicroPython-Samples) (`microbit/display.py`; do not treat `01.leds/heartbeat.py` as matrix), [BPI-BIT-Webduino](https://github.com/BPI-STEAM/BPI-BIT-Webduino) (firmware hub), [webbit_i18n](https://github.com/BPI-STEAM/webbit_i18n) (`blockly/samples/en/bit-s-02.jpg` = 5×5 heartbeat Blockly demo). **Local `MicroPython-Samples`:** next row. |
| Local vendor snapshots (`source.txt`-pinned) | exp16 `ai-notes/Elecfreaks-Repos/<folder>/` — **GitHub remains canonical**; local is an offline alternate. Folder name is a misnomer: one of three trees is BPI-STEAM, not ElecFreaks. **Not present locally:** `pxt-PlanetX`, `pxt-nezha2`, `BPI-BIT-Hardware`, `BPI-BIT-Webduino`, `webbit_i18n`. **Freshness:** before using a local tree, compare `source.txt` SHA to GitHub default-branch HEAD; if they differ, **notify Alex** (do not silently refresh). Expected stale window: months. Last checked **2026-09-14** — all three matched `master`. Pins: `PlanetX_MicroPython` `268740c` (elecfreaks, 2025-06-07); `EF_Produce_MicroPython` `c0b3a53` (elecfreaks, 2026-03-13); `MicroPython-Samples` `c03ed50` (BPI-STEAM, 2019-09-03). How-to-check: `GET /repos/{owner}/{repo}/commits/master` vs the SHA in that folder's `source.txt`. |
| Vendor-vs-Exp16 unpack (display.py, PlanetX modules) | exp16 `ai-notes/vendor-sources/` (gitignored, may vanish) — start `INDEX.md`. Durable one-liners: `concepts/fonts.md` (BananaPi `CharData` ≠ DAL); CONCLUSIONS light-sensor jack constraint. Not a `lib/` port. |
| PlanetX hardware notes (per element: wiring, pins, levels, source tags, vendor-vs-library differences) | `…/2026-09_Exp16_…/Notes/hardware/README.md` + one file per element (EF05017 button, EF05001 light, EF05015 ring, EF05071 motor) |
| Motor test bench (E0 to E13, two motors on M3/M4, C go / D stop; confirmed on V 1.0.2 & V 1.0.3) | `…/2026-09_Exp16_…/code_stage4c.py` |
| Shared Nezha2 I2C bus, `I2CDevice`, `MotorPort.i2c` / `motor_controller_address` / `in_use` | `…/2026-09_Exp16_…/lib/planetx/ports.py`, `lib/planetx/i2c.py`, `lib/planetx/motor.py`; tests `tests/test_planetx_i2c.py` |
| Nezha V2 motor I2C (durable) | **`../../concepts/nezha.md`** — board-confirmed opcodes, zero-read bug pacing, speed limits, firmware diffs. |
| Working notes (local, gitignored) | `…/2026-09_Exp16_…/ai-notes/` (`INDEX.md`, `NOTES.md`) |
| Cursor syntax completion (firmware / bundle / own `lib/`; `Emojis` / `Arrows`, was `Icons` until 2026-09-25) | Durable: `../../concepts/tooling.md` concept *Cursor syntax completion*. Unpack (may vanish): `ai-persona/ai-notes/circuitpython-syntax-completion/NOTES.md` |
| Frozen on-device test milestones (not copied to board) | `…/2026-09_Exp16_…/code_stage0.py` (Stage 0, `b99152b`); live program is `code.py` |
| Stage 3 test script (current `button_a` / `button_c` API; passed on the board 2026-11-27) | `…/2026-09_Exp16_…/code_stage3.py` — `from buttons import OnboardButtons` + `from planetx import PlanetXButtonSensor` + `gather` of three tasks |
| Ring and strip public-call check (untracked, not yet run on the board) | `…/2026-09_Exp16_…/code_stage4b.py` — `RainbowRing` on J2; active `cpfiles.txt` line since 2026-12-06. Stage 4 (`code_stage4.py`: light, ring, motor) is the earlier combined script. |
| Deploy-to-board scripts (human-run by default; the agent writes only under Alex's per-deployment grants, ledger in `Notes/hardware/EF05071_speed-and-arrival-log.md` § 2) | `…/2026-09_Exp16_…/scripts/sync_files_to_board.py` (manifest files whose bytes differ; `--force` rewrites) + `…/2026-09_Exp16_…/scripts/sync_lib_to_board.py` (filtered `lib/` sync, size+mtime skip); usage in each script's docstring; also runnable as Cursor Run Tasks (`.vscode/tasks.json`, dry-run / real, confirmed by Alex). Map and limits: `../../concepts/tooling.md` § Where the tools live. `cpfiles.txt`: never put a comment on the same line as an active `source -> dest` mapping (own line above instead); it silently corrupts the destination filename. Validation history: `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-09)`. |

**Recorded convention (asked Session 19; re-ask only if policy changes):** park confirmed on-device `code.py` stages as sibling `code_stageN.py`. Replay on the board (optional): comment out the `code.py` manifest line, uncomment `code_stageN.py -> /code.py`, then Copy Files to Board — that overwrites **board** `code.py` only; local `code.py` stays as-is.

## Domain knowledge (central)

- Runtime / allocation → `../../concepts/circuitpython-runtime.md`
- **Which built-in this image has, and short recipes** → same file, § *When to open the support matrix and the tricks catalog* (2026-11-28). Matrix is `en/latest`, not the 10.3.0 tag. BPI-Bit-S2 row that day: `ulab` and `keypad.Keys` present, user `asyncio` absent, `neopixel` frozen. Board check is `help("modules")`. Do not copy the tricks fade listcomp into the display hot path.
- **`@micropython.native` / `.viper`.** Family rule, not an exp16 finding. This library follows it: no decorator, bytecode `mpy-cross`. `../../concepts/circuitpython-runtime.md` § `@micropython.native` and `@micropython.viper`.
- Fonts at small pixel sizes → `../../concepts/fonts.md` (outline fonts fail; 5×5 wants a hand-designed bitmap / MakeCode-style font)
- LED driving (WS2812/NeoPixel output peripheral: RP2→PIO, ESP32→RMT; BananaPi 5×5 index shared, GPIO not) → `../../concepts/led-driving.md`
- **PlanetX / Nezha V2 hardware knowledge belongs to the hardware, not to this project** (Alex, 2026-12-18): the hub
  `../../concepts/planetx-nezha.md` maps it. A new fact about a module, the Nezha board or the BPI-Bit-S2 goes into a concept file (or
  the hub's row for it), with this project as provenance; at exp16 wrap-up, consolidate the hub's exp16-only rows
  (`../../MAINTENANCE_BACKLOG.md` *PlanetX / Nezha V2 knowledge*).
- Nezha V2 smart motors (I2C `0x10`, 8-byte `FF F9` frame) → `../../concepts/nezha.md` (`evidence-supported`, board-confirmed V 1.0.2 & V 1.0.3).

## Resumption point

**2026-12-31 — motor review closed (Alex happy with `motor.py`); committed `5aa4cb3`.** Turn-hang fix B plus C committed in full (the earlier `f88aea4` held a partial `motor.py`). Suite **1669**. Committed `motor.py` `-O3` fingerprint `5e7d9e8`; board runs 43 to 49 tested `81db38e` (only the stall message differs). Next: compile check and board confirmation of the committed tree (exp16 `Notes/motor-review-todo.md` § Status); C32 in the hardware note; P6 `Token.is_expired` wording.

**2026-12-30 — L2/L3 and deinit cleanup committed (`f5ecc26`).** Wrong-port `ValueError`; whole-jack occupancy (S1/S2 bits). `deinit` logs a hardware error, finishes cleanup, and returns. Suite **1653 passed**. **Open:** board check `Notes/l2-l3-board-check.md`; L5 `average_lux(70)`; per-wire API `Notes/gpio-wire-occupancy.md`; L4 token docstring. Persist notes after the commit are uncommitted.

**2026-12-30 (night) — board run 43 on V 1.0.3 passed E15 (40 of 40, no hang); E14 result lost; `_ARRIVAL_SETTLE_MS` 300 and `_NEAR_STOP_MS` 40 (Alex).** Next: run 44 (final library; E15 and E14 again), then stress, small moves, then V 1.0.2. Deployments 43 of 58 used. Alex has the B-cost question (59 to 175 ms). Details: exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md` row 43.

**2026-12-30 (earlier) — turn-hang fix B plus C applied on the host, uncommitted; board runs 43 to 48 pending.** Values as proposed (300 ms, 10 degrees, 60 ms, 500 ms); suite **1669 passed**. Resume at exp16 `Notes/motor-turn-hang-fix-plan.md` (board plan; the code and host-test steps are done) and the decision row D-ZR42 of `Notes/motor-zero-read-fix-plan.md`. Waiting for Alex: stray zero as a blocking flag, deployments beyond 48, the board attached. Run 43 sets `_ARRIVAL_SETTLE_MS` (twice the longest printed settle wait).

**2026-12-30 (night) — pre-release board set: a library bug found, fix decision open.** A `turn` right after an arrived fast short move can
hang (V 1.0.3, run 42: 7 of 40). Resume at exp16 `Notes/motor-turn-hang-fix-plan.md` (implementation plan; Alex chose B plus C, "apply" open) and
`Notes/motor-turn-after-arrival-hang.md` (finding, options, decisions). Board set state and ledger: exp16 `Notes/hardware/EF05071_speed-and-arrival-log.md` (rows 34 to 42; 42 of 48
deployments used). The zero-angle retry stays for the release (Alex). Library on the board compiled to `.mpy`; rig on the V 1.0.3 Nezha.

**2026-12-30: host-test analyses, then safe missing tests added.** Superseded as current tree state by the L2/L3 commit `f5ecc26` above. Analysis suite 1622; after the added tests, 1635. **Release gate (Alex):** library review essentially completed, including `neopixel.py`; stress tests must pass without flags and without additionally discovered risks. Board set ongoing: run 34 stress PASS with 3 stray zeros; run 35 `code_stage4c.py` all PASS on `.mpy`. Orchestrator map: exp16 `Notes/orchestrator-overview.md`.

**2026-12-26 — motor library tentative stable (`a00cd0d`); motor-notes & persona-memory consolidation pass complete (uncommitted).** Board disconnected, rig off (25/30 deployments done on Nezha V 1.0.2 & V 1.0.3; label motors before any further board run).
- **Motor notes role split:** `Notes/motor-review-todo.md` is the one home for open motor work (T9–T11, incl. `start(0)` check, plus deferred per-motor pause & dropping the zero retry per D-ZR37); `Notes/motor-zero-read-fix-plan.md` holds settled decisions (D-ZR1 to D-ZR38); `Notes/archive/motor-zero-read-open-items.md` archived. Non-motor review items: `Notes/library-review-todo.md` (L1–L4).
- **Consistency, indexing & memory cleanup:** C17/digest/plan/T10 aligned to dial check C28; `Notes/hardware/EF05071_smart-brick-motor.md` kept as one cohesive file with a top-of-file `## Index — read selectively`, updated C1–C29 Digest, and 5 `####` topic groups inside `### Conclusions`; `ZERO_READ_BUG.md` shrunk to a current pointer; `CONCLUSIONS.md` motor rows split into concise one-claim rows; `concepts/nezha.md` rewritten to current state; older `CONTEXT.md` and `SESSION_LOG.md` entries moved verbatim to their archive files.
- **Next (Alex leads):** human review & refinement of `lib/planetx/motor.py` (`Notes/motor-review-todo.md` T9–T11) and commit when ready.

Older resumption entries (2026-12-22 and earlier, newest first): `CONTEXT.history.md` — verbatim, read when a thread above points back.
