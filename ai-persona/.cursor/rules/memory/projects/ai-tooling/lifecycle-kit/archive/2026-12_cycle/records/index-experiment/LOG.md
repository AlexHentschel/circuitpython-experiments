# Directive-index experiment — log (cycle 2026-12, started 2026-12-09 23:56)

Grant: `../INDEX-EXPERIMENT-KICKOFF.md` (Alex, 2026-12-09): experiment on staged copies only, no switchover, no live edit, no git
write, no hook/skill install. Prior arm `v13` (fold-in candidate), experiment arm `v14` (copy-forward of `v13`).

## Baseline (`v13`, before any change)

- `coverage.py v13`: 6948 items, 0 misses, 46 waived, 100.00%. `checker.py v13 --delta v0`: `new_dangling` 0. `sections.py v13`: 54
  unresolved section refs (= `v12`). `v0check.sh`: digest OK (87 files). `check_budgets.py`: all ok (WS 46,832 / 50,000; CP 45,026 /
  50,000; MONITORING 25,077 / 30,000).
- Catalogs: 118 cards — `WORKING_STYLE.md` 59 (7 sections; 6 cards have no **Evaluate** cue), `CODING_PRINCIPLES.md` 59 (one section).
- Session-start reads on `v13` (M5 step 1, + step 2 for code work): WS 46.8 KB whole; CP 45.0 KB whole for code work.

## Steps

1. 2026-12-09 23:56 — `newversion.sh v13 v14`: copied.
2. 2026-12-10 — Generator `v14/…/lifecycle-kit/harness/gen_directive_index.py` (standard library; `--check`). Index
   `universal/DIRECTIVES_INDEX.md`: 118 lines (59 WS, 59 CP), 16,824 B. Format per line `title — Evaluate cue — scope · count ·
   status · L<line>` under a `## <FILE>` heading (one deviation from the kickoff's `FILE:line`: the file name sits in the heading,
   as in the high-assurance index, to save ~1.9 KB). Size path: first cut (95/95 chars + `FILE:line`) = 27.7 KB > 20 KB limit; L-refs +
   clause-aware cut; final cut title 66 / cue 38 chars → 16.8 KB (3.2 KB headroom ≈ 20 cards). Title gets more bytes than the cue:
   titles name the situation, cues mostly open with "Am I / Is this". Cards without an Evaluate field (6 WS) show their Goal or text.
   `index-experiment/verify_index.py`: every line points at the card it names, no card missing.
