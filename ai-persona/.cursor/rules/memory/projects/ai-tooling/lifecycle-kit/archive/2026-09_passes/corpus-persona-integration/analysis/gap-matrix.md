# Gap matrix — corpus vs this persona

**Dated:** 2026-09-07 (planning inventory). **Current status:** ingest **executed** same day — this file is the *pre-execution* classification, not a to-do. Dispositions: `analysis/p4-claims-coverage.md`. Do not treat § B/C as still-open work.

**How to read (historical):** each corpus file is one row. *Operational* = a cold session already fires the behavior from always-injected rules and/or WORKING_STYLE without needing the corpus. *Shelf* = a durable copy exists under `reference/`. *Do-not-apply* = corpus content that would regress a persona-evolved deviation.

**Corpus root:** `/Users/alex/Git/rnd-ai-skills/generalized-agent-learnings/`
**Persona root:** `/Users/alex/Development/VsCode/CircuitPython/ai-persona/.cursor/rules/`

At planning time, corpus mtimes clustered 2026-09-01 and 2026-09-04; `pull-request-and-commit-message-authoring.md` was 2026-09-07 15:53. Persona `reference/` copies of 00–08 + cold-ai + flexible-plans were 2026-07-15 except `destructive-operations.md` (2026-09-04). **After execution:** 21 snapshot files under `reference/` dated 2026-09-07. P0: corpus mtimes unchanged vs planning; `02` / `05` / `destructive-operations` were byte-identical before header wrap.

---

## A. Already operational (do not re-bootstrap)

These are in the house. Refresh the *shelf copy* if stale; do not re-derive as if Genesis.

| Corpus item | Where it already lives | Note |
|---|---|---|
| 00–08 core architecture (files, retrieval, triggers, failure catalog) | always-injected `00`–`04` + `reference/00`–`08` | Persona *evolved* past the single-project TECHNICAL.md layout |
| Memory-update crowding / Attempt 3 checklist | `03-memory-update-triggers.mdc` (4 items; file itself forbids a 5th) | 09 Attempt 3 done; Attempt 4 (sub-agent reflection) is **not** a directive |
| Destructive-ops hard gate + F11 | `06-destructive-operations.mdc`, ledger, WS HARD GATE, `reference/destructive-operations.md` | Instantiated 2026-09-04. Core established |
| Cold-AI write-time gate | WS Core Principle + `reference/cold-ai-paradigm.md` | Copy is 2026-06-14 verbatim + local header; corpus body same origin |
| Flexible-plan layered commitment | WS Core Principle + siblings *targets-not-shape* + *reflect at checkpoints* | Same: 2026-06-14 copy |
| Multi-project layout (11 executed, adapted) | `04-multi-project.mdc`, `memory/{universal,projects,concepts,crossref}/` | Warm reset 2026-06-14. **Not** 11's literal tree (see § D) |
| Evidence-status without human `verified` | `00-memory-system.mdc` Evidence-Status Discipline | **Deliberate deviation** from corpus 01/04. Do not restore `verified` |
| CODING_PRINCIPLES / MONITORING / PATTERNS / MAINTENANCE_BACKLOG | `memory/universal/` | Persona-evolved; corpus 01 still describes a 5-file flat memory |
| Dedicated `ai-persona` workspace root | central SESSION_LOG 2026-07-15 | **Deliberate deviation** from 11's symlink-fanout. Cursor does not dedupe `alwaysApply` across roots |
| Effective Behavioral Guidelines (target / evaluate / act / goal) | WS Retention + `00` update rule 8 + most WS table rows | Not on the shelf as a named file |
| Commit-message *format* (Alex) | WS § Document Authoring | Overlaps corpus PR/commit doc §2 only in spirit; Alex's format is instruction-level |

---

## B. Shelf stale or missing (capability copies)

**Planning inventory — executed.** After P1, every Copy/Refresh row is on the 2026-09-07 `reference/` shelf; Out-rows were not copied. Details: `analysis/p4-claims-coverage.md` § B.

Refresh/copy into `reference/` was the plan move. Label as **corpus snapshot dated 2026-09-07**, not as persona SOT. Corpus snapshots *will* still say TECHNICAL.md and `verified` — that is the recipe, not the house. COLLABORATOR_GUIDE / `00.mdc` stay the house SOT.

