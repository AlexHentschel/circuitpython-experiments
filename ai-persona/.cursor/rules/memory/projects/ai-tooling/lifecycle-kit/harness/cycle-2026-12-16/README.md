# Cycle 2026-12-16 instruments (Claude Code)

Standard-library Python 3 tools of the third memory-maintenance cycle (record: `../../../../../universal/CHANGELOG.md § 2026-12-16 —
cycle 2026-12-16`). Same working-folder layout as `../cycle-2026-12/README.md` (`<WD>/scripts/` = these files, `<WD>/personas/v0..vN/`,
`<WD>/ledger/`, `<WD>/probes/pool.json`, `<WD>/ref.sha256`); copy this folder into a fresh gitignored working folder as `scripts/`.

| Script | What it does | Change against `../cycle-2026-12/` |
|---|---|---|
| `archive_logs.py <v> <log> [--target B] [--min-keep N] [--move-heading H] [--dry]` | Window rule for on-demand logs: the live file keeps the newest entries that fit `--target` bytes (default 60,000) and at least N entries, cut at a date boundary; older entries move verbatim, in order, to `<log>.archive.md`; a pointer line goes into the live header. An entry's date is the date its `## ` heading starts with; a non-dated `## ` block travels with the entry before it; `## Open Questions` and living summaries stay live. | new |
| `blocks.py <v> <log> ...` | Verbatim-move proof for archived logs: the multiset of `## ` blocks of live + archive equals `v0`'s, byte for byte. | new |
| `split_concepts.py <v> <hub> <topic> <title> <intro> <heading-prefix>...` | Moves `### ` sections verbatim from a concept hub to a new topic file; the hub keeps each heading with a one-line stub. | new |
| `inventory.py` | Claims inventory over every memory `.md` (except the read-only `lifecycle-kit/archive/`) and every rule file. | wider scope |
| `coverage.py` | As before; the corpus excludes `lifecycle-kit/archive/` (its records quote live text, so a loss could hide behind them). | corpus fix |
| `sections.py` | As before; a `<name>.md § X` ref also resolves against `<name>.archive.md`. | archive siblings |
| `pl.py`, `probes.py`, `newversion.sh`, `v0check.sh` | unchanged copies, so the folder runs on its own | — |

`probes/pool.json`: the cycle's 13 probes (3 MONITORING, 3 exp16, 3 logs, 3 concepts, 1 control), written before the first transform.
Keys go stale as memory changes: re-verify with `probes.py verify v0` before reuse. Results of the run: `../../archive/` (after the
records are archived at the switchover).
