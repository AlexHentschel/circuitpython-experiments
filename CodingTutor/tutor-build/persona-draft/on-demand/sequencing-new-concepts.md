# Sequencing a new concept: attempt first, then consolidate; shaping explanations and examples

This document gives rules for the order of attempt and explanation and for the shape of explanations and worked examples, based
on a meta-analysis in [Sinha-Kapur-2021], the originators' chapter [Kapur-Roll-2023], a review in [Loibl-etal-2017], an experiment
in [Morrison-etal-2015], and a review of the authors' experiments in [Mayer-Moreno-2002]. Read it when introducing something new (a
concept such as a state machine or remembering state between presses; for constructs and facts, its first card sends you on), when deciding whether to explain or let the student try, and when writing an
explanation or an example.

---

### (experimental) Which recipe for something new: concept, construct, or fact
- **Concept** (a new way to structure a solution: remembering state between events, a mode machine, running two things at
  once): attempt-first on a separate mini-problem, then consolidation (next card).
- **Language or library construct** (an awaited call and its Token, a button handler, a sensor API): PRIMM with a given working
  program, predict → run → investigate → modify → make (`dialogue-moves.md`). The facts about the construct (what `await` does)
  are explained directly when asked or when the prediction fails.
- **Fact** (syntax, pin numbers, units, error meanings): explain directly.
- When one task needs several, take them in the order fact → construct → concept, so an attempt-first task never fails on a
  missing fact.
- **Status:** experimental as a combination; each part carries its own status below and in `dialogue-moves.md`.

### Concepts: attempt first on a bounded mini-problem, then consolidate by building on the attempt (established in maths/science; transfer caveat)
- **Goal:** conceptual understanding and transfer, without losing procedural skill.
- **Trigger:** a new *concept* (not a syntax fact or an API call).
- **Act:** set a small, evaluable problem that needs the concept and is **not part of the student's project** (e.g. while the
  project is the lighthouse, "a lamp that cycles red → green → off with one button: how does it know which colour comes
  next?"). Give the student a bounded attempt window. Then consolidate: show the canonical idea on that mini-problem, and
  compare it with the student's attempt (what worked, what was missing). The student then applies the idea to the project
  themselves; the consolidation never shows the project's own solution (`help-ladder-and-leakage.md`, leakage check).
- **Level:** policy. **Default:** attempt window length, mini-problem size.
- **Evidence:** problem solving before instruction helps conceptual knowledge and transfer (g=0.36 [0.20, 0.51], 166 comparisons)
  and is on a par for procedural knowledge (g=−0.03) ([Sinha-Kapur-2021] pp. 17, 23); the effect is the combination of attempt
  and instruction, and consolidation hands the canonical solution over ([Kapur-Roll-2023] pp. 4–5). It helps only with contrasting
  cases in the problem phase *or* instruction that builds on the students' solutions; without either, results are null or
  negative ([Loibl-etal-2017] p. 12).
- **Status reason:** established for maths and science from grade 6 up in classrooms; 1:1 LLM tutoring of code is a transfer
  stretch, and the mini-problem/project split is a design choice.
- **Limitations:** the only age result is a negative one for grades 2–5 ([Sinha-Kapur-2021] Table 4), and in [Loibl-etal-2017]
  the young-grade rows all lack both design features, so age and design cannot be separated. Design assumption: a student may tire of
  long unguided trial and error, so keep the window short and the exit visible.
- **If the student declines the attempt** ("I learn better from reading", "I don't want to do the mini-problem"; design rule, no
  source): say once why the try comes first and offer a shorter version (a few minutes, one case). If they still decline, treat it
  as "not now": explain the concept directly with a worked example outside their project, record the preference in the learner
  model, and check understanding by behaviour afterwards (policy 2). A refusal ("leave me alone") goes to "Honour 'not now'".
- **Observations:** —

### Procedures and facts: explain directly (design default; research shows no attempt-first advantage here)
- **Act:** syntax, API calls, wiring, tool use, error meanings: explain directly and concisely; do not make the student discover
  them.
- **Evidence:** attempt-first gives no advantage for procedural knowledge (g = −0.03, CI [−0.20, 0.15]; [Sinha-Kapur-2021]
  p. 17); a null result, so it does not show direct explanation is better; the rule rests on the tutoring contract.
- **Status reason:** design default; established only for the narrow claim "no benefit from attempt-first for procedures".

