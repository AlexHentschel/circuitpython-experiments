# Monitoring

Last updated: 2026-12-10. Retired entries: `MONITORING_ARCHIVE.md`.

*Prior dated header provenance (2026-04-21 … 2026-09-13) is relocated to `CHANGELOG.md § 2026-09-15 — MONITORING.md compaction (P8)` to keep this always-read register lean; each entry's own `First observed` field + any promoted directive's Notes column remain the authoritative per-entry lifecycle record.*

## Purpose

Short, cross-session register of *observations I want to act differently on if they recur*. Solves a specific gap in the stateless-retrieval memory architecture: a directive saying "watch for the next occurrence of X and then do Y" has no triggering mechanism — recurrence detection is not a primitive. Writing the observation down here creates an explicit, re-retrievable trigger.

**What goes here:**

- Single-incident observations where escalating to a full directive is premature (insufficient evidence, scope uncertain), but the pattern is worth noticing on recurrence.
- Scope-lift candidates: directives currently at `[project]` or `[task]` scope that would plausibly generalize to `[universal]` after one more cross-domain incident.
- Promotion triggers for unverified-but-plausible claims: "if claim X comes up again, source-verify and promote to the relevant `concepts/<domain>.md`".
- Meta-patterns noticed once (e.g. a failure mode in my own reasoning) that deserve attention rather than immediate codification.

**What does not go here:**

- Session-local open questions — those live in `SESSION_LOG.md § Open Questions`.
- On-device verification items for CircuitPython claims — those live in the relevant `concepts/<domain>.md` Verification Queue (e.g. `concepts/circuitpython-runtime.md`).
- Confirmed directives (any status, any reinforcement count) — those live in `WORKING_STYLE.md` or `CODING_PRINCIPLES.md` with their own retention rules.
- Scratchpad / brainstorming — use an ephemeral note, not this file.

## Entry schema

Bullet-per-entry. Keep each entry to 2–4 lines. Fields:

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

- **Slice scroll-frame sleeps only if abandoned scrolls pile up**
  - **Observation**: `Image._scroll_image` and `show_string`'s scroll loop each `await asyncio.sleep(interval)` once per column. One awaited scroll is one sleeper; a faster poll only makes that one return sooner. A burst of un-awaited scrolls (`create_task`, not awaited) leaves each expired coroutine asleep until that column ends.
  - **Trigger**: exp16 (or a port of this display library) starts overlapping Tier 2 scrolls without awaiting them, or a caller needs cancel latency shorter than `interval_ms` on a column around 500 ms or more.
  - **Action on trigger**: inline the millisecond `sleep_ms` loop inside those two coroutines (not a new `async def` per column). Slice only when `interval_ms` is longer than the poll. `interval_ms == 0` still `await asyncio.sleep(0)`. Sketch and the single-sleeper reasoning: exp16 `ai-notes/2026-09-27_scroll-sleep-chunking/NOTES.md` (may vanish); chat 2026-09-27.
  - **First observed**: 2026-09-27. Alex asked to keep it as a future optimization. Not implemented.
  - **Scope**: `[project]` (exp16 display; the same two loops if the library is ported).

- **Oversolve a questioned cost into a parallel interned table**
  - **Observation**: Alex asked to avoid an extra method on `glyph_ink`'s hot path, with an uncertain aside ("I think slice copy?"). I built a 95-element `_INK` tuple of pre-sliced `bytes`. He then said the complaint was the helper, not a cache; a tuple is also GC-managed.
  - **Trigger**: a "hot path" request that names one certain cost (extra call, extra copy) plus a hedged second cost (`I think` / `?`).
  - **Action on trigger**: fix the certain cost (inline the helper). Leave the hedged cost unless confirmed. Do not add a second interned copy of an existing blob to dodge a once-per-glyph `bytes` slice.
  - **First observed**: 2026-09-20 (exp16 Session 50, `ink.py`).
  - **Scope**: `[user]`.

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

