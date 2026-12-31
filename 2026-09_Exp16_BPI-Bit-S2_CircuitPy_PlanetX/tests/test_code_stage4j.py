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
    """72 moves per motor, each 1 to 3 degrees clockwise or counterclockwise at 8, 10, 50 and 100 percent, every one covering its amount; the table
    has 6 rows per motor with 3 repetitions in each cell; the speed-sign lines show the model's speed reply of 0; the controller stays healthy."""
    bench = _load_bench()
    rig = _run(nezha, bench, monkeypatch)
    output = capsys.readouterr().out
    assert rig.moves == [72, 72] and rig.failed == 0 and not rig.dead, output[-3000:]
    assert output.rstrip().splitlines()[-1].startswith("RESULT SMALLTURN PASS")
    assert output.count("[4j] M3 cw 2deg s50") == 3 and output.count("[4j] M4 ccw 3deg s100") == 3
    assert "[4j]   1deg cw : 10/10/10 | 10/10/10 | 10/10/10 | 10/10/10" in output
    assert "[4j]   3deg ccw: 30/30/30 | 30/30/30 | 30/30/30 | 30/30/30" in output
    assert output.count("SPEEDSIGN") == 4
    for line in output.splitlines():
        if line.startswith("[4j] M") and " want=" in line:
            assert line.endswith(" ok"), line
    healthy(nezha)


def test_a_move_that_does_not_turn_the_shaft_fails_the_run(nezha, capsys, monkeypatch):  # noqa: F811
    """A controller that drops every relative move of 3 degrees or less (the spread moves still turn): each move is flagged ``NOMOVE`` and
    ``SLOW`` (the shaft never covers half its amount), the result line says FAIL, and the bench still ends. The 96 moves of 2 and 3 degrees fail
    the run; the 48 of 1 degree are only counted."""
    bench = _load_bench()
    original = nezha.writeto

    def drop_moves(address, buf):
        frame = bytes(buf)
        if frame[4] != 0x70 or frame[6] != 2 or ((frame[5] << 8) | frame[7]) > 3:
            original(address, buf)

    monkeypatch.setattr(nezha, "writeto", drop_moves)
    rig = _run(nezha, bench, monkeypatch)
    output = capsys.readouterr().out
    assert rig.failed == 96 and rig.failed_1deg == 48
    assert "NOMOVE SLOW" in output
    assert output.rstrip().splitlines()[-1].startswith("RESULT SMALLTURN FAIL")


def test_analyse_reads_a_clean_move():
    """A 2 degree clockwise move: still at the start, 6 tenths 12 ms after the frame, 10 (half) at 20 ms, 20 at 28 ms, then flat."""
    bench = _load_bench()
    times = [4, 12, 20, 28, 36, 44, 52, 60]
    counts = [1000, 1006, 1010, 1020, 1020, 1021, 1020, 1020]
    delay, end, half, still = bench.analyse(times, counts, 8, 1000, 1, 20)
    assert (delay, half, end) == (12, 20, 20)
    assert still == 28
    assert bench.flags(20, "", end, half, 0) == ""


def test_analyse_counterclockwise_a_move_that_never_happens_and_a_late_half():
    bench = _load_bench()
    times = [4, 12, 20, 28, 36, 44, 52, 60]
    counts = [1000, 999, 1001, 1000, 1000, 999, 1000, 1001]
    delay, end, half, still = bench.analyse(times, counts, 8, 1000, -1, 20)
    assert (delay, half) == (None, None) and end == 0
    assert bench.flags(20, "", end, half, 0) == "NOMOVE SLOW"
    counts = [1000, 994, 985, 980, 980, 980, 981, 980]
    delay, end, half, still = bench.analyse(times, counts, 8, 1000, -1, 20)
    assert (delay, half, end) == (12, 20, 20)  # progress 6, 15, 20: half (10) is first reached by the read at 20 ms
    times = [4, 12, 160, 168]
    counts = [1000, 1000, 1011, 1012]
    delay, end, half, still = bench.analyse(times, counts, 4, 1000, 1, 20)
    assert half == 160 and bench.flags(20, "", end, half, 0) == "SLOW"