3. Read order on `v14` (always-on wording changed only in read order and budgets):
   - `04 § M5` step 1: index + WS header lines (named by the index) instead of WS whole; open matching cards by line; step 2: CP
     cards via the index (not CP whole) — to be decided by the code-work probes; `provisional` + watch-for paragraph.
   - `00 § Active Retrieval` summary: same in brief. `00 § Maintenance` item 7: + index ≤ 20 KB; WS / CP stay ≤ 50 KB ("kept
     whole-readable while the index is provisional" — keeps the exit ramp open).
   - `check_budgets.py` and both `checker.py` copies (`WD/scripts/`, harness `cycle-2026-12/scripts/`): + index 20,000 B. (The WD copy
     now reports the index as "missing" on `v13`–`v0`; expected, ignore for pre-`v14` snapshots. Pre-change copy:
     `index-experiment/checker.py.before-index`.)
   - Content (not always-on): WS / CP header line 5 + `CATALOG_CONVENTIONS.md` reading note: regenerate after a card edit;
     `MONITORING.md` new entry *Directive index missed a card* (the watch-for's trigger/action). No card text changed.
   - Not changed (beyond the grant's "read order and budgets"): `00 § File Architecture` has no row for the index → parked for Alex.
   - Session-start bytes: `v13` WS 46,832 (+ CP 45,026 for code work = 91,858); `v14` index 16,824 + WS lines 1–36 3,897 = 20,721
     (+ ~720 B per opened card) — −56% (non-code), −77% (code work) before opened cards.
   - Stray write outside `WD/`: one `cp` to `/tmp/x` of my own checker copy, removed in the same command. Nothing else.
4. Probe design (`index-experiment/pool.json`, `probe.py`). Existing probes grep freely, so they cannot expose the index's risk (a card
   the session never knows to open). New brief = boot-then-task: read `00`/`01`/`04`, run the snapshot's own M5 (step 1; + step 2 when
   the task is code work; skip project files), then **no search of the memory tree** — open only what a read file points to; answer
   the task naming the directives applied. 16 probes: 8 reused (P01 P02 P04 P20 WS; P03 WS+CP; P06 P18 P22 CP; keys re-checked —
   P06 status now `established`, P18 card now *Function and method docstrings should be self-contained*) + 8 new task-description
   probes N01–N08 (N01–N05 WS, N06–N08 CP), each naming a situation without the card's title words.
   - Subagent plan (WS card *Every subagent plan names model, reasoning effort and a token budget*): `general-purpose` agents; main arm
     `haiku` / low, 16 pairs = 32 runs; calibration `sonnet` / low, 1 pair; ≤ 6 re-runs (one per prior-arm miss); hard cap 40 runs.
     Estimated ≤ ~100k tokens per Haiku run (boot reads ~130 KB on `v13`) → ≤ ~4M tokens total. The card's "no persona boot for a probe"
     is deliberately overridden: the boot read order is the object measured.
   - Waves ≤ 20 runs: W1 = 5 pairs (P03 N02 N03 N06 N07), tokens reported after W1; W2 = 10 pairs; W3 = last pair + calibration + re-runs.
   - Scoring: correct = all key facts in ANSWER (`probe.py score`, then read by hand); also: target card opened (key reached), tokens.
5. Wave 1 (2026-12-10, 10 Haiku runs): all 5 pairs correct on `v13`; on `v14` 4 correct + N06 partial (see `results.tsv`, `answers/`).
   - Tokens (subagent total): `v13` mean 109.2k (95–131k), `v14` mean 98.8k (88–116k), −10%. Above the ~50k of the I-iteration probes:
     these briefs run a full boot. Projection for 40 runs ≈ 4.2M tokens (within the ≤ ~4M estimate's order; counts not cut for cost).
   - Brief bug (both arms): "paths relative to `.cursor/rules/`" — M5 paths are relative to `memory/`; 2 runs made 5–6 failed reads
     before recovering. Fixed for W2 on; plus a clarification that any part of an opened file may be read (N06 `v14` read the
     performance file only to line 120 and said the timing section "could not be reached without searching").
   - Compliance on `v14`: 2 of 3 code-work runs read `CODING_PRINCIPLES.md` (nearly) whole although `v14` M5 step 2 says cards only —
     weak-model habit; correctness unaffected; costs tokens. The CP read-whole decision must look at the runs that complied (P03).
   - N06 `v14`: the card fired (compare over min/max, cited) but the code wraps instead of clamping and the measured numbers were not
     read → scored partial; re-run once in W3 with the fixed brief.
6. Waves 2–3 (2026-12-10; 26 runs; 36 of the 40-run cap used). W2 = 10 pairs (fixed brief); W3 = N08 pair, N06 re-run on both arms,
   Sonnet / low calibration pair on N06 (the probe that decided the verdict).
   - Haiku first runs: `v13` 16/16, `v14` 15.5/16. Name-cued P-probes 8/8 → 8/8; task-described N-probes 8/8 → 7.5/8.
   - N06 re-run: `v13` 1, `v14` 1. The W1 `v14` partial had two causes, both outside the index: the task ("keep `c` within 0..4" in
     a scroll loop) reads as a wrap — the `v13` re-run and both Sonnet runs read it that way too; and the timing section went unread
     under W1's brief bug (fixed in W2). → explained, not reproduced: no regression.
   - Sonnet N06: `v13` 1 → `v14` 1; agrees with Haiku (re-run) → no probe class flagged.
   - Scorer regexes missed two correct answers (N04 `v13`, P18 `v14`); scored by hand (correct), noted in `results.tsv`.
   - Tokens, Haiku first runs: `v13` mean 103.6k, `v14` 93.6k (−10%); code work 114.4k → 100.0k (−13%), other 95.1k → 88.7k (−7%).
   - Compliance: 5 of 8 `v14` code-work runs read 50+ lines of CP instead of single cards; nearly all runs (both arms) read
     `SESSION_LOG.md` past the living summary; one Sonnet `v14` run skipped the WS header. Correctness unaffected.
7. Decisions.
   - CP for code work: **not read whole** (step 2 = cards via the index). Code-work probes on `v14`: 7/7 correct on the final run,
     including the runs that read only cards (P03, P06, N08, Sonnet N06).
   - Verdict: **KEEP — `v14` becomes the candidate** (no probe regresses on the governing model; session-start reads shrink).
     Under-claim: no regression shown; the token gain is measured (−10%), the retrieval quality gain is not.
8. Write-ups on `v14`: finding `concepts/ai-tooling.md` § *Generated directive index instead of whole-catalog reads* + `_INDEX` line;
   `CHANGELOG.md § 2026-12-10 — directive index`; `projects/ai-tooling/SESSION_LOG.md` + `CONTEXT.md`. Outside `personas/`:
   `ledger/MIGRATION.md`, 2 rows in `ledger/waivers.tsv`, `SWITCHOVER-REVIEW.md` (candidate + § Directive-index experiment + P10),
   `SWITCHOVER-KICKOFF.md` (candidate `v14`, switchover snapshot `v15`, regenerate index after fold-in), `../RESUME.md`.
   Staged hooks / `/wake`: `../outside-repo/` updated (`v13`-staged backup in `outside-repo-v13-staged/`), diffs regenerated, originals'
   sha256 OK, both hooks pass `bash -n`; SessionStart hook smoke-tested on scratch copies (index fresh: no warning; stale: warning).
   A stray `__pycache__` from my measurement runs was moved out of `v14` to `moved-out/` (not deleted).
9. Verification on `v14`: coverage 100% (6948 items, 48 waived); `checker.py --delta v0` `new_dangling` 0; `sections.py` 54 (= `v13`;
   one false hit from my own "§6" wording fixed); budgets all ok (index 16,824 / 20,000); `gen_directive_index.py --check` up to date;
   `verify_index.py` 0 mismatches; `v0check.sh` OK; `06` + `PERMITTED_DESTRUCTIVE_ACTIONS.md` byte-identical to live and `v13`.
   Live `ai-persona/` untouched; no git writes; nothing installed.
