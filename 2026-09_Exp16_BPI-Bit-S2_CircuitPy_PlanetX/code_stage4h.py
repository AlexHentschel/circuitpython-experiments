"""On-device bench, Stage 4h: low speeds by hand. Both smart motors (M3 and M4) turn at a speed of 1 to 10 percent, started with a button.

Copied to the board as ``/code.py``; the experiment log ``Notes/hardware/EF05071_speed-and-arrival-log.md`` records every run. Wiring: smart
motors on M3 and M4, the PlanetX button module (C and D) on J3; A and B are the board's own buttons. The question (Alex, 2026-12-21): from which
speed on do ``turn`` and ``start`` reliably turn the shaft, for a possible lowest allowed speed of about 5 percent.

Twenty settings, in this order: ``start`` at 1 to 10 percent, then ``turn(360)`` at 1 to 10 percent.

  A  the previous setting           B  the next setting (both wrap around)
  C  start both motors at the setting: ``start(speed)``, or ``turn(360, speed=speed)`` on both at the same time
  D  stop both motors

The display shows the speed: cyan for ``start``, yellow for ``turn(360)``. A or B while the motors run stops them first. After D, or when a
``turn`` ends, the serial console prints per motor what happened and the speed in degrees per second measured from the count; the display
shows a tick when both motors turned, a cross when one did not (``turn`` raises ``MotorError`` when its shaft has not started within half a
second), and the speed again after 1.5 s. Expected, from the hardware note (C25): ``start(1)`` did not turn M3; ``turn`` at 1 percent turned
both at about 10 degrees per second (360 degrees in about 35 s).

Reading the serial log: one ``[4h]`` line per action and one ``RESULT`` line per motor and run:
``RESULT <start|turn> <percent>% M3: <outcome>, <travel> deg in <ms> ms, <deg/s> deg/s``.
"""

import asyncio
import time

import display
import leds
from display import Emojis

from buttons import OnboardButtons
from planetx import CLOCKWISE, MotorError, Nezha2, PlanetXButtonSensor, PlanetXSmartMotor

_MOTOR_PORTS = (Nezha2.M3, Nezha2.M4)
_BUTTON_PORT = Nezha2.J3
_BRIGHTNESS = 0.10
_SPEEDS = tuple(range(1, 11))  # percent
SETTINGS = tuple(("start", speed) for speed in _SPEEDS) + tuple(("turn", speed) for speed in _SPEEDS)
_COLORS = {"start": leds.CYAN, "turn": leds.YELLOW}
_AMOUNT = 360  # degrees of each ``turn``
_SHOW_RESULT_MS = 1500
_TURNED_TENTHS = 10  # a shaft that moved more than this counts as turned


def speed_of(travel_tenths, took_ms):
    """Degrees per second from a travel in tenths of a degree over ``took_ms`` milliseconds (0 for no time)."""
    return travel_tenths / 10 / (took_ms / 1000) if took_ms > 0 else 0.0


