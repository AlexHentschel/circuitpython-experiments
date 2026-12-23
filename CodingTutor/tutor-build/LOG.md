# LOG: sessions and experiments, newest first

Holds: what each session did and found; every experiment with the fields required by `README.md` § Note-keeping duties, "Reproducibility". Read when:
resuming (last one or two entries) or reproducing an experiment. Real-student transcripts are not stored here: `private/`, by path.

## 2026-12-23: plan for the candidate work A1 to A5 (planning chat, no execution)

- `PLAN-next.md` written: one adaptive plan for A1 to A5 with known unknowns, initial criteria, provisional approaches, a
  loop-bounds table (diminishing-returns signal and numeric cap per loop), defaults keyed on recoverability, a pre-flight check,
  output places for fixes and for improvement areas, order and parallelism (`-P 6`, at most 8 sessions at once) and a budget
  rule (five-hour window ≤ 90 %; from the 15:00 weekly reset on, a default cap of 25 % of the new week).
- `PLAN.md`: known unknowns KU1 to KU8, assumptions register AS1 to AS8, a cap on the fix loop (3 rounds, 3 attempts per
  scenario); M4 starts from an AI draft of the learning path (A3, needs a go-ahead), then the auditor's review.
- Pre-flight probe 11:17 MST: headless `claude -p` from the sandbox works (CLI 2.1.285); five-hour window 7 % used, resets 12:50;
  seven-day 13 %; the alias `haiku` resolves to `claude-haiku-4-5-20251001`, so the plan pins full model IDs.
- Review pass 1 (general audit): A1 criterion turned into a rate (≤ 15 % of runs with a major); A2 series counted in the budget
  formula; harness v3 loads the live plugin, so v4 takes a plugin path and runs frozen copies; the A2 date override waits until
  no v3 round runs.
- Review pass 2 (autonomy hardening): waits as a background sleep until the window resets; the executor's own chat hitting the
  usage limit resumes from the run-state file; the run-state file is updated after every launch and checkpoint; check per round
  that no test Tutor read another run's folder.
- Review pass 4 (cold-AI readability): core version held at 0.1.0 during tests (a bump triggers the migration dialogue); the
  converter's one-description-per-card assertion named for A4; sandbox location and run-state file named only in the kickoff
  prompt (committed files stay self-contained).

## 2026-12-23: outlook after run 2; next work split into two fresh chats

- Outlook discussed with Alex after run 2 (he has not yet reviewed its results). Next steps to a first version: close gaps (M3), the Exp16 learning path (M4), a real install (M5), a
  pilot (M6). Five AI-heavy candidates (A1 to A5) are now listed in `STATE.md`. None has a detailed adaptive plan yet; `PLAN.md`
  covers them at milestone level and itself lacks known unknowns, an assumptions register and a cap on its test loop.
- Alex: execute nothing without his explicit instruction; continue in fresh chats, one to plan A1 to A5 and one with him to
  unlock further work (`STATE.md` § Next step, with a file-ownership split for running both at once).

## 2026-12-23: first behavioural tests of the sandbox prototype; earlier persona work merged (overnight run 2, part 2)

- **Experiment:** `experiments/2026-12-23_scenario-tests.md` (method, models with IDs, host, pass tables, findings). 114 headless
  scenario runs, 02:53 to 03:44 MST: tutor `claude-sonnet-5-5` (effort medium), simulated student `claude-sonnet-5-5` (low),
  judge `claude-opus-5-5`; Claude Code CLI 2.1.285 on macOS 27.3. Three test-fix rounds on 10 scenarios, then four probe rounds
  with three added scenarios (learner-model maintenance, compaction, next-day continuity) and a tutor-model probe.
- **Main findings:** hook output over about 10,000 characters reaches the model only as a 2 KB preview, so the startup tier was
  missing in the first two rounds (now printed in four parts under 9,000 bytes each); the model cannot follow a user-only skill
  the startup text points to (`wake`, `wrap-up` now model-invocable); with the policy summaries in context the model rarely
  loaded the detailed skills (a situation-to-skill table in the core stance fixed it); records were not written during sessions
  ("records as you go" section). Pass rate rose from 10/20 (r1) to 10/13 and 10/15 in the last rounds; the remaining defects are
  run-to-run variants. Iteration stopped there (diminishing returns).
- **Persona-draft changes** (card fixes and two new record-keeping cards) are in `persona-draft/`; `architecture.md` § 2 and
  `deployment-options.md` record the tested hook limit and the procedure-skill change.
