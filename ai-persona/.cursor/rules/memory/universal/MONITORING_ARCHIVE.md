# Monitoring — archive

Retired `MONITORING.md` entries, moved verbatim with the reason (retention rule: `MONITORING.md § Retention`). Not a session-start read. An entry re-opens by moving it back.

- **Follow-up: font swap for pixel-accurate display on exp14**
  - **Observation**: current `lib/display/font_free_mono_8/font.pcf` is a FreeType auto-rasterization of `FreeMono.ttf` at `PIXEL_SIZE: 8` and renders illegibly on the 8x8 matrix (stroke structure lost at that pixel budget). Rendering code is exonerated — see `working-docs/font-distortion-findings.md`. The issue is well-contained but deferred from the Phase-2 refactor.
  - **Trigger**: Phase 2 or Phase 3 work surfaces text-rendering as needing demonstration-quality output (e.g. on-device verification at P3.6, retrospective demos, documentation screenshots), OR the user requests text to be legible for any demo.
  - **Action on trigger**: swap to a hand-designed bitmap font sized for the matrix (candidates named in `concepts/fonts.md § Outline fonts… unsuitable`: tom-thumb 3x5, scientifica 5x11, bitocra 6x10, creep, spleen, tewi). Drop new PCF into `lib/display/font_<name>/font.pcf`, update `_FONT_PATH` in `core.py`. Verify with `working-docs/font-distortion-probe.py` as A/B reference. No rendering-code change expected.
  - **First observed**: 2026-04-21 (session 6).
  - **Scope**: `[exp14]`.
  - **Retired 2026-12-09 (cycle 2026-12)**: exp14 has had no session since 2026-08-23 (Phase 3 paused at P3.6); the display work moved to exp16, which built its own font path. No recurrence in the relevant domain across many exp16 display sessions. Re-open from here if exp14 Phase 3 resumes.

- **On-device verification: `str.translate(dict)` on CircuitPython for pattern parsing**
  - **Observation**: `_iter_pattern_rows_fast` in `lib/display/core.py` was added to give `Display.render_pattern` a single-allocation hot-path whitespace stripper, replacing `"".join(raw.split())` (which allocates an intermediate list + final string) with `raw.translate(_HOTPATH_WS)` (single string allocation). Verified on CPython for parse correctness; not yet verified on the RP2040 device. Two open questions: (1) does CircuitPython's str.translate accept a dict argument with `None` values for deletion, and (2) does it actually outperform split+join on this workload, or is it merely allocation-fewer-but-cycle-equivalent.
  - **Trigger**: next on-device run that exercises `Display.render_pattern` (Phase 3 smoke run is the natural occasion; any earlier debug or demo session would also do).
  - **Action on trigger**: run a short A/B microbench on-device (`time.monotonic_ns()` around N iterations of each variant on a fixed pattern), record the result. If `str.translate` is unavailable or substantially slower, swap to chained `raw.replace(" ", "").replace("\t", "").replace("\r", "")` (three string allocations, no list, no dict-lookup overhead) — that's the documented fallback. If translate works and benefits, promote a finding to `concepts/circuitpython-runtime.md` documenting the allocation-count comparison with on-device numbers and `[CPy-src]` tag pointing at `py/objstr.c`.
  - **First observed**: 2026-04-25 (session 7 continuation, this entry).
  - **Scope**: `[exp14]` for the immediate code; `[project]` for any `concepts/circuitpython-runtime.md` finding produced.
  - **Retired 2026-12-09 (cycle 2026-12)**: exp14 has had no session since 2026-08-23; the exp16 port of the display library does not use `str.translate` (grep of exp16 `lib/display/core.py`, 2026-12-09). Re-open from here if exp14 resumes and runs `Display.render_pattern` on the board.

- **09 Attempt 4: sub-agent memory/reflection — quality-risk of shallow offload**
  - **Observation**: corpus `09-recursive-learning.md` records an emergent pattern: offloading memory/reflection to a parallel sub-agent removes priority-3 crowding. Endorsed there; **not** a standing "always delegate" rule here. Risk: mechanical filing without genuine reflection.
  - **Trigger**: a session actually delegates memory/reflection/working-style updates to a sub-agent, **or** Alex asks whether that pattern should become a directive.
  - **Action on trigger**: compare the sub-agent's memory edit against what an inline update would have been (specificity, provenance, cold-AI gate). If quality holds, consider promoting an `(experimental)` WS cue. If shallow (checklist compliance, no reason persisted), record as refute and do not promote. Until then, prefer inline updates on lightweight turns (`03-memory-update-triggers.mdc`).
  - **First observed**: 2026-09-07 (corpus ingest; no in-persona incident yet — seeded from corpus Attempt 4).
  - **Scope**: `[universal]` candidate.
  - **Retired 2026-12-09 (cycle 2026-12)**: Not triggered since 2026-09-07 across the ai-tooling sessions of 2026-09-08, 2026-09-15, 2026-09-27 and 2026-10-20 (3+ sessions of active work in the domain). The 2026-12 maintenance cycle used subagents only as read-only retrieval probes, not for memory updates. Re-open from here if a session delegates memory/reflection writes to a subagent.

