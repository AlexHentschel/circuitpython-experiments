"""A ``turn`` right after a fast short move that has arrived, and a shaft that stands still before its target, on the controller model.

The case (``Notes/motor-turn-after-arrival-hang.md``): a fast short move counts as arrived while the shaft still runs on. The next move reads its start
count during that run-on, but the Nezha ends a relative move at the true position when the frame arrives plus the amount, so the move can end more
than ``_ARRIVED_TOLERANCE`` short of the library's target, and the wait used to run for ever. Two rules now cover it: a start read that follows an arrival
closely waits until the shaft stands still (``_ARRIVAL_SETTLE_MS``), and a shaft that has started and then stands still ends the wait: within
``_NEAR_STOP_TENTHS`` of its target after ``_NEAR_STOP_MS``, farther away after ``_STALL_MS`` with a stop and ``MotorError``.

Model options used here (``test_planetx_zero_read_gate.NezhaModel``): ``timed`` (moves take time); ``settle_after_move`` (a move runs on past its end
and comes back); ``start_shift`` (the shaft stands this far from where the last read said when the next move frame arrives: the board's miss, set
directly). ``_old_library`` switches the new rules off by their constants.
"""

import asyncio

import pytest

import planetx.motor as motor_module
from planetx import CLOCKWISE, COUNTERCLOCKWISE, MotorError, Nezha2, PlanetXSmartMotor
from test_planetx_zero_read_gate import end, healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

_SHORT = 45  # degrees at full speed: about 50 ms on the model
_LONG = 360  # degrees at 30 percent: about 1.3 s on the model
_MISS = 45  # tenths: the shaft stands 4.5 degrees behind its start read when the move frame arrives (board run 42: 3.1 to 5.0 degrees short)


def _old_library(monkeypatch):
    """The library before the fix: no wait after an arrival, no exit for a shaft that stands still."""
    monkeypatch.setattr(motor_module, "_ARRIVAL_SETTLE_MS", 0)
    monkeypatch.setattr(motor_module, "_NEAR_STOP_TENTHS", 0)
    monkeypatch.setattr(motor_module, "_STALL_MS", 10**8)


def _record_starts(motor):
    """Wrap ``_halt_and_read_tenths`` of ``motor`` (an instance attribute) and return the list that collects the start counts it returns."""
    starts = []
    original = motor._halt_and_read_tenths

    async def recorder(token):
        count = await original(token)
        starts.append(count)
        return count

    motor._halt_and_read_tenths = recorder
    return starts


async def _run_until(nezha, task, limit_ms):
    """Let the event loop run until ``task`` is done or ``limit_ms`` of model time have passed; True if it is done."""
    deadline = nezha.now + limit_ms
    while not task.done() and nezha.now < deadline:
        await asyncio.sleep_ms(10)
    return task.done()


def _opcodes_since(nezha, index):
    return [opcode for opcode, _, _ in nezha.frames[index:]]


def _stopped_at(nezha, travel_tenths):
    """The model time at which a timed move of ``travel_tenths`` at the limit of its frame ends: its last move frame plus the travel at the limit's pace."""
    frame_time = max(time for opcode, _, time in nezha.frames if opcode == 0x70)
    return frame_time + travel_tenths / (nezha.limit_value / 100)


# --- the hang, and the stillness exit (C) ---


async def test_the_old_library_waits_for_ever_when_the_shaft_stands_behind_its_start_read(nezha, monkeypatch):
    """Board run 42 on the model: the move frame of the long turn finds the shaft 4.5 degrees behind the count that was read, so the move ends
    4.5 degrees short of the library's target, outside the arrival window of 3 degrees, and nothing ends the wait."""
    nezha.timed = True
    _old_library(monkeypatch)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    starts = _record_starts(motor)
    await motor.turn(_SHORT, CLOCKWISE, speed=100)
    nezha.start_shift[3] = -_MISS
    task = asyncio.create_task(motor.turn(_LONG, CLOCKWISE, speed=30))
    assert not await _run_until(nezha, task, 4000)  # the turn takes 1.3 s
    assert nezha.count(3) == starts[1] + 10 * _LONG - _MISS
    await end(task)


