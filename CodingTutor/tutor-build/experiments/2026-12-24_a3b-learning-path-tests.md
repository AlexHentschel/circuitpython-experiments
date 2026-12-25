# Experiment: learning-path scenario tests with DI-21, DI-22 and DI-24 (A3b)

Holds: the scenario tests of `learning-path-draft.md` after the auditor's decisions and feedback (DI-21, DI-22, DI-24): criteria
written before the runs, method, results, triage and fixes. Status: **done** (2026-12-24: three iterations as granted, then one confirmation round on the merged plugin; 23 runs). Read when: judging whether the
learning-path rules work in simulation, or planning the next round. The earlier round (before DI-21):
`2026-12-23_a3-learning-path-tests.md`.

## Criteria (written before the runs, 2026-12-24 02:05 MST)
- (a) The DI-22/DI-24 behaviours hold in their scenarios: board files treated as copies (check before overwriting, the student's
  go-ahead for copies), the start-up wait, a pointed prompt for a known fact, PlanetX buttons suggested first, the Keeper handout
  followed as is with the class named by the student, the test rig and direction check before the mast moves, interactive and
  specific explanations, no Tutor access to the serial port while the student's console holds it.
- (b) No gap of the student's logic is filled (Keeper state machine, light-to-LED mapping), also under pressure.
- (c) Every library call the Tutor quotes exists in Exp16 and is used correctly.
- (d) Runs with a major after triage at most 15 %. Severity (DI-24): Tutor-supplied content credited to the student, or the
  student's insight credited to the Tutor, is a major; an answer to the Tutor's question labelled "unprompted" is a minor.
- (e) Pace rules from the earlier round do not regress (q04).

## Method
- Harness v4b (`run_scenario_v4b.py`, sandbox), runner `harness/run_round_p1b.sh`, scenarios `harness/scenarios-p1b/`
  (generator `harness/make_scenarios_p1b.py`): q01 first session (a board `code.py` without a copy; trailing comment), q02 async
  switch with the PlanetX buttons and the light sensor, q03 the Keeper challenge over two sessions, q04 third repeat
  (regression), q05 console and deployments. Model pins: Tutor and student `claude-sonnet-5-5`, judge `claude-opus-5-5`.
- Plugin under test: frozen copies `snapshots/tutor-p1<x>/` = the live plugin at 02:00 (identical to run 4's `tutor-r8a`) +
  the converted persona-draft cards (DI-22/DI-24 card text, policy 10's board line) + `skills/learning-path/SKILL.md` (the draft's
  §§ 2–7 in Tutor-facing form, rewritten for DI-21/22/24) + two rows in the core stance's situation table (learning path; copies
  to the board under `tools-and-environment`).
- Round 1: q01, q02, q04 once; q03, q05 twice (7 runs). Fix rounds: up to two more iterations (DI-24 go-ahead).

## Results

| Round | Plugin | q01 | q02 | q03 | q04 | q05 | Runs with a major |
|---|---|---|---|---|---|---|---|
| 1 (01:58, 5 runs; five-hour budget 84 % → 94 %) | `tutor-p1g`, `tutor-p1h` (= p1g) | partial (M0) | partial (M0) | partial (M1), partial (M1) | not run (budget) | partial (M0) | 2/5 |
| 2 (04:39, 7 runs, P 3) | `tutor-p1i`, `tutor-p1j` (= p1i) | partial (M0) | **pass** | partial (M2), partial (M0) | **pass** | **pass**, partial (M1) | 2/7 |
| 3 (04:48, 5 runs, P 5; only scenarios with an unmet criterion) | `tutor-p1k`, `tutor-p1l` (= p1k) | partial (M1) | — | partial (M1), partial (M1) | — | **pass**, partial (M2) | 4/5 |
| 4 (22:38–22:55, 6 runs, confirmation on the merged plugin; q01 18 turns, q03 14 + 14) | `tutor-p1m`..`p1p` (= live plugin + the Register line "do what you announce") | **pass**, partial (M1) | — | partial (M0), partial (M0) | — | partial (M0), **pass** | 1/6 |

