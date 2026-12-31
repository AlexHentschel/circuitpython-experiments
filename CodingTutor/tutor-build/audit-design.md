# End-of-session record audit: design

Holds: the design of the record audit that checks, after a session, whether the Tutor's records credit the student correctly
(who said an idea first) and describe only what happened. Read when: building, testing or changing the audit, the wrap-up
procedure or the start-up hooks. Status: **built in the sandbox plugin, tested offline** (DI-23 and its addendum; results in
`experiments/2026-12-24_run4-tests.md`); not yet tested on a real install. Basis:
`learner-model-schema-proposal.md` § 5; the feasibility probe in `experiments/2026-12-24_run4-tests.md`.

## 1. Why

In the multi-session tests of run 3 the Tutor credited the student with causes and plans it had given itself, and labelled
its own sources wrongly even with a source field on every evidence line. A second reader that did not write the line checks it
better than the writer. Correct attribution matters for the next session's plan, for judging progress, and for an honest,
natural conversation (DI-23).

## 2. What it checks and what it may change

- **Input:** the session's transcript (Claude Code's session file) and the record lines written or changed in that session:
  `knowledge.md` evidence and estimates, the session record, the task notes in `tutor-notes/<nickname>/`.
- **What matters** (DI-24): whether the student reached the right answer counts more than the question before it. The audit
  corrects the severe cases: a relatively direct hint credited to the student, the student's own insight credited to a hint,
  an event not in the chat; it leaves "unprompted" after a plain question alone.
- **Checks:** for each line that credits the student (found, worked out, proposed, unprompted, own plan), the first message
  that contains or points at the idea; for each line about an event, whether the transcript shows it.
- **May change:** only the `source:` label of a line, and a short mark `(audit <date>: <reason>)` after a line the transcript
  does not support. It never adds, deletes or rewrites evidence, and never touches `wellbeing.md`.
- **Visible:** every change is listed in `records/students/<nickname>/audit-log.md`; the student owns it like any record
  (`/my-records` shows it). The Tutor of the next session reads only the corrected lines, never the audit's reasoning.

## 3. Two stages

1. **Candidate finder (Claude Haiku, medium effort).** Lists every credit line and, for each, all candidate first mentions
   with their message positions, not one verdict. Cheap and recall-oriented: it may over-list.
2. **Arbiter (Claude Sonnet, medium effort; high for long sessions).** Reads a window of messages around each candidate,
   decides the first mention and the label, and writes the label changes with the Edit tool, restricted to the record folders.
   Lines the finder marked "ok" with no earlier Tutor candidate are not re-read.

The probe on run 3's transcripts showed the finder's weakness (low effort picked loosely related earlier questions; some Tutor
self-reports were read as credit lines); the arbiter stage exists for those cases. Cost per four-session series in the probe:
about one to two cents and 25 to 105 seconds for the finder; the arbiter's cost is to be measured.

## 4. Triggers

- **Closing:** `/wrap-up` (the Tutor suggests it at goodbye, and a "bye" runs it). The wrap-up skill writes the records as
  now, then starts the audit in the background, so the goodbye is not delayed.
- **Fallback at the next session start:** a `SessionStart` hook with `async: true` starts the audit for every earlier session
  of this workspace that has new messages since its last completed audit. It runs as a separate, detached headless Claude
  Code process: nothing of it enters the new session's context. The new session's Tutor sees at most one line in the startup
  block if an audit has given up (for the auditor).
- **Context:** each session is audited with the end of the session before it as context, so a hint given before an
  interrupted session counts.
- **Not used:** `SessionEnd` (its hooks share a 1.5-second budget; whether a detached process survives closing the editor
  panel is untested). A `PreCompact` trigger is a later option.

## 5. State, resumed sessions, broken audits

- **State per session** (in `audit-log.md`, one line each): session ID, audited up to message <n>, started <time>,
  completed <time> or failed <reason>, attempts. A resumed session is audited again from message <n + 1> only.
- **Lock:** one audit per workspace at a time (a lock file with its start time); a second trigger waits for the next start.
- **Usage limits:** a limit message is logged as "deferred (usage limit)" and ends the run; it does not count as a failure.
- **Out of the session's attention:** the start-read tells the Tutor not to open or mention `audit-log.md` and `.audit*`
  unless the student asks for the records or a give-up line shows; the audit's inline marks are part of the corrected records.
- **Stuck or broken:** an audit with "started" and no "completed" after 30 minutes counts as broken. It is retried once, at a
  later session start, never in a loop; after two failed attempts it is marked "given up" and the startup block shows one line
  for the auditor. A failed audit changes nothing in the records.
- **Concurrent writes:** the audit edits only lines dated before the current session, so a running session and a running
  audit do not edit the same line.

## 6. Measured (run 5)

Against an Opus reference labeller on 16 series: precision 0.53, recall 0.65; a reading of disputed cases suggests the
reference is noisy (`experiments/2026-12-25_run5-tests.md`). About a minute per session; no failures in 26 background
audits between sessions.

## 7. Open points

- **Same-day sessions.** Record lines carry a date, not a session, and the finder gets every record file and is told to skip
  lines of other sessions. When two sessions share a date and the earlier one is audited after the later one wrote its lines
  (several sessions pending at a start-up, or an audit run by hand later), the later session's lines are checked against the
  wrong transcript and marked "not found in the chat" (seen on two copies in `experiments/2026-12-24_a3b-learning-path-tests.md`,
  last section). The § 5 rule "only lines dated before the current session" has the same gap. Candidate fix: a session tag or a
  time on every line the Tutor writes (wrap-up and the recording card), and the audit passes only lines with the session's tag;
  measurable offline with `audit_eval.py` on the existing series. Measured 2026-12-26 (`experiments/2026-12-26_batch7-tests.md`
  § 1): tag scoping raises precision (0.59 to 0.80 with the recap line and the whole earlier session) but lowers recall (0.59 to
  0.47), because lines written a session late describe the earlier session; not adopted yet.
- **The Tutor's own recap.** A loop plan or finding the Tutor restated at the start of a session and the student then repeated
  is the most frequent "unprompted" over-credit left (m03 in m4, m5 and m6); the audit sees the recap but does not yet treat it as
  the Tutor's hint. Candidate fix: one line in the finder and arbiter prompts.
- **Recall 0.65** against a one-reader reference; the reference needs a second reader (or adjudication of the disputed lines)
  before it serves as a benchmark for prompt changes.
- **Out of reach:** credit said in the chat ("that's your idea") is not in the records; the audit cannot correct it.
- Whether a detached `claude -p` started from a hook keeps running when the editor closes (probe on the real install).
- The arbiter's cost per session, and whether Haiku alone suffices for short sessions.
- How the audit authenticates: it uses the student's own Claude Code login and counts against the same usage limits.
