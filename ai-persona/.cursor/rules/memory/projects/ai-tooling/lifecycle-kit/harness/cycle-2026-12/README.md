# Cycle 2026-12 instruments (Claude Code)

Standard-library Python 3 tools from the 2026-12 memory-maintenance cycle (record: `../../../../../universal/CHANGELOG.md § 2026-12-09 — cycle 2026-12`).
They expect a working folder laid out as `<WD>/scripts/` (these files), `<WD>/probes/pool.json`, `<WD>/ledger/`, `<WD>/personas/v0..vN/ai-persona/`
(one full copy of the persona per iteration; `v0` = `git archive <baseline> ai-persona/`) and `<WD>/ref.sha256` (digest of `v0`). Copy this folder
into a fresh, gitignored working folder to reuse it; `pl.WD` is the parent of `scripts/`.

| Script | What it does |
|---|---|
| `inventory.py` | Builds `ledger/inventory.jsonl` from `v0`: every directive (title, count, status, Last Applied, scope), text fragment and quote. Freeze it after the first iteration. |
| `coverage.py <v> [--spot N] [--json]` | Checks that every inventory item reappears by content in snapshot `<v>`; directive metadata is checked against the cards. Reads `ledger/merges.tsv` (summed counts), `status_changes.tsv` and `waivers.tsv` (intentional changes, one reason per item). |
| `checker.py <v> [--delta v0] [--json out.json] [--quiet]` | Size budgets, table defects, stale header dates, dangling file references (`new_dangling` = delta against `v0`), `_INDEX` coverage, long duplicates, card status/count issues. Its index check reports mentions of non-concept files as false positives. |
| `sections.py <v>` | `file § Section` references whose section heading no longer exists; compare `v0` with the candidate to find references broken by moves. |
| `probes.py verify / brief / score` | Probe pool tools: verify each key against a snapshot, print the subagent brief for one probe on one arm, score an answer. Pool: `../probes/pool.json` (keys are layout-specific — re-verify before reuse). |
| `newversion.sh <prev> <next>` | Copy-forward of a snapshot; refuses to overwrite. |
| `v0check.sh` | Re-checks `v0` against `ref.sha256`; drift is a hard stop. |
| `check_plus_lines.py <v>` | Fold-in check: every added line of `<WD>/foldin/live-since-<baseline>.patch` is found by content in snapshot `<v>` (walks hidden folders). |
| `index-experiment/probe.py verify / brief / score` | Boot-then-task probes for a read-order change: the run executes the snapshot's own read order, may not search the memory tree afterwards, then answers a task. Pool: `index-experiment/pool.json` (16 probes: 8 name the rule's topic, 8 only describe a situation; keys re-verify before reuse). |
| `index-experiment/verify_index.py <rules-dir>` | Every index line points at the card it names (title on the line it gives). |

Probe method (subagents, not a script): one question per run, brief confined to the snapshot root, a weak main arm (`haiku`, effort `low`) for every
pair and a `sonnet` / `low` calibration pair per iteration; score answer correctness first (see `../../../../../concepts/ai-tooling.md § Cold-AI retrieval probes`).
