"""Host check of the board probe ``code_stage4f.py`` on the controller model of ``test_planetx_zero_read_gate.py``.

The model is not the board: its speed replies are 0, an absolute move arrives at once, and every speed-limit frame is one setting. So this test
checks only that the whole probe runs to its end on a virtual clock, keeps the library's pauses (the model would record a violation or die), and
prints a result line for each probe. It costs no board deployment to find a crash this way.
"""

import importlib.util
import pathlib
import random
import types

from test_planetx_zero_read_gate import healthy, nezha  # noqa: F401  (``nezha`` is a fixture)


def _load_probe():
    path = pathlib.Path(__file__).parent.parent / "code_stage4f.py"
    spec = importlib.util.spec_from_file_location("code_stage4f", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_probe_runs_to_its_end_on_the_model_and_keeps_the_pauses(nezha, capsys, monkeypatch):  # noqa: F811
    """The probe runs P4, P3, P1 and P2 on the model, with blocking waits on the model's clock, and ends with ``END``; no rule of the model
    is broken, and no ``RESULT DEAD`` or ``RESULT ERROR`` line appears."""
    random.seed(4)
    nezha.timed = True
    probe = _load_probe()
    clock = types.SimpleNamespace(monotonic_ns=lambda: int(nezha.now * 1000000), sleep=nezha.sleep)
    monkeypatch.setattr(probe, "time", clock)

    def wait_until(deadline_ns):
        left = deadline_ns - clock.monotonic_ns()
        if left > 0:
            nezha.sleep(left / 1e9 + 1e-6)

    monkeypatch.setattr(probe, "_wait_until", wait_until)
    probe.Nezha2.I2C.init()
    results = probe.run(probe.Nezha2.I2C.bus)
    output = capsys.readouterr().out
    assert "RESULT DEAD" not in output and "RESULT ERROR" not in output, output[-3000:]
    assert output.rstrip().splitlines()[-1].startswith("END")
    assert set(results) == {"P1", "P2", "P3", "P4"}
    assert "[P4] motor 3 #8" in output and "[P4] motor 4 #8" in output
    healthy(nezha)