class Bench:
    """The motors, the selected setting, and the run in progress."""

    def __init__(self, motors, screen):
        self.motors = motors
        self.names = [f"M{motor._motor_number}" for motor in motors]
        self.screen = screen
        self.index = 0
        self.task = None  # the running ``turn`` pair, or None
        self.started = None  # (kind, speed, ms, counts) of the run in progress, or None

    def show(self):
        kind, speed = SETTINGS[self.index]
        self.screen.render_number(speed, _COLORS[kind])

    def step(self, by):
        self.stop()
        self.index = (self.index + by) % len(SETTINGS)
        kind, speed = SETTINGS[self.index]
        what = "start" if kind == "start" else "turn(" + str(_AMOUNT) + ")"  # no f-string inside an f-string on CircuitPython
        print(f"[4h] selected: {what} at {speed}%")
        self.show()

    async def go(self):
        if self.started is not None:
            print("[4h] busy: press D first")
            return
        kind, speed = SETTINGS[self.index]
        counts = []
        for motor in self.motors:  # no ``await`` inside a comprehension on CircuitPython
            counts.append(await motor.motor_count_tenths())
        self.started = (kind, speed, time.monotonic_ns() // 1_000_000, counts)
        if kind == "start":
            for motor in self.motors:
                motor.start(speed, CLOCKWISE)
            print(f"[4h] start({speed}) on both motors; D stops them")
        else:
            print(f"[4h] turn({_AMOUNT}, speed={speed}) on both motors; D stops them")
            self.task = asyncio.create_task(self._turns(speed))

    async def _turns(self, speed):
        outcomes = await asyncio.gather(*(self._one_turn(motor, speed) for motor in self.motors))
        self.task = None
        await self._report(outcomes)

    async def _one_turn(self, motor, speed):
        t0 = time.monotonic_ns() // 1_000_000
        try:
            token = await motor.turn(_AMOUNT, CLOCKWISE, speed=speed)
            outcome = "completed" if token.was_completed else "stopped by D"
        except MotorError as error:
            outcome = f"MotorError ({error})"
        return outcome, time.monotonic_ns() // 1_000_000 - t0

    def stop(self):
        for motor in self.motors:
            motor.stop()
        if self.started is not None and self.started[0] == "start":
            took = time.monotonic_ns() // 1_000_000 - self.started[2]
            asyncio.create_task(self._report([("stopped by D", took)] * len(self.motors)))

    async def _report(self, outcomes):
        if self.started is None:
            return
        kind, speed, _, before = self.started
        self.started = None
        await asyncio.sleep_ms(300)  # the coast after a stop (at most about 1 degree at these speeds)
        turned = True
        for i, motor in enumerate(self.motors):
            travel = await motor.motor_count_tenths() - before[i]
            outcome, took = outcomes[i]
            turned = turned and abs(travel) > _TURNED_TENTHS
            print(f"RESULT {kind} {speed}% {self.names[i]}: {outcome}, {travel / 10:+.1f} deg in {took} ms, "
                  f"{speed_of(travel, took):+.1f} deg/s")
        self.screen.render_icon(Emojis.YES if turned else Emojis.NO, leds.GREEN if turned else leds.RED)
        await asyncio.sleep_ms(_SHOW_RESULT_MS)
        if self.started is None:
            self.show()


def allow_low_speeds():
    """Let ``start`` and ``turn`` take speeds 1 to 7 too, below the library's lowest speed (``_MIN_SPEED`` in ``lib/planetx/motor.py``): this
    bench measured where that limit lies."""
    from planetx import motor

    library_check = motor._ensure_valid_speed

    def check_0_to_100(speed, stop_allowed=False):
        if type(speed) is not int or speed < 0 or speed > 100:
            library_check(speed, stop_allowed)

    motor._ensure_valid_speed = check_0_to_100


async def main():
    allow_low_speeds()
    motors = [PlanetXSmartMotor(port=port) for port in _MOTOR_PORTS]
    screen = display.OnboardLedMatrix()
    screen.set_brightness(_BRIGHTNESS)
    bench = Bench(motors, screen)
    buttons_ab = OnboardButtons()
    buttons_cd = PlanetXButtonSensor(port=_BUTTON_PORT)
    buttons_ab.button_a.on_pressed(lambda: bench.step(-1))
    buttons_ab.button_b.on_pressed(lambda: bench.step(1))
    buttons_cd.button_c.on_pressed(bench.go)
    buttons_cd.button_d.on_pressed(bench.stop)
    print("Stage 4h: low speeds by hand on " + ", ".join(bench.names) + ". A previous, B next, C go, D stop.")
    print("Settings: start at 1 to 10 percent (cyan), then turn(360) at 1 to 10 percent (yellow).")
    bench.step(0)
    await asyncio.gather(buttons_ab.run(), buttons_cd.run())


if __name__ == "__main__":
    asyncio.run(main())
