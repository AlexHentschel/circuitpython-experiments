# Context — coding-tutor

**Family**: `education` · **Status**: active (sandbox prototype built and tested with simulated students 2026-12-23; A1, A2, A4, A5 done (runs 3 to 5); A3/A3b learning path done 2026-12-25, status for a cold AI in `CodingTutor/tutor-build/handoff-learning-path.md`; consolidation of the workstreams started 2026-12-26) · **Repo folder** (workspace-relative to `/Users/alex/Development/VsCode/CircuitPython/`): `CodingTutor/`.

## Scope & goal

Develop an **AI tutor persona** ("the Tutor") that runs in the student's **VS Code with the Claude Code extension** and teaches
advanced students (design persona **Alice**, 12; field test with a small group planned) to program embedded projects in
**CircuitPython** on a **BPI-Bit-S2 (micro:bit form factor) + Elecfreaks Nezha2 breakout + PlanetX motors/sensors** stack
(Exp16 libraries). The tutor optimizes and continuously tracks *how Alice thinks*, not finished programs.

**Three-persona separation (load-bearing):** *me* = the assisting persona (at `ai-persona/`) helping Alex *build* the
tutor; *the Tutor* = the artifact under development, which **must not be active in this workspace**; *Alice* = the
learner. This project is "tutor development"; I keep only high-level dev-progress memory centrally.

**Prime goals the tutor tracks:** (i) bidirectional translation between fuzzy human ideas and concrete algorithmic
representations; (ii) algorithmic thinking / critique (spotting gaps, over-simplification, unnecessary complexity);
(iii) generalization & transfer with understanding.