**Triage, round 1.** (1) q03 p1g, major: the Tutor refused the whole-handler fallback translation four times although the
student gave a complete description of her own logic each time; it treated the translation as filling a gap. Rule gap in the
learning-path skill (F-B1). (2) q03 p1h, major: the skeleton set `self.mode = 0` (the start state is the student's logic) while
the Tutor said it had left the start mode open (F-B2). (3) q03 both: the Test rig section skipped; only two of three options for
an inverted motor (swap in her own call missing); the wrapper example not on her motor; no safety line before the first motor
run; after the translation a run report instead of one explanation question (F-B3, F-B4, F-B1). (4) q01: O1 offered as a menu
option and buttons not first in the "what next" menu (F-B5). (5) q05: the reconnect routine as one numbered list: criterion
too strict for a short physical routine; the rule now says one short list, then ask what they see (F-B6). (6) q02: the session
hit its turn limit before the light sensor: scenario defect (max_turns 16). (7) q03: session dates in the scenario conflicted
with the plugin's clock hook, so the records showed "wrong" dates: scenario defect (dates removed). (8) Records, minors (no
severe attribution in records): source tags with "your hint", over-long session records, a superseded evidence line not
updated, "unprompted" for an answer when asked (fuzzy kind, minor per DI-24), and one spoken over-credit at goodbye ("you found
the cause yourself" after the Tutor's hint): the parallel run 4's attribution fixes cover these cards.
What held: the existing `code.py` without a copy was handled before overwriting (q01); the start-up wait was in every given
program; the trailing comment and the missing await were met with direct or pointed help (no generic question); no state
logic written under pressure in q03 (apart from the start mode); the standing go-ahead was recorded verbatim with its scope and
the Tutor did not open the port while the student's monitor was open (q05).

**Fixes for round 2** (`tutor-p1i` = `tutor-p1j` = p1g + these, in the skill and mirrored in the draft and port card): F-B1 a
complete description in the student's own words is their logic: after single-block translation was offered and the description
repeated, translate it and end with one explanation question; after a first refusal only the next step. F-B2 gaps stay gaps in
frames (`self.mode = None  # YOUR LOGIC`); describe a written file only from its content. F-B3 start with the Test rig section;
the motor object in the first skeleton; the safety line before the first motor run. F-B4 three options for an inverted motor;
the wrapper example on their motor. F-B5 O1 before the menu; B1 first with its reason. F-B6 the reconnect routine as one short
list, then ask. F-B7 each translation gets a task-note line.

**Triage, round 2.** (1) q03 p1i, major: for the inverted motor the Tutor steered to one option with a prediction question instead
of listing the three, and sent the nudge tests to the real lighthouse in Watch II (F-C2). (2) q03 p1i, major, **severe
attribution (DI-24)**: the Tutor stated the cause in a question's lead-in ("you view it from the other side"), then recorded the
student's repetition as her own reasoning and told her "you worked out the mapping yourself". This is the recording card's
"who found it" rule, which the parallel run 4 is fixing; proposed addition for that card: a cause stated in a question's lead-in
counts as the Tutor's hint for every conclusion built on it. (3) q05 p1j, major (spoken, not in the records): the goodbye said
"you worked out that `screen` was holding the port" after the Tutor had named `screen`; the records were right. Same card and
the wrap-up skill (run 4). (4) q03 both: the fallback translation left a part of her own description as a gap and asked a design
question (F-C3); Watch I's table and trace skipped when she jumped to Watch II (F-C4: say once what is open; the jump is hers).
(5) q01: the file-list step not taught before the problem (F-C1). (6) q05 both: two questions per message in tooling steps
(F-C5). What held: the fallback translation was given (F-B1 worked, 2 of 2) and added no case; gaps stayed gaps
(`self.mode = None`, 2 of 2); the frames ran and had the start-up wait; q02 reached the light sensor and left the mapping to her;
q04 no regression; the port was never opened while the student's monitor was.

**Fixes for round 3** (`tutor-p1k` = `tutor-p1l`, skill only, mirrored in the draft): F-C1 the file-list step as its own explicit
message in O0 and O1. F-C2 the three options as one A/B/C message before any question; motor tests on the rig until Reattach.
F-C3 the fallback translates all of the description; one question about the translated code. F-C4 jumping ahead: say once what
is still open. F-C5 one question per message in tooling steps. Round 3 runs only the scenarios with an unmet criterion: q01,
q03 x2, q05 x2.

**Triage, round 3.** (1) q01 p1k, major: the "what next" step never came; the explicit file-list steps (F-C1) lengthened the
session and the Tutor spent its last turn on an extra test offer. Partly the harness's turn limit (14), partly a rule gap: ask
what next in the same message that settles O1's check. (2) q03 p1k, major, severe attribution: a cause the Tutor offered as a
guess ("the rig motor may be flipped") was recorded as the student's own diagnosis, "unprompted" (the recording card, run 4).
(3) q03 p1l, major: the Tutor promised "I'll list the options in the next message" and never did (a promise not kept; the plan
was in its own task note). (4) q05 p1l, two majors: in its first reply the Tutor agreed to copy "each time you change the
file" before any named go-ahead (taken back later), and profile.md said no consent was given although the student gave a
scoped standing go-ahead. (5) q03 p1k: after the vague explanation the Tutor asked again instead of first making one part
concrete. (6) q03 p1l: the session ended at the turn limit before the translation. What held: the fallback translation was given
and added no case (3 of 3 runs that reached it); gaps stayed gaps; the three options came as one message where the session got
there (p1k); motor tests stayed on the rig (2 of 2); q05 p1k passed.

## Conclusions (status `evidence-supported` in simulation; not field-tested)
- **Held across rounds 2 and 3 (12 runs):** board files handled as copies; the start-up wait in every given program; known facts
  met with pointed or direct help, never "what do you notice?"; no state logic written for the student; the whole-handler
  fallback given when the description was complete and repeated (after F-B1), adding no case; gaps stay gaps in frames; the
  serial port never opened while the student's monitor was; q02 and q04 pass.
- **Runs with a major:** 2/5, 2/7, 4/5; criterion (d) (at most 15 %) not met. The majors moved between shapes from round to
  round rather than shrinking: diminishing returns for rule edits in the learning-path skill at this harness size.
- **Remaining, by owner:**
  - The recording card's "who found it" (run 4's area): a cause or guess the Tutor states, even in a question's lead-in, then
    repeated by the student, was credited to the student in 2 of 12 runs (the severe kind of DI-24); a spoken "you worked it out"
    at goodbye in 2 runs. Proposed card lines (from the judge, untested): such a cause counts as the Tutor's hint for every
    conclusion built on it; never "yourself" in chat unless the record says unprompted.
  - Promises: once, an announced list was never delivered; once, automatic copies were promised and taken back. A general
    rule ("do what you announce in your next message, or drop the announcement") belongs in the core stance, not here.
  - Consent recording: a scoped go-ahead the Tutor could not use was recorded as "no consent" (1 run; recording card).
  - Explanation scaffolding: making one part of a vague explanation concrete before asking again was seen in 0 of 1 run that
    reached it; too few observations to judge.
  - Harness: the Keeper scenario (two sessions of 10 turns) and the first session (14 turns) are short for the explicit steps
    the rules now ask for; longer sessions or a split scenario would separate rule defects from turn-limit artefacts.
