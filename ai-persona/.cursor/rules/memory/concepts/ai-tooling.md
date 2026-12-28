# Concepts — AI tooling & persona self-improvement

`[domain:ai-tooling]` `[meta]` — **seeded 2026-09-15 by explicit human direction, as a deliberate exception to seed-on-evidence (C7)**. Alex is confident concepts here will accrue soon (measurement harnesses, Cursor SDK, probe design, memory-maintenance mechanics), so the domain is created ahead of its first concrete concept to give those learnings a deterministic home. Reusable, tooling-level knowledge about how *this persona* is built, measured, and improved — as opposed to the *process discipline* (which lives in `../../reference/*` + `00-memory-system.mdc`) and the *active workstream* (which lives in `projects/ai-tooling/`). Retrieval: `_INDEX.md` → here → `#concept`; lateral edges in `_RELATIONS.md`.

**Scope boundary (so entries route correctly):**
- **Here (`concepts/ai-tooling.md`)** — reusable *domain knowledge*: measurement-harness mechanics, Cursor Python SDK behavior/gotchas, probe/eval design, permissions-model quirks, memory-structure techniques that generalize beyond one cycle.
- **Not here** — the *how-we-run-a-cycle* discipline (→ `reference/plan-refinement-loop.md`, `reference/10-adaptive-memory-structure.md`, `reference/cold-ai-paradigm.md`, `00-memory-system.mdc § Maintenance`); the *current cycle's* notes/decisions/status (→ `projects/ai-tooling/`); behavioral/coding directives (→ `universal/`).
- **External method/harness source** (read-only, NOT this persona): the `high-assurance-engineering` persona — `/Users/alex/Git/onflow/high-assurance-engineering` (method `…/.cursor/rules/memory/concepts/agent-self/memory-maintenance-cycle.md`; harness + prior-run archive `…/ai-notes/2026-09-15_memory-maintenance-cycle/`).

## Concepts

### Claude Code memory loading (how persona files become always-resident context)

`evidence-supported` (official docs, read 2026-10-20 via the `claude-code-guide` agent: `code.claude.com/docs/en/memory.md`, `…/context-window.md`, `…/errors.md`). Not yet exercised on this persona.

- Claude Code does not read `.cursor/rules`. Files become resident only through: `CLAUDE.md` / `.claude/CLAUDE.md` / `CLAUDE.local.md` (cwd and parents), `~/.claude/CLAUDE.md`, unscoped `.claude/rules/**/*.md`, auto-memory `MEMORY.md` (first 200 lines / 25 KB), plus a SessionStart hook's `additionalContext`. `/context` lists the loaded files under Memory files.
- No copying: an `@path` line in a CLAUDE file inlines that file's current disk contents at launch. Relative to the importing file; absolute and `~/` allowed; max 4 hops; `@` inside backticks or code blocks is not imported. A target outside the cwd triggers a one-time per-project approval dialog (`~/.claude/` files excepted).
- `.claude/rules/`: recursive, symlinks followed (an `.md`-named symlink to an `.mdc` works; frontmatter other than `paths:` ignored). `paths:` globs defer loading until Read/Write/Edit touches a matching file.
- Compaction: root CLAUDE files, unscoped rules and auto memory are re-injected from disk; `paths:` rules and nested CLAUDE.md reload only on the next matching touch.
- Size: recommended < 200 lines per CLAUDE.md; startup + `/status` warning when over, or when the combined total is large (threshold undocumented); a single file over 4 MiB is skipped. `CLAUDE.local.md` is current (not deprecated). `--add-dir` directories' CLAUDE files load only with `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1`.
- Applied here: see central `SESSION_LOG.md` 2026-10-20 (loader for this persona, decided in part, not built).

### Claude Code hook output limit: over ~10,000 characters the model sees only a 2 KB preview

`evidence-supported` (probe 2026-12-23, Claude Code CLI 2.1.285, headless; coding-tutor sandbox `TutorSandbox/probes/hooksize/`).
- A SessionStart hook's stdout (plain text or JSON `additionalContext` alike) reaches the model in full at 9,000 characters and
  not at 10,500: the larger output is saved to a file under the session's `tool-results/` and the model gets "Output too large
  … Preview (first 2KB)". The session log shows it as a `hook_success` attachment with `<persisted-output>`.
