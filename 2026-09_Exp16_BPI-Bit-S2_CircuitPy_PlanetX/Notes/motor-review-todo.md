# Review TODO list for `lib/planetx/motor.py`

Items from the review of `lib/planetx/motor.py` that are not done yet. Remove an item when it is done. T1 to T8 were done in the first refactoring
round (work plan `Notes/motor-zero-read-fix-plan.md`); T9 and T10 are naming and comment items that the round did not take.
Related: `Notes/motor-zero-read-open-items.md` (deferred options and the revisits after the board run). TODO comments already in the code:
`grep -n TODO lib/planetx/motor.py`.

**How an item points at code.** A refactoring can shift lines and rename functions, so line numbers are left out. Each item gives several
markers; if one has gone, the others still locate it:

- **Function**: where it sits now (name at the time of writing).
- **Behavior**: what the code does, in words that survive a rename. Search for the behavior, not the name.
- **Snippet**: the exact text at the time of writing, for `grep`. It may have changed; then use the behavior.
- **Touches**: the other code that changes with it, so a fix does not stop half way.

## T9. Names of the reference-frame conversions and of `_wait_student`

- **Function**: `PlanetXSmartMotor._wait_student`, `_to_student_reference`, `_motor_angle_tenths`, `_close`, `_wait_delta`, and the field
  `_zero_offset`.
- **Behavior**: the motor counts angles from its power-on pose (the motor reference), the student's `angle()` counts from the zero mark that
  `set_zero()` set (the student reference). Several methods convert between the two or compare values in one of them.
- **Snippet**: `async def _wait_student(self, token: Token, target: int)` (polls until the shaft is close to `target`),
  `def _to_student_reference(self, motor: int)`, `def _to_motor_reference(self, student: int)`.
- **Why (Alex)**: `_wait_student` is ambiguous (the code does not wait for the student). The reference-frame names are confusing across the
  methods, and longer names must be avoided.
- **Proposal, to be confirmed**:
  - Name each wait by the event it waits for: `_wait_student` → `_wait_arrived(token, target)` (the shaft is at the target; the target is a
    student angle, stated in the docstring), `_wait_delta` → `_wait_turned(token, start, amount, direction)`. `_wait_seconds` stays.
  - Name the conversion by result and source, `_student_from_motor(motor)`: the order matches the formula `σ = f(α)` of the file's top comment, and
    "reference" drops out. (The opposite conversion `_to_motor_reference` is gone; `go_to` and `set_zero` add `_zero_offset` themselves.)
  - Use only the two words `motor` and `student` for the frames, in method names, parameters and comments. `_motor_angle_tenths` and
    `_zero_offset` already fit.
- **Touches**: all callers inside `lib/planetx/motor.py` (`angle`, `_wait_*`), the comments that quote the names, and tests that call the private
  names (search `tests/`).

## T10. Introduce "motor reference frame", "student reference frame" and "home" as three separate concepts

- **Function**: the comment block at the top of `lib/planetx/motor.py` that starts `Internally we work in UNITS of TENTHS of a DEGREE`; also
  the class docstring of `PlanetXSmartMotor` and `PlanetXSmartMotor.encoder_tenths`.
- **Behavior**: the block explains how the motor's own angle count relates to the student's angle, and where `go_home()` fits.
- **Snippet**: `The motor has its own zero point (count 0). After power-on it is the position the shaft had then.` followed in the same
  bullet by the sentence on `go_home()` and the home. Similar wording: `The zero mark is initially the position the shaft has when the motor is
  powered on` (class docstring) and `The zero of this count is the pose the shaft had when the motor was powered on` (`encoder_tenths`).
- **Check (Alex's question)**: is "After power-on it is the position the shaft had then" correct? Facts, from the board runs the comment itself
  cites (hardware note C15): the count is 0 at the pose the shaft had when the Nezha was switched on, whatever that pose, and this holds until the
  first zero command (`go_home`). So the sentence is right for that case, but it is misleading in four ways:
  1. "power-on" means a power cycle of the Nezha. A restart of only the BPI-Bit-S2 keeps the count (said further down in the same block, not here).
  2. "until the first `go_home()`" is missing. After it, count 0 is the home, so the motor's "own zero point" is not a fixed place; it
     moves with that command.
  3. It sits in one bullet with the home and so blurs two different things: count 0 can be anywhere and changes, the home is a pose built into
     the motor that never changes and survives power cycles (different for each motor).
  4. The diagram shows only a "motor zero point" and a "student zero point"; the home is not in it, and "zero point / zero mark / zero of
     this count" name three different things in the three places above.
- **Todo (Alex)**: open the block with three independent concepts, each with a one-sentence definition, then the existing detail:
  - **Motor reference frame**: the motor's angle count. Count 0 is the pose at Nezha power-on, until `go_home()` makes it the home.
  - **Home position**: a pose fixed inside each motor, the same after a power cycle; the target of `go_home()`.
  - **Student reference frame**: the zero mark of `angle()`. Its place in the motor frame is `_zero_offset`; `set_zero()` moves it. `go_home()` keeps
    it at the same pose of the shaft (the home moves in the student's frame instead, `home_position()`).
  Put the home into the diagram. Use the three terms only in these senses in the class docstring and in `encoder_tenths`, and name the
  Nezha (not "the motor" or "the board") where a power cycle is meant.
- **Order**: comment and docstring text only. Do it together with T9, which uses the same two frame names.

## Order and dependencies

- T9 and T10 are independent of the rest; do them together, they use the same two frame names.
- The board run of the refactored library (`code_stage4c.py` E0 to E9, then `code_stage4e.py`) does not depend on them.