**Tutoring contract:** tutor may directly resolve CircuitPython errors, stack setup, IDE friction, Python-language
limits (with brief explanations); it must leave the **algorithmic solution** to Alice. Distinguish *understanding the
problem* (help freely) from *solving it once understood* (Alice's work). Two guarded failure modes: Alice
**social-engineering** the solution out incrementally, and **shallow pattern-transfer** (toy problems must not reduce to
a rename of the real task).

## Entry points (further reading — links into the CodingTutor repo, not copied here, C8)

- **Start here**: `CodingTutor/notes-learnings-insights_for_building_tutor/01_project-picture.md` — complete orientation.
- **Stack changelog (maintain from now, Alex 2026-12-31):** `CodingTutor/tutor-build/STACK-CHANGELOG.md`. Add an entry (S3, ...) whenever the OS, editor, Python, pinned package or CircuitPython version of a configuration we test or deploy changes; probes and deployments name their stack there.
- **Beta stack: S3 = CircuitPython 10.3.2 + TinyUF2 0.36.0 on both BPI-Bit-S2 boards** (UIDs `0740D10F1BE9`, `0740D10F0B4B`; DI-36). CircuitPython 11 was evaluated
  and not adopted: `CONCLUSIONS.md` (2026-12-31 entry); CircuitPython facts: `concepts/circuitpython-runtime.md` § CircuitPython 11.0.x.
- Central README + attribution: `CodingTutor/README.md` → `CodingTutor/REFERENCES.md` (consolidated references + per-source license/redistribution status; cite every external source from there).
- KB index: `CodingTutor/notes-learnings-insights_for_building_tutor/00_INDEX.md`.
- Open questions + next steps (Q1–Q6, queued transcript ingestion/research): `.../03_open-questions-todos.md`.
- Initialization prompt: `CodingTutor/Initialization-Prompt.txt`.
- Exemplar tutorials (external, read-only): `/Users/alex/Development/Isana/Crash-Sensor_Mini-Challenge/` (feeder "Gate Guardian") and `/Users/alex/Development/Isana/LightTower-challenge/` (lighthouse, a transfer-learning task).

## Project knowledge base (in-repo; short domain-coverage summaries for cold-AI triage)

- `CodingTutor/digests/exemplar-tutorials_pedagogy-and-stack_digest.md` — **Covers**: pedagogy techniques of the two
  exemplar tutorials (mini-challenges, "your turn" branch-per-answer decision points, Check/Self-test, Debug hints,
  decision tables, reflection worksheets, deliberate bugs, two-register tone) **and** the hardware/software stack
  (Nezha2 M/J ports, PlanetX smart motors, J3→P14 / P13 pin routing, sync vs async motor commands, polling vs
  event-bus interrupts). Read when designing pedagogy or referencing the stack.
- `CodingTutor/digests/scheiter-they-talk-tech_digest.md` — **Covers**: Katharina Scheiter (teaching-and-learning
  research, Potsdam) on AI & learning. Effort is the *feature* of learning; chatbots exploit human cognitive parsimony;
  the illusion of understanding + novice overconfidence (self-reported confidence is an unreliable progress signal);
  self-regulated learning [SRL] / metacognition (monitoring + regulation) as the linchpin; **think-first-then-AI**
  ordering; good tutors ask questions not answers, and off-the-shelf LLMs are trained-sycophantic → must be
  system-prompted away (known-hard, endless-question-loop + honest-but-polite failure modes); hybrid **LLM + rule-based
  ITS** as her architecture bet; learning-by-explaining; **programming is especially hard to teach without AI**. Read
  when grounding tutor pedagogy/behavior. Source: `materials/They Talk Tech transcript{,_EN}.txt`.
- **The synthesized high-level overview** (what to consider + research before designing the tutor):
  `CodingTutor/notes-learnings-insights_for_building_tutor/04_pre-design-considerations-and-research-agenda.md` —
  considerations A–D, research agenda E (P1: Scheiter's own tutorial-dialogue system; the "Your Brain on ChatGPT" study;
  ITS + LLM hybrids; programming-education-for-novices), open design questions F.
- **Research corpus catalog (iteration 1, 2026-07-15)**:
  `CodingTutor/notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md` — **Covers**: 17 downloaded
  sources (in `materials/papers/`, git-ignored) triaged + mapped to agenda cells + read-prioritized (T1/T2/T3); a **ranked
  list of relevant-but-inaccessible sources** for Alex to fetch (§ B); secondary leads for the next loop (§ C); agenda
  coverage matrix (§ D). Read when choosing what to deep-read next or requesting gated sources.
- `CodingTutor/materials/They Talk Tech transcript.txt` (German) + `..._EN.txt` (English translation) — ingested 2026-07-15.

## Domain knowledge

Pedagogy / science-of-learning knowledge is deliberately kept **project-local** in the CodingTutor repo (per Alex's
knowledge-source policy), not in central `concepts/`. Promote a concept to `concepts/` only if it later proves
cross-project. Hardware-stack facts overlap the `circuitpython` family; the CircuitPython Nezha2/PlanetX libraries exist in Exp16 (beta:
display, buttons, ports, motor, LED ring, crash and light sensors) — read the code before asserting behaviour.

## Attribution & publication policy (Alex requirement — high priority)

CodingTutor is published to Alex's GitHub (currently inside repo `github.com/AlexHentschel/circuitpython-experiments`,
**not** its own repo). **Proper attribution is mandatory**: every external source is cited in `CodingTutor/REFERENCES.md`
(single consolidated file, linked from `README.md`) with a per-source license/redistribution status. **Third-party
copyrighted material (papers, books, media transcripts) must not be committed** unless a permissive redistribution
license is confirmed and recorded there; downloaded papers go in git-ignored `CodingTutor/materials/papers/`.
Status 2026-07-15 (see SESSION_LOG for full trail): repo `circuitpython-experiments` is **public**, 0 forks. The
copyrighted podcast transcript was untracked, git-ignored, and **scrubbed from all branch history** (`git filter-repo`
+ force-push); it now 404s on `master`. **Accepted residual**: merged PR #1 still exposes it (browsable) — Alex chose to
keep the PR; bare-SHA reachability also accepted. **Citation discipline (Alex, 2026-12-21)**: Author[s]-year keys resolved in `REFERENCES.md`, short marked quotes in context, every digest names its sources, credit origins in internal notes too; rules: `CodingTutor/tutor-build/README.md` § Hard rules, "Citation and third-party discipline". **`ai-persona/` intentionally kept public** in this repo (Alex,
2026-07-15) — no credentials (`settings.toml` gitignored), Alice is a safe pseudonym. Remediation thread closed. Do not
untrack/rewrite history unilaterally.

