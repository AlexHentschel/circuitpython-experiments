# Monitoring

Last updated: 2026-12-20. Retired entries and the full text of compacted entries: `MONITORING_ARCHIVE.md`.

## Purpose

Short, cross-session register of *observations I want to act differently on if they recur*. Solves a specific gap in the stateless-retrieval memory architecture: a directive saying "watch for the next occurrence of X and then do Y" has no triggering mechanism — recurrence detection is not a primitive. Writing the observation down here creates an explicit, re-retrievable trigger.

What goes here and what does not (scope-lift candidates, promotion triggers, meta-patterns; not open questions, verification items, confirmed directives or scratch): `CATALOG_CONVENTIONS.md § MONITORING.md register`.

## Entry schema

Bullet-per-entry. Keep each entry to 2–4 lines (about 900 B); fuller text goes verbatim to `MONITORING_ARCHIVE.md` with a **Full entry** pointer. Fields:

- **Observation** (one phrase).
- **Trigger** — the kind of recurrence that would warrant action.
- **Action on trigger** — concrete: where the next incident should route (file + section + shape of edit).
- **First observed** — date + session number.
- **Scope** — `[universal]` / `[user]` / `[project]` / `[task]` per the usual memory scope tags.

## Retention

- **Lifecycle**: recurrence → action on trigger → remove entry from this file (the action handles it). If trigger never fires and the observation becomes stale (no recurrence in 3+ sessions of active work in the relevant domain), re-evaluate: either delete with note, or promote to a regular directive on the thinking "pattern is real even without a second incident."
- **No silent drops**: per `CATALOG_CONVENTIONS.md § Retention and Evaluation`, removals or promotions go through a stated reason and a `CHANGELOG.md` entry if structural.
- **Cross-reference on promotion**: when an entry graduates to a full directive / `concepts/<domain>.md` entry / `projects/<slug>/CONCLUSIONS.md` finding, cite this file as the original observation site in the promoted entry's Notes column so the provenance chain is preserved.

## Entries

- **Started an actuator run on an ambiguous "board is back" message; the human was still setting up**
  - **Observation**: coding-tutor CP 11 board phase, 2026-12-31: I had asked for an explicit "ready" before a motor bench; Alex wrote "board is now back - you can touch it again" (about the earlier pause); I deployed the bench. Alex: "pause - still need to set up the experiment". The Nezha did not answer (I/O error), so nothing moved; later the bench as `code.py` started by itself on his replug.
  - **Trigger**: a hardware run that moves something (motors, servos) is about to start and the last human message is not the explicit "ready" I asked for, or a board is about to be handed back with an actuator program as `code.py`.
  - **Action on trigger**: wait for the literal "ready"; leave the idle stub as `code.py` whenever the human handles wiring; second incident: a card in `WORKING_STYLE.md § Workflow & Artifacts` (sibling of *Before a hardware run whose result may hinge on what the human can see*), regenerate `DIRECTIVES_INDEX.md`.
  - **First observed**: 2026-12-31. **Scope**: `[user]`.