async def test_a_shaft_that_stands_still_within_10_degrees_of_its_target_completes_the_turn_40_ms_later(nezha, monkeypatch):
    """The stillness exit alone (the wait after an arrival is off): the long turn of the previous test ends 40 to 80 ms after the shaft stopped,
    and the reads in that window follow each other at once (each read takes about 14 ms on the model)."""
    nezha.timed = True
    monkeypatch.setattr(motor_module, "_ARRIVAL_SETTLE_MS", 0)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    starts = _record_starts(motor)
    await motor.turn(_SHORT, CLOCKWISE, speed=100)
    nezha.start_shift[3] = -_MISS
    token = await asyncio.wait_for(motor.turn(_LONG, CLOCKWISE, speed=30), 5)
    assert token.was_completed
    assert nezha.count(3) == starts[1] + 10 * _LONG - _MISS
    waited = nezha.now - _stopped_at(nezha, 10 * _LONG - _MISS)
    assert motor_module._NEAR_STOP_MS <= waited <= motor_module._NEAR_STOP_MS + 40, waited
    reads = [time for opcode, _, time in nezha.frames if opcode == 0x46 and time > nezha.now - waited]
    assert len(reads) >= 4 and max(b - a for a, b in zip(reads, reads[1:])) < 20, reads  # back to back, not every 29 ms
    healthy(nezha)


async def test_slow_polls_do_not_shorten_the_stillness_window(nezha, monkeypatch):
    """With the fast polling off the reads are about 43 ms apart: the exit still comes no earlier than 40 ms after the first read that saw the
    shaft at its end."""
    nezha.timed = True
    monkeypatch.setattr(motor_module, "_ARRIVAL_SETTLE_MS", 0)
    monkeypatch.setattr(motor_module, "_NEAR_MS", 0)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(_SHORT, CLOCKWISE, speed=100)
    nezha.start_shift[3] = -_MISS
    token = await asyncio.wait_for(motor.turn(_LONG, CLOCKWISE, speed=30), 5)
    assert token.was_completed
    stopped = _stopped_at(nezha, 10 * _LONG - _MISS)
    first_equal = min(time for opcode, _, time in nezha.frames if opcode == 0x46 and time >= stopped)
    assert nezha.now - first_equal >= motor_module._NEAR_STOP_MS
    healthy(nezha)


async def test_a_shaft_held_far_from_its_target_is_stopped_after_half_a_second_and_raises(nezha):
    """The shaft halts 90 degrees into a turn of 360 and stays still (held or blocked): after 500 ms the motor gets a stop frame and the call
    raises ``MotorError`` with the distance to the target; the token is not completed."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    task = asyncio.create_task(motor.turn(360, CLOCKWISE, speed=50))
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    for _ in range(20):  # 200 ms into the turn (about 90 of 360 degrees), in small steps so that its polls run too
        await asyncio.sleep_ms(10)
    held_at = nezha.now
    nezha.moving.pop(3)  # the shaft halts where the last look left it
    assert await _run_until(nezha, task, 2000)
    with pytest.raises(MotorError, match=r"M3 stopped \d+\.\d degrees before its target: is the shaft held or blocked"):
        task.result()
    assert nezha.frames[-1][:2] == (0x5F, 3)
    assert 500 <= nezha.frames[-1][2] - held_at <= 640
    assert not motor._token.was_completed
    healthy(nezha)


async def test_a_brief_stop_far_from_the_target_does_not_end_the_turn(nezha):
    """A finger on the shaft for 300 ms (the model halts the shaft, then lets it go on): the stillness is shorter than 500 ms, the turn completes."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    task = asyncio.create_task(motor.turn(180, CLOCKWISE, speed=50))
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    for _ in range(10):
        await asyncio.sleep_ms(10)
    _, _, to_count, rate = nezha.moving[3]
    nezha.count(3)
    nezha.moving.pop(3)  # held
    held_until = nezha.now + 300
    while nezha.now < held_until:  # the clock is shared with the turn's own sleeps, so count in model time
        await asyncio.sleep_ms(10)
    assert not task.done()
    nezha.moving[3] = (nezha.now, nezha.angles[3], to_count, rate)  # let go: the shaft goes on to its target
    assert await _run_until(nezha, task, 3000)
    assert task.result().was_completed
    assert 0x5F not in _opcodes_since(nezha, 0)
    healthy(nezha)


