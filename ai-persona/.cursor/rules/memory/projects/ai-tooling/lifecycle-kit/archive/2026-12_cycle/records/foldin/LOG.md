# Fold-in log — live edits since `d2f592f` + staged entries → `personas/v10/` (2026-12-09)

One line per step and decision. Grant: Alex's fold-in paste (`../FOLDIN-KICKOFF.md`); no switchover.

- Boot: read `RESUME.md`, `SWITCHOVER-REVIEW.md`, `staging/README.md`, `plan_v1.2.md § Switchover`, live `00`/`01`/`04` rules.
- Staged: `live-since-d2f592f.patch` (122 lines, 7 files, +21 −8), sha256 `caa08197…ea41b` (`.sha256`), `.stat`, `live-log.txt`, `live-untracked.txt` (empty).
- Note: `git log d2f592f..HEAD -- ai-persona/` shows one commit, `fe73389` "persona life cycle wip" (Alex, 2026-12-09 23:28), holding exactly these 7 files. The session-start git snapshot showed them uncommitted, so Alex committed them while this run started. `git diff d2f592f` compares the work tree, so the patch is the same either way. No untracked persona files.
- `newversion.sh v9 v10`: copied. `v0check.sh`: OK (87 files).
- Split: 9 hunks (H01–H09) → `hunks/H*.patch`, `HUNKS.tsv`.
- `cmp v0 v9`: only `concepts/led-driving.md` is unchanged → `patch -p1` (H02). The other 6 files were reshaped → by hand (`apply_hand.py`: exact-content replace, each target asserted unique). The exp16 `SESSION_LOG.md` differs from `v0` only at line 1463, so H06's context was intact; applied by hand anyway.
- H02: `patch --dry-run` clean, then applied.
- H01 → `concepts/_INDEX_DETAIL.md` (the long index line moved there; the `_INDEX.md` one-liner does not name the class).
- H03 → exp16 `CONCLUSIONS.md`, rows 10 and 12, in place (both rows stayed in the slim file).
- H04 → exp16 `CONTEXT.md` entry-point row, in place.
- H05 split: (a) new "2026-12-09 (evening)" paragraph → top of `CONTEXT.md § Resumption point`; (b) the 2026-12-07 paragraph's rename → `CONTEXT.history.md` (its verbatim home); (c) same rename in the `CONTEXT.md` 2026-12-07/08 digest (derived: the digest restates that paragraph's API line).
- Decision (H05c): applied the rename to the digest too, so the slim file does not name the old class next to the evening entry that renames it. Logged as a derived edit, not a patch line.
- H06 → exp16 `SESSION_LOG.md`, the two new entries above "2026-12-09 (final)", same position as live.
- H07 → the CP "Last updated" provenance chain now sits in `universal/CHANGELOG.md § From CODING_PRINCIPLES.md header`; replaced there. The CP header's "Last updated: 2026-12-09." stays correct.
- H08 → new CP card, first row of `CODING_PRINCIPLES.md § Core Principles` (live position: first row), Direction verbatim, count 0, Last Applied 2026-12-09, Siblings "—"; evidence entry first under `CODING_PRINCIPLES_EVIDENCE.md § Core Principles`, Direction + Notes verbatim.
- H09: the WS row *Before writing or rewriting code on the board's per-frame path…* moved to CP in the cycle (I-placement re-check; WS evidence keeps a pointer). Count delta live 2 − 1 = +1 → CP card 1 → 2; Last Applied 2026-12-08 → 2026-12-09; CP evidence Notes replaced by the live new Notes (old Notes + "Reinforcement 2" + "two incidents"). Status stays `(experimental)` (live keeps it).
- **ESCALATION E1 (budget)**: `CODING_PRINCIPLES.md` 45,056 B > 45,000 B after H08 (the new card is 842 B; headroom was 786 B). Content applied verbatim, nothing trimmed. Decision for Alex below.
- **ESCALATION E2 (budget)**: exp16 `CONTEXT.md` 20,456 B > 20,000 B after H05a (+619 B; headroom was 149 B). Content applied verbatim, nothing trimmed.
- Contradiction check: no live hunk contradicts a card, a merge, a staged rule wording or a staged entry (H08's new card and S9's promotion of *A similar component uses the existing API shape* are siblings, not in conflict; H09's card is touched by no staged entry).
- Staged entries (one file, `2026-12-09_cycle-2026-12-review.md`, S1–S14) folded in order by `apply_staged.py` (exact content, all targets checked before writing). All 14 `folded v10`; none dropped.
- Decision (S1): staged text said "`git apply` for files the cycle did not reshape"; this run's grant forbids `git apply` (it writes the live tree), so the bullet says `patch -p1 -d <candidate>`; "first run at the 2026-12 switchover" → first run = this fold-in. S14's sentence merged into the same bullet. Logged as `corrected` in `ledger/MIGRATION.md § Fold-in`.
- Decision (S8): the two **Status notation** items sit under § From `WORKING_STYLE.md` header and § From `CODING_PRINCIPLES.md` in `CATALOG_CONVENTIONS.md`, not under the § Retention headings the entry named; appended there.
- Decision (S4): checked first — no card says "tell the human" on diminishing returns (the flexible-plan card only stops); the "twice in prompts.md" claim verified (exp16 `Notes/prompts.md` lines 24, 62).
- Decision (S11): central SoT row keeps the six-project list; backlog item moved verbatim to § Completed with the decision appended.
- Ledgers: `status_changes.tsv` +5 rows (S9 ×3, S10 ×2) and P1 reason "; Alex agreed 2026-12-09"; `waivers.tsv` +16 (9 class-rename items, 1 H07 provenance head, 3 S9, 2 S10, 1 S12); `MIGRATION.md § Fold-in`.
- Own learnings staged: `staging/entries/2026-12-09_foldin.md` (S1 session-log + headroom insight; S2 monitoring: glob skips `.cursor/`).
- Verify round 1 (of ≤ 3):
  - Added lines: `check_plus_lines.py v10` → 21 `+` lines, 6 blank, 13 exact, 2 by cells (the two live table rows that became card + evidence: H08 new card, H09 reinforced card), 0 missing. (`v9`: 15 missing, as expected.) First run read nothing: `glob` skips `.cursor/`; fixed with `os.walk`.
  - `coverage.py v10`: 6,948 items, 0 misses, 46 waived (30 + 16 new), 100.00%.
  - `checker.py v10 --delta v0 --json ../reports/checker_v10.json`: `new_dangling` 0. Versus `v9`: refs 212 = 212 (only line shifts), index 3 = 3, dups 5 → 6 (new: the S9 "Established 2026-12-09 …" note, identical in 3 entries by design), cards 8 → 3 (the 5 promotion-due flags cleared by S9/S10).
  - `sections.py v10`: 54 unresolved section refs = `v9`'s 54.
  - `check_budgets.py`: OVER — CP 45,026 / 45,000 B (E1); exp16 `CONTEXT.md` 20,456 / 20,000 B (E2). All other files ok.
  - `v0check.sh`: OK (87 files). `06-destructive-operations.mdc`, `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md`: byte-identical to `v0`.
- Exit: re-ran the staging `git diff` → sha256 `caa08197…ea41b`, equal to the staged patch; no untracked persona files; `git log` still `fe73389` only. Live persona untouched during the run.
- Candidate set to `v10` in `../SWITCHOVER-REVIEW.md`, `../SWITCHOVER-KICKOFF.md` (its fold-in step now makes `v11` and covers only live hunks not in this patch and entries still `pending`), `../RESUME.md`.
- Open escalations (for Alex): E1, E2 — options in `RESUME.md`.
- Alex (2026-12-09) chose "raise the limit to 50 KB" for the coding-rules file and added: maintenance should leave room to learn before the next limit. Copied `v10` → `v11`; limit 45 → 50 KB in `00 § Maintenance` item 7, `check_budgets.py`, the harness and WD `checker.py`; new WS card + evidence entry + concept sentence on headroom (staged S4, folded v11).
- Verify `v11`: coverage 100% (46 waived); `new_dangling` 0; `v0` digest OK; `06` and grant ledger identical; budgets: only exp16 `CONTEXT.md` over (decision pending). Headroom: WS 3,963 B, CP 4,974 B, MONITORING 628 B (tight), `_INDEX` 2,618 B, central summary 1,590 B.
- Candidate set to `v11` in `SWITCHOVER-REVIEW.md`, `SWITCHOVER-KICKOFF.md` (next fold-in snapshot `v12`), `RESUME.md`.
- Alex: declutter the exp16 summary; in the coding-rules file keep context that matters for broader applicability. `v11` → `v12`: exp16 `CONTEXT.md` 20,456 → 17,830 B (stale status, open-thread and validation-history text moved verbatim to `CONTEXT.history.md § Moved from CONTEXT.md (2026-12-09)`; Stage 3 row and direction-pair remark corrected); coding-rules file untouched (limit 50 KB). Headroom card refined (staged S5).
- Verify `v12`: coverage 100% (46 waived); added lines all found; `new_dangling` 0; sections 54; budgets all ok; `v0` OK; `06` + grant ledger identical.
- Alex: watch-list limit 30 KB is fine. `v12` → `v13`: limit raised (`00` item 7, `check_budgets.py`, both checkers); folded this chat's staged S1–S3 (no entry left pending). Verify `v13`: coverage 100% (46 waived); added lines all found; `new_dangling` 0; sections 54; budgets all ok (WS 46,832/50,000; CP 45,026/50,000; MONITORING 25,077/30,000; `_INDEX` 17,382/20,000; central 10,410/12,000; exp16 17,830/20,000); `v0` OK; `06` + grant ledger identical; live diff sha256 still `caa08197…`.
- Alex (2026-12-09) delegated the catalog-size question ("decide autonomously"; resources granted). Decision: run a generated one-line directive index as an experiment now, on staged copies, before the switchover (one switchover carries it; candidate stays `v13` if probes regress). Reasons: data still small (~125 cards, 92 KB); the index is generated from the cards, so it imposes no taxonomy and is cheap to drop; the read-order change needs probes, so it runs as its own chat. Kickoff: `INDEX-EXPERIMENT-KICKOFF.md`.

## v15 (2026-12-10) — Alex's P10 answer + staged entries pending after the experiment

- Alex, on the experiment report's open decision (no file-overview row for the index): "It is fine to add a new nindex. Proceed as you
  can autonomously and then wait at the next point you need human action."
- `newversion.sh v14 v15`; edits by `foldin/apply_v15.py` (exact content, each target unique): P10 row in `00 § File Architecture`;
  staged `2026-12-09_foldin.md` S6 (card + evidence, with the experiment's result); staged exp16 S1–S3 (S3 retargeted to *Name
  diminishing returns…*, whose source is the same sentence; "tracked" → "in the repo's `Notes/`" because the plan file is untracked);
  ai-tooling SESSION_LOG "Open" bullet answered. Index regenerated (119 cards, 16,964 B).
- Pointers by `foldin/update_pointers_v15.py`: candidate `v15` in `SWITCHOVER-REVIEW.md`, `SWITCHOVER-KICKOFF.md`, `RESUME.md`;
  P10 marked answered; fold-in fields set. Kickoff also corrected: new snapshot `v16`; `patch -p1` instead of `git apply` (the fold-in
  grant's rule); the switchover's diff goes to `live-since-d2f592f.switchover.patch` so the fold-in's patch is not overwritten.
- Verification on `v15`: coverage 100% (6948 items, 0 misses, 48 waived, no new waiver); `checker.py --delta v0` `new_dangling` 0;
  `sections.py` 54 (only line shifts vs `v14`); budgets all ok (WS 47,745 / 50,000; CP 45,257; MONITORING 26,961 / 30,000; index
  16,964 / 20,000; exp16 CONTEXT 18,093 / 20,000); `gen_directive_index.py --check` up to date; `verify_index.py` 0 mismatches;
  `v0check.sh` OK; `06` + `PERMITTED_DESTRUCTIVE_ACTIONS.md` byte-identical to `v0`. Live diff since `d2f592f`: sha256 still
  `caa08197…` (no live persona edits since the fold-in). Live `ai-persona/` untouched; no git writes.

## v16 (2026-12-10) — switchover fold-in (grant: Alex, switchover chat)

- Step 0: Alex confirmed no other AI chat writes the persona. `v0check.sh` OK (87 files).
- Step 1: `live-since-d2f592f.switchover.patch` sha256 `caa08197…ea41b` = the fold-in's `live-since-d2f592f.patch` → no live hunk to fold. `untracked.txt` empty. `git log d2f592f..HEAD -- ai-persona/`: `fe73389` only; HEAD `fe73389`; no uncommitted persona files.
- Step 3b: one entry still `pending`: exp16 S4 (host-test traps, file modified 2026-12-10 07:34). `newversion.sh v15 v16`; `foldin/apply_v16.py`: S4 session-log entry verbatim as `## 2026-12-10 (later) — …` above the planning entry; no `CONTEXT.md` testing-notes section → traps stay in the log (per the entry). Implementation checked in the exp16 tree (`render_pattern` / `show_pattern` in `lib/planetx/neopixel.py`).
- Decision (derived edit, like H05c): exp16 `CONTEXT.md § Resumption point` line "decided, not started … No code change" (folded from S1 on `v15`) replaced by the implemented state (1209 passed, 1 xfailed; not on the board; pointer to the log entry). Reason: the digest states current state only; S4 supersedes it.
- No card edit → index unchanged; `gen_directive_index.py --check` up to date; `verify_index.py` 0 mismatches.
- Verify round 1 (of ≤ 3): added lines 21 (6 blank, 13 exact, 2 by cells, 0 missing); `coverage.py v16` 6,948 items, 0 misses, 48 waived, 100.00%; `checker.py v16 --delta v0` `new_dangling` 0 (refs 214, index 3, dups 6, cards 3); `sections.py` 54 = `v15`; budgets all ok (exp16 CONTEXT 18,215 / 20,000); `v0check.sh` OK; `06` + grant ledger byte-identical to `v0`. No contradiction with a card, merge or staged rule wording.
