I am Alex. Switch the persona over to the cycle 2026-12-16 candidate. This paste is the switchover grant for the steps below, nothing more.

- Working folder (`WD/`): `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-16_memory-maintenance-cycle/`.
  Read `WD/SWITCHOVER-REVIEW.md` first (my answers to § 2 and § 3, if any, are written there), then `WD/HEARTBEAT.md § Status at a glance`.
  Candidate: `WD/personas/v8/ai-persona/` (manifest `WD/v8.sha256`). Baseline: `WD/personas/v0/` (manifest `WD/ref.sha256`; HEAD `6489c6d`
  plus 4 uncommitted memory files, `WD/v0-uncommitted.patch`). Instruments: `WD/scripts/` (run from there).
- Boot: read `ai-persona/.cursor/rules/00-memory-system.mdc`, `01-interaction-style.mdc`, `04-multi-project.mdc`.
- Steps, in order:
  0. Ask me to confirm no other chat writes persona memory now.
  1. Pre-flight: `./v0check.sh`; then the live drift since the baseline, read-only:
     `diff -ruN WD/personas/v0/ai-persona/.cursor /Users/alex/Development/VsCode/CircuitPython/ai-persona/.cursor -x .DS_Store > WD/foldin/live-since-v0.patch`
     and `git status --porcelain --untracked-files=all ai-persona` (repo root `/Users/alex/Development/VsCode/CircuitPython`).
  2. If the patch is not empty: copy-forward `./newversion.sh v8 v9` and fold each live change into `v9` (`patch -p1 --dry-run`, then
     without `--dry-run`, for files the cycle did not reshape; by hand through the placement gate for reshaped ones: MONITORING,
     exp16 CONTEXT / CONCLUSIONS / SESSION_LOG, CHANGELOG, `concepts/tooling.md`, `circuitpython-runtime-performance.md`,
     `concepts/_INDEX.md`). New exp16 session-log entries go to the live `SESSION_LOG.md` top. Never `git apply`. Then re-run
     `coverage.py`, `blocks.py` on the three logs, `sections.py`, `checker.py --delta v0`. At most 3 rounds.
  3. `SWITCHOVER-REVIEW.md § 2`: items 1–3 are accepted. Items 4–5 (`00` catalog rows and item 7, `04` § M5) are staged in `v8` from my
     review answers: if I decline either, restore that item's `v7` text in the candidate copy before the mirror and re-run the checks.
  4. Commit the live persona state as it is (`ai-persona/` only; ask me first whether the 4 uncommitted exp16 memory files go into
     this commit) and tag `persona/pre-2026-12-16-switch`.
  5. Mirror: `rsync -a <candidate>/ai-persona/.cursor/ /Users/alex/Development/VsCode/CircuitPython/ai-persona/.cursor/` (no `--delete`:
     the candidate removes no file). Verify `diff -r` candidate vs live is clean (ignore `.DS_Store`); `06-destructive-operations.mdc`
     and `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md` unchanged; `python3 .cursor/rules/memory/projects/ai-tooling/lifecycle-kit/harness/check_budgets.py`
     and `gen_directive_index.py --check` pass.
  6. Commit + tag `persona/2026-12-16-cycle`. Optional, if I say so: archive the working records (plan, sweep, heartbeat, ledgers,
     probe results, this kickoff) into `lifecycle-kit/archive/2026-12-16_cycle/` with a short experiment log, as for cycle 2026-12.
  7. Smoke test: a fresh `/wake` reads every M5 file whole; report.
- Escalate: a live change that contradicts a moved or compacted entry; any coverage miss you cannot explain.
- Rollback: `git revert` of the switch commit, or check out `persona/pre-2026-12-16-switch -- ai-persona/.cursor` (new files then need a
  `git clean` of that path, which is destructive and needs its own grant).
