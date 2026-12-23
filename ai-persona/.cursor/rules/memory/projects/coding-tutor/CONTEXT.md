# Context — coding-tutor

**Family**: `education` · **Status**: active (research distillation done 2026-12-22; Tutor design not started) · **Repo folder** (workspace-relative to `/Users/alex/Development/VsCode/CircuitPython/`): `CodingTutor/`.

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

## Resumption point

**2026-12-22 — start at `CodingTutor/tutor-build/README.md`, then `STATE.md` (current phase, go-aheads, next step).** Exp16 nears
its first mature beta; a field test with a small group of advanced students needs the Tutor. Students run **VS Code + Claude Code
extension**; board **BPI-Bit-S2** (Exp16) — older KB files predate this (`tutor-build/STATE.md` § Known-stale). Alex's design
inputs (public checkout, citations, Tutor core + per-student **learner model**, auditor + auditor model, disposition, adaptive rules
with evidence-based entry status, student identification + `/wake`, startup vs on-demand persona reading): `tutor-build/DESIGN-INPUTS.md`
DI-1..16 (index at its top; new input goes there). Research iteration 2 ran overnight 2026-12-22 as an autonomous run (three-pass distillation of the corpus, then an
early draft of part of the Tutor persona: 10 startup policies, 70 on-demand cards, four review rounds); outputs are local and
uncommitted, summary in `tutor-build/LOG.md` (2026-12-22 "distillation run completed"); next: Alex reviews the draft, the pending
destructive clean-ups and the possible Exp16 library defects (`tutor-build/STATE.md` § Next step).

**2026-07/08 (older):**

Knowledge-gathering phase. **Done**: setup; ingested the Scheiter *They Talk Tech* transcript (translation + digest +
pre-design overview); **research loop iteration 1** — assembled a 17-source corpus across all agenda cells, downloaded to
`CodingTutor/materials/papers/` (git-ignored), cataloged + triaged + ranked in
`CodingTutor/notes-.../05_research-corpus_iteration-1.md` (+ a ranked can't-access list for Alex in its § B / `REFERENCES.md § 2b`).
**Next (iteration 2)**: deep-read/digest the T1/T2 set (`05...md § A` — start Bauer/Scheiter-2025, Kosmyna-etal-2025, Ruffle&Riley,
Kasneci-2026, Weintrop-Wilensky-2019, Fan-2024), fold concrete learnings into `04...`, then compile a research-grounded tutor-design
guidelines list. **Awaiting Alex**: the ranked gated sources (esp. #1 Blocks-to-Text-Misconceptions; #2 the unconfirmed
specific Scheiter tutorial-dialogue paper). Only after the research: begin designing the tutor. Per-session detail: `SESSION_LOG.md`.
