# Memory Architecture Changelog

Provenance log for **structural changes** to the memory system — new files, schema evolutions, consolidations, splits, tier-model changes, cross-file migrations. Per-session insight accretion lives in `SESSION_LOG.md`; per-entry lifecycle detail (Reinforcements increments, status promotions, abstraction liftings) lives in the Notes column of the entry itself. This file captures only events that affect the *shape* of the memory architecture.

**Archive**: 29 entries dated 2026-04-21 to 2026-09-15 (all entries older than 2026-09-16) moved verbatim, in their original order, to `CHANGELOG.archive.md` on 2026-12-16 (memory-maintenance cycle 2026-12-16), so this file reads in one call. Search there for older dates.

Evolution-vocabulary reminder (from `00-memory-system.mdc § Evolution vocabulary`): `extend` · `refine` · `abstract` · `simplify` · `generalize` · `split` · `compact`.

## 2026-12-31 — exp16 turn-hang wrap-up (`compact`)

- **`projects/circuitpython-exp16-planetx/SESSION_LOG.md`** `108,302 → 94,086 B`: 17 entries of 2026-12-30/31 (board runs 43 to 52, analyses, the two prepared checks) replaced by one consolidated entry; the originals moved verbatim to `SESSION_LOG.archive.md` (§ Moved from SESSION_LOG.md (2026-12-31)). Still over the on-demand log's about 60 KB: older entries of other chats remain for a user-gated pass.
- **`projects/circuitpython-exp16-planetx/CONTEXT.md`** `22,088 → 19,917 B` (under the 20,000 B budget, without the 15% headroom): 4 superseded 2026-12-30 resumption entries moved verbatim to `CONTEXT.history.md`; first entry rewritten as the current state. The older sections above the resumption point were not touched.
- **`concepts/nezha.md`, `concepts/_INDEX.md`, `universal/MONITORING.md`**: my 2026-12-30/31 additions shortened; `MONITORING.md` and `_INDEX.md` stay over their budgets from before (backlog).

## 2026-12-26 — exp16 motor-consolidation pass (`compact`, `refine`, `split`)

Alex-approved consolidation pass across exp16 motor records and persona memory (items 1–7; item 3 kept `EF05071_smart-brick-motor.md` as one file with a top-of-file selective-reading index + topic-grouped conclusions instead of splitting):
- **`projects/circuitpython-exp16-planetx/CONTEXT.md`** `21,964 → 17,593 B` (`12.0%` headroom under `20,000 B` budget): moved 7 older `§ Resumption point` entries (`2026-12-22` down to `2026-12-11`) verbatim into `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-26)`.
- **`projects/circuitpython-exp16-planetx/SESSION_LOG.md`** `91,725 → 36,711 B`: moved 25 entries (`2026-12-19 (night)`, incl. the interleaved `2026-12-20` USB-C entry, down to `2026-12-11`; `55,048 B`) verbatim and in original order into `SESSION_LOG.archive.md § Moved from SESSION_LOG.md (2026-12-26)`.
- **`projects/circuitpython-exp16-planetx/CONCLUSIONS.md`** `87,960 → 68,785 B`: refactored the 9 long mixed-status motor rows (up to 6.5 KB/row) into 11 concise one-claim rows under `## Evidence-Supported` and 2 concise rows under `## Unverified`, pointing to exp16 `Notes/hardware/EF05071_smart-brick-motor.md` and `concepts/nezha.md`.
- **`projects/circuitpython-exp16-planetx/ZERO_READ_BUG.md`** `7,096 → 1,830 B`: replaced stale pre-fix narrative with a current-state pointer table.
- **`concepts/nezha.md`** `21,076 → 11,018 B` (and `concepts/_INDEX.md` `20,460 → 20,276 B`): rewritten as current-state board-confirmed claims on V 1.0.2 & V 1.0.3, preserving every domain fact.

## 2026-12-18 — wrap-up of cycle 2026-12-16 (`extend`)

- Organised account `projects/ai-tooling/lifecycle-kit/archive/2026-12-16_EXPERIMENT-LOG.md`; verbatim records (about 110 KB) in
  `archive/2026-12-16_cycle/records/`. Not archived: the 12 persona copies (59 MB; baseline and result are tags, later states commits,
  steps covered by the MIGRATION ledger) and the 4.4 MB claims inventory (rebuildable).
- Process lessons in `concepts/ai-tooling.md § Memory-maintenance cycle` (in-session scheduling; the review round as the source of
  structural decisions; consistency sweep after rule changes; smoke test of what each host loads; records-not-snapshots archive policy)
  and § Cold-AI retrieval probes (vague-subject probes); kit README steps 5–6.
