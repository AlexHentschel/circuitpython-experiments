# Memory Maintenance Backlog

Deferred, non-trivial memory-lifecycle work (splits / merges / re-tags / reorgs / marker changes) to batch into a deliberate, **user-gated** maintenance iteration — *not* done as a side effect of task work (`00-memory-system.mdc § Maintenance` rule 5). Running an iteration is gated like compaction; proactively *recommend* one when this list grows or retrieval degrades. Log each completed action in `universal/CHANGELOG.md` and strike it here.

Created 2026-06-15 (first entry).

## Open items

- [ ] **Four files over or at their size budgets (2026-12-31, `check_budgets.py`)**: `universal/MONITORING.md` 34,784 B (budget 30,000), `concepts/_INDEX.md` 20,411 B (20,000), exp16 `CONTEXT.md` 19,917 B (20,000, 0.4% headroom; the sections above the resumption point are old and untouched), exp16 `SESSION_LOG.md` 94 KB (on-demand log, about 60 KB; older entries of other chats remain). Trigger: the next user-gated maintenance iteration. Per `00-memory-system.mdc § Maintenance` item 7: split or move retired MONITORING entries, compact the concept index, move older CONTEXT sections and log entries verbatim to their history and archive files.
- [ ] **PlanetX / Nezha V2 knowledge: consolidate the exp16 sources into concept files** (opened 2026-12-18, Alex's decision). The
  hub `concepts/planetx-nezha.md` maps every subject (ports, smart motor, zero-read bug, turning sense, LED ring, light sensor, buttons,
  vendor code, driver API, BPI-Bit-S2 host-board findings) to a concept section or, where none exists yet, to the exp16 repo notes and
  `projects/circuitpython-exp16-planetx/CONCLUSIONS.md` rows. **Trigger**: the first of exp16 wrap-up, the coding-tutor build starting
  on these modules, or a second project using them. **Done when** each hub row's facts live in a concept file (filed by subject, so a
  task naming the device or its behaviour finds them without knowing the project) and the hub's exp16 column holds only pointers to
  run detail; the exp16 `CONCLUSIONS.md` rows then point at the concepts.
- [ ] **`/experiment-wrapup-to-memory` in Claude Code loads the high-assurance persona's copy** (found 2026-12-18; needs Alex: the
  fix is outside this repository). `~/Development/claude-code/skills/experiment-wrapup-to-memory` is a symlink to
  `/Users/alex/Git/onflow/high-assurance-engineering/.cursor/skills/experiment-wrapup-to-memory`, whose layout (`workstreams/`,
  `concepts/agent-self/`) is not this persona's; this persona's copy is `.cursor/skills/experiment-wrapup-to-memory/`. Options: a
  project skill `ai-persona/.claude/skills/experiment-wrapup-to-memory` pointing at this persona's copy (check which one Claude Code
  prefers when both exist), or a host-neutral skill name. Same check for `handoff-exec-prompt` (→ `~/.cursor/skills/`).
