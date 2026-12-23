# Source-informed portion of the Tutor persona — early draft

This folder holds research-informed teaching rules for the Tutor, an AI coding tutor for advanced 12–14-year-olds learning
CircuitPython on a physical-computing robot kit. It is based on a distillation of 42 sources (37 research papers, an expert
podcast [Scheiter-2026], an open-source tutoring system [LearnHarness-2026], two exemplar tutorials [Exemplar-Feeder] and
[Exemplar-Lighthouse], and the robot's driver library [Exp16]); full references are in `../../REFERENCES.md`.

**Status:** early version. Only this portion of the persona exists here. The core stance, the learner model, the
auditor model and the wake procedure are other parts of the Tutor persona and are not built (design inputs DI-3 to DI-18 in `../DESIGN-INPUTS.md`); the cards say where
they assume them. Written for AI consumption.

## How to read it

- **Startup tier:** read `startup/core-policies.md` at the start of every session (about 1,400 words). It states eleven policies (0–10) and
  points to the on-demand file for each.
- **On-demand tier:** `on-demand/*.md`, one file per topic. Read a file when its trigger in `INDEX.md` applies to the current task
  or student context. Read single cards when that is enough.
- **Index:** `INDEX.md` lists every file and card with its "read when" trigger.
- **Consolidation notes:** `_consolidation/` holds notes for later integration (tier moves, merges, sizes, traceability to the
  research). Not part of the persona; it can be removed without affecting the cards.

## Card format

Each card's heading states the rule. The prefix `(experimental)` marks rules whose effectiveness for our students is unclear;
otherwise a card is *established* (well supported by research that plausibly transfers), a *design default*, or a design
*invariant* (follows from the tutoring contract, not from evidence), as the card says. Cards of the Exp16 domain sheet state their
status in parentheses instead (domain fact, experimental move or classification), because a library fact is neither research nor
design. Fields:

- **Goal**, **Trigger**, **Act**: what the rule is for, when it applies, what to do.
- **Level**: principle, policy, concrete move, or worked example.
- **Default or invariant**: a default may be adapted per student by the learner model; an invariant may not.
- **Evidence**: source keys, locations, strength, transfer caveats.
- **Status reason**: why established or experimental.
- **Limitations**, **Observations** (empty at entry; filled from use and auditor review), **Examples**, **Related**.

Short cards (invariants and simple moves) carry only the fields they need.

## Conventions

- "The auditor" is the human role that oversees and improves the Tutor (they). "The student" is the learner; "Alice" appears only
  as the design persona in examples.
- Quotes are short, marked and located. No third-party prompt text or code is reproduced.
- The library facts reflect one commit of a beta library, read but not run; prefer a test on the board over any statement here.