- **Promotion trigger: MicroPython perf-guidance source-verification pattern**
  - **Observation**: one `docs.micropython.org/reference/speed_python.html` claim (LOAD_FAST vs LOAD_GLOBAL) has been source-verified against CircuitPython's `py/vm.c` + `py/runtime.c` and lives in `concepts/circuitpython-runtime.md` (§ "Name loading: LOAD_FAST vs LOAD_GLOBAL"). Other claims from the same doc — e.g. `const()` folding, buffer-protocol access, viper — have not been verified for this port.
  - **Trigger**: a second `speed_python.html` claim becomes relevant to a hot path in this workspace.
  - **Action on trigger**: source-verify against the CPy source tree (same method: fetch `py/vm.c` + the relevant `py/*.c`, grep for the opcode or function, confirm mechanism), then add a `### concept` to `concepts/circuitpython-runtime.md` (+ a `concepts/_INDEX.md` line) as a sibling to *Name loading: LOAD_FAST vs LOAD_GLOBAL*. Do not treat MicroPython docs as authoritative on this port without the verification step.
  - **First observed**: 2026-04-21 (session 6).
  - **Scope**: `[project]`.
  - **Retired 2026-12-09 (cycle 2026-12)**: Trigger fired and actioned: `const()` and `@micropython.native` / `.viper` (both named above as unverified) now have source-verified concept entries in `concepts/circuitpython-runtime.md` beside *Name loading*. The guard against treating MicroPython docs as authoritative lives on as `CODING_PRINCIPLES.md` *Cross-runtime citations require a grounding note* and `WORKING_STYLE.md` *Name the runtime before treating an import or doc as evidence*.

- **Cold-AI discoverability probes: a strong `auto` navigator saturates raw REACH**
  - **Observation**: the 2026-09-15 paired lifecycle probe (prior `8c4151b` vs candidate final HEAD, Cursor-SDK harness, `--model auto`) HIT the expected target file in **both** arms on every probe — the model globs `reference/` and guesses filenames, so raw "did it open the file" ceilings out and cannot discriminate a discoverability gain. The real signal was route-directness + hub-consultation (`reference/_INDEX.md` used in the candidate arm) + no-regression. Single run (n=1); harness + verdict preserved in-tree at `../projects/ai-tooling/lifecycle-kit/` (`harness/`, `archive/`).
  - **Trigger**: the next cold-AI discoverability/retrieval probe run on this persona (any future maintenance cycle or A/B of a structural change).
  - **Action on trigger**: don't score on raw REACH — pre-register route-directness / hub-consultation / precision controls, or use a weaker navigator model or an unguessable target filename so the metric can actually discriminate. If a second run confirms REACH-saturation as a stable property of strong models, promote this to a harness-design note in `concepts/tooling.md` (or seed the first `concepts/ai-tooling.md` concept) and remove this entry.
  - **First observed**: 2026-09-15 (ai-tooling lifecycle, final paired probe).
  - **Scope**: `[user]` — applies to any cold-AI retrieval measurement in Alex's persona-tooling, not CircuitPython-specific.
  - **Resolved 2026-12-09 (cycle 2026-12)**: second run confirmed it (reach saturated on `haiku` / low as well); promoted to the concept `concepts/ai-tooling.md` § *Cold-AI retrieval probes: "key file reached" saturates; score answer correctness first*.