| Corpus file | Persona `reference/` | Delta | Integration move |
|---|---|---|---|
| `00-OVERVIEW.md` | stale (5551 vs 12853 B) | Corpus added 09–11, named docs, destructive-ops, host-portability, create-vs-adopt | Replace copy; keep local “durable copy” header |
| `01-MEMORY-SYSTEM.md` | stale (+1551 B corpus) | Ledger file; still has `verified` + TECHNICAL + old session-start order | Replace copy. **Do not** port those three into `00.mdc` |
| `02-INTERACTION-STYLE.md` | same size | Treat as in sync pending byte-identical check at execution | `cmp` then skip or refresh |
| `03-SELF-IMPROVEMENT.md` | +126 B corpus | Tiny; likely cross-ref | Refresh |
| `04-EVIDENCE-AND-VALIDATION.md` | +1524 B corpus | New **Self-Confirmation Loop** + pointer to working-notes | Refresh. Operationalize the loop as a WS/notes cue (Phase 2), not as restoring `verified` |
| `05-CODE-AND-DOCUMENTS.md` | same size | In sync pending `cmp` | `cmp` |
| `06-FAILURE-MODES.md` | missing **F11** | Persona copy stops at F10 | Replace copy. F11 already operational via 06.mdc; shelf should match |
| `07-META-LEARNINGS.md` | missing silence≠permission / F11 xrefs | Refresh | |
| `08-BOOTSTRAPPING.md` | missing create-vs-adopt, host shape, destructive-ops at Genesis | Refresh. Persona is *adopting*, not creating — 08 remains recipe for *other* personas |
| `09-RECURSIVE-LEARNING.md` | **absent** | Attempt 3 done; Attempt 4 + recursive principle not fireable | **Copy to shelf.** Operationalize Attempt 4 as MONITORING or `(experimental)` WS (Phase 2) |
| `10-ADAPTIVE-MEMORY-STRUCTURE.md` | **absent** | Content/structure named distinction; hypothesis-test 6-field; provisional+watch-for; F-S1..5 | **Copy.** Warm reset already used provisional+watch-for on concepts/_INDEX. Missing: named distinction in `00.mdc`, hypothesis-test *section* in WS, recursive experiment-claim gate as fireable (cold-ai copy already describes it) |
| `11-MULTI-PROJECT-BOOTSTRAP.md` | **absent** | Literal 11 ≠ this persona’s adapted 11 | **Copy as recipe.** Do **not** execute 11 again. See § D |
| `working-notes-lean-context.md` | **absent** | Chat-as-cache; NOTES+INDEX; spec vs notes; wrap long output; resume lean | **Copy.** Operationalize as `[user]` Workflow directive (this session is incident 1) |
| `plan-refinement-loop.md` | **absent** | Used 2026-06-15 to *author the corpus file*; not a standing fireable cue | **Copy.** Operationalize: when drafting a non-trivial plan, run the loop internally; surface only v1.0 + cap |
| `Effective Behavioral Guidelines.md` | **absent** | Mostly already in WS Retention | **Copy** as the named calibration; add a one-line pointer from WS Retention (no duplicate table) |
| `host-portability.md` | **absent** | Four primitives; already cited by destructive-ops | **Copy.** Capability-only unless a port is requested |
| `host-adaptation-claude-code.md` | **absent** | Worked Claude Code instance | **Copy** (cheap). Do not instantiate Claude Code files |
| `pull-request-and-commit-message-authoring.md` | **absent** (new 2026-09-07) | Two-audience altitude; PR body hygiene; safety rules | **Copy.** Extend WS commit-message row with PR altitude; do not replace Alex’s commit *format* |
| `cold-ai-paradigm.md` | present; corpus *smaller* (−654 B) | Persona has durable-copy HTML comment + 2026-06-14 local xref note | Refresh body from corpus; **keep** local header; rewrite stale `~/Developed/AI/…` path |
| `Flexible Plans for AI Execution.md` | present; corpus *smaller* (−589 B) | Same header pattern | Same treatment |
| `destructive-operations.md` | same size 2026-09-04 | In sync | `cmp` only |
| `writes-thinks-speaks.md` | absent | Precursor absorbed by cold-ai | **Do not copy** unless a lineage need appears. Pointer from cold-ai is enough |
| `README.md` / `EXTRACTION-PLAN.md` | absent | Router / archival extraction plan | **Do not copy** into persona (corpus-only). COLLABORATOR_GUIDE is the human router for *this* house |
| `exemplary-artifacts/` | absent | Warm-reset META instance | Optional pointer in COLLABORATOR_GUIDE / reference README; don’t duplicate the artefact |

---

## C. Operational gaps (behavior not yet fireable)

**Planning inventory — executed.** After P2/P3 these cues fire from WS / `00.mdc` / MONITORING. Details: `analysis/p4-claims-coverage.md` § C.

Even after shelf copies, a cold session would not *do* these unless a directive / always-on cue existed — that was the P2/P3 target.

