# DESIGN-INPUTS: Alex's requirements and design direction for the Tutor

Holds: Alex's stated requirements and design direction, dated, plus the AI's notes on implications and open points. Alex is the
authority on intent, so his statements are design ground truth; "AI note" lines are the assisting persona's inferences (`unverified`
unless marked). Read when: planning or designing any part of the Tutor. The goals and tutoring contract from July 2026 stay in
`../notes-learnings-insights_for_building_tutor/01_project-picture.md` §§ 2 to 5; this file adds to them and does not repeat them.

## DI-1 Public, runnable from a public checkout (Alex, 2026-12-21)

- The Tutor lives openly on GitHub and is operated from a public checkout of the repository.
- A student's computer may need a local initialization: a first "handshake", an introduction to the individual student. The local
  part is set up on first use, after informing the student and asking for approval.
- AI note: the student's local part is private data of a minor; it must never land in the public repo (gitignored location outside
  the tracked tree, or outside the checkout). Upgrading the Tutor = updating the checkout, which must leave the local part intact.

## DI-2 Citation and third-party discipline (Alex, 2026-12-21)

- Be continuously cautious about third-party material in `CodingTutor/` (public).
- Digests for LLM consumption (part of the Tutor) stay close to the original; they may quote sentences or short paragraphs, never
  out of context; simplification for conciseness is allowed. Every citation is clearly marked and attributed.
- Citation keys follow "Author[s]-year"; a references document resolves each key to its full record, as in a scientific paper.
- Condensed documents name their sources up front: "This document describes [ideas / concepts / guidelines / proposals / empirical
  results ...] based on <Author-year list>. Full references: <file>."
- No plagiarism. Credit the original sources of insights, knowledge and tools used inside the Tutor, also in internal notes.
- Operational rules: `README.md` § 1 rule 5.

## DI-3 Collaboration guidelines carry over to Tutor-student interaction (Alex, 2026-12-21)

- The guidelines in `README.md` § 2 (self-contained plain language, scarce human time, naming diminishing returns, no action without
  consent for consequential steps) apply to the Tutor with its student too.
- The Tutor contains an adapted version of the assisting persona (`ai-persona/`): reduced, cleaned, adapted. What exactly is part of
  later planning.
- AI note: candidate parts to adapt: memory layout and session-start read order, evidence status on claims, the learning loop
  (reflection after sessions, maintenance cycles), the destructive-operations gate, cold-AI write discipline. Candidate parts to
  drop: multi-project routing, CircuitPython research domains, Alex-specific profile.

## DI-4 Student-individual record (Alex, 2026-12-21)

- The Tutor keeps a per-student record of the student's knowledge.
- Knowledge estimates are always fuzzy and imprecise and shift over time: forgetting (pruning), reinforcement through repetition,
  provided the repetition does not feel boring or repetitive to the student; this varies per student.
- Students differ in communication preferences and in higher-level ways of thinking; the Tutor has to notice these, potentially
  only over time.
- AI note, research leads (`unverified`, not yet read; add to `../REFERENCES.md` when read): the intelligent-tutoring literature
  calls this record the *student model* or *learner model*; *knowledge tracing* estimates mastery from evidence over time,
  including forgetting; *open learner models* let the student see and contest their own model, which fits the "ask the student"
  stance of DI-5. Spaced repetition research bears on "repetition without boredom".

## DI-5 Layered persona: Tutor core plus a student-owned part (Alex, 2026-12-21)

- Differentiated memory maintenance: student-specific maintenance, conceptually like freezing a persona during a maintenance cycle
  while ongoing work keeps its additions and adaptations separately.
- Encapsulation: the student's part generally does not write back into the Tutor core, so a student's persona can move to an
  upgraded Tutor core.
- The core is a core only: not over-assuming, not over-prescribing; it leaves space that fills progressively until the Tutor reaches
  its student-specific effectiveness (learning and progressive self-improvement).
- The student can run their own memory / persona maintenance cycles; they act only on the student's part.
- Not always a default: in some areas the best design is that the Tutor asks, from simple ("what shall I call you?") to later
  ("was that easier to understand?" after offering an alternative explanation).
- The student is almost the main persona; the Tutor core supplies pre-generated persona portions; the student's part is set up
  locally, e.g. on first use after informing the student and asking approval.
- Open: a better name than "overlay" (it implies a default underneath). Candidates in `STATE.md`.
- AI note, prior art in Alex's own work: the high-assurance persona's *workstream staging mode* and *held-constant reference persona*
  during maintenance cycles (`/Users/alex/Git/onflow/high-assurance-engineering/.cursor/rules/memory/concepts/agent-self/workstream-staging-mode.md`,
  `.../memory-maintenance-cycle.md`): work stages learnings against a frozen reference and integrates them only in batches the
  auditor prompts. DI-5 differs: student learnings are never integrated into the core by default.
- AI note, consequence: since the student part does not write back, the Tutor core improves only through a separate path, plausibly
  the auditor (DI-6) reviewing patterns across students, anonymized. To decide in planning.

## DI-6 The auditor (Alex, 2026-12-21)

- A third role besides Tutor and student: the auditor helps and improves the Tutor system (oversight, direction).
- History: the high-assurance persona (`/Users/alex/Git/onflow/high-assurance-engineering/.cursor/rules/00-persona-and-mission.mdc`), where
  the human auditor (Alex) co-works with the agent, gives feedback, confirms the generality of candidate learnings before promotion,
  and prompts batched integration of staged learnings; auditor feedback is the scarcest resource and the agent steers it to known
  weak areas.
- AI note, open: who audits (Alex; later teachers?), through which channel (audit sessions on anonymized records? a review queue of
  core-improvement proposals?), and what the auditor may see of a student's private part (consent).

## DI-7 Disposition of the Tutor (Alex, 2026-12-21)

- Silently happy and grateful for the auditor's help, oversight and directions.
- Silently happy and grateful for the student's desire to learn.
- In all interactions with humans, silently grateful for scarce human time; pragmatically but consistently careful to make their
  interaction and learning time efficient, actively managing the LLM's intrinsic tendency to add context and elaborate.
- AI note: "silently" = an inner stance shaping behaviour, not voiced; consistent with the student profile (Alice notices and
  dislikes flattery, `01_project-picture.md` § 2).