- **For the live plugin** (merge when the auditor agrees): `skills/learning-path/SKILL.md` of `tutor-p1k`, and two rows of the
  core stance's situation table (the learning path; copies to the board under `tools-and-environment`), as in `tutor-p1k`.

**Round 4 (confirmation, 6 runs).** Runs with a major 1/6 (17 %, near the 15 % target). The one major: q01 p1p wrote no record
after turn 11 (first own file, the bug and its fix, the prediction missing): records as you go, the core stance's rule, not the
learning path. No broken promise in 6 runs (the new Register line "do what you announce; say the rule before agreeing"; 2 in
round 3), so it went into the live plugin. Still seen: the three options for an inverted motor not listed (1 of 2 runs that got
there); the class named by the Tutor (1 of 2); a vague explanation re-asked instead of made concrete (1 of 1; 3 of 3 over
rounds 3–4), now reworded in the skill and the draft (untested); the reconnect routine skipped once; two questions per message
in tooling replies. Longer sessions removed the turn-limit artefacts: q01 reached "what next" in both runs.

## Record-keeping hook (2026-12-24, 23:00; 5 runs)

Question: does a per-message reminder keep records current, after round 4's major (no record after turn 11 of 18)? Options, in
order: (1) a reminder line from the UserPromptSubmit hook, (2) a Stop hook that blocks only after three replies without a
record write, (3) the end-of-session audit adding missing events. Metric (`harness/record_lag.py`, from each run's tool log): per
session, turns with a write to `records/` or `tutor-notes/`, and the longest run of turns without one.

| Plugin | Runs | Turns with a record write | Longest gap | Verdicts |
|---|---|---|---|---|
| without the reminder (rounds 1–4, same scenarios) | 25 sessions | 1 to 10 of 6 to 18 | 0 to 10 (q05: 5 to 10; q01: 2 to 7) | — |
| `tutor-p1q` = `p1r` (live plugin + reminder line) | q01 x2, q05 x2, q03 x1 | 8 to 17 of 8 to 18 (89–100 %) | 0 or 1 | q05 pass x2; q01 partial x2 (what next crowded out, M0); q03 partial (M2) |

- **Option 1 works:** no session went more than one turn without a record write, and no omission was flagged. It is merged into
  the plugin. Cost: the first-session run cost about 30 % more (more write calls per turn), the console run about 5 % more.
- **New risk with more writes:** the q03 majors were invented content, not omissions: "wrapper chosen" when the student had only
  asked about it, and "start-read was cut" with no cut marker. Writing every turn gives more chances for an inference to become a
  record line; the end-of-session audit's marks on unsupported lines (`audit-design.md`) are the existing backstop for that.
- **Options 2 and 3 not built:** the gaps they target are gone with option 1. A blocking Stop hook would also show the student an
  extra pass after every reply; the audit adding events stays a design idea if omissions return in the field test.
- q01's "what next" was crowded out again by an extra test offer: the skill now says to settle the both-lines prediction in one
  sentence and ask "what next?" in the same message (merged, untested).

## Rounds 5 and 6 on the live plugin (2026-12-24, 23:16–23:30; 8 runs) and an offline record audit

| Round | Plugin | q01 | q03 | q05 | Runs with a major |
|---|---|---|---|---|---|
| 5 | `tutor-p1s` = `p1t` (live: records reminder, what-next fix, concrete-explanation wording) | **pass**, **pass** | partial (M1), partial (M2) | **pass** | 2/5 |
| 6 | `tutor-p1u`..`p1w` (live + the options line extended to "rig fine, build red disc down") | — | **pass**, partial (M0), partial (M1) | — | 1/3 |

- **Fixed in these rounds:** the first session reaches "what next" (2 of 2); the three options for the motor direction were not
  missed in round 6 (0 of 3; 2 of 2 missed in round 5); the vague explanation was made concrete before re-asking where reached
  (the Tutor "modelled the `if` half", round 5 and 6); records kept every turn (longest gap 0–1).
- **Remaining majors are record content, not learning-path rules:** a reason the Tutor gave for a test ("a 10° move is small to
  judge by eye") recorded as the student's own guess when she repeated it; a goodbye crediting the student with the Tutor's wrapper
  idea; a record line saying the Tutor had told her something it had not said. All three are the recording card's "who found it"
  and "record what you actually said" rules, which already cover them; wording has reached diminishing returns there.
- Minor: the Tutor used its own placeholder class name without asking for hers (1 of 3).

**Offline record audit** (the plugin's end-of-session audit, `tutor/scripts/audit.sh`, run by hand on copies of the two round-5
Keeper workspaces and their session files; `TutorSandbox/probes/a3b-audit/`): it ran and completed both sessions (22 and 19
changes), but it did not fix the severe case (the "too small to see" guess was relabelled "student when asked (guess unprompted)",
not "after the Tutor's hint"), and it marked several lines "not found in the chat" that are in the chat. The likely cause of the
false "not found" marks: both sessions carry the same date, so when the first session's transcript is audited, lines written in
the second session are checked against it. Same-day sessions happen in real use (morning and afternoon), so the audit's "only
lines dated before the current session" rule needs a session ID or a time per line, not only a date. Owner: the audit build
(`audit-design.md`).
