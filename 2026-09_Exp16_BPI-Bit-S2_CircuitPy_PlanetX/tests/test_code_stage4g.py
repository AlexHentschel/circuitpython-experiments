"""Host check of the board probe ``code_stage4g.py`` on the controller model of ``test_planetx_zero_read_gate.py``.

The model is not the board: its target speed starts at 100 percent and only ``0x77`` changes it. So this test checks only that the whole probe
runs to its end on a virtual clock, keeps the library's pauses (the model would record a violation or die), reads back the model's values, and
leaves the marker setting behind.
"""

import importlib.util
import pathlib
import random
import sys
import types

from test_planetx_zero_read_gate import healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

_ROOT = pathlib.Path(__file__).parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _ROOT / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_probe_runs_to_its_end_on_the_model_and_reads_back_its_settings(nezha, capsys, monkeypatch):  # noqa: F811
    random.seed(7)
    nezha.timed = True
    helpers = _load("code_stage4f")
    monkeypatch.setitem(sys.modules, "code_stage4f", helpers)
    probe = _load("code_stage4g")
    clock = types.SimpleNamespace(monotonic_ns=lambda: int(nezha.now * 1000000), sleep=nezha.sleep)
    monkeypatch.setattr(helpers, "time", clock)

    def wait_until(deadline_ns):
        left = deadline_ns - clock.monotonic_ns()
        if left > 0:
            nezha.sleep(left / 1e9 + 1e-6)

    monkeypatch.setattr(helpers, "_wait_until", wait_until)
    probe.Nezha2.I2C.init()
    results = probe.run(probe.Nezha2.I2C.bus)
    output = capsys.readouterr().out
    assert "RESULT DEAD" not in output and "RESULT ERROR" not in output, output[-3000:]
    assert output.rstrip().splitlines()[-1].startswith("END")
    assert set(results) == {"P5", "P6", "P7"}
    assert "M3 100 percent" in results["P5"] and "M4 100 percent" in results["P5"], results["P5"]
    for changer in probe._P6_CHANGERS:
        assert f"{changer} 30/30" in results["P6"], results["P6"]
    assert nezha.limit_value == probe._MARKER * 9
    healthy(nezha)
