"""Host check of ``code_stage4i.py`` (the hands-on tests) on the controller model of ``test_planetx_zero_read_gate.py``: the six steps, a
V2 step that completes on target, a V3 step whose held shaft ends in a ``MotorError``, and the retry of the motor construction after a failed first write."""

import asyncio
import importlib.util
import pathlib
import sys
import types

import pytest

from planetx import Nezha2, PlanetXSmartMotor
from test_planetx_zero_read_gate import healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

_ROOT = pathlib.Path(__file__).resolve().parent.parent


class _Dummy:  # any attribute, call or item of the display and LED modules
    def __getattr__(self, name):
        return _Dummy()

    def __call__(self, *args, **kwargs):
        return _Dummy()


class _Anything(types.ModuleType):
    def __getattr__(self, name):
        return _Dummy()


def _load(monkeypatch, model):
    monkeypatch.setitem(sys.modules, "supervisor", types.SimpleNamespace(ticks_ms=model.ticks_ms))
    for name in ("display", "leds"):
        monkeypatch.setitem(sys.modules, name, _Anything(name))
    spec = importlib.util.spec_from_file_location("code_stage4i", _ROOT / "code_stage4i.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ImportError as error:  # a board-only module the host cannot provide
        pytest.skip(f"code_stage4i.py does not import on the host: {error}")
    monkeypatch.setattr(module, "time", types.SimpleNamespace(monotonic_ns=lambda: int(model.now * 1_000_000)))
    return module


async def _settle(bench, limit_ms=60_000):
    for _ in range(limit_ms // 10):
        if bench.task is None:
            return
        await asyncio.sleep_ms(10)
    raise AssertionError("the step did not end")


async def test_a_v2_step_completes_on_target_and_reports_its_trace(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    assert len(bench_module.STEPS) == 15
    nezha.timed = True
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    assert bench.index == 6  # the first V1 step is selected at the start
    bench.index = 0
    bench.go()
    bench.go()  # a second C while the step runs is refused
    await _settle(bench)
    out = capsys.readouterr().out
    assert "busy: press D first" in out, out
    assert "RESULT step 1 M3 turn(360, CLOCKWISE, speed=30): completed, travel +360.0 deg of +360.0 (error +0.0)" in out, out
    assert "TRACE step 1: 0:+" in out and "+360.0" in out.split("TRACE step 1:")[-1], out
    healthy(nezha)


async def test_a_step_whose_shaft_is_held_ends_with_a_motor_error(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    bench.index = 5  # step 6, on M3
    nezha.timed = True
    bench.go()
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    for _ in range(20):  # into the turn, so the start check has passed; small steps, so that the polls of the turn run too
        await asyncio.sleep_ms(10)
    nezha.moving.pop(3)  # the shaft halts where the last look left it: held, as in V3
    for _ in range(100):
        await asyncio.sleep_ms(10)
    assert bench.task is None  # the library ended the turn: a shaft that stands still far from its target for half a second raises MotorError
    await _settle(bench)
    out = capsys.readouterr().out
    assert "RESULT step 6 M3 turn(1080, CLOCKWISE, speed=20): MotorError (motor M3 stopped" in out, out


async def test_a_v1_turn_and_go_home_report_the_count_and_the_jump(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    nezha.timed = True
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    for index in (6, 7, 8):  # go_home, 170 degrees clockwise, go_home
        bench.index = index
        bench.go()
        await _settle(bench)
    out = capsys.readouterr().out
    assert "RESULT step 7 M3 go_home(): completed" in out, out
    assert "RESULT step 8 M3 turn(170, CLOCKWISE, speed=30): completed, travel +170.0 deg of +170.0" in out, out
    line = next(line for line in out.splitlines() if line.startswith("RESULT step 9"))
    assert "count before +170.0, jump +1" in line and "count after +0.0" in line, line
    assert bench.jumps and 1400 <= bench.jumps[0] <= 1700, bench.jumps  # the model's jump: a few degrees short, capped near +157
    healthy(nezha)


async def test_the_construction_is_retried_after_a_on_a_failed_first_write(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    import planetx.motor as motor_module

    failures = [1]
    real_write_frame = motor_module._MotorController._write_frame

    def write_frame(self, frame):
        if failures[0]:
            failures[0] -= 1
            raise OSError(19, "No such device")
        real_write_frame(self, frame)

    monkeypatch.setattr(motor_module._MotorController, "_write_frame", write_frame)
    retry = [False]
    creating = asyncio.create_task(bench_module.create_motors(_Dummy(), retry))
    for _ in range(20):
        await asyncio.sleep_ms(10)
    assert not creating.done()
    assert "RESULT construct attempt 1: OSError" in capsys.readouterr().out
    assert not Nezha2.M3.in_use  # the failed attempt gave the port back
    retry[0] = True
    motors = await asyncio.wait_for(creating, 5)
    assert "RESULT construct attempt 2: ok" in capsys.readouterr().out
    for motor in motors:
        motor.deinit()
