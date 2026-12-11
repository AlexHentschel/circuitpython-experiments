# Staged learnings — exp16 strip `render_pattern` planning chat (2026-12-09 / 10)

Chat: Claude Code (Opus), exp16 `lib/planetx/neopixel.py`. Live persona frozen for the 2026-12 cycle (Alex); candidate at staging
time: `personas/v10/`.

## S1 — Strip `render_pattern` / `show_pattern` planned and decided, not started

- **kind**: session-log
- **target**: `projects/circuitpython-exp16-planetx/SESSION_LOG.md`, new newest-first entry above "2026-12-09 (night) — `rotate`
  allocation and modulo"; one line as the newest entry of `CONTEXT.md § Resumption point`; one row in `CONTEXT.md § Entry points`
- **scope / status**: `[project:circuitpython-exp16-planetx]`; plan, no code change
- **source**: Alex, 2026-12-09: "I'd like direct parsing as in display just adapted to the string." 2026-12-10: "Please make sure this
  is written up as a plan." Decisions: D1 "agree with Raising", D2 space/tab/CR, D3 "you can repeat that tail", D4 "`leds.WHITE` please".
- **apply** (SESSION_LOG entry):
  ```
  ## 2026-12-10 — strip `render_pattern` / `show_pattern` planned, not started

  Plan: exp16 `Notes/strip-pattern-plan.md` (tracked). Tier 1 `render_pattern(pattern, color=WHITE, *, start=0)`, Tier 2
  `show_pattern(..., duration_ms)`: the matrix's `_write_pattern_on_the_fly` with one row and no LUT; no `scroll_pattern`.
  Alex's decisions: a second line of cells raises `ValueError` before the take-over (I had recommended cutting it off, the matrix
  rule; he chose consistency with `PixelSequence`); skipped characters are space/tab/CR only; `show_pattern` repeats the
  `show_sequence` tail (no shared helper); default `leds.WHITE`. Single-row check: `pattern.strip(" \t\r\n")` then `"\n" in row`,
  exact (host-checked on all 137257 strings ≤ 6 chars over space/tab/CR/LF/#/./FF); raising mid-scan was rejected because a later
  `set_pixel` / `set_brightness` `show()` would expose the half-written buffer. Unmeasured on the board; `str.strip` returning the
  same object when unchanged is unverified on CircuitPython.
  ```
- **apply** (CONTEXT resumption line, newest first):
  ```
  **2026-12-10 — strip `render_pattern` / `show_pattern` decided, not started.** Plan: `Notes/strip-pattern-plan.md`. No code change.
  ```
- **apply** (CONTEXT entry-points row):
  ```
  | Strip pattern-string methods plan (`render_pattern` / `show_pattern`) | `…/2026-09_Exp16_…/Notes/strip-pattern-plan.md` |
  ```
- **fold-in**: folded v15 ("tracked" changed to "in the repo's `Notes/`, not gitignored": the plan file is not committed yet)

## S2 — Exp16 design plans go to a tracked `Notes/<topic>-plan.md`, not only chat or `ai-notes/`

- **kind**: monitoring
- **target**: `universal/MONITORING.md § Entries`, new entry (check first that the candidate's exp16 `CONTEXT.md § Constraints` does not
  already state where exp16 plans live; if it does, drop this entry as already covered)
