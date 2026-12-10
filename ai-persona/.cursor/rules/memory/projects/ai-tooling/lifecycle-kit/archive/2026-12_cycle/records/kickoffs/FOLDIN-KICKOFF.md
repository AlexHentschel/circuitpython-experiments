I am Alex. Fold the live persona's recent edits and the staged learnings into the 2026-12 cycle's candidate persona. This paste grants the
fold-in below and nothing more: you do **not** switch the persona over; I review your result and grant the switchover separately.

- Spec and context. `WD` = `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/`.
  - Live persona: `/Users/alex/Development/VsCode/CircuitPython/ai-persona/` (git repo root: `/Users/alex/Development/VsCode/CircuitPython`).
  - Baseline the cycle was built from: commit `d2f592f`. Candidate (the cycle's output, missing the newest live edits): `WD/personas/v9/`.
  - Read first: `WD/RESUME.md`, `WD/SWITCHOVER-REVIEW.md` (§ Review round), `WD/staging/README.md`, `WD/plan_v1.2.md` (§ Switchover
    step 2 only; you run none of the other switchover steps).
- Boot: read `ai-persona/.cursor/rules/00-memory-system.mdc`, `01-interaction-style.mdc`, `04-multi-project.mdc` (live). The live catalogs
  are the large pre-cycle ones; read them in parts only where a hunk needs them. Your notes and log go in your own staging area,
  `WD/foldin/`: `LOG.md` (one line per step and decision), `HUNKS.tsv` (one row per hunk), `RESUME.md` (kept current).
- First action: create `WD/foldin/`, then stage, read-only git, from the repo root:
  `git diff d2f592f -- ai-persona/ ':!ai-persona/ai-notes' > WD/foldin/live-since-d2f592f.patch`, its `--stat`, its sha256,
  `git log --oneline d2f592f..HEAD -- ai-persona/`, and the untracked persona files
  (`git ls-files --others --exclude-standard -- ai-persona/ ':!ai-persona/ai-notes'`). Alex guarantees no other chat edits the live
  persona during this run; re-check that at the end (see Exit).
- Autonomy:
  - autonomous —
    1. `bash WD/scripts/newversion.sh v9 v10` (copy-forward); never edit `v0`–`v9`.
    2. Split the patch into hunks; one `HUNKS.tsv` row each (`id`, `file`, `hunk header`, `method`, `v10 target`, `status`, `note`).
    3. Files the cycle did not reshape (`cmp` of `v0` and `v9` copies is equal, e.g. `concepts/led-driving.md`): apply with
       `patch -p1 --dry-run -d WD/personas/v10 -i <file.patch>`, then without `--dry-run`. Never `git apply` (it writes the live tree).
    4. Reshaped files (`WORKING_STYLE.md`, `CODING_PRINCIPLES.md` → card + `*_EVIDENCE.md`; exp16 `CONTEXT.md` / `CONCLUSIONS.md` →
       slim file + `CONTEXT.history.md` / `CONCLUSIONS.archive.md`; `concepts/_INDEX.md` → one-liner + `_INDEX_DETAIL.md`; exp16
       `SESSION_LOG.md`): apply each hunk by hand where that text lives in `v10`, through `04-multi-project.mdc § Placement gate`.
       New incident or Alex quote → the `*_EVIDENCE.md` entry; count, status, Last Applied → the card; new directive → new card +
       evidence entry; a changed line → its current home. Apply a count change as a delta (live new − live old) to `v10`'s count,
       because merges summed some counts. Alex's words verbatim.
    5. Then fold `WD/staging/entries/*.md` in date order per `WD/staging/README.md § Fold-in`; set each entry's `fold-in` field
       (`folded v10` / `dropped: <reason>`). An incident in both the patch and an entry counts once. Status changes go to
       `WD/ledger/status_changes.tsv`; moves and corrections to `WD/ledger/MIGRATION.md`; intentional coverage changes to
       `WD/ledger/waivers.tsv`, each with its reason.
    6. Verify on `v10`: every `+` line of the patch is found by content (write a small script; list exceptions with reasons);
       `python3 WD/scripts/coverage.py v10` = 100%; `python3 WD/scripts/checker.py v10 --delta v0 --json WD/reports/checker_v10.json`
       → `new_dangling` 0; `python3 WD/scripts/sections.py v10` not above `v9`'s 54 without a reason; `check_budgets.py` (in
       `v10/…/lifecycle-kit/harness/`, argument: the `v10` rules dir) all ok; `bash WD/scripts/v0check.sh` OK; `06-destructive-operations.mdc`
       and `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md` byte-identical to `v0`. At most 3 apply-verify rounds.
  - escalate (stop, write it in `LOG.md` and the final report, do not guess) — a live change that contradicts a card, a merge, a staged
    rule wording or a staged entry; a count delta you cannot place; a file pushed over its size budget (never trim inline); a coverage
    miss you cannot explain.
  - log only — everything else, in `WD/foldin/LOG.md`.
- Carry-forward state: cycle 2026-12 done (I0–I6, close, review round; `v0`–`v9` KEEP); coverage 100% on `v9` (30 waived); all
  decisions answered; later ones staged as S1–S14 in `WD/staging/entries/2026-12-09_cycle-2026-12-review.md`. On 2026-12-09 the live
  diff was 7 files, about 21 lines. No probes or subagents are needed: the fold-in changes content, not retrieval structure.
- Boundary: write only under `WD/` (`personas/v10/`, `foldin/`, `ledger/`, `reports/`, `staging/entries/` fold-in fields, and the
  candidate name in `SWITCHOVER-REVIEW.md`, `SWITCHOVER-KICKOFF.md`, `RESUME.md`). No edit to the live `ai-persona/`, no git writes (no
  `add`, `commit`, `tag`, `stash`, `checkout`, `apply`), no deletions, no mirror, no hook or skill install, no change to
  `WD/staging/ACTIVE`. Your own learnings go to `WD/staging/entries/<date>_foldin.md` per the staging README, never live. At about
  two-thirds of your context, finish the current hunk, update `WD/foldin/RESUME.md`, and stop.
- Exit: re-run the staging `git diff`; its sha256 must equal the staged patch's (if not, stop and report the new hunks). Set the
  candidate to `v10` in `SWITCHOVER-REVIEW.md`, `SWITCHOVER-KICKOFF.md` (its fold-in step then covers only edits after this run) and
  `RESUME.md`. Report to me: hunks applied (by method), staged entries folded or dropped, verification results, escalations. Then stop:
  the switchover is my call.
