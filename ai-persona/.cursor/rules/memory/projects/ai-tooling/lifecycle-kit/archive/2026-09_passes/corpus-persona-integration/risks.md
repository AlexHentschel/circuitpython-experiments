# Risk register — irreducible a-priori calls

**Dated:** 2026-09-07. Produced at planning-loop close (`plan-refinement-loop.md` §3.7).
**Scope:** items execution **cannot** settle by copying files or grepping. Known-unknowns that `cmp`/mtime *will* settle are in `plan_v1.0.md` Open, not here.

If a high-risk item is absent from the plan, it is flagged **MISSING**. None were missing. At execution (plan defaults, not a per-item Alex pick): **R1/R2 DECIDED**; **R3 still OPEN** (separate user-gated lifecycle pass).

---

## R1 — Hypothesis-test section now vs later

**Assumption/choice:** 10-ADAPTIVE-MEMORY-STRUCTURE §3–4, §11 item 2: bootstrap a dedicated WS section for six-field hypothesis-test directives, even if empty.

**Why execution won’t settle it:** whether the ceremony pays (F-S5: bookkeeping > friction prevented) is a taste/load call. Running P2 both ways still requires picking a default.

**Blast radius if wrong:**

- Seed now, unused: decorative section (F-S4), mild noise in an always-read file.
- Defer: next structural experiment is authored as a pattern-extraction row again; confirm/refute signals never get a home.

**Disposition:** **DECIDED 2026-09-07** (plan default). Seeded empty `WORKING_STYLE.md` § Hypothesis-test directives + 6-field template. Existing `(experimental)` table rows not retrofitted. First real six-field entry not yet authored.

**Hedge:** first hypothesis-test entry is allowed to be `refined` after one use (10 §11 item 5).

---

## R2 — Copy `host-adaptation-claude-code.md` into `reference/`

**Assumption/choice:** shelf completeness vs parsimony. This persona is Cursor-hosted; no port is requested.

**Why execution won’t settle it:** unused capabilities don’t become “wrong”; they only cost retrieval noise.

**Blast radius:** ~11 kB on the shelf; COLLABORATOR_GUIDE must not imply Claude Code is active.

**Disposition:** **DECIDED 2026-09-07** (plan default). Copied to `reference/host-adaptation-claude-code.md`, labelled **NOT INSTANTIATED**. COLLABORATOR_GUIDE does not imply Claude Code is active.

---

## R3 — Bundle MAINTENANCE_BACKLOG “drop PROVISIONAL marker”

**Assumption/choice:** concepts/projects PROVISIONAL watch-for has been exceeded (git + i2c + power domains; 2026-07-15 recommendation: worth running).

**Why execution won’t settle it:** that is a **user-gated memory-lifecycle iteration**, different target (confirm structure), not corpus ingest. Folding it in is a scope expansion.

**Blast radius if bundled:** Level-2 header edits across `_INDEX` + `04-multi-project.mdc`; easy to do, easy to mix with ingest and lose the “deliberate compaction” property.

**Disposition:** **still OPEN** for Alex. Ingest did **not** drop the markers (P4 forbid). `memory/MAINTENANCE_BACKLOG.md` remains the home; needs a **fresh** explicit grant.

---

## Not in this register (execution-resolvable — settled 2026-09-07)

- `02` / `05` / `destructive-operations.md` were byte-identical to corpus before header wrap (`cmp` at P0/P1).
- P2 wording landed (working-notes + plan-refinement Workflow rows; hypothesis-test section; PR altitude).
- Corpus mtimes unchanged vs planning (P0).
