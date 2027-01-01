"""On-device bench, Stage 4i: the tests that need a person's hands and eyes (V1 to V3, and a Nezha switched off at the start).

Copied to the board as ``/code.py``; the experiment log ``Notes/hardware/EF05071_speed-and-arrival-log.md`` records every run (section 5 describes
V1 to V3). Wiring: smart motors on M3 (with a pointer on its shaft, against a mark or a printed dial) and M4 (not driven), the PlanetX button
module (C and D) on J3; A and B are the board's own buttons.

1. **Start.** The program first creates both motors. That sends a stop to each, the first write to the motor controller. With the Nezha
   switched off this fails: the board refuses to open the bus (``RuntimeError: No pull up found on SDA or SCL``; the Nezha powers the pull-up
   resistors of the bus), before any frame is sent. The console prints
   ``RESULT construct: ...`` and the display shows a red cross; switch the Nezha on and press A to try again. The button module on J3 takes its
   power from the Nezha, so only A works at this point.
2. **Steps.** Then the display shows the number of the selected step (step 7 at first): cyan for V2 (the pointer), yellow for V3 (a held or
   braked shaft: steps 5, 6 and 16), white for V1 (the dial); every step drives M3.

  A  the previous step           B  the next step (both wrap around)
  C  run the selected step        D  stop both motors

V2 steps: 1 = one turn clockwise at 30 percent, 2 = one turn back, 3 = two turns clockwise at 100 percent, 4 = two turns back. Each step should
end with the pointer on the mark. V3 steps (a held or braked shaft): 5 = two turns at 20 percent with the shaft held still before C (expected:
``MotorError`` "does not turn" within half a second); 6 = three turns at 20 percent, brake the shaft lightly with a fingertip after about a
second for about two seconds, then let go (the shaft slows but keeps turning; expected: the turn completes); 16 = three turns at 20 percent,
hold the shaft still after about a second (expected: ``MotorError`` "stopped ... degrees from its target" about half a second after the shaft
stood still; the library has stopped the motor, so the shaft stays free when you let go). In steps 5 and 16 the held shaft is driven for about
half a second at 20 percent, then the library stops the motor; the console shows the count every 100 ms (``TRACE``), which shows whether a held
shaft's count stays steady. V3 runs on M3, the motor that was weaker at low-speed starts (Alex, 2026-12-21): a stall can strain the gears, so the
step that adds least risk to the stronger motor.

V1 steps (is the count the true shaft angle, and does the zero command bring the shaft home although the count jumps short?): 7 = ``go_home``,
then turn the dial so that its 0 is at the pointer; 8 = 170 degrees clockwise, read the dial (the count says 170); 9 = ``go_home``: does the
pointer come back onto 0? (the console prints the jump, the count the motor shows right after the zero command, and how much short of the count
it is); 10 and 11 the same with 120 degrees, 12 and 13 with 170 degrees counterclockwise (the dial should read 190). A ``go_home`` step drives
the short way at the motor's own fast speed and returns after one second. Steps 14 and 15 need no eyes: 170 degrees, then ``go_home`` while a
second task reads the count every 100 ms (``TRACE`` lines), to see whether those reads change the jump that ``go_home`` reads (on the host
model they do: the jump read comes late; on the board they did not, run 21).

Reading the serial log: one ``[4i]`` line per action; per step one ``RESULT`` line and ``TRACE`` lines (the count every 100 ms, in degrees):
``RESULT step <n> <what>: <outcome>, travel <deg> deg of <deg> (error <deg>), in <ms> ms``, and for ``go_home``
``RESULT step <n> M3 go_home(): <outcome>, count before <deg>, jump <deg> (short by <deg>), count after <deg>, in <ms> ms``.
"""

import asyncio
import time

import display
import leds
from display import Emojis

from buttons import OnboardButtons
from planetx import CLOCKWISE, COUNTERCLOCKWISE, MotorError, Nezha2, PlanetXButtonSensor, PlanetXSmartMotor

_MOTOR_PORTS = (Nezha2.M3, Nezha2.M4)
_BUTTON_PORT = Nezha2.J3
_BRIGHTNESS = 0.10
_TRACE_MS = 100
_COAST_MS = 300  # wait after the end of a step before the last read (a stop coasts for up to about 0.2 s)
_SHOW_RESULT_MS = 1500
_TOLERANCE_TENTHS = 30  # a travel within 3 degrees of the target counts as on target (the library's own tolerance)

