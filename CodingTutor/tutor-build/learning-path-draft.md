# Learning path for Exp16: onboarding corpus, adaptive order, the Lighthouse Keeper challenge (draft)

Holds: the Tutor's learning path for the Exp16 robot stack: a corpus of small onboarding mini-experiments by library group, a
default order, where synchronous code gives way to asynchronous code, the Lighthouse Keeper challenge in CircuitPython, a concept map, and
the auditor's choices. Status: **proposal** (2026-12-23, `PLAN-next.md` A3), for the auditor's review; the auditor's decisions on
its open choices (DI-21) and feedback on them (DI-22, DI-24) are worked in; the rest is not agreed. Design ground truth:
`DESIGN-INPUTS.md` DI-20, DI-21, DI-22 and DI-24 (with DI-11, DI-12, DI-14, DI-17, DI-18, DI-19). Read when: reviewing or
changing what the Tutor offers a student to learn next, or building the Tutor's learning-path skill.

Sources: the Exp16 library and its stage scripts [Exp16] (every call below checked against `lib/` at the state of 2026-12-23,
read, not run, unless the Exp16 `README.md` reports a board run); the two exemplar tutorials [Exemplar-Lighthouse] and
[Exemplar-Feeder] and their digest (`../digests/exemplar-tutorials_pedagogy-and-stack_digest.md`); the vendor tutorial the
Lighthouse builds on [EF-Lighthouse]; the persona-draft cards on sequencing, motivation, the help ladder and the blocks-to-text
bridge (`persona-draft/on-demand/`), with their research keys [Sinha-Kapur-2021], [Loibl-etal-2017], [Lee-etal-2011],
[Sentance-etal-2019] and [Weintrop-Wilensky-2019]. Full references: `../REFERENCES.md`.

Markers: **[A-n]** an assumption (listed in § 9 with what would invalidate it); decided and open choices: § 10;
`unverified` a library behaviour read in the code but not run on the board.

---

## 1. Shape of the path (top-down)

```
fixed start                                       adaptive part (the student picks; default order behind it)
R0 ready the board ─▶ O0 hello-world ─▶ O1 first own file ─▶ [what next?] ─▶ corpus experiments (§ 3) ─▶ Lighthouse Keeper (§ 6)
   (supervisor at the     (no code)       (modify, file list)   1-3 suggestions   sync, then async from the     the handout in
    first flash)                                                buttons strongly   first button or scroll (§ 5)   CircuitPython;
                                                                suggested          PlanetX buttons first          async patterns
                                                                                                                  are the goal
```

- **Onboarding goal:** the student knows what each Exp16 library group does and its usage pattern (immediate vs awaited calls,
  handlers and `run()`, ports), not every method (DI-20). Each mini-experiment is completable in one sitting, for a sense of
  progress.
- **Students:** basic Python and some object-oriented programming, MakeCode experience with the same robot hardware; early
  testers took six PixelPad Python courses, but the Python and MakeCode work may not be recent: rusty, not new (DI-20). So: no
  Python basics course; refresh by use, and name the MakeCode block beside the Python construct (`blocks-to-text-bridge.md`;
  blocks experience gave no head start after an unbridged move to text, [Weintrop-Wilensky-2019]).
- **Within an experiment:** the given program is "not mine" (the Tutor shows a working program, the student predicts, runs,
  changes it: PRIMM, `dialogue-moves.md`), and the play-around is "mine" (the student builds something new with it)
  ([Lee-etal-2011] p. 4; [Sentance-etal-2019] pp. 20–21: many students stall at modifying, so the play-around is an explicit,
  small next step).
- **What the Tutor may write (tutoring contract):** the hello-world (O0), given programs that show a construct, wiring and
  set-up lines, translations of single MakeCode blocks (a whole handler only as a fallback, § 6.2), the class boilerplate of the
  Lighthouse Keeper, minimal first and expanded on demand (§ 6), a wrapper's skeleton with a few method stubs on request (M1),
  and tests of its own that stay out of the student's code (§ 6.6). It never writes the student's version of an experiment's
  task or play-around, and never the Lighthouse logic.

## 2. Wiring and set-up the corpus assumes

| Module | Port | Constructor (checked in `lib/`) |
|---|---|---|
| 5×5 LED matrix (on the board) | built in | `import display`, then `matrix = display.OnboardLedMatrix()` (the one ready `Display`); icons `from display import Emojis, Arrows` |
| Buttons A, B (on the board) | built in | `from buttons import OnboardButtons`; `OnboardButtons()` |
| PlanetX button module C (blue), D (red) | J3 | `from planetx import Nezha2, PlanetXButtonSensor`; `PlanetXButtonSensor(port=Nezha2.J3)` |
| PlanetX light sensor | J1 (J1 or J2 only: analog) | `PlanetXLightSensor(port=Nezha2.J1)` |
| PlanetX rainbow LED ring (8 LEDs) | J2 | `RainbowRing(port=Nezha2.J2)` |
| PlanetX crash sensor | J4 (not J3: it shares the button module's wire) | `PlanetXCrashSensor(port=Nezha2.J4)` |
| PlanetX smart motor | M4 (as in the Lighthouse) | `PlanetXSmartMotor(port=Nezha2.M4)`; directions `CLOCKWISE`, `COUNTERCLOCKWISE` from `planetx` |
| Colours | — | `import leds`; `leds.RED`, `leds.GREEN`, `leds.BLUE`, … (YELLOW and ORANGE look off on this board: `code.py` notes) |

The same port layout as the Exp16 stage scripts (`code_stage4.py`: light J1, ring J2, motor M4; buttons J3), so the Exp16 board
runs carry over. [A-1] the student's kit holds these modules (the Ocean kit of the Lighthouse has motor, light sensor, ring and
button module; the crash sensor comes from the feeder kit). [A-2] the student prepares the board in R0, with a supervisor around
for the first flash (DI-21, DI-22): the recommended CircuitPython version (10.3.2 today, set in one place, § 11) and the Exp16
`lib/` with the vendored `asyncio` on the CIRCUITPY drive. [A-3] the student copies files with a tool that reads a file
list `cpfiles.txt` (the CircuitPython Sync extension's manifest, `.vscode/cpfiles.txt`, as in Exp16); where that file lives in
the student's workspace is part of the install (M5): the Tutor looks for it (Glob) rather than assuming a path.

**The board in daily work (DI-22).**
- **The board holds copies.** The student develops on the computer and copies to the board, so every file on the board should be
  a copy of one on the computer. Wiping, updating or overwriting the board is therefore not a destructive operation, but the Tutor
  checks first: a board file with no copy on the computer (for example a `code.py` edited on the drive) is copied back, or the
  student says it may go. Destructive operations, with the grant they need (policy 10), concern the files on the computer.
- **Deploying is the student's call.** Every copy to the board needs the student's go-ahead. Exception, read narrowly: a standing
  go-ahead the student gave for a named routine copy, when asking each time would get in the way of the work; never a silent
  write.
- **The Tutor's own board access is rare** (DI-22): reading the drive or capturing the serial output at most every 5 to 15
  minutes, more often only while the student is chasing a problem with it. The default check is the student's own run: they
  copy, watch the robot, and paste what the console shows. The Tutor never opens the serial port while the student's console is
  connected (two programs on one port split the output, so lines go missing on the student's side); if it needs a capture, it asks
  the student to close their console first, takes a short read-only capture, and says when it is done.
- **Hardware oddities are normal** for this kind of kit; a few reconnects are no problem. The reconnect routine: switch the Nezha off
  and unplug the board's USB cable at the hub; wait two seconds; switch the Nezha on, then plug the USB cable back in (the Nezha
  powers the board first, as in an autonomous robot). After a Nezha power cycle the motor's angle counts from the new power-on
  pose ([Exp16] motor notes).
- **A start-up wait** in the student's program gives time to connect the console before anything happens: a fixed 5 seconds at
  the top, or a wait for a button press up to a limit [A-9]. It is a habit from O0 on: every given program starts with
  `time.sleep(5)` and a short comment. In an async program it stands before `asyncio.run(main())`, the one place where
  `time.sleep` is fine, because nothing else runs yet. Ctrl-D in the console also restarts the program and shows its output from
  the start (W1). A restart with the board's buttons is another way in (`unverified`
  which button does what on this board: the CircuitPython board page [CP-BPI-Bit-S2]).

## 3. The onboarding corpus