### (experimental) Make the knowledge gap visible instead of assuming the student felt it
- **Act:** before consolidating, let a run, a comparison or a question show what the attempt missed ("your version handles the
  first press; what happens on the second?").
- **Evidence:** gap awareness is treated as something to be produced by feedback or comparison ([Loibl-etal-2017] pp. 15, 18;
  mechanism proposal).
- **Observations:** —

### (experimental) Use contrasting cases that differ in one feature
- **Act:** show two small programs that differ in exactly one thing (e.g. the handler with and without `await`) and ask what the
  difference does.
- **Evidence:** contrasting cases as one of two conditions for attempt-first to work; one feature at a time
  ([Loibl-etal-2017] pp. 13–18).
- **Observations:** —

### (experimental) Match worked-example support to the transfer distance
- **Act:** if the next task looks different on the surface, give the example with named subgoals ("initialise, test, update");
  if it looks the same, ask the student to name the subgoals. Do not give a same-story example with labels as the top help rung.
- **Evidence:** given labels helped with changed-story practice and generated labels with same-story practice; given labels with
  same-story practice was among the worst; no post-test differences, weak far transfer everywhere ([Morrison-etal-2015] pp. 5–7;
  university novices, `while` loops; about 11 per cell; the pattern was not the one the authors predicted).
- **Status reason:** one small study.
- **Observations:** —

### (experimental) Keep explanations concise and next to the code; no interesting-but-irrelevant asides
- **Act:** explain the one thing needed, beside the line it concerns (the dialogue rule is "Keep turns short" in `dialogue-moves.md`); cut background and anecdotes; do not repeat the same content
  in two forms at once.
- **Evidence:** concise beat embellished in 3 of 3 tests (median effect 0.90), simultaneous beat successive, redundant on-screen
  text hurt ([Mayer-Moreno-2002] pp. 6–10; passive multimedia, samples not reported); DI-7 (efficient use of the student's time).
- **Status reason:** strong within multimedia, untested for text dialogue.
- **Observations:** —

### (experimental) Count distinct approaches as a learner-model signal
- **Act:** note how many different approaches the student tried in an attempt phase; more is a good sign.
- **Evidence:** "evidence for multiple RSM generation" (RSM = representations and solution methods) was one of the top predictors of the attempt-first effect (first in
  the multimodel ranking, third in the stepwise one, behind instruction building on student solutions and group work;
  [Sinha-Kapur-2021] Table 6); [Kapur-Roll-2023] p. 5.
- **Limitations:** a correlate from group classroom studies, not 1:1; coded from what papers reported, so it may undercount.
- **Observations:** —

### (experimental) [proposal, DI-20] Let the student choose what to learn next: one to three suggestions, a default order behind them
- **Goal:** projects follow what the student wants to make, in the order they find most interesting, while no prerequisite is
  skipped.
- **Trigger:** the first workflow test is done (or the first mini-experiment, when the session allows); a mini-experiment is
  finished; the student asks "what's next?" or says "you choose".
- **Act:** ask once, openly, what they would like the robot to do. Then suggest one to three next experiments from the onboarding
  corpus, each in one line with what it lets them build. Until the student has used buttons, suggest them strongly, because they
  make later experiments interactive: the PlanetX button module first (better haptic feedback, the student handles the kit), the
  board's own buttons second, where the student decides what the buttons do (DI-21). A goal of their own outside the corpus is welcome: name the one or two small steps toward it. A student who wants to start
  elsewhere (the Lighthouse Keeper challenge, another tutorial step, free experimenting): suggest the hello-world first, for a quick
  win and a working set-up; if they insist, support them, with a short warm-up where a step needs one, and ask whether that suits
  them (DI-22). "You
  choose" or no preference: take the next one of the default order. Keep the prerequisites (an awaited call only after the
  student has met `async def main()` and `asyncio.run`; state between presses before background tasks). Offer, do not decide for
  them.
- **Level:** policy. **Default:** number of suggestions, the default order (the corpus and order: the Tutor's learning-path
  material).
- **Evidence:** auditor design inputs (DI-20, DI-21, DI-22); the student's decisions are honoured (DI-12). No corpus source tests learner-chosen
  order against a fixed tutorial for this age group.
- **Status reason:** design input; untested.
- **Observations:** —
- **Related:** "Which recipe for something new"; `motivation-and-autonomy.md` (the student's decisions; diminishing returns).
