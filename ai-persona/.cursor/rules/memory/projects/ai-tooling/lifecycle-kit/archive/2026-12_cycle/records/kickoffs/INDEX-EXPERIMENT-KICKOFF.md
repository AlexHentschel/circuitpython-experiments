I am Alex. Run the directive-index experiment on the 2026-12 cycle's candidate persona. This paste grants the experiment below and
nothing more: you do **not** switch the persona over.

- Why (Alex, 2026-12-09, after the fold-in raised two size limits): "I am anticipating that we will eventually handle this differently
  from just raising the limit. [...] attemptoing as experimental might still teach us more while the data is small and managable than
  kicking the can down the road. It's your memory and up to your maintanance - decide autonomously. i am happy to grant the resources for
  proper maintanance". Decision taken by the fold-in chat: run it now, on staged copies, before the switchover, so one switchover carries
  the result. The candidate becomes the experiment's version only if the probes show no regression; otherwise it stays `v13`.
- Why this design does not pre-empt patterns in the data: the index is *generated* from the existing cards (no new taxonomy, no moved
  content), so it can be regenerated, changed or dropped at no cost; only the session-start read order changes.
- `WD` = `/Users/alex/Development/VsCode/CircuitPython/ai-persona/ai-notes/2026-12-09_memory-maintenance-cycle/`. Candidate: `WD/personas/v13/`.
  Read first: `WD/RESUME.md`, `WD/foldin/RESUME.md`, `WD/plan_v1.2.md` (§ Measurement, § Checkpoints), `WD/SWITCHOVER-REVIEW.md § Probe summary`.
  Boot: live `ai-persona/.cursor/rules/00-memory-system.mdc`, `01-interaction-style.mdc`, `04-multi-project.mdc`; then `v13`'s `00` and `04`.
- Inspiration (read-only, reference it, do not copy): the high-assurance persona reads a generated one-line index instead of its 260 KB
  style catalog — `/Users/alex/Git/onflow/high-assurance-engineering/.cursor/rules/memory/style/_INDEX.md` (format
  `- name — evaluate cue — L<line>`), generator `scripts/gen-style-index.py`, read order `.cursor/rules/01-memory-system.mdc § Active
  retrieval at session start` item 5. Record where this persona differs and why (WS card *Before writing a method or rule the
  high-assurance persona already holds, reference it…*).
- Autonomous:
  1. `bash WD/scripts/newversion.sh v13 v14`; never edit `v0`–`v13`. Log in `WD/index-experiment/` (`LOG.md`, `RESUME.md`, kept current).
  2. Generator `memory/projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py` (standard library): reads the card tables of
     `universal/WORKING_STYLE.md` and `CODING_PRINCIPLES.md`, writes `universal/DIRECTIVES_INDEX.md` — per catalog and section, one line
     per card: title, its Evaluate cue (shortened), scope · count · status, `FILE:line`. A `--check` mode fails when the index is stale.
  3. Read order on `v14` (`04 § M5`, the `00` summary of it, `00 § Maintenance` item 7 budgets, `check_budgets.py`): read the index whole
     at session start, open the matching cards by line; decide by probe whether `CODING_PRINCIPLES.md` is still read whole for code work.
     Mark the change `provisional` with a watch-for (`00 § Content vs structure`). Update the staged SessionStart / Stop hooks and the
     `/wake` skill copies in `WD/outside-repo/` to match (diffs beside them).
  4. Probes: paired `v13` → `v14`, harness `lifecycle-kit/harness/cycle-2026-12/`. Add 6–8 probes that need a directive found from a task
     description, not from its name (the index's risk is a directive whose cue does not match the task). Main arm `haiku` / low, one
     `sonnet` / low calibration pair; cap 40 runs. Score answer correctness first, tokens second.
  5. Accept `v14` as candidate if no probe regresses and session-start reads shrink; else keep `v13` and record the negative result.
     Either way: a finding in `concepts/ai-tooling.md` (+ `_INDEX` line) on the chosen copy, ledger rows in `WD/ledger/MIGRATION.md`,
     candidate name in `SWITCHOVER-REVIEW.md`, `SWITCHOVER-KICKOFF.md`, `RESUME.md`. Verify as the fold-in did: `coverage.py`,
     `checker.py --delta v0` (`new_dangling` 0), `sections.py`, `check_budgets.py`, `v0check.sh`, `06` + grant ledger byte-identical.
- Escalate (stop, log, report): a correctness regression you cannot explain; the index over 20 KB; any change beyond read order and
  budgets to an always-on rule's wording.
- Boundary: write only under `WD/`; no edit to the live `ai-persona/`; no git writes; no hook or skill install; no switchover.
- Report to me self-contained (WS card *A message to the human stands on its own…*): what was tried, probe results in plain terms, the
  decision and why. Then stop.