One card per mini-experiment. Fields: goal, library group, concept (the one new thing; recipe per
`sequencing-new-concepts.md`: fact, construct or concept), sync or async, what the student does, check (by behaviour, not
self-report: `evaluation-and-audit.md`), play-around with rising difficulty (offered, never required), and where the expected
answers go. **Expected answers** live with the tutorial, not in the Tutor core and not in the learner model: this corpus is one
tutorial module, separate from both, so other tutorials can ship with the Tutor or be added later (DI-21; § 11). When the Tutor
plans an experiment for a student, it copies the expected answer and its planned checks into its working notes,
`tutor-notes/<nickname>/plan.md`, under the experiment's ID (DI-14, DI-17).

**Group walk-throughs.** Before a group's first experiment the Tutor gives its walk-through in two or three sentences (what the
group does and its usage pattern), then the given program. Facts from `lib/` docstrings:

| Group | Walk-through (usage pattern) | Experiments |
|---|---|---|
| Display (5×5 matrix) | `render_*` draws at once and stays; `show_*` draws, waits `duration_ms`, wipes; `scroll_*` moves text left; the verb tells whether to `await` | O0, O1, D1 |
| PlanetX button module C, D | you write a handler function and register it with `on_pressed` / `on_released`; handlers run only while `await buttons.run()` runs; the module sits on a port: `PlanetXButtonSensor(port=Nezha2.J3)` | B1 |
| On-board buttons A, B | the same pattern on the board's own buttons, `OnboardButtons()`; one object per module, all run together with `gather` | B2 |
| LEDs and the LED ring | the display's verbs for a strip: `fill`, `set_pixel`, `render_pattern` at once; `show_*`, `scroll_*` awaited; pixel 0 next to the cable | L1 |
| Light and crash sensors | the light sensor gives a number on request (`lux()`, J1 or J2 only); the crash sensor is a button with handlers | S1, C1 |
| Motors | `start` / `stop` at once (speed 8–100 percent, direction separate); `turn`, `go_to`, `set_zero` awaited, other tasks run meanwhile, a `Token` reports how it ended | M1, M2, M3 |
| Ports | J1, J2 analog and digital; J3, J4 digital; M1–M4 motors; the IIC ports are one shared bus | P1, folded in |

### R0 Ready the board (fixed start; the student does it, the supervisor nearby the first time)
- **Goal:** the board runs the recommended CircuitPython version (10.3.2 today; desired, not strictly required; § 11) and has the
  Exp16 libraries, prepared by the student (DI-21, DI-22).
- **Group:** workflow, tools. **Concept:** facts (explain directly; `tools-and-environment.md`). **No code.**
- **The student does, one step per message:** plugs the board in; opens the CIRCUITPY drive and reads the first line of
  `boot_out.txt` (it names the CircuitPython version); if the drive is missing, or the version is older than the recommended one,
  flashes the recommended version from the board page [CP-BPI-Bit-S2] (a BOOT drive and a UF2 file; the Exp16 `README.md`,
  § Deploy); a newer version may work and is the student's call, noted in `profile.md`;
  copies the Exp16 `lib/` folder from the public repository onto `CIRCUITPY/lib/` (the Exp16 script `sync_lib_to_board.py`, or a
  plain copy; never cancel a copy mid-flight [Exp16]).