async def test_a_shaft_that_creeps_far_from_its_target_is_not_stalled(nezha):
    """Still means within 0.2 degrees of the first read of a stretch: a shaft that creeps at 0.5 degrees per second, 0.2 degrees in 400 ms,
    is not held, so the turn runs on for more than the 500 ms of the stall check."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    task = asyncio.create_task(motor.turn(360, CLOCKWISE, speed=50))
    while 0x70 not in [opcode for opcode, _, _ in nezha.frames]:
        await asyncio.sleep_ms(5)
    for _ in range(10):
        await asyncio.sleep_ms(10)
    _, _, to_count, _ = nezha.moving[3]
    nezha.count(3)
    nezha.moving[3] = (nezha.now, nezha.angles[3], to_count, 0.05)  # 0.05 tenths per ms
    assert not await _run_until(nezha, task, 1500)
    assert 0x5F not in _opcodes_since(nezha, 0)
    await end(task)


# --- the wait for stillness after a recent arrival (B) ---


async def _short_turn_with_run_on_then_turn(nezha, motor):
    """``turn(45)`` at full speed, whose shaft runs on 15 degrees past its end and comes back within 150 ms, then at once ``turn(90)``.
    Returns the start count of the second turn and the opcodes of the frames from its start on."""
    nezha.timed = True
    nezha.settle_after_move[3] = (150, 150)
    starts = _record_starts(motor)
    await motor.turn(_SHORT, CLOCKWISE, speed=100)
    del nezha.settle_after_move[3]
    index = len(nezha.frames)
    task = asyncio.create_task(motor.turn(90, CLOCKWISE, speed=100))
    assert await _run_until(nezha, task, 3000)
    return starts[1], _opcodes_since(nezha, index)


async def test_without_the_wait_the_next_turn_reads_its_start_while_the_shaft_is_still_running_on(nezha, monkeypatch):
    """The comparison for the next test: with the wait off, the start read of the second turn lies above the rest position of the first."""
    monkeypatch.setattr(motor_module, "_ARRIVAL_SETTLE_MS", 0)
    rest = nezha.angles[3] + 10 * _SHORT
    start, opcodes = await _short_turn_with_run_on_then_turn(nezha, PlanetXSmartMotor(port=Nezha2.M3))
    assert start > rest, (start, rest)
    assert opcodes[:2] == [0x46, 0x70]  # one start read, no stop


async def test_a_turn_right_after_an_arrival_reads_its_start_when_the_shaft_stands_still_and_sends_no_stop(nezha):
    """The same two turns with the wait: the second turn reads until the shaft stands still (a few reads, about 20 ms of stillness), so its start
    is the rest position of the first turn, and no stop frame goes out."""
    rest = nezha.angles[3] + 10 * _SHORT
    start, opcodes = await _short_turn_with_run_on_then_turn(nezha, PlanetXSmartMotor(port=Nezha2.M3))
    assert start == rest
    assert 0x5F not in opcodes
    assert opcodes.index(0x70) >= 3 and set(opcodes[: opcodes.index(0x70)]) == {0x46}  # reads only until the move, no stop
    healthy(nezha)


async def test_a_turn_right_after_an_arrival_waits_for_the_shaft_to_stand_still_before_it_reads_its_start(nezha):
    """Right after an arrival the next turn reads back to back until the shaft has stood still for 20 ms, and sends no stop."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(90, CLOCKWISE)
    index = len(nezha.frames)
    await motor.turn(45, COUNTERCLOCKWISE)
    opcodes = _opcodes_since(nezha, index)
    assert 0x5F not in opcodes
    assert opcodes[0] == 0x46 and opcodes.count(0x46) >= 3
    reads = [time for opcode, _, time in nezha.frames[index:] if opcode == 0x46]
    move = next(time for opcode, _, time in nezha.frames[index:] if opcode == 0x70)
    assert move - reads[0] >= 20  # the stillness window of 20 ms
    healthy(nezha)


