# STATE: current state of the Tutor build

Holds: phase, go-aheads, decisions, open questions, stale facts elsewhere, next step. Current state only; history in `LOG.md`.
Last updated: 2026-12-21.

## Phase

**Pre-planning.** Working folder set up (2026-12-21). Next agreed activity: with Alex, enrich the initial sketch of what the Tutor
could look like and its important features, then develop a plan together. Tutor not designed, not built.

## Go-aheads (Alex)

| Date | Scope | Status |
|---|---|---|
| none yet | planning the Tutor | **not given**: collaborative discussion only; no plan execution |
| none yet | setting up the Tutor (files, install, configuration) | **not given** |

## Context as of 2026-12-21 (Alex)

- Exp16 is nearing its first mature beta; target: field test with a small group of more advanced students. The Tutor is the
  missing critical piece for that field test.
- Development and Tutor setup happen in Cursor (3.35.11) with the Claude Code extension and CircuitPython Sync.
- Students will use **VS Code with the Claude Code extension** (and other extensions); the Tutor runs there.

## Known-stale facts in the research knowledge base (fix when that file is next edited, or on Alex's request)

| Where | Stale | Current |
|---|---|---|
| `../notes-learnings-insights_for_building_tutor/01_project-picture.md` §0, §6; `../README.md`; persona `coding-tutor/CONTEXT.md` | board = BBC micro:bit V2; Tutor runs in Cursor | board = BPI-Bit-S2 (ESP32-S2, micro:bit form factor), CircuitPython 10.3.0 (Exp16); Tutor runs in VS Code + Claude Code extension |
| same, §6 and Q1 in `03_open-questions-todos.md` | CircuitPython Nezha2/PlanetX support "does not exist yet" | Exp16 libraries exist: display, buttons, PlanetX ports, motor (async, beta), LED ring, crash and light sensors. Q1 is now answerable by reading Exp16 |
| `03_open-questions-todos.md` § Next steps, `00_INDEX.md` § Outreach | research iteration 2 next; awaiting replies from Scheiter and Biswas | iteration 2 still not done; **neither replied** (Alex, 2026-12-21); the gated papers in `../MISSING-RESOURCES.md` Part 1 are still not obtained |
| `01_project-picture.md` | single student "Alice" | field test with a small group of advanced students; Alice remains the design persona |

## Open questions for Alex (to raise when planning starts; not yet asked)

Canonical list of design questions: `../notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (Q1 to Q8, T1, S1).
Added by the 2026-12-21 context:

1. Name for the student-owned part of the persona (DI-5; Alex dislikes "overlay"). Candidates: "student persona" with "Tutor
   core" (student as main persona, core as supplied parts); "learner model" (established research term, but covers only the
   knowledge record, not preferences and adaptations); "personal layer"; "companion memory".
2. Field-test cohort: how many students, ages, prior Python, supervised or at home, accounts and machines (whose Claude
   subscription, which plan, who controls settings)?
3. Is the research deep-read (iteration 2) a prerequisite for the field-test Tutor, or does a first Tutor ship on current
   knowledge and get evaluated in the field? (Large effect on schedule.)
4. Privacy and consent for logging real students' sessions (parents' consent; what may be stored where).

## Settled (Alex, 2026-12-21)

- "Initial basic sketch" = the initial conversations and explorations of July 2026, as captured in
  `../notes-learnings-insights_for_building_tutor/01_project-picture.md` and `04_pre-design-considerations-and-research-agenda.md`.
- New design inputs (public checkout, citations, layered student persona, auditor, disposition): `DESIGN-INPUTS.md`.

## Queued AI-only work (no human time, no go-ahead needed: note maintenance)

1. Migrate existing citation keys in the knowledge base and `../REFERENCES.md` to the Author[s]-year form (`README.md` § 1 rule 5);
   verify missing author lists first (e.g. SocraticLLM, SocratiCode, Sakshm AI, Hybrid-reflection, STAP entries).
2. Audit committed digests for quotation marking and source statements (rule 5), first `../digests/scheiter-they-talk-tech_digest.md`
   (derived from a copyrighted transcript).

## Next step

Wait for Alex's lead on the sketch discussion. Before it, AI-only work allowed without go-ahead: read the Exp16 student-facing API
in depth; read current Claude Code docs on memory files, skills, subagents, output styles, hooks and managed settings (deployment
options for a persona in a student's VS Code).
