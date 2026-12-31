"""Moves of 5 degrees or less (``_SENT_ONLY``, ``_wait_turned``, ``_finish_move``) on the controller model of ``test_planetx_zero_read_gate.py``.

On the board (runs 26 to 28 of ``Notes/hardware/EF05071_speed-and-arrival-log.md``, hardware note C30) a move of 2 or 3 degrees always turned the shaft and covered half
of its amount within 54 ms; a move of 1 degree failed to turn it in 9 of 96 trials. So ``_wait_turned`` does not wait for a move of 1 degree or less
(``_SENT_ONLY``), counts a move of 2 to 5 degrees as arrived once half of it is covered, and keeps ``_ARRIVED_TOLERANCE`` (3 degrees) for longer moves; a small
move leaves ``_at_rest_from`` unset (``None``), so that the next move stops the shaft and waits for stillness before it reads its start.

The model's count has no noise, its shaft starts at once and runs at the speed limit, and the motor of the tests starts at the count 1000.
"""

import pytest
from test_planetx_zero_read_gate import bounded, healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

import asyncio

from planetx import CLOCKWISE, COUNTERCLOCKWISE, TURNS, MotorError, Nezha2, PlanetXSmartMotor

_START = 1000  # the count of every port of the model at the start
_SLOW = 8  # percent: at 8 percent the model's shaft needs 28 ms for 2 degrees, so a wait that ends at half ends in the middle of the move


def _progress(nezha, direction):
    """How far the shaft is from the start, in the direction of the move, in tenths of a degree, at the model's time now."""
    return (nezha.count(3) - _START) * (1 if direction == CLOCKWISE else -1)


def _drop_moves(nezha, monkeypatch):
    """A controller that loses every relative move: the shaft never turns."""
    original = nezha.writeto

    def writeto(address, buf):
        if bytes(buf)[4] != 0x70:
            original(address, buf)
        else:
            nezha.frames.append((0x70, bytes(buf)[2], nezha.now))

    monkeypatch.setattr(nezha, "writeto", writeto)


def _opcodes(nezha):
    return [opcode for opcode, port, _ in nezha.frames if port == 3]


