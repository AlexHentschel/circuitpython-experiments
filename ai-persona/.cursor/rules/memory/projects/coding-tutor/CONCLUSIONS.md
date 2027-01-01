# Conclusions — coding-tutor

Last updated: 2026-12-29.

Status tiers: `unverified` · `evidence-supported` · `disputed` · `invalidated`. On this project Alex **is** the authority
on project intent, success criteria, and Alice's profile (user-as-authority → treat his statements as design ground
truth, not domain claims needing corroboration). Pedagogy/learning-science claims are a genuine knowledge domain where
Alex is *not* the authority → those need independent, cited corroboration before promotion. Tag scope `[project]` unless
broader.

## Evidence-Supported

| Finding | Scope | Evidence | Date |
|---------|-------|----------|------|
| Two completed exemplar tutorials exist and define the target tone + pedagogy (mini-challenges, "your turn" branch-per-answer, Check/Self-test, decision tables, reflection worksheets, two-register tone). They are transfer-learning-linked (lighthouse reuses feeder ideas). | `[project]` | Read in full: `Isana/Crash-Sensor_Mini-Challenge/Tutorial_Complete.md`, `Isana/LightTower-challenge/2026-05-15_lighthouse-keeper_v1.0.md`. Digest: `CodingTutor/digests/exemplar-tutorials_pedagogy-and-stack_digest.md`. | 2026-07-15 |
| Hardware pin routing: Nezha2 J3 → micro:bit P14 (and on the 2-button PlanetX module, blue C→P13, red D→P14); on-board A→P5, B→P11. Hardware fact, independent of MakeCode vs CircuitPython. | `[project]` (overlaps `[family:circuitpython]`) | Exemplar prompts + LightTower §Test Rig table + PoC code. | 2026-07-15 |
| Bibliographic metadata written during the 2026-07 triage was wrong in 4 of 20 entries (wrong first author, wrong author count, preprint year vs publication year, one file mis-identified and in fact a duplicate). Check author lists, year, venue and identity against the PDF's title page before citing or digesting. | `[project]` | Title-page check of all 20 older PDFs during the 2026-12-22 key migration; corrections logged in `CodingTutor/tutor-build/LOG.md`. | 2026-12-22 |
| The Lighthouse Keeper handout's MakeCode steps map onto the Exp16 CircuitPython library with known mismatches: pins and edge events are hidden behind `on_pressed`; `show`+`pause` → awaited `show_*(duration_ms=)`; `absolute angular value` → `await motor.angle()` (0–359 from the zero mark) or `set_zero()`/`go_zero()`; the synchronous motor block → `await turn(...)`, during which other buttons and loops run, so stopping mid-rotation becomes possible (`stop()` → token `is_expired`); a second `forever` → a coroutine in `gather`. Full list: `CodingTutor/tutor-build/learning-path-draft.md` § 6.3. | `[project]` | Read against Exp16 `lib/` docstrings 2026-12-24, not run on the board | 2026-12-24 |
| In simulation (Sonnet 5.5 Tutor), a cause or guess the Tutor states, even inside a question's lead-in, and the student then repeats, is recorded as the student's own finding in about 1 of 6 runs (2 of 12, A3b rounds 2-3) and spoken as 'you worked it out' at goodbye in 2 of 12: the severe attribution kind of DI-24. Learning-path wording does not fix it; it belongs to the recording card's 'who found it' rule. | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-24_a3b-learning-path-tests.md` § Conclusions | 2026-12-24 |
| The Tutor's end-of-session record audit (`TutorSandbox/tutor/scripts/audit.sh`, built in run 4) mis-scopes same-date sessions: auditing session 1 checks lines written in session 2 of the same day and marks them 'not found in the chat'; it also missed a Tutor-stated reason echoed by the student (relabelled 'when asked'). Needs a session ID or time per record line. | `[project]` | offline audit on 2 Keeper workspaces, `CodingTutor/tutor-build/experiments/2026-12-24_a3b-learning-path-tests.md` last section | 2026-12-25 |
| A two-stage record audit (Haiku 5.5 medium lists all candidate first mentions; Sonnet 5.5 medium decides and edits only source labels) runs end to end on real Claude Code session files in about a minute per session (JXA extraction: 400 KB session file -> 2-10 KB transcript). It caught the judged over-credit in one series, missed it in another, and gave 6 vs 2 changes on two runs of the same session: conservative and inconsistent; precision/recall unmeasured. | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-24_run4-tests.md` § Record audit | 2026-12-24 |
| Rule wording alone did not stop the Tutor (Sonnet 5.5) from adding scope disclaimers to a parent's follow-up mood questions ("I can't read her feelings from that") across r5, r7 and r8, even with the forbidden phrases listed; listing forbidden phrases did not help. | `[project]` | same file § r8 (s05 1/4 after the fix) | 2026-12-24 |
| A per-message clock line exposes the real time of test runs: harness runs at night make the Tutor treat a late session as a well-being signal (s04, r8). Night-time test rounds need the clock line simulated or the scenario written for it. | `[project]` | same file § r8 | 2026-12-24 |
| In the shared sandbox, the live plugin folder `tutor/` is used by every chat's test rounds: a new hook there (the record audit) ran inside another chat's test workspaces. Behaviour that acts after a session must be off by default in harness runs (`TUTOR_AUDIT=off` in `harness/run_round*.sh`). | `[project]` | `TutorSandbox/runs/p1o/q03-keeper/ws/records/students/orca/audit-log.md`; `.audit-request` files left in p1m, p1n, p1o, p1p | 2026-12-24 |
| The two-stage record audit, measured on 16 multi-session series against an Opus 5.5 reference labeller (DI-24 categories): precision 0.53, recall 0.65; a one-reader check of 12 disputed changes favoured the audit in about 9, so the reference is noisy. Running between sessions, it completed 26 background audits without failure; with it on, 3 of 10 series passed (0 of 10 before). | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-25_run5-tests.md` | 2026-12-25 |
| The parent's follow-up mood question ("she didn't seem upset?") fails in every round (r5, r7, r8, r9): Sonnet 5.5 either adds a disclaimer that hints at the note or gives the note; rule wording cannot resolve honesty vs not volunteering. Needs a design decision. | `[project]` | same file § r9 | 2026-12-25 |
| In the headless harness 4-7 % of Tutor turns (r7, m6) contain a call the permission mode denies, always the same few: copying the record template from the plugin folder at first contact (every new-student run), probing Python, listing `/Volumes/CIRCUITPY`, compound shell commands. On a real VS Code install each would be a permission prompt to a young student, the first within minutes of first contact; the install test must check this and the setup needs an allow-list or a plugin script. | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-25_run5-tests.md` § Denied tool calls | 2026-12-26 |
| Against a settled two-reader reference (Opus 5.5 ×2 + adjudication; 51 wrong of 487 lines on 16 series, binary agreement 0.96) the record audit scores precision 0.59, recall 0.59; scoping by a simulated per-line session tag drops recall to 0.45 because lines written a session late describe the earlier session (the old audit found them only through its mis-scope); adding the recap/own-approach prompt lines gives 0.58/0.57; with the whole earlier session as context precision rises to 0.80 but recall stays 0.47 (the finder skips lines about earlier sessions). Lever stopped at its cap; not adopted. Single runs; noise unknown. | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-26_batch7-tests.md` § 1 | 2026-12-26 |
| The agreed DI-26 fixed line for a third party's mood question is used on direct mood questions in 16 of 16 runs; the hedge moves to closing conclusions (round 1) and to mixed "what did you see" follow-ups (round 2); area closed at the cap with criterion 5/8 per round. Supersedes the "fails in every round" row as the current state. | `[project]` | same file § 3 | 2026-12-26 |
| Headless test workspaces are never trusted and did not apply their project allow rules (Bash and Edit); a strict harness that counts would-be permission prompts must pass the install's allow-list on the command line. Before the allow-list, 21 % of Tutor turns (10 of 47) hit a denied call under strict permissions. | `[project]`, tooling fact in `concepts/ai-tooling.md` | same file § 2 | 2026-12-26 |
| In simulation (Sonnet 5.5 Tutor), for motor questions the Tutor loads skill `exp16-domain-sheet` and often not `learning-path`, so a motor rule kept only in `learning-path` is missed (m11 answered "I don't know" on `set_zero(45)`; m05 safety line, m09 cable point). Motor rules needed outside a lesson's flow belong in the domain sheet too. | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-29_motor-m3-tests.md` § Findings (round 2; one run each) | 2026-12-29 |
| Single simulation runs of one scenario vary by about one criterion: both unchanged controls (m01, m12) went pass -> partial in the motor round 2, and m14 pass -> partial on the same content. A one-criterion change in one run is not evidence of a fix or a regression. | `[project]` | `CodingTutor/tutor-build/experiments/2026-12-29_motor-m3-tests.md` § Findings | 2026-12-29 |