async def test_a_shaft_turned_by_hand_after_an_arrival_is_stopped_and_settled_and_raises_as_before(nezha):
    """The wait for stillness gives up after 1 s (the shaft never stands still), then the library stops the motor and settles for another second:
    ``MotorError`` after about 2 s, no move frame."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(90, CLOCKWISE)
    nezha.hand_turned.add(3)
    index = len(nezha.frames)
    started = nezha.now
    with pytest.raises(MotorError, match="did not stand still"):
        await motor.turn(45, COUNTERCLOCKWISE)
    assert 2000 <= nezha.now - started < 2250
    opcodes = _opcodes_since(nezha, index)
    assert opcodes.count(0x5F) == 1 and 0x70 not in opcodes
    assert opcodes.index(0x5F) > 20  # reads first, the stop after the first second
    assert motor._at_rest_from is None  # the shaft was stopped, not seen at rest: the next command stops and settles first
    healthy(nezha)


async def test_a_small_move_does_not_count_as_an_arrival_the_next_turn_still_stops_and_settles(nezha):
    """A move of 3 degrees ends at half its amount while the shaft turns on: ``_at_rest_from`` stays ``None``, so the next move stops the shaft first."""
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(3, CLOCKWISE, speed=100)
    assert motor._at_rest_from is None
    index = len(nezha.frames)
    await motor.turn(90, CLOCKWISE, speed=100)
    assert 0x5F in _opcodes_since(nezha, index)[:3]
    healthy(nezha)


async def test_set_zero_after_an_arrival_takes_the_zero_mark_from_the_settled_count(nezha, monkeypatch):
    """``set_zero()`` right after a short move: the zero mark is the rest position of the shaft, not a count read while it still ran on."""
    nezha.timed = True
    nezha.settle_after_move[3] = (150, 150)
    rest = nezha.angles[3] + 10 * _SHORT
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    await motor.turn(_SHORT, CLOCKWISE, speed=100)
    await motor.set_zero()
    assert motor._zero_offset == rest % 3600
    healthy(nezha)


async def test_the_rest_tick_is_none_while_the_controller_may_drive_the_shaft_and_a_tick_after_a_finished_move(nezha):
    """``_at_rest_from``: a new motor of the fixture stands still (a tick that has passed); ``start`` makes it ``None``; ``stop`` leaves it;
    a ``turn`` that arrives sets it ``_ARRIVAL_SETTLE_MS`` ahead, and it runs out as the model time passes."""
    settle = motor_module._ARRIVAL_SETTLE_MS
    mask = 0x1FFFFFFF
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    assert (nezha.ticks_ms() - motor._at_rest_from) & mask < settle  # the tick of the construction, not ahead of now
    motor.start(30, CLOCKWISE)
    assert motor._at_rest_from is None
    motor.stop()
    assert motor._at_rest_from is None  # a stop leaves the shaft coasting: the next move stops and settles first
    token = await motor.turn(90, CLOCKWISE)
    assert token.was_completed
    ahead = (motor._at_rest_from - nezha.ticks_ms()) & mask
    assert 0 < ahead <= settle, ahead  # the controller has finished, the shaft stands still from this tick on
    await asyncio.sleep_ms(settle)
    assert not 0 < (motor._at_rest_from - nezha.ticks_ms()) & mask <= settle  # the tick is reached or past: a move now reads its start once
    healthy(nezha)
