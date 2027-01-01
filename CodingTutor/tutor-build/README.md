# tutor-build: working folder for designing and building the Tutor

**Audience: AI agents only** (Alex, 2026-12-21: plans, notes and logs here are for LLM consumption unless Alex says otherwise).
**Read when**: any task that plans, designs, builds, tests or deploys the Tutor persona. Read this file whole, then `STATE.md`.

## 0. What this folder is

- Purpose: the build workspace for **the Tutor**, an AI coding-tutor persona that will run inside the students' **VS Code + Claude
  Code extension** environment and teach CircuitPython on the Exp16 hardware stack (BPI-Bit-S2 board, ElecFreaks Nezha2 breakout,
  PlanetX motors and sensors). First use: field test with a small group of more advanced students, alongside the first mature beta
  of Exp16.
- Division of labour with the rest of `CodingTutor/`:

| Location | Holds | Versioned? |
|---|---|---|
| `../notes-learnings-insights_for_building_tutor/` | research knowledge base: project picture, pre-design considerations, research corpus, open questions | yes (public) |
| `../digests/`, `../REFERENCES.md` | source digests; every external source with license status | yes (public) |
| **`tutor-build/`** (this folder) | build plan, decisions, experiment logs, environment versions, later the staged Tutor artifact | yes (public), except `private/` |
| `tutor-build/private/` | anything about real students (transcripts, names, their code, observations) | **no** (gitignored) |
| local AI working notes (gitignored repo-wide) | interim working state, including multi-session runs such as the research distillation; never a source of truth, never referenced by path from versioned files | no |
| persona memory `ai-persona/.cursor/rules/memory/projects/coding-tutor/` | high-level progress of the *assisting* persona only | separate |

## 1. Hard rules

1. **Three personas, kept apart.** The assisting persona (the AI helping Alex build the Tutor, `ai-persona/`), **the Tutor** (the
   artifact), **Alice** (the student; a design persona; field-test students are real minors). The Tutor must
   not be active in this development workspace, and must never read the assisting persona's memory.
2. **Auto-load hazard when staging the Tutor.** Claude Code loads `CLAUDE.md` files and `.claude/` settings, skills and agents from
   the working directory and its parents, and `CLAUDE.md` of a subdirectory when it reads files there; Cursor loads `.cursor/rules/`
   of every workspace root. A Tutor file under one of those names inside this workspace would switch the Tutor on for the
   developing agent. Stage Tutor files under neutral names (e.g. `artifact/CLAUDE.tutor.md`) until the deployment design fixes the
   install path. Status: `unverified` in detail (subdirectory loading, extension vs CLI behaviour); check the current Claude Code
   docs when designing deployment and record the result here.
3. **No execution without an explicit go-ahead.** Alex (2026-12-21): planning the Tutor and setting it up are each started only on
   Alex's explicit go-ahead; silence, "continue", or approval of an adjacent step is not one. Record every go-ahead in `STATE.md`
   (date, exact scope). Without one: research, reading, and maintaining these notes only.
4. **Public repository.** `CodingTutor/` sits inside the public repo `github.com/AlexHentschel/circuitpython-experiments`.
   Everything committed is public. Real-student data goes only to `private/`. Third-party material: follow `../README.md`
   (licensing policy) and cite in `../REFERENCES.md`. Commit only when Alex asks.
5. **Citation and third-party discipline** (Alex, 2026-12-21; applies to every file in `CodingTutor/`, internal notes included, and
   to the Tutor's own digests):
   - Third-party files (papers, transcripts, books, media) are never committed unless a permissive license is recorded in
     `../REFERENCES.md`; they stay in gitignored `../materials/papers/` or `private/`. Check before every commit-bound write.
   - Cite with "Author[s]-year" keys: one author `[Kapur-2008]`, two authors `[Weintrop-Wilensky-2019]`, three or more
     `[Kosmyna-etal-2025]`; an organization as author `[Anthropic-2025]`; same key twice → `2024a`, `2024b`. Every key resolves to a
     full record in `../REFERENCES.md`; add the record before using the key. Link-only and internal references keep
     descriptive keys (see `../REFERENCES.md` header). History logs keep the keys they were written with (migration 2026-12-22).
   - Quotes: sentences or short paragraphs only, in quotation marks, with key and page or section; never out of context. Paraphrase
     and condensation are fine and still carry the key.
   - A digest or condensed document opens with its sources: "This document describes <ideas / guidelines / empirical results ...>
     based on <keys>. Full references: `CodingTutor/REFERENCES.md`."
   - Credit the origin of every insight, method and tool the Tutor uses, including ideas taken from Alex's own personas (cite by
     path).
