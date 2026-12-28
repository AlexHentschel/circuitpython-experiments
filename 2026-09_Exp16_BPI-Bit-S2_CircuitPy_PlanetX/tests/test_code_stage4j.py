"""Host check of the board bench ``code_stage4j.py`` (moves of 1 to 3 degrees) on the controller model of ``test_planetx_zero_read_gate.py``.

The model is not the board: its count has no noise and its relative move runs at a constant speed from the frame on, so a small move always covers
its amount. These tests check that the bench runs to its end on a virtual clock, keeps the library's pauses, measures the move from the move frame,
prints the table and the speed-sign lines, and reports a move that does not turn the shaft; ``analyse`` and ``flags`` are checked on traces made by
hand.
"""

import asyncio
import importlib.util
import pathlib

from test_planetx_zero_read_gate import VirtualTimeLoop, healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

from planetx import CLOCKWISE, COUNTERCLOCKWISE, Nezha2, PlanetXSmartMotor


def _load_bench():
    path = pathlib.Path(__file__).parent.parent / "code_stage4j.py"
    spec = importlib.util.spec_from_file_location("code_stage4j", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _run(nezha, bench, monkeypatch):
    monkeypatch.setattr(bench, "_ticks_ms", nezha.ticks_ms)
    nezha.timed = True
    loop = VirtualTimeLoop()
    nezha.follow(loop)
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    try:
        return loop.run_until_complete(asyncio.wait_for(bench.run(motors), 3600))
    finally:
        loop.close()


def test_the_bench_runs_to_its_end_on_the_model_and_prints_the_table(nezha, capsys, monkeypatch):  # noqa: F811
    """54 moves per motor, each 1 to 3 degrees clockwise or counterclockwise at 10, 50 and 100 percent, every one covering its amount; the table
    has 6 rows per motor with 3 repetitions in each cell; the speed-sign lines show the model's speed reply of 0; the controller stays healthy."""
    bench = _load_bench()
    rig = _run(nezha, bench, monkeypatch)
    output = capsys.readouterr().out
    assert rig.moves == [54, 54] and rig.failed == 0 and not rig.dead, output[-3000:]
    assert output.rstrip().splitlines()[-1].startswith("RESULT SMALLTURN PASS")
    assert output.count("[4j] M3 cw 2deg s50") == 3 and output.count("[4j] M4 ccw 3deg s100") == 3
    assert "[4j]   1deg cw : 10/10/10 | 10/10/10 | 10/10/10" in output
    assert "[4j]   3deg ccw: 30/30/30 | 30/30/30 | 30/30/30" in output
    assert output.count("SPEEDSIGN") == 4
    for line in output.splitlines():
        if line.startswith("[4j] M") and " want=" in line:
            assert line.endswith(" ok"), line
    healthy(nezha)


def test_a_move_that_does_not_turn_the_shaft_fails_the_run(nezha, capsys, monkeypatch):  # noqa: F811
    """A controller that drops every relative move of 3 degrees or less (the spread moves still turn): each move is flagged ``NOMOVE`` and
    ``SLOW`` (the shaft never covers half its amount), the result line says FAIL, and the bench still ends."""
    bench = _load_bench()
    original = nezha.writeto

    def drop_moves(address, buf):
        frame = bytes(buf)
        if frame[4] != 0x70 or frame[6] != 2 or ((frame[5] << 8) | frame[7]) > 3:
            original(address, buf)

    monkeypatch.setattr(nezha, "writeto", drop_moves)
    rig = _run(nezha, bench, monkeypatch)
    output = capsys.readouterr().out
    assert rig.failed == 108
    assert "NOMOVE SLOW" in output
    assert output.rstrip().splitlines()[-1].startswith("RESULT SMALLTURN FAIL")


def test_analyse_reads_a_clean_move():
    """A 2 degree clockwise move: still at the start, 6 tenths 12 ms after the frame, 20 at 26 ms, then flat."""
    bench = _load_bench()
    times = [4, 12, 20, 28, 36, 44, 52, 60]
    counts = [1000, 1006, 1015, 1020, 1020, 1021, 1020, 1020]
    delay, end, rule, at, still = bench.analyse(times, counts, 8, 1000, 1, 20)
    assert (delay, end) == (12, 20)
    assert (rule, at) == (52, 20)  # the quiet stretch starts at 28 ms (progress 20 >= 10) and lasts 24 ms by the read at 52
    assert still == 28
    assert bench.flags(20, "", delay, end, rule, at, 0) == ""


def test_analyse_counterclockwise_and_a_move_that_never_happens():
    bench = _load_bench()
    times = [4, 12, 20, 28, 36, 44, 52, 60]
    counts = [1000, 999, 1001, 1000, 1000, 999, 1000, 1001]
    delay, end, rule, at, still = bench.analyse(times, counts, 8, 1000, -1, 20)
    assert (delay, rule, at) == (None, None, None) and end == 0
    assert bench.flags(20, "", delay, end, rule, at, 0) == "NOMOVE SLOW"
    counts = [1000, 994, 985, 980, 980, 980, 981, 980]
    delay, end, rule, at, still = bench.analyse(times, counts, 8, 1000, -1, 20)
    assert (delay, end, rule, at) == (12, 20, 52, 19)


def test_flags_name_each_way_a_move_can_go_wrong():
    bench = _load_bench()
    assert bench.flags(10, "MotorError", None, 0, None, None, 0) == "ERR:MotorError NOMOVE SLOW"
    assert bench.flags(10, "", 10, 45, 40, 12, 0) == "OVER PREM"
    assert bench.flags(30, "", 10, 30, 400, 30, 5) == "SLOW LATE"
    assert bench.flags(10, "", 10, 5, 40, 5, 0) == ""  # exactly half counts as covered


def test_a_spread_move_that_raises_is_reported_and_the_bench_goes_on_to_the_next_motor(nezha, capsys, monkeypatch):  # noqa: F811
    """Every relative move is dropped, so the first spread turn raises ``MotorError`` (the shaft does not start): each motor prints one
    ``stopped by`` line, the run counts both as failed, and it ends with FAIL."""
    bench = _load_bench()
    original = nezha.writeto

    def drop_moves(address, buf):
        if bytes(buf)[4] != 0x70:
            original(address, buf)

    monkeypatch.setattr(nezha, "writeto", drop_moves)
    rig = _run(nezha, bench, monkeypatch)
    output = capsys.readouterr().out
    assert rig.failed == 2 and rig.moves == [0, 0]
    assert output.count("stopped by MotorError") == 2
    assert output.rstrip().splitlines()[-1].startswith("RESULT SMALLTURN FAIL")