- **Console input ignored while a looping `code.py` ran; a reset plus early Ctrl-C reached the REPL**
  - **Observation**: exp16 (UID `0740D10F1BE9`, CP 10.3.0), 2026-12-10: a `while True` ring test under `asyncio.run` ignored Ctrl-C and Ctrl-D (miniterm and pyserial). After a physical reset, Ctrl-C every 0.2 s reached `>>>` after 2 bytes. Cause not established.
  - **Trigger**: a looping `code.py` again ignores Ctrl-C, or an autonomous serial session needs the REPL while one runs.
  - **Action on trigger**: no Ctrl-C retry loop. Ask Alex to press reset (monitor closed) with a watcher already running: wait for the serial port to vanish and reappear, then send Ctrl-C every 0.2 s for at most 20 s until `>>>`; report the byte count and whether input also fails right after boot. Second incident: test whether output rate or ring writes matter, add the path to `concepts/tooling.md`, weigh it against `WORKING_STYLE.md` *Diagnostic/test scripts … should loop*.
  - **First observed**: 2026-12-10 (exp16 board measurements, Group A). **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[cross-experiment]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **A helper's parameters carried the caller's derivation, so its docstring had to tell a history**
  - **Observation**: exp16 `_write_turned(pixels, n, cells, start, lo, hi, turn)` took the caller's reasoning as parameters and needed a two-step docstring; Alex: the caller makes the conversion. Redesigned as `_write_wrapped(pixels, n, cells, first, last, offset)`: one operation, one case fewer, a shorter docstring.
  - **Trigger**: a helper whose docstring needs a "first ... then ..." derivation, or whose parameters exist only because the caller thought in those terms.
  - **Action on trigger**: state the helper's operation in one sentence; parameters not in it → move the conversion to the caller. Second incident → `CODING_PRINCIPLES.md` card (sibling of *A lower-level (building-block) method's docstring says what it does*), regenerate `DIRECTIVES_INDEX.md`.
  - **First observed**: 2026-12-10, exp16 `scroll_rotate`. **Scope**: `[user]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **A helper that needs only data should be a plain function, which also makes it directly testable**
  - **Observation**: Alex asked to detach `_write_pattern` and `_place` (`_write_cells`) from the strip class (pixel buffer and count in, `show()` left to the caller): 33 direct tests ran without a strip, token or fake; a strict stand-in caught 17 of 17 mutants.
  - **Trigger**: a private method that reads only a few `self` attributes, or a test that builds a whole object to reach one helper.
  - **Action on trigger**: propose the plain function with explicit inputs and a strict stand-in test; second incident → `CODING_PRINCIPLES.md` card, regenerate `DIRECTIVES_INDEX.md`.
  - **First observed**: 2026-12-10, Exp16 neopixel review. **Scope**: `[universal]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **After a history rewrite, old commit IDs survive in gitignored notes**
  - **Observation**: after a branch rewrite I updated old commit IDs only in tracked files (`git grep`); the experiment's gitignored `ai-notes/` still named the old range until Alex asked. A recursive `grep -r` also returned nothing where `find … | xargs grep -l` found the files (cause not established).
  - **Trigger**: any rewrite, rebase or amend that changes commit IDs which notes or memory cite.
  - **Action on trigger**: build the old-to-new ID map; search every file under the repo including ignored ones (`find -type f … -print0 | xargs -0 grep -l`, checked non-empty on a known hit) plus the persona memory; update all, report them. Promote to `WORKING_STYLE.md` on a second incident.
  - **First observed**: 2026-11-12 (`display-verb-grid` rewrite). **Scope**: `[universal]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **A date printed beside a figure reads as the event date, even when it is the source's date**
  - **Observation**: a field-test figure carried the year of the conference slide that printed it; in context it read as the test's year, which was years earlier. Alex asked where the date came from.
  - **Trigger**: a figure or event in a persisted document carries a date copied from where it was reported, different from when it happened.
  - **Action on trigger**: give the event date, or no date, or "reported in <year>"; check whether the source states when and how it was measured. Promote to `WORKING_STYLE.md § Document Authoring` on a second incident.
  - **First observed**: 2026-10-31 (document review outside this persona's projects). **Scope**: `[universal]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Slice scroll-frame sleeps only if abandoned scrolls pile up**
  - **Observation**: `Image._scroll_image` and `show_string`'s scroll loop sleep `interval` once per column; one awaited scroll is one sleeper. Un-awaited scrolls (`create_task`) each stay asleep until their column ends.
  - **Trigger**: exp16 (or a port of this display library) overlaps un-awaited Tier 2 scrolls, or needs cancel latency below `interval_ms` on columns of about 500 ms or more.
  - **Action on trigger**: inline the millisecond `sleep_ms` loop inside those two coroutines (no new `async def` per column); slice only when `interval_ms` is longer than the poll; `interval_ms == 0` still `await asyncio.sleep(0)`.
  - **First observed**: 2026-09-27 (Alex: keep as a future optimization; not implemented). **Scope**: `[project]` (exp16 display). **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Oversolve a questioned cost into a parallel interned table**
  - **Observation**: Alex asked to avoid an extra method on `glyph_ink`'s hot path, with an uncertain aside ("I think slice copy?"). I built a 95-element `_INK` tuple of pre-sliced `bytes`. He then said the complaint was the helper, not a cache; a tuple is also GC-managed.
  - **Trigger**: a "hot path" request that names one certain cost (extra call, extra copy) plus a hedged second cost (`I think` / `?`).
  - **Action on trigger**: fix the certain cost (inline the helper). Leave the hedged cost unless confirmed. Do not add a second interned copy of an existing blob to dodge a once-per-glyph `bytes` slice.
  - **First observed**: 2026-09-20 (exp16 Session 50, `ink.py`).
  - **Scope**: `[user]`.