@pytest.mark.parametrize("direction", [CLOCKWISE, COUNTERCLOCKWISE])
@pytest.mark.parametrize("degrees", [2, 3])
async def test_a_move_of_2_or_3_degrees_waits_for_the_shaft_and_returns_within_tenths_of_a_second(nezha, direction, degrees):
    """The shaft has covered at least half of the move when ``turn`` returns (before this change the call returned before the shaft had moved), the
    token is completed, and the call took less than 150 ms."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    began = nezha.now
    token = await bounded(motor.turn(degrees, direction, speed=_SLOW))
    assert token.was_completed and not token.is_expired
    assert degrees * 5 <= _progress(nezha, direction) <= degrees * 10
    assert nezha.now - began < 150
    healthy(nezha)


@pytest.mark.parametrize("degrees", [4, 5, 6, 7, 10, 36])
async def test_a_longer_move_returns_within_its_tolerance_of_its_end(nezha, degrees):
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = await bounded(motor.turn(degrees, CLOCKWISE, speed=_SLOW))
    assert token.was_completed
    assert degrees * 10 - min(degrees * 5, 30) <= _progress(nezha, CLOCKWISE) <= degrees * 10
    healthy(nezha)


# The tolerance itself: ``_wait_turned`` on scripted counts ends at the first read within ``min(half of the move, _ARRIVED_TOLERANCE)`` of the target.
# (amount in tenths, the reads after the start count 1000, the number of reads that ``_wait_turned`` makes)
_SCRIPTS = [
    (10, [1000, 1009, 1010], 0),  # 1 degree: no wait, no read
    (20, [1000, 1004, 1009, 1010, 1020], 4),  # 2 degrees: the shaft is within 1.0 degree of the target at 1010
    (30, [1000, 1010, 1014, 1015, 1030], 4),  # 3 degrees: within 1.5 degrees at 1015
    (40, [1000, 1019, 1020, 1040], 3),  # 4 degrees: within 2.0 at 1020
    (50, [1000, 1024, 1025, 1050], 3),  # 5 degrees: within 2.5 at 1025
    (60, [1000, 1029, 1030, 1060], 3),  # 6 degrees: 3.0, at 1030 (half and ``_ARRIVED_TOLERANCE`` coincide)
    (100, [1000, 1069, 1070, 1100], 3),  # 10 degrees: ``_ARRIVED_TOLERANCE`` (3 degrees) at 1070
]


@pytest.mark.parametrize("direction", [CLOCKWISE, COUNTERCLOCKWISE])
@pytest.mark.parametrize(("amount", "counts", "reads"), _SCRIPTS)
async def test_the_wait_ends_at_the_first_read_within_the_tolerance(nezha, monkeypatch, direction, amount, counts, reads):
    from planetx.motor import Token

    motor = PlanetXSmartMotor(port=Nezha2.M3)
    sign = 1 if direction == CLOCKWISE else -1
    script = iter(1000 + (count - 1000) * sign for count in counts)
    taken = []

    async def read_into(opcode, dest):
        count = next(script)
        taken.append(count)
        dest[:] = (count & 0xFFFFFFFF).to_bytes(4, "little")
        await asyncio.sleep_ms(4)

    monkeypatch.setattr(motor, "_read_into", read_into)
    await bounded(motor._wait_turned(Token(), 1000, 1000 + amount * sign))
    assert len(taken) == reads


@pytest.mark.parametrize("direction", [CLOCKWISE, COUNTERCLOCKWISE])
async def test_a_move_of_1_degree_is_sent_and_not_waited_for(nezha, monkeypatch, direction):
    """The shaft never turns (a lost move frame, as on the board in about 1 of 10): ``turn`` still returns at once, completed, with one move frame
    and no ``MotorError``, and it did not read the count after the frame."""
    _drop_moves(nezha, monkeypatch)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    began = nezha.now
    token = await bounded(motor.turn(1, direction, speed=_SLOW))
    reads_after_move = [opcode for opcode in _opcodes(nezha)[_opcodes(nezha).index(0x70) :] if opcode == 0x46]
    assert token.was_completed and not token.is_expired
    assert _opcodes(nezha).count(0x70) == 1 and reads_after_move == []
    assert nezha.now - began < 40
    healthy(nezha)


@pytest.mark.parametrize("degrees", [2, 3])
async def test_a_move_of_2_or_3_degrees_that_never_turns_the_shaft_raises_motor_error(nezha, monkeypatch, degrees):
    """The wait for half of the move never ends: after half a second the motor is stopped and ``MotorError`` is raised, as for any other move."""
    _drop_moves(nezha, monkeypatch)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    began = nezha.now
    with pytest.raises(MotorError, match="does not turn"):
        await bounded(motor.turn(degrees, CLOCKWISE, speed=_SLOW))
    assert 500 <= nezha.now - began < 700
    assert _opcodes(nezha)[-1] == 0x5F


@pytest.mark.parametrize(("degrees", "stays_set"), [(1, True), (2, True), (3, True), (4, False), (90, False)])
async def test_only_a_small_move_leaves_the_shaft_counted_as_possibly_moving(nezha, degrees, stays_set):
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await bounded(motor.turn(degrees, CLOCKWISE, speed=_SLOW))
    assert (motor._at_rest_from is None) is stays_set


@pytest.mark.parametrize("speed", [_SLOW, 100])
async def test_small_moves_back_and_forth_each_stop_the_shaft_first_and_never_hang(nezha, speed):
    """A wiggle: 2 and 3 degrees, clockwise then counterclockwise, ten times. Each move after the first sends a stop and waits for stillness
    before it reads its start, so the count it waits for is the one the shaft really reaches; no move hangs, and the shaft ends where it began."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    for _ in range(10):
        for degrees in (2, 3):
            for direction in (CLOCKWISE, COUNTERCLOCKWISE):
                token = await bounded(motor.turn(degrees, direction, speed=speed))
                assert token.was_completed
    opcodes = _opcodes(nezha)
    assert opcodes.count(0x70) == 40 and opcodes.count(0x5F) >= 39
    await bounded(motor.wait_for_halt())
    assert abs(nezha.count(3) - _START) <= 40  # the half-way waits leave up to 1.5 degrees of each move unfinished, never more
    healthy(nezha)


@pytest.mark.parametrize(("target", "away", "waits"), [(101, 1, False), (99, 1, False), (102, 2, True), (97, 3, True), (103, 3, True), (105, 5, True)])
async def test_go_to_follows_the_same_rule_by_distance(nezha, monkeypatch, target, away, waits):
    """The shaft stands at 100 degrees (the count 1000, zero mark 0). 1 degree away is sent and not waited for (the move frame is lost: no error),
    2 to 5 degrees away is waited for until half of the way is covered."""
    nezha.timed = True
    if not waits:
        _drop_moves(nezha, monkeypatch)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = await bounded(motor.go_to(target, speed=_SLOW))
    assert token.was_completed
    assert _opcodes(nezha).count(0x70) == 1
    if waits:
        assert away * 5 <= abs(nezha.count(3) - _START) <= away * 10
    healthy(nezha)


async def test_go_to_at_the_angle_sends_nothing(nezha):
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = await bounded(motor.go_to(100, speed=_SLOW))
    assert token.was_completed and 0x70 not in _opcodes(nezha)
