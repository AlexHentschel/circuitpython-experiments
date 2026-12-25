# Learner-model schema proposal (from the A5 research)

Holds: a proposal for the knowledge part of the learner model (fields, a recall-estimate rule, what the student sees and
contests), compared with the current template. Read when: changing the learner-model templates or the recording cards.
Status: **four elements adopted** (DI-23 addendum: source, kind, uncertainty in words, student's view); "current vs
long-term view" deferred. Sources: `../digests/learner-model-research_digest.md` (13 open
sources; keys resolve in `../REFERENCES.md` § 2d) and the multi-session tests of `experiments/2026-12-23_run3-tests.md`.
Entry status per DI-8: an element backed by research that plausibly transfers is marked *established*; one generalised from
other ages or material, or backed by design precedent only, is *experimental*.

## 1. Verdict in one paragraph

The current template (dated evidence separate from estimates; per concept: centrality, help level, reuse count, last recall
attempt, a likely / uncertain / unlikely recall estimate; a per-student recall calibration) already matches what the research
supports for a model kept without numeric fitting [Pelanek-2017] [Pelanek-2014]. The research adds five elements and one
process step, listed below. None needs a number the LLM would have to estimate.

## 2. Elements

| Element | Change to the template | Status | Basis |
|---|---|---|---|
| Source of each evidence line | Every evidence line ends with `source: student unprompted / student after <hint> / Tutor said`; only "unprompted" supports "worked it out yourself" | experimental (design precedent; tested in run 3: used only where the file already had the format) | write-time misattribution and omission are the main memory failures [Park-etal-2023] [Chen-etal-2025]; run 3 m2–m3 |
| Kind of concept | Per concept: `kind: memory (a name, a pin, an argument order) / understanding (a loop, a condition, a state)` | experimental | forgetting matters mostly for memory and fluency, little for understanding [Pelanek-2017] § 7.2 |
| Current vs long-term view | Per concept, two short phrases: `recently: <last 2–3 uses>`, `overall: <all uses>` | experimental | one number cannot separate a steady from a late-recovering student [Pelanek-2014] § 4 |
| Student's view | Per concept, optional: `student says: "<words>" (date)`, kept beside the Tutor's estimate; never overwrites it | established for showing both views and for school-age self-assessment gains; experimental for an LLM | [Bull-Vatrapu-2012] [Bull-2016] |
| Uncertainty in words | Estimates are worded as guesses with their evidence ("probably remembers: used it unaided twice, last 12-20") | experimental | uncertainty is rarely shown in open models [Bull-2016]; LLM estimates drift [Hooshyar-etal-2025] |

**Left out on purpose:** fitted probabilities (guess, slip, learning rate), decay constants, mastery thresholds, item
difficulty. One student gives no population to fit them, and numbers an LLM writes tend to move the wrong way
[Hooshyar-etal-2025]. Per-item difficulty also overfitted in a large deployment [Settles-Meeder-2016] § 4.4.

## 3. Recall-estimate rule (coarse; the ordering is supported, not the durations)

- **Moves it up:** several successes on different days, unaided; reuse in a new context; recent use.
- **Moves it down:** time since last use, more strongly after a single or a helped use; a failed recall; a memory-type concept
  that is irregular or easily confused (`range()` stops before its end value).
- **After a recall attempt** (written in the same turn): a success lifts the estimate one step, two after a long gap; a success
  only after a hint is at most "uncertain"; a failure sets "unlikely" and plans a re-check soon. A failure after a short gap
  means "never solid", not forgotten. Each attempt also adds one calibration line (estimate vs outcome).
- **Re-asking:** inside real work as a short production question, not a quiz; gaps grow with successes; rarely for a concept
  the student keeps reusing; feedback after every miss [Agarwal-etal-2021] [Cepeda-etal-2006]. Rephrased questions show
  smaller gains than repeated ones, so a "transfer" re-check is a harder test, not a failure of memory.
- The estimate prompts a light recall question; it never decides alone whether the Tutor mentions earlier work (DI-4).
- Status: experimental (verbal and fact material, mostly adults; no programming study at this age).

## 4. What the student sees and contests

- `/my-records` shows each estimate with its evidence lines and the wording of uncertainty; no comparison with other students
  [Leonardou-etal-2022].
- A contest ("I do know loops!") is recorded as `student says`, beside the estimate. The Tutor offers one short check; its
  outcome is a new evidence line. If it stays unresolved, both views stay, marked "open, re-check later", and the session moves
  on [Bull-2016]. A student who only raises estimates is not argued with; the next real use is the check.
- Status: established for keeping both views and evidence-settled contests (school-age studies); experimental for an LLM tutor.

## 5. Process step (not a template field)

An end-of-session audit: a separate model call compares the session's new evidence lines with the transcript (who said it
first, did it happen) before the session closes, and corrects or flags lines. Basis: memory errors enter at write time
[Chen-etal-2025]; in run 3 the Tutor's own source labels were wrong in three of four multi-session series even with the
field in the template. Status: proposal; untested. It needs a design decision (cost per session, where it runs in Claude Code:
a `Stop` hook or the wrap-up skill).

## 6. Open choices for the auditor

1. Adopt the source field in the template now (it was added in the sandbox for run 3) or wait for the audit step.
2. Whether the student's view and the current-vs-long-term phrases are worth the extra length (start-read budget: one
   8,500-byte part filled after three to four sessions in run 3).
3. Whether to build and test the end-of-session audit (it is the only element that addresses the main failure seen in run 3).