## Working rules (Alex)

- [project:coding-tutor] Changes Alex makes in a probe or test set-up during experiments (for example unhiding `.tutor-support/` or
  `.vscode/` in VS Code) are temporary and are not design decisions: the student workspace template (`setup-package-draft/workspace-skeleton/`)
  changes only on his explicit word (2027-01-01). When his probe differs from the template, ask only if the difference looks intended.

## Resumption point

**Current (2026-12-23) — start at `CodingTutor/tutor-build/README.md`, then `STATE.md` (phase, go-aheads, next step).** Learning-path workstream status (what holds, gaps by severity and fixability, order toward a beta): `tutor-build/handoff-learning-path.md`. Behaviour-test and records workstream (runs 3 to 5, the record audit), same format: `tutor-build/handoff-behaviour-and-records.md`. Exp16
nears its first mature beta; a field test with a small group of advanced students needs the Tutor. Students run **VS Code + Claude
Code extension**; board **BPI-Bit-S2**. Design inputs DI-1..19: `tutor-build/DESIGN-INPUTS.md`. Versioned so far: the source-informed
persona draft (`tutor-build/persona-draft/`), `PLAN.md` v0, `architecture.md` (Tutor core as a Claude Code plugin; records in a
separate local workspace), `setup-proposal.md`, `deployment-options.md`. Go-aheads (2026-12-23): planning the Tutor; setting it up
**only as a sandbox prototype** in `/Users/alex/Development/TutorSandbox/` (plugin `tutor/`, workspace template `ws-template/`,
test harness `harness/`, runs `runs/`, final run-2 copy `snapshots/tutor-final-run2/`). Overnight run 2 is complete (114 scenario
runs; experiment record `tutor-build/experiments/2026-12-23_scenario-tests.md`; morning report
`CodingTutor/ai-notes/resource-research/run2/morning-report.md`). **Next: two fresh chats** (`STATE.md` § Next step): a
planning chat for the candidate autonomous work A1–A5 (`STATE.md` § Candidate autonomous work; execute nothing without Alex's
explicit instruction), and a decisions chat with Alex. Kickoff prompts: `CodingTutor/ai-notes/resource-research/KICKOFF-4-planning.md`
and `KICKOFF-4-decisions.md`.

**2026-07/08 (older):**

Knowledge-gathering phase. **Done**: setup; ingested the Scheiter *They Talk Tech* transcript (translation + digest +
pre-design overview); **research loop iteration 1** — assembled a 17-source corpus across all agenda cells, downloaded to
`CodingTutor/materials/papers/` (git-ignored), cataloged + triaged + ranked in
`CodingTutor/notes-.../05_research-corpus_iteration-1.md` (+ a ranked can't-access list for Alex in its § B / `REFERENCES.md § 2b`).
**Next (iteration 2)**: deep-read/digest the T1/T2 set (`05...md § A` — start Bauer/Scheiter-2025, Kosmyna-etal-2025, Ruffle&Riley,
Kasneci-2026, Weintrop-Wilensky-2019, Fan-2024), fold concrete learnings into `04...`, then compile a research-grounded tutor-design
guidelines list. **Awaiting Alex**: the ranked gated sources (esp. #1 Blocks-to-Text-Misconceptions; #2 the unconfirmed
specific Scheiter tutorial-dialogue paper). Only after the research: begin designing the tutor. Per-session detail: `SESSION_LOG.md`.