- [ ] **Promotion-due directives that need Alex** (clear cases are promoted autonomously since 2026-12-09; these are not clear by the
  catalogs' own bar). WS *Reflect explicitly at every meaningful checkpoint* (3) and *Persist task working notes on disk* (3): one recorded
  clean application short; cycle 2026-12 is a candidate second one. WS *Do not report routine `ai-notes/` upkeep* (3), CP *A test
  substitution stays off the user-facing signature* (5) and *A similar component uses the existing API shape* (4): Alex's stated rules,
  but every recorded instance is a correction, so the "applied without correction" bar cannot be met by them; decide whether a directive
  Alex stated is `established` from the start (the *Single-incident entries* rule in `CATALOG_CONVENTIONS.md`). CP *Test design follows the bug
  taxonomy* (3): promote if Alex accepts the 2026-12-09 neopixel tests. WS *Pre-commit to targets, not shape* (4): all four in one
  session, no later application recorded; not due.
- [ ] **Five unresolved references with no clear successor** (low value; fix only when editing the file): `reference/11-multi-project-bootstrap.md`
  `SOURCE_PATH_TABLE.md` (×3), exp16 `CONCLUSIONS.md` `tests/test_font.py` (deleted; `test_font_spacing.py` is a different file),
  `lifecycle-kit/harness/probe-pool-v1.md` `../eval/iter1-prior/ANALYSIS.md`. The other ~200 unresolved file references were checked on
  2026-12-09 and are not broken (history, generic device files, template names, files outside the persona).
- [ ] **Bake Alex's directive on human time and diminishing returns into the persona** (opened 2027-01-01, Alex). Source: Alex's prompt notes in the Exp16 repository (`Notes/prompts.md`, lines 24 to 26), verbatim:

  > In conversations with me, please focus on what matters to spend human time on; you have been making autonomously good informed decissions based on analysis and also considering the risk and impact of deciding aspects incorrectly and weighing this with spending human time. Some aspects have no clear better route upfront or none that can be identified with reasonable cost upfront (consider that too); empirically this is often the case if the considered routes for moving forward are roughly comparably good (based on the incomplete upfont information known or knowable with reasonable effort)
  >
  > Track whether and when we enter the domain of diminishing returns and adjust what you bring up or how deeply you engage on what topic (also length of answers you provide on a particular aspect, which take human time to read) so we don't go down rabbit holes investing time into aspects that make no noteworthy difference. You may also remind me when we are in the domain of diminishing returns.

  It may already be present. If it is present, clear, and reachable from the always-read instructions, the item is a no-op: close it with a one-line
  note of where it lives. Whether and how to refine, merge or add is for the executing agent to decide autonomously, fitted to this persona's own
  directive layout and conventions. Likely candidates to check first (index lines in `universal/DIRECTIVES_INDEX.md`): WS *Spend human time only where it changes the
  deliverable* and WS *Name diminishing returns when they set in, and tell the human*. Points to check against the quote: weighing the risk and impact of a
  wrong autonomous decision against the human time a question costs; routes that are roughly equally good, or not separable at reasonable cost, are
  decided without asking; answer length per aspect. Also (Alex, 2027-01-01): when the AI stops a *major* line of work for assumed
  diminishing returns, it tells the human it stopped and why, so the human can object; a wrong stop is acceptable, a wrong stop the human does not
  know about is costly (this notice itself stays brief, in proportion). Trigger: the next memory-maintenance cycle. The same item is open in the high-assurance persona.

## Completed

- [x] **exp16 `CONCLUSIONS.md` past one read (87,960 → 68,785 B, 2026-12-26)**: refactored the 9 long mixed-status motor rows into 11 concise one-claim rows under `## Evidence-Supported` and 2 concise rows under `## Unverified` (early 2026-12-11 first-Nezha zero reads noted as matching the back-to-back-frame signature without direct re-proof; `GS` bus loss remains `unverified`), pointing to exp16 `Notes/hardware/EF05071_smart-brick-motor.md` and `concepts/nezha.md`. Logged in `universal/CHANGELOG.md § 2026-12-26`.
- [x] **Claude Code sessions do not read rules `00` and `02`** (found 2026-12-18; needs Alex: the fix is in the hook, outside the
  persona). Cursor loads all six `alwaysApply: true` rules; the Claude Code SessionStart hook (`~/Development/claude-code/hooks/
  ai-persona-session-start.sh`) injects `03` and `06` and names only `01` and `04` to read, so `00-memory-system.mdc` (file roles,
  evidence-status discipline, maintenance rules; 18.9 KB) and `02-domain-structure.mdc` (7 KB) are unread unless a task leads there.
  Options: add both to the hook's step 1; or give the persona on-demand rule files as the high-assurance persona does
  (`alwaysApply: false` for detail, a short always-on summary) and name only the summaries. No incident recorded yet.
  **Done 2026-12-18** (Alex: "adopt the high-assurance split"): `00` and `02` are always-on summaries (12.3 KB and 4.8 KB); their
  long parts moved verbatim to the on-demand rules `10-memory-system-detail.mdc` and `11-domain-structure-detail.mdc`
  (`alwaysApply: false`); the hook names `00`, `01`, `02`, `04`; `00 § Always-on and on-demand rules` names each on-demand rule's cue.

- [x] **`WORKING_STYLE.md` (4.5% headroom) and `CODING_PRINCIPLES.md` (6.7%) near their 50 KB budgets** (2026-12-16). Card trims would cut
  rule context; decide together with the directive index's `provisional → confirmed` step whether the whole-file budgets stay, rise, or
  go (`DIRECTIVES_INDEX.md` is the session-start read since 2026-12-10).
  **Done 2026-12-16** (Alex: "we need to address this eventually. We keep raising the limit and then bump into it soon again."): the catalogs have no file budget and are never read whole; the directive index is confirmed as the read path; cards capped at about 1.4 KB (`00-memory-system.mdc § Maintenance` item 7).

- [x] **Cycle 2026-12-16** (one autonomous run, staged copies; record `universal/CHANGELOG.md § 2026-12-16 — cycle 2026-12-16`). Closed
  four open items; their text as it stood, checkboxes ticked:
  - [x] **Session logs and CHANGELOG past one read** (on-demand files, no budget): exp16 `SESSION_LOG.md` 254 KB, exp14 `SESSION_LOG.md`
    107 KB, `universal/CHANGELOG.md` 111 KB. Move entries older than the last N months verbatim to a dated `*.archive.md` sibling with a
    pointer, as done for exp16 `CONTEXT.history.md` (deferred from cycle 2026-12).
  - [x] **Oversize concept files**: `concepts/tooling.md` 59.6 KB and `concepts/circuitpython-runtime-performance.md` 40 KB — split by topic
    with stub headings in the parent, as for `circuitpython-runtime.md` (deferred from cycle 2026-12, I4).
  - [x] **`universal/MONITORING.md` is over its 30 KB budget (30,965 B on 2026-12-10)** and no longer reads whole in one Read call. Split per `00-memory-system.mdc § Maintenance` item 7 (move retired or low-recurrence entries to `MONITORING_ARCHIVE.md`, keep every Trigger and Action). Grew with the exp16 entries of 2026-12-10 (REPL lock-out, helper-parameter history, in-scope edits and its counter-incident).
  - [x] **exp16 `CONTEXT.md` is over its 20 KB budget (21,019 B on 2026-12-16) and its Resumption point does not mention the motor work of 2026-12-15 and 2026-12-16** (zero-read bug, pacing probe). Trim, then add a one-line pointer to `projects/circuitpython-exp16-planetx/ZERO_READ_BUG.md`; until then `projects/_INDEX.md` carries the pointer.
  - [ ] **`universal/MONITORING.md` is over its 30 KB budget again (32,341 B at the 2026-12-28 SessionStart warning)**: same split as the 2026-12-10 item above (move retired or low-recurrence entries to `MONITORING_ARCHIVE.md`, keep every Trigger and Action). `concepts/_INDEX.md` was 20,276 B on the same day.
  - [ ] **`concepts/_INDEX.md` over its 20 KB budget (20,015 B at the 2026-12-26 SessionStart warning; one index line added the
    same day for the headless-permissions concept).** Same remedy as the earlier `_INDEX` split (long summaries to `_INDEX_DETAIL.md`);
    not trimmed mid-task (coding-tutor beta batch).
  - [ ] **Regrowth past budget again (2026-12-23 SessionStart warning):** `universal/MONITORING.md` 32,341 B (> 30 KB) and exp16
    `CONTEXT.md` 20,917 B (> 20 KB). Same remedy as the two done items above; not trimmed mid-task (coding-tutor run 2). Also keep the
    persona's SessionStart hook output under ~10,000 chars (7,986 B on 2026-12-23; `concepts/ai-tooling.md § Claude Code hook output limit`).

- [x] **Generated one-line-per-card index for the session-start read.** Done 2026-12-10, ahead of the WS budget, as an experiment Alex
  delegated: `universal/DIRECTIVES_INDEX.md` covers both catalogs (`provisional`; budget 30 KB). Record: `universal/CHANGELOG.md § 2026-12-10 —
  directive index`; log `projects/ai-tooling/lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md`.

- [x] **2026-12 memory-maintenance cycle.** Delivered: directive cards + on-demand evidence files, same-scope merges, staleness /
  correctness / cross-link sweep, `concepts/_INDEX.md` + runtime split, exp16 `CONTEXT` / `CONCLUSIONS` slimming, size-budget guard
  (`00 § Maintenance` item 7), adaptive-planning refresh, generated directive index. Record: `universal/CHANGELOG.md § 2026-12-09 — cycle
  2026-12` and `§ 2026-12-10 — switchover`. **Done 2026-12-10** (Alex's switchover grant): live since commit `f646242`, tag
  `persona/2026-12-cycle`; state before the switch: tag `persona/pre-2026-12-switch`.
- [x] DN-MP-1 new-project-vs-extend heuristic: past its "refine after 3–5 projects" review point (6 projects). Cycle 2026-12 kept the
  heuristic and marked the revisit due in the `projects/_INDEX.md` header; revisit in the next ai-tooling session.
  **Done 2026-12-09** (Alex): kept; next review at 30–50 projects, or at 20 if projects start to blur (warning sign: `universal/MONITORING.md`
  *Projects blur…*). Record: `projects/_INDEX.md § New-project-vs-extend heuristic`.

- [x] **Cycle 2026-12 decisions** (2026-12-09; Alex decided or delegated each): `WORKING_STYLE.md` budget raised to 50 KB; WS `[task]` row retired
  (`WORKING_STYLE_EVIDENCE.md § Retired`); *Internally iterate a non-trivial plan* promoted to `established`; maintenance method recorded as
  `concepts/ai-tooling.md § Memory-maintenance cycle`; clear broken references fixed; line-length numbers kept as they are (Alex: "consistent enough", 120–140 or up to 160 by context). Record: `universal/CHANGELOG.md § 2026-12-09 — cycle 2026-12`.

- [x] **Promote the concept-graph / retrieval-placement layout from PROVISIONAL → confirmed.** Executed **2026-09-08** (Alex grant: “please proceed with pass”). Edit set followed `ai-notes/provisional-marker-pass/analysis/marker-inventory.md`, not only the original three-file list. Durable record: `universal/CHANGELOG.md § 2026-09-08`. Did **not** re-open dedicated-root (2026-07-15). Did **not** rewrite `00-memory-system.mdc § Content vs structure` (future structure still gets a provisional marker).


- [ ] **Two memory files are over their size budget** (found 2027-01-01 at session start and not trimmed mid-task): `concepts/_INDEX.md` 20,936 B against 20,000 B, and
  `universal/MONITORING.md` 35,892 B against 30,000 B (neither reads whole in one Read call). Trim in a memory-maintenance cycle; every trim needs a per-file grant from Alex
  (`06-destructive-operations.mdc`).