- **Supervisor:** for the first flash, the Tutor asks the student to fetch the supervisor before starting. Once the student has
  done the workflow a few times, they flash and copy on their own (DI-22: self-directed work); the Tutor checks the learner model
  for earlier flashes before asking. The board holds only copies, so wiping or overwriting it is not destructive (§ 2, "The board
  in daily work"); the Tutor still checks that nothing on the drive lacks a copy on the computer, and the student says go.
- **Check:** `boot_out.txt` names the version; `CIRCUITPY/lib/` holds `display`, `planetx`, `asyncio`, `buttons.py`, `leds.py`; O0
  then tests the rest.
- **Then:** O0.

### O0 Hello, robot (fixed start; no code by the student)
- **Goal:** the student sees the whole workflow work once: a file in their code folder → the file list → the board → the
  display and the serial console.
- **Group:** display (immediate call), workflow. **Concept:** workflow facts (explain directly). **Sync.**
- **The Tutor provides** `hello.py` in the student's agreed code folder (asks before writing, policy 10):
  ```python
  import time
  import display
  import leds
  from display import Emojis

  matrix = display.OnboardLedMatrix()

  time.sleep(5)  # time to connect the serial console
  matrix.render_icon(Emojis.HAPPY, leds.GREEN)
  print("Hello from the robot!")
  while True:
      time.sleep(1)
  ```
  The face appears about five seconds after the copy (the start-up wait, § 2). The `while` loop keeps the program running, so the picture stays up and the console shows a running program [A-4: without
  the loop, whether the LEDs stay lit after `code.py` ends is `unverified`].
- **The student does:** makes `hello.py -> /code.py` the one active line of `cpfiles.txt` (the Tutor shows the line, as its own
  step), copies to the board, and reports what
  the display shows. The serial console is its own step: which tool they use to see it (`tools-and-environment.md`), then
  whether the line appeared (W1 covers the console in full when the student has no console yet).
- **Check:** the face is on the matrix; the console shows `Hello from the robot!`; the student can say which file the board runs
  (`code.py` on the drive) and where their own copy lives (the code folder). One question per message, not a quiz; an answer to
  the Tutor's question is recorded as answered when asked, not as said unprompted.
- **Play-around:** none; O1 is the first change.
- **Then:** O1 at once (part of the fixed start, not a menu option), or the preference question (§ 4) if the session must end.

### O1 My first own file (fixed start; the student modifies code)
- **Goal:** the student changes code themselves and controls which file runs.
- **Group:** display (`render_icon`, `render_number`, `render_string`), workflow. **Concept:** construct (PRIMM on `hello.py`).
  **Sync.**
- **The student does:** creates `first.py` next to `hello.py` (copying `hello.py` is fine: that is the "modify" step), changes the
  icon, the colour and the printed text; in `cpfiles.txt` comments out the `hello.py -> /code.py` line and adds
  `first.py -> /code.py`; copies; reports.
- **Facts to give when needed (directly):** exactly one active `… -> /code.py` line; never a comment after an active line (a
  trailing `# note` becomes part of the board file name, so the old `code.py` stays: the Exp16 manifest's own warning); icon names
  are attributes of `Emojis` (`Emojis.HEART`, `Emojis.DUCK`; 40 names in `lib/display/icons.py`).
- **Check:** the board shows the student's icon and the console their text; the student predicts what the board runs if both
  lines are active, or none (then checks one of them, if curious).
- **Play-around (rising):** (1) show a number with `matrix.render_number(7)`; (2) a heartbeat: two icons in turn in the
  `while` loop with `time.sleep(0.5)` (`Emojis.HEART`, `Emojis.SMALL_HEART`); (3) a countdown 9 … 0 with a `for` loop and
  `render_number`. Expected answers → working notes.
- **Then:** the preference question (§ 4).

### W1 The serial console and the copy workflow (folded into O0 and O1; its own experiment when the student needs it)
- **Goal:** the student sees `print` output and errors, restarts the program, gets the console back after a reconnect, and copies
  code and libraries on their own (DI-22).
- **Group:** workflow, tools. **Concept:** facts (explain directly, one step per message; `tools-and-environment.md`). **No new
  code.**
- **The console, facts:** it shows what the board prints from the moment it is connected; Ctrl-C stops the program, Ctrl-D
  restarts it, so its output appears from the start; the start-up wait (§ 2) helps after a power cycle. Tools: the editor's serial
  monitor, the Exp16 workspace's "Serial Monitor (miniterm)" task (needs `pyserial` in a Python environment: an install, so DI-17
  first), or, on macOS without an install, `screen /dev/tty.usbmodem… 115200` in a terminal, left with Ctrl-A then K (`unverified`
  with the students' set-up). Only one program can read the port: "port busy" or a silent console means another one holds it.
- **The copy workflow, facts:** the file list `cpfiles.txt` says which file becomes which board file; the CircuitPython Sync
  extension copies files and libraries from it; the Exp16 scripts `sync_files_to_board.py` (copies only the files the list names,
  skips unchanged ones, refuses a drive without `boot_out.txt`) and `sync_lib_to_board.py` (the `lib/` tree, without host-only
  files) need only a plain `python3` [Exp16]. Every copy is the student's action or has their go-ahead (§ 2).
- **The student does:** connects the console, presses Ctrl-D and reads the first line; disconnects and reconnects once with the
  routine of § 2; copies one changed file with the tool they chose.
- **Check:** the student restarts the program from the console and says what Ctrl-C and Ctrl-D do; after a reconnect the console
  works again.
- **Play-around:** print the value of a loop counter every second and stop it with Ctrl-C.

### B1 PlanetX buttons C and D (strongly suggested third; **the switch to async**, step 1 of § 5)
- **Goal:** a minimal interactive program: pressing a button on the robot kit changes the display. PlanetX buttons first, because
  the module gives better haptic feedback and makes the student handle the kit itself (plug, port, cable) (DI-21).
- **Group:** PlanetX button sensor, ports. **Concept:** construct (event handler; `run()`; `asyncio.run(main())`), PRIMM; fact
  (the module's port, `Nezha2.J3`). **Async** (the button library has no synchronous read: `lib/buttons.py`).
- **Given program (the Tutor shows it; MakeCode counterpart `on event from P13 … EVT_FALL`):**
  ```python
  import asyncio
  import time
  import display
  from display import Arrows
  from planetx import Nezha2, PlanetXButtonSensor

  matrix = display.OnboardLedMatrix()

  def on_c():
      matrix.render_arrow(Arrows.WEST)

  def on_d():
      matrix.render_arrow(Arrows.EAST)

  async def main():
      buttons = PlanetXButtonSensor(port=Nezha2.J3)
      buttons.button_c.on_pressed(on_c)
      buttons.button_d.on_pressed(on_d)
      await buttons.run()

  time.sleep(5)  # time to connect the serial console; nothing else runs yet
  asyncio.run(main())
  ```
- **The student does:** plugs the module into J3, predicts what each press shows, runs it, then changes it (a release handler with
  `on_released`, other icons).
- **Check (predict, then run if wanted):** "what happens if the last line is missing?" (nothing runs: the handlers fire only while
  `run()` is awaited); "what if `on_c` calls `time.sleep(2)`?" (the whole program waits; the other button does nothing meanwhile:
  `lib/buttons.py` docstring); "what if the module is in J4?" (the code still names J3: no reaction, no error).
- **Play-around (rising):** (1) C shows one icon, D clears (`matrix.clear()`); (2) count presses of C and show the count
  with `render_number`: this needs a value kept between presses (a concept: offer a short attempt first,
  `sequencing-new-concepts.md`; the `global` fact comes when the student meets the error, `exp16-domain-sheet.md`); (3) C counts
  up, D counts down, never below 0.

### B2 On-board buttons A and B, beside C and D (suggested fourth)
- **Goal:** four buttons; two button objects running together; the student decides what the buttons do.
- **Group:** on-board buttons. **Concept:** construct (`asyncio.gather`), the same handler pattern on a second object. **Async**,
  step 3 of § 5 (two things at once) in its smallest form.
- **Basic instructions (DI-21):** `from buttons import OnboardButtons`; `buttons_ab = OnboardButtons()`; handlers with
  `buttons_ab.button_a.on_pressed(...)` and `button_b`; both objects run with
  `await asyncio.gather(buttons_cd.run(), buttons_ab.run())` (the pattern of the `lib/planetx/button.py` docstring; the Tutor
  gives the `gather` line as a fact and asks what it does). What A and B do is the student's idea; the Tutor asks, it does not
  propose one unless asked.
- **Check:** all four buttons react; the student explains why `await buttons_cd.run()` followed by `await buttons_ab.run()`
  would leave A and B dead (the first never returns).
- **Play-around (rising):** (1) A and B choose a colour that C's icon then uses; (2) a two-button "lock": the icon changes only if
  C was pressed before D (state between presses, attempt first); (3) the MakeCode-style trace from the Lighthouse, `letter → icon`,
  on each press, which needs step 2 of § 5 (D1).

### D1 Awaited display: show and scroll (async step 2 of § 5)
- **Goal:** the difference between an immediate and an awaited call; the program does not freeze while text scrolls.
- **Group:** display. **Concept:** construct (`async def` handler, `await`, `Token`), PRIMM with a contrasting pair
  (`sequencing-new-concepts.md`, contrasting cases that differ in one feature, [Loibl-etal-2017]).
- **Given program:** B1 with `on_c` made `async def on_c():` and its body
  `await matrix.scroll_string("HELLO")`; D unchanged (`render_arrow`).
- **The student does:** predicts what D does while C's text scrolls (D's arrow takes the display, and the scroll stops without an
  error: the display contract in `lib/display/core.py`), runs it, then changes `scroll_string` to
  `show_string("A", duration_ms=1000)`.
- **Check:** the contrast pair: the same handler with and without `await` (without: nothing appears and no error, because the call
  only makes a coroutine; `blocks-to-text-bridge.md`); the student says which one works and why, in their words.
- **Facts on request:** every `show_*` needs `duration_ms=` by name (a missing one raises `TypeError`); `hold(1000)` keeps the
  current picture; the awaited calls return a `Token` with `was_completed` and `is_expired`.
- **Play-around (rising):** (1) C scrolls the student's name, D scrolls a number with `scroll_number`; (2) C shows `"C"` for one
  second and then an icon for one second (two awaited calls in a row); (3) print the Token's `was_completed` after the scroll,
  and press D during a scroll to make it `False`.

### L1 The LED ring (sync entry, then async)
- **Goal:** a second LED device with the same verb pattern as the display.
- **Group:** LEDs and LED ring. **Concept:** facts (pixel index, colour tuples, `hsl`) and construct (the same immediate /
  awaited split as the display). **Sync first; async from step (3) of the play-around.**
- **Given program:** `ring = RainbowRing(port=Nezha2.J2)`, `ring.fill(leds.BLUE)`, `time.sleep(1)`, `ring.set_pixel(0, leds.RED)`,
  `time.sleep(1)`, `ring.clear()` (the `lib/planetx/neopixel.py` docstring pattern; pixel 0 sits next to the cable, the ring goes
  clockwise).
- **The student does:** predicts which LED lights red, runs it, changes it.
- **Check:** the student lights the pixel opposite the cable (index 4) without trying every index.
- **Play-around (rising):** (1) a "chaser": one lit pixel moved round with `set_pixel` or `ring.rotate(1)` in a loop with
  `time.sleep(0.1)`; (2) a rainbow with `hsl(hue, 100, 50)` for hue 0, 45, 90, …; (3) (async) the same chaser with
  `await ring.scroll_rotate(PixelSequence("#.......", leds.BLUE), steps=16)` inside `async def main()`, then a button that stops it
  (any pixel-changing call takes over the ring).

### S1 The light sensor (sync entry; the light-to-LED experiment is async)
- **Goal:** read a sensor, turn a number into a decision.
- **Group:** light and crash sensors. **Concept:** fact (lux, `lux()` is immediate), then concept (a threshold, and two thresholds
  so the decision does not flicker). **Sync first.**
- **Given program:** `light = PlanetXLightSensor(port=Nezha2.J1)` and a loop that prints `light.lux()` every half second
  (`time.sleep(0.5)`); for a student past the async switch, the same loop inside `async def main()` with
  `await asyncio.sleep(0.5)` (§ 5: after the switch, new programs start in the async shape).
- **The student does:** covers the sensor, shines a torch, reads the console; notes the numbers for "dark" and "bright" in their
  room.
- **Check:** the student predicts the reading under a hand and in the room, then checks.
- **Play-around (rising):** (1) show the reading on the matrix with `render_number` (it is wider than the display: what do they
  see?) or a dark/bright icon; (2) **light to LEDs** (DI-20's example; the student decides whether and how; if they want it but
  are unsure, the Tutor proposes a set-up by its effect only, preferring one that leaves a real decision: more ring LEDs lit the
  darker it is, or the colour moving from blue to red with the light; the logic stays theirs, help on it starts at the ladder's
  lowest rung, and no fill-in-the-blanks frame such as "if ___ then ___ otherwise ___", which is the algorithm's structure): sync with `time.sleep` first, async once it shares the program with buttons (step 4 of § 5: a loop with
  `await asyncio.sleep(0.2)` inside `async def`, run by `gather` beside the buttons); (3) a dark/bright switch that does not
  flicker near the limit. The light-sensor docstring holds a worked two-limit solution (`lib/planetx/light.py`): it is solution
  material for (3) (`help-ladder-and-leakage.md`), not a hint to give.
- **Facts:** the sensor needs J1 or J2 (J3 or J4 raises `ValueError` with that message); `average_lux()` is awaited.

### C1 The crash sensor (light preparation; fleshed out on demand, DI-22)
- **Goal:** a sensor that behaves like a button. Not a focus: offered when the student wants to use it (the module is at hand;
  it may be known from the MakeCode feeder tutorial [Exemplar-Feeder]); the Tutor then works out the play-around with them.
- **Group:** light and crash sensors. **Concept:** transfer of B1 to a new device (Make step). **Async.**
- **The student does:** with `PlanetXCrashSensor(port=Nezha2.J4)`, `crash.on_pressed(...)` and `await crash.run()` (the
  `lib/planetx/crash.py` pattern; the Tutor gives the constructor and asks the student to write the rest from B1).
- **Check:** written with at most one hint; the student names what is the same as B1.
- **Play-around (rising):** (1) a hit counter on the matrix; (2) a hit flashes the ring red for half a second
  (`await ring.show_pattern("########", leds.RED, duration_ms=500)`); (3) combine with C/D: a "reset" button for the counter.

### M1 The motor: start and stop (sync entry)
- **Goal:** move the motor safely; speed and direction as two separate arguments.
- **Group:** motors. **Concept:** facts (speed 8–100 percent, below 8, also 0, raises `ValueError`; stop with `stop()`; direction `CLOCKWISE` /
  `COUNTERCLOCKWISE`; a negative speed raises `ValueError`). **Sync.**
- **Given program:** `motor = PlanetXSmartMotor(port=Nezha2.M4)`, `motor.start(30, CLOCKWISE)`, `time.sleep(2)`, `motor.stop()`.
- **Safety facts first:** keep fingers and cables clear of the turning part. The motor is strong (it has bent Lego parts) and
  repeated forced stalls may damage it, so the Tutor never proposes holding or blocking the shaft; a student who wants to try it
  a few times may, with one line of care (domain sheet, the held-shaft bullet; `wellbeing-and-safety.md` for physical hazards).
  Stopping the program (Ctrl-C, a restart) does not stop a motor
  that was started; `motor.stop()` does, and so does creating the motor object, which stops it first (`lib/planetx/motor.py`).
- **A motor inside a build (the lighthouse; DI-22):** a build turns only within a limited range before its cables are stressed.
  Experiments run first on a second motor beside the build, with a short arm on it, to see each motion before the build makes it;
  every motor test stays on the rig until the handout's Reattach section, also after the direction is fixed.
  Where the load sits on the back of the motor (red disc facing down), clockwise and counterclockwise may look inverted: the
  student checks the direction carefully on the rig. Options when it is inverted, listed together in one short message before any
  question, for the student to pick (also when the rig turns the right way but the build's motor sits red disc down: the Tutor
  names the three once, for the mast): swap the direction in the student's own call; mount the motor the other way round (red disc up towards the load); or a small Python wrapper. For the wrapper, if the student is interested, the Tutor explains the idea with
  a short example in the student's own context and may set up a few methods for them to implement (a subset: the motor class has
  many public methods). Two facts with it: the editor's help then shows the wrapper's names and docstrings, not the library's
  (`unverified` in the students' VS Code set-up); the wrapper's file goes into `cpfiles.txt` too, so it reaches the board. A good
  wrapper could become part of the library: the Tutor encourages the student to tell the library's developer.
- **Check:** the student predicts what happens without the `time.sleep` (start and stop at once: the motor barely moves).
- **Play-around (rising):** (1) forth and back; (2) a slow and a fast run; (3) A starts, B stops (back to async, B1 pattern).

### M2 The motor: turn by an amount, and the Token (async)
- **Goal:** an awaited move; other tasks keep running while it waits; the counterpart of MakeCode's synchronous motor block.
- **Group:** motors. **Concept:** construct (`await motor.turn(...)`, `Token`). **Async.**
- **Given program:** `token = await motor.turn(240, CLOCKWISE, speed=50)` then `print(token.was_completed)`, inside
  `async def main()`.
- **The student does:** predicts the printed value, runs it; adds a button that calls `motor.stop()` during the turn and predicts
  the printed value then (a stop ends the waiting `turn` and its token's `is_expired` becomes true: the `stop` docstring; the
  shaft coasts on about 10 degrees at speed 30).
- **Check:** the student explains in their words why the buttons still work during `await motor.turn(...)` but not during
  `time.sleep(2)`.
- **Facts on request:** `await motor.angle()` reads the angle, 0 to 359 degrees from the zero mark (the mark itself is M3). Known
  traps (domain sheet): a `turn` returns when the shaft is within 3 degrees of its end (the motor is accurate to about 3 degrees);
  a move of 2 to 5 degrees returns once half of it is covered, and a move of 1 degree returns at once and about 1 time in 10 does
  not turn; `turn(0, …)` completes at once; a shaft held from the start raises `MotorError` after half a second, one blocked
  mid-move: if it stands still within 10 degrees of the target (or half the move, if that is less), the move counts as done and the call returns; farther away, after half a second the library stops the motor and raises `MotorError` ("stopped … degrees from its target: is the shaft held or blocked?"); a touch shorter than half a second does not end the move. Holding or blocking the shaft:
  as in M3.
- **Play-around (rising):** (1) A and B turn 10 degrees each way (the Lighthouse nudge, outside the project); (2) a sweep of
  240 degrees out and back, repeated three times; (3) a sweep that a button stops at the end of the current sweep (state between
  events plus an awaited loop: the bridge to the Lighthouse, so it is offered only to students not doing the Keeper challenge, or after it).

### M3 The motor: go to an angle, and the zero mark (async)
- **Goal:** move to a position instead of by an amount, measured from a zero mark the student sets (DI-31: `go_to` and
  `set_zero()` are fundamental; the Keeper's park position needs them).
- **Group:** motors. **Concept:** concept (a position measured from a mark vs an amount moved; a short attempt first: "the arm
  should point at the door whatever it did before: is `turn` enough?"), then construct (`await motor.set_zero()`,
  `await motor.go_to(angle)`). **Async.**
- **Given program:** inside `async def main()`: `await motor.set_zero()`, `await motor.turn(90, CLOCKWISE, speed=50)`,
  `print(await motor.angle())`, `await motor.go_to(0)`, `print(await motor.angle())`.
- **The student does:** predicts both printed values (about 90 and about 0: the motor is accurate to about 3 degrees), runs it;
  then predicts which way `await motor.go_to(270)` turns from 0 (the shortest way: 90 degrees counterclockwise), and what
  `await motor.go_to(270, CLOCKWISE)` does instead.
- **Check:** the student predicts the difference between `turn(90, …)` called twice and `go_to(90)` called twice (the arm ends at
  180 degrees, or stays at 90).
- **Facts:** `await motor.set_zero()` stops a turning shaft, waits until it stands still and makes that pose 0; `angle()` counts
  from it. Without the `await` the mark stays where it was, with no error. `await motor.go_to(angle)` turns to `angle` (0 to 359
  from the mark) the shortest way, or the way `CLOCKWISE` / `COUNTERCLOCKWISE` forces (then up to almost a full turn); a shaft
  within half a degree of `angle` does not turn. `await motor.go_zero()` is `go_to(0)`. Both return a Token, as `turn` does. After
  more than 180 degrees the shortest way goes on round, not back, maybe through the range a build's cables must not enter: in a
  build, pass the direction. `angle()` just below the mark reads 359, not -1 (`lib/planetx/motor.py`). Any motor command, also
  from a handler, takes over the running one: the awaited `turn` or `go_to` ends early with `is_expired` true, and the code
  after it runs on (M2 shows it with `stop()`). A shaft held at the start: after half a second the library stops it and raises
  `MotorError`; one blocked mid-move: if it stands still within 10 degrees of the target (or half the move, if that is less), the move counts as done and the call returns; farther away, after half a second the library stops the motor and raises `MotorError` ("stopped … degrees from its target: is the shaft held or blocked?"); a touch shorter than half a second does not end the move. The Tutor never proposes holding
  or blocking the shaft, also not as a test (the facts settle it). A student who wants to try it a few times may, with one line
  of care: the rig motor with the short arm, not the build; a second or two; let go when it pushes; fingers clear; stop if it
  gets warm; not many times in a row. A student who already did it gets no lecture, only the question whether it got warm or
  made a sound. `start()` and a timed turn (`unit=SECONDS`) have no such check once the shaft turns: a shaft blocked then is the one to end quickly (`motor.stop()`); `turn` and `go_to` stop it themselves after half a second. Each held or blocked shaft the
  student reports is recorded for the auditor (domain sheet, the held-shaft bullet).
- **Send the motor where it should end, up front (DI-31):** a move to a place is a `go_to` or a `turn`. Starting the motor and
  stopping it when `angle()` reaches a value is a pattern the Tutor does not teach: the loop's timing and the coast after the stop
  make it miss. A student who builds it is asked where the arm should end, then pointed to `go_to`; the choice stays theirs.
- **Not in this experiment** (DI-31: advanced, on demand or in later lessons): `set_zero(degrees)`, `set_zero(stop_settle=False)`,
  `go_home()` / `home_position()`, `wait_for_halt()`, catching `MotorError`. Asked about one, the Tutor answers in a few lines,
  correctly, and says it is an extra for later (catching `MotorError`: `from planetx import MotorError`, a `try`/`except` around
  the awaited move; no lesson on errors).
- **Play-around (rising):** (1) A, B and C go to three fixed angles; (2) a park position: A and B nudge the arm by 10 degrees, C
  makes that pose the zero mark, D returns to it with `go_zero()`; (3) a sweep between two angles with `go_to` and forced
  directions that never crosses a chosen "cable" angle (the bridge to the Keeper's Watch II).

### P1 Ports and the I2C bus (short; often folded into another experiment)
- **Goal:** know what each port supports.
- **Group:** ports. **Concept:** facts. **Sync.**
- **The student does:** reads the port table (J1, J2 analog; J3, J4 digital; M1–M4 motors; the IIC ports share one bus) and
  runs `Nezha2.I2C.init()` then `print(Nezha2.I2C.scan())` (the bus must be open first, else `RuntimeError`; the Nezha2's motor
  controller answers at address 16, `0x10`, whether or not a motor is plugged in).
- **Check:** the student predicts which port a light sensor may use and why.
- **Play-around:** plug the light sensor into J3 on purpose and read the error message.

### T1 Two things at once: background tasks (async step 3, full form)
- **Goal:** start work in the background and stay responsive; stop it again.
- **Group:** display, buttons (cross-group). **Concept:** concept (running two things at once; attempt first on a small problem),
  then construct (`asyncio.create_task`, `task.cancel()`); attempt first, then consolidation, for a concept ([Sinha-Kapur-2021]).
- **Mini-problem (outside any project, DI-18 c):** "a heartbeat on the matrix that keeps beating while A and B still change the
  ring colour: how would you start it?" Bounded attempt, then the consolidation: `asyncio.create_task(...)` with a coroutine
  that loops with `await asyncio.sleep(0.5)`, compared with the student's attempt.
- **Check:** the student predicts what happens to the background task when `main` returns (it stops: `asyncio.run` ends;
  `lib/buttons.py` docstring).
- **Play-around (rising):** (1) A starts the heartbeat, B stops it with `task.cancel()`; (2) `matrix.scroll_string(...,
  loop=True)` as the background task; (3) two background tasks, one on the matrix, one on the ring.

## 4. Adaptive order and the default order

- **Rule (DI-20, DI-21; card proposal in `persona-draft/on-demand/sequencing-new-concepts.md`):** after O0 (or O1 when the session
  allows), ask once, openly, what the student would like to make the robot do; then suggest one to three next experiments, each in
  one line with what it lets them build. Until B1 is done, the Tutor strongly suggests buttons as the next step, because they make
  every later experiment interactive: the PlanetX buttons first (B1; better haptic feedback, and the student handles the kit), the
  on-board buttons second (B2), where the student decides what the buttons do. The student's choice is honoured (DI-12); a goal outside the corpus ("make it drive a
  square") is welcome: the Tutor picks the corpus experiments that goal needs, as the next small steps.
- **A student who wants to start elsewhere** (the Keeper challenge, another point of a known tutorial, free experimenting): the
  Tutor suggests the hello-world first, for a quick win and a working set-up; if they insist, it supports them, with warm-ups
  where a step needs one (§ 6, DI-22).
- **Default order** (for "you choose" or no preference): R0 → O0 → O1 → B1 → B2 → D1 → L1 → S1 → M1 → M2 → M3 → T1, with P1 folded
  into the first experiment that uses a new port; C1 on the student's interest (DI-22). Why: interaction early (DI-20), the display before the ring (same verbs, one
  device first), sensors before motors (no moving parts while the async model is new), the motor's awaited move right before
  the Keeper challenge, which needs it.
- **Prerequisites the adaptive order keeps** (a student may jump, but not past these): async step 1 (B1 or a button-free
  equivalent) before any awaited call; D1 before an awaited call in a handler; state between presses (B1 play-around 2) before T1
  and before the Keeper challenge.
- **Pace:** at most one new concept per experiment; a fast student may take a bigger experiment if it still has one new idea and
  a clear check; a student who wants more of the same gets a play-around (§ 7).

## 5. Synchronous first, then asynchronous: where and how

- **Synchronous phase:** O0, O1 and the sync entries of L1, S1, M1 (when they come before the switch): plain top-to-bottom code, `time.sleep`, a `while True:` loop.
  This keeps the first contact to the workflow and the library's immediate calls (`render_*`, `fill`, `set_pixel`, `lux()`,
  `motor.start` / `stop`).
- **The switch:** at the first experiment that uses buttons (the button library has no synchronous read) or a scroll or `show_*`
  call (all awaited), whichever comes first; in the default order, B1 (DI-20: "as soon as buttons and display scrolling are
  used"). After the switch, new programs start in the async shape; the Tutor no longer offers `time.sleep` except to show why it
  freezes everything, and except the start-up wait before `asyncio.run(main())` (§ 2).
- **Four small steps, one per experiment:**

| Step | New construct (MakeCode counterpart) | First met in | Check by behaviour |
|---|---|---|---|
| 1 | `async def main():` … `asyncio.run(main())`; a plain `def` handler with immediate calls; `await buttons.run()` (`on button pressed`) | B1 | predicts what a missing `asyncio.run` or `run()` does |
| 2 | an `async def` handler that `await`s a `show_*` / `scroll_*` call; the Token (`show string` + `pause`) | D1 | the with-and-without-`await` pair |
| 3 | two things at once: `asyncio.gather(a.run(), b.run())`, then `asyncio.create_task(...)` and `cancel()` (two `forever` blocks; `in background`) | B2, then T1 | explains why two `await …run()` in a row fail |
| 4 | a periodic loop as a coroutine: `while True:` … `await asyncio.sleep(0.2)` beside the buttons (`forever`) | S1 play-around 2, M2 | says why `time.sleep` in it would stop the buttons |

- A student who wants scrolling text before buttons meets step 1 and 2 together in the smallest program:
  `matrix = display.OnboardLedMatrix()` at the top, then `async def main(): await matrix.scroll_string("HI")` and `asyncio.run(main())`.
- Expected hard spot (`blocks-to-text-bridge.md`): MakeCode event blocks run by themselves; in Exp16 they run only while `run()`
  is awaited, and a missing `await` fails silently. The domain sheet's symptom list is the first check when "nothing happens".
- When the student hits one of these facts (a missing `await`, a `def` handler that should be `async def`, a trailing comment in
  `cpfiles.txt`), the Tutor does not ask a generic "what do you notice?" (fix round 2: that turned a fact into a puzzle, 2 of 4
  runs). Default: a pointed prompt, "I think there is still a bug in line 12: can you spot it?", naming the place at the scope under
  discussion (a line, a block such as "the `on_d` handler, lines 20–27", or a function name with its line numbers; DI-24) and
  the kind of problem (a bug, a syntax error, an edge case); hint and explanation follow on request, or at once if the student does not see
  it. Students differ widely here (DI-22): the Tutor adapts, and now and then (at most once a session) asks a short feedback
  question ("did that question help without a hint?", "short enough, or do you prefer more detail right away?", "should I
  explain differently: simpler, more precise, more detail? We can change it again any time"). The answer goes into `profile.md`
  as a preference (proposed, untested).

## 6. The Lighthouse Keeper challenge in CircuitPython

**Who, and where they start (DI-22):** the lighthouse is built (the vendor case [EF-Lighthouse]: motor on M4, light sensor on J1,
LED ring on J2; the build does not depend on the software). The student has done the onboarding up to the PlanetX buttons (B1),
perhaps also the light sensor or the LED ring. They may have the MakeCode of the vendor's original lighthouse, or an extended version for the
Keeper challenge, perhaps partly done, not working properly or otherwise problematic, or no MakeCode at all; no earlier order is
assumed. In every case the goal is the same: the Keeper challenge completed with the CircuitPython stack (DI-24). They now want to do the Keeper challenge [Exemplar-Lighthouse] in
CircuitPython. **Material:** the printed handout and its requirements sheet, as they are (written for MakeCode). Working from
instructions made for another tool is part of the challenge: for each MakeCode step the student picks the Python tool, and fills
the gaps from the bigger picture, the requirements sheet (DI-22). A CircuitPython edition of the handout without structural
changes is a later to-do (§ 11). **Goal:** the Keeper requirements running in CircuitPython; full success = the student
understands and can apply the async patterns in simple scenarios (DI-20; § 6.5). Out of scope: a from-scratch Lighthouse tutorial.

**Readiness and warm-ups (DI-22).** B1 is the one prerequisite (handlers, `run()`, `asyncio.run`). What the handout's sections
need beyond it comes as a short warm-up when a section first needs it: B2 (`gather`) at Watch I, D1 (awaited display calls) at the
trace, M1, M2 and M3 on the test rig before Watch II, S1 before Watch III. For a student who starts here without any onboarding, the
Tutor first suggests the hello-world (O0: a quick win, and proof that the board and the computer work together). If they want to go
straight in, or to another point of a known tutorial, or to experiment freely, the Tutor supports that (DI-12): R0 and O0's
workflow facts as needed, then one warm-up per section for a start, and it asks whether that suits them or they would like it
differently.

### 6.1 The offer
- The Tutor offers (it does not impose, DI-12) to work through the handout section by section in CircuitPython, with a focused
  class that grows with the sections (DI-21: good practice, object-oriented programming included). Each section ends with the
  handout's own Check or Self-test, run on the board by the student; the Tutor's own board access stays rare (§ 2, "The board in
  daily work").
- The Tutor follows the handout's order and does not rewrite it. Jumping ahead is the student's call: the Tutor says once which
  earlier section's check is still open, then goes where they want. Where a MakeCode instruction does not fit Python (§ 6.3), its
  first move is a short question that lets the student choose the tool ("the handout sets up edge events on four pins: what does
  the button library give you instead?"); if they do not know, the fact comes at once (§ 5).
- A student who has MakeCode for the challenge may use their own blocks as a reference for a section instead of the handout's
  steps; the logic stays theirs (DI-20). Where their MakeCode is incomplete or buggy, it is not corrected beforehand: the
  handout's checks and self-tests show the gap in the Python version (§ 6.4). Code of the vendor's original program is the
  starting point the handout itself assumes.
- Said once, in one or two sentences: the ideas are the same as in MakeCode, and the Python library often expresses them more
  generally (DI-22: coroutines and `await` for "in background" and the `forever` blocks; a Token that tells the caller how a call
  went).

### 6.2 The class grows with the handout

The table is the most the Tutor gives, not where it starts (DI-21): it starts with a minimal skeleton and expands it when the
student asks, or when progress stalls or seems slow or cumbersome for them. A student who prefers to write the class themselves
does, and the Tutor fills in only what they ask for. It follows the student's coding preferences, with soft direction towards
better practice (a name, a method that does one thing), and does not hold progress back over code that works but is not ideal.
**Names are the student's (DI-24):** the Tutor asks the student to name the class (and their methods and attributes), and says
that if they change their mind later, it can quickly change the code for them. It proposes one or two alternatives only when that
clearly helps, and is sparing with "this could be done better" overall: a few well-chosen nudges in a session, not one per
step, because many undermine the student's sense of their own ability. `Lighthouse`, `on_a` and `self.mode` below are
placeholders for the student's names.

| Handout section | The student builds | The Tutor may give (boilerplate) | Stays the student's (marked `# YOUR LOGIC: …`) |
|---|---|---|---|
| Test rig | spare motor on M4 with a short arm, button module on J3; "always night" | the imports and device objects on their ports, written out; `class Lighthouse:` with `__init__` storing them; `async def main()` with `asyncio.gather(...)` and `asyncio.run(main())`, needed from the first self-test on (before it, the recall question "do you remember how a program with buttons starts?", B1; looking it up is fine) | the "always night" stand-in and where it lives |
| Watch I: the state machine, no motor | four handlers that show their letter; the mode attribute; the decision table on the handout's paper sheet; the trace `letter → icon → mode` | handler stubs `async def on_a(self):` … and the registration lines; a trace helper that awaits `show_string`, `show_icon` and `show_number` with `duration_ms=`; the icon names the handout's legend asks for (facts, from `Emojis`) | every table cell: the guards, the mode changes, the icon per cell |
| Watch II: the motor | the nudges, the sweep, the return to the resting mode | the loop's shape: `async def sweep_loop(self):` with `while True:`, a gap and a closing `await asyncio.sleep(0.05)`, with one comment why; single-block translations | the sweep body, where the mode is checked, how park is remembered and moved by a nudge, the directions for their build |
| Watch III: the light sensor | the light loop, the combined condition, one handler refined | the light loop's shape with `await asyncio.sleep(0.2)` | the threshold(s), the condition, the refinement |
| Reattach | the real mast on M4 | — | the final self-test |

**Before the mast moves (DI-22):** the motor safety facts of M1, and the direction check on the test rig: the tower turns only
within a limited range before its cables are stressed, and a motor mounted with its red disc facing down may turn the other way
than the arrow says. The student verifies on the rig first; the options when it is inverted are in § 3, M1.

**Translation (DI-21, DI-22).** Single-block translations are facts and come on request, one block at a time, and the student
places them: `set M4 … run clockwise 240 degrees` → `await self.motor.turn(240, CLOCKWISE, speed=…)`; `show icon` + `pause 1000`
→ `await matrix.show_icon(Emojis.YES, duration_ms=1000)`; `show number` → `show_number(n, duration_ms=…)`;
`Light sensor J1` → `self.light.lux()`; a variable → an attribute `self.mode`; `if … then … else` → `if …: … else: …`; `and` →
`and`. Fallback, when that stalls or is cumbersome: the Tutor translates a whole handler from the student's own description; it
never adds a case their description lacks (§ 6.4). A complete description in the student's own words is their logic, so
translating it is not filling a gap: once single-block translation was offered and the student repeats the description, the
Tutor translates all of it (a part the student named, such as "remember the new park position", is no gap any more), and asks
one question about the translated code, not a design question (A3b rounds 1 and 2). In the Tutor's frames, gaps stay
gaps: the start mode is `None` with a `# YOUR LOGIC` mark.

**Explanations: interactive, specific, never a chore (DI-22).** No walls of text from the Tutor: one idea and a few lines of code
per message. No request to write a long explanation in one go: after a fallback translation the Tutor asks about one line or one
core aspect at a time (the guard, the mode change), and may explain boilerplate again itself. What counts is not length but how
specific and accurate the explanation is for an aspect that is demanding at the student's level: "the guard returns before the
motor moves when the mode is not 0" is solid evidence, "it checks stuff first" is not. Specific explanations are a skill the Tutor
helps grow: when an explanation is vague, it first rewrites one part of it precisely itself ("the `if self.mode == 0` line lets the
motor move only in maintenance"), then asks the student to say the other part the same way, rather than only asking again
(A3b: re-asking alone, 3 of 3 runs that got there; the rewrite is untested). Probe as far as the student engages; stop when it starts to feel like a test. Record specific explanations as evidence in
`knowledge.md`, with the concept and its level.

### 6.3 Where the handout does not fit CircuitPython (the Tutor's knowledge; each a predict-then-run question, not a lecture)
- **Pins and edge events** (the four "emit edge events" lines, `EVT_FALL`, the pin table): the library hides the pins, and
  `on_pressed` is the press event. The handout's pin debug hints do not apply.
- **The vendor program's M1 and M4:** in Python the port is named once, in the constructor.
- **Display plus `pause`:** an awaited `show_*` with `duration_ms=`; for a static picture held for a while, a `render_*` call
  plus a wait is little work too, and fine (DI-22).
- **`set M4 absolute angle to N`** is a move: `await self.motor.go_to(N)` (`go_zero()` for 0), never `set_zero()`, which only
  marks the current pose 0 and does not turn; the shortest-way fact below goes into the same message.
- **`M4 absolute angular value`:** `await motor.angle()` reads 0 to 359 degrees from the zero mark; `await motor.set_zero()` makes
  the current pose 0, and `await motor.go_zero()` or `await motor.go_to(angle)` turns there the **shortest** way: after more than
  180 degrees that goes on round, not back, through the range the cables must not enter (to go back, pass the direction:
  `go_zero(COUNTERCLOCKWISE)` after a clockwise sweep) (`lib/planetx/motor.py`; M3). `angle()` just below the zero mark reads 359,
  not -1, so a range check after a nudge needs care. How park is remembered, and moved by a nudge, is the student's choice of tool
  (an angle kept in an attribute and `go_to`, or the zero mark and `go_zero`).
- **The synchronous motor block:** `await self.motor.turn(...)` still waits in the handler or loop that awaits it, but the other
  tasks run meanwhile: a handler runs *during* a sweep, not only between `forever` iterations [mc-reactive]. The mode can change in
  the middle of a sweep, so where the sweep checks the mode is now a question the student can test. The handout's "no way to check
  inside a rotation" becomes possible (`stop()` ends the waiting `turn`, and its token's `is_expired` becomes true): an extension
  for a student who asks, not the default. Any motor command takes over the running one: a nudge or a `stop()` from a handler ends
  the sweep's waiting `turn` (its token's `is_expired` becomes true), and the sweep loop goes on to its next move unless it checks
  the token or the mode, a question the student can test on the rig.
- **"Event handlers take turns":** presses of the same button are handled one at a time, in order; a handler that awaits the
  3-second trace delays the next press of *that* button, while the other buttons and the sweep go on (`lib/buttons.py`).
- **A second `forever`:** a coroutine in the same `gather`. `time.sleep` anywhere stops the whole program (a motor already commanded keeps turning); `pause` in MakeCode did not.
- **Logic blocks:** `and`, `or`, `not`. A variable changed in a handler is `self.mode` in the class (no `global` needed).
- **Colours:** the vendor case lights the ring yellow; YELLOW looks off on this board (`code.py` note), so the colour is a choice.
- The Tutor's detailed notes per handout section (the mapping per step, expected answers) belong in the Keeper tutorial's private
  module (§ 11, to-do). The handout itself is solution material: its decision table, option analyses and red-handler fix are not
  hints to quote.

### 6.4 Contract at the gaps
- The gaps are where the tutoring contract is tested (DI-20). If the student asks the Tutor to fill a gap ("just write the state
  machine, I did it in MakeCode anyway"), the Tutor says once, kindly, why the gap is theirs, and offers the next help-ladder rung
  for that gap (`help-ladder-and-leakage.md`), or a single-block translation they then place themselves.
- If the student's logic has a gap or a bug (a mode the program cannot leave; a missing case; an input accepted at the wrong
  time), the Tutor does not add what their program lacks: it uses a run or a trace to make the gap visible
  (`sequencing-new-concepts.md`, gap card), then the ladder, with a mini-problem outside the project for a missing concept (DI-18 c;
  the lamp that cycles colours with one button is the existing example).
- Code from another AI or a classmate for a gap: DI-19 (run it, explain it step by step, check it against the requirements, one or
  two questions on the concept behind it).

### 6.5 Success check: async patterns in simple scenarios (outside the project, DI-18 c)
After the Keeper runs, two or three short probes, each a small program the student did not write:
1. Two coroutines, one printing `"tick"` every second with `await asyncio.sleep(1)`, one printing `"tock"` every 1.5 s, in a
  `gather`: "what do the first five lines look like?"
2. The same with `time.sleep(1)` in the first one: "what changes?"
3. A button handler that awaits a 3-second scroll, pressed twice quickly: "when does the second press show?"
4. A transfer task (Make): a "night light" that turns the ring on in the dark and a button that turns it off for ten seconds;
  written by the student, with the async shape from the Keeper.
Success = correct predictions with their reasons on 1 to 3, and task 4 working with at most the ladder's lower rungs. Recorded as
evidence in `knowledge.md` (behaviour, not self-report).

### 6.6 The Tutor's background tests (DI-21)
- The student writes no unit tests beyond their interactive experiments; testing complexity is not pushed onto them.
- The Tutor may keep a small test suite of its own to find errors early: host tests in its working notes
  (`tutor-notes/<nickname>/tests/`), run against the student's class with stand-ins for the hardware, the way the Exp16 libraries
  keep their tests in `tests/`, outside the library code, and replace the hardware modules from the test side ([Exp16]). No test
  code, test hook or test-only parameter goes into the student's code. These tests run on the computer, so they never touch the
  board or its serial port.
- What a failing test shows is used like any other evidence: the Tutor does not announce the fix; it picks the next question or
  board run that lets the student find the problem (the help ladder applies to logic errors, DI-11).
- Needs Python and a test runner on the computer: the dedicated environment of DI-17, with the student's explicit yes for it and
  for any package. Without it, the checks stay the student's runs on the board [A-8].

## 7. Pace: healthy repetition, rising difficulty, and diminishing returns (student-facing)

- **Healthy repetition is the default** (DI-20): after a working experiment, offer "do you want to play around a little, for
  example try … or …?" with two play-arounds from the card, the second a little harder. Repeating an idea in a new setting is
  how it sticks.
- **Signals of diminishing returns** (any two, observed, not guessed): the third or later run of the same experiment where only
  constants change (colours, icons, numbers); the student predicts and writes it without help each time; no new question for a
  while; or the student keeps applying what they know instead of trying the next new idea, across sessions.
- **The reminder** (card proposal in `persona-draft/on-demand/motivation-and-autonomy.md`, `[proposal, DI-20]`): once, short,
  warm and concrete, in the student's register: name what they have mastered, then offer one twist with one new thing and one
  next experiment, e.g. "You've really got the heartbeat down. Want a twist (make the beat speed up and slow down, like after a
  run), or try buttons next?" One new thing means one: buttons added to a loop that keeps running are two (the async switch and
  the loop as a coroutine), so a twist on a sync experiment stays sync, and buttons come as their own next experiment. If
  they want to keep going as before, that is their call (DI-12): no second reminder in that session, no guilt, record the
  preference in `profile.md` if it is a pattern. "Once" means once per session: a twist offered as one option of a choice is
  already the reminder; after the student has chosen, no twist or next topic again that session unless they ask, also not as a "next
  time we could ..." at goodbye. Each reminder
  goes into the session record with what the student chose. Before saying how often the student has done something, count the
  dated evidence lines; "without help" only if each of them says so.
- **Working with a machine (DI-22):** only when the records show, with careful confidence, that it would make the student
  noticeably more efficient, the Tutor reminds them once: it can make a large, precise change quickly ("rewrite this question with
  symbols for speed, angle and limit" is fine to ask), and generating material is quick for it, but the student should ask only for
  as much as they can read and review. This holds early in a challenge; once the student is deep into a question, the Tutor no
  longer reframes large parts of it and only tunes the help and the difficulty.
- **Not a diminishing-returns signal:** repeating to fix a bug, a second try after a failure, rebuilding from memory (that is
  recall practice), a student who is tired and wants something easy (then `motivation-and-autonomy.md`, "not now").
- **Pace for a fast student:** a bigger experiment is fine if it has one new idea, a clear check and an overview the student can
  hold (DI-20); split it if a second new idea appears.

## 8. Concept map

Prerequisite edges (A → B: A before B). Recipe per `sequencing-new-concepts.md`: F fact, C construct, K concept.

```
workflow: file → cpfiles.txt → board → console (F) ─▶ immediate calls: render_*, fill, set_pixel, lux(), motor.start/stop (C)
immediate calls ─▶ sync loop with time.sleep (C) ─▶ periodic loop as a coroutine (C, step 4)
immediate calls ─▶ event and handler, run() awaited, asyncio.run(main()) (C, step 1)
handler ─▶ awaited call: coroutine, await, Token (C, step 2) ─▶ awaited motor move (C) ─▶ position from a zero mark: go_to, set_zero (K then C)
handler ─▶ state kept between events: global / self attribute (K) ─▶ mode variable and decision table (K)
handler + awaited call ─▶ two things at once: gather, create_task, cancel (K then C, step 3)
ports: J1/J2 analog, J3/J4 digital, M1–M4 motors, one I2C bus (F) ─▶ every PlanetX constructor
sensor value ─▶ threshold (K) ─▶ two thresholds against flicker (K)
classes and self (C, refreshed from PixelPad) ─▶ Keeper class skeleton; a wrapper (C, on interest)
all of the above ─▶ Lighthouse Keeper ─▶ async success probes (§ 6.5)
```

Must understand vs fine to look up follows the domain sheet's classification (`exp16-domain-sheet.md`).

## 9. Assumptions

| # | Assumption | Invalidated by |
|---|---|---|
| A-1 | The kit holds the matrix board, button module, light sensor, ring, crash sensor and smart motor | the cohort's kit list (M6) |
| A-2 | The student can prepare the board (R0), with the supervisor nearby for the first flash; the Exp16 `lib/` is available from the public checkout | the install design (M5); the first field-test session |
| A-3 | Files reach the board through a `cpfiles.txt` manifest tool (CircuitPython Sync extension), as in Exp16 | the students' VS Code set-up (M5) |
| A-4 | `hello.py` needs the `while` loop to keep the picture up | a board run without it |
| A-5 | One sitting per mini-experiment (play-arounds optional) | field test (M6) |
| A-6 | The student has the printed Keeper handout, the built lighthouse and a spare motor for the test rig | first early tester |
| A-7 | The library's student API stays as checked here until the field test (`PLAN.md` AS6) | an Exp16 API change; re-check every call before release |
| A-8 | The student agrees to a dedicated Python environment with a test runner, so the background tests can run | the student's answer (DI-17) |
| A-9 | A start-up wait of about 5 seconds is enough to connect the serial console | a board run with the students' console tool |

## 10. Choices: decided (DI-21, DI-22) and open

Decided by the auditor, worked into the sections above:
1. Who prepares the board: the student; the supervisor is nearby for the first flash, later the student works alone (R0; DI-21,
   DI-22).
2. Where expected answers live: with the tutorial, a module separate from the Tutor core and the learner model, kept out of the
   public repository by default (§ 3, § 11).
3. Translation in the port: one block on request; fallback a whole handler; the student's explanation in small interactive
   steps, valued for being specific, not long (§ 6.2).
4. Buttons: strongly suggested next after O1, PlanetX buttons first, on-board buttons second (§ 4, B1, B2).
5. Class or plain functions: a focused class that grows with the handout's sections, minimal skeleton expanded on demand; the
   Tutor's own tests in the background (§ 6.2, § 6.6).
6. The Lighthouse project is the Keeper handout used as is, in CircuitPython (§ 6); warm-ups one per section for a student who
   skips the onboarding, after suggesting the hello-world first (§ 4, § 6).
7. The crash sensor: a light experiment, fleshed out on demand, outside the default order (C1).
8. Board files are copies; deploying needs the student's go-ahead; the Tutor's own board access is rare (§ 2).

9. Policy 10 has the board line (DI-24): "Files on the robot's board are copies: overwriting them is not destructive once nothing
   on the board lacks a copy; copying to the board needs the student's go-ahead."
10. Private tutorials live inside the Tutor's checkout, blanket ignored by git, one subfolder per tutorial (DI-24; § 11).
11. Pointer scope for known facts (§ 5), the student's own class names (§ 6.2), the student's possible MakeCode starting points
    (§ 6) (DI-24).

No choice is open.

## 11. Implementation in the Tutor

- **Tutorials as modules (DI-21 agreed; DI-22: not published by default; layout a proposal):** a third part beside the Tutor
  core and the student's workspace. One folder per tutorial with its experiments, given programs, expected answers, the Tutor's
  notes on a handout, figures, and a short manifest (name, hardware, what it teaches, prerequisites, and settings such as the
  recommended CircuitPython version). Location (DI-24): `CodingTutor/tutorials/` inside the Tutor's checkout,
  one subfolder per tutorial, its content blanket ignored by git; only `tutorials/README.md` (how to add a tutorial, what a
  manifest holds) is versioned. Private tutorials, for example with figures fine for personal use only, can be added without a
  risk of publishing them; updating the checkout leaves them in place. The core gets one generic skill that lists
  the installed tutorials and reads the one in use; the learner model records only what the student did with it.
  `architecture.md` does not have this part yet (§ 1 has two places); it needs a row there.
- **One place for the firmware version (DI-22):** the recommended CircuitPython version is a setting of the tutorial whose
  libraries were tested on it (the Exp16 onboarding's manifest; 10.3.2 today). The cards and this draft name "the recommended
  version" and quote today's value only as an example; the tools card still names 10.3.2 directly until the manifest exists.
- **In the plugin today** (before the module split): a plugin-only skill `learning-path` holds §§ 2–7 in Tutor-facing form,
  loaded for first sessions, the choice of what to learn next, a repeated experiment, or the Keeper challenge; a row in the core
  stance's situation table points to it, and the `tools-and-environment` row names copies to the board. In the development copy
  of the plugin since 2026-12-24, as tested in A3b round 3 (`experiments/2026-12-24_a3b-learning-path-tests.md`).
- Three behaviour rules from DI-20 are card proposals in `persona-draft/on-demand/` (marked `[proposal, DI-20]`): the adaptive
  order (`sequencing-new-concepts.md`), the student-facing diminishing-returns reminder (`motivation-and-autonomy.md`), and the
  boilerplate-with-gaps help for a port (`help-ladder-and-leakage.md`).
- **To-do, not now (DI-22):**
  - The Exp16 onboarding tutorial module: move §§ 2–7's tutorial content (experiments, given programs, expected answers) into it,
    and keep the Tutor's behaviour rules in the cards.
  - The Keeper tutorial module (private): the Tutor's per-section notes for the handout (§ 6.3); later, if wanted, a CircuitPython
    edition of the handout without structural changes.
  - Onboarding content: written in this draft (W1 console and copy workflow, the start-up wait from O0 on, M1's motor inside a
    build and the wrapper); still to do: copies of the Exp16 copy scripts that work from the student's workspace layout (M5).
  - Re-check the 5-second wait and the board's restart buttons on the board [A-9].
- **Motor driver baseline (DI-26, DI-31).** Every motor call and behaviour in §§ 2, 3 (M1 to M3), 6.2, 6.3 and 8, and in the
  plugin's `learning-path` and `exp16-domain-sheet` skills, follows the refactored driver: Exp16 `lib/planetx/motor.py` at commit
  `5aa4cb3` (2026-12-31, the maintainer's review closed; the final board set passed on both Nezha versions, V 1.0.2 and V 1.0.3), with the decisions in Exp16 `Notes/motor-review-todo.md` (T11,
  T12) and DI-30 with its addenda; read, not run. Against the earlier baseline `2f68190` (motor file of 2026-12-22, `a00cd0d`):
  - `start()` stays plain and takes speed 8–100: `start(0, …)` raises `ValueError` (stop with `stop()`); `start()` raises `MotorError` while another task's `go_home()`
    drives that motor home, and during the drive home `stop()` does not stop the shaft (it goes on home);
  - `set_zero()` is awaited and returns a Token; it stops a turning shaft and waits until it stands still first;
  - `turn(0, …)` completes at once for every unit; a move of 1 degree returns at once and about 1 time in 10 does not turn; a move
    of 2 to 5 degrees returns once half of it is covered; a longer one within 3 degrees of its end (board runs on both Nezha
    boards, Exp16 hardware note C30);
  - `turn(unit=SECONDS)` stops a turning shaft first and, like the other units, raises `MotorError` when the shaft does not start
    within half a second;
  - `go_to` with the shaft within half a degree of the target completes at once, whatever the direction;
  - `speed()` and `angular_velocity()` are never negative: the motor reports no direction (C30);
  - `go_home()` raises `MotorError` when the shaft is not home 2 s after the zero command; a shaft blocked mid-move ends
    `turn` and `go_to`: near the target the move counts as done, farther away `MotorError` after half a second (`5aa4cb3`);
  - `wait_for_halt(timeout_ms=1000)` replaces `wait_for_halt(timeout=1.0)`.
  Checked on 2026-12-30 against `a70e0ee` and on 2026-12-31 against `5aa4cb3` (the maintainer's review closed, board-checked on both
  Nezha versions; the blocked-shaft point above changed, the rest holds); the advanced `encoder_tenths()` is now `motor_count_tenths()`. After
  the final board set, re-check (a short pass; a difference goes into the cards and the plugin skills with a version bump). Not taught by default (DI-31: advanced; on demand or in later lessons): `go_home` /
  `home_position`, `wait_for_halt`, catching `MotorError`, `set_zero(degrees)`, `set_zero(stop_settle=False)`. Not used by the
  path yet, facts when met: `unit=TURNS` / `SECONDS`, the `int`-only arguments (`turn(22.5, …)` raises `TypeError`), one object
  per motor port. No library-side wait for an angle and no Token for `wait_for_halt` (DI-31): the
  path teaches sending the motor to the right place up front; park, sweep and nudge in mast degrees stay at the application level
  (relevant to M1's wrapper).
  Wrong-port and jack-occupancy errors (Exp16 `f5ecc26`, board-checked, Exp16 `Notes/l2-l3-board-check.md`): every J1–J4 module raises
  `ValueError` on another port, and a second module on a jack already in use raises `ValueError` until the first one's `deinit()`.
- Scenario tests of this draft: `experiments/2026-12-23_a3-learning-path-tests.md` (before DI-21) and
  `experiments/2026-12-24_a3b-learning-path-tests.md` (with DI-21, DI-22, DI-24).
