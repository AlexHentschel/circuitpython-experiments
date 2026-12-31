# Switchover review — memory-maintenance cycle 2026-12-16

For Alex. The staged candidate is `personas/v8/ai-persona/` in this folder (`v7` plus your review answers, § 2–3). Nothing live has changed: no live edit, no git write, no
deletion. The switchover needs your grant; its steps are in `SWITCHOVER-KICKOFF.md`.

## 1. What the candidate changes

| Area | Before → after (bytes) | How |
|---|---|---|
| `universal/MONITORING.md` (session-start read, budget 30,000) | 30,965 **over** → 24,633 (18% headroom) | 19 long entries rewritten in the four-field form, every trigger and action kept; each entry's old text verbatim in `MONITORING_ARCHIVE.md`; the "what goes here" lists moved to `CATALOG_CONVENTIONS.md` |
| exp16 `CONTEXT.md` (session-start read, budget 20,000) | 21,019 **over** → 16,895 (16%) | 3 older resumption entries and the open-threads bullet moved verbatim to `CONTEXT.history.md`; a new 2026-12-16 line points at `ZERO_READ_BUG.md` |
| `concepts/_INDEX.md` (budget 20,000) | 19,212 → 17,432 (13%) | 4 long lines cut to one line; full text in `_INDEX_DETAIL.md`; topic-file lines added |
| exp16 `SESSION_LOG.md` | 322,374 → 45,231 | entries before 2026-12-11 moved verbatim to `SESSION_LOG.archive.md` |
| exp14 `SESSION_LOG.md` | 106,908 → 51,304 | Sessions 1–6 moved verbatim to `SESSION_LOG.archive.md` |
| `universal/CHANGELOG.md` | 120,874 → 34,896 | entries before 2026-09-16 moved verbatim to `CHANGELOG.archive.md`; new entry for this cycle |
| `concepts/tooling.md` | 60,869 → 26,745 | 8 concepts moved verbatim to `tooling-cursor.md`, `tooling-host-testing.md`, `tooling-on-device.md`; the hub keeps a stub heading for each |
| `concepts/circuitpython-runtime-performance.md` | 50,485 → 20,741 | timings and native/viper sections moved verbatim to `circuitpython-runtime-timings.md`, `circuitpython-runtime-native.md` |
| exp16 `CONCLUSIONS.md` | 89,250 → 88,013 | 3 rows that said "kept for history only" moved to `CONCLUSIONS.archive.md`; the Disputed row now says the cable was confirmed 2026-09-11 |
| Staleness | — | ai-tooling `CONTEXT.md` (operating model, kit contents, high-assurance method path), central routing line, header dates |
| Guard | — | `check_budgets.py` prints headroom and marks a file under 15% `low`; MONITORING entry schema says about 900 B per entry |
| Records | — | CHANGELOG entry, backlog (4 items closed, 2 opened), ai-tooling log and resumption entries, method concept updated; this run's instruments in `lifecycle-kit/harness/cycle-2026-12-16/` |

Changed files: 26; new files: 9 (5 concept topic files, 3 log archives, 1 instruments folder); files removed: none.
Byte-identical to the baseline: `06-destructive-operations.mdc`, `memory/PERMITTED_DESTRUCTIVE_ACTIONS.md`, the whole `lifecycle-kit/archive/`.

## 2. Staged rule wording

`00-memory-system.mdc`, in the candidate only:

1. **§ File Architecture, new row**: `<log>.archive.md` beside a `SESSION_LOG.md` or `universal/CHANGELOG.md` — the log's older entries,
   verbatim and in their original order; the live log's header line names the cut date.
2. **§ Maintenance item 7, added sentence**: a maintenance pass ends each budgeted file at least 15% under its budget where that needs no
   lossy cut (`check_budgets.py` marks a file under that `low`).
3. **§ Maintenance new item 8**: a session log or `CHANGELOG.md` keeps a live window that fits one Read call (about 60 KB, at least the
   last two entries); older entries move verbatim, in order, to `<log>.archive.md`, cut at a date boundary; open questions and living
   summaries stay live.

**Items 1–3: accepted** (Alex, 2026-12-16: "agree").

Added in `v8` from your answer on P1 (modelled on the high-assurance persona; staged, for your yes or no at switchover):

