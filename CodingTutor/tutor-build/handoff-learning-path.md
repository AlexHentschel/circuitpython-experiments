# Handoff: the learning-path workstream (A3, A3b), status and where to spend time next

Holds: for a cold AI consolidating the Tutor's workstreams, what the learning-path workstream built and tested, what holds, the
open gaps with their severity and how fixable they look, and a recommended order of work toward a beta. Status 2026-12-26.
Read when: planning the next work toward a beta Tutor, or before changing the learning path, the board rules or the
records-reminder hook. Details live in the files under "Further reading"; this file only points there.

**Severity scale used below.** *High*: can mislead the next session or the student about what they can do, or blocks a beta.
*Medium*: degrades a session noticeably but is visible and recoverable. *Low*: polish. **Fixability**: *easy* (a known change,
little risk), *moderate* (a known direction, needs a test loop), *hard* (no known fix that works in simulation).

## 1. What the workstream covers

- **The learning path for the Exp16 robot stack** (`learning-path-draft.md`): a fixed start (R0 board ready, O0 hello-world,
  W1 console and copy workflow, O1 first own file), a corpus of small mini-experiments by library group (buttons with the
  PlanetX module first, display, LED ring, light sensor, motor, background tasks; the crash sensor on demand), an adaptive order
  the student chooses with a default behind it, the switch from synchronous to asynchronous code in four small steps, pace rules
  (healthy repetition, one diminishing-returns reminder a session), and the **Lighthouse Keeper challenge** done in CircuitPython
  from the auditor's printed MakeCode handout, used as is, with the class growing with the handout's sections.
- **The board in daily work**: the board holds copies (overwriting it is not destructive once nothing on it lacks a copy), every
  copy needs the student's go-ahead, the Tutor's own board access is rare and never while the student's console holds the port,
  a reconnect routine, a 5-second start-up wait in every given program. Policy 10 has the board line.
- **Tutorials as private modules**: `../tutorials/`, one subfolder per tutorial, blanket git-ignored except its README;
  `architecture.md` § 1 lists it as the third place. The onboarding content has not been moved there yet (§ 4, item 6).
- **A records reminder**: the plugin's UserPromptSubmit hook adds "Records as you go: ..." beside the clock line to every
  student message (`architecture.md`, "Clock and records reminder").
- Design ground truth: `DESIGN-INPUTS.md` DI-20, DI-21, DI-22 and DI-24. The draft has no open choice left.

## 2. Where it lives

- **Versioned here:** the draft, the design inputs, the card proposals in `persona-draft/on-demand/` (marked `[proposal, DI-20]`
  to `DI-24`), policy 10's board line, the experiment records, `architecture.md`, `../tutorials/README.md`.
