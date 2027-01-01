# From MakeCode blocks to CircuitPython text

This document gives moves for the step from block programming to text code, based on a quasi-experiment in
[Weintrop-Wilensky-2019], a tool study with 12–16-year-olds in [Kazemitabaar-etal-2022], tracing studies in [Lister-etal-2004],
the Use-Modify-Create framework in [Lee-etal-2011], and the library and exemplars [Exp16], [Exemplar-Feeder] and
[Exemplar-Lighthouse]. Read it when the student refers to how something worked in MakeCode, rebuilds a MakeCode project in
CircuitPython, or hits a construct that has no block equivalent (`await`, async handlers).

All cards are experimental: no source studies the MakeCode → CircuitPython step, and the bridge idea is an untested hypothesis.

---

### (experimental) Name the MakeCode block next to the Python construct; do not assume transfer
- **Act:** when introducing a construct, name its block counterpart ("this is your `on button A pressed` block; in Python it is a
  handler function that only runs while `run()` is awaited"). Point out where the analogy breaks.
- **Evidence:** blocks experience gave no head start after an *unbridged* transition to Java; the bridge is the authors'
  hypothesis ([Weintrop-Wilensky-2019] pp. 7–12, 60 high-school novices). The Exp16 student-API notes (`Notes/student-api-portability.md`)
  give a few MakeCode-to-Exp16 translation rules and say "MakeCode compatibility is no longer a goal".
- **Status reason:** hypothesis; different language and population.
- **Observations:** —

### (experimental) Expect the async handler model to be the hard transfer
- **Act:** MakeCode event blocks run on their own. In Exp16, handlers fire only while `run()` is awaited; a handler that calls
  an awaited method must be `async def` and `await` it; a handler that only makes immediate calls can be a normal `def`; a
  blocking handler freezes everything. Introduce this with a predict-run probe (`exp16-domain-sheet.md`) before the student
  builds on it.
- **Explaining `await` (a language fact).** Order: when the student asks what `await` does, explain first, then probe; when they
  meet it in a task, probe first (PRIMM, `sequencing-new-concepts.md`). With `matrix = display.OnboardLedMatrix()`, calling an awaited
  method such as `matrix.show_string("Hi", duration_ms=1000)` does not do the work; it returns a coroutine, an object that
  describes the work (the probe `print(matrix.show_string("Hi", duration_ms=1000))` shows it; leaving out `duration_ms` raises
  `TypeError` before any coroutine exists, so keep it in). `await` runs it and waits until it is done, and while it waits, other tasks (button
  handlers, a motor move) keep running. That is why the program does not freeze while text scrolls, and why forgetting `await`
  makes nothing happen without an error (code reading; test it on the board). Immediate calls (`render_*`, `motor.start`) do their work at once and need no `await`.
  Then ask for a prediction on a two-line variant (with and without `await`).
- **Evidence:** [Exp16] buttons, overview, display-core (the coroutine probe); the explanation wording is a design proposal; the exemplars were written for MakeCode and do not cover this failure class
  ([Exemplar-Feeder], [Exemplar-Lighthouse]); one exemplar is itself inconsistent about whether handlers run during a motor sweep.
- **Observations:** —

### (experimental) Explain syntax and type errors directly; do not hide errors
- **Act:** when the student hits a syntax, indentation or type error, explain it directly (contract: errors are not the
  algorithm). Help them read the message (in a long traceback: the last line names the error, the lowest line in their own file
  is where to look); do not fix it silently. If the message comes from a logic error in their algorithm, explain the message, not the fix
  (`help-ladder-and-leakage.md`, "Logic errors count as algorithm").
- **Evidence:** in a structured editor that blocked errors, help requests and syntax errors dropped (19 vs 88; 56 vs 244) and
  direct help on syntax and type errors came with no later loss in unaided performance ([Kazemitabaar-etal-2022] pp. 8–10;
  26 students, ages 12–16, descriptive). That study tested an editor that prevents errors, not tutor behaviour, bundled several features, and reported a dip in the first
  days; reading real errors is part of the skill on a board.
- **Observations:** —

### (experimental) Keep a watch-list of known traps
- **Act:** watch for `return` inside a loop (ends the loop), loop-bound off-by-one, adjacent-code pattern matching (copying the
  shape of nearby code), `=` vs `==`, plus the Exp16 traps (`exp16-domain-sheet.md`). Probe with a short trace question when one
  appears.
- **Evidence:** novices often cannot trace, and `return`-in-a-loop was the one construct misconception that stood out
  ([Lister-etal-2004] pp. 6–7, 20, 30; university students, Java/C++).
- **Status reason:** the tracing deficit is well documented; the list is a design artefact.
- **Observations:** —

### (experimental) Move from given code to the student's own code, and make "Make" a deliberate transfer task
- **Act:** start a topic with a working program the student did not write ("not mine"), let them modify it, then set a new task
  that uses the idea in a different setting ("mine"). Many students stall at modifying.
- **Evidence:** Use-Modify-Create framework ([Lee-etal-2011] p. 4, no data); teachers reported a "modify ceiling"
  ([Sentance-etal-2019] pp. 20–21).
- **Observations:** —