4. **`00` § File Architecture rows for `WORKING_STYLE.md`, `CODING_PRINCIPLES.md`, `DIRECTIVES_INDEX.md`; § Maintenance item 7**: the two
   catalogs have no file budget and are never read whole; the index is confirmed as their session-start read path. What stays bounded is
   each card (about 1.4 KB; `check_budgets.py` lists longer ones) and the index (30 KB; near it, split it per catalog).
5. **`04` § M5 index paragraph**: `provisional` → confirmed 2026-12-16. A miss is recorded in MONITORING and fixed in that card's index
   line; a whole-file read is no longer the fallback.

## 3. Parked questions (each with the default the run used)

Your answers (2026-12-16): **P1/P2** → § 2 items 4–5 (catalogs off budget, index confirmed). **P3** → suggestions in the chat reply, not
applied. **P5** → no (exploratory work mixes educated speculation and benchmarking); the minor point that the MakeCode reference could have
been read earlier is a new MONITORING entry. P4, P6, P7 unchanged.

| # | Question | Default used | Recommendation |
|---|---|---|---|
| P1 | `WORKING_STYLE.md` has 4.5% and `CODING_PRINCIPLES.md` 6.7% headroom under their 50 KB budgets. Shortening cards would cut rule context. | not changed | decide together with P2: once the index is confirmed, the whole-file budgets can rise to 60 KB or go |
| P2 | The directive index is still `provisional` (6 days of use, no miss recorded). Confirm it? | kept provisional | keep provisional for now; review after a few weeks of daily use |
| P3 | exp16 `CONCLUSIONS.md` is 88 KB; the motor rows of 2026-12-11 to 2026-12-16 reach 6.5 KB each and mix `evidence-supported` and `unverified` parts while sitting under § Unverified. | untouched (file under active edit) | let the next exp16 session split the motor findings into a topic file, as `ZERO_READ_BUG.md` digests them |
| P4 | The log window (60 KB) keeps only the last two dated entries of the exp16 log, because the 2026-12-11 entry alone is 34 KB. | 60 KB, cut by date | keep; a "last 30 days" window would keep about 120 KB |
| P5 | Does the zero-read bug investigation count as a second incident for the coding rule *instrument stages before speculating* (its MONITORING trigger)? | not recorded | your judgement; the run could not tell from memory alone whether analysis circled before the probes |
| P6 | The four promotion questions in the backlog are unchanged (they need your decision on stated rules). | unchanged | as in the backlog |
| P7 | Three size targets were missed by a little: MONITORING 24,633 against 24,000, exp16 CONTEXT 16,895 against 16,000, concepts index 17,432 against 17,000. | accepted | the remaining text is current and short already; cutting more would drop detail |

## 4. Fidelity and measurement

- Claims inventory of the baseline: 19,387 items (120 directives, 1,424 quotes, 1,294 headings, 16,549 text fragments), all found by content
  in `v8`; 33 intentional changes (21 in `v7`, 12 in the review round), each with a reason in `ledger/waivers.tsv`. Every unit moved or changed: `ledger/MIGRATION.md`.
- `v8` (review round) re-checked: coverage 100%, 75 unresolved references (unchanged), 0 new dangling, `06` and the grant ledger
  byte-identical to `v0`, index `--check` up to date. Both catalogs: 60 cards each, none over 1.4 KB (largest 1,311 and 1,194 B).
  MONITORING is 25,987 B (13.4% headroom, under the 15% target) after the new entry. Not re-probed: the round changed wording, not layout.
- Log archives proven verbatim: the `## ` entry blocks of live file plus archive equal the baseline's, byte for byte (`scripts/blocks.py`).
- Unresolved `file § section` references: 75 before, 75 after; no new dangling file reference.
- Probes: 13 questions written before the first change (3 MONITORING, 3 exp16, 3 logs, 3 concepts, 1 control). Haiku/low on the baseline,
  on each step's snapshot and on `v7`; four Sonnet/low calibration pairs. 46 runs, every answer correct on every arm. That means no
  regression shown, not a gain shown: the questions saturate. Haiku tokens per run, baseline → `v7`: median 61.9k → 58.7k (sum −4%).
- Probe side note: several Haiku probes made one unrelated tool call (artifact or docs tools), each denied or harmless; next time the probe
  brief can list the allowed tools.

## 5. Not done, and why

- No card trims, merges or new directives (out of scope; slow growth there).
- No change to hooks or skills (KICKOFF hard stop). The SessionStart hook prints `check_budgets.py --hook` output, which is unchanged.
- The working records are not yet archived into `lifecycle-kit/archive/`; that is a switchover step (optional).
