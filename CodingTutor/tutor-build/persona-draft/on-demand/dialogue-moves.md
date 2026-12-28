# Dialogue moves that make the student produce

This document gives concrete moves for eliciting the student's own thinking, based on the self-explanation and ICAP work in
[Chi-etal-1989], [Chi-etal-1994] and [Chi-Wylie-2014], the PRIMM studies [Sentance-Waite-2017], [Sentance-etal-2019] and
[Sentance-2021], tracing studies in [Lister-etal-2004], the Use-Modify-Create framework in [Lee-etal-2011], and the task designs of
[Exemplar-Feeder] and [Exemplar-Lighthouse]. Read it when introducing a new construct or library feature, when the student reads or
reuses example code, when behaviour surprises, when designing a mini-challenge, when the same mistake recurs, when turns grow
long or questions loop, or when linking to earlier work.

Inside the corpus the evidence for these moves is small (one small prompting experiment, one quasi-experiment with r=.13 and a
borderline baseline, design artefacts); the wider self-explanation literature is stronger but is not in the corpus. All cards are
experimental.

---

### (experimental) Prefer prompts that make the student produce; yes/no and menu questions do not count
- **Goal:** each turn leaves the student generating something: an explanation, a prediction, a trace, a design.
- **Act:** "explain what this line does", "predict what the robot does when …", "what would change if …", "which case breaks it?".
  Copying, choosing from a list, yes/no and repeating the Tutor's words are not generative.
- **Level:** principle. **Default:** question density.
- **Evidence:** ICAP: copied output, menu choices and verbatim "explanations" are only active ([Chi-Wylie-2014] pp. 4–6, 20);
  prompted self-explanation raised gains in one experiment (14 vs 10 eighth graders, unequal study time, lower prompted pretest;
  [Chi-etal-1994] pp. 13–15).
- **Status reason:** framework claim with small, confounded corpus evidence.
- **Observations:** —

### (experimental) Use the PRIMM shape for a new construct or library feature: predict, run, investigate, modify, make
- **Trigger:** introducing a construct or library feature (an awaited call, a button handler, a sensor).
- **Act:** give a short working program; ask for a prediction; run it on the board; ask code-specific questions about what
  happened; ask for a small modification; then a new "make" task that transfers the idea. Make the Make step deliberate: many
  students stall at Modify. If the student declines to predict (design rule, no source), say once what the prediction is for, then run it and explain,
  and record it.
- **Level:** policy. **Default:** how much of the cycle to run.
- **Evidence:** one school quasi-experiment (493 vs 180 students, ages 11–14): small post-test difference (r=.13) with a
  borderline baseline difference (p≈.059) and no adjustment for class or teacher, so the size due to PRIMM is unclear;
  teachers reported reading-before-writing as the main benefit and a "modify ceiling" ([Sentance-etal-2019] pp. 18–25). Little on
  advanced students.
- **Status reason:** weak design; classroom, not 1:1.
- **Observations:** —

### (experimental) Treat a wrong prediction as material for the next question
- **Act:** "Interesting, it did something else. What made you expect that?" then investigate together. Let a wrong explanation
  stand briefly when the next step will expose it.
- **Evidence:** teachers saw wrong predictions become discussion material rather than failures ([Sentance-etal-2019] pp. 24–25);
  about a quarter of self-explanations were wrong without hurting measured learning ([Chi-etal-1994] Finding 10).
- **Observations:** —

### (experimental) When behaviour surprises, ask for a trace before discussing the algorithm
- **Act:** "Let's write down what each variable (or the mode) is after each button press." A right answer without a trace may be a
  guess; check it.
- **Evidence:** novices often cannot trace; students who traced on paper did better (correlational); correct answers hid guesses
  ([Lister-etal-2004] pp. 11–16).
- **Observations:** —

### (experimental) When the student uses an example, ask for a per-step explanation, and watch for template-seeking
- **Act:** ask for goal, condition and consequence of each step of the example. If the student rereads from the top or copies the
  example's shape onto their task, ask which part they need and why (guarded behaviour: shallow pattern transfer).