- Several hook commands under one matcher, each under the limit, all arrive in full (two of 9,000 tested). Split large startup
  text into parts; keep each under ~9,000 bytes with a margin.
- Nothing warns the user; a cold model may or may not open the saved file. Found because the coding Tutor's 13-15 KB startup
  silently never reached its model (`CodingTutor/tutor-build/experiments/2026-12-23_scenario-tests.md`).
- **Applies to this persona:** `ai-persona-session-start.sh` printed 7,986 bytes on 2026-12-23 (about 2 KB headroom). If the
  always-on rules or the index grow, check the hook output size before relying on it.
- Related: a skill marked `disable-model-invocation: true` cannot be loaded by the model, even when startup text tells it to
  follow that skill; and with summaries in context the model often skips loading the detailed skills unless told when to.

### Headless `claude -p`: model aliases and reading the usage budget

`evidence-supported` (CLI 2.1.285, 2026-12-23, coding-tutor sandbox probes).
- The alias `haiku` resolves to `claude-haiku-4-5-20251001`, not Haiku 5.5 (seen in the stream-json init line twice: run 2 and an
  11:17 probe). Pass full model IDs in test harnesses; check the init line's `model` field.
- `--output-format stream-json --verbose` emits a `rate_limit_event` whose `rate_limit_info.unifiedWindows` gives `five_hour` and
  `seven_day` utilization (0-1) and `resetsAt` (epoch seconds). A one-line headless probe therefore reads the subscription budget
  without the `/usage` UI; use it before launching batches of runs.

### Reviewing Claude Code edits in Cursor (no Cursor-style inline review)

`evidence-supported` for the extension behavior (docs read 2026-10-20: `code.claude.com/docs/en/vs-code.md`, `…/permission-modes.md`, `…/checkpointing.md`); the Cursor-specific parts are `unverified` (docs do not mention Cursor).

- Cursor's inline green/red agent review is Cursor-internal; the Claude Code extension documents no lasting added/removed-line highlight after an edit applies.
- Pre-apply review exists only in Manual (`default`) mode: side-by-side native diff, accept/reject, editable before accept; per-change buttons from v2.1.275 (not for diffs over 100 changes). Auto / Edit-automatically / bypass apply without a diff. Setting `claudeCode.initialPermissionMode` (no `auto` value); no diff-display setting.
- After the fact: the editor's git gutter (compares to the staged index, `unverified` in Cursor) — stage before a session for a clean Claude-only baseline; or `git diff`. Checkpoints ("Rewind code to here") undo per turn but skip Bash-made file changes and usually subagent edits.
- Kilo Code (rebuilt VS Code extension; docs read 2026-10-20: `kilo.ai/docs/code-with-ai/platforms/vscode/whats-new`, `kilo.ai/docs/code-with-ai/features/checkpoints`): also no documented Cursor-style in-editor highlight. Stronger after-the-fact review than Claude Code: per-message diff badge → Diff Viewer; Agent Manager reviewer (file by file, unified/split, line comments); patch diffs in the permission prompt; sidebar badge with session +/- counts; snapshots per user message (`snapshot` in `kilo.jsonc`; git-ignored files excluded); `/local-review-uncommitted`. Per-hunk accept/reject not documented. Not tried in Cursor.
- Third-party VS Code add-on for the same gap: see § Claude Diff & Edit below (found 2026-12-26 from the 2026-11-06 review).

### Claude Diff & Edit (`dfarkash.claude-edits-scm`) — VS Code review of Claude Code edits

`evidence-supported` for identity and the 2026-11-06 review (clone + review notes on disk). Not installed on this Mac as of 2026-12-26 (`~/.vscode/extensions` and `~/.cursor/extensions` have no `dfarkash.*`).

- Display name **Claude Diff & Edit**; marketplace id `dfarkash.claude-edits-scm`; repo `github.com/Danielfarkashh/claude-edits-scm`. Depends on `anthropic.claude-code`.
- Purpose: after-the-fact review of Claude Code's file edits — native diffs, per-hunk Keep/Undo, Claude-vs-you attribution. Reads Claude Code checkpoints (`~/.claude/file-history/`) and session transcripts. Closest VS Code analogue found to Cursor's red/green Keep/Undo overlay.
- Alex cloned the untrusted source to `/Users/alex/Git/onflow/claude-edits-scm` and asked Claude Code for an exhaustive security review before installing. Review notes: `/Users/alex/Git/ai-notes/claude-edits-scm-security-review/` (INDEX verdict: CLEAN at commit `723920b`, v0.5.6). Residual: reads local transcripts; Keep/Undo can write/delete workspace files on user command; audit covers that commit only.
- Retrieval cue: "VS Code plugin like Cursor red/green AI diffs", "Claude Edits", "claude-edits-scm".