6. **Destructive operations** follow the persona's hard gate (`ai-persona/.cursor/rules/06-destructive-operations.mdc`): no delete
   or non-trivial reversal without an explicit grant for those exact files.

## 2. Two audiences, two registers

- **To Alex (chat, or a document Alex asks for)**: self-contained and high-level; a reader who never saw these notes understands
  every term. No internal IDs, file names or persona vocabulary unless Alex will act on them. Say what each option changes for Alex.
- **Human time is expensive, AI time is cheap.** Do every check that needs no human input without asking; ask Alex only where his
  answer changes the plan or the Tutor; batch confirmations into one default list Alex can approve in one word.
- **Diminishing returns.** Track it per line of work. When the next step is unlikely to change the Tutor, the plan or a decision,
  stop that line, tell Alex in one sentence with the evidence, and move on; Alex can overrule. Distinguish "costs Alex time" from
  "costs only AI time" when reporting it.
- **Files in this folder**: dense, structured, for a cold AI; no need to be pleasant to read for a human.

## 3. Note-keeping duties (every agent, every session)

Goal: a cold AI with no chat history onboards from these files and continues where the last session stopped, reading only as much
as its task needs.

- **Layered discoverability.** Entry: this README → `STATE.md` → the file `STATE.md` or § 4 points to. Every file opens with one to
  three lines: what it holds, read when. Add a line to § 5 for each new file. Name files by subject, not by date or session.
- **Current state vs history.** `STATE.md` holds only the current state (phase, go-aheads, decisions, open questions, next step);
  replace stale lines, do not narrate. History goes to `LOG.md` (newest first) and git.
- **Reproducibility.** `STACK-CHANGELOG.md` lists the stack configurations (S1, S2, ...) the Tutor is tested and deployed on: a new entry whenever
  the operating system, editor, Python, pinned package or CircuitPython version changes; every probe, deployment and experiment record names its
  stack there (`Stack: S<n>`). `ENVIRONMENT.md` records how the versions on the development machine were read; re-check and update it at the start of any session
  that runs an experiment. Every experiment entry in `LOG.md` records: date (`date '+%Y-%m-%d'`), model ID and effort, host (CLI /
  Cursor / VS Code) and extension versions, Tutor artifact version (git commit or file hash), inputs (prompt or simulated-student
  script, verbatim or by path), pass/fail criteria written **before** the run, outputs (by path), result, status, next action.
  Raw transcripts with real students → `private/`, referenced by path only.
