# Process artefact — corpus → persona integration plan

**Authored:** 2026-09-07. **Status:** closed (v1.0 **executed** 2026-09-07). Do not re-run the planning loop or re-ingest.

## Cold-AI onboarding (read first, then act)

Must-read, in order:

1. This file (loop governance + deviations).
2. Corpus `plan-refinement-loop.md` (process).
3. Corpus / persona `Flexible Plans for AI Execution.md` / `reference/flexible-plans-for-ai-execution.md`.
4. Corpus / persona `cold-ai-paradigm.md` / `reference/cold-ai-paradigm.md`.
5. Current plan: `plan_v1.0.md` (if looping, the highest `plan_v0.X.md` not yet reviewed).
6. Substance input: `analysis/gap-matrix.md`.

Read-as-needed: corpus `README.md`, `10-ADAPTIVE-MEMORY-STRUCTURE.md`, `11-MULTI-PROJECT-BOOTSTRAP.md`, `working-notes-lean-context.md`, `Effective Behavioral Guidelines.md`; persona `00-memory-system.mdc`, `04-multi-project.mdc`, `WORKING_STYLE.md`, central `SESSION_LOG.md` living summary.

A cold chat with only these files should know: ingest already ran under Alex’s grant; remaining open item is **R3** (drop PROVISIONAL markers) and needs a **fresh** grant. Do not re-execute P0–P4.

## Instance adaptation

| Knob | This instance |
|---|---|
| Location | `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/corpus-persona-integration/` |
| Naming | `plan_vX.Y.md` + `notes_vX.Y.md`; close → `plan_v1.0.md` + `risks.md` |
| Hard cap | **4 minor versions** (`v0.0`…`v0.4`). See deviations. |
| R1 specialization | Does the plan **close the operational gap** (cold session can *apply* new corpus disciplines) **without overwriting persona-evolved deviations**? Corpus is an **adaptable prior**, not SOT. |
| Extra lenses | **Preserve-list check** (do-not-apply items from `analysis/gap-matrix.md` stay out). |
| Design rubric | No separate rubric file. R1 checks against the gap-matrix + preserve-list. |
| Sub-agents | Not used. Extraction volume was tractable in-parent after inventory. |
| Experiment log | Not used. |
| Risk register | Yes, at close (`risks.md`). |

## Deviations from `plan-refinement-loop.md` (with rationale)

1. **Cap not user-confirmed.** User asked to iterate internally and present only a high-level final summary. Asking for N would have been the process interruption they declined for drafts. Default cap = 4. *Invariant kept:* a bound exists.
2. **No sub-agents.** Loop §5 cost-gate: inform before costly fleets. Inventory + targeted reads were enough; a crawl would duplicate into this window.
3. **Fewer persisted intermediate plans than the cap.** Loop stopped at v0.1→v1.0 after a confirm pass (`notes_v0.2.md`), not at v0.4.

## Invariants (not dropped)

- Cold-AI gate on every artefact in this folder.
- Flexible-plans layered commitment in `plan_v1.0.md`.
- Convergence bound.
- Audit trail: v0.0, v0.1, notes, v1.0.
- Authority decisions recorded in `risks.md` (R1/R2 decided at execution via plan defaults; R3 still OPEN).

## Communication

Internal jargon (`meta-plan`, R1/R2/R3) stays in this folder. User-facing: high-level summary of `plan_v1.0.md` only.
