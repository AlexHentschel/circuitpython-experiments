I am Alex. Switch the persona over to the 2026-12 cycle's candidate. This paste is the switchover grant for the steps below, nothing more.

- Spec: `plan_v1.2.md § Switchover` (fixed sequence) in `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/`
  (below `WD/`). Read it, then `WD/SWITCHOVER-REVIEW.md` (my answers to its Parked items, if any, are written there) and `WD/RESUME.md`.
  Candidate: `WD/personas/v15/ai-persona/` (v9 + the 2026-12-09 fold-in of the live patch and staged entries, `v10`–`v13`, log `WD/foldin/LOG.md`; + the directive index, `v14`, log `WD/index-experiment/LOG.md`; + my P10 answer and the staged entries pending on 2026-12-10, `v15`, log `WD/foldin/LOG.md § v15`). Baseline: commit `d2f592f`. Ledgers: `WD/ledger/` (`MIGRATION.md`, `waivers.tsv`, `merges.tsv`).
- Boot: read `ai-persona/.cursor/rules/00-memory-system.mdc`, `01-interaction-style.mdc`, `04-multi-project.mdc`; the live catalogs are
  still the large pre-cycle ones, so read them in parts only where a fold-in needs them.
- First action: write "switchover GRANTED (Alex, <date>)" into the plan's status line, then step 0 → ask me to confirm other chats that
  write persona memory are paused.
- Autonomy:
  - If `WD/foldin/` exists, the fold-in already ran from `FOLDIN-KICKOFF.md` onto the candidate named above: steps 1–3 below then
    cover only live hunks not in `WD/foldin/live-since-d2f592f.patch` and staged entries whose `fold-in` field is still `pending`.
  - autonomous — fold-in of live changes since `d2f592f`, in this order (Alex, 2026-12-09):
    1. Stage: after step 0, save `git diff d2f592f -- ai-persona/ ':!ai-persona/ai-notes'` to `WD/foldin/live-since-d2f592f.switchover.patch` (never overwrite the fold-in's `live-since-d2f592f.patch`; if the sha256 of both match, there is nothing new to fold)
       and the untracked persona files (`git status --porcelain --untracked-files=all`) to `WD/foldin/untracked.txt`. Read-only git.
    2. Apply to a new snapshot `v16` (copy-forward from `v15` with `scripts/newversion.sh v15 v16`; never edit `v15`). After folding in any live card edit, regenerate the index (`memory/projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py`, then `--check`). Files the cycle did not reshape: `patch -p1 --dry-run -d WD/personas/v16 -i <file.patch>`,
       then the same without `--dry-run`; never `git apply`. Reshaped files (WS / CP → card + `*_EVIDENCE.md`; exp16 `CONTEXT` / `CONCLUSIONS`
       → slim file + history / archive sibling; `concepts/_INDEX.md` → one-liner + `_INDEX_DETAIL.md`): apply each hunk by hand
       through the placement gate (new incident → evidence entry; count / status / Last Applied → card; new directive → new card +
       evidence entry; a changed line lands where that text lives now).
    3. Verify: every added line of the patch is found by content in `v16` (log any exception with its reason); re-run
       `scripts/coverage.py v16`, `scripts/checker.py v16 --delta v0`, `scripts/v0check.sh`. ≤ 3 rounds.
    3b. Then fold the staged entries: `WD/staging/entries/*.md` in date order, per `WD/staging/README.md § Fold-in`; set each
       entry's `fold-in` field. An incident already folded from the live patch counts once.
    4. Just before the mirror, set `WD/staging/ACTIVE` to `mode: all` (new learnings stage, none go live; the hooks still installed
       then do not read it, so step 0's pause is what holds other chats), diff live against
       `d2f592f` again and list entries newer than the fold-in; anything new → back to 1. After the mirror and the hook install,
       set `ACTIVE` to `mode: off`.
    Live changes were 7 files, ~21 lines on 2026-12-09 and still growing while other chats run.
  - escalate — a live change that contradicts a card, a merge or a staged rule wording; any coverage miss you cannot explain.
  - log only — everything else, in `WD/HEARTBEAT.md § Switchover`.
- Carry-forward state: `v0`–`v15` all KEEP; coverage 100% on `v15` (48 waived items, each with its reason; P10 answered and applied on `v15`); if nothing new is found in steps 1 and 3b, mirror `v15` itself; no files absent versus `v0`, so
  mirror without `--delete` and treat any live-only file found by the post-mirror diff as a fold-in item. Staged outside-repo files
  (SessionStart hook, Stop hook, `/wake` skill) are in `WD/outside-repo/` with diffs and the originals' sha256; back the originals up to
  `WD/outside-repo-backup/` before installing. At the review round (2026-12-09) live `ai-persona/` had uncommitted edits from other chats in 7 memory files (exp16
  `CONTEXT` / `CONCLUSIONS` / `SESSION_LOG`, `concepts/_INDEX.md`, `led-driving.md`, WS, CP): fold-in items;
  the repo has uncommitted exp16 files from other chats — not part of this switchover; do not stage them.
- Boundary: commit only `ai-persona/` paths; tags `persona/pre-2026-12-switch` then `persona/2026-12-cycle` as the plan says. No
  deletions, no `git clean`, no history rewrite (rollback needs its own grant). Do not re-run the cycle's iterations or probes. Do not
  apply new directives from this cycle to the switchover itself beyond what the plan says. Last step: the `/wake` smoke test (every M5
  file reads whole in one Read call; the SessionStart hook prints no size warning); then report and stop.