def test_flags_name_each_way_a_move_can_go_wrong():
    bench = _load_bench()
    assert bench.flags(10, "MotorError", 0, None, 0) == "ERR:MotorError NOMOVE SLOW"
    assert bench.flags(10, "", 45, 12, 0) == "OVER"
    assert bench.flags(30, "", 30, 400, 5) == "SLOW LATE"
    assert bench.flags(10, "", 5, 40, 0) == ""  # exactly half counts as covered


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


def test_the_announcer_gets_each_motor_port_and_then_the_verdict(nezha, capsys, monkeypatch):  # noqa: F811
    """``run`` tells its ``announce`` function the port of each motor before testing it, and ``"pass"`` at the end of a clean run."""
    bench = _load_bench()
    said = []
    monkeypatch.setattr(bench, "_ticks_ms", nezha.ticks_ms)
    nezha.timed = True
    loop = VirtualTimeLoop()
    nezha.follow(loop)
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    try:
        loop.run_until_complete(asyncio.wait_for(bench.run(motors, said.append), 3600))
    finally:
        loop.close()
    assert said == [3, 4, "pass"]


def test_a_dropped_move_of_1_degree_is_counted_and_does_not_fail_the_run(nezha, capsys, monkeypatch):  # noqa: F811
    """Only the 1 degree moves are dropped: the 48 are flagged and counted, moves of 2 and 3 degrees pass, so the verdict is PASS."""
    bench = _load_bench()
    original = nezha.writeto

    def drop_one_degree(address, buf):
        frame = bytes(buf)
        if frame[4] != 0x70 or frame[6] != 2 or ((frame[5] << 8) | frame[7]) != 1:
            original(address, buf)

    monkeypatch.setattr(nezha, "writeto", drop_one_degree)
    rig = _run(nezha, bench, monkeypatch)
    output = capsys.readouterr().out
    assert rig.failed == 0 and rig.failed_1deg == 48
    assert output.rstrip().splitlines()[-1].startswith("RESULT SMALLTURN PASS")
    assert "[4j] M3 cw 2deg s50 #1: want=20 delay=" in output and " half=" in output


class _FakeSwitch:
    def __init__(self):
        self.handler = None

    def on_pressed(self, handler):
        self.handler = handler


class _FakeButtons:
    def __init__(self):
        self.button_a = _FakeSwitch()
        self.running = False
        self.cancelled = False

    async def run(self):
        self.running = True
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            self.cancelled = True
            raise


class _FakeScreen:
    def __init__(self):
        self.scrolled = []
        self.cleared = False
        self.cancelled = False

    async def scroll_string(self, text, color, *, interval_ms, loop):
        self.scrolled.append((text, interval_ms, loop))
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            self.cancelled = True
            raise

    def clear(self):
        self.cleared = True


async def test_the_run_waits_for_button_a_and_scrolls_press_a_until_then(capsys, sleep_ms_shim):
    """``_wait_for_start`` scrolls ``PRESS A`` in a loop and does not return before button A is pressed; after the press it stops the scroll and the button
    task, and clears the display."""
    bench = _load_bench()
    screen, buttons = _FakeScreen(), _FakeButtons()
    waiting = asyncio.create_task(bench._wait_for_start(screen, buttons, (255, 150, 0)))
    for _ in range(5):
        await asyncio.sleep(0.01)
    assert not waiting.done() and buttons.running and screen.scrolled == [("PRESS A", 120, True)]
    buttons.button_a.handler()
    await asyncio.wait_for(waiting, 5)
    assert screen.cancelled and buttons.cancelled and screen.cleared
    assert "press button A" in capsys.readouterr().out
