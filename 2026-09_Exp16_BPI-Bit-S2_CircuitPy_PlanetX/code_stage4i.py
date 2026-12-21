"""On-device bench, Stage 4i: the tests that need a person's hands and eyes (V2, V3, and a Nezha switched off at the start).

Copied to the board as ``/code.py``; the experiment log ``Notes/hardware/EF05071_speed-and-arrival-log.md`` records every run (section 5 describes
V2 and V3). Wiring: smart motors on M3 (with a pointer on its shaft, against a mark) and M4, the PlanetX button module (C and D) on J3; A and B
are the board's own buttons.

1. **Start.** The program first creates both motors. That sends a stop to each, the first write to the motor controller. With the Nezha
   switched off this should fail (``OSError`` is expected; ``busio`` may also refuse the bus for lack of pull-up resistors). The console prints
   ``RESULT construct: ...`` and the display shows a red cross; switch the Nezha on and press A to try again. The button module on J3 takes its
   power from the Nezha, so only A works at this point.
2. **Steps.** Then the display shows the number of the selected step: cyan for V2 (M3, the pointer), yellow for V3 (M4, a held shaft).

  A  the previous step           B  the next step (both wrap around)
  C  run the selected step        D  stop both motors (ends a ``turn`` that hangs)

V2 steps: 1 = one turn clockwise at 30 percent, 2 = one turn back, 3 = two turns clockwise at 100 percent, 4 = two turns back. Each step should
end with the pointer on the mark. V3 steps: 5 = two turns at 20 percent with the shaft held before C (expected: ``MotorError`` within half a
second); 6 = three turns at 20 percent, grab the shaft after about a second, hold it for about two seconds, let go (the library has no time
limit for the middle of a turn: D ends it if it hangs).

Reading the serial log: one ``[4i]`` line per action; per step one ``RESULT`` line and ``TRACE`` lines (the count every 100 ms, in degrees):
``RESULT step <n> <what>: <outcome>, travel <deg> deg of <deg> (error <deg>), in <ms> ms``.
"""

import asyncio
import time

import display
import leds
from display import Emojis

from buttons import OnboardButtons
from planetx import CLOCKWISE, COUNTERCLOCKWISE, TURNS, MotorError, Nezha2, PlanetXButtonSensor, PlanetXSmartMotor

_MOTOR_PORTS = (Nezha2.M3, Nezha2.M4)
_BUTTON_PORT = Nezha2.J3
_BRIGHTNESS = 0.10
_TRACE_MS = 100
_COAST_MS = 300  # wait after the end of a step before the last read (a stop coasts for up to about 0.2 s)
_SHOW_RESULT_MS = 1500
_TOLERANCE_TENTHS = 30  # a travel within 3 degrees of the target counts as on target (the library's own tolerance)

# (motor index into _MOTOR_PORTS, turns, direction, speed, what the person does)
STEPS = (
    (0, 1, CLOCKWISE, 30, "V2: watch the pointer; it should end on the mark"),
    (0, 1, COUNTERCLOCKWISE, 30, "V2: watch the pointer; it should end on the mark"),
    (0, 2, CLOCKWISE, 100, "V2: watch the pointer; it should end on the mark"),
    (0, 2, COUNTERCLOCKWISE, 100, "V2: watch the pointer; it should end on the mark"),
    (1, 2, CLOCKWISE, 20, "V3: hold M4's shaft firmly BEFORE pressing C; expect MotorError within half a second"),
    (1, 3, CLOCKWISE, 20, "V3: after about 1 s grab M4's shaft, hold it about 2 s, let go; D ends the turn if it hangs"),
)
_COLORS = (leds.CYAN, leds.YELLOW)  # V2, V3


def _now_ms():
    return time.monotonic_ns() // 1_000_000


def describe(step):
    """``"M3 turn(1, CLOCKWISE, TURNS, speed=30)"`` for a step of ``STEPS``."""
    motor, turns, direction, speed, _ = step
    name = "CLOCKWISE" if direction == CLOCKWISE else "COUNTERCLOCKWISE"
    return "M" + str(_MOTOR_PORTS[motor].index) + " turn(" + str(turns) + ", " + name + ", TURNS, speed=" + str(speed) + ")"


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
        self.index = 0
        self.task = None  # the running step, or None

    def show(self):
        self.screen.render_number(self.index + 1, _COLORS[STEPS[self.index][0]])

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
        _, turns, direction, speed, _ = step
        target = turns * 3600 * (1 if direction == CLOCKWISE else -1)
        before = await motor.encoder_tenths()
        print(f"[4i] step {index + 1} runs: {describe(step)}")
        samples = []
        tracing = [True]
        tracer = asyncio.create_task(self._trace(motor, samples, tracing))
        t0 = _now_ms()
        try:
            token = await motor.turn(turns, direction, speed=speed, unit=TURNS)
            outcome = "completed" if token.was_completed else "stopped by D"
        except MotorError as error:
            outcome = f"MotorError ({error})"
        took = _now_ms() - t0
        await asyncio.sleep_ms(_COAST_MS)
        tracing[0] = False
        await tracer
        travel = await motor.encoder_tenths() - before
        error = travel - target
        print(f"RESULT step {index + 1} {describe(step)}: {outcome}, travel {travel / 10:+.1f} deg of {target / 10:+.1f} "
              f"(error {error / 10:+.1f}), in {took} ms")
        for start in range(0, len(samples), 10):
            print("TRACE step " + str(index + 1) + ": " + " ".join(f"{ms}:{(count - before) / 10:+.1f}" for ms, count in samples[start:start + 10]))
        good = outcome == "completed" and abs(error) <= _TOLERANCE_TENTHS
        if index == 4:  # V3 with the shaft held: the MotorError is the expected outcome
            good = outcome.startswith("MotorError")
        self.screen.render_icon(Emojis.YES if good else Emojis.NO, leds.GREEN if good else leds.RED)
        await asyncio.sleep_ms(_SHOW_RESULT_MS)
        self.show()

    async def _trace(self, motor, samples, tracing):
        t0 = _now_ms()
        while tracing[0]:
            samples.append((_now_ms() - t0, await motor.encoder_tenths()))
            await asyncio.sleep_ms(_TRACE_MS)


async def main():
    screen = display.display
    screen.set_brightness(_BRIGHTNESS)
    retry = [False]

    def on_retry():
        retry[0] = True

    buttons_ab = OnboardButtons()
    buttons_ab.button_a.on_pressed(on_retry)
    buttons_task = asyncio.create_task(buttons_ab.run())
    print("Stage 4i: the hands-on tests V2 and V3. Creating the motors (the first write to the Nezha).")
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