_HOME = -1  # the degrees of a ``go_home`` step
_HOME_POLLED = -2  # the degrees of a ``go_home`` step while another task reads the count every 100 ms
_V2 = "V2: watch the pointer; it should end on the mark"
_READ = "V1: read the dial when the shaft stands still"
_BACK = "V1: does the pointer come back onto the dial's 0?"
# (motor index into _MOTOR_PORTS, degrees or _HOME, direction, speed, what the person does)
STEPS = (
    (0, 360, CLOCKWISE, 30, _V2),
    (0, 360, COUNTERCLOCKWISE, 30, _V2),
    (0, 720, CLOCKWISE, 100, _V2),
    (0, 720, COUNTERCLOCKWISE, 100, _V2),
    (0, 720, CLOCKWISE, 20, "V3: hold M3's shaft still BEFORE pressing C; expect MotorError (does not turn) within half a second"),
    (0, 1080, CLOCKWISE, 20, "V3: after about 1 s brake M3's shaft lightly with a fingertip for about 2 s, let go; it slows, the turn completes"),
    (0, _HOME, None, None, "V1: when the shaft stands still, turn the dial so that its 0 is at the pointer"),
    (0, 170, CLOCKWISE, 30, _READ + " (the count says 170)"),
    (0, _HOME, None, None, _BACK),
    (0, 120, CLOCKWISE, 30, _READ + " (the count says 120)"),
    (0, _HOME, None, None, _BACK),
    (0, 170, COUNTERCLOCKWISE, 30, _READ + " (the count says -170: the dial should read 190)"),
    (0, _HOME, None, None, _BACK),
    (0, 170, CLOCKWISE, 30, "a check for the library, nothing to watch: the next step's go_home starts 170 degrees from home"),
    (0, _HOME_POLLED, None, None, "a check for the library: go_home while another task reads the count; is the jump the same as in step 9?"),
    (0, 1080, CLOCKWISE, 20, "V3: after about 1 s hold M3's shaft still until MotorError is printed (about 0.5 s), then let go; it must stay free"),
)
_V3_STEPS = (4, 5, 15)  # indexes into STEPS of the V3 steps (shown yellow; V2 steps cyan)
_V1_FROM = 6  # index into STEPS of the first V1 step (shown white), the step selected at the start
# The steps that end well with a ``MotorError``, and the part of the message that tells which check raised it: the held shaft of step 5 does not
# start (``_START_LIMIT_MS``), the held shaft of step 16 stops in the middle of the turn (``_STALL_MS``).
_EXPECTED_ERROR = {4: "does not turn", 15: "degrees from its target"}


def _now_ms():
    return time.monotonic_ns() // 1_000_000


def describe(step):
    """``"M3 turn(360, CLOCKWISE, speed=30)"`` or ``"M3 go_home()"`` for a step of ``STEPS``."""
    motor, degrees, direction, speed, _ = step
    name = "M" + str(_MOTOR_PORTS[motor].number)
    if degrees == _HOME:
        return name + " go_home()"
    if degrees == _HOME_POLLED:
        return name + " go_home() with a poller"
    way = "CLOCKWISE" if direction == CLOCKWISE else "COUNTERCLOCKWISE"
    return name + " turn(" + str(degrees) + ", " + way + ", speed=" + str(speed) + ")"


async def create_motors(screen, retry):
    """Create the motors, again after each press of A (``retry[0]`` becomes True) while creating them raises."""
    attempt = 0
    while True:
        attempt += 1
        motors = []
        try:
            for port in _MOTOR_PORTS:
                motors.append(PlanetXSmartMotor(port=port))
        except Exception as error:  # the type is what this test asks for
            for motor in motors:  # a motor created before the failure gives its port back (its stop may fail too)
                try:
                    motor.deinit()
                except OSError:
                    pass
            print(f"RESULT construct attempt {attempt}: {type(error).__name__}: {error}")
            print("[4i] switch the Nezha on, then press A to try again")
            screen.render_icon(Emojis.NO, leds.RED)
            retry[0] = False
            while not retry[0]:
                await asyncio.sleep_ms(50)
            continue
        print(f"RESULT construct attempt {attempt}: ok, both motors stopped")
        return motors