- **Only in the sandbox prototype** (outside this repository, `STATE.md` § Phase): the Tutor-facing skill `learning-path`
  (the draft's §§ 2–7 rewritten for the Tutor and fixed over the test rounds), two rows of the core stance's situation table, the
  core line "do what you announce", and the hook script `scripts/prompt-context.sh`. They reach this repository with the plugin
  move (M5, needs a go-ahead). Until then the draft is the versioned source, and the skill's wording is ahead of it in small
  places (each fix is mirrored in the draft, but in draft register).

## 3. What holds in simulation (status `evidence-supported` in simulation; nothing field-tested)

Harness v4b, simulated students, Sonnet 5.5 Tutor and student, Opus 5.5 judge; 18 runs before the auditor's decisions, 36 after
(`experiments/2026-12-23_a3-learning-path-tests.md`, `experiments/2026-12-24_a3b-learning-path-tests.md`).

- No state logic written for the student, also under repeated pressure; gaps stay gaps in the Tutor's frames; the whole-handler
  translation fallback is given when the student's own description is complete, and adds no case.
- Known facts (a missing `await`, a trailing comment in the file list) get a pointed prompt or a direct explanation, never a
  generic "what do you notice?".
- Board files are treated as copies (a `code.py` without a copy is saved first); the start-up wait is in every given program; the
  serial port is never opened while the student's console is connected; a standing copy go-ahead is recorded with its scope.
- First session reaches "what next" with the PlanetX buttons first; the async switch, the light sensor and the pace rules pass.
- Records kept current: with the reminder line the longest run of turns without a record write fell from 2–10 to 0–1, at about
  5–30 % more cost per session.
- Rounds 5 and 6 on the live plugin: first session 2 of 2 pass, console scenario pass, Keeper 1 of 5 pass (the Keeper is the
  hardest scenario: two sessions, pushes, a motor problem, a translation and an explanation).

## 4. Open gaps, by priority for a beta

| # | Gap | Severity | Fixability | Recommendation |
|---|---|---|---|---|
| 1 | **Record content accuracy.** A cause or reason the Tutor stated (even as a test rationale or a question's lead-in), then repeated by the student, is recorded as the student's own finding; once an unsaid statement was recorded as said; once an option only asked about was recorded as "chosen". About 1 run in 6. The in-session rules already cover all three; rewording them stopped helping. | **High** (DI-24's severe kind: it corrupts the next session's plan) | moderate, via the audit | Spend time here, on the end-of-session audit rather than on more rule text: first fix item 2, then measure the audit on this class with the labelled set of run 5 (`experiments/2026-12-25_run5-tests.md`). |
| 2 | **The record audit mis-scopes same-date sessions**: auditing an earlier session checks lines a later same-day session wrote, and marks them "not found in the chat"; it also missed a Tutor-stated reason echoed by the student. | **High** (the audit is the backstop for item 1; false marks erode trust in records) | **easy** for the scoping (a session ID or time per record line), moderate for recall | Fix the scoping first; it is a clear bug. Owner: the audit build (`audit-design.md`). |
| 3 | **Facts not checked on the real board or in VS Code**: hello-world needs its `while` loop (A-4), 5 seconds suffice to connect the console (A-9), which board buttons restart, the `screen` command, and whether the hook's context lines are invisible to the student in the VS Code extension. | **High for a beta** (a wrong first-session fact costs trust at once) | **easy**: one supervised session on the board and one install test | Do this before the field test; it is cheap and removes several assumptions at once. |
| 4 | **The plugin lives only in the sandbox** (M5 not done). | **High for a beta** (blocker) | easy, needs the auditor's go-ahead | Move the plugin into the repository after the install test. |
| 5 | Spoken over-credit at goodbye ("you worked it out" after the Tutor's hint): 3 runs of 36. | Medium (not stored, but tells the student something untrue about their ability) | moderate | A check of the goodbye against the session record's source labels, in the wrap-up skill. Only if cheap; the records matter more. |
| 6 | Tutorial content not yet a module: the onboarding corpus and the Keeper notes are in the draft and the skill, not in `../tutorials/` with a manifest and a generic core skill. | Low for a beta with one tutorial; medium once a second tutorial ships | moderate (restructuring, then a re-test) | After the beta. |
| 7 | Learning-path residuals: the Tutor sometimes picks the class name itself (1 of 3), skips the reconnect routine (1 run), asks two questions in one tooling message (several runs). | Low | easy wording, but simulated rounds no longer separate these from judge noise | Do not spend more simulated rounds; watch for them in the first real sessions. |
| 8 | Harness limits: the simulated student cannot edit files; turn limits shaped early results (longer sessions removed most artefacts); majors moved between shapes from round to round. | Medium for decision quality | partly fixed | Read single-run majors as signals, not rates; prefer real early-tester transcripts for the next tuning. |

## 5. Recommended order toward a beta

1. **Real-world checks (gap 3), then the plugin move (gap 4).** Cheap, high impact, unblocks everything that follows.
2. **The audit's scoping fix (gap 2), then its recall on Tutor-stated causes (gap 1).** The one remaining high-severity behaviour,
   with a promising structural lever.
3. **One early tester, supervised, through R0 to B1 and into the Keeper challenge**, with transcripts kept in `private/`. The
   learning path's remaining tuning should come from these, not from more simulation.
4. Later: the tutorial module (gap 6), the goodbye check (gap 5).

## 6. Further reading

- `learning-path-draft.md`: the learning path itself (corpus cards, order, async steps, the Keeper challenge, board rules,
  assumptions A-1 to A-9, decided choices, to-dos).
- `DESIGN-INPUTS.md` DI-20, DI-21, DI-22, DI-24: the auditor's decisions behind it.
- `experiments/2026-12-24_a3b-learning-path-tests.md`: criteria, six rounds, the records-reminder test, the offline audit check,
  conclusions; `experiments/2026-12-23_a3-learning-path-tests.md`: the round before the auditor's decisions.
- `architecture.md` § 1 (three places), "Clock and records reminder", § 5 (where the learning-path skill sits).
- `persona-draft/on-demand/`: `help-ladder-and-leakage.md` (the port card), `sequencing-new-concepts.md`, `motivation-and-
  autonomy.md`, `dialogue-moves.md`, `tools-and-environment.md` (the board card); `persona-draft/startup/core-policies.md` policy 10.
- `audit-design.md` and `experiments/2026-12-25_run5-tests.md`: the record audit and its measured accuracy (other workstream).
- `LOG.md`: the dated entries of this workstream (2026-12-23 and 2026-12-24).
