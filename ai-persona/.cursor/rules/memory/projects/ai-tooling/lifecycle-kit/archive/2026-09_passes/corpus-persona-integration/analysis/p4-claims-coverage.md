# P4 claims-coverage — corpus ingest 2026-09-07

**Status:** complete (ingest 2026-09-07). **Check:** every gap-matrix row has a disposition. Relocated OK; vanished not. Gap-matrix body is the planning inventory; this file is current disposition.

## § A already-operational

| Item | Disposition |
|---|---|
| 00–08 core | Unchanged as house; shelf refreshed |
| Attempt 3 checklist | Unchanged (`03-triggers`, 4 items) |
| Destructive-ops + F11 | Unchanged operational; shelf refreshed |
| Cold-AI gate | Notes path-hygiene; body snapshot refreshed |
| Flexible-plans | Notes pointer to plan-refinement sibling; body snapshot refreshed |
| Multi-project layout | Unchanged (not re-run 11) |
| No `verified` tier | Intact (`00.mdc` Evidence-Status) |
| CODING_PRINCIPLES / MONITORING / PATTERNS / backlog | Intact; MONITORING gained Attempt-4 watch |
| Dedicated `ai-persona` root | Now also stated in `00.mdc` / `04.mdc` / COLLABORATOR_GUIDE (was living-summary only) |
| EBG target/evaluate/act | Retention pointer + shelf copy |
| Alex commit format | Intact; PR altitude added to same row |

## § B shelf

All Copy/Refresh rows exist under `reference/` with 2026-09-07 headers. Out-rows (`writes-thinks-speaks`, corpus README, EXTRACTION-PLAN, exemplary-artifacts) absent from `reference/`.

## § C operational gaps

| Gap | Disposition |
|---|---|
| Working-notes | WS § Workflow cue + shelf |
| Plan-refinement | WS § Workflow cue + shelf |
| Hypothesis-test flavor | WS section seeded empty (R1 default) |
| Content vs structure named | `00.mdc` paragraph + See also → 10 |
| Self-confirmation loop | Folded into cold-AI Notes + working-notes cue |
| Attempt 4 | MONITORING, not a standing delegate-always rule |
| Corpus path drift | Live `.mdc` + Guide have no `~/Developed/AI`; historical SESSION_LOG/Previous: lines retained as provenance |
| Stale 00.mdc symlink | Fixed; 04.mdc same lie fixed (same hygiene target) |
| PR altitude | Commit-message row extended |

## § D preserve-list

All “do not” items held. Mechanical: no human-elevation `verified` in `00.mdc` Evidence-Status; PROVISIONAL still on concepts/_INDEX, projects/_INDEX, 04.mdc.

## Success-criteria notes

- Plan’s `grep -c "^- \*\*"` on `03-triggers` is a false pattern (items are `1. **…**`). Actual count: **4** numbered checks. Criterion holds; check command in the plan was wrong.
- Criteria-revision at P4: “shelf exists” + “directive fires” still the right tests. **No change.**