- `experiment-wrapup-to-memory` skill (this persona's copy): the maintainer chat writes persona memory, Claude Code in this workspace
  since 2026-12 (Alex: "In practise, I have switched to Claude Code as maintainer of the personality"); compiler-only mode is for a
  chat outside the workspace; subagent inheritance corrected for Claude Code. `projects/ai-tooling/CONTEXT.md` names the maintainer host.

## 2026-12-18 — always-on and on-demand rules (`split`)

- Modelled on the high-assurance persona (7 always-on rules, 9 on-demand ones with `alwaysApply: false`, the always-on file keeping a
  short summary under the same heading). `00-memory-system.mdc` 18,862 → 12,274 B: the full file table, the layout history and the
  maintenance items in full moved verbatim to the new on-demand `10-memory-system-detail.mdc`; `00` keeps a summary under each heading
  (budgets, the card cap and item numbers 1–8 included) and a new section *Always-on and on-demand rules* naming each on-demand rule and
  when to read it. `02-domain-structure.mdc` 7,043 → 4,779 B: the CircuitPython routing table and the mandate register moved verbatim to
  the new `11-domain-structure-detail.mdc`; its M1 paragraph is condensed to a pointer (`04 § M1` is canonical) and its stale list of
  seeded domains replaced by a pointer to `concepts/_INDEX.md`.
- Why: Claude Code sessions read only `01` and `04` (the hook named no others), so `00` and `02` went unread there. The SessionStart
  hook now names `00`, `01`, `02` and `04`; `04 § M5` states the always-on / on-demand split. Backup of the previous hook in the cycle
  working folder.

## 2026-12-18 — discoverability test; PlanetX / Nezha V2 hub (`extend`)

- **Switchover of cycle 2026-12-16** (Alex's grant, 2026-12-17): the candidate `v8` mirrored onto the live tree. Rollback point: tag
  `persona/pre-2026-12-16-switch`; result: tag `persona/2026-12-16-cycle`.
- **`04-multi-project.mdc` § Placement gate, new *Discoverability test*** (Alex's direction, 2026-12-18; adapted from the
  high-assurance persona's `15-memory-structure-and-retention.mdc`): knowledge is filed by its own subject, not by the project or role
  it came from, so that a session with only a vague task reaches it from the always-read files in about two hops. Behavioural form: new
  `[universal]` experimental card *File knowledge where a cold AI with a vague task would look for it*.
- **New hub `concepts/planetx-nezha.md`** `[domain:planetx-nezha]`: maps every PlanetX module / Nezha V2 / BPI-Bit-S2 subject to its
  concept section or its exp16 source; index line in `concepts/_INDEX.md`, `generalizes` edge in `_RELATIONS.md`, pointer in
  `nezha.md` and exp16 `CONTEXT.md`. Consolidation of the exp16-only rows waits for a trigger (backlog item *PlanetX / Nezha V2
  knowledge*). Alex: "I want to make sure we are not framing this as student-specific knowledge."
- **Same day, review round** (`refine`): the WS card *File knowledge where a cold AI with a vague task would look for it* promoted to
  `established` by Alex. `04` § Placement gate step 3 reworded: C7 (seed on evidence) now means "create the domain the content needs,
  even for one concept; never structure with no content", replacing "place a lone concept in the closest existing domain", which
  contradicted the card *Categories form by accumulate-then-split…* (reinforced, count 1 → 2).
- **New domain `concepts/bpi-bit-s2.md`** (same day, `extend`): the board's full pin map (edge pin, CircuitPython names, ESP32-S2
  GPIO, onboard parts) from CircuitPython's `pins.c` (main = tag 10.3.0) and the vendor goldfinger diagram, which agree on every row;
  the exp16 driver's comment table checked against both (all ten rows correct).
- **Self-consistency pass** (same day, `refine`): new domain `concepts/microbit-compat.md` (the `Pn` edge-connector concept, out of
  exp16 `CONCLUSIONS.md`, where it waited for a second project); `04` § M3 states that a scope promotion never gates a concept home;
  stale "provisional index" and narration wording fixed in `MONITORING.md`, `concepts/ai-tooling.md`, `concepts/_INDEX.md`, the cycle
  experiment log § 9 and the `experiment-wrapup-to-memory` skill; CP per-frame card points at `circuitpython-runtime-timings.md`.

## 2026-12-16 — cycle 2026-12-16 (`compact`, `split`, `refine`, `extend`)

**Trigger:** six days after cycle 2026-12, two session-start reads were over budget again (`universal/MONITORING.md` 30,965 B, exp16
`CONTEXT.md` 21,019 B), almost all from exp16 board work; backlog items left from cycle 2026-12 (logs and concept files past one read).
Run: one autonomous scheduled run on staged copies in a gitignored working folder (records: `projects/ai-tooling/lifecycle-kit/archive/2026-12-16_cycle/`); baseline = the working
tree at HEAD `6489c6d` plus 4 uncommitted memory files. Method: `concepts/ai-tooling.md § Memory-maintenance cycle`.
**Change:**
- **MONITORING** (`compact`): 19 long entries rewritten in the four-field form, every trigger and action kept; each entry's previous text
  verbatim in `MONITORING_ARCHIVE.md § Live text of entries compacted 2026-12-16`; the "what goes here / what does not" lists moved to
  `CATALOG_CONVENTIONS.md § MONITORING.md register`; entry schema now says about 900 B per entry. 30,965 → 24,633 B.
- **exp16 digest** (`compact`): three older resumption entries and the open-threads bullet moved verbatim to `CONTEXT.history.md`; one
  2026-12-16 line points at `ZERO_READ_BUG.md`. 21,019 → 16,895 B. `CONCLUSIONS.md`: three rows that say they are history only moved to
  `CONCLUSIONS.archive.md`.
- **Log archives** (`split`; window rule, `00-memory-system.mdc § Maintenance` item 8 as staged): exp16 `SESSION_LOG.md` 322,374 → 45,231 B,
  exp14 `SESSION_LOG.md` 106,908 → 51,304 B, this file 120,874 → about 34 KB; older entries verbatim, in order, in `<log>.archive.md`.
- **Concept splits** (`split`): `tooling.md` (60.9 KB) → hub + `tooling-cursor.md`, `tooling-host-testing.md`, `tooling-on-device.md`;
  `circuitpython-runtime-performance.md` (50.5 KB) → + `circuitpython-runtime-timings.md`, `circuitpython-runtime-native.md`; hubs keep a stub
  per moved heading; `_INDEX.md` 19,212 → 17,432 B (long lines in `_INDEX_DETAIL.md`).
- **Staleness** (`refine`): ai-tooling `CONTEXT.md` operating model and kit contents, the high-assurance method path, the central routing line.
- **Guard** (`extend`): `check_budgets.py` reports headroom (`low` under 15%); staged rule wording for headroom and the log window in
  `00-memory-system.mdc § Maintenance` items 7–8 and the file table.
- **Review round** (Alex, 2026-12-16; `refine`, structure): the three staged `00` items accepted. The two directive catalogs lose their
  50 KB file budgets and are never read whole; `DIRECTIVES_INDEX.md` is confirmed as their read path (was `provisional`); each card is
  capped at about 1.4 KB instead (`check_budgets.py` lists longer cards); an index miss is fixed in the index line, and the index splits
  per catalog when it nears its 30 KB budget. Model: the high-assurance persona (265 KB style catalog never read whole, generated index;
  coding directives one file per concept). Alex: "We keep raising the limit and then bump into it soon again." The zero-read
  investigation does not count as a second incident for *instrument stages before speculating* (Alex: exploratory work); a new
  MONITORING entry records reading vendor reference code earlier.
**Fidelity:** 19,387 baseline items (120 directives, 1,424 quotes, 1,294 headings, 16,549 fragments) found by content; every
intentional change a waiver with a reason; archive moves proven verbatim block by block; no new unresolved section reference. Probes:
13 pre-registered, Haiku/low on both arms (46 runs in all) plus four Sonnet/low calibration pairs; every answer correct on every arm, so no regression shown and no gain claimed.
**Record:** `projects/ai-tooling/lifecycle-kit/harness/cycle-2026-12-16/` (instruments); the working records go to
`projects/ai-tooling/lifecycle-kit/archive/` at the switchover.

## 2026-12-10 — directive-index budget 20 → 30 KB (`refine`)

**Trigger:** the index had room for only ~20 new cards (119 cards, 16,964 B at ~143 B per line) right after adoption.
**Change:** `00-memory-system.mdc § Maintenance` item 7, `check_budgets.py` and the cycle checker: `DIRECTIVES_INDEX.md` ≤ 30 KB (Alex:
"If you'd recommend it, I trust your judegment wrt the organization of your internal knowledge and persona."). The generator's cuts are
unchanged; the room is for new cards and, if an index miss calls for it, longer titles or cues. Record: `projects/ai-tooling/lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md § 9`.

## 2026-12-10 — switchover of cycle 2026-12 (`extend`)

**Trigger:** Alex's switchover grant (2026-12-10), plan `§ Switchover` of the cycle.

**Change:** the cycle's final candidate (cycle work of 2026-12-09, the directive index of 2026-12-10, fold-ins of live edits and staged
learnings) mirrored over `ai-persona/.cursor/` without deletions; no file absent versus the baseline `d2f592f`. Commit `f646242`; tags
`persona/pre-2026-12-switch` (state before) and `persona/2026-12-cycle` (state after). SessionStart / Stop hooks and the `/wake` skill
replaced by the staged copies (they read files whole under the size budgets and the catalogs through `DIRECTIVES_INDEX.md`).

**Verification:** claims coverage 100% of the baseline inventory (48 changes waived, each with its reason); no new dangling references;
size budgets within limits; directive index current; `06-destructive-operations.mdc` and `PERMITTED_DESTRUCTIVE_ACTIONS.md`
byte-identical to the baseline; live tree identical to the candidate after the mirror.

**Rollback:** `git revert f646242`, or restore `.cursor/` from tag `persona/pre-2026-12-switch` (removing the cycle's new files then
needs its own deletion grant). The hooks and the skill live outside the repo; their pre-switch originals were backed up before the install.

## 2026-12-10 — directive index (`extend`, structure `provisional`)

**Trigger:** the fold-in raised the size limits of `CODING_PRINCIPLES.md` (50 KB) and `MONITORING.md` (30 KB); Alex (2026-12-09)
expected "we will eventually handle this differently from just raising the limit" and delegated an experiment on the staged copies.

**Change:**
- New generated file `universal/DIRECTIVES_INDEX.md` (one line per card of both catalogs; 118 lines, 16.8 KB) and its generator
  `projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py` (`--check` reports a stale index).
- Read order (`04-multi-project.mdc § M5` steps 1–2, the `00-memory-system.mdc § Active Retrieval` summary): the index + the
  `WORKING_STYLE.md` header lines instead of the two catalogs whole; matching cards opened by line. Marked `provisional` with a watch-for.
- Budgets (`00 § Maintenance` item 7, `check_budgets.py`, both `checker.py` copies): + index ≤ 20 KB; the catalogs keep 50 KB each so the
  whole-file read remains a fallback. Catalog headers and `CATALOG_CONVENTIONS.md`: regenerate the index after a card edit.
  `MONITORING.md`: *Directive index missed a card*.
- No card text changed; no content moved (the index is derived and can be regenerated or dropped).

**Evidence:** 36 paired probe runs, prior snapshot vs this one, no correctness regression; session-start catalog bytes −56% (non-code) /
−77% (code work), tokens per run −10%. Finding: `concepts/ai-tooling.md` § *Generated directive index instead of whole-catalog reads*.

**Watch-for / revert:** a directive that applied was not opened because its index line did not match the task — first miss → record it
and adjust the generator's cut; second miss → restore the whole-catalog reads in M5.

## 2026-12-09 — cycle 2026-12 (`split`, `compact`, `refine`, `extend`)

**Trigger:** the session-start reads no longer fit one Read call (`WORKING_STYLE.md` 125.5 KB, `CODING_PRINCIPLES.md` 127.0 KB, `MONITORING.md` 32.5 KB, `concepts/_INDEX.md` 28.4 KB, central `SESSION_LOG.md` summary + map 12.9 KB, exp16 `CONTEXT.md` 55.0 KB). Alex's scope (2026-12-09): "apply staleness sweeps across the persona, consolidate bloat, fix incorrect aspects, add missing cross links". Run unattended on staged copies of the persona at baseline commit `d2f592f`, one copy per iteration, each checked before the next.

**Change:**
- **Directive cards** (`split`): every `WORKING_STYLE.md` / `CODING_PRINCIPLES.md` row is a card — title, Goal / Evaluate / Act, scope, count, status, Last Applied, siblings. The full Direction text and Notes (incidents, Alex quotes, rationale) moved verbatim to `universal/WORKING_STYLE_EVIDENCE.md` / `CODING_PRINCIPLES_EVIDENCE.md`, under a heading equal to the card title. Catalog conventions (retention, abstraction, import, status) moved verbatim to `universal/CATALOG_CONVENTIONS.md` (provisional; watch-for in its header).
- **Consolidation** (`compact`): five merges, each within one scope tag, counts summed, each absorbed entry kept under its own evidence heading; four placement moves between WS and CP by the placement gate (code shape → CP, collaboration → WS). No `[universal]` promotion.
- **MONITORING** (`compact`): retired entries and the full text of five compacted live entries in `universal/MONITORING_ARCHIVE.md`; *Cold-AI discoverability probes* resolved on its second run and promoted to `concepts/ai-tooling.md` § *Cold-AI retrieval probes*.
- **Concepts** (`split`): `concepts/_INDEX.md` one line per concept (full lines in `concepts/_INDEX_DETAIL.md`); `circuitpython-runtime.md` split into `circuitpython-runtime-{memory,asyncio,performance,language}.md`, the original kept as hub with stub headings so inbound references resolve.
- **exp16** (`compact`): `CONTEXT.md` keeps resumption entries from 2026-12-07 (older ones verbatim in `CONTEXT.history.md`); `CONCLUSIONS.md` dated review sections + § Invalidated verbatim in `CONCLUSIONS.archive.md`.
- **Staleness / correctness / cross-links** (`refine`): table defects and stale header dates fixed; header provenance moved here (I1 section below); project roster status refreshed; references to moved sections re-pointed; new files added to `00-memory-system.mdc § File Architecture` and the central Source-of-truth map.
- **Regrowth guard** (`extend`): size budgets in `00-memory-system.mdc § Maintenance` item 7 and the `04 § M5` health check; checker `projects/ai-tooling/lifecycle-kit/harness/check_budgets.py`; the Claude Code SessionStart hook warns when a file is over budget.
- **Adaptive planning** (`extend`): `reference/flexible-plans-for-ai-execution.md` gained loop bounds, recoverability-keyed defaults, both-levels learning plans and the end-of-planning path + kickoff shape (adapted from the high-assurance persona's plan-authoring rule).
- **Decisions after review** (Alex, 2026-12-09; `refine`): `WORKING_STYLE.md` budget 45 → 50 KB, chosen after comparing with the high-assurance persona, which keeps its style catalog off the read path behind a generated index (that index is the backlog's next step at 50 KB). The WS `[task]` row (Exp16 checkpoint learnings) retired: the plan file it named is gone; row and notes in `WORKING_STYLE_EVIDENCE.md § Retired`, count kept there; retirement rule added to `CATALOG_CONVENTIONS.md`. *Internally iterate a non-trivial plan* promoted to `established`: its own condition (a third distinct planning goal) is met; Alex delegated clear promotions. The maintenance method is a concept, `concepts/ai-tooling.md § Memory-maintenance cycle`, which references the high-assurance persona's method and keeps only this persona's additions.
- **Reference repair** (`refine`): 211 unresolved file references classified (three `sonnet` / `medium` agents, then a stronger-model pass): 3 fixed (two high-assurance paths that moved to `concepts/agent-self/`, one `memory/universal/` path), 5 without a clear successor (backlog), the rest history, generic device files, template names or files outside the persona. Section anchors: four `CODING_PRINCIPLES_EVIDENCE.md` pointers to `WORKING_STYLE.md § Retention` (moved this cycle) now point to `CATALOG_CONVENTIONS.md`; three skill pointers to a `00` section that no longer exists now point to `04-multi-project.mdc § Cold-AI write gate`.

**Result:** `WORKING_STYLE.md` 44.4 KB (budget 50 KB), `CODING_PRINCIPLES.md` 44.2 KB, `MONITORING.md` 23.6 KB, `concepts/_INDEX.md` 17.0 KB, central summary + map 10.1 KB, exp16 `CONTEXT.md` 19.9 KB — each within budget.

**Verification:** claims coverage over 6,948 items of the baseline (119 directives with count, status and Last Applied; incidents; Alex quotes): 100%; 22 items changed on purpose (corrections, re-pointed references, status updates), each recorded with its reason. Paired cold-AI probes (prior vs candidate snapshot, same question; `haiku` main arm, one `sonnet` calibration pair per iteration): no correctness regression. `06-destructive-operations.mdc` and `PERMITTED_DESTRUCTIVE_ACTIONS.md` unchanged.

**Open for Alex:** promotion-due directives that are not clear by the catalogs' own bar — listed in `MAINTENANCE_BACKLOG.md`. Line-length numbers: Alex called WS 120–160 and CP 120–140 (soft cap ~160) "consistent enough"; both stay, with his scope note in each evidence entry.

## 2026-12-09 — cycle 2026-12, I1: relocated directive-header provenance and stale text (`compact`)

**Trigger:** memory-maintenance cycle 2026-12 (plan in the gitignored cycle folder). Always-read files carried header provenance chains, superseded history and resolved questions. **Change:** each block below moved here verbatim; its source now holds the current state only. Retired MONITORING entries moved to `MONITORING_ARCHIVE.md` (with reasons).

### From `WORKING_STYLE.md` header

Last updated: 2026-10-21 (**extend** § Communication Style — when the human owns a framing, critique only). Previously 2026-10-02 (**extend** § Domain-Specific — persist broadly applicable research on a tool/domain, reuse-filtered).

### From `WORKING_STYLE.md` header pointer

*Prior dated provenance entries (2026-04-20 … 2026-09-13) are relocated to `CHANGELOG.md § 2026-09-15 — relocated directive-header provenance` to keep this always-read header lean; per-entry lifecycle detail also lives in each directive's own Notes column.*

### From `WORKING_STYLE.md` scope legend, `[project]` row (corrected: the memory is multi-project since 2026-06-14)

| `[project]` | Specific to this project (Exp14 display library, CircuitPython on YD-RP2040) |

### From `WORKING_STYLE.md § Hypothesis-test directives` (seeded empty 2026-09-07; never used)

## Hypothesis-test directives

Pattern-extraction directives (the tables above) compress to a row because the knowledge is *the behavior*. A second flavor is needed when a new approach is **proposed but not yet observed** — the load-bearing knowledge is *the test*. Do **not** retrofit existing `(experimental)` table rows into this shape.

Seeded empty 2026-09-07 (`reference/10-adaptive-memory-structure.md` §3–4, §11 item 2; plan default R1). First real entry may be `refined` after one use. Watch-for: section stays unused across 3+ structural decisions → F-S4/F-S5, consider MONITORING deferral.

**When to use:** you can *not* name a past instance where the behavior worked; you conjecture it would help. **When not:** a behavior already worked once → pattern-extraction `(experimental)` row instead.

**Six fields** (full prose entry, not a table row):

| Field | Question |
|---|---|
| **Directive** | What action does this prescribe? |
| **Hypothesis** | What falsifiable outcome is this expected to improve? |
| **Confirm signals** (1–3) | What observations would support it? |
| **Refute signals** (1–3) | What observations would refute it? |
| **Re-evaluation trigger** | After N applications / at an event / at next reflection? |
| **Provenance** | Date, motivating observation, status (`hypothesis` / `confirmed` / `refuted` / `refined` / `extended`) |

**Active entries**

_None yet._

### From `CODING_PRINCIPLES.md` header

Last updated: 2026-12-09 (exp16 shared names: new `(experimental)` row *A shared name lives in the module whose scope matches the name*). Prior: 2026-12-09 (exp16 strip `deinit`: new row *Library code carries no logic that exists only for tests*). Prior: 2026-12-02 (exp16 display Tier 2: new `(experimental)` row *A deletion in the user's text is intentional. Do not restore the deleted words*). Prior: 2026-12-02 (exp16 strip: new `(experimental)` row *A similar component uses the existing API shape*). Prior: 2026-12-02 (exp16 strip token: new `(experimental)` row *Match an existing class's behavior unless matching it is cumbersome*). Prior: 2026-12-02 (exp16 ring: *A test substitution stays off the user-facing signature* 3→4, `pixels=` removed). Prior: 2026-11-29 (exp16 motor sign-extend: new `(experimental)` row *A chat clarification of a line also lands beside that line*). Prior: 2026-11-28 (exp16 light: *A test substitution stays off the user-facing signature* 2→3). Prior: 2026-11-20 (exp16 display docstring pass: new `(experimental)` row *Split docstring audiences*; argument-first refinement on *Runtime-validate numeric ...*). Prior: 2026-11-16 (exp16 display bench: new `(experimental)` row *Take a hot-path saving of about 1% when the edit is local*). Prior: 2026-10-20 (exp16 `planetx/button.py`: *Function and method docstrings should be self-contained* 1→2, extended to module docstrings). Prior: 2026-10-20 (exp16 `buttons.py` overflow comment: new `(experimental)` row *When finishing a half-written comment, finish the author's argument*). Prior: 2026-10-12 (exp16 text width: new `(experimental)` row *A test substitution stays off the user-facing signature*). Prior: 2026-10-02 (exp16 display + planetx: new `(experimental)` row *Teaching-library waits use `asyncio.sleep_ms`* — one float per `sleep(seconds)`, not a shorter frame). Prior: 2026-09-29 (exp16 `buttons.py`: teaching-example row refined — named sync and async functions, no lambda; reinforcement 1→2). Prior: 2026-09-29 (exp16 rotation: new `(experimental)` row *Do not make a frequent operation pay to spare an infrequent one*). Prior: 2026-09-29 (exp16 `_sleep_pollable`: *Docstring quality triage* audience axis 4→5 — say other ready coroutines get a chance to run, not "scheduler lap"). Prior: 2026-09-28 (exp16 `lib/buttons.py` `_pump`: new `(experimental)` row *A comment describes the code as it is* — Alex: design history and rejected alternatives belong in the note). Prior: 2026-09-26 (exp16 `Image._scroll_image`: new `(experimental)` row *An edge follows the same formula as the common case* — Alex rejected a snap off the step lattice). Prior: 2026-09-26 (exp16 `lib/display/core.py`: new row *A helper becomes a method only if it reads/writes instance state* — Alex caught two sleep-helper methods on `Display` that never touched `self`, moved to module-level free functions). Prior: 2026-09-25 (exp16 `lib/display/core.py`/`README.md`/`geometry.py` + `ai-notes/design/display-instance-ownership.md`: new row *State the affirmative fact directly; avoid "not X, but Y" / "X rather than Y" contrastive framing* — Alex's direct style correction, established from the start). Prior: 2026-09-21 (exp16 `code_stage1.py` / `code_stage2.py`: same behavior-vs-run-status split as `code_stage3.py` — row 2→3). Prior: 2026-09-21 (exp16 `code_stage3.py`: source describes behavior; run-status stays in adjacent docs — new row). Prior: 2026-09-14 (exp16 `lib/buttons.py` docstring split — *Public object descriptions* 3→4 and *Docstring quality triage* 2→3, both `(experimental)` → `established`; first four-axis pass outside `core.py`. Prior: 2026-09-13 (exp16 `Button()` fail-close — reinforced *Strict input validation on cold call sites is free insurance* 1→2; second distinct primitive after `set_rotation`. Prior: 2026-09-13 (exp16 font-spacing scripts — new `(experimental)` `[user]`-scope row *A named binding implies a degree of freedom; don't extract one the algorithm does not have*, from Alex's question whether `left_bit = 0` would work in `row_bytes_to_column_major`. Prior: 2026-09-12 (exp16 Session 22/24 continuation — new `[universal]`-scope row *Separate build-time policy computation from runtime business logic; ship the derived result as data, not the deriving algorithm*, from the font-inter-glyph-spacing design exploration's storage-layout discussion. Established directly as a stated general principle (Alex's explicit request to "persist a digest as important general guideline"), not yet awaiting a second incident.)

### From `CODING_PRINCIPLES.md` header pointer

*Prior dated provenance entries (2026-04-21 … 2026-09-12) are relocated to `CHANGELOG.md § 2026-09-15 — relocated directive-header provenance` to keep this always-read header lean; per-entry lifecycle detail also lives in each directive's own Notes column.*

### From central `SESSION_LOG.md` living summary — reachability paragraph

**Reachability model (superseded 2026-07-15 — see below)**: ~~central tree lived at `CircuitPython/.cursor/rules/`, symlinked into `Exp14/.cursor/rules` and `Bamboo-Lamp/.cursor/rules`~~. **Current model (2026-07-15)**: the physical rules tree now lives **only** at `CircuitPython/ai-persona/.cursor/rules/`, a dedicated workspace-root folder — no symlinks anywhere. Root cause: Cursor does not deduplicate `alwaysApply: true` rules across workspace roots in a multi-root session (confirmed open bug, no ETA) — the old symlink-fanout meant every co-attached symlinked root re-injected the full rule set, wasting context tokens. **Folder order is not the gating factor** (confirmed 2026-09-11 while planning an unrelated multi-root reorder) — every root is scanned independently regardless of position; detail + sources: `concepts/tooling.md § Cursor .cursor/rules discovery`. Trade-off accepted: persona now loads **only when `ai-persona` is a folder in the active Cursor workspace** (confirmed present in `/Users/alex/Development/Cursor Workspaces/circuitpython.code-workspace`); opening a project folder standalone, bypassing that workspace file, yields zero persona coverage. Full rationale + rejected alternatives: `universal/CHANGELOG.md § 2026-07-15`.

### From central `SESSION_LOG.md` living summary — Bamboo-Lamp paragraph

**Bamboo-Lamp (unified 2026-06-14; reachability superseded 2026-07-15)**: its high-level memory still lives centrally at `projects/bamboo-lamp/`; its technical artifacts (`AI-Notes.md`, `diagrams/`, `open-discussions/`) stay in the `~/Projects/Family/Bamboo-Lamp` repo, linked from `projects/bamboo-lamp/CONTEXT.md`. `Bamboo-Lamp/memory/` still holds only a pointer back to central. **Historical note**: reachability was via a `Bamboo-Lamp/.cursor/rules` symlink → central tree (created + verified resolving 2026-06-14; standalone-open test R-6 PASSED 2026-06-14). **That symlink was deleted 2026-07-15** as part of the dedicated-root move above — R-6's standalone-open guarantee no longer holds. Bamboo-Lamp now reaches the persona only via the combined Cursor workspace (same as every other project).

### From central `SESSION_LOG.md` living summary — Retrieval/placement (confirmed 2026-09-08)

**Retrieval/placement (confirmed 2026-09-08):** June-14 experiment banners dropped. Confirm = one-hop index→domain/project→detail + deterministic placement; evidence exceeded the ~5-addition watch-for with no refute (`power`/`i2c`/`git`; five projects). Dedicated-root attachment remains the 2026-07-15 settlement — not re-opened. See `universal/CHANGELOG.md § 2026-09-08`. Future *new* structure still gets a provisional marker (`00-memory-system.mdc § Content vs structure`).

### From central `SESSION_LOG.md` living summary — Corpus ingest (2026-09-07)

**Corpus ingest (2026-09-07):** complete (gap-close, not a second warm-reset). Durable record: `universal/CHANGELOG.md § 2026-09-07`. PROVISIONAL-marker promotion was left unbundled then; **executed 2026-09-08** (this living-summary block).

### From central `SESSION_LOG.md` living summary — active project status pointers

**Active project status pointers** (detail in each `projects/<slug>/`):
- `circuitpython-exp14-display` — **active**; Phase 3 in progress (P3.1–P3.5 done, P3.6 on-device smoke + P3.7 audit remain). Branch `alex/display-mvp`. See `projects/circuitpython-exp14-display/SESSION_LOG.md`.
- `circuitpython-exp15-microbit` — **active (early)**; Milestone 1 blink set up, on-device run pending board connection. See `projects/circuitpython-exp15-microbit/`.
- `bamboo-lamp` — **active**; standby/sleep-mode design discussion pending; S3-vs-C6 MCU divergence open. See `projects/bamboo-lamp/`.
- `coding-tutor` — **active (knowledge-gathering)**; family `education`. Build an AI tutor persona (distinct from this assisting persona) teaching CircuitPython on micro:bit+Nezha2+PlanetX to student persona "Alice". Setup + Scheiter transcript ingested; **research loop iteration 1 done 2026-07-15** — 17-source corpus downloaded (`CodingTutor/materials/papers/`, git-ignored) + cataloged/triaged/ranked in `CodingTutor/notes-.../05_research-corpus_iteration-1.md` (with a ranked can't-access list for Alex). Next: iteration-2 deep-read/digest T1/T2, then tutor-design guidelines. Design not started. See `projects/coding-tutor/`.
- `circuitpython-exp16-planetx` — **Stage 4 is the open device review (active manifest line `code_stage4b.py`, ring on J2, since 2026-12-06), then Stage 5**; strip/ring docs in `lib/planetx/neopixel.py` are being polished by Alex (2026-12-07). UID `0740D10F1BE9`, CircuitPython 10.3.0. Lux tracks a flashlight; the J2 ring lit yellow; `turn` died on `signed=True` until Sync Lib of the sign-extend fix (source fixed, not re-run). Stage 3 `"loop"` and `"repeat"` already passed. Stage 5 stays commented. A 2026-11-28 side analysis says Todbot's ulab 10× does not speed the 5×5 blit; no board probe. Boot at `projects/circuitpython-exp16-planetx/CONTEXT.md` § Resumption point.
- exp09 / exp11 / exp13 — residue only; no project folder yet (create a `_INDEX.md` row + folder when content surfaces). Exp09 5×5 LUT/icons are prior art consumed by exp16.

### From central `SESSION_LOG.md` — resolved open questions (OQ-MP-1..3)

## Open questions & mandate notes — RESOLVED at the 2026-06-14 warm reset

OQ-MP-1/2/3 (project granularity, promotion autonomy, pre-existing-entry tagging) map to plan decisions D1/D2/D3 — **all closed by Alex 2026-06-14** (see `universal/CHANGELOG.md` warm-reset entry + `working-docs/warm-reset-plan/warm-reset-plan_v1.0.md` §3). DN-MP-1 (new-project-vs-extend heuristic) is now seeded in `projects/_INDEX.md` header, to be refined after 3–5 projects. The `warm reset` mandate has now executed. Verbatim pre-reset text preserved below for provenance:

## Open Questions

| ID | Question | Since | Refs |
|----|----------|-------|------|
| OQ-MP-1 | Project granularity for multi-project layout: per-experiment, per-theme, mixed, or cross-domain families? | 2026-04-17 | `mandates/multi-project.md § OQ1` |
| OQ-MP-2 | Promotion autonomy: propose-only, auto-cross-project with manual universal, or fully agentic with CHANGELOG? | 2026-04-17 | `mandates/multi-project.md § OQ2` |
| OQ-MP-3 | How to tag pre-existing untagged entries at warm-reset time? (Default to active project for TECHNICAL/CONCLUSIONS, `[universal]` for WORKING_STYLE, flag ambiguous.) | 2026-04-17 | `mandates/multi-project.md § OQ3` |

### From central `SESSION_LOG.md` — notes on open mandates (pre-warm-reset)

### Notes on open mandates

The human has declared an **open mandate** for a multi-project memory architecture, triggered by the phrase **"warm reset"**. Full spec at `mandates/multi-project.md`. Do not pre-emptively restructure — wait for the explicit trigger, then follow the pre-flight checklist in that file. OQ-MP-1 through OQ-MP-3 above should be resolved with the human *before* warm reset executes; DN-MP-1 is intentionally deferred until post-warm-reset evidence exists.

### From `projects/_INDEX.md` roster `circuitpython-exp14-display` column 5 (v0)

active

### From `projects/_INDEX.md` roster `circuitpython-exp14-display` column 6 (v0)

2026-06-12

### From `projects/_INDEX.md` roster `circuitpython-exp15-microbit` column 5 (v0)

active (early)

### From `projects/_INDEX.md` roster `bamboo-lamp` column 5 (v0)

active

### From `projects/_INDEX.md` roster `bamboo-lamp` column 6 (v0)

2026-06-14

### From `projects/_INDEX.md` roster `coding-tutor` column 6 (v0)

2026-07-15

### From `projects/_INDEX.md` roster `circuitpython-exp16-planetx` column 5 (v0)

`code_stage4b.py` (ring on J2) is the active manifest line; Stage 4 and 5 are commented. Strip/ring docs are being polished. Encoder read sign-extends without `signed=`; not re-run. Stage 5 commented. 2026-11-28: ulab 10× does not transfer to the 5×5; no board probe.

### From `projects/_INDEX.md` roster `circuitpython-exp16-planetx` column 6 (v0)

2026-12-07

### From `projects/_INDEX.md` roster `ai-tooling` column 6 (v0)

2026-09-27

### From exp14 `CONCLUSIONS.md` header

Last updated: 2026-04-20 (session 3: dropped human-elevation `verified` tier; promotion now depends on independent corroboration — see `00-memory-system.mdc` § Evidence-Status Discipline)

## 2026-11-26 — deploy-tool map (`extend`)

**Trigger:** Exp16 routine copies go through host scripts, and CircuitPythonSync's limits were buried in one long concept. Alex asked for a cold-AI map of which tool lives in which experiment, plus a per-tool note.

**Change:** `concepts/tooling.md` gains § Where the tools live (short table, read first). Sibling notes, same pattern as `tooling-4mb-partitions.md`: `tooling-circuitpythonsync.md`, `tooling-sync-files-to-board.md`, `tooling-sync-lib-to-board.md`. Indexed from `concepts/_INDEX.md`. The 2026-09-12 "copy2 preserved mtimes" clause in the extension concept is corrected to `copyfile` + `os.utime`.

## 2026-10-02 — correction + two concepts in `circuitpython-runtime` (`refine`, `extend`)

**Trigger:** Exp16 `Display.forever` made `async def`; Alex questioned the docstring claim "other tasks still get a turn each round".

**Change:** `concepts/circuitpython-runtime.md` gains *Scheduler ordering and fairness* and *Awaitable detection*. Both indexed in `concepts/_INDEX.md`; three edges in `concepts/_RELATIONS.md`.

**Demotion (M6) / correction:** the 2026-09-13 *Extension (Session 33)* paragraph said `wait_io_event` is "skipped entirely" when the next task is due. Wrong: only the blocking poll is skipped; `wait_io_event(0)` runs every lap. Original text kept, correction appended in the same file. The busy-spin finding stands. `_INDEX.md` line for `sleep(0)` edited to say "blocking poll".

**Directive added (same day):** `WORKING_STYLE.md § Domain-Specific` — persist broadly applicable tool/domain research, reuse-filtered (experimental, 0 reinforcements; Alex's explicit instruction). Probe re-run recipe added to the scheduler concept.

**Verification:** 10.3.0 `modasyncio.c`, `pairheap.c/.h`, `objgenerator.c`; asyncio 3.1.1 `core.py`; host probe (pure-Python scheduler on CPython). On-device `unverified`.

## 2026-09-28 — seed `concepts/sensors.md` (`extend`)

**Trigger:** Exp16 PlanetX light-sensor driver. The 2026-06-15 taxonomy said environmental sensors seed `sensors` when the first curve exists.

**Change:** new `concepts/sensors.md` (PlanetX EF05001 lux curve, one `AnalogIn` sample). `concepts/_INDEX.md` lists it and drops `sensors` from the unseeded candidate line. Buttons stay in `lib/planetx/button.py`.

## 2026-09-21 — exp16 session-log compaction + notes catch-up (`compact`)

**Trigger:** Alex — review 2026-09-20 Exp16 chats and make notes match finished work; completed items keep start/end/result/challenges, not superseded step-by-step progress.

**Change:**

- `projects/circuitpython-exp16-planetx/SESSION_LOG.md` — Sessions 10–50 blow-by-blow collapsed into five completed-work blocks (stages, font, buttons, deploy, vendor). The missing end state was the 2026-09-20 button call shape (`button_a` / `button_c`, `ButtonPair` removed) from chat `1523f597`. Full prose recoverable at git `4a337f4`.
- `CONTEXT.md` resumption point replaced with that current state (the old resumption duplicated the session novel and still said Phase 4 was gated in older entries).
- `CONCLUSIONS.md` font-design novel thinned to the invalidated pre-cutover claim + the live row; K3 row notes the confirm predates the new call shape.
- Promoted the notes-sweep habit: `MONITORING.md` *Stale internal notes after an API change* (2nd occurrence) → `WORKING_STYLE.md § Document Authoring`. Monitoring entry removed.

## 2026-09-16 — `extend` + invariant `refine`: in-tree `lifecycle-kit/` for the meta project (C8 exception)

**Trigger:** Alex — preserve the reusable memory-lifecycle machinery durably before clearing the gitignored `ai-notes/` working store; decided (with rationale) it should live co-located under `projects/ai-tooling/`.

**Change** (Content-Hierarchy **Level 3** foundational-rule refinement — made deliberately, at explicit human direction, with a stated rationale; reversible):

- **Invariant refined** (`00-memory-system.mdc § File Architecture` + the Layout blurb): the "project repos hold heavy artifacts, linked never copied (C8)" rule now carries **one documented exception** — a *meta project whose "repo" is the persona itself* (e.g. `ai-tooling`) has no external original, so its durable, re-runnable artifacts live **in-tree** under `projects/<slug>/lifecycle-kit/` and are pointed-to from `CONTEXT.md § Entry points` (never read at session start). Rationale: C8 guards against a memory-copy diverging from an external original; with no external original there is nothing to diverge from — the in-tree copy *is* the original. Scope-limited to durable re-runnable assets; ephemeral scratch still belongs in gitignored `ai-notes/`.
- **New `memory/projects/ai-tooling/lifecycle-kit/`** (`extend`): `README.md` (how-to-repeat + method pointers + evolved-persona adjustments), `launcher-prompt.md`, `harness/{run_probe.py,probe-pool-v1.md}`, `archive/{2026-09_EXPERIMENT-LOG.md,2026-09_final-probe-VERDICT.md}` — byte-identical copies lifted out of the gitignored `ai-notes/2026-09_CPy-full_memory_lifecycle/` before its cleanup. G10-sanitized (no stored key; `run_probe.py` reads `CURSOR_API_KEY` from env).
- **Repointed** ~10 durable pointers (this file, `projects/ai-tooling/{CONTEXT,SESSION_LOG}.md`, `concepts/ai-tooling.md`, `MONITORING.md`) from the `ai-notes/` path to the in-tree kit; purely historical mentions annotated, not chased.
- **Follows:** the gitignored `ai-notes/2026-09_CPy-full_memory_lifecycle/` scratch (`plan/`, `baseline/`, `eval/` traces, `ledger/`, HUMAN-REVIEW-DIGEST, WRAP-STATE) is now redundant with durable memory → human-run cleanup (`06`).