- **Promotion candidate: body-size threshold for *consolidate duplicated code in a shared function***
  - **Observation**: the consolidation rule (P2.1 audit established it for the previously-shared `_iter_pattern_rows`) has a body-size threshold below which it stops carrying weight, plus an interaction with call-site-profile distinctness. For the `_iter_pattern_rows` case (4 lines of body, two distinct call-site profiles — cold parse-once vs hot parse-per-frame), the right answer turned out to be two specialised functions, not one shared function with a configuration knob. Single incident so far; pattern not yet promoted.
  - **Trigger**: a second incident where the question "extract this duplicate into a shared helper, or keep two specialised copies" comes up on a code shape *other than* a pattern-row generator (e.g. a small render helper, a small validator, a small encoding step). The decision point is: does the body cross the drift-risk threshold, and how distinct are the call-site optimization profiles?
  - **Action on trigger**: log the second incident's resolution against the shape of the code, then if the decision criteria match this one, write a `(experimental)` directive in `CODING_PRINCIPLES.md` covering the threshold and the call-site-distinctness factor. Until then, single-incident — keep here.
  - **First observed**: 2026-04-25 (session 7 continuation, this entry).
  - **Scope**: `[universal]` candidate (the calculation isn't language-specific or experiment-specific — just code-shape-specific).
  - **Retired 2026-12-10**: trigger fired. Second incident: exp16 strip single-row check (`_single_row` / `PixelSequence._one_row`), a small validator; Alex asked for consolidation and it was done. Promoted to the `CODING_PRINCIPLES.md` card *Duplicated rules and checks live in one function…* (evidence entry holds both incidents).

## Full text of compacted live entries

These entries are live in `MONITORING.md` in a compacted form (2026-12-09, cycle 2026-12); the text below is the full entry as it stood then.

- **CIRCUITPY lib tree vanished from the board (host-synced files lost, epoch-zeroed dir entries)**
  - **Observation**: exp16 2026-09-13: board's entire `lib/` tree (~100 KB, 19 files) gone; `lib/`, `.Trashes/`, `.Trash-1000/` empty dirs with **Dec 31 1999 (epoch-zeroed) entry dates**; fresh writes fine. Presented as "board hangs / problems reading the code" — actually `code.py` dying at `import asyncio` with no `lib/` → straight to REPL. **Same-day bracketed repro (S0-S3) exonerated the whole toolchain** (scripts + extension copy + auto-reload + full-volume `dot_clean` sweep: `lib/` invariance held at every step; extension bundle has no reformat code path) — the incident's epoch-empty signature equals a *fresh `erase_filesystem()` format* (S0 calibration), yet nobody ran one before the incident (the parallel chat prescribed it; Alex chose the rm route). Alex's context (11:48): the same workflow — extension Copy Files **with serial terminal attached** — worked all day 2026-09-11/12; the first failure ever appeared immediately after an accidental mid-flight cancel. Cause localized, unproven, to the three incident-only differentiators: the **mid-flight cancelled extension copy** (<10:38), the **host-side mass rm of `lib/`+`code.py`** on the live volume + eject cycles, and/or **serial-attached-during-copy** (contributing-condition candidate; an active serial REPL suspends auto-reload).
  - **Trigger**: any repeat of board-side files vanishing, sync copies erroring mid-run, or epoch-dated (Dec 31 1999) dir entries on a CIRCUITPY volume that had real content — **especially after a cancelled/interrupted extension copy or a host-side mass rm on the live volume**.
  - **Action on trigger**: capture read-only evidence first (inventory + `ls -lT` dates + `df`, before any further write), then clean-slate: Alex runs `import storage; storage.erase_filesystem()` at the REPL (his hands; destructive), then full re-deploy via `scripts/sync_lib_to_board.py` + `scripts/sync_files_to_board.py` (the verified-clean path, repro S1-S2). Check the preceding window for interrupted-copy / host-rm / serial-attached-during-copy events, and whether the Mac has been rebooted since 2026-09-13 (Alex rebooted after the repro — a post-reboot recurrence weakens host-persistent-state causes). **Full resumption path: `concepts/tooling.md` § "CIRCUITPY deploy hygiene" (rules + digest + step-by-step; do not re-run the exonerating repro).**
  - **First observed**: 2026-09-13 (exp16 Session 29; repro + timeline reconstruction same session).
  - **Scope**: `[project:circuitpython-exp16-planetx]` incident; `[cross-experiment]` candidate on a second board/volume.

- **Concurrent-session write race on shared/central memory files**
  - **Observation**: the multi-project layout (M1 + placement gate) makes **per-project** files (`projects/<slug>/*.md`) safe under parallel work — two sessions active on different projects route writes to different folders, no overlap. But **shared/central files** — `universal/{WORKING_STYLE,CODING_PRINCIPLES,MONITORING,CHANGELOG,PATTERNS}.md`, central `SESSION_LOG.md`, `concepts/*`, `crossref/*`, `projects/_INDEX.md` — can be edited by *any* session regardless of active project, and there is no locking or merge protocol. Two agent sessions open at once (e.g. one on Exp14, one on Bamboo-Lamp) editing the same shared file at the same moment is a plain last-write-wins race: one session's edit silently disappears, with no error surfaced to either session or to Alex. Surfaced 2026-07-15 while answering "is the persona set up for parallel projects?" — no incident yet, purely a structural gap identified by inspection.
  - **Trigger**: any session that discovers a shared/central file is missing an edit it made (or believed it made) in a prior turn, especially if Alex reports running multiple Cursor windows/chats concurrently on different projects. Also trips if a `git diff` on the persona repo shows an edit silently reverted or overwritten between two nearby commits/saves with no corresponding memory-write intent.
  - **Action on trigger**: (1) confirm the race via timestamps/git history (did two sessions write the same file within the same short window?); (2) recover the lost edit from the losing session's transcript if still available (`agent-transcripts/`) or from git history if committed; (3) escalate to Alex rather than silently re-applying — he may be running concurrent sessions deliberately and want a real fix (e.g. serialize shared-file writes through a single session, or adopt append-only/section-scoped edits for the highest-contention files) rather than an ad-hoc patch. Do not attempt to design a locking mechanism speculatively before a real incident — the shape of the fix should follow the shape of the actual collision.
  - **First observed**: 2026-07-15 (tooling session 13).
  - **Scope**: `[universal]` — applies to any file-based, multi-session persistent memory system, not specific to this persona or to CircuitPython.

- **Autonomy-envelope granularity: read-only device/serial probes vs. writes, in handoff-prompt autonomy envelopes**
  - **Observation**: the exp16 Session-16→17 handoff prompt's autonomy envelope lumped "interpreting on-device test results (serial output, visual LED behavior)" together as "collaborative, in real time with Alex present." But `scripts/read_serial_log.py` (exp16, built Session 16) was purpose-built for autonomous, non-interactive serial reads (VID auto-detect, bounded duration, never calls `.write()`) — only *visual* LED confirmation is source-grounded as needing Alex physically present. Session 17 never exercised this clause (no device write happened that round), so the ambiguity is theoretical so far, not yet a real friction incident.
  - **Trigger**: a future exp16 (or other project's) handoff-prompt autonomy envelope again collapses "read-only device/serial probe" and "visual/physical confirmation" into one clause, AND a session actually needs the autonomous-read half and the wording gets in the way (hesitates, asks unnecessarily, or over-reaches).
  - **Action on trigger**: split the envelope clause going forward — read-only, non-interactive device/serial probes via a purpose-built script are autonomous by default (same tier as local file edits); anything requiring a human's eyes/hands (visual confirmation, physical board manipulation, any write) stays collaborative/never-autonomous. Add this split as a standing pattern in the `handoff-exec-prompt` skill's autonomy-envelope guidance once it recurs.
  - **First observed**: 2026-09-11 (exp16, retrospective review of Session 16→17 handoff — see `projects/circuitpython-exp16-planetx/SESSION_LOG.md` Session 18; scratch working folder since removed after migration).
  - **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`-scope skill pattern on 2nd occurrence.

- **Banked (not yet needed): on-device restart mechanisms for a future multi-stage autonomous test loop**
  - **Observation**: exp16 Session 19's timing-race incident (one-shot on-device script vs. unpredictable human-message timing) is **resolved** — see `WORKING_STYLE.md § Domain-Specific` (*Diagnostic/test scripts... should loop*, promoted `(experimental)` after a clean first application: two full cycles captured with zero drops/errors on the first attempt post-fix). What remains open, purely for *future* design (Alex explicitly asked to bank this, not act on it now): a capped-autonomous-restart capability for cases the loop trick can't cover (genuine cold-boot/one-shot tests, or a real multi-stage sequential test loop). Full mechanism comparison already written up in `concepts/tooling.md` § *On-device restart/reload mechanisms for CircuitPython test automation* — `supervisor.set_next_code_file(..., reload_on_success=True)` on-device chaining is the leading candidate (zero host-triggered resets); DTR/RTS hardware reset is TRM-confirmed for ESP32-S3's native-USB CDC-ACM, plausible-but-unconfirmed for this board's ESP32-S2.
  - **Trigger**: a future on-device test genuinely needs single-shot/cold-boot behavior, or a real multi-stage autonomous test loop gets designed.
  - **Action on trigger**: start from `concepts/tooling.md`'s mechanism comparison rather than re-deriving it; try `set_next_code_file` chaining first (no new capability/risk); only pursue DTR/RTS hardware reset (with its own S2-specific TRM citation or one explicitly-approved supervised trial) if chaining proves insufficient for the actual need. Do not build capped-restart infrastructure speculatively.
  - **First observed**: 2026-09-11 (exp16 Session 19).
  - **Scope**: `[cross-experiment]` — reusable on any native-USB ESP32-S2/S3 CircuitPython board, not exp16-specific.

- **Chat-only deliverables in no-plan-mode handoff sessions have no durable-retrieval path**
  - **Observation**: exp16 Session 17 (executing a no-plan-mode `/handoff-exec-prompt`) produced a 4-stage LED-matrix test-plan summary as a "Then"-step deliverable, presented to Alex entirely in-chat and deliberately not duplicated into a file (reasonable in isolation — avoids re-listing `README.md`/`lib/display/README.md` API surfaces). `SESSION_LOG.md` records *that* it happened and its shape, not its content — a future cold AI needing "the actual test plan from Session 17" has no file to read. Surfaced during a retrospective plan-refinement-loop pass on the Session-16→17 handoff prompt (scratch working folder, since removed after migration — see `projects/circuitpython-exp16-planetx/SESSION_LOG.md` Session 18), single incident, no recurrence yet.
  - **Trigger**: a future session actually needs the content of a chat-only deliverable from a prior no-plan-mode handoff and it isn't retrievable except via raw transcript.
  - **Action on trigger**: add explicit persistence guidance to `~/.cursor/skills/handoff-exec-prompt/` (SKILL.md output-shape table or `reference.md`) — a "Then"-step deliverable produced during the executing chat should default to a small persisted file (even a pointer-only one) unless it's pure re-derivation of already-documented API surface, in which case a `SESSION_LOG.md` shape-summary is enough. Until triggered, no skill edit — this is one clean, defensible judgment call, not yet a pattern.
  - **First observed**: 2026-09-11 (exp16 Session 17, discovered retrospectively same day).
  - **Scope**: `[user]` candidate (the skill is Alex's own global tool, not project-specific) — held at `[project:circuitpython-exp16-planetx]` incident scope until a second occurrence.

## Live text of entries compacted 2026-12-16

These entries are live in `MONITORING.md` in a shorter form since 2026-12-16 (memory-maintenance cycle 2026-12-16); the text below is each entry as it stood in `MONITORING.md` before that compaction, verbatim. Where an entry was already compacted on 2026-12-09, its original full text is in § Full text of compacted live entries above.

- **Console input ignored while a looping `code.py` ran; a reset plus early Ctrl-C reached the REPL**
  - **Observation**: exp16, UID `0740D10F1BE9`, CP 10.3.0, 2026-12-10: `code.py` (ring test, `while True` inside `asyncio.run`, no interrupt handling, cycle 20 after about 20 minutes) ignored Ctrl-C and Ctrl-D, typed in miniterm and sent by pyserial (3 Ctrl-C bytes). Output kept flowing. Alex pressed the physical reset; a script that waited for the port to vanish and return, then sent Ctrl-C every 0.2 s, got `>>>` after 2 bytes (`KeyboardInterrupt` during the import of `planetx/neopixel.py`). Cause not established.
  - **Trigger**: a board running a looping `code.py` again does not react to Ctrl-C, or an autonomous serial session needs the REPL while such a program runs.
  - **Action on trigger**: do not retry Ctrl-C in a loop. Ask Alex to press reset (close any monitor first), and start a watcher before he does: wait for the serial port to vanish and reappear, then send Ctrl-C every 0.2 s for at most 20 s until `>>>`; report the byte count. Record whether input also fails right after boot. On a second incident, test whether the loop's output rate or the ring writes matter, and add the path to `concepts/tooling.md`; also weigh a looping diagnostic's cost against `WORKING_STYLE.md` *Diagnostic/test scripts … should loop* (a loop with no exit hook can lock out the REPL).
  - **First observed**: 2026-12-10 (exp16 board measurements, Group A). **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[cross-experiment]`.

- **A helper's parameters carried the caller's derivation, so its docstring had to tell a history**
  - **Observation**: exp16 `_write_turned(pixels, n, cells, start, lo, hi, turn)` took the inputs of the caller's reasoning (clip at `start`, then turn), so its docstring explained a two-step history. Alex: it "doesn't describe the history; this is a sub-sequence of `cells` being copied into `pixels` with a specific offset ... the caller makes the conversion". Redesigned as `_write_wrapped(pixels, n, cells, first, last, offset)`: the contract is one operation, the caller converts, the function lost a case (four runs instead of five) and got a shorter docstring.
  - **Trigger**: I write or review a helper whose docstring needs a "first ... then ..." derivation, or whose parameters (`start`, `lo`, `hi`, `turn`) exist only because the caller thought in those terms.
  - **Action on trigger**: state the helper's operation in one sentence; if the parameters do not appear in it, move the conversion to the caller and pass the converted values. On a second incident add a `CODING_PRINCIPLES.md` card (sibling of *A lower-level (building-block) method's docstring says what it does*) and regenerate `DIRECTIVES_INDEX.md`.
  - **First observed**: 2026-12-10, exp16 `scroll_rotate`. **Scope**: `[user]`.

- **Asking permission for a small in-scope edit that costs the human nothing**
  - **Observation**: twice in one review (moving `pixels._cells` ahead of `_acquire()` in the strip; the same fix in `display` for `render_image` / `show_image`) I proposed a small, tested, easily reversed change and ended with "do you want me to…?". Alex answered: "that's a quick change, which can be done by AI autonomously. So cheap in terms of human effort. Please apply." The question cost him a round trip; the change cost him nothing.
  - **Trigger**: I am about to ask whether to apply an edit that is small, inside files already under review, covered by a test I can add, and not outward-facing (no commit, no other experiment's copy).
  - **Action on trigger**: apply it, add the test, report what changed and how to undo it. Still ask for anything outward-facing, destructive, or in another experiment (Alex kept Exp14 out of scope). Promote to `WORKING_STYLE.md` on a second explicit statement from Alex. **Counter-incident (2026-12-10, same review):** a question ("can we ...?", "should we pre-compute ...?", "why risk / invest that?") asks for an answer, not an edit. I changed the code after two such questions (`len(pixels)` for `pixel_count`; a running offset instead of `%`) and Alex reverted both ("I didn't mean change the code"). Apply unasked only a fix Alex's text already calls for (typo, stale name); for a design question answer first, with a measurement if one is cheap.
  - **First observed**: 2026-12-10, Exp16 neopixel review. **Scope**: `[user]`.

- **A helper that needs only data should be a plain function, which also makes it directly testable**
  - **Observation**: Alex asked to detach `_write_pattern` and `_place` (`_write_cells`) from the strip class, taking the pixel buffer and count as inputs and leaving `show()` to the caller; that shows at a glance that the helper cannot touch the token, and it let 33 direct tests run without a strip, token or `neopixel` fake. A stand-in that only supports what the helper may do (item assignment, rejecting negative indexes) caught 17 of 17 mutants.
  - **Trigger**: I write or review a private method that reads only a few `self` attributes, or a test that builds a whole object to reach one helper.
  - **Action on trigger**: propose the plain function with explicit inputs and a strict stand-in test before writing the method; on a second incident add a `CODING_PRINCIPLES.md` card (test design / code structure) and regenerate `DIRECTIVES_INDEX.md`.
  - **First observed**: 2026-12-10, Exp16 neopixel review. **Scope**: `[universal]`.

- **Slice scroll-frame sleeps only if abandoned scrolls pile up**
  - **Observation**: `Image._scroll_image` and `show_string`'s scroll loop each `await asyncio.sleep(interval)` once per column. One awaited scroll is one sleeper; a faster poll only makes that one return sooner. A burst of un-awaited scrolls (`create_task`, not awaited) leaves each expired coroutine asleep until that column ends.
  - **Trigger**: exp16 (or a port of this display library) starts overlapping Tier 2 scrolls without awaiting them, or a caller needs cancel latency shorter than `interval_ms` on a column around 500 ms or more.
  - **Action on trigger**: inline the millisecond `sleep_ms` loop inside those two coroutines (not a new `async def` per column). Slice only when `interval_ms` is longer than the poll. `interval_ms == 0` still `await asyncio.sleep(0)`. Sketch and the single-sleeper reasoning: exp16 `ai-notes/2026-09-27_scroll-sleep-chunking/NOTES.md` (may vanish); chat 2026-09-27.
  - **First observed**: 2026-09-27. Alex asked to keep it as a future optimization. Not implemented.
  - **Scope**: `[project]` (exp16 display; the same two loops if the library is ported).

- **Status-promotion trigger: *When localizing a bug in a pipeline, instrument stages before speculating***
  - **Observation**: directive tagged `[universal]` but currently `(experimental)` — single-incident evidence from the font-distortion investigation (rendering pipeline on CircuitPython). The posture applies to any multi-stage transform (parser, asset pipeline, sensor chain, compile pipeline, request-response flow); the evidence to date is domain-specific.
  - **Trigger**: a second debugging incident where analytical narrowing circles for 2+ exchanges before probes settle it, in a pipeline outside the display/rendering domain.
  - **Action on trigger**: add the second incident to the entry's evidence in `CODING_PRINCIPLES_EVIDENCE.md` (card: `CODING_PRINCIPLES.md § Core Principles`), flip `(experimental)` → `established` per `CATALOG_CONVENTIONS.md § Retention and Evaluation` ("at least two clean applications outside the originating incident"). If the second incident is in a qualitatively different pipeline class (e.g. async event chain vs batch transform), also evaluate whether the directive's phrasing needs generalization.
  - **First observed**: 2026-04-21 (session 6).
  - **Scope**: `[universal]`.

- **Concurrent-session write race on shared/central memory files**
  - **Observation**: per-project files are safe under parallel sessions, but shared/central files (`universal/*`, central `SESSION_LOG.md`, `concepts/*`, `crossref/*`, `projects/_INDEX.md`) have no locking: two sessions editing one at once is a silent last-write-wins race. Structural gap found by inspection 2026-07-15; no incident yet.
  - **Trigger**: a session finds a shared file missing an edit it made, or `git diff` shows an edit silently reverted between nearby saves — especially when Alex runs concurrent chats on different projects.
  - **Action on trigger**: (1) confirm via timestamps / git history; (2) recover the lost edit from the losing session's transcript or from git; (3) escalate to Alex — no silent re-apply, no speculative locking design (the fix follows the actual collision).
  - **First observed**: 2026-07-15 (tooling session 13).
  - **Scope**: `[universal]` — applies to any file-based, multi-session persistent memory system, not specific to this persona or to CircuitPython.
  - **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **Tooling: arXiv (and other hosts) off the Cursor *sandbox* network allowlist; use `full_network` for research downloads**
  - **Observation**: `curl https://arxiv.org/...` 403s inside the default command sandbox ("CONNECT tunnel failed, response 403") even with no elevated perms — arXiv, Springer, etc. are not on the sandbox allowlist. Downloads succeed only with `required_permissions:["full_network"]`. On 2026-07-15 Alex tried to *allow-list arXiv* and asked me to retry; the sandbox still 403'd, i.e. his allowlist attempt did not affect the command sandbox this session. Practical impact: nil (full_network works), but it wastes a round-trip to re-discover each research session.
  - **Trigger**: any future research/download task in this workspace where a source host 403s in the sandbox, OR Alex again reports having allow-listed a host and expects plain sandboxed access to work.
  - **Action on trigger**: skip the sandbox retry — go straight to `required_permissions:["full_network"]` for the download. If Alex specifically wants sandbox-level allowlisting to work (so full_network isn't needed), that's a Cursor settings question (may require restart / a different allowlist mechanism than he tried) — surface it rather than silently working around it. Note: SSRN 403s even *with* full_network (bot-blocks non-browser clients) → needs a manual browser download, not a permissions bump.
  - **First observed**: 2026-07-15 (coding-tutor session 15).
  - **Scope**: `[user]` — applies to any research-download work in Alex's Cursor environment, not specific to coding-tutor.

- **Local tool/agent state (`ai-notes/`, `.kilo/`, `.kilocode/`, IDE-agent dirs): gitignore by default; never `git rm --cached` without a grant**
  - **Observation**: reflex-committed local tool/agent state is a cleanup opportunity, not a template. Two instances resolved on Exp16: `ai-notes/` (untracked 2026-09-09 under grant `G-2026-09-08-1`; durable bits first lifted to `Notes/student-api-portability.md` + persona CONTEXT/CONCLUSIONS) and `.kilo/` (`kilo.jsonc` + nested `.gitignore`; left untracked at `172e5ef`, ignore added 2026-09-11). House default: gitignore at repo root (`**/ai-notes/`, `**/.kilo/`, etc.); folder stays on disk — not experiment source.
  - **Trigger**: a new experiment (or persona folder) is about to commit `ai-notes/`, `.kilo/`, `.kilocode/`, or similar IDE-agent tool state by reflex.
  - **Action on trigger**: gitignore at the work unit (repo-root `**/<dir>/` + experiment `.gitignore`); do **not** copy a prior committed instance as a template; do **not** `git rm --cached` a never-indexed folder, and never `git rm --cached` an indexed one without a fresh grant; do not delete the folder unless Alex asks.
  - **First observed**: 2026-09-08 (`ai-notes/` transitional tracked state) / 2026-09-09 (`.kilo/`). Both instances **closed**; the `[user]` default stands.
  - **Scope**: `[user]`.

- **Autonomy-envelope granularity: read-only device/serial probes vs. writes, in handoff-prompt autonomy envelopes**
  - **Observation**: the exp16 Session 16→17 handoff lumped "interpreting on-device test results (serial output, visual LED behavior)" as collaborative, although `scripts/read_serial_log.py` reads serial autonomously (bounded, never writes); only visual confirmation needs Alex present. Theoretical so far.
  - **Trigger**: a future exp16 (or other project's) handoff-prompt autonomy envelope again collapses "read-only device/serial probe" and "visual/physical confirmation" into one clause, AND a session actually needs the autonomous-read half and the wording gets in the way (hesitates, asks unnecessarily, or over-reaches).
  - **Action on trigger**: split the clause: read-only scripted device/serial probes are autonomous; human eyes/hands and any write stay collaborative; add the split to the `handoff-exec-prompt` skill's autonomy guidance once it recurs.
  - **First observed**: 2026-09-11 (exp16, retrospective review of Session 16→17 handoff — see `projects/circuitpython-exp16-planetx/SESSION_LOG.md` Session 18; scratch working folder since removed after migration).
  - **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`-scope skill pattern on 2nd occurrence.
  - **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **Banked (not yet needed): on-device restart mechanisms for a future multi-stage autonomous test loop**
  - **Observation**: the one-shot timing race is solved by looping scripts (`WORKING_STYLE.md` *Diagnostic/test scripts … should loop*). Banked at Alex's request: capped autonomous restart for cold-boot / one-shot or multi-stage tests. Comparison: `concepts/tooling.md` § *On-device restart/reload mechanisms for CircuitPython test automation*; leading candidate `supervisor.set_next_code_file(..., reload_on_success=True)`; DTR/RTS reset is TRM-confirmed for ESP32-S3 native USB, unconfirmed for this board's ESP32-S2.
  - **Trigger**: a future on-device test genuinely needs single-shot/cold-boot behavior, or a real multi-stage autonomous test loop gets designed.
  - **Action on trigger**: start from that comparison; try `set_next_code_file` chaining first; DTR/RTS only with an S2-specific TRM citation or one explicitly approved supervised trial; build nothing speculatively.
  - **First observed**: 2026-09-11 (exp16 Session 19).
  - **Scope**: `[cross-experiment]` — reusable on any native-USB ESP32-S2/S3 CircuitPython board, not exp16-specific.
  - **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **CIRCUITPY lib tree vanished from the board (host-synced files lost, epoch-zeroed dir entries)**
  - **Observation**: exp16 2026-09-13: the board's whole `lib/` tree (19 files) vanished, leaving empty dirs dated Dec 31 1999 (epoch-zeroed — the signature of a fresh `erase_filesystem()`, which nobody ran); `code.py` then died at `import asyncio`. A same-day bracketed repro (S0–S3) exonerated the toolchain (scripts, extension copy, auto-reload, `dot_clean`). Unproven candidates: a mid-flight cancelled extension copy, a host-side mass rm of `lib/` + `code.py` on the live volume, serial attached during copy.
  - **Trigger**: any repeat of board-side files vanishing, sync copies erroring mid-run, or epoch-dated (Dec 31 1999) dir entries on a CIRCUITPY volume that had real content — **especially after a cancelled/interrupted extension copy or a host-side mass rm on the live volume**.
  - **Action on trigger**: capture read-only evidence first (inventory, `ls -lT` dates, `df`); then Alex runs `import storage; storage.erase_filesystem()` (destructive, his hands) and a full re-deploy via `scripts/sync_lib_to_board.py` + `scripts/sync_files_to_board.py`; check the preceding window for the three candidates and for a Mac reboot since 2026-09-13. Full path: `concepts/tooling.md` § "CIRCUITPY deploy hygiene" (do not re-run the exonerating repro).
  - **First observed**: 2026-09-13 (exp16 Session 29; repro + timeline reconstruction same session).
  - **Scope**: `[project:circuitpython-exp16-planetx]` incident; `[cross-experiment]` candidate on a second board/volume.
  - **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **A fix "verified" on a scratch copy of the user's live files can be contaminated by edits the user already made there**
  - **Observation**: while testing a PDF-text-extraction fix on a copy of one of Alex's LaTeX document folders, the extraction result came from an `accsupp` workaround Alex had already applied in the live files; I credited my new change (`glyphtounicode`) with it and had to retract. A baseline run on the untouched copy would have caught it. Single incident.
  - **Trigger**: the next time a test runs on a copy of files the user may have edited since I last read them, and I attribute a result to my change.
  - **Action on trigger**: before attributing, grep the copy for the mechanism under test and run a baseline with only my change removed; if a second incident occurs, add a one-line "baseline on the copy first" directive to `WORKING_STYLE.md` and remove this entry.
  - **First observed**: 2026-11-03 (LaTeX document session outside this persona's projects, `[project]`-agnostic).
  - **Scope**: `[user]`.

- **Gave an unexplained artifact in the human's own environment a guessed history**
  - **Observation**: inventory of a new dual-boot machine showed two Linux-type partitions I could not explain. I wrote "probably leftovers of an earlier install" into the notes and the reply; Alex had created them on purpose as the planned root and `/home`. Nothing was changed on the strength of the guess.
  - **Trigger**: an unexplained item (partition, file, config, account) turns up in the human's own setup and I am about to describe its origin or purpose.
  - **Action on trigger**: label it "unexplained", ask the human what it is in the same message, and do not write an origin story into persisted notes. If it can wait for a second incident: add a one-line "ask before guessing the purpose of the human's own artifacts" directive to `WORKING_STYLE.md § Judgment & Escalation` and remove this entry.
  - **First observed**: 2026-11-04 (Linux-Dualboot session, `[project]`-agnostic).
  - **Scope**: `[universal]`.

- **After a history rewrite, old commit IDs survive in gitignored notes**
  - **Observation**: after rewriting a branch I updated the old commit IDs only in git-tracked files (`git grep`); the experiment's gitignored `ai-notes/` still named the old review range until Alex asked. A recursive `grep -r` over the repo also returned nothing while `find … | xargs grep -l` found the files (cause not established).
  - **Trigger**: any rewrite, rebase or amend that changes commit IDs which notes or memory cite.
  - **Action on trigger**: build the old-to-new ID map, then search every file under the repo including ignored ones (`find -type f … -print0 | xargs -0 grep -l`, and check the result is non-empty for a known hit) plus the persona memory; update all, report what was updated. Promote to `WORKING_STYLE.md` on a second incident.
  - **First observed**: 2026-11-12 (`display-verb-grid` rewrite).
  - **Scope**: `[universal]`.

- **A date printed beside a figure reads as the event date, even when it is the source's date**
  - **Observation**: a bullet reporting a field-test figure carried the year of the conference slide that printed the figure; in its context it read as the year of the test, which was years earlier. Alex asked where the date came from.
  - **Trigger**: a figure or event in a persisted document carries a date copied from the place it was reported, and the date differs from when the event happened.
  - **Action on trigger**: give the event date, or no date, or word the source date as "reported in <year>"; before writing a figure, check whether its source states when and how it was measured. Promote to `WORKING_STYLE.md § Document Authoring` on a second incident.
  - **First observed**: 2026-10-31 (document review outside this persona's projects).
  - **Scope**: `[universal]`.

- **Chat-only deliverables in no-plan-mode handoff sessions have no durable-retrieval path**
  - **Observation**: exp16 Session 17 (no-plan-mode `/handoff-exec-prompt`) gave a 4-stage LED-matrix test-plan summary only in chat; `SESSION_LOG.md` records its shape, not its content. Single incident.
  - **Trigger**: a future session actually needs the content of a chat-only deliverable from a prior no-plan-mode handoff and it isn't retrievable except via raw transcript.
  - **Action on trigger**: add persistence guidance to `~/.cursor/skills/handoff-exec-prompt/` — a "Then"-step deliverable defaults to a small persisted file unless it re-derives documented API surface; no skill edit until triggered.
  - **First observed**: 2026-09-11 (exp16 Session 17, discovered retrospectively same day).
  - **Scope**: `[user]` candidate (the skill is Alex's own global tool, not project-specific) — held at `[project:circuitpython-exp16-planetx]` incident scope until a second occurrence.
  - **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **The size-budget guard is automatic only in Claude Code**
  - **Observation**: the regrowth guard (`00-memory-system.mdc § Maintenance` item 7) runs `check_budgets.py` from the Claude Code SessionStart hook; Cursor has no such hook, so in Cursor it rests on the M5 health-check sentence alone. Before the budgets existed, six of the seven session-start reads had grown past them (cycle 2026-12 baseline).
  - **Trigger**: a session (either host) finds an always-read file over its budget that no earlier session reported, or the hook warning repeats across sessions with no backlog entry.
  - **Action on trigger**: add a Cursor-side check (e.g. an always-on rule line that runs `check_budgets.py` at session start) or move the budget check into the `memory-light` skill; record the miss in `MAINTENANCE_BACKLOG.md`.
  - **First observed**: 2026-12-09 (cycle 2026-12, I6).
  - **Scope**: `[user]`.

- **A requested plan stayed in chat and gitignored notes; Alex asked for it "written up as a plan"**
  - **Observation**: exp16 keeps design plans as `Notes/<topic>-plan.md` in the repo (`scroll-direction-plan.md`,
    `strip-pattern-plan.md`). A plan answered only in chat plus `ai-notes/` prompted "Please make sure this is written up as a plan."
  - **Trigger**: Alex asks for a plan or a scope/impact analysis of a code change in any experiment.
  - **Action on trigger**: write the plan to that experiment's `Notes/<topic>-plan.md` (self-contained, current state,
    decisions table) in the same turn and summarize it in chat; keep decision history in `ai-notes/`. On a second incident, add a
    `WORKING_STYLE.md § Workflow & Artifacts` row and remove this entry.
  - **First observed**: 2026-12-10 (exp16 strip `render_pattern`).
  - **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`.
