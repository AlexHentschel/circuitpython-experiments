"""Host check of ``code_stage4h.py`` (low speeds by hand) on the controller model of ``test_planetx_zero_read_gate.py``: the twenty
settings, a ``start`` run stopped with D, and a ``turn(360)`` run that ends by itself, each with its ``RESULT`` lines."""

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
    spec = importlib.util.spec_from_file_location("code_stage4h", _ROOT / "code_stage4h.py")
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ImportError as error:  # a board-only module the host cannot provide
        pytest.skip(f"code_stage4h.py does not import on the host: {error}")
    monkeypatch.setattr(module, "time", types.SimpleNamespace(monotonic_ns=lambda: int(model.now * 1_000_000)))
    return module


async def test_the_bench_runs_start_and_turn_and_reports_each_motor(nezha, monkeypatch, capsys):  # noqa: F811
    bench_module = _load(monkeypatch, nezha)
    import planetx.motor as motor_module

    monkeypatch.setattr(motor_module, "_ensure_valid_speed", motor_module._ensure_valid_speed)  # the library's check comes back after the test
    bench_module.allow_low_speeds()  # as ``main`` does: the bench uses speeds below the library's lowest one
    assert len(bench_module.SETTINGS) == 20
    assert bench_module.SETTINGS[0] == ("start", 1) and bench_module.SETTINGS[-1] == ("turn", 10)
    nezha.timed = True
    bench = bench_module.Bench([PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)], _Dummy())
    bench.step(-1)  # wraps around to turn(360) at 10 percent
    assert bench_module.SETTINGS[bench.index] == ("turn", 10)
    await bench.go()
    await asyncio.wait_for(bench.task, 30)  # 360 degrees at 90 degrees per second on the model
    for _ in range(200):  # the report waits for the coast and shows its result
        await asyncio.sleep_ms(10)
    bench.step(1)  # start at 1 percent; a start run on the model has no timed movement, only the flow is checked
    await bench.go()
    await asyncio.sleep_ms(500)
    bench.stop()
    for _ in range(200):
        await asyncio.sleep_ms(10)
    out = capsys.readouterr().out
    assert out.count("RESULT turn 10% M") == 2 and "completed, +360.0 deg" in out, out
    assert out.count("RESULT start 1% M") == 2, out
    healthy(nezha)


def test_speed_of(nezha, monkeypatch):  # noqa: F811
    speed_of = _load(monkeypatch, nezha).speed_of
    assert speed_of(900, 1000) == 90.0
    assert speed_of(5, 0) == 0.0