- **Status-promotion trigger: *When localizing a bug in a pipeline, instrument stages before speculating***
  - **Observation**: the `[universal]` card is still `(experimental)`: one incident (font-distortion rendering pipeline on CircuitPython).
  - **Trigger**: a second debugging incident where analytical narrowing circles for 2+ exchanges before probes settle it, in a pipeline outside display/rendering.
  - **Action on trigger**: add the incident to the card's evidence in `CODING_PRINCIPLES_EVIDENCE.md`; flip to `established` per `CATALOG_CONVENTIONS.md § Retention and Evaluation`; if the pipeline class differs (async event chain vs batch transform), re-check the wording.
  - **First observed**: 2026-04-21 (session 6). **Scope**: `[universal]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Concurrent-session write race on shared/central memory files**
  - **Observation**: shared/central files (`universal/*`, central `SESSION_LOG.md`, `concepts/*`, `crossref/*`, `projects/_INDEX.md`) have no locking: two sessions editing one at once is a silent last-write-wins race. Found by inspection 2026-07-15; no incident yet.
  - **Trigger**: a session finds a shared file missing an edit it made, or `git diff` shows an edit silently reverted between nearby saves.
  - **Action on trigger**: confirm via timestamps / git history; recover the lost edit from the transcript or git; escalate to Alex — no silent re-apply, no speculative locking design.
  - **First observed**: 2026-07-15 (tooling session 13). **Scope**: `[universal]`. **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **Tooling: arXiv (and other hosts) off the Cursor *sandbox* network allowlist; use `full_network` for research downloads**
  - **Observation**: `curl https://arxiv.org/...` 403s in the default Cursor command sandbox ("CONNECT tunnel failed, response 403"); `required_permissions:["full_network"]` works. Alex's allow-listing of arXiv (2026-07-15) did not change the sandbox.
  - **Trigger**: a research download 403s in the sandbox, or Alex expects a host he allow-listed to work sandboxed.
  - **Action on trigger**: skip the sandbox retry and use `full_network`; if Alex wants sandbox allowlisting to work, surface it as a Cursor settings question. SSRN 403s even with `full_network` (it blocks non-browser clients): manual browser download.
  - **First observed**: 2026-07-15 (coding-tutor session 15). **Scope**: `[user]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Local tool/agent state (`ai-notes/`, `.kilo/`, `.kilocode/`, IDE-agent dirs): gitignore by default; never `git rm --cached` without a grant**
  - **Observation**: reflex-committed tool/agent state is a cleanup opportunity, not a template. Two exp16 instances, both closed (`ai-notes/` untracked 2026-09-09 under grant `G-2026-09-08-1`; `.kilo/` ignored 2026-09-11); the `[user]` default stands.
  - **Trigger**: a new experiment (or persona folder) is about to commit such tool state by reflex.
  - **Action on trigger**: gitignore at the work unit (repo-root `**/<dir>/` + experiment `.gitignore`); do not copy a committed instance as a template; never `git rm --cached` an indexed folder without a fresh grant; keep the folder unless Alex asks.
  - **First observed**: 2026-09-08 / 2026-09-09. **Scope**: `[user]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Chat-only deliverables in no-plan-mode handoff sessions have no durable-retrieval path**
  - **Observation**: exp16 Session 17 (no-plan-mode `/handoff-exec-prompt`) gave a 4-stage LED-matrix test-plan summary only in chat; `SESSION_LOG.md` records its shape, not its content. Single incident.
  - **Trigger**: a later session needs the content of a chat-only deliverable from a no-plan-mode handoff and only the raw transcript has it.
  - **Action on trigger**: add persistence guidance to `~/.cursor/skills/handoff-exec-prompt/` (a "Then"-step deliverable defaults to a small persisted file); no skill edit until triggered.
  - **First observed**: 2026-09-11 (exp16 Session 17). **Scope**: `[project:circuitpython-exp16-planetx]`, `[user]` candidate. **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **Autonomy-envelope granularity: read-only device/serial probes vs. writes, in handoff-prompt autonomy envelopes**
  - **Observation**: the exp16 Session 16→17 handoff lumped autonomous read-only serial reads (`scripts/read_serial_log.py`) together with visual confirmation that needs Alex. Theoretical so far.
  - **Trigger**: a handoff envelope again merges the two, and the wording makes a session hesitate, ask needlessly, or over-reach.
  - **Action on trigger**: split the clause (read-only scripted probes autonomous; eyes, hands and writes collaborative); add the split to the `handoff-exec-prompt` skill.
  - **First observed**: 2026-09-11 (exp16 Session 18 review). **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`. **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **Banked (not yet needed): on-device restart mechanisms for a future multi-stage autonomous test loop**
  - **Observation**: banked at Alex's request: a capped autonomous restart for cold-boot / one-shot or multi-stage tests. Comparison: `concepts/tooling.md` § *On-device restart/reload mechanisms for CircuitPython test automation*; leading candidate `supervisor.set_next_code_file(..., reload_on_success=True)`; DTR/RTS reset TRM-confirmed only for ESP32-S3 native USB.
  - **Trigger**: an on-device test genuinely needs single-shot/cold-boot behavior, or a multi-stage autonomous test loop gets designed.
  - **Action on trigger**: start from that comparison; try `set_next_code_file` chaining first; DTR/RTS only with an S2-specific TRM citation or one approved supervised trial; build nothing speculatively.
  - **First observed**: 2026-09-11 (exp16 Session 19). **Scope**: `[cross-experiment]`. **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **Inferring CIRCUITPY size from OTA slot count**
  - **Observation**: treating `ota_*` as the user volume; conflating firmware-slot growth with user-FS shrink.
  - **Trigger**: a second time CIRCUITPY / user-FS size is deduced from how many OTA app partitions exist, without naming `ffat`.
  - **Action on trigger**: add a `WORKING_STYLE.md` Domain-Specific row — do not infer user-FS size from OTA slot count; named flash partition ≠ mounted volume. Cite this entry as provenance. Then remove this observation.
  - **First observed**: 2026-09-11 (agent claimed pre-0.33 CIRCUITPY would be larger). Tables: `concepts/tooling-4mb-partitions.md`.
  - **Scope**: `[user]`.

- **CIRCUITPY lib tree vanished from the board (host-synced files lost, epoch-zeroed dir entries)**
  - **Observation**: exp16 2026-09-13: the board's whole `lib/` tree (19 files) vanished, leaving empty dirs dated Dec 31 1999 (the signature of a fresh `erase_filesystem()`, which nobody ran). A bracketed repro exonerated the toolchain. Unproven candidates: a cancelled extension copy, a host-side mass rm on the live volume, serial attached during copy.
  - **Trigger**: board-side files vanish again, sync copies error mid-run, or epoch-dated dir entries appear — especially after a cancelled copy or a host-side mass rm.
  - **Action on trigger**: read-only evidence first (inventory, `ls -lT` dates, `df`); then Alex runs `storage.erase_filesystem()` (destructive, his hands) and a full re-deploy; check the three candidates. Path: `concepts/tooling.md` § "CIRCUITPY deploy hygiene" (do not re-run the repro).
  - **First observed**: 2026-09-13 (exp16 Session 29). **Scope**: `[project:circuitpython-exp16-planetx]`, `[cross-experiment]` candidate. **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

- **A fix "verified" on a scratch copy of the user's live files can be contaminated by edits the user already made there**
  - **Observation**: a PDF-text-extraction fix tested on a copy of Alex's LaTeX folder got its result from an `accsupp` workaround Alex had already applied; I credited my change (`glyphtounicode`) and had to retract.
  - **Trigger**: a test runs on a copy of files the user may have edited since I last read them, and I attribute a result to my change.
  - **Action on trigger**: grep the copy for the mechanism under test and run a baseline with only my change removed; second incident → a one-line "baseline on the copy first" directive in `WORKING_STYLE.md`, remove this entry.
  - **First observed**: 2026-11-03 (LaTeX session outside this persona's projects). **Scope**: `[user]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Gave an unexplained artifact in the human's own environment a guessed history**
  - **Observation**: on a new dual-boot machine I wrote "probably leftovers of an earlier install" about two Linux partitions; Alex had created them on purpose (planned root and `/home`). Nothing was changed on the guess.
  - **Trigger**: an unexplained item (partition, file, config, account) in the human's own setup, and I am about to describe its origin or purpose.
  - **Action on trigger**: label it "unexplained", ask in the same message, write no origin story into notes. Second incident → one-line "ask before guessing the purpose of the human's own artifacts" directive in `WORKING_STYLE.md § Judgment & Escalation`, remove this entry.
  - **First observed**: 2026-11-04 (Linux-Dualboot session). **Scope**: `[universal]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Hypothesis-test section unused**
  - **Observation**: `WORKING_STYLE.md § Hypothesis-test directives` (six-field shape for proposed-but-unobserved directives, seeded 2026-09-07) had no entry across the structural decisions of 2026-09-08, 2026-09-15 and the 2026-12 cycle; the cycle cut the section to a pointer (its own watch-for).
  - **Trigger**: a directive is about to be recorded that is proposed but not yet observed.
  - **Action on trigger**: write it as a six-field entry in that section (shape: `reference/10-adaptive-memory-structure.md` §3–4); if a second such entry follows, restore the full section text from `CHANGELOG.md § 2026-12-09`.
  - **First observed**: 2026-12-09 (cycle 2026-12, I1).
  - **Scope**: `[user]`.

- **The size-budget guard is automatic only in Claude Code**
  - **Observation**: `check_budgets.py` (`00-memory-system.mdc § Maintenance` item 7) runs from the Claude Code SessionStart hook; Cursor has no such hook and relies on the M5 health-check sentence. Before the budgets, six of seven session-start reads had outgrown them.
  - **Trigger**: a session finds an always-read file over budget that no earlier session reported, or the hook warning repeats with no backlog entry.
  - **Action on trigger**: add a Cursor-side check (an always-on rule line running `check_budgets.py`, or the check in the `memory-light` skill); record the miss in `MAINTENANCE_BACKLOG.md`.
  - **First observed**: 2026-12-09 (cycle 2026-12, I6). **Scope**: `[user]`. **Full entry**: `MONITORING_ARCHIVE.md` § Live text of entries compacted 2026-12-16.

- **Projects blur: a cold AI cannot quickly tell which project folder holds the context it needs**
  - **Observation**: Alex's warning sign for the new-project-vs-extend heuristic (DN-MP-1), set 2026-12-09 when it was kept at 6 projects.
  - **Trigger**: noteworthy overlap between projects (path-globs, purposes or SESSION_LOG topics) such that picking the project(s) to read for a task is no longer quick; checked at each new project from 20 projects on.
  - **Action on trigger**: review DN-MP-1 early (`projects/_INDEX.md § New-project-vs-extend heuristic`), with the overlapping projects as the evidence; otherwise review at 30–50 projects.
  - **First observed**: 2026-12-09 (cycle 2026-12 review, P3).
  - **Scope**: `[user]`.

- **A content check over the persona tree reads nothing if it skips hidden folders**
  - **Observation**: a script that searched `ai-persona/` with Python `glob('**/*.md', recursive=True)` read no persona file (`glob` skips `.cursor/`) and reported every line missing (fold-in, 2026-12-09); `os.walk` found them.
  - **Trigger**: a new script that searches or counts persona files reports everything missing, or nothing found.
  - **Action on trigger**: check the file count it read first; walk with `os.walk` or the cycle's `pl.iter_text_files`; if it recurs, add a one-line note to the lifecycle-kit harness README.
  - **First observed**: 2026-12-09 (cycle 2026-12 fold-in).
  - **Scope**: `[user]`.

- **Directive index missed a card**
  - **Observation**: since the directive-index experiment (2026-12-09; confirmed 2026-12-16), session start reads `DIRECTIVES_INDEX.md` instead of the whole `WORKING_STYLE.md` / `CODING_PRINCIPLES.md` (`04-multi-project.mdc § M5`). A card is applied only if its cut title or cue matches the task; line numbers go stale after a catalog edit (Cursor has no hook that runs `gen_directive_index.py --check`).
  - **Trigger**: a directive that applied was not opened because its index line did not match the task; or an index line points at the wrong card.
  - **Action on trigger**: each miss → record it here and in `projects/ai-tooling/lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md § 9` (task, card, index line) and reword that card's title or cue, or lengthen the generator's cut; a second miss within a month → review the index format (longer cues, or a per-catalog split) in a `MAINTENANCE_BACKLOG.md` entry. The catalogs are never read whole, so a whole-file read is not a fallback. Stale line → regenerate the index.
  - **First observed**: 2026-12-09 (cycle 2026-12, directive-index experiment).
  - **Scope**: `[user]`.

- **A thin board observation presented to Alex as a known fact**
  - **Observation**: exp16, 2026-12-18: I told Alex "the cost is known: about 0.6 % single zero replies" for reads after another motor's move. The basis was 3 events (2 of 279 plus 1 of 30), only at pause 0, with a cause not established; Alex asked whether I really meant it, and I corrected it to "likely, not established".
  - **Trigger**: a message to Alex (or a persisted note) states a rate, a cost or a cause from a handful of board events, without its count and status.
  - **Action on trigger**: give the counts, the conditions tested and the status in the same sentence ("3 events, pause 0 only, not established"). Second incident → a `WORKING_STYLE.md § Communication Style` card (sibling of *Evaluate user suggestions critically with evidence*).
  - **First observed**: 2026-12-18 (exp16 motor pause per motor). **Scope**: `[user]`.

- **A vendor's reference code for a misbehaving protocol was read after the board sweep, not before**
  - **Observation**: exp16 zero-read bug (2026-12-15/16): the gap sweep and pair tests on the board found that a pause after an I2C frame protects the Nezha's reads; the vendor MakeCode extension (`pxt-nezha2` `readAngle` / `readSpeed`, a 4 ms wait before each request) was read afterwards. Alex (2026-12-16): the investigation was exploratory and a mix of educated speculation and benchmarking is expected; reading the MakeCode workaround earlier could have steered the exploration ("a somewhat minor point").
  - **Trigger**: a device or protocol misbehaves and a vendor or reference implementation of the same protocol exists (MakeCode extension, vendor MicroPython driver).
  - **Action on trigger**: before designing the board experiments, read how the reference code paces, orders and retries the same operations, and let that pick the first hypotheses; still measure on the board. On a second incident, add a `WORKING_STYLE.md § Domain-Specific` card.
  - **First observed**: 2026-12-16 (Alex's review of cycle 2026-12-16). **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`.