- **Evidence status** on every claim: `unverified` / `evidence-supported` / `disputed` / `invalidated`. Pedagogy and learning-science
  claims need a cited source from `../REFERENCES.md`. Alex is the authority on intent, success criteria and the students' profile
  (treat Alex's statements as design ground truth); Alex is not the authority on pedagogy research.
- **Decisions** carry their reason, date, who decided, and what would reopen them.
- **Structure grows with content.** Create subfolders or split files only when retrieval gets harder; do not pre-build structure.
- **Wrap-up.** Before a session ends, durable findings are in this folder (not only in chat or local working notes), `STATE.md` names
  the next step, and the assisting persona's high-level memory names this folder as the entry point.

## 4. Read order by task

| Task | Read |
|---|---|
| any | this README, `STATE.md` |
| plan / design | `DESIGN-INPUTS.md`, `../notes-learnings-insights_for_building_tutor/01_project-picture.md` (goals, Alice, tutoring contract; hardware and host parts are stale, see `STATE.md`), `.../04_pre-design-considerations-and-research-agenda.md`, `.../03_open-questions-todos.md` |
| pedagogy grounding | `../digests/scheiter-they-talk-tech_digest.md`, `.../05_research-corpus_iteration-1.md` (papers local in `../materials/papers/`, gitignored), `../MISSING-RESOURCES.md` |
| lesson / task content | `../digests/exemplar-tutorials_pedagogy-and-stack_digest.md`; the exemplars themselves [Exemplar-Feeder], [Exemplar-Lighthouse] (read-only, outside this repository; locations in `../REFERENCES.md` § Internal / prior-work sources) |
| student-facing API (what the Tutor teaches) | Exp16 repo `../../2026-09_Exp16_BPI-Bit-S2_CircuitPy_PlanetX/`: `README.md` (hardware, ports, setup), `lib/display/README.md`, `lib/planetx/`, `lib/buttons.py`, `Notes/student-api-portability.md`; motor library state: persona memory `projects/circuitpython-exp16-planetx/CONTEXT.md § Resumption point` |
| run an experiment | `ENVIRONMENT.md`, last entries of `LOG.md` |
| deployment / Claude Code mechanics | current Claude Code docs (memory files, skills, subagents, settings, hooks); persona concept file `ai-persona/.cursor/rules/memory/concepts/ai-tooling.md` |

## 5. Files in this folder

| File | Holds |
|---|---|
| `README.md` | these instructions |
| `STATE.md` | phase, go-aheads, decisions, open questions, next step |
| `PLAN.md` | adaptive plan to the beta and the field test (v1): targets, constraints, known unknowns, assumptions, phases A to E, test strategy and fix-loop caps, the auditor's decisions |
| `PLAN-next.md` | execution plan for the candidate work A1 to A5: order, parallelism, budget rule, caps, defaults, pre-flight, per-workstream criteria |
| `architecture.md` | proposed structure: Tutor core as a Claude Code plugin, the student workspace and record folders, upgrade path, mapping of the draft, gap list |
| `setup-proposal.md` | proposed install, first contact (`/new-student`), daily start (`/wake`), upgrade |
| `deployment-options.md` | Claude Code mechanisms for loading the Tutor (memory files, skills, hooks, plugins, settings, VS Code, headless tests), documented and tested |
| `DESIGN-INPUTS.md` | Alex's requirements and design direction, DI-1 to DI-28, with an index at the top (public checkout, citations, learner model, layered persona, auditor and auditor model, disposition, adaptive learning, student identification and wake command, startup vs on-demand reading, help and outside help, autonomy and well-being, data ownership and access, trust, record folders); new input from Alex goes there as the next DI-n |
| `STACK-CHANGELOG.md` | numbered stack configurations (operating system, editor, Python, packages, CircuitPython) and which artifacts use which; add an entry when the set changes |
| `ENVIRONMENT.md` | how the versions on the development machine were read (student machines once known) |
| `LOG.md` | session and experiment log, newest first |
| `experiments/` | one record per test run: criteria written before the runs, method, models, results, triage, fixes, improvement areas (file names start with the run's date) |
| `learning-path-draft.md` | the Tutor's learning path for the Exp16 stack: onboarding corpus, adaptive order, the switch to async, the Lighthouse Keeper challenge in CircuitPython, board rules |
| `handoff-learning-path.md` | status of the learning-path workstream for a cold AI: what holds, open gaps with severity and fixability, recommended order toward a beta |
| `handoff-behaviour-and-records.md` | status of the behaviour-test and records workstream (runs 3 to 5: core scenarios, multi-session records, robot and distress replies, schema, record audit) for a cold AI: what holds, open gaps with severity and fixability, recommended order toward a beta |
| `pre-move-review.md` | the two passes before the plugin moves into this repository (non-public information; citations and credit): findings, fixes made, items for the auditor |
| `setup-package-notes.md` | what the student's setup package should contain (editor set-up, board tools, two layers of directions; DI-27); notes, not built |
| `audit-design.md` | the end-of-session record audit: what it checks and may change, two stages, triggers, state and failure handling, measured accuracy, open points |
| `learner-model-schema-proposal.md` | proposal for the learner model's knowledge part from the A5 research: added elements, a recall-estimate rule, what the student sees and contests, open choices |
| `persona-draft/` | early, source-informed draft of part of the Tutor persona: startup policies, on-demand cards, index, removable consolidation notes (`persona-draft/README.md`); staged under neutral names, not active here |