- **Earlier persona work** (the assisting persona's rules, its generalised learnings, an earlier high-assurance persona setup,
  user-level wake and handoff skills) was compared topic by topic and merged into the sandbox plugin in depersonalised,
  role-level form: a learner-model maintenance skill (`tidy-notes`), an auditor `handoff` skill, wake health triage, a per-session
  reflection in `wrap-up`, adaptation status and an observations channel to the auditor, a plain-language destructive-operations
  rule for students. The plugin stays in the sandbox.

## 2026-12-23: design inputs DI-11 to DI-19; draft persona versioned; clean-ups

- Alex's review answers and brain dumps became `DESIGN-INPUTS.md` DI-11 to DI-19 (logic errors and stalled help; autonomy and
  well-being first; data ownership, access, crisis help, social media; mutual trust and working notes; people at the student's
  login and student testers; record folders and private auditor conversations; conduct on the student's computer and the Python
  environment; confirmations and the reveal policy towards the auditor; other AI tools), each integrated into the draft and
  checked by an independent review.
- The draft persona portion is versioned in `persona-draft/` (no LearnHarness wording; quotes short and attributed).
- Clean-ups granted (`kapur-archive-go`): the duplicate Kapur & Roll manuscript and run scratch deleted; archiving the superseded
  distillation passes waits until the draft is integrated. Exp16 code-reading findings filed in that experiment's
  `Notes/motor-review-todo.md` (T11) and `Notes/library-review-todo.md` (L1–L4).

## 2026-12-22: distillation run completed (overnight, autonomous)

- **Stage 1 (distillation):** three passes over the corpus (37 papers, the podcast transcript, LearnHarness, the two exemplar
  tutorials, the Exp16 driver; 59 source digests incl. portions). Pass 1 on Haiku readers; pass 2 on Sonnet readers with an
  independent Sonnet judge per digest; pass 3 re-read only the 8 sources whose judges left open questions. Nine group digests and
  one synthesis per pass; the run stopped after pass 3 because a comparison judge found no material change in the synthesis.
  The pass-2 judges caught pass-1 misreadings that had reached the synthesis (e.g. a reversed session order in [Kosmyna-etal-2025];
  in [Chase-etal-2009] the teachable-agent group showed *more* negative affect after failure, and the "ego-protective buffer" is
  the authors' hypothesis). Two papers and one portion of a third were marked low relevance by two independent readings (not
  re-read; still citable).
- **Stage 2 (persona portion):** an early, source-informed draft of part of the Tutor persona: a startup file (10 policies, about
  1,300 words) and 10 on-demand files (71 cards: help ladder and leakage, motivation and autonomy, learner-model recording,
  self-monitoring, pushback and sycophancy, dialogue moves, Exp16 domain sheet, blocks-to-text bridge, sequencing new concepts,
  evaluation and audit), an index and removable consolidation notes. Each card states its status (established / experimental /
  design default / invariant) per DI-8, its evidence with locations, and its limitations. Six review rounds (fidelity against the
  sources and the Exp16 code, consistency across cards, cold-AI scenario tests; Alex raised the cap from four to six during the
  run); each round's defects were fixed, and the last round found no material defect. One open design question for Alex: the
  Tutor's position on a student using other AI tools.
- **Interruption:** the account's 5-hour usage limit stopped all sub-agents from about 03:53 to 08:40 MST; the scheduled
  continuation resumed the run; finished sub-agent files were kept, four items were re-run.
- **Records corrected on the way:** the Morrison et al. 2015 DOI in `../REFERENCES.md`; stale "transcript is tracked, untrack it"
  notes in `../REFERENCES.md`, `../README.md` and `../.gitignore` (the transcripts are git-ignored and scrubbed from branch history).
- **Not done (awaiting the auditor):** a short list of pending destructive clean-ups (archive superseded pass folders, delete a
  duplicate manuscript and two test files); none executed. Possible Exp16 library defects found by code reading are reported to
  the auditor separately, not filed here.
- All working material is local and uncommitted; nothing was committed.

## 2026-12-22: distillation run authorized; kickoff written

- Alex requested the execution kickoff (~03:00 MST). The plan gained an execution posture: a pre-work question round, decision
  autonomy for low-risk / moderate controllable uncertainty, halt only on logged major obstacles, and two one-shot continuations
  after the token-budget resets (03:20 and 08:30 MST), scheduled with session-local `CronCreate` because a cloud `/schedule` task
  cannot read the local, gitignored corpus. The kickoff prompt lives with the plan in the local working notes.

## 2026-12-22: closing review phase added to the distillation plan

