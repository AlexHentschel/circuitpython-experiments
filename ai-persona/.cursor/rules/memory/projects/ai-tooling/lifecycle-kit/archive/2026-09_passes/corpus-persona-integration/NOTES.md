# NOTES — corpus → persona integration

**Task purpose:** Close the operational gap between the corpus recipe and this running persona.

**Dated:** 2026-09-07.

**Lifetime:** ephemeral, this task. Durable provenance is `memory/universal/CHANGELOG.md § 2026-09-07`.

## Current status (2026-09-07)

- **Task complete.** Ingest executed the same day as planning. Grant: Alex “Please execute. Sign-off granted.”
- P0–P4 landed. Row dispositions: `analysis/p4-claims-coverage.md`. House SOT remains always-injected `.mdc` + `memory/universal/WORKING_STYLE.md`, not `reference/` snapshots.
- Preserve-list intact. Hypothesis-test section exists, still empty (no first six-field entry).
- **Not this task (still open):** drop PROVISIONAL markers — `memory/MAINTENANCE_BACKLOG.md`; needs a **fresh** explicit grant, not implied by ingest sign-off.

## Open when…

| File | Open when |
|---|---|
| `plan_v1.0.md` | what was granted |
| `analysis/gap-matrix.md` | include/exclude evidence |
| `analysis/p4-claims-coverage.md` | did every row land |
| `risks.md` | R1/R2 decided; R3 still open |

## Checkpoints (audible)

- P0: no-change (corpus mtimes unchanged). Continue.
- P1: 21 snapshot files; forbidden files absent. No-change to approach. Continue.
- P2: six cue targets landed; `03-triggers` still 4. Continue.
- P3: 00/04 no longer claim live symlink-fanout; Guide table one-hop to working-notes. Also fixed 04.mdc (same lie). Continue.
- P4: criteria hold; plan’s `grep -c "^- **"` check was a false pattern — counted numbered items instead. No further plan revision. **Done.**