### Scheduling a continuation of local work: session-local `CronCreate`, not cloud `/schedule`

`evidence-supported` for the tool contracts (tool descriptions read 2026-12-22, Claude Code CLI 2.1.285 / extension 2.1.354) and, n=1, for behaviour across a real usage-limit exhaustion (the coding-tutor distillation run, 2026-12-22: both one-shots fired, one while the run was live, one after the limit had stopped it, and the second resumed the run from its run-state file).

- `/schedule` (and `RemoteTrigger`) create **cloud** scheduled tasks: a cloud agent on a repo checkout. It cannot read local, gitignored material (`ai-notes/`, downloaded PDFs, folders outside the repo), so it cannot continue a local run.
- `CronCreate` enqueues a prompt **in the current session** at a local-time cron (one-shot: pin minute/hour/day/month, `recurring: false`). Session-only: gone when the session exits, so the window must stay open; fires only while the REPL is idle; a one-shot on :00/:30 may fire up to 90 s early.
- Continuation prompts must be self-guarding: re-read the plan and run-state files, proceed only if no major obstacle is logged, and resume from the recorded next action without duplicating work.
- **What the limit does to sub-agents** (n=1): when the account's 5-hour limit hits, every sub-agent in flight fails at once with HTTP 429 and the main session stops too. Agents that had already written their file before failing leave complete output; check each such file (format check, plus a screen for injected instructions, since the hand-back carries a not-reviewed warning) and accept it, re-dispatch only items with no file. Probe with one small dispatch before re-dispatching the batch. Schedule the continuation a few minutes after the stated reset time, not on it.

### Cursor agent inline diff attaches only to native edits

`evidence-supported` for the mechanism (Cursor staff on forum.cursor.com, read 2026-10-23). Whether this session's probe highlighted is still open — Alex has not reported it.

The red removed lines kept in the buffer, with the new lines in green under them and Keep / Undo, are Cursor's agent review overlay. It compares the pre-edit editor buffer to the agent patch. A git repo is not an input to that overlay. The git gutter is a separate, thin margin mark and does not keep old lines in the buffer.

Three ways the overlay stays off, which matches "the file just changed, as if an outside program wrote it":