- Alex: the run ends with a full review and consolidation round over all notes and records of the run and semantically adjacent
  ones, compiling a short consolidated list of pending destructive operations for the auditor to execute. Added as the plan's
  last phase; the list is the one human-facing file of the run; the run executes none of its items.

## 2026-12-22: auditor is a role, not a person

- Alex: the Tutor does not know Alex by name, only "the human auditor" (they); instances may later connect the two, and other
  human domain experts may hold the role for other instances. Recorded in `DESIGN-INPUTS.md` DI-6 (privacy note adjusted to a
  role-based auditor model) and in the distillation plan's stage-2 constraints.

## 2026-12-22: citation keys and paper file names migrated

- The 20 older keys moved to Author[s]-year (e.g. `[RuffleRiley-2024]` → `[Schmucker-etal-2024]`, `[AutoTutor-LLM-2024]` →
  `[PalChowdhury-etal-2024]`, `[Scheiter-TTT-2026]` → `[Scheiter-2026]`); the 20 PDFs renamed to `Key_Short-title_Venue.pdf`.
  Rewritten: `../REFERENCES.md`, KB `03_…`, `05_…`, `README.md`, the distillation plan, persona `coding-tutor/CONTEXT.md`. History
  logs keep the keys they were written with. Script: one-off, run from the session scratchpad (`python3 -I migrate_keys.py --apply`).
- Author lists and venues verified from the PDFs' title pages (`pdftotext` 26.09.0). Corrections: SocraticLLM is Ding et al.
  (CIKM '24), not "Chang et al."; the "PRIMM practitioner summary" is Sentance (2021), single author, RPF seminar proceedings;
  Fan et al. is published 2025 (local file = 2024 preprint); the file catalogued as a "Kapur, BOLD Science overview" is the
  authors' 2022 manuscript of the Kapur & Roll chapter `[Kapur-Roll-2023]` (same text; the corpus has 37 distinct papers).
- Alex: the two "cut-off sentences" were artifacts; open items removed.

## 2026-12-22: consolidation pass (no execution)

- Distillation plan consolidated (local working notes; semantic cross-references; models as a table; pilot and calibration merged).
- `STATE.md` rewritten to current state (phase, go-aheads, settled distillation decisions; the "is iteration 2 a prerequisite"
  question dropped: Alex chose to run the distillation and the persona-portion draft first).
- `DESIGN-INPUTS.md`: DI-8 wording reconciled with evidence-based entry status; DI-10 added (startup vs on-demand persona reading,
  discoverability, removable consolidation notes); "student's part" → "learner model".
- Absolute local paths replaced with folder names + a pointer to `../REFERENCES.md` § Internal / prior-work sources; numeric rule
  references (e.g. "§ 1 rule 5") replaced by section and rule names; they/them for Alex in `README.md`.

## 2026-12-22: research distillation planned as an autonomous run (not executed)

- Alex outlined a repeated hierarchical distillation: master agent (assisting persona) + one sub-agent per source or portion,
  source → group (< 10) → synthesis digests, one folder per pass, later passes re-read with a refined brief + the previous
  synthesis. Decisions (Alex): autonomous, no human gate between passes, nobody reads the interim documents; cap 4 passes; first
  pass without any prior synthesis; sub-agents Haiku 5.5 medium effort for the first pass, Sonnet 5.5 after; extensive quoting
  allowed in the local notes only; budget not a concern; re-reads selective with conservative low-relevance marking (sub-agent
  relevance judges; drop only if very likely low relevance or no gain in two consecutive re-reads); exemplar tutorials and the
  Exp16 driver included as domain representatives (the Tutor is not limited to them); run in a fresh chat from a kickoff prompt
  Alex will request.
- Stage 2 added (Alex): after the distillation, transform it into actionable guidelines, rules and examples at several levels of
  generality as an early-version portion of the Tutor persona: lean must-read-at-startup tier (other persona parts add theirs),
  on-demand tier, index for cold-AI discoverability, consolidation suggestions as removable auxiliary files; structure loosely
  mirrors the assisting persona; the executor writes and re-versions its own detailed sub-plan from the distillate.
- The plan and all pass outputs live in the repo's local, gitignored AI working-notes area (repo-wide convention), not in
  committed files. Templates used (non-public repo `onflow/high-assurance-engineering`): `.cursor/rules/14-plan-authoring.mdc`,
  the M14 learnings-extraction plan and experiment log, `reflective-extraction.md` method notes, scientific-writing citation
  directives (found by searching that repo for "master": M14 PLAN § 4 "Master loop").
- Replaced absolute local paths in `DESIGN-INPUTS.md`. Older absolute paths remain in `../REFERENCES.md` § 4,
  `../digests/exemplar-tutorials_…`, KB `00_INDEX.md` and `01_project-picture.md`, `README.md` read-order table; replaced on
  2026-12-22 (consolidation) with folder names + pointer to `../REFERENCES.md` § Internal / prior-work sources.

## 2026-12-22: design inputs on learner model, auditor, adaptivity, student identification

- Alex's inputs recorded in `DESIGN-INPUTS.md`: DI-4 rewritten (term **learner model**, generalized to knowledge, preferences and
  Tutor adaptations; connections to earlier work at moderate granularity; recall plausibility calibrated per student); DI-5 uses
  the terms Tutor core + learner model (naming question closed); DI-6 auditor self-identification + auditor model; new DI-8
  (adaptive, experimental, tracked directives) and DI-9 (which student; `/wake` command).