| Gap | Evidence | Proposed home (hypothesis, not mandate) |
|---|---|---|
| Working-notes discipline | Exp16 has `ai-notes/` but persona has no standing rule; this session had to load the corpus file from scratch | WS § Workflow `[user]`: for multi-session or context-heavy tasks, persist NOTES+INDEX under an agreed `ai-notes/<slug>/`; chat is cache. Pointer to `reference/working-notes-lean-context.md` |
| Plan-refinement loop as default for non-trivial plans | One `[tooling]` session authored the corpus file; later Exp16 used a local variant | WS Core or Workflow `[user]`: internally iterate; present v1.0; ask cap only if not implied. Pointer to `reference/plan-refinement-loop.md` |
| Hypothesis-test directive flavor | Named in cold-ai copy; **no** `## Hypothesis-test directives` in WS; PROVISIONAL markers exist on concepts/projects indexes without the 6-field parent directive | WS new section (10 §11 bootstrap #2) + keep existing `(experimental)` table flavor for pattern-extraction. Do not force every `(experimental)` row into six fields |
| Content vs structure *named* in always-on memory rule | `00.mdc` has Content Hierarchy levels 0–3 but not the library-analogy names; 10 treats naming as load-bearing | One short paragraph in `00.mdc` File Architecture or Maintenance — not a new `.mdc` |
| Self-confirmation loop | New in corpus 04; working-notes §2 already states it | Fold into cold-AI gate Notes + working-notes directive; do not add a 5th `03-triggers` item (`03` explicitly forbids it) |
| 09 Attempt 4 (sub-agent for memory/reflection) | Emergent, endorsed in corpus; not a persona directive. Risk: shallow offload | MONITORING first (single-incident, quality-risk). Promote only after a second use with quality check |
| Corpus path drift | `reference/cold-ai-paradigm.md` header: `~/Developed/AI/…`. Live path is `/Users/alex/Git/rnd-ai-skills/generalized-agent-learnings/` | Sweep headers + COLLABORATOR_GUIDE. Prefer: corpus = optional live recipe; `reference/` = durable |
| Stale reachability in `00.mdc` | Still says “reachable via `.cursor/rules` symlink (C4)”. Superseded 2026-07-15 dedicated-root | Hygiene fix in Phase 3. Not a corpus item — persona-internal drift |
| PR description altitude | WS has commit format only | Extend that row or add sibling; keep Alex format for commits |

---

## D. Do not apply (persona-evolved / inherited-spec conflicts)

Corpus or 11 text that **loses** if treated as SOT. Recorded so execution cannot “fix” them.

| Item | Corpus says | Persona decided | Why preserve |
|---|---|---|---|
| Human-elevation `verified` tier | 01 / 04 validation gate | Dropped; promotion by independent corroboration | User is not CircuitPython domain authority (WS *scope-transfer check*) |
| Flat TECHNICAL.md | 01 / 00-OVERVIEW / 08 templates | Concept graph, D8: one `concepts/<domain>.md` with `### concept` | Warm reset; accumulate-then-split. 11’s *per-concept files* are a later graduation, not the current shape |
| 11 placement gate (coding/ / review-patterns/) | Finance-protocol-shaped | CircuitPython placement gate in `04-multi-project.mdc` | Different domain; gate already works |
| Symlink-fanout / R-6 standalone-open | 11 self-containment via per-repo `.cursor/rules` symlinks | Dedicated `ai-persona` root only (2026-07-15) | Cursor `alwaysApply` duplication bug |
| `~/.cursor/persona-builds/` + ban on absolute paths into other personas | 11 §3.2 | Not used. Some absolute paths remain (corpus, Exp14 `lib/display`) | Build-scratch model never instantiated; absolute paths to *this machine’s* projects are a different hazard |
| Restore 08 Genesis as if persona were new | 08 first-session template | This is an *adopting* persona | README create-vs-adopt split |
| Dump 09/10/11 into always-injected `.mdc` | — | Always-on stays lean (03: four triggers max) | Salience crowding |
| Copy `writes-thinks-speaks` as a live mode guide | precursor | Absorbed by cold-ai | F10 duplication |
| New always-on destructive-ops (already have stub) | 08 Genesis | Done 2026-09-04 | No-op |
| Fold MAINTENANCE_BACKLOG “drop PROVISIONAL marker” into this plan | — | Open backlog item, user-gated lifecycle iteration | Different target (confirm structure), not corpus ingest. **Escalate** if Alex wants it bundled |

---

## E. Persona-internal drift in scope of a hygiene pass

**Planning note (now done).** These were lying to a cold reader; P3 fixed them:

- `00-memory-system.mdc` claimed live symlink reachability (C4) — now dedicated-root, historical only. Same lie in `04-multi-project.mdc` also fixed.
- `reference/` durable-copy headers now point at `/Users/alex/Git/rnd-ai-skills/generalized-agent-learnings/` (snapshot date 2026-09-07). Historical `~/Developed/AI/…` strings in old SESSION_LOG / “Previous:” blocks retained on purpose (F1/F10).
- Living summary, `00.mdc`, and COLLABORATOR_GUIDE agree: persona loads only when `ai-persona` is in the open Cursor workspace.

---

## F. How to check this matrix later

Post-execution (2026-09-07): these checks hold. Re-run only if a later corpus ingest is granted.

1. `ls` corpus vs `reference/`: every § B “Copy” file exists; every § D file is *not* treated as SOT in `.mdc`.
2. Grep WS for working-notes / plan-refinement / Hypothesis-test section.
3. Grep `00.mdc` for “symlink” — historical, not live C4.
4. Grep `verified` in always-injected rules — still no human-elevation tier (except quoting the corpus snapshot).