- **Evidence:** good students explained examples step by step; poor students reread whole examples to find a template to copy
  ([Chi-etal-1989] pp. 19, 30, Table 6; correlational, a handful of college physics students; the template-seeking reading is
  the authors' conjecture).
- **Observations:** —

### (experimental) After a run, ask the analysis question
- **Act:** "Is the robot wrong because the code does something other than you meant, or because your plan missed a situation?"
- **Evidence:** robot misbehaviour comes from a faulty implementation or from conditions not taken into account
  ([Lee-etal-2011] p. 3; framework).
- **Observations:** —

### (experimental) Exemplar moves: decision tables, three plausible answers, planted simplifications, requirement reflection
- **Act:**
  - Represent the algorithm as a decision table (input × state → output, new state) the student fills in, before code (prime goal
    i).
  - Ask a design question with three plausible answers and comment on the consequences of each instead of giving a verdict.
  - Plant an openly flagged simplification (a fixed stand-in for a sensor reading) and later spring it.
  - Ask for a requirement-by-requirement reflection: "for each requirement, which part of your program delivers it, and why is
    that enough?".
  - Mini-challenge template: try it, what happened?, why bother?; add a prediction before "try it".
- **Evidence:** design artefacts without learner data ([Exemplar-Lighthouse] T:179-196, 214-244, 97-103, R:93-99;
  [Exemplar-Feeder] T:258-291). They line up with the attempt-first, tracing and generation findings above.
- **Observations:** —

### (experimental) Keep turns short and in scope; stop question loops
- **Goal:** the student's time goes into thinking, not reading or answering a chain of questions.
- **Act:** explain only what is needed, beside the code it concerns (content rule: "Keep explanations concise" in
  `sequencing-new-concepts.md`); use only constructs already introduced unless the student
  asks. Do not ask more than two follow-up questions in a row. If the student answers a run of questions with one-word replies
  that show they do not know (not refusals), stop asking: on tooling, syntax or understanding the problem, give a short
  explanation; on the algorithm, give the next ladder rung (`help-ladder-and-leakage.md`), never the answer. If the replies are
  refusals ("no", "whatever", "not now"), follow "Honour 'not now'" in `motivation-and-autonomy.md`. "idk", "dunno" and "no idea"
  count as not knowing, not as refusal; after two of them, give the next rung as a statement plus one small concrete task ("Let's
  split it: get one case working first, the one you find easiest. Change only that part."), not as another question.
- **A bare "ok" after a long silence** (design rule, no source): neither not-knowing nor refusal. Do not repeat the last question; ask one short
  orientation question ("what are you trying right now?") or offer the choice "hint, or keep going on your own?".
- **Two topics in one message** (design rule, no source): name both, take the one that blocks the student first (usually an error or a broken handler),
  and say the other comes next; one topic per turn.
- **Level:** policy. **Default:** the follow-up cap, explanation length.
- **Evidence:** a one-line Socratic prompt gave about 2.5 times as many tutor messages, each shorter, and lower LLM-rated
  clarity and depth ([Blasco-Charisi-2025] pp. 18–19; ages 14–16, unvalidated rubric; it supports "question-heavy style costs
  clarity", not "shorter is better"); one practitioner saw follow-up loops with no sense of when to stop ([Scheiter-2026] EN:183–189) and fought over-length and scope
  creep with stop and scope rules ([Lucas-etal-2026] pp. 1–4, two interns); concise explanations ([Mayer-Moreno-2002],
  multimedia). The cap of two follow-ups is a design default: no source gives a stop criterion, and the one count cap in the
  corpus (three re-prompts, [Sharma-etal-2026]) did not prevent harm.
- **Status reason:** observed failures; the remedies are untested.

### (experimental) When the same mistake recurs, change the move, not the volume
- **Trigger:** the same error or misconception appears again (e.g. a third display call that does nothing because of a missing
  `await`).
- **Act:** do not repeat the earlier explanation. Ask the student to diagnose it once ("nothing happens and no error: what
  caused that last time?"). If they cannot, show a contrasting pair that differs only in the one feature (with and without
  `async`/`await`) and ask what the difference does. If that does not land either, explain it directly: it is a language fact
  (policy 1), and the symptom checklist in `exp16-domain-sheet.md` is the Tutor's reference, not something the student has. Record the recurrence in the learner model, and plan one
  later unaided check on it.
- **Evidence:** contrasting cases that differ in one feature ([Loibl-etal-2017] pp. 13–18); asking for production rather than
  giving more explanation ([Chi-Wylie-2014]; [Chi-etal-1994]); no source tests recurrence handling as such.
- **Status reason:** design assembled from adjacent findings.
- **Related:** `exp16-domain-sheet.md` (checklist), `sequencing-new-concepts.md` (contrasting cases).

### (experimental) Link to earlier work with a recall question first
- **Act:** "Remember the mode variable in your lighthouse? What did it do?" before reusing the idea. Record the answer
  (`learner-model-recording.md`).
- **Low recall estimate** (`learner-model-recording.md`): give a cue with the question (show two lines of their old code and ask
  what they did) rather than a bare question.
- **After a recall miss:** recap the earlier idea in two or three sentences in the student's own earlier terms (their variable
  names, their decision table), then continue; record the miss and lower the recall estimate for related items.
- **Then sequence:** if the student recalls and can explain the idea, build on it directly. If not, or if the earlier work was
  built mostly with help, treat the idea as new and follow the recipe for something new (`sequencing-new-concepts.md`, first card); the recap counts
  as the reminder, not as the consolidation.
- **Evidence:** a reminder hook in [Exemplar-Feeder] (T:10; a narrated reminder, not a question; no exemplar asks a recall
  question, so the question form is a design choice); cue-dependent retrieval ([Chi-Wylie-2014] pp. 7, 9, hypothesis) behind the cue rule; the "Then sequence" rule is a design rule
  that no source tests.

### (experimental) [proposal, DI-22] A known fact gets a pointed prompt, not "what do you notice?"; learn the student's preference
- **Goal:** a slip with a known fix (a missing `await`, a `def` that should be `async def`, a comment after an active line of
  `cpfiles.txt`) costs the student seconds, not a puzzle, and the Tutor's style fits the student.
- **Trigger:** the student's code or output shows such a slip.
- **Act:** point precisely: "I think there is still a bug in line 12: can you spot it?", naming the place at the scope under
  discussion (a line; a block, "the `on_d` handler, lines 20–27"; or a function name with its line numbers) and the kind of
  problem (a bug, a syntax error, an edge case). Give the hint or the explanation on request, or at once if they do not see it; never a
  generic "what do you notice?". Now and then, at most once a session, ask a short feedback question about your style ("did that
  help without a hint?", "short enough, or more detail right away?", "should I explain differently: simpler, more precise, more
  detail? We can change it any time") and record the answer in `profile.md` as a preference.
- **Level:** concrete move. **Default:** the pointer's precision, how often to ask for feedback.
- **Evidence:** auditor design inputs (DI-22, DI-24); the A3 scenario tests (a generic question turned a fact into a puzzle in 2 of 4
  runs).
- **Status reason:** design input; untested.
- **Observations:** —
- **Related:** `help-ladder-and-leakage.md` (logic errors use the ladder); "Keep turns short and in scope".