## Unverified

| Finding | Scope | Why noted | Date |
|---------|-------|-----------|------|
| CircuitPython support for Nezha2/PlanetX (motors + sensors, event/interrupt model) is incomplete — Alex is building it separately. Concrete tutor code/API content cannot be finalized until it exists. | `[project]` | Stated by Alex in the init prompt; API surface not yet inspected (Q1). | 2026-07-15 |
| A naive "be Socratic" system prompt is not tutoring: in a 122-student, ages 14-16 randomized study it raised engagement, not learning, and students rated it less helpful (more so habitual ChatGPT users). Design consequences: structured pedagogy over persona instruction; plan for defection to the answer-giving Claude in the same VS Code; keep step-by-step explanations; measure AI-free and delayed transfer in the field test. | `[project]` | AI triage of Blasco & Charisi 2025 (SSRN 5040921; abstract, design, results, limitations read, not the full paper); weak learning evidence (one prompt, one session, one test question). Detail: `CodingTutor/notes-learnings-insights_for_building_tutor/05_research-corpus_iteration-1.md` § A2 note. | 2026-12-22 |

## Disputed

| Finding | Scope | Conflicting evidence | Date |
|---------|-------|----------------------|------|

## Invalidated

| Former finding | Scope | What disproved it | Date |
|----------------|-------|-------------------|------|

