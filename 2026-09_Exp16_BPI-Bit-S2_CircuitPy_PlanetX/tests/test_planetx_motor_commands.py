"""Commands of ``PlanetXSmartMotor`` that the review of ``lib/planetx/motor.py`` changed (``Notes/motor-review-todo.md``): a command on a deinitialized
motor, the plain ``start``, ``start(0)``, ``turn(0)``, ``turn`` in ``SECONDS``, and ``go_to`` with a forced direction next to its target.

They run on the controller model of ``test_planetx_zero_read_gate.py``: a shaft at the count 1000 that starts at once.
"""

import pytest
from test_planetx_zero_read_gate import bounded, healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

import asyncio

from planetx import CLOCKWISE, COUNTERCLOCKWISE, DEGREES, SECONDS, SHORTEST, TURNS, MotorError, Nezha2, PlanetXSmartMotor


def _opcodes(nezha, port=3):
    return [opcode for opcode, frame_port, _ in nezha.frames if frame_port == port]


# --- a command on a deinitialized motor ---


@pytest.mark.parametrize(
    "command",
    [
        lambda motor: motor.start(10, CLOCKWISE),
        lambda motor: motor.turn(90, CLOCKWISE),
        lambda motor: motor.go_to(90),
        lambda motor: motor.go_zero(),
        lambda motor: motor.go_home(),
        lambda motor: motor.set_zero(),
        lambda motor: motor.set_zero(10, stop_settle=False),
        lambda motor: motor.angle(),
        lambda motor: motor.wait_for_halt(),
    ],
    ids=["start", "turn", "go_to", "go_zero", "go_home", "set_zero", "set_zero_degrees", "angle", "wait_for_halt"],
)
async def test_a_command_on_a_deinitialized_motor_raises_and_sends_nothing(nezha, command):
    """``RuntimeError`` before the command takes the motor or touches the controller: no frame, no read request."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor.deinit()
    token = motor._token
    frames = len(nezha.frames)
    with pytest.raises(RuntimeError, match="deinitialized"):
        result = command(motor)
        if hasattr(result, "__await__"):
            await bounded(result)
    assert len(nezha.frames) == frames
    assert motor._token is token  # the command did not even take a token


# --- start is a plain call ---


def test_start_is_not_a_coroutine(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = motor.start(30, CLOCKWISE)
    assert token is motor._token and not token.is_expired and not token.was_completed
    assert _opcodes(nezha)[-1] == 0x60


async def test_start_refused_during_go_home_leaves_the_token_of_go_home_alone(nezha):
    nezha.angles[3] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    refused = []

    async def starter():
        await asyncio.sleep_ms(100)
        try:
            motor.start(30, CLOCKWISE)
        except MotorError as error:
            refused.append(str(error))

    task = asyncio.create_task(starter())
    token = await bounded(motor.go_home())
    await task
    assert refused and "M3" in refused[0] and "go_home" in refused[0]
    assert token.was_completed and not token.is_expired
    assert 0x60 not in _opcodes(nezha)


# --- start(0) is a stop ---


def test_start_0_sends_the_stop_frame_of_stop(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    first = motor.start(30, CLOCKWISE)
    token = motor.start(0, CLOCKWISE)
    assert _opcodes(nezha) == [0x60, 0x5F]  # the stop frame, not a start frame with speed 0
    assert first.is_expired and token is motor._token and not token.is_expired and not token.was_completed


async def test_start_0_during_go_home_is_dropped_like_stop_and_does_not_raise(nezha):
    nezha.angles[3] = 1500
    motor = PlanetXSmartMotor(port=Nezha2.M3)

    async def starter():
        await asyncio.sleep_ms(100)
        motor.start(0, CLOCKWISE)

    task = asyncio.create_task(starter())
    token = await bounded(motor.go_home())
    await task
    assert token.is_expired and token.was_completed  # the drive home finished on its own; the stop took the motor and sent nothing
    assert _opcodes(nezha).count(0x5F) == 0 and nezha.lost_commands == []


# --- turn(0) ---


@pytest.mark.parametrize("unit", [DEGREES, TURNS, SECONDS])
async def test_turn_0_turns_nothing_sends_nothing_and_completes_at_once(nezha, unit):
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    running = motor.start(30, CLOCKWISE)
    frames = len(nezha.frames)
    began = nezha.now
    token = await bounded(motor.turn(0, COUNTERCLOCKWISE, unit=unit))
    assert token.was_completed and not token.is_expired and running.is_expired
    assert len(nezha.frames) == frames  # no stop, no speed, no move, no read request
    assert nezha.now == began


# --- turn in SECONDS ---


async def test_a_timed_turn_stops_a_running_shaft_first_and_waits_for_it_to_stand_still(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor.start(30, CLOCKWISE)
    token = await bounded(motor.turn(1, COUNTERCLOCKWISE, speed=50, unit=SECONDS))
    opcodes = _opcodes(nezha)
    assert opcodes[:2] == [0x60, 0x5F] and opcodes.index(0x70) > opcodes.index(0x5F)
    assert opcodes[opcodes.index(0x5F) + 1 : opcodes.index(0x70)].count(0x46) >= 2  # reads until the count stood still
    assert token.was_completed and not token.is_expired
    healthy(nezha)


async def test_a_timed_turn_has_no_start_check(nezha, monkeypatch):
    """A move that never starts (empty port, held shaft) ends the timed turn after its seconds, without ``MotorError``."""
    original = nezha.writeto

    def writeto(address, buf):
        if bytes(buf)[4] != 0x70:
            original(address, buf)
        else:
            nezha.frames.append((0x70, bytes(buf)[2], nezha.now))

    monkeypatch.setattr(nezha, "writeto", writeto)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    began = nezha.now
    token = await bounded(motor.turn(2, CLOCKWISE, unit=SECONDS))
    assert token.was_completed and 2000 <= nezha.now - began < 2200
    assert _opcodes(nezha).count(0x70) == 1 and _opcodes(nezha).count(0x5F) == 0


# --- go_to with a forced direction next to its target ---


@pytest.mark.parametrize("direction", [SHORTEST, CLOCKWISE, COUNTERCLOCKWISE])
@pytest.mark.parametrize("count", [996, 1000, 1004])
async def test_go_to_within_half_a_degree_completes_at_once_whatever_the_direction(nezha, direction, count):
    """The target is the angle 100 (the count 1000). A shaft 0.4 degrees to either side does not turn, and a forced direction does not turn it
    almost a full turn the other way round."""
    nezha.angles[3] = count
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = await bounded(motor.go_to(100, direction))
    assert token.was_completed and not token.is_expired
    assert 0x70 not in _opcodes(nezha) and nezha.angles[3] == count


@pytest.mark.parametrize(
    ("count", "direction", "turned"),
    [
        (995, SHORTEST, 10),  # 0.5 degrees away: not within half a degree, one degree is sent (the frame carries whole degrees)
        (1005, SHORTEST, -10),
        (995, CLOCKWISE, 10),
        (1005, COUNTERCLOCKWISE, -10),
        (995, COUNTERCLOCKWISE, -3600),  # the long way round, as asked: 359.5 degrees round up to the 360 of the frame
        (1005, CLOCKWISE, 3600),
    ],
)
async def test_go_to_half_a_degree_away_still_turns(nezha, count, direction, turned):
    nezha.angles[3] = count
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = await bounded(motor.go_to(100, direction, speed=50))
    assert token.was_completed
    assert nezha.angles[3] - count == turned


# --- the bench experiment that runs these paths on the board ---


async def test_bench_experiment_14_passes_on_the_model(nezha, monkeypatch):
    """``code_stage4c.py`` E14 on the model: every check of the five steps holds. The model has no empty port M1 (it answers like a motor), so the
    timed turn there only shows that no ``MotorError`` is raised."""
    import types

    from test_planetx_zero_read_gate import _bench_with_stub_display

    bench = _bench_with_stub_display(nezha, monkeypatch)
    monkeypatch.setattr(bench, "time", types.SimpleNamespace(monotonic_ns=lambda: int(nezha.now * 1_000_000)))
    nezha.timed = True
    nezha.start_moves = True
    monkeypatch.setattr(bench, "_E14_STOP_FIRST_MS", 15)  # the model stops a shaft at once, so its settle is short
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(stop=lambda: None),
        begin=lambda steps: None, advance=lines.append, say=lines.append,
    )
    verdict, summary = await asyncio.wait_for(bench.exp14_command_paths(rig), 120)
    assert verdict == "PASS", (summary, lines)
    assert sum("MotorError" in line for line in lines) == 1, lines  # the refused start of M3 during its drive home
    healthy(nezha)
