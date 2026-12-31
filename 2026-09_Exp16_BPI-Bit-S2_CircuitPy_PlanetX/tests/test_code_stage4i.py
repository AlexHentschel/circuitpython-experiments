"""Host check of ``code_stage4i.py`` (the hands-on tests) on the controller model of ``test_planetx_zero_read_gate.py``: the 16 steps, a
V2 step that completes on target, the three V3 steps (a shaft held before the start, a brief brake that lets the turn complete, a shaft held in the
middle of the turn) with the result each is judged by, and the retry of the motor construction after a failed first write."""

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
    assert len(bench_module.STEPS) == 16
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


async def _into_the_turn(nezha, bench):
    """Press C on the selected step and let the turn run for 200 ms of model time, in small steps so that the polls of the turn run too."""
    bench.go()
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    for _ in range(20):
        await asyncio.sleep_ms(10)


def _record_results(bench):
    """Replace the green check and the red cross by a list of the verdicts (``True`` = good)."""
    shown = []

    async def show_result(good):
        shown.append(good)

    bench._show_result = show_result
    return shown


async def test_step_16_a_shaft_held_in_the_middle_of_the_turn_ends_with_the_stall_error_and_is_good(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    shown = _record_results(bench)
    bench.index = 15  # step 16, on M3
    nezha.timed = True
    await _into_the_turn(nezha, bench)
    nezha.moving.pop(3)  # the shaft halts where the last look left it: held, as in V3
    frames_before = len(nezha.frames)
    for _ in range(100):
        await asyncio.sleep_ms(10)
    assert bench.task is None  # the library ended the turn: a shaft that stands still far from its target for half a second raises MotorError
    await _settle(bench)
    out = capsys.readouterr().out
    assert "RESULT step 16 M3 turn(1080, CLOCKWISE, speed=20): MotorError (motor M3 stopped" in out and "degrees from its target" in out, out
    assert shown == [True]
    assert (0x5F, 3) in [frame[:2] for frame in nezha.frames[frames_before:]]  # the library stopped the motor: the shaft stays free when it is let go


async def test_step_16_with_the_shaft_held_before_the_start_is_not_good_the_start_check_raises(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    shown = _record_results(bench)
    bench.index = 15
    nezha.timed = True
    bench.go()
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    nezha.moving.pop(3)  # held before the shaft started
    await _settle(bench)
    out = capsys.readouterr().out
    assert "RESULT step 16 M3 turn(1080, CLOCKWISE, speed=20): MotorError (motor M3 does not turn" in out, out
    assert shown == [False]


async def test_step_5_a_shaft_held_before_the_start_ends_with_the_start_check_error_and_is_good(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    shown = _record_results(bench)
    bench.index = 4
    nezha.timed = True
    bench.go()
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    nezha.moving.pop(3)
    await _settle(bench)
    out = capsys.readouterr().out
    assert "RESULT step 5 M3 turn(720, CLOCKWISE, speed=20): MotorError (motor M3 does not turn" in out, out
    assert shown == [True]


async def test_step_6_a_brief_brake_lets_the_turn_complete_and_is_good(nezha, monkeypatch, capsys):  # noqa: F811
    """A finger on the shaft for 300 ms (the model halts the shaft, then lets it go on): shorter than half a second, so the turn completes."""
    bench_module = _load(monkeypatch, nezha)
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    shown = _record_results(bench)
    bench.index = 5  # step 6, on M3
    nezha.timed = True
    await _into_the_turn(nezha, bench)
    _, _, to_count, rate = nezha.moving[3]
    nezha.count(3)
    nezha.moving.pop(3)  # held
    held_until = nezha.now + 300
    while nezha.now < held_until:  # the clock is shared with the turn's own sleeps, so count in model time
        await asyncio.sleep_ms(10)
    assert bench.task is not None
    nezha.moving[3] = (nezha.now, nezha.angles[3], to_count, rate)  # let go: the shaft goes on to its target
    await _settle(bench)
    out = capsys.readouterr().out
    assert "RESULT step 6 M3 turn(1080, CLOCKWISE, speed=20): completed" in out, out
    assert shown == [True]


async def test_step_6_with_the_shaft_held_for_good_ends_with_the_stall_error_and_is_not_good(nezha, monkeypatch, capsys):  # noqa: F811
    """A brake that is not light (the shaft stands still for more than half a second) is a failed step 6: the red cross."""
    bench_module = _load(monkeypatch, nezha)
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    shown = _record_results(bench)
    bench.index = 5
    nezha.timed = True
    await _into_the_turn(nezha, bench)
    nezha.moving.pop(3)
    await _settle(bench)
    assert "RESULT step 6 M3 turn(1080, CLOCKWISE, speed=20): MotorError (motor M3 stopped" in capsys.readouterr().out
    assert shown == [False]


def test_the_v3_steps_are_shown_yellow_and_the_others_by_their_family(nezha, monkeypatch):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    colors = {"WHITE": "white", "YELLOW": "yellow", "CYAN": "cyan"}
    monkeypatch.setattr(bench_module.leds, "WHITE", colors["WHITE"], raising=False)
    monkeypatch.setattr(bench_module.leds, "YELLOW", colors["YELLOW"], raising=False)
    monkeypatch.setattr(bench_module.leds, "CYAN", colors["CYAN"], raising=False)
    shown = []
    screen = types.SimpleNamespace(render_number=lambda number, color: shown.append((number, color)))
    bench = bench_module.Bench([], screen)
    for index in range(len(bench_module.STEPS)):
        bench.index = index
        bench.show()
    families = {number: color for number, color in shown}
    assert [families[n] for n in (1, 4)] == ["cyan", "cyan"]
    assert [families[n] for n in (5, 6, 16)] == ["yellow", "yellow", "yellow"]
    assert [families[n] for n in range(7, 16)] == ["white"] * 9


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
