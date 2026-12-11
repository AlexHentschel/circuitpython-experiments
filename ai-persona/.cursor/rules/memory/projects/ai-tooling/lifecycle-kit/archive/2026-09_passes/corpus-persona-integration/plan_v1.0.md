# Plan v1.0 — ingest corpus learnings into this running persona

**Status:** **executed 2026-09-07** (Alex grant: “Please execute. Sign-off granted.”). Planning loop had closed the same day. Provenance: `memory/universal/CHANGELOG.md § 2026-09-07`.

**Dated:** 2026-09-07 (`date '+%Y-%m-%d'`).
**Corpus (recipe, read-only):** `/Users/alex/Git/rnd-ai-skills/generalized-agent-learnings/`
**Persona (house):** `/Users/alex/Development/VsCode/CircuitPython/ai-persona/.cursor/rules/`
**Substance inventory:** `analysis/gap-matrix.md`
**Loop:** `META.md`. Prior drafts: `plan_v0.0.md` → `plan_v0.1.md`.

**One-line purpose:** Close the *operational* gap between the current corpus and this already-running multi-project persona, without treating the corpus as source of truth and without a second warm-reset.

---

## Layered commitment

### Fix (changes escalate)

| Item | Statement |
|---|---|
| **Target** | A cold session on this persona can *apply* current corpus disciplines (working notes, plan-refinement, cold-AI, destructive-ops, adaptive-structure *as adapted here*) without opening the live corpus, and without losing persona-evolved deviations. |
| **Constraints** | Preserve-list in `analysis/gap-matrix.md` § D. Always-on stays lean (no new `.mdc`; no 5th `03-triggers` item). Compaction is not a side effect. Destructive-ops hard gate unchanged. Corpus remains read-only. `reference/` copies are **snapshots**, not house SOT. |
| **Known unknowns** | See Open below + `risks.md`. |
| **Checkpoints** | After each phase: Observe (what the copy/`cmp`/grep showed) → Evaluate (does it change targets/constraints/criteria?) → Revise audibly or state no-change → Continue. Include **criteria-revision**: are “shelf exists” and “directive fires” still the right success tests? |
| **Exit ramps** | Stop and escalate if a copy would overwrite a *locally adapted* reference body (not just a header); if a proposed always-on edit fights `03-triggers` brevity; if execution wants to restructure `memory/` layout; if preserve-list items are in the change set. |
| **Authority** | Agent: additive `reference/` copies, `cmp`-identical refreshes, fireable WS/MONITORING pointers, hygiene that restores documented 2026-07-15 reachability. **Alex:** anything on the preserve-list, new always-injected rules, bundling MAINTENANCE_BACKLOG, scope expansion, target revision. |

### Provisional (expected to evolve)

- **Approach:** four-phase gap-close (shelf → fireable cues → hygiene/router → verify). Order is a hypothesis: shelf first so directives can point at local files.
- **Initial success criteria:** (1) every § B “Copy/Refresh” file exists under `reference/` with a durable-copy header naming corpus path + snapshot date `2026-09-07`; (2) grep finds fireable pointers for working-notes, plan-refinement, hypothesis-test *section or explicit deferral*; (3) `00.mdc` no longer states live symlink-fanout as current reachability; (4) preserve-list items unchanged; (5) claims-coverage: every gap-matrix row has a disposition in CHANGELOG or this plan’s execution note.

### Open (decide at execution) — **settled 2026-09-07**

- Exact `cp`/`cmp` set: corpus mtimes unchanged vs planning; `02` / `05` / `destructive-operations` byte-identical before header wrap.
- Directive wording: landed in `WORKING_STYLE.md` / `MONITORING.md` (see CHANGELOG § 2026-09-07).
- Hypothesis-test: **R1 default** — seeded empty WS section (`risks.md`).
- `host-adaptation-claude-code.md`: **R2 default** — copied, labelled not instantiated (`risks.md`).
- R3 (drop PROVISIONAL): **not** bundled; still OPEN for a fresh grant.

---

## Preserve-list (constraint — do not “fix”)

Do **not**: restore human-elevation `verified`; flatten back to TECHNICAL.md; split concepts into per-concept files; re-run `11-MULTI-PROJECT-BOOTSTRAP.md`; restore symlink-fanout; add `~/.cursor/persona-builds/`; dump 09/10/11 into always-injected rules; copy `writes-thinks-speaks.md` / corpus `README.md` / `EXTRACTION-PLAN.md` as live house docs; treat this as 08 Genesis.

---

## Phases (purposes, not step scripts)

Shape of file edits is **open**. Each phase ends with the checkpoint above. Skip a phase only with an audible “nothing to do, evidence: …”.