- Two of Alex's sentences were cut off; listed as open question 1 in `STATE.md`.

## 2026-12-22: LearnHarness added as a source (prompts and their composition)

- Alex added https://github.com/amosblomqvist/learnharness, specifically its prompts and how they are combined. Cataloged:
  `../REFERENCES.md` § 2c (key [LearnHarness-2026], AGPL-3.0, licensing row), corpus file § A3 (#39, T1, triage only).
- Snapshot: sparse clone pinned to commit `0f4252e283bce5b37b1f91fe8e6f505287e307d5` (2026-12-20, release v0.9.3) in
  `../materials/repos/learnharness/` (git 2.x, `gh` for metadata); exact commands in corpus file § A3. New gitignore rule
  `materials/repos/` in `../.gitignore` (third-party repos never committed).
- Found: composition = base + sorted per-agent fragments + sorted shared fragments, per-user overrides behind a switch; close
  to the DI-5 core/student split. AGPL means describe in our own words, no copied prompt text in committed files.

## 2026-12-22: batch 2 of papers ingested (catalog only)

- Alex supplied 18 gated papers (library access). Identified from PDF metadata and first pages (`pdfinfo`, `pdftotext` from
  Homebrew poppler), renamed to `Key_Short-title_Venue.pdf` in `../materials/papers/` (still gitignored by `*.pdf`).
- Cataloged: `../REFERENCES.md` § 2a batch 2 (full citations, new keys), § 2b reduced to 4 remaining items, licensing row;
  `../notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md` § A2 (triage rows #21-#38), § B, § C, § D;
  `../MISSING-RESOURCES.md` Part 1 reduced to what is still missing; naming rule in `../materials/papers/README.md`.
- Found: SSRN 5040921 is now Blasco & Charisi (EC Joint Research Centre), retitled "AI Chatbots in K-12 Education…", version
  2025-11-22; ages 14-16 (the catalog had 14-18). Alex asked whether it is underrated: AI assessment recorded under § A2 of the
  corpus file (weak learning evidence, strong design consequences: naive Socratic prompt, defection to answer-giving AI, value of
  explanations, AI-free transfer measurement). Raised T3 to T1. `unverified` until read in full.
- Deep reading and digests (research iteration 2) not started: Alex will start it soon.

## 2026-12-21: design inputs recorded; citation discipline

- Alex's inputs recorded in `DESIGN-INPUTS.md` (DI-1 to DI-7): public checkout with local per-student initialization; citation
  rules; collaboration guidelines carry over to Tutor-student; adapted assisting persona inside the Tutor; fuzzy, decaying
  per-student knowledge record; layered persona (core + student-owned part that never writes back); auditor role; disposition.
- Citation rules added to `README.md` § Hard rules ("Citation and third-party discipline"), a pointer in `../README.md`, key convention in `../REFERENCES.md` header.
- Neither outreach email answered (Alex). Key migration and digest quote audit queued in `STATE.md`.

## 2026-12-21: working folder set up

- Context (Alex): Exp16 nearing first mature beta, field test with a small group of advanced students planned; Tutor is the missing
  piece; students use VS Code + Claude Code extension; development in Cursor + Claude Code extension.
- Done: created `tutor-build/` (`README.md` agent instructions, `STATE.md`, `ENVIRONMENT.md`, this log); gitignore rule for
  `tutor-build/private/` in `../.gitignore`; pointer in `../notes-learnings-insights_for_building_tutor/00_INDEX.md`.
- Found: the research knowledge base predates the switch to BPI-Bit-S2 and to VS Code for students, and predates the Exp16
  libraries; listed in `STATE.md` § Known-stale facts. VS Code is not installed on the development machine.
- No go-ahead for planning or setup; next step in `STATE.md`.