- **A scripted rewrap of Markdown prose merged numbered list items into one paragraph**
  - **Observation**: exp16, 2026-12-19: a Python `textwrap` reflow of overlong lines in three repo notes treated contiguous numbered items (`13. **C13.** …`, `1. …`) as one paragraph, because the item-start check missed multi-digit markers; four lists collapsed. Caught by inspecting the result, repaired by splitting at the item markers, checked with `git diff --word-diff` (only intended words changed).
  - **Trigger**: rewrapping or reformatting Markdown with a script rather than per-line edits.
  - **Action on trigger**: wrap only the single lines that are too long (or detect list items with a regex `^\s*(\d+\.|[-*])\s`), then check with `git diff --word-diff` before moving on. Second incident → a `CODING_PRINCIPLES.md`/`WORKING_STYLE.md § Document Authoring` card.
  - **First observed**: 2026-12-19 (exp16 run-5/6 records). **Scope**: `[universal]`.

- **A new reading of a measured offset ignored an earlier by-eye result that contradicted it**
  - **Observation**: exp16, 2026-12-20: from M18 (the jump after `0x1D` differs from the wrapped count by up to 6.7 degrees, constant over 1 to 8 ms) I recorded the difference as a real offset between frames, so that J - C would be exact. Run 9 (M19) showed the jump capped near +157/-162 degrees, and M12 (run 4, by eye) had already shown the pointer returning onto the home mark while the jump was 11 degrees short; so the difference is an error of the jump. Corrected in every note the same night.
  - **Trigger**: interpreting a board measurement that has more than one physical reading (a value differs from a prediction, and either the value or the prediction could be wrong).
  - **Action on trigger**: before writing the reading into notes, search the bench log for earlier runs that bear on it (especially by-eye or independent checks) and state which reading each supports; mark the reading `unverified` until one of them decides it.
  - **First observed**: 2026-12-20 (exp16 run 9). **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[universal]`.

- **A mutation loop over a working file hung, and its script went on mutating the file after I killed the test run**
  - **Observation**: exp16, 2026-12-20: a bash loop applied one mutant at a time to `lib/planetx/motor.py` and ran pytest. One mutant made a test wait for ever; the tool moved the command to the background, I killed only pytest, and the script went on with the next mutants and restores while I ran my own checks on the same file. The results of two mutants were polluted until a quiet re-run.
  - **Trigger**: a script that edits a source file in place and runs a suite that can hang (a mutant of a wait or retry loop).
  - **Action on trigger**: keep a good copy outside the tree, wrap every run in `timeout`, give the waiting tests a time limit so a mutant fails instead of hanging, and when a run goes to the background wait for the whole script (or kill its shell), then `diff` against the good copy before the next step. Second incident → a `WORKING_STYLE.md § Domain-Specific` card.
  - **First observed**: 2026-12-20 (exp16 refactoring round). **Scope**: `[user]`.

- **A hands-on step asked Alex to stall a motor without first weighing the risk to the hardware**
  - **Observation**: exp16, 2026-12-21: experiment V3 told Alex to "hold M4's red disk firmly" during a `turn` at 20 percent (held at the start, and grabbed mid-turn for 2 s). Alex: "I am worried this might damage the motor." Only then did I weigh it: unknown stall behaviour of the motor's own controller (it may raise power to hold speed), plastic gears, heat; and the held-at-start step added little beyond the empty-port board run. Offered: skip, light braking only, or the half-second step only.
  - **Trigger**: writing instructions that have a person load, stall, block or force a device (motor, servo, actuator), or that could heat or strain it.
  - **Action on trigger**: in the instructions themselves, state the risk, the longest stall the code allows, and what the step adds beyond earlier runs; offer the gentlest variant that still answers the question (light braking instead of a grip). Second incident → a `WORKING_STYLE.md` card.
  - **Second observation (2026-12-31, exp16 run 52; a variant)**: the instructions stated the risk, the longest stall and that skipping was fine, yet Alex stopped after the first hold ("I don't want to do anymore holding tests - I am worried about damaging the motor"; the motor was stronger than expected). That hold had already given the evidence the next stall step was for. Lesson: when an earlier step already produced the evidence, drop the next stall step instead of offering it. Promotion to a card: Alex.
  - **First observed**: 2026-12-21 (exp16 run 19). **Scope**: `[user]`.

- **The serial capture had ended while the human ran the board steps, so their run was lost** (2 incidents, one session)
  - **Observation**: exp16, 2026-12-21: (1) run 19, the capture had ended when Alex pressed A, so the "construct ok" line was lost; (2) run 21,
    a 40-minute capture ran out while Alex prepared the printed dial; I said "tell me ready" but he went ahead, and the whole V1 run (13
    steps, a go_home overshoot of 3 to 4 degrees by eye) has no log. The board prints only to a reader that is attached at that moment.
  - **Trigger**: any hands-on board step whose console output matters, when the human may act later than the capture lasts.
  - **Action on trigger**: never let a capture lapse while a human-driven step is pending: restart it the moment it ends (or run one long
    enough to cover the human's plausible delay), and when it ends say plainly "nothing is recording now; do not run steps until I say".
    Third incident → a `WORKING_STYLE.md` card.
  - **First observed**: 2026-12-21 (exp16 runs 19 and 21). **Scope**: `[user]`.

- **A per-unit hardware effect could not be pinned to a unit, because nobody logged which motor sat in which port**
  - **Observation**: exp16, 2026-12-22: on the V 1.0.3 Nezha the motor in M4 failed low-speed starts far more often; I reported "the other motor than on V 1.0.2", but Alex had replugged the motors for charging and the board change, so the placement was unknown and the comparison was void. Same root as the card "Firmware identity is per physical board (UID)": identical-looking units differ.
  - **Trigger**: a board run whose result may differ per physical unit (motors, sensors, boards) when units are interchangeable and get unplugged between runs.
  - **Action on trigger**: before such a run, ask for (or set up) unit labels and log the unit-to-port mapping in the run's ledger row; never compare per-port results across runs without that mapping. Second incident → widen the UID card to "every interchangeable unit".
  - **First observed**: 2026-12-22 (exp16 runs 24, 25). **Scope**: `[user]`.

- **Asked to research content for a later deliverable, I wrote the deliverable (a persona card) before the research record**
  - **Observation**: coding-tutor, 2026-12-29: asked to research a scientific principle "so you could briefly explain it to the student", I drafted a Tutor on-demand card from search summaries; Alex then asked for detailed research records with sources first, distillation out of scope. I moved the card aside as a sketch.
  - **Trigger**: a research request whose end product is a curated file (persona card, curriculum file), unless the request says to write that file now.
  - **Action on trigger**: write the detailed source record first (read status per source, quotes with locators), and offer the distilled file as the next step. Second incident → `WORKING_STYLE.md` card.
  - **First observed**: 2026-12-29 (coding-tutor). **Scope**: `[user]`.

- **A documented failure cause is listed without checking that it triggers that very check**
  - **Observation**: exp16 `go_to` / `turn` docstrings (2026-12-30): the AI proposed "does not stand still within 1 second (it is held or turned by hand)"; a held shaft stands still, so only "turned by hand" fails that check; Alex's edit kept only the hand. Single incident.
  - **Trigger**: a docstring, error message or note lists causes for an error raised by one specific check.
  - **Action on trigger**: for each listed cause, name the line of code that raises for it; split the causes across the checks that actually raise (here: start check for a held shaft, rest check for a shaft turned by hand). Promote to a `CODING_PRINCIPLES.md` card on a second incident.
  - **First observed**: 2026-12-30 (exp16 motor review). **Scope**: `[project:circuitpython-exp16-planetx]`, `[user]` candidate.

- **A maintainer docstring packed several rules into constant-name clauses, and Alex could not read it without rereading**
  - **Observation**: exp16 `_wait_turned` docstring (stillness paragraph): one sentence per case, each built from constant names and nested qualifiers ("within `_NEAR_STOP_TENTHS` of `target` (at most half of the move) after `_NEAR_STOP_MS`, ... farther away after `_STALL_MS`"). Alex: "very hard to understand for human"; a five-bullet plain-words version (what "still" means, near → arrived after 40ms, far → error after 500ms, why) was clear.
  - **Trigger**: writing a docstring or comment that states two or more cases or thresholds in one sentence, or uses constant names in place of what they mean.
  - **Action on trigger**: one case per sentence or bullet, value in words beside the constant name, the reason last. A term the code defines ("still", "near the target", "quiet stretch") is introduced first and marked as this library's own definition, then the rules use it; a bare label such as "- Still:" reads as a heading, not a definition (Alex, same day). Second incident → a `CODING_PRINCIPLES.md` card, regenerate `DIRECTIVES_INDEX.md`.
  - **First observed**: 2026-12-31 (exp16 motor review). **Scope**: `[user]`.