class Bench:
    """The motors, the selected step, and the run in progress."""

    def __init__(self, motors, screen):
        self.motors = motors
        self.screen = screen
        self.index = _V1_FROM
        self.task = None  # the running step, or None
        self.jumps = []  # the jumps ``go_home`` read, in order (see ``record_jumps``)
        for motor in motors:
            record_jumps(motor, self.jumps)

    def show(self):
        color = leds.YELLOW if self.index in _V3_STEPS else leds.WHITE if self.index >= _V1_FROM else leds.CYAN
        self.screen.render_number(self.index + 1, color)

    def step(self, by):
        if self.task is not None:
            print("[4i] busy: press D first")
            return
        self.index = (self.index + by) % len(STEPS)
        print(f"[4i] selected step {self.index + 1}: {describe(STEPS[self.index])}; {STEPS[self.index][4]}")
        self.show()

    def go(self):
        if self.task is not None:
            print("[4i] busy: press D first")
            return
        self.task = asyncio.create_task(self._run(self.index))

    def stop(self):
        for motor in self.motors:
            motor.stop()
        print("[4i] D: both motors stopped")

    async def _run(self, index):
        try:
            await self._run_step(index)
        finally:
            self.task = None

    async def _run_step(self, index):
        step = STEPS[index]
        motor = self.motors[step[0]]
        if step[1] in (_HOME, _HOME_POLLED):
            await self._run_home(index, motor, step[1] == _HOME_POLLED)
            return
        _, degrees, direction, speed, _ = step
        target = degrees * 10 * (1 if direction == CLOCKWISE else -1)
        before = await motor.motor_count_tenths()
        print(f"[4i] step {index + 1} runs: {describe(step)}")
        samples = []
        tracing = [True]
        tracer = asyncio.create_task(self._trace(motor, samples, tracing))
        t0 = _now_ms()
        try:
            token = await motor.turn(degrees, direction, speed=speed)
            outcome = "completed" if token.was_completed else "stopped by D"
        except MotorError as error:
            outcome = f"MotorError ({error})"
        took = _now_ms() - t0
        await asyncio.sleep_ms(_COAST_MS)
        tracing[0] = False
        await tracer
        travel = await motor.motor_count_tenths() - before
        error = travel - target
        print(f"RESULT step {index + 1} {describe(step)}: {outcome}, travel {travel / 10:+.1f} deg of {target / 10:+.1f} "
              f"(error {error / 10:+.1f}), in {took} ms")
        print_trace(index, samples, before)
        good = outcome == "completed" and abs(error) <= _TOLERANCE_TENTHS
        if index in _EXPECTED_ERROR:  # V3 with the shaft held: the MotorError of the check under test is the expected outcome
            good = outcome.startswith("MotorError") and _EXPECTED_ERROR[index] in outcome
        await self._show_result(good)

    async def _run_home(self, index, motor, polled):
        before = await motor.motor_count_tenths()
        print(f"[4i] step {index + 1} runs: {describe(STEPS[index])}, count before {before / 10:+.1f}")
        samples = []
        tracing = [True]
        # The trace reads the count from another task, so it runs only in the polled step: the plain steps leave the library's reads alone.
        tracer = asyncio.create_task(self._trace(motor, samples, tracing)) if polled else None
        del self.jumps[:]
        t0 = _now_ms()
        token = await motor.go_home()
        took = _now_ms() - t0
        outcome = "completed" if token.was_completed else "stopped by D"
        await asyncio.sleep_ms(_COAST_MS)
        tracing[0] = False
        if tracer is not None:
            await tracer
        after = await motor.motor_count_tenths()
        jump = self.jumps[0] if self.jumps else 0
        print(f"RESULT step {index + 1} {describe(STEPS[index])}: {outcome}, count before {before / 10:+.1f}, jump {jump / 10:+.1f} "
              f"(short by {(abs(before) - abs(jump)) / 10:+.1f}), count after {after / 10:+.1f}, in {took} ms")
        print_trace(index, samples, 0)
        await self._show_result(outcome == "completed" and abs(after) <= _TOLERANCE_TENTHS)

    async def _show_result(self, good):
        self.screen.render_icon(Emojis.YES if good else Emojis.NO, leds.GREEN if good else leds.RED)
        await asyncio.sleep_ms(_SHOW_RESULT_MS)
        self.show()

    async def _trace(self, motor, samples, tracing):
        t0 = _now_ms()
        while tracing[0]:
            samples.append((_now_ms() - t0, await motor.motor_count_tenths()))
            await asyncio.sleep_ms(_TRACE_MS)


def print_trace(index, samples, origin):
    """The ``TRACE`` lines of a step: ``<ms>:<degrees from origin>``, ten samples a line."""
    for start in range(0, len(samples), 10):
        print("TRACE step " + str(index + 1) + ": " + " ".join(f"{ms}:{(count - origin) / 10:+.1f}" for ms, count in samples[start:start + 10]))


def record_jumps(motor, jumps):
    """Wrap the library's read of the jump after the zero command (``PlanetXSmartMotor._read_jump``, private) so that each jump it returns is
    appended to ``jumps``. Bench only: ``go_home`` itself is unchanged."""
    library_read = motor._read_jump

    async def read_and_record():
        jump = await library_read()
        jumps.append(jump)
        return jump

    motor._read_jump = read_and_record


async def main():
    screen = display.OnboardLedMatrix()
    screen.set_brightness(_BRIGHTNESS)
    retry = [False]

    def on_retry():
        retry[0] = True

    buttons_ab = OnboardButtons()
    buttons_ab.button_a.on_pressed(on_retry)
    buttons_task = asyncio.create_task(buttons_ab.run())
    print("Stage 4i: the hands-on tests V1 to V3. Creating the motors (the first write to the Nezha).")
    motors = await create_motors(screen, retry)
    bench = Bench(motors, screen)
    buttons_ab.button_a.on_pressed(lambda: bench.step(-1))
    buttons_ab.button_b.on_pressed(lambda: bench.step(1))
    buttons_cd = PlanetXButtonSensor(port=_BUTTON_PORT)
    buttons_cd.button_c.on_pressed(bench.go)
    buttons_cd.button_d.on_pressed(bench.stop)
    print("[4i] A previous step, B next step, C run the step, D stop. Steps:")
    for i, step in enumerate(STEPS):
        print(f"[4i]   {i + 1}: {describe(step)}; {step[4]}")
    bench.step(0)
    await asyncio.gather(buttons_task, buttons_cd.run())


if __name__ == "__main__":
    asyncio.run(main())
