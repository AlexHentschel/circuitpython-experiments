"""Host check of the board benchmark ``code_bench_try.py``: it runs to its end and prints one line per case and the result lines."""

import importlib.util
import pathlib


def test_the_try_benchmark_runs_and_prints_its_results(capsys):
    path = pathlib.Path(__file__).parent.parent / "code_bench_try.py"
    spec = importlib.util.spec_from_file_location("code_bench_try", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module._N = 200
    values = module.run()
    out = capsys.readouterr().out.splitlines()
    assert set(values) == {"call", "try", "try-finally", "raise", "method-plain", "method-try"}
    assert out[-2].startswith("RESULT TRY INFO") and out[-1] == "END"
