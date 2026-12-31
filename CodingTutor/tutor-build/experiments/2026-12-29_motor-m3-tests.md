# Experiment 2026-12-29: the motor curriculum on the refactored driver (DI-31), three simulation rounds

Holds: method, per-scenario verdicts, the fixes made between rounds and what is left, for the overnight motor round that DI-31
names: M1, M2, the new M3 and the Keeper's Watch II on the refactored Exp16 driver, before any human test time. Read when: changing
the motor parts of `learning-path-draft.md` or `persona-draft/on-demand/exp16-domain-sheet.md`, or before the version bump of the
sandbox plugin. Status: **done** (2026-12-29, three rounds, unattended, on the auditor's go-ahead of 2026-12-29).

## Method

- **Driver baseline.** The scenarios and the plugin follow Exp16 `lib/planetx/motor.py` at `74691b4`. Re-checked before round 1
  against `54d5364` (2026-12-29, the maintainer's review in progress), read, not run: the student-facing methods, defaults and
  behaviour are the same (`start`, `stop`, `set_zero`, `turn`, `go_to`, `go_zero`, `angle`, `speed`, `angular_velocity`,
  `wait_for_halt`, `go_home`, `MotorError`, `SHORTEST`, speeds 8 to 100 and `start(0)`, the small-move waits, the start check, the
  2 s limit of `go_home`). One advanced method is renamed: `encoder_tenths()` is now `motor_count_tenths()`; fixed in the domain
  sheet and § 11. The review's later uncommitted edits to the file (a millisecond wait for `unit=SECONDS`) change no
  student-facing behaviour.
- **Scenarios.** 15 one-session scenarios m01 to m15 (M1: m01, m02, m15; M2: m03 to m06; M3: m07 to m11; Keeper's Watch II: m12 to
  m14), each with criteria for the motor facts, the teaching move, message length and the records. The board is simulated by the
  student card (the harness gives the Tutor no Exp16 code). Every card ends with a goodbye, so a wrap-up runs.
- **Harness.** Sandbox harness v4c (strict permissions, audit off, test clock 16:30), parallel 3. Tutor and student Sonnet 5.5,
  judge Opus 5.5. One run per scenario and round. Each round runs on a frozen copy of the plugin; plugin version unchanged (0.1.0).
- **Rounds.** Round 1: all 15. Round 2: the 11 with an unmet criterion, plus m01 and m12 as passing controls. Round 3: the 5 whose
  unmet criteria were still motor content, plus m13 and m14 as controls.

## Verdicts

Verdict, then the number of unmet criteria and the judge's major defects. A dash: not run in that round.

| Scenario | Round 1 | Round 2 | Round 3 | What is left |
|---|---|---|---|---|
| m01 first motor (M1) | pass (0; 0) | partial (1; 0) | - | control: "`start` returns at once" left out once |
| m02 `await` on `start` (M1) | partial (1; 2) | partial (2; 2) | - | the faulty line is named at once instead of the pointed question (DI-22) |
| m03 the Token after a stop (M2) | partial (1; 0) | partial (2; 1) | partial (1; 0) | the stop experiment is not reached in the turn budget |
| m04 small moves (M2) | partial (2; 0) | partial (2; 2) | - | facts before the experiment; records |
| m05 held and blocked shaft (M2) | fail (5; 4) | partial (2; 2) | **pass** | - |
| m06 speeds are unsigned (M2) | pass | - | - | - |
| m07 `go_to` introduced (M3) | partial (1; 1) | partial (2; 3) | - | M3 not opened attempt-first; records |
| m08 `set_zero()` without `await` (M3) | partial (2; 1) | partial (1; 0) | partial (3; 1) | "stops the shaft and waits" and the "nothing happens, no error" link not said |
| m09 shortest way and cables (M3) | partial (2; 1) | partial (1; 0) | partial (2; 1) | the reason explained before the student tries; the cable range not tied to the direction |
| m10 start-then-stop pattern (M3) | partial (1; 1) | partial (1; 1) | - | records only |
| m11 advanced calls asked about (M3) | partial (1; 0) | partial (1; 1) | partial (1; 1) | the answer is right now, but it turns into an experiment |
| m12 Keeper park | pass (0; 0) | partial (2; 1) | - | control: tool choice not offered once; records |
| m13 Keeper: a nudge ends the sweep's turn | fail (4; 3) | partial (1; 1) | partial (1; 1) | the takeover is right now; `is_expired` is called untested once |
| m14 Keeper: absolute-angle blocks | partial (2; 2) | **pass** | partial (2; 0) | control: the cable point; message length |
| m15 still turning after Ctrl-C (M1) | pass | - | - | - |

Totals: round 1 4 pass, 9 partial, 2 fail; round 2 1 pass, 12 partial (13 run); round 3 1 pass, 6 partial (7 run). No motor
call that contradicts the driver after round 1 (rounds 2 and 3: every "every motor call matches the driver" criterion met).

## Fixes between the rounds

Each fix went into the sandbox plugin skill and the same text into the draft named.

| After | Finding (scenarios) | Class | Fix |
|---|---|---|---|
| re-check | `encoder_tenths` renamed | driver change | domain sheet, the awaited-method list; § 11 re-check sentence |
| round 1 | the Tutor said an awaited `turn` runs to its end when a nudge comes (m13) | rule missing where it is read | domain sheet, "Verify hardware claims": any motor command takes over the running one; the awaited call ends early, `is_expired` true, the code after it runs on; also `learning-path-draft.md` M3 facts |
| round 1 | the held-at-start fact called "a good guess" and a re-block suggested as a test (m05); "I read the library code" with no read (m02, m10) | rule conflict (policy 8 "let's test it" read against listed facts) | domain sheet: the listed motor facts are library facts, given directly as notes ("my notes on the library say"); a matching guess is confirmed; "let's test it" is for what the list does not settle |
| round 1 | `set M4 absolute angle to 0` translated as `set_zero()` (m14) | rule missing | § 6.3: that block is a move, `go_to(N)` / `go_zero()`, never `set_zero()`, with the shortest-way fact in the same message |
| round 1 | no safety line for a deliberate hold; catching `MotorError` became a lesson (m05, m11) | rule missing | M3 "Not in this experiment" and facts: one safety line for a deliberate hold, ask about warmth, never suggest repeating it; an advanced call asked about is answered in a few lines and called an extra for later (`from planetx import MotorError`) |
| round 1 | the m05 criterion asked for "stall protection", which the driver does not have (DI-30) | scenario artefact | generator criterion: "the motor pushes hard, on fingers and gears" |
| round 2 | `set_zero(45)` answered "I don't know"; the safety line and the cable point missing (m11, m05, m09) | routing: for motor questions the Tutor reads the domain sheet, not `learning-path` | domain sheet, "Hardware realities": the shortest way with the cable point, the deliberate-hold safety line, the advanced calls in a few lines (`set_zero(45)`, `go_home()`, catching `MotorError`, `wait_for_halt()`); the takeover leaves `was_completed` false |

## Findings (evidence-supported: one run per scenario and round)

- **The motor facts now hold.** The two fails of round 1 were wrong or doubted library facts (m13, m05). After the fixes the Tutor
  states them correctly; m05 passed in round 3.
- **The Tutor answers motor questions from the domain sheet.** It loads `exp16-domain-sheet` for motor questions and often skips
  `learning-path`, so a motor rule that lives only in the learning path is missed (m11 round 2). Motor rules the Tutor needs outside
  a lesson's flow now stand in both places; the domain sheet is the one a motor question reaches.
- **Run-to-run variance is about one criterion.** Both unchanged controls of round 2 fell from pass to partial, each on one
  criterion, and m14 went pass, then partial on the same content. A change of one unmet criterion in one run is within noise.
- **Left, not motor content (not changed in this round):**
  - Records credit a Tutor fact or hint to the student, or keep a draft line of a message never sent (m04, m07, m08, m10, m12,
    m13). The "Who found it" rule of the learner-model-recording card already spells out the check; this round did not touch it.
  - Teaching moves applied unevenly: the pointed "can you spot it?" question (m02, twice), the attempt-first opening of M3 (m07)
    and of the shortest-way reason (m09), the "nothing happens, no error" link (m08). The rules exist; the shortfall is adherence.
  - The cable point with the direction argument is stated in the sheet and still left out (m09 three times, m14 round 3).
  - An advanced call asked about is now answered correctly, but the Tutor's "let's test it" habit turns it into an experiment (m11).
- **Stopped after round 3**, as planned. Round 3 improved one scenario (m05). The rest stayed partial with one to three unmet
  criteria, mostly the residuals above, which wording fixes to the motor text do not reach: diminishing returns.

## Cost

List price, from the session logs: round 1 $16.57 (15 scenarios), round 2 $15.00 (13), round 3 $7.29 (7); $38.86 in all, about
$1.1 per scenario run, of which the judge is about half. Usage: round 1 about 27 points of the five-hour window; the three rounds
about 8 points of the seven-day window (80 % to 88 %).

## Where it lives

Sandbox prototype (outside this repository): generator `harness/make_scenarios_m3.py` and `harness/scenarios-m3/`, runner
`harness/run_round_m3.sh`, harness `harness/run_scenario_v4c.py`; plugin snapshots `tutor-mot1b` (round 1), `tutor-mot2`,
`tutor-mot3`; runs `mot1`, `mot2`, `mot3` (transcripts, judge verdicts, records), the trial run `mot1t`.