- **scope / status**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`; single incident
- **source**: 2026-12-09/10, exp16. Asked for "a paln and analysis of scope and impact", I answered in chat and kept the plan in gitignored
  `ai-notes/planetx-drivers/`. Alex's next message opened with "Please make sure this is written up as a plan." I then wrote
  `Notes/strip-pattern-plan.md`, matching the existing tracked `Notes/scroll-direction-plan.md`.
- **apply** (new MONITORING entry):
  ```
  - **A requested plan stayed in chat and gitignored notes; Alex asked for it "written up as a plan"**
    - **Observation**: exp16 keeps design plans as tracked `Notes/<topic>-plan.md` (`scroll-direction-plan.md`,
      `strip-pattern-plan.md`). A plan answered only in chat plus `ai-notes/` prompted "Please make sure this is written up as a plan."
    - **Trigger**: Alex asks for a plan or a scope/impact analysis of a code change in any experiment.
    - **Action on trigger**: write the plan to that experiment's tracked `Notes/<topic>-plan.md` (self-contained, current state,
      decisions table) in the same turn and summarize it in chat; keep decision history in `ai-notes/`. On a second incident, add a
      `WORKING_STYLE.md § Workflow & Artifacts` row and remove this entry.
    - **First observed**: 2026-12-10 (exp16 strip `render_pattern`).
    - **Scope**: `[project:circuitpython-exp16-planetx]`, candidate `[user]`.
  ```
- **fold-in**: folded v15 (Constraints name `Notes/` for durable claims, not for plans: not already covered; "tracked" dropped, as in S1)

## S3 — Reinforcement: flag diminishing returns on a plan's remaining questions

- **kind**: card-change (+ evidence-note)
- **target**: `universal/WORKING_STYLE.md § Communication Style`, card *Spend human time only where it changes the deliverable; AI work
  is cheap* — Reinforcements `count +1`, Last Applied 2026-12-10; incident text into that card's evidence entry
- **scope / status**: `[user]`; stays `(experimental)` unless the candidate already promoted it
- **source**: Alex, 2026-12-10, exp16 strip `render_pattern` plan: "any other significnat questions? Track whether and when we enter the
  domain of diminishing returns and remind me of that so we don't go down rabbit holes investing time into aspects that make no
  noteworthy difference." (The same sentence is a standing prompt in exp16 `Notes/prompts.md`.)
- **apply** (evidence entry, append):
  ```
  Reinforcement (2026-12-10, exp16 strip `render_pattern` plan): asked for remaining significant questions, Alex restated the
  diminishing-returns reminder as a standing request. Applied: answered "none that change the design", listed the below-the-line
  items (board timing of `strip`, unifying `_one_row`, further docstring passes) in the plan's "Left out on purpose" section, and
  named the Stage 4 board run as the higher-value next step.
  ```
- **fold-in**: folded v15, retargeted: the reinforcement went to the card *Name diminishing returns when they set in, and tell the human* (count +1 → 2, Last Applied 2026-12-10), whose source is this exact sentence; *Spend human time…* unchanged

## S4 — Exp16 host-test traps met while implementing `render_pattern` / `show_pattern`

- **kind**: session-log (+ concept note candidate)
- **target**: `projects/circuitpython-exp16-planetx/SESSION_LOG.md` (one entry); the two traps below to the project's `CONTEXT.md` testing
  notes if it has one, else leave in the log
- **scope / status**: `[project:circuitpython-exp16-planetx]`; evidence-supported (both reproduced on the host)
- **source**: 2026-12-10, scheduled run of `Notes/strip-pattern-plan.md`
- **apply** (session-log entry):
  ```
  2026-12-10 — Implemented strip `render_pattern` / `show_pattern` per `Notes/strip-pattern-plan.md` (helpers `_single_row`,
  `PlanetXNeoPixel._write_pattern`; 14 new tests in `tests/test_planetx_drivers.py`; module/class docstrings updated). Full host suite:
  1209 passed, 1 xfailed. Not on the board yet. Two host-test traps:
  - `python -m pytest` run from the exp16 root fails with an INTERNALERROR: the project's `code.py` shadows the stdlib `code` module
    that `pdb` imports. Run the `pytest` executable instead.
  - `tests/conftest.py` stubs `adafruit_ticks.ticks_ms` to a constant 0, so `_sleep` never sees time pass. A test whose hold is longer
    than 47 ms (the poll size) spins forever. Keep test holds at or below 47 ms.
  ```
- **fold-in**: folded v16 (switchover) — was: pending. Log entry as `## 2026-12-10 (later)` above the planning entry; exp16 `CONTEXT.md` has no testing-notes section, so the traps stay in the log; derived edit: the S1 resumption line "decided, not started" replaced by the implemented state