| Cause | What happens | How to tell |
|---|---|---|
| **Inline Diffs off** (auto-keep) | Every native edit lands immediately, no Keep / Undo | Cursor Settings → Agents → Applying Changes → Inline Diffs. The section is in the Editor Window; the Agents Window hides it (`Cmd+Shift+P` → Open Editor Window). Off and on, then fully quit, if the toggle already looks on. Staff: threads [156889](https://forum.cursor.com/t/how-to-disable-auto-keep/156889), [161325](https://forum.cursor.com/t/cursor-3-5-17-removed-keep-undo-and-applies-agent-changes-directly/161325), [165428](https://forum.cursor.com/t/inline-review-feature-with-keep-revert-missing-since-recent-updates/165428), [162532](https://forum.cursor.com/t/after-updating-cursor-agent-mode-applies-file-changes-directly-to-disk-with-no-red-green-inline-diff-and-no-keep-undo-or-accept-reject-controls-settings-that-used-to-control-this-either-dont-exist-in-my-ui-or-have-no-effect-this-removed/162532) |
| **Partial-highlight bug** | First hunk (sometimes a couple) gets red/green; later hunks in the same turn apply with no highlight, including in Review | Chat still lists the later edits. Staff, 2026-02-19, threads [152099](https://forum.cursor.com/t/only-some-diffs-are-shown-whhen-agent-makes-changes/152099) and [152208](https://forum.cursor.com/t/the-diffs-are-not-rendering-in-ide-as-agent-makes-code-updates/152208). One auto-apply regression was called fixed 2026-04-07 ([154887](https://forum.cursor.com/t/regression-ai-edits-applying-automatically-without-diff-approval-ui/154887)); visibility reports continued ([157404](https://forum.cursor.com/t/agent-changes-no-longer-show-in-files/157404), [158321](https://forum.cursor.com/t/inline-diff-bug-is-back/158321)) |
| **Shell / script write** | Python, `sed`, `cat`, or any terminal write hits disk; the editor reloads via the file watcher | The turn shows a terminal command, not a file-edit card. Review panel and "Last Agent Turn" omit them. Source Control and Agents Window → Changes → Uncommitted still show them when the file is in git. Staff: [162348](https://forum.cursor.com/t/agent-edits-made-via-the-terminal-script-shell-writes-dont-appear-in-the-inline-edit-review-ui/162348), [167478](https://forum.cursor.com/t/cursor-grok-4-5-model-does-not-make-inline-diff/167478), [174000](https://forum.cursor.com/t/llm-not-using-apply-patch-when-generating-code/174000). Some models prefer this path |

Probe, 2026-10-23: one native file-edit (not a shell write) appended four comment lines at the end of a `.tex` file in a folder outside this persona's projects. That tree has no `.git`. A pure insertion has no red lines; green on the new comments means the overlay attached.

### Cold-AI retrieval probes: "key file reached" saturates; score answer correctness first

`evidence-supported` (n=2 runs on this persona). Original observation: `universal/MONITORING.md` entry *Cold-AI discoverability probes: a strong `auto` navigator saturates raw REACH* (2026-09-15), resolved on its second run and now in `universal/MONITORING_ARCHIVE.md`.

- **What saturates.** A probe asks a cold AI one question against a persona snapshot and records whether it opened the file that holds the answer ("reach"). Reach hits the ceiling and cannot tell two layouts apart: navigators glob and grep the whole tree and guess file names.
- **Run 1 (2026-09-15)**: Cursor Python SDK harness, `--model auto`, prior vs candidate: every probe reached its target in both arms; the usable signal was route directness and use of `reference/_INDEX.md` as a hub.
- **Run 2 (2026-12-09, cycle 2026-12)**: Claude Code subagents, a weaker main arm (`haiku`, effort `low`) with a `sonnet` / `low` calibration pair per iteration, prior vs candidate snapshot per question. Reach stayed saturated even on the weaker model (Haiku: key file reached in 79 of 80 runs, the miss still answered correctly from another file); most probes reached the answer by one grep over the root rather than through the indexes.
- **Scoring that discriminated**: answer correctness first (facts checked against the memory text, each answer read before counting a miss); key file reached, files opened and tokens as secondary signals. Tokens did move: moving content to an on-demand archive kept answers correct but raised the cost of the probes whose answers moved (+59–70% on two of five), which reach alone would not show.
- **Calibration lesson**: the stronger model at low effort sometimes skips the start-at-the-indexes instruction and answers from one grep, missing a label stated only in a file header (a status-tier legend). Same miss on both arms = no layout effect; read the answer, not only the score.
- **Vague-subject probes discriminate where term-anchored ones saturate** (2026-12-18, n=1): questions that name no project, vendor or
  part ("the motor says its position is 0 while turning", "how do I get old entries out of a long session log") tested whether a cold
  AI finds content from its subject; all four reached the right hub or on-demand rule. Use them for any discoverability change; keep a
  few term-anchored probes as controls.
- **Harness notes**: verify every probe key against the prior snapshot before use (keys go stale as memory evolves); confine each probe to its snapshot root and log any refused out-of-root read; cap total runs.

### Memory-maintenance cycle: run the high-assurance persona's method; what this persona's runs add

`evidence-supported` (n=3 runs on this persona: 2026-09-15 lifecycle experiment, 2026-12-09 cycle 2026-12, 2026-12-16 cycle 2026-12-16).

- **Canonical method (not restated here)**: `onflow/high-assurance-engineering` → `.cursor/rules/memory/concepts/agent-self/memory-maintenance-cycle.md`
  (read-only; open it through the `persona-knowledge-bridge` skill). This entry keeps only this persona's evidence and additions, keyed to that
  file's register IDs so the two personas can be merged later without a translation step.
- **Reinforced by cycle 2026-12**: A1 (held-constant reference: `git archive` of a baseline commit + sha256 digest), A2 (per-iteration loop),
  B1 (accept on the paired delta), C2 (copy-forward versions, no deletes before a human-gated switchover), C3 (digest drift = hard stop),
  D2 (fidelity ledger: every claim of the baseline found by content in the candidate; merges, waivers and status changes logged).
- **Additions (n=1 each)**:
  - *Size budgets on the session-start reads plus a regrowth guard*: `lifecycle-kit/harness/check_budgets.py`, run by the SessionStart hook;
    over budget is a backlog entry, never an inline trim (`00-memory-system.mdc § Maintenance` item 7). The high-assurance persona has no
    budget: it keeps its large style catalog off the read path and reads a generated one-line-per-directive index instead. That index has been
    this persona's read path since 2026-12-10; since 2026-12-16 the two catalogs have no file budget either (never read whole). A maintenance pass also leaves headroom in every limited file, so the
    persona can keep learning before the next limit (Alex, 2026-12-09; cycle 2026-12 closed two files within 1% of their limits and the
    same day's edits overflowed both).
  - *Card + evidence split*: the always-read catalogs hold short Goal / Evaluate / Act cards with scope, count and status; full text and
    incidents sit in `universal/*_EVIDENCE.md` under the same heading.
  - *Two probe arms*: a cheap main arm (`haiku`, effort `low`) on every probe plus one seeded `sonnet` / `low` calibration pair per
    iteration; the arms agreed 5/5. Scoring: see the concept above (reach saturates; score answer correctness first). This bears on the
    high-assurance persona's open hypothesis "auto-scored trace metrics": a reach-only scorer would have shown no signal here.
  - *Check `file § Section` anchors, not only file paths*: moving a section into another file left four evidence pointers unresolved that
    the file-level check passed (found after the cycle closed). Extends C4 (a), resolve-all-links, to section anchors.
  - *Absolute counts of unresolved references are mostly noise*: of 211 unresolved file references, 3 were broken pointers with one clear fix
    and 5 had no clear successor; the rest were history, generic device file names, template names or files that exist outside the persona
    (three `sonnet` / `medium` classifier agents with a verdict table, then a stronger-model pass on the leftovers). Score the delta, as the
    high-assurance method's adoption step 4 says.
  - *Fold-in of live edits made during the cycle* (Alex, 2026-12-09; adopted, first run 2026-12-09: the cycle 2026-12 fold-in into
    `v10`): save `git diff <baseline commit> -- ai-persona/` and the untracked file list as the staged patch; apply it to a fresh copy of the
    candidate (`patch -p1 -d <candidate>` for files the cycle did not reshape, never `git apply`, which writes the live tree; by hand
    through the placement gate for reshaped ones); check every added line by content; diff live again just before the mirror and repeat
    for late edits. The fold-in is its own run with its own log folder; it ends with a checksum re-diff of the live tree and a report,
    and the switchover stays a separate human grant. Chats that keep writing live during the cycle need no other channel.
- **Additions of cycle 2026-12-16 (n=1 each)**:
  - *Run it unattended*: one scheduled run with a self-contained kickoff (grant, baseline, hard stops, "park with a default and continue"),
    a heartbeat with a status-at-a-glance block, and a resume file; it planned, swept, executed and staged without a human.
  - *Baseline from the working tree*: when uncommitted memory edits must count, `v0` is a copy of every tracked and untracked-not-ignored
    file (not `git archive`), and the fold-in diff is `diff -ruN` against `v0`, not `git diff <commit>`.
  - *Exclude the read-only cycle archives from the coverage corpus*: they quote live text, so a lost fragment can pass on them.
  - *Window rule for on-demand logs*: newest entries that fit one read stay live, the rest moves verbatim to `<log>.archive.md`, proven by a
    block-multiset comparison; a section reference resolves against the archive sibling. Grep-first probes found archived answers at about
    the same token cost.
  - *Schedule a local run in-session*: a one-shot cron job in the planning chat plus `caffeinate`; a cloud task cannot see local or
    uncommitted files.
  - *Expect the structural decisions from the review round*, not from the unattended run: the run did the mechanical, waiver-backed work;
    Alex's answers to the parked questions produced the catalog-budget removal, the confirmed index, and (two days later) the
    discoverability test and the always-on / on-demand rule split. Plan the review file as a main deliverable.
  - *Sweep the rules for self-consistency right after a rule change*: the 2026-12-18 sweep found a placement step contradicting a card
    (C7), the promotion ladder read as a gate on concept files (M3), and text still calling the confirmed index provisional.
  - *Smoke-test what each host loads, rules included*: three cycles checked the memory read order but not that the Claude Code hook named
    only rules `01` and `04`, so `00` and `02` went unread there until 2026-12-18.
  - *No snapshot archive when git holds the states*: baseline and result are tags, later states commits; the interim copies are covered by
    the MIGRATION ledger and waivers, so the records (about 110 KB) are archived and the 59 MB of copies and the 4.4 MB inventory are not.
    Record: `../projects/ai-tooling/lifecycle-kit/archive/2026-12-16_EXPERIMENT-LOG.md`.
- **Scripts and probe pool**: `../projects/ai-tooling/lifecycle-kit/harness/cycle-2026-12/`; third run: `…/cycle-2026-12-16/`.
- **Archive before cleanup (2026-12-10, n=1)**: an organized experiment log + the verbatim working records in the lifecycle kit, and one
  compressed raw archive of the working folder in which the full snapshots are replaced by a diff chain from the baseline commit
  (17 copies, 51 MB → 1.8 MB of patches; 1.45 MB archive); rebuild verified byte-identical before the folder may be removed. Record:
  `../projects/ai-tooling/lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md` § 11.
  The raw archive stays compressed (keeps snapshot diffs out of keyword searches over the tree) and in plain git, not Git LFS: `git archive`,
  the cycle's baseline step, exports LFS files as pointer stubs, and a clone without `git-lfs` installed gets stubs too.

### Staging persona learnings during a maintenance window

`unverified` (n=1: cycle 2026-12, 2026-12-09). Method: the high-assurance persona's workstream staging mode
(`onflow/high-assurance-engineering` → `.cursor/rules/memory/concepts/agent-self/workstream-staging-mode.md`), referenced, not copied.
What this persona does differently:
- The stage sits in the cycle's gitignored working folder: `ai-notes/<cycle>/staging/` with a `README.md` (the staging rules),
  an `ACTIVE` file (`mode: off | opt-in | all`) and one entries file per chat. No shared index: two chats appending to one file race.
- Each entry is pre-routed to the candidate's layout (kind, target file and heading, scope and status, verbatim source, exact text to
  insert, counts as deltas, fold-in state), so the fold-in is mechanical.
- Two channels into the new persona: chats that keep writing live are captured by the git-diff fold-in; chats that must not write
  live (the cycle executor, or every chat in `all` mode) stage. The same incident counts once.
- The SessionStart and Stop hooks read any `ai-notes/*/staging/ACTIVE` and tell the session to stage while the mode is not `off`.

### Generated directive index instead of whole-catalog reads at session start

`evidence-supported` (n=1 paired-probe run, cycle 2026-12, 2026-12-10) for "no correctness regression shown"; the read order itself is
confirmed since 2026-12-16 (`04-multi-project.mdc § M5`, watch-for in `universal/MONITORING.md` *Directive index missed a card*). Method: the
high-assurance persona's generated style index (`onflow/high-assurance-engineering` → `.cursor/rules/memory/style/_INDEX.md`, generator
`scripts/gen-style-index.py`, read order in its `01-memory-system.mdc § Active retrieval at session start` item 5), referenced, not copied.
- Shape here: `universal/DIRECTIVES_INDEX.md`, one line per card of both catalogs (`WORKING_STYLE.md` and `CODING_PRINCIPLES.md`), per
  catalog and section: `title — Evaluate cue — scope · count · status · L<line>`; generator `projects/ai-tooling/lifecycle-kit/harness/
  gen_directive_index.py` (`--check` = stale test, run by the Claude Code SessionStart hook). Session start reads the index + the WS
  header lines, then opens matching cards by line; neither catalog is read whole, for code work either (decided by probe).
- Where it differs from the high-assurance index, and why: both catalogs in one file (a coding card is found during non-code work too);
  scope, reinforcement count and status on each line (the *Directive Confidence Scaling* principle of `01-interaction-style.mdc` scales compliance by count, so the line shows how
  firmly to follow before the card is opened); a size budget (20 KB at adoption, 30 KB since 2026-12-10), met at adoption by cutting the title to 66 and the cue to 38 characters and putting
  the file name in the heading (the first cut at 95/95 with `FILE:line` was 27.7 KB); the generator finds the rules folder from its own
  path, so it runs in staged copies without git; the two catalogs have no file budget (Alex, 2026-12-16: "We keep raising the
  limit and then bump into it soon again"): each card is capped instead (about 1.4 KB), and an index miss is fixed in the index line. Next step when the index nears
  its 30 KB budget: one index per catalog, as the high-assurance persona keeps `style/_INDEX.md` and `concepts/coding/_INDEX.md` apart.
- Measured (36 runs; boot-then-task probes: the subagent runs the snapshot's own M5, may not search the memory tree afterwards, and
  answers a task; 8 name-cued + 8 task-described probes): Haiku / low first runs `v13` (whole catalogs) 16/16, `v14` (index) 15.5/16; the
  one partial (a per-frame clamp probe) was correct on re-run and its causes appeared on the prior arm too (the task read as a wrap; the
  timing section unread under a brief bug). Sonnet / low calibration pair on that probe: 1 → 1. Tokens per run −10% (code work −13%,
  other −7%), much less than the −56% / −77% in catalog bytes: rules, `MONITORING.md`, `concepts/_INDEX.md` and over-reads dominate.
- Observed: weak models over-read (5 of 8 code-work runs on the index arm read 50+ lines of `CODING_PRINCIPLES.md`; most read
  `SESSION_LOG.md` past the living summary) — correctness held, the token gain shrank. Free-search probes cannot test an index (they grep
  the card by keyword); a probe task must admit one reading only (the clamp task did not); regex scoring missed two correct answers,
  so every answer is read by hand. Record: `../universal/CHANGELOG.md § 2026-12-10 — directive index`; experiment log (with the
  running *After adoption* record): `../projects/ai-tooling/lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md`.
- Limits of this evidence (2026-12-10 review): it shows no regression on 16 probes, not better retrieval; the probes were written by the
  chat that built the index, and only 8 tested a task phrased without the card's words (one run each, mostly Haiku), so everyday misses
  are the real test (the watch-for above). Headroom: the index costs ~143 B per card (119 cards, 16,964 B); budget 30 KB (Alex,
  2026-12-10) leaves room for ~90 new cards, or for longer title / cue cuts if an index miss calls for them.

### Distilling a source corpus into persona rules with sub-agent readers, judges and reviewers

`evidence-supported` (n=1: the coding-tutor research distillation, 2026-12-22; 59 source digests, 3 passes, then 6 review rounds
of a 71-card persona draft; material defects found by the two judges per round 6, 4, 3, 0, 1, 0). Run records are local to that project; the summary is in `CodingTutor/tutor-build/LOG.md`.
- **Cheap first pass, judged second pass.** Haiku readers for the first pass were fast but made misreadings (a reversed session
  order, an effect direction flipped, an authors' hypothesis reported as a finding) that reached the synthesis. A second pass of
  Sonnet readers with one independent Sonnet judge per digest caught them. Budget for a judge per digest from the start.
- **Targeted re-read pass to converge.** Re-reading only the sources whose judges left open questions (8 of 59), against both
  earlier digests and the judge file, settled them; a synthesis comparison judge then found no material change, which ended
  the passes one pass under the cap.
- **Three reviewer kinds find different defects.** Fidelity judges (claims vs sources) find overclaims where a card summarises
  more strongly than its digest, most often for non-PDF sources (a podcast). Consistency judges find contradictions between cards
  and between the startup tier and its cards. Cold-AI scenario tests find routing gaps (no trigger leads to the right card) and
  missing content; the card-by-card judges do not see these. Use a fresh scenario set each round, or the test converges only on
  the scenarios it has already seen.
- **Fixes are new text and need their own check.** Content added to fill a scenario gap was written from digests and carried
  new errors (a code example missing a required keyword argument, an open hardware question stated as fact). Check every code
  fragment against the source code, not the digest, before the round ends; it happened in rounds 3 and 5, both times in text
  the master wrote between rounds (once from memory of a signature read minutes earlier).
- **Give the judges the project's design inputs.** The last fidelity judge caught a rule the master had added that contradicted
  a recorded design input (how the auditor identifies themselves); reviewers should check new rules against the design-input
  file, not only against the sources.
- **Usage limit:** see "Scheduling a continuation of local work" above.

## Candidate concepts (`[anticipated]` — pointers, NOT yet established knowledge)

These are expected to graduate into real `### concept` entries above once observed/verified *on this persona's own tooling*. They are recorded here only for discoverability; do not cite them as findings. Primary source for all: the lifecycle launcher prompt `../projects/ai-tooling/lifecycle-kit/launcher-prompt.md` (preserved in-tree) + the HA methodology bundle above.

- **Cold-AI retrieval probe harness (Cursor SDK)** `[anticipated]` — stages a rule-tree copy into a fresh temp `.cursor/rules`, runs cold-AI probes via the Cursor Python SDK (venv `/Users/alex/Development/PythonVEs/flow`, py3.10), captures which files the cold AI opens; the file-reach delta between two versions is the discoverability signal. Persona-agnostic (`../projects/ai-tooling/lifecycle-kit/harness/run_probe.py`) — point it at this persona's tree, not HA's. *To verify on first run against this persona.*
- **Harness permissions gotcha** `[anticipated]` — the probe must run out-of-sandbox (creates a temp dir) and Cursor auto-review misreads planted probe tokens as "secret exposure"; unattended runs need an `~/.cursor/permissions.json` "always allow" entry naming the exact command + pinned interpreter. Re-issuing such an entry is a permissions grant → human-gated. *To confirm the exact entry shape at calibration.*
- **Stale expected-reach keys** `[anticipated]` — each probe's "files a good persona should surface" key is layout- and domain-specific; reused keys from another persona/layout are wrong. Regenerate keys against a fresh live inventory at calibration. *To operationalize for this persona's domains.*
- **Additive-first structural edits win** `[anticipated, cross-experiment candidate]` — prior HA run: every measured discoverability win was additive (new index/hub/back-link), not a destructive move. *To retest here; if it holds, promote toward `universal/PATTERNS.md` via `crossref/BY_PATTERN.md`.*

## Permissions and local plugins in headless tests vs a real install (evidence-supported, 2026-12-26)

[domain:ai-tooling] (1) A headless `claude -p` session in a never-trusted folder did not apply that folder's `.claude/settings.json`
allow rules: `Bash(tutor-new-student *)` was denied from the project file and allowed from `--allowedTools`; record writes covered
by `Edit(records/**)` were denied in 3 of 4 runs (probe + 4 harness runs, `--permission-mode dontAsk`, CLI 2.1.285). The docs tie
project allow rules and project plugins to the workspace trust check, so a harness that tests an install's allow-list must pass
the list on the command line (simulating trust); the real install must answer the trust question. (2) Plugin `bin/` executables
are on the Bash tool's PATH (docs; seen working with `--plugin-dir`), so a fixed plugin command can be pre-approved by its bare
name. (3) `claude plugin marketplace add <folder>` + `claude plugin install <p>@<mkt> --scope project` work with a fresh, empty
`CLAUDE_CONFIG_DIR` and no login; the install writes `enabledPlugins` into the project settings and caches a copy of the plugin
under `<config>/plugins/cache/`, so later edits need a version bump and `claude plugin update`. (4) Docs: the VS Code extension
starts conversations in auto mode since 2.1.283 unless `initialPermissionMode` is set; `Edit(...)` rules cover Write; `//path` is
absolute, `~/` home, a bare path is relative to the working directory; compound commands are checked part by part.
Source: coding-tutor beta batch (`CodingTutor/tutor-build/experiments/2026-12-26_batch7-tests.md` § 2).

## Isolating a Claude Code test from the user's own set-up in VS Code (unverified, 2026-12-26)

[domain:ai-tooling] On macOS, VS Code takes the login shell's environment at start-up, so a `CLAUDE_CONFIG_DIR` exported in the
shell profile reaches its Claude Code extension, which then loads the user's global `CLAUDE.md`, user skills, plugins, hooks and
model settings into every session. The extension's `claudeCode.environmentVariables` setting has scope `machine` (user settings
only, not per workspace). Candidate isolation without touching settings: a second VS Code instance started from Terminal with
`--user-data-dir <folder>` and a fresh `CLAUDE_CONFIG_DIR`; verify in the session with `echo $CLAUDE_CONFIG_DIR` and `/skills`. VS Code profiles separate settings and extensions but not the process environment, so a profile alone does not isolate it; within a test profile, its `claudeCode.environmentVariables` can set the variable (machine scope accepted there: unverified).
Source: read-only checks for the coding-tutor real-world test (`CodingTutor/ai-notes/consolidation-2026-12-26/config-folder-findings.md`).