- **Chat-only deliverables in no-plan-mode handoff sessions have no durable-retrieval path**
  - **Observation**: exp16 Session 17 (no-plan-mode `/handoff-exec-prompt`) gave a 4-stage LED-matrix test-plan summary only in chat; `SESSION_LOG.md` records its shape, not its content. Single incident.
  - **Trigger**: a future session actually needs the content of a chat-only deliverable from a prior no-plan-mode handoff and it isn't retrievable except via raw transcript.
  - **Action on trigger**: add persistence guidance to `~/.cursor/skills/handoff-exec-prompt/` — a "Then"-step deliverable defaults to a small persisted file unless it re-derives documented API surface; no skill edit until triggered.
  - **First observed**: 2026-09-11 (exp16 Session 17, discovered retrospectively same day).
  - **Scope**: `[user]` candidate (the skill is Alex's own global tool, not project-specific) — held at `[project:circuitpython-exp16-planetx]` incident scope until a second occurrence.
  - **Full entry**: `MONITORING_ARCHIVE.md` § Full text of compacted live entries.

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

- **Inferring CIRCUITPY size from OTA slot count**
  - **Observation**: treating `ota_*` as the user volume; conflating firmware-slot growth with user-FS shrink.
  - **Trigger**: a second time CIRCUITPY / user-FS size is deduced from how many OTA app partitions exist, without naming `ffat`.
  - **Action on trigger**: add a `WORKING_STYLE.md` Domain-Specific row — do not infer user-FS size from OTA slot count; named flash partition ≠ mounted volume. Cite this entry as provenance. Then remove this observation.
  - **First observed**: 2026-09-11 (agent claimed pre-0.33 CIRCUITPY would be larger). Tables: `concepts/tooling-4mb-partitions.md`.
  - **Scope**: `[user]`.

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

- **Hypothesis-test section unused**
  - **Observation**: `WORKING_STYLE.md § Hypothesis-test directives` (six-field shape for proposed-but-unobserved directives, seeded 2026-09-07) had no entry across the structural decisions of 2026-09-08, 2026-09-15 and the 2026-12 cycle; the cycle cut the section to a pointer (its own watch-for).
  - **Trigger**: a directive is about to be recorded that is proposed but not yet observed.
  - **Action on trigger**: write it as a six-field entry in that section (shape: `reference/10-adaptive-memory-structure.md` §3–4); if a second such entry follows, restore the full section text from `CHANGELOG.md § 2026-12-09`.
  - **First observed**: 2026-12-09 (cycle 2026-12, I1).
  - **Scope**: `[user]`.

- **The size-budget guard is automatic only in Claude Code**
  - **Observation**: the regrowth guard (`00-memory-system.mdc § Maintenance` item 7) runs `check_budgets.py` from the Claude Code SessionStart hook; Cursor has no such hook, so in Cursor it rests on the M5 health-check sentence alone. Before the budgets existed, six of the seven session-start reads had grown past them (cycle 2026-12 baseline).
  - **Trigger**: a session (either host) finds an always-read file over its budget that no earlier session reported, or the hook warning repeats across sessions with no backlog entry.
  - **Action on trigger**: add a Cursor-side check (e.g. an always-on rule line that runs `check_budgets.py` at session start) or move the budget check into the `memory-light` skill; record the miss in `MAINTENANCE_BACKLOG.md`.
  - **First observed**: 2026-12-09 (cycle 2026-12, I6).
  - **Scope**: `[user]`.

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
  - **Observation**: since the directive-index experiment (2026-12-09, provisional), session start reads `DIRECTIVES_INDEX.md` instead of the whole `WORKING_STYLE.md` / `CODING_PRINCIPLES.md` (`04-multi-project.mdc § M5`). A card is applied only if its cut title or cue matches the task; line numbers go stale after a catalog edit (Cursor has no hook that runs `gen_directive_index.py --check`).
  - **Trigger**: a directive that applied was not opened because its index line did not match the task; or an index line points at the wrong card.
  - **Action on trigger**: first miss → record it here and in `projects/ai-tooling/lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md § 9` (task, card, index line) and lengthen or reword the generator's cut for that card; second miss → restore the whole-file reads in M5 step 1–2 and record it in `MAINTENANCE_BACKLOG.md`. Stale line → regenerate the index.
  - **First observed**: 2026-12-09 (cycle 2026-12, directive-index experiment).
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
