# Session Log — ai-tooling

Per-project session memory for **ai-tooling** (`meta` family: AI tooling + self-improvement of *this* persona). Behavioral/process directives: `../../universal/`. Method-discipline references: `../../../reference/*` + `../../../00-memory-system.mdc`. Roster + routing: `../_INDEX.md`. External method/harness source (read-only, not this persona): `high-assurance-engineering` — see `CONTEXT.md § Entry points`.

## Sessions
## 2026-12-18: Session — [project:ai-tooling] (switchover of cycle 2026-12-16; discoverability rule; PlanetX / Nezha V2 hub)

- Wrap-up (`/experiment-wrapup-to-memory`, plan approved by Alex): experiment log + records in `lifecycle-kit/archive/2026-12-16_*`;
  lessons in `../../concepts/ai-tooling.md`; skill rewritten for Claude Code as maintainer. Open: the Claude Code skill link points at
  the high-assurance copy (`../../MAINTENANCE_BACKLOG.md`); the working folder, its cleanup script and the old `ai-notes/pr-body.md` were moved to the macOS Trash by Alex (2026-12-18).

- Later the same day: always-on / on-demand rule split, as in the high-assurance persona (`../../universal/CHANGELOG.md § 2026-12-18 —
  always-on and on-demand rules`). New on-demand rules `../../../10-memory-system-detail.mdc`, `../../../11-domain-structure-detail.mdc`;
  Claude Code hook `~/Development/claude-code/hooks/ai-persona-session-start.sh` names `00`, `01`, `02`, `04`.
  Check: one cold Haiku/low probe ("a session log got long; how do I move old entries out without losing anything, and is there a
  script?") went from the `00` summary to `10 § Maintenance` and answered with the procedure and `archive_logs.py`; no new broken
  reference; every line of old `00` / `02` kept verbatim except the two condensed `02` paragraphs (M1 pointer, seeded-domain list).

- Switchover to `v8` done on Alex's grant (rollback tag `persona/pre-2026-12-16-switch`, result tag `persona/2026-12-16-cycle`). The
  live tree had not changed since the cycle's baseline, so no fold-in was needed.
- Alex's direction: persona knowledge is structured for discovery by a cold AI with a vague task, by the knowledge's own subject. Added
  as `04` § Placement gate *Discoverability test* and a WS card; first application: hub `../../concepts/planetx-nezha.md`. Details:
  `../../universal/CHANGELOG.md § 2026-12-18`.
- Check: three cold Haiku/low probes with vague questions (motor reads 0; LED ring wire and pixel order; plug-in buttons) all reached the
  hub from its index line and answered correctly; every always-read file read whole in one call (smoke test of the switch). The button
  answer came only from the exp16 repo note: nothing about the buttons is consolidated in a concept file yet (backlog item).
- Self-consistency pass after the rule changes (Alex's request): todo list and fixes in `../../universal/CHANGELOG.md § 2026-12-18`
  (*Self-consistency pass*). Not changed, by design: four session-start files sit under the 15% headroom target (MONITORING, concepts
  index, central living summary, exp16 CONTEXT), a target for maintenance passes; the three promotion-due cards wait for Alex (backlog).

## 2026-12-16: Session — [project:ai-tooling] (memory-maintenance cycle 2026-12-16, one autonomous run)

- Scheduled by Alex (`/schedule`, 5 am local) as a self-contained kickoff; ran without a human on staged copies `v0`–`v7` in the gitignored
  working folder (records now in `lifecycle-kit/archive/2026-12-16_cycle/records/`: plan, lens sweep, heartbeat, ledgers, probes). Outcome and numbers:
  `../../universal/CHANGELOG.md § 2026-12-16 — cycle 2026-12-16`; instruments `lifecycle-kit/harness/cycle-2026-12-16/`.
- Insight: probes on all 13 questions answered correctly on both arms (reach saturated a third time); with grep-first probes, verbatim
  archives in the same folder cost little (tokens within ±35%), so the window rule trades almost no retrieval for one-read logs.
- Insight: the coverage check of cycle 2026-12 searched the whole tree, including the read-only archive of that cycle, which quotes live
  text; excluding it closed a path by which a lost fragment could pass.
- Review round (Alex, same day; staged copy `v8`): the three staged `00` items accepted. The directive catalogs leave the file budgets
  (modelled on the high-assurance persona, whose 265 KB style catalog is never read whole): the index is confirmed as their read path,
  each card is capped at about 1.4 KB, and the index splits per catalog when it nears its budget. The zero-read investigation is not a
  second incident for *instrument stages before speculating* (Alex: exploratory work); new MONITORING entry on reading vendor reference
  code before a board sweep. Details: `../../universal/CHANGELOG.md § 2026-12-16`.
- Open: Alex's switchover grant; the exp16 `CONCLUSIONS.md` size item (suggestions given to Alex, not applied).

## 2026-12-10: Session — [project:ai-tooling] (cycle 2026-12 archived for later learning)

- Alex asked for "a well-organized experiment log that later persona memory can inspect for inspiration and learning" and for an archive
  of what to keep before the cycle's working folder is cleaned. Written: `lifecycle-kit/archive/2026-12_EXPERIMENT-LOG.md` (timeline, size
  trajectory, probes, decisions, what worked, difficulties, tuning; § 9 *After adoption* is maintained, fed by the MONITORING entry
  *Directive index missed a card*); `lifecycle-kit/archive/2026-12_cycle/` (verbatim records + `2026-12_cycle-raw.tar.gz`: the whole
  working folder and all 17 snapshots as a diff chain from `d2f592f`, rebuild verified byte-identical). Reusable instruments added to
  `lifecycle-kit/harness/cycle-2026-12/` (`check_plus_lines.py`, `index-experiment/`).
- Also archived verbatim: the 2026-09 structure passes `ai-notes/corpus-persona-integration/` and `ai-notes/provisional-marker-pass/`
  → `lifecycle-kit/archive/2026-09_passes/` (88 KB, with a README).
- Close-out consolidation: WS / CP header dates, roster last-touched (exp16, ai-tooling), central living summary names the directive index,
  backlog index item → Completed, ai-tooling `CONTEXT.md` next steps current. Working folders removed by Alex (moved to the macOS Trash).
- Directive-index budget 20 → 30 KB (Alex approved the recommendation): `../../../00-memory-system.mdc § Maintenance` item 7,
  `lifecycle-kit/harness/check_budgets.py`, cycle checker; record `../../universal/CHANGELOG.md § 2026-12-10 — directive-index budget`.
## 2026-12-10: Session — [project:ai-tooling] (2026-12 cycle switchover)

- Switchover under Alex's grant: the live diff since `d2f592f` was unchanged since the fold-in, so the only new input was one staged exp16
  entry (host-test traps), folded onto the last snapshot; candidate checks passed (coverage 100%, no new dangling references, budgets ok,
  index current, `06` and the grant ledger identical to the baseline). Mirrored over `.cursor/` without deletions; commit `f646242`, tags
  `persona/pre-2026-12-switch` (before) and `persona/2026-12-cycle` (after). SessionStart / Stop hooks and `/wake` skill installed from the
  staged copies (originals backed up first, outside the repo). Record: `../../universal/CHANGELOG.md § 2026-12-10 — switchover`.
## 2026-12-10: Session — [project:ai-tooling] (directive-index experiment on staged copies)

- Ran the directive-index experiment Alex delegated (2026-12-09) on the cycle's staged copies; nothing live changed. Kept: session start
  reads a generated one-line-per-card index instead of the two catalogs whole. Record: `../../universal/CHANGELOG.md § 2026-12-10 —
  directive index`; finding: `../../concepts/ai-tooling.md` § *Generated directive index instead of whole-catalog reads*.
- Artifacts: `lifecycle-kit/harness/gen_directive_index.py`, `../../universal/DIRECTIVES_INDEX.md`; staged SessionStart / Stop hook and
  `/wake` skill edits (installed at switchover).
- `00-memory-system.mdc § File Architecture` row for the index: approved by Alex 2026-12-10, added on the follow-up snapshot together
  with the card *When a memory-structure change is foreseeable, try it now as a reversible, measured experiment*.

## 2026-12-09: Session — [project:ai-tooling] (2026-12 memory-maintenance cycle executed on staged copies)

- Executed iterations I0–I6 + close unattended in Claude Code, one full persona copy per iteration, each verified before the next; nothing
  live changed. Outcome and file map: `../../universal/CHANGELOG.md § 2026-12-09 — cycle 2026-12`. Switchover (fold-in of live changes,
  mirror, tag) waits for Alex's grant.
- Artifacts: `lifecycle-kit/harness/check_budgets.py` (size-budget guard), `lifecycle-kit/harness/cycle-2026-12/` (inventory, coverage,
  checker, section-ref and probe tools + pool); staged edits to the SessionStart / Stop hooks and the `/wake` skill (installed at switchover).
- Insight [project:ai-tooling]: no-loss restructuring was checkable mechanically — a frozen claims inventory of the baseline (6,948 items),
  content-based matching and a per-item waiver ledger made every intentional change visible (22) and every accidental loss a miss.
- Insight [project:ai-tooling]: probe reach saturated again, now on `haiku` / low — promoted to `../../concepts/ai-tooling.md § Cold-AI
  retrieval probes`. Moving content to an on-demand archive kept answers correct but raised probe cost on the moved topics.
- Insight [project:ai-tooling]: card trimming to fit a byte budget hit diminishing returns after four passes (< 300 B each in the last two);
  the next lever for `WORKING_STYLE.md` is a budget decision or a split by section (backlog).
- Review round with Alex (same day): decisions applied on the staged copy — WS budget 50 KB, `[task]` row retired, one promotion, method
  concept `../../concepts/ai-tooling.md § Memory-maintenance cycle` (references the high-assurance persona's method), reference repair.
- Insight [project:ai-tooling]: the close check resolved file paths but not `file § Section` anchors, so four evidence pointers into a
  section this cycle moved stayed broken until a section-anchor pass; recorded in the method concept.
- Insight [project:ai-tooling]: three `sonnet` / `medium` agents with a fixed verdict table classified 211 unresolved references in about
  a minute each; 1 fix from them, 2 more from the stronger-model pass on their "external" and "placeholder" rows. Cheap classification,
  then a strong pass on the leftovers, fit this job; most "dangling" references were not broken.
- Insight [project:ai-tooling]: during the cycle the Stop hook kept asking for live memory writes the cycle forbade; the answer was
  "staged in the candidate" each time. The hooks installed at switchover read `ai-notes/*/staging/ACTIVE` and point the session to
  the stage instead (`concepts/ai-tooling.md § Staging persona learnings during a maintenance window`).
- Fold-in kickoff written: `ai-notes/2026-12-09_memory-maintenance-cycle/FOLDIN-KICKOFF.md` (live git diff + staged entries → `v10`; log in `foldin/`; no switchover).
- Fold-in run (2026-12-09): `v10` = `v9` + 9 live hunks (1 by `patch -p1` on an unreshaped file, 8 by hand into the card / evidence /
  history layout) + staged S1–S14. Every added line of the live patch found in `v10`; coverage 100% (46 waived). Log:
  `ai-notes/2026-12-09_memory-maintenance-cycle/foldin/LOG.md`.
- Insight [project:ai-tooling]: the cycle closed two always-read files within 1% of their budgets (CP 786 B, exp16 `CONTEXT.md`
  149 B of headroom); the same day's live edits pushed both over. A budget set at cycle close needs headroom for at least a day's
  edits, or a rotation rule that the writer applies without a decision.


## 2026-12-09: Session — [project:ai-tooling] (2026-12 memory-maintenance cycle planned)

- Planned (not executed) a full cycle after a `/wake` could read only half of `WORKING_STYLE.md` / `CODING_PRINCIPLES.md`. Alex's decisions
  (cards + evidence, autonomous merges reviewed at end, four extra scope items, copy-based staging + gated switchover with fold-in) and the
  method imported from the high-assurance-engineering persona's 2026-08/09 cycles are in the plan:
  `ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/plan_v1.2.md` (one end-of-planning lens sweep, notes in `reviews/`); execution granted, started from `KICKOFF.md` there; probes Haiku/low with a 10-run Sonnet/low calibration arm. Backlog item:
  `memory/MAINTENANCE_BACKLOG.md`.

## 2026-10-20: Session — [project:ai-tooling] (Claude Code `Stop` hook now targets this persona)

- Ask (Alex, in the Cursor-hosted Claude Code extension): make the Claude Code Stop hook use `ai-persona` as the persona. Decisions (Alex, via question): reflection **writes into this `memory/` tree** (not Claude auto-memory / `~/Git/claude-persona`), and applies **only when the ai-persona workspace is open**.
- Artifact: `/Users/alex/Git/claude-persona/hooks/reflect-stop.sh` (outside this repo; wired from the Claude user-level `settings.json` Stop event). New branch: if the hook payload's `cwd` equals or is under `ai-persona/`, it blocks once with a reflection message that mirrors `03-memory-update-triggers.mdc` + the `04-multi-project.mdc` placement gate and M1 detection; any other `cwd` still gets the original claude-persona checklist. Anti-loop guards (`stop_hook_active`, per-session sentinel, `CLAUDE_BRIDGE=1` skip) unchanged. Tested: ai-persona root/subdir → new message; other project and look-alike path `ai-persona-other` → old message.
- Caveats (status: evidence-supported, not yet observed over a real session beyond the first firing): (1) detection keys on `cwd` only — a session whose primary dir is an experiment folder (ai-persona only as an add-dir) gets the old checklist; (2) "only when open" was implemented as "new behaviour only there", not "silent elsewhere" — switch to `exit 0` if Alex wants silence; (3) Claude-side `~/.claude`-style `CLAUDE.md` and the `persona-knowledge-bridge` skill still call the Cursor persona read-only — this hook is an explicit exception, those docs were not changed; (4) every reflection write now dirties the CircuitPython repo.
- Finding (evidence-supported; `ai-persona/` has no `CLAUDE.md` / `.claude/`, and the Claude session's startup context held only the user-global `CLAUDE.md`): a Claude Code session in this workspace is **not governed by the persona's `.cursor/rules` always-on rules** (`00`–`06*.mdc`, M5 read-order, destructive-ops stub) — the extension does not read them. The Stop hook is the only link; Claude follows its write-routing but not the read-order. Open option offered to Alex (not decided): a workspace `CLAUDE.md` importing the key rules + M5 read-order, and/or a `SessionStart` hook that loads the always-read files (mapping in `reference/host-adaptation-claude-code.md` §2).
- Follow-up (same day, Alex: "phase out `~/Git/claude-persona`" + "yes" to the SessionStart option). Hook scripts moved out of that repo into the Claude config dir: `~/Development/claude-code/hooks/ai-persona-stop.sh` (Stop; silent outside ai-persona, so no fallback checklist remains) and `ai-persona-session-start.sh` (SessionStart, no matcher so it also fires after compaction; injects ~6.5 KB: the M5 read order, `06-destructive-operations.mdc` and `03-memory-update-triggers.mdc` without frontmatter). The big memory files (`WORKING_STYLE.md` ~109 KB, `CODING_PRINCIPLES.md` ~98 KB, `MONITORING.md`, `concepts/_INDEX.md`, central `SESSION_LOG.md`) are named for the model to read, not inlined. User-level `settings.json` now points at the new scripts; user-global `CLAUDE.md` persona section now names ai-persona and no longer references claude-persona or the `persona-kernel` skill. Tested: both scripts in ai-persona (injects / blocks once) and outside it (no output). Observed working on a session restart later the same day (status: evidence-supported): the SessionStart context was injected with the read order, destructive-ops gate and update triggers, and the Stop hook fired with the ai-persona message. The `compact` firing is still unobserved (see the open question below).
- Phase-out, skills (Alex agreed): the `persona-kernel` and `persona-knowledge-bridge` symlinks in `~/Development/claude-code/skills/` were moved (not deleted) to `skills/.trash/*.symlink-20261020`; `persona-knowledge-bridge` is now a real directory there (copied from the old repo, with its claude-persona root hint, `persona-kernel` row and `pending-for-cursor.md` capture step replaced by ai-persona references / "state it in the reply"). `persona-kernel` is dropped, not replaced. Restore = move the symlink back.
- Phase-out, still undecided (no deletion without a grant): the `~/Git/claude-persona` repo itself (nothing references it any more); `learnings/universal-directives.md` (3 Claude-originated directives, still inlined in the global `CLAUDE.md`); `pending-for-cursor.md` (~88 KB of Claude-side evidence for the other Cursor persona, now with no capture path).
- Directive fold-in (Alex asked): the one Claude-originated directive not yet in the user-global `CLAUDE.md`, `persisted-content-is-state` (persisted docs/memory describe current state only; history to git; reinforcement/promotion tracking excepted), was added to its cross-project directives. The other three (150-char comment prose, current-state-only comments, precise-and-accessible comments) were already inlined there. Not checked: whether ai-persona's `WORKING_STYLE.md` / `CODING_PRINCIPLES.md` already hold equivalents; no reconciliation done.
- Finding (status: unverified; from Claude Code docs via a docs-lookup subagent, not tried in this Cursor window): the Claude Code VS Code extension can collapse thinking and tool calls through **Focus view** — VS Code setting `claudeCode.focusView` (default `false`), toggle `Ctrl+Option+F` on Mac or the command "Claude Code: Toggle Focus view" (needs extension v2.1.221+; installed here is 2.1.304). Terminal equivalent: settings.json `viewMode` = `default`|`verbose`|`focus` (needs `"tui": "fullscreen"`, already set). Thinking blocks are collapsed by default, `Ctrl+O` toggles all, and `showThinkingSummaries` only changes what an expanded block shows. No documented collapse option for edit/diff blocks (only per-change Accept/Reject, v2.1.275+). Undocumented: whether `claudeCode.focusView` and `viewMode` share state, and any Cursor-specific behaviour (docs cover VS Code 1.94+). Test: toggle Focus view and see whether edit blocks collapse.
- Open question from Alex (status: unverified; the compact firing was not observed): does the SessionStart hook keep the persona from being lost to context compaction? Assessment: the no-matcher hook should re-fire with source `compact` and re-inject the ~6.5 KB identity block (read order, destructive-ops gate, update triggers); the Stop hook is event-based and unaffected. NOT preserved: the large memory files read earlier (`WORKING_STYLE.md` etc.) survive only as the compaction summary, and the re-read instruction is advisory, not enforced (about 50 KB-class re-read cost if followed). Options offered, not decided: a `compact`-only matcher that re-injects the gate and triggers plus an explicit "re-read `WORKING_STYLE.md` + active project `CONTEXT.md`" line, and/or a `PreCompact` hook asking the summary to keep the active project and open persona tasks. Verify by watching a real compaction.
- Observation: the Cursor window list is derivable from the Claude extension's `--add-dir` args / `extension-host (user) <workspace>` process names — one window `ai-persona` with a 12-folder multi-root workspace.

## 2026-09-27: Session — [project:ai-tooling] (port `/memory-light` skill)

- Ported the light end-of-chat memory pass from `onflow/high-assurance-engineering` `.cursor/skills/memory-light/SKILL.md` into `.cursor/skills/memory-light/SKILL.md`. Vehicle = Cursor project skill (`disable-model-invocation: true`) → slash `/memory-light`, human-triggered only. Reachable when `ai-persona` is an open workspace root. No `.mdc` twin; no always-on reminder added to `03-memory-update-triggers.mdc` (source forbids that).
- **Dependency remap** (source → this persona): HA `04-memory-update-triggers` items 1–6 → `03` items 1–4 + `04-multi-project.mdc § Placement gate` / `§ M1`; cold-AI + migration spectrum → `reference/cold-ai-paradigm.md § 2` + `WORKING_STYLE.md` wrap-up / working-notes rows; `TWO_LEVELS_OF_LEARNING.md` → directive catalogs vs `MONITORING` / `unverified` `CONCLUSIONS`; full cycle → `lifecycle-kit/README.md` + `00 § Maintenance`; park-heavy → existing `memory/MAINTENANCE_BACKLOG.md`. This persona has no `/no-memorize` skill — collision still fires on an explicit don't-record instruction. Sibling boundary added on `/experiment-wrapup-to-memory` ("not this skill" names `/memory-light`). Not yet run.

## 2026-09-20: Session — [project:ai-tooling] (skill inventory + restore backup)

- Catalog + restore copies: `ai-persona/skill-catalog/` (`INVENTORY.md` + `backup/{workspace-cursor,workspace-claude,personal-cursor,builtin-cursor,personal-claude}/`).
- 34 live skill entries (1 workspace Cursor, 1 workspace Claude, 4 personal Cursor, 28 `~/.cursor/skills-cursor` including 4 symlinks). **33 backed up.** `notebooklm` symlink → `~/.claude/skills/notebooklm` is **broken** (no `~/.claude/skills/`). Three other `skills-cursor` symlinks point at `/Users/alex/Git/rnd-ai-skills/skills/` and were dereferenced into the backup.
- `backup/` is a local restore snapshot (Cursor-managed + personal trees); do not commit unless intending to vendor those files.

## 2026-09-15: Session — [project:ai-tooling] (full memory-maintenance lifecycle EXECUTED + wrapped to memory)

The lifecycle the launcher-prompt session (below) set up was run end-to-end on branch `alex/ai-persona-maintanance` (not merged to `master`; adoption = Alex's fast-forward). Structural spine: `universal/CHANGELOG.md § 2026-09-15 — full memory-maintenance lifecycle (umbrella)` + its four child entries. This is the session narrative + method breadcrumb.

- **Method**: analysis → PLAN-v2 (integrated a self-critique that caught two *coupled* flaws — saturated probes **and** an index anchored only behind an ASK-gate; see EXPERIMENT-LOG) → 3 measured probe iterations → 8 human-approved proposals → follow-up compactions → final paired probe → consistency/bloat audit → wrap-up to memory. Discipline held: additive-first; foundational `.mdc` (00/04/06) edits proposed not auto-enacted; deletions/lossy changes human-gated; **fidelity by claims-coverage, not line-diff** (reinforces the existing directives — no *new* directive minted).
- **What changed (durable homes)**: new `reference/_INDEX.md` topic→file hub for the 22-doc read-on-demand layer, anchored from `00`+`01` See-also + central `SESSION_LOG` (**primary discoverability win** — 3 cold-path orphans given a directed route); corrected the stale bamboo-lamp R-6 standalone-open claim; indexed the `circup` concept + a `circup—pairs-with—mpy-cross` relation edge; relocated always-read header provenance (`WORKING_STYLE`/`CODING_PRINCIPLES`/`MONITORING`) verbatim into `CHANGELOG`; deduped 22× `reference/*` boilerplate into the index header; re-skeletonized drifted `concepts/_INDEX` bullets; de-duplicated exp16 `CONCLUSIONS` rows already in `concepts/*`; thinned superseded `SESSION_LOG` narrative (exp16 + exp14 + central warm-reset cluster); resynced the `ai-tooling` domain into the concept-roster echoes. Net: **always-read surface ~770→~700L** plus removal of much larger per-read header blocks; **zero information loss** (verbatim relocation / claims-coverage-verified / git-recoverable).
- **Empirical verification**: paired cold-AI probe (prior `8c4151b` vs candidate final HEAD) via the Cursor-SDK harness (archived in-tree: `lifecycle-kit/archive/2026-09_EXPERIMENT-LOG.md`; `lifecycle-kit/archive/2026-09_final-probe-VERDICT.md`) — **no discoverability regression** on any compacted always-read file; `reference/_INDEX.md` consulted as a directed hub on all 3 orphan probes.
- **Method lesson (banked → `MONITORING.md`)**: a strong `auto` navigator saturates raw REACH in these probes (both arms HIT — it globs `reference/` and guesses filenames), so the measurable signal is **route-directness + hub-consultation + no-regression, not raw reach**. Pre-register route controls next probe run; a sharper discriminator needs a weaker model or an unguessable filename.
- **Snapshot**: Alex separately removed the pre-warm-reset rollback snapshot mid-cycle (see next entry).
- **Wrap-up**: this durable record migrated via `/experiment-wrapup-to-memory` (same-host, no-plan degrade). Re-runnable machinery + prior-run evidence preserved in-tree at `lifecycle-kit/` (see its `README.md`; C8 meta-project exception documented in `00-memory-system.mdc § File Architecture`); the remaining gitignored `ai-notes/` scratch is pending cleanup.

## 2026-09-15: Session — [project:ai-tooling] (pre-warm-reset snapshot removed by Alex; refs updated)

- Alex asked whether `ai-persona/.cursor/rules/memory-pre-warm-reset-20260614-150919/` is git-tracked (digest observation: leave it unless archived out of the rules tree).
- Confirmed: **all 7 files tracked** in the CircuitPython repo (`ai-persona/` is not its own `.git`). Not gitignored. Working tree clean. Same 7 files also on `master`.
- Provenance: added `72a8575` (2026-06-15) at `.cursor/rules/memory-pre-warm-reset-20260614-150919/`; moved to current path in `2e93f17` (2026-07-15 dedicated-root).
- Restore path: working-tree delete → `git restore -- ai-persona/.cursor/rules/memory-pre-warm-reset-20260614-150919`; committed delete → revert that commit or checkout from `2e93f17`/`master`. Cheap as long as history is not rewritten.
- Distinction vs digest: a *move to an untracked archive* would **not** be git-reversible; a `git rm` of this tree would. Still a backup-delete under `06` — do not act without a grant. Inbound refs (`00-memory-system.mdc`, central `SESSION_LOG.md`, `CHANGELOG.md` rollback recipe) would need updating if removed.
- **Update (2026-09-15, later): Alex removed the snapshot himself** (working-tree delete of all 7 tracked files — git-recoverable, not the agent acting under `06`). Enacted the "if removed" ref-updates flagged above: fixed the live pointer in `00-memory-system.mdc` (now records the removal + git-restore path) and added a restore-first caveat to the `CHANGELOG.md` warm-reset rollback recipe. **Left as historical (not rewritten):** central `SESSION_LOG.md` 2026-06-14 narrative (true as of then), `mandates/multi-project.md` (executed procedure), `concepts/_INDEX.md` "reshaped from the pre-warm-reset `TECHNICAL.md`" lineage note. Bamboo-Lamp snapshot (`-171818`, separate repo) untouched. Deletion committed alongside these ref-updates; revert the commit to restore.

## 2026-09-15: Session — [project:ai-tooling] (launcher prompt for full memory-maintenance lifecycle)

- Context: kicking off a full memory-maintenance lifecycle on this persona, reusing the `high-assurance-engineering` (HA) persona's method/harness/prior-run evidence as an external resource (not adopting HA's identity).
- Work done:
  - Authored + role-clarified the lifecycle launcher prompt (now preserved at `lifecycle-kit/launcher-prompt.md`). Fixed the original handoff's role confusion — TARGET (this persona, self-maintenance) vs REFERENCE (HA, external). Remapped all paths (verified on disk), ask-triggers to this persona's foundational files (`00-memory-system.mdc`, `06-destructive-operations.mdc`, `04-multi-project.mdc`), and flagged HA's probe keys / candidate-work as domain-specific seeds to adapt not copy.
  - Created this `meta`-family project (`ai-tooling`) as the home for persona self-improvement + ai-tooling work; added roster row to `../_INDEX.md`; referenced the launcher prompt from `CONTEXT.md § Entry points`.
- Decisions confirmed by Alex (2026-09-15): operating model = **live edits on branch `alex/ai-persona-maintanance`**, coarse commits, no merge-to-main (settled, not deep-copy model); harness posture = **try to run** (request the `~/.cursor/permissions.json` allowlist grant at calibration).
- Open: lifecycle execution not started (Alex chose prompt-clarification only for now). On re-trigger → WORKDIR experiment log → Phase I inventory → `PLAN-v0…`. Consider seeding an `ai-tooling` **concept** domain (harness/SDK/probe-design knowledge) if reusable concepts accrue.
- **Collision + rename (2026-09-15):** two independent maintenance cycles (this CircuitPython one + the HA persona's *own* cycle) accidentally shared `ai-notes/2026-09_full_memory_lifecycle` and cross-wrote. Resolution (Alex): this CPy WORKDIR renamed to **`2026-09_CPy-full_memory_lifecycle`**; the HA cycle owns `HA/ai-notes/2026-09_HA-full_memory_lifecycle` — strictly hands-off. Kickoff prompt updated (full path + concurrency/isolation note); all memory refs repointed. Foreign strays from the HA cycle remained in the CPy folder pending human cleanup (not deleted — 06 gate; the parallel agent was still writing).