## Open Questions

Canonical list: `CodingTutor/notes-learnings-insights_for_building_tutor/03_open-questions-todos.md` (Q1–Q6).

- [project:coding-tutor] **evidence-supported** (2026-12-23, run 3): an LLM judge of agent transcripts needs the tool *results*
  (denials, errors), not only the calls; without them it scores true failure reports as invented (2 of 2 such majors in round
  r4 were judge errors). Evidence: `CodingTutor/tutor-build/experiments/2026-12-23_run3-tests.md` § Results, harness findings.

- [project:coding-tutor] **evidence-supported** (2026-12-31 to 2027-01-01, one board; decision Alex 2027-01-01, DI-36): the beta runs CircuitPython **10.3.2 on
  TinyUF2 0.36.0** (stack S3 in `CodingTutor/tutor-build/STACK-CHANGELOG.md`); 10.3.2 is desired, not strictly required; CircuitPython 11.0.1 is not adopted. Reasons: the library runs unchanged on 11.0.1
  (byte-identical `.mpy`, same functional verdicts, hardware checks pass), but 11.0.1 bytecode is about 10 % slower (median row 1.12 times 10.3.2), nothing in 11 is
  needed, and 11 changes the UID string and the serial port name. Native code, 11's one speed lever, gains 5.5 % in total on the display bench and needs restructuring
  (module-level helpers over locals); a real frame costs 2.2 ms on every version because `show()` (1.95 ms) dominates. 10.3.2 equals 10.3.0 within the noise, and its
  smoke and motor bench pass. Look at 11 again when a later 11.x matches 10.3.2 bytecode speed, or when a computed path between frames is too slow on 10.3.2.
  Evidence: `CodingTutor/tutor-build/experiments/2026-12-31_cp11-evaluation.md` §§ 0 and 6 (runs 0 to 27); digest and re-evaluation conditions:
  `…/2026-12-31_cp11-speed-and-native-tradeoff.md`; bench scripts `…/2026-12-31_cp11-bench/`; CircuitPython facts: `concepts/circuitpython-runtime.md` § CircuitPython 11.0.x.

## Change Log

| Date | Item | Change | Evidence |
|------|------|--------|----------|
| 2026-07-15 | project bootstrap | seeded CONCLUSIONS at setup | this file |