### P0 — Template-fit (already done in planning)

Confirm corpus is an adaptable prior; inventory is `analysis/gap-matrix.md`. Re-run P0 only if execution starts on a later date and corpus mtimes are newer than 2026-09-07.

**Exit if:** Alex rejects the preserve-list or wants a layout restructure instead.

### P1 — Reference shelf (capabilities)

**Target:** `reference/` is a dated snapshot of the current recipe, including files this persona never copied.

**In:** copy/refresh per gap-matrix § B. Keep/add a short durable-copy header: snapshot date, live corpus path, “recipe not house SOT”.

**Out:** `writes-thinks-speaks`, `EXTRACTION-PLAN`, corpus `README`, `exemplary-artifacts/` (optional one-line pointer only).

**How-to-check:** `ls reference/` vs § B; `cmp` for same-size pairs.

### P2 — Fireable cues (content, not new structure)

**Target:** a cold session hits the new disciplines from WS / MONITORING / existing `.mdc`, with pointers into `reference/`.

**Minimum set (targets):**

1. Working-notes-lean-context — `[user]` Workflow: multi-session or context-heavy tasks persist NOTES+INDEX; chat is cache.
2. Plan-refinement-loop — `[user]`: non-trivial plans iterate internally; present v1.0; don’t market meta-jargon.
3. Hypothesis-test flavor — either a dedicated WS section (empty + 6-field template) **or** an explicit dated deferral in MONITORING (`risks.md` R1).
4. Self-confirmation loop — fold into cold-AI Notes / working-notes cue; not a 5th trigger.
5. PR vs commit altitude — extend existing commit-message row; **keep** Alex’s commit *format*.
6. 09 Attempt 4 — MONITORING (quality-risk of shallow offload), not a standing “always delegate memory” rule.

**Out:** new `.mdc`; duplicating Effective Behavioral Guidelines as a second Retention table (pointer only).

**How-to-check:** grep WS/MONITORING for the six names; `03-memory-update-triggers.mdc` still has four items.

### P3 — Hygiene + human router

**Target:** always-injected text and COLLABORATOR_GUIDE match *current* reachability and the new shelf.

- `00.mdc`: replace live “symlink (C4)” claim with dedicated-root model (SESSION_LOG 2026-07-15). Historical mention OK if marked superseded.
- Sweep `~/Developed/AI/generalized-agent-learnings` → Git path, or “see `reference/`”.
- COLLABORATOR_GUIDE: one table of on-demand `reference/` capabilities (working notes, plan loop, host-portability, 09/10/11 as recipe). Do not turn it into `00-OVERVIEW.md`.

**How-to-check:** grep `symlink` / `Developed/AI` in `.mdc` + WS + COLLABORATOR_GUIDE; read the Guide’s new table cold.

### P4 — Verify + log (no compaction)

**Target:** no-loss and provenance.

- Claims-coverage against gap-matrix rows (relocated OK; vanished not).
- CHANGELOG entry (structural: shelf extend + cue extend + hygiene).
- Central SESSION_LOG one-liner + this notes folder path.
- Do **not** drop the concepts/projects PROVISIONAL markers as a side effect (`risks.md` R3).

**Done when:** criteria (provisional) still hold, or were revised at a checkpoint with reason; diminishing returns (no revision + no known-unknown discharged).

---

## Initial success criteria (revisable)

A later session can check mechanically:

```
ls .cursor/rules/reference/ | sort
grep -n "working-notes\|plan-refinement\|Hypothesis-test\|Self-confirmation" .cursor/rules/memory/universal/WORKING_STYLE.md
grep -c "^- \*\*" .cursor/rules/03-memory-update-triggers.mdc   # still four checks
grep -n "symlink" .cursor/rules/00-memory-system.mdc
```

Plus a 30-second cold read of COLLABORATOR_GUIDE: can a human find “where is the working-notes discipline?” in one hop.

---

## Termination

- **Success:** P4 criteria hold; preserve-list intact.
- **Diminishing returns:** checkpoint says no-change and no known-unknown left.
- **Escalate:** any preserve-list pressure, or desire to restructure `memory/`.

---

## Cross-references

- `analysis/gap-matrix.md` — evidence for each include/exclude.
- `risks.md` — calls execution will not settle.
- `META.md` — how this file was produced.
- Persona: `00-memory-system.mdc`, `04-multi-project.mdc`, `WORKING_STYLE.md`, central `SESSION_LOG.md`.
- Corpus: `README.md` (create vs adopt; recipe vs house), `10-ADAPTIVE-MEMORY-STRUCTURE.md`, `11-MULTI-PROJECT-BOOTSTRAP.md`.
