"""On-device benchmark: what a ``try`` / ``except`` costs on CircuitPython. No motors and no wiring needed; runs once and prints.

Copied to the board as ``/code.py`` (the experiment log ``Notes/hardware/EF05071_speed-and-arrival-log.md`` records every run). The question
(section 6, item 8 of that log): the motor library wraps every I2C write in ``try`` / ``except OSError`` (``_MotorController.command``), so
that a failed write forgets the remembered target speed. What does the ``try`` cost when nothing is raised, and what does a raise cost?

Each loop runs ``_N`` iterations, five times; the result is the median time per iteration, in microseconds, minus the empty loop:

  call          a call of an empty function
  try           the same call inside ``try`` / ``except OSError`` (nothing raised)
  try-finally   the same call inside ``try`` / ``finally``
  raise         a function that raises ``OSError``, caught by ``except OSError`` around the call
  method-try    a method that does its work inside ``try`` / ``except`` (the shape of ``command``), against the same method without it

The last lines are ``RESULT TRY ...`` and ``END``.
"""

import time

_N = 5000
_ROUNDS = 5


def _nothing():
    pass


_ERROR = OSError(5, "Input/output error")


def _fails():
    raise _ERROR


class _Sender:
    def __init__(self):
        self.sent = 0
        self.known = 1

    def plain(self):
        self.sent += 1

    def guarded(self):
        try:
            self.sent += 1
        except OSError:
            self.known = None
            raise


def loop_empty(n):
    for _ in range(n):
        pass


def loop_call(n):
    for _ in range(n):
        _nothing()


def loop_try(n):
    for _ in range(n):
        try:
            _nothing()
        except OSError:
            pass


def loop_try_finally(n):
    for _ in range(n):
        try:
            _nothing()
        finally:
            pass


def loop_raise(n):
    for _ in range(n):
        try:
            _fails()
        except OSError:
            pass


_SENDER = _Sender()


def loop_method_plain(n):
    send = _SENDER.plain
    for _ in range(n):
        send()


def loop_method_try(n):
    send = _SENDER.guarded
    for _ in range(n):
        send()


def _median_us(loop):
    """Median microseconds per iteration of ``loop`` over ``_ROUNDS`` runs of ``_N`` iterations."""
    times = []
    for _ in range(_ROUNDS):
        t0 = time.monotonic_ns()
        loop(_N)
        times.append((time.monotonic_ns() - t0) / 1000 / _N)
    times.sort()
    return times[len(times) // 2]


def run():
    empty = _median_us(loop_empty)
    rows = [
        ("call", _median_us(loop_call) - empty),
        ("try", _median_us(loop_try) - empty),
        ("try-finally", _median_us(loop_try_finally) - empty),
        ("raise", _median_us(loop_raise) - empty),
        ("method-plain", _median_us(loop_method_plain) - empty),
        ("method-try", _median_us(loop_method_try) - empty),
    ]
    print(f"Benchmark try/except: {_N} iterations x {_ROUNDS} rounds, median, empty loop {empty:.2f} us per iteration subtracted")
    for name, value in rows:
        print(f"[TRY] {name}: {value:.2f} us")
    values = dict(rows)
    print(f"RESULT TRY INFO: try adds {values['try'] - values['call']:.2f} us to a call, try-finally {values['try-finally'] - values['call']:.2f} us, "
          f"a raise and catch costs {values['raise']:.2f} us, a guarded method {values['method-try'] - values['method-plain']:.2f} us more")
    print("END")
    return values


if __name__ == "__main__":
    run()
