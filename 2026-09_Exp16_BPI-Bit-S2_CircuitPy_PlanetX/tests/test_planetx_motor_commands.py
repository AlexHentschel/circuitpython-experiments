"""Commands of ``PlanetXSmartMotor`` that the review of ``lib/planetx/motor.py`` changed (``Notes/motor-review-todo.md``): a command on a deinitialized
motor, the plain ``start``, the rejected ``start(0)``, ``turn(0)``, ``turn`` in ``SECONDS``, and ``go_to`` with a forced direction next to its target.

They run on the controller model of ``test_planetx_zero_read_gate.py``: a shaft at the count 1000 that starts at once.
``go_zero`` and a bad ``turn`` unit are covered here too.
"""

import pytest
from test_planetx_zero_read_gate import bounded, healthy, nezha  # noqa: F401  (``nezha`` is a fixture)

import asyncio

from planetx import CLOCKWISE, COUNTERCLOCKWISE, DEGREES, SECONDS, SHORTEST, TURNS, MotorError, Nezha2, PlanetXSmartMotor
from planetx.motor import _fill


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


# --- start(0) is rejected ---


def test_start_0_raises_and_sends_nothing_and_leaves_the_running_start_alone(nezha):
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    first = motor.start(30, CLOCKWISE)
    with pytest.raises(ValueError, match=r"call stop\(\)"):
        motor.start(0, CLOCKWISE)
    assert _opcodes(nezha) == [0x60]  # no stop frame and no start frame with speed 0
    assert not first.is_expired  # a rejected speed does not expire the running command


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


@pytest.mark.parametrize("unit", [99, "DEGREES"])
async def test_turn_rejects_a_bad_unit(nezha, unit):
    """``unit`` must be ``DEGREES``, ``TURNS`` or ``SECONDS``.

    - Covers: a bad unit falling through as degrees, or taking the motor before the raise.
    - How: a running ``start``; ``turn(..., unit=99)`` and ``unit="DEGREES"`` raise ``ValueError``; no new frame; the start stays current.
    """
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    running = motor.start(30, CLOCKWISE)
    frames = len(nezha.frames)
    with pytest.raises(ValueError, match="unit must be"):
        await bounded(motor.turn(10, CLOCKWISE, unit=unit))
    assert len(nezha.frames) == frames
    assert not running.is_expired


# --- go_zero ---


@pytest.mark.parametrize(
    ("direction", "end_count"),
    [
        (SHORTEST, 0),
        (COUNTERCLOCKWISE, 0),
        (CLOCKWISE, 3600),  # from 100 degrees the long way is 260 degrees clockwise: count 1000 + 2600
    ],
)
async def test_go_zero_turns_to_the_student_zero(nezha, direction, end_count):
    """``go_zero`` turns from the model start (count 1000, student angle 100) to the student zero.

    - Covers: ``go_zero`` calling ``go_to`` of a non-zero angle, or a forced ``CLOCKWISE`` taking the short way.
    - How: default start count 1000. ``SHORTEST`` and ``COUNTERCLOCKWISE`` end at count 0. ``CLOCKWISE`` ends at count 3600.
      ``angle() == 0`` alone would miss the long way, because 3600 tenths is student angle 0.
    """
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    assert nezha.angles[3] == 1000
    token = await bounded(motor.go_zero(direction))
    assert token.was_completed and not token.is_expired
    assert nezha.angles[3] == end_count
    assert await motor.angle() == 0
    assert 0x70 in _opcodes(nezha)
    healthy(nezha)


async def test_go_zero_default_is_the_shortest_way(nezha):
    """``go_zero()`` without a direction uses ``SHORTEST``.

    - Covers: the default taking the long way from 100 degrees.
    - How: ``go_zero()``; the count ends at 0, not 3600.
    """
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = await bounded(motor.go_zero())
    assert token.was_completed
    assert nezha.angles[3] == 0
    healthy(nezha)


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


async def test_a_timed_turn_whose_shaft_does_not_start_stops_the_motor_and_raises(nezha, monkeypatch):
    """A move that never starts (empty port, held shaft) is found out half a second after the move frame, also in the shortest timed turn."""
    original = nezha.writeto

    def writeto(address, buf):
        if bytes(buf)[4] != 0x70:
            original(address, buf)
        else:
            nezha.frames.append((0x70, bytes(buf)[2], nezha.now))

    monkeypatch.setattr(nezha, "writeto", writeto)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    with pytest.raises(MotorError, match="M3 does not turn"):
        await bounded(motor.turn(1, CLOCKWISE, unit=SECONDS))
    move = max(t for opcode, _, t in nezha.frames if opcode == 0x70)
    assert 500 <= nezha.now - move < 560  # well before the second is over
    assert nezha.frames[-1][:2] == (0x5F, 3)


async def test_a_timed_turn_whose_shaft_starts_runs_for_its_seconds_and_completes(nezha):
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    began = nezha.now
    token = await bounded(motor.turn(2, CLOCKWISE, speed=50, unit=SECONDS))
    assert token.was_completed and not token.is_expired
    assert 2000 <= nezha.now - began < 2200
    assert _opcodes(nezha).count(0x70) == 1 and _opcodes(nezha).count(0x5F) == 0


async def test_another_command_during_the_start_check_of_a_timed_turn_ends_it_without_an_error(nezha):
    nezha.timed = True
    motor = PlanetXSmartMotor(port=Nezha2.M3)

    async def interrupter():
        await asyncio.sleep_ms(200)
        motor.stop()

    began = nezha.now
    task = asyncio.create_task(interrupter())
    token = await bounded(motor.turn(2, CLOCKWISE, speed=50, unit=SECONDS))
    await task
    assert token.is_expired and not token.was_completed
    assert nezha.now - began < 500  # it ended at the stop, not after the two seconds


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


# --- the gate of the controller: ``_MotorController.motion_async`` ---


async def test_motion_sends_nothing_when_the_token_expired_while_the_lock_was_busy(nezha):
    """A command that waits for the lock (a read is in flight) and is replaced meanwhile sends nothing: neither its frame nor the speed frame."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    controller = motor._controller
    token = motor._acquire()
    move = _fill(motor._async_command_buf, 3, 1, 0x70, 0, 2, 90)
    speed = _fill(motor._speed_limit_frame, 0, 0, 0x77, 0x01, 0, 0x0E)
    frames = len(nezha.frames)
    async with controller._io_lock:
        waiting = asyncio.create_task(controller.motion_async(token, move, speed))
        await asyncio.sleep(0)  # ``motion_async`` waits for the lock
        motor._acquire()  # another command took the motor
    assert await bounded(waiting) is False
    assert len(nezha.frames) == frames
    healthy(nezha)


async def test_send_move_with_an_expired_token_writes_no_buffer_and_sends_nothing(nezha):
    """Covers: the writer's own guard. A command whose token was taken over must not overwrite the buffers of the command that holds the motor now.

    How: fill both buffers with a marker, expire the token, call ``_send_move``: it returns ``False``, the buffers keep the marker, no frame goes out.
    """
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = motor._acquire()
    motor._acquire()  # another command took the motor
    motor._async_command_buf[:] = b"\xaa" * 8
    motor._speed_limit_frame[:] = b"\xbb" * 8
    frames = len(nezha.frames)
    assert await bounded(motor._send_move(token, 1, 90, DEGREES, 50)) is False
    assert bytes(motor._async_command_buf) == b"\xaa" * 8 and bytes(motor._speed_limit_frame) == b"\xbb" * 8
    assert len(nezha.frames) == frames
    healthy(nezha)


async def test_halt_and_read_with_an_expired_token_writes_no_buffer_and_sends_nothing(nezha):
    """Covers: the writer's own guard for the stop frame. How: as for ``_send_move``, with a motor that may still turn (the stop branch)."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    motor._at_rest_from = None  # the ``nezha`` fixture makes a new motor stand still: this one may still turn, so ``_halt_and_read_tenths`` stops it
    token = motor._acquire()
    motor._acquire()  # another command took the motor
    motor._async_command_buf[:] = b"\xaa" * 8
    frames = len(nezha.frames)
    assert await bounded(motor._halt_and_read_tenths(token)) is None
    assert bytes(motor._async_command_buf) == b"\xaa" * 8
    assert len(nezha.frames) == frames
    healthy(nezha)


async def test_wait_turned_does_not_stop_a_motor_that_another_command_took_during_a_read(nezha, monkeypatch):
    """Covers: the token check after each read of the wait. A wait that finds the shaft not turning stops the motor and raises ``MotorError``, but
    not when another command has taken the motor during that read: it is not this wait's motor to stop, and the new command must go on.

    How: the start limit is 0, so the first read already counts as "did not start"; the patched read takes the motor (``_acquire``) and returns the
    start count. Expect: the wait returns, no ``0x5F`` goes out, and the token of the new command is still current.
    """
    monkeypatch.setattr("planetx.motor._START_LIMIT_MS", 0)
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = motor._acquire()
    new_token = None

    async def read_while_another_command_takes_the_motor():
        nonlocal new_token
        new_token = motor._acquire()
        return 1000

    monkeypatch.setattr(motor, "motor_count_tenths", read_while_another_command_takes_the_motor)
    frames = len(nezha.frames)
    await bounded(motor._wait_turned(token, 1000, 1500))  # no ``MotorError``
    assert token.is_expired and not new_token.is_expired
    assert [opcode for opcode, _, _ in nezha.frames[frames:]] == []
    healthy(nezha)


async def test_motion_sends_the_speed_frame_first_and_only_when_the_speed_changes(nezha):
    """The speed frame ``0x77`` goes out before the move in one call, and is skipped when the controller holds that speed already."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    controller = motor._controller
    token = motor._acquire()
    move = _fill(motor._async_command_buf, 3, 1, 0x70, 0, 2, 10)
    speed = _fill(motor._speed_limit_frame, 0, 0, 0x77, 0x01, 0, 0x0E)  # 270: 30 percent
    frames = len(nezha.frames)
    assert await bounded(controller.motion_async(token, move, speed)) is True
    assert [opcode for opcode, _, _ in nezha.frames[frames:]] == [0x77, 0x70]
    frames = len(nezha.frames)
    assert await bounded(controller.motion_async(token, move, speed)) is True
    assert [opcode for opcode, _, _ in nezha.frames[frames:]] == [0x70]
    healthy(nezha)


async def test_motion_of_a_go_home_frame_holds_its_motor_in_the_same_step(nezha):
    """The hold is set when the ``0x1D`` frame is sent: the caller needs no second call, and no other task runs in between."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    controller = motor._controller
    token = motor._acquire()
    assert not controller.is_homing(3)
    assert await bounded(controller.motion_async(token, _fill(motor._async_command_buf, 3, 0, 0x1D, 0, 0xF5, 0))) is True
    assert controller.is_homing(3) and not controller.is_homing(4)
    controller.end_homing(3)
    healthy(nezha)


async def test_motion_async_raises_for_a_homing_motor_and_sends_nothing(nezha):
    """A caller that skipped ``wait_not_homing`` fails loudly: the frame of a motor that is driving home is not dropped silently, and the speed
    frame in front of it is not sent either (nothing goes out before the check)."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    controller = motor._controller
    token = motor._acquire()
    controller.begin_homing(3)
    frames = len(nezha.frames)
    move = _fill(motor._async_command_buf, 3, 1, 0x70, 0, 2, 90)
    speed = _fill(motor._speed_limit_frame, 0, 0, 0x77, 0x01, 0, 0x0E)
    with pytest.raises(RuntimeError, match="driving home"):
        await bounded(controller.motion_async(token, move, speed))
    assert len(nezha.frames) == frames
    controller.end_homing(3)
    healthy(nezha)


async def test_motion_now_sends_a_free_motors_frame_at_once_and_raises_for_a_homing_motor(nezha):
    """The sync entry point does not wait for the lock: a stop goes out while a read holds it. A frame for a motor that is driving home raises."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    controller = motor._controller
    frames = len(nezha.frames)
    async with controller._io_lock:
        controller.motion_now(_fill(motor._sync_command_buf, 3, 0, 0x5F, 0, 0xF5, 0))
    assert [opcode for opcode, _, _ in nezha.frames[frames:]] == [0x5F]
    controller.begin_homing(3)
    frames = len(nezha.frames)
    with pytest.raises(RuntimeError, match="driving home"):
        controller.motion_now(_fill(motor._sync_command_buf, 3, 0, 0x5F, 0, 0xF5, 0))
    assert len(nezha.frames) == frames
    controller.end_homing(3)
    healthy(nezha)


async def test_stop_and_deinit_of_a_motor_that_is_driving_home_send_nothing_and_do_not_raise(nezha):
    """The silent part of the hold is in the motor: ``stop()`` expires the token and sends no frame, and so does ``deinit()``."""
    motor = PlanetXSmartMotor(port=Nezha2.M3)
    token = motor._acquire()
    motor._controller.begin_homing(3)
    frames = len(nezha.frames)
    motor.stop()
    assert token.is_expired
    motor.deinit()
    assert len(nezha.frames) == frames
    motor._controller.end_homing(3)
    healthy(nezha)


async def test_a_motor_made_on_a_port_that_is_driving_home_sends_no_stop_and_does_not_raise(nezha):
    """``deinit()`` during ``go_home`` and a new motor on the same port: the construction's stop is skipped, not an error."""
    first = PlanetXSmartMotor(port=Nezha2.M3)
    first._controller.begin_homing(3)
    first.deinit()
    frames = len(nezha.frames)
    second = PlanetXSmartMotor(port=Nezha2.M3)
    assert len(nezha.frames) == frames
    second._controller.end_homing(3)
    healthy(nezha)


# --- the bench experiment that runs these paths on the board ---


async def test_bench_experiment_14_passes_on_the_model(nezha, monkeypatch):
    """``code_stage4c.py`` E14 on the model: every check of the five steps holds. The model has no empty port M1, so the test loses every
    command for M1 (its count stays): the timed turn there raises ``MotorError`` after half a second."""
    import types

    from test_planetx_zero_read_gate import _bench_with_stub_display

    bench = _bench_with_stub_display(nezha, monkeypatch)
    monkeypatch.setattr(bench, "time", types.SimpleNamespace(monotonic_ns=lambda: int(nezha.now * 1_000_000)))
    nezha.timed = True
    nezha.start_moves = True
    nezha.lost_until[1] = 1e12
    monkeypatch.setattr(bench, "_E14_STOP_FIRST_MS", 15)  # the model stops a shaft at once, so its settle is short
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(stop=lambda: None),
        begin=lambda steps: None, advance=lines.append, say=lines.append,
    )
    verdict, summary = await asyncio.wait_for(bench.exp14_command_paths(rig), 120)
    assert verdict == "PASS", (summary, lines)
    assert sum("MotorError" in line for line in lines) == 2, lines  # the refused start of M3 during its drive home, and the empty port M1
    healthy(nezha)


async def test_bench_experiment_15_records_every_transition_and_restores_the_motors(nezha, monkeypatch):
    """``code_stage4c.py`` E15 on the model: every short-then-long transition ends and prints one line with the long turn's start, target and
    end; E9's lists end too; afterwards the motor objects use the library's own ``motor_count_tenths`` and ``_wait_turned`` again."""
    import types

    from test_planetx_zero_read_gate import _bench_with_stub_display

    bench = _bench_with_stub_display(nezha, monkeypatch)
    nezha.timed = True
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(now=lambda: int(nezha.now)),
        begin=lambda steps: None, advance=lines.append, say=lines.append, tick=lambda: None,
    )
    verdict, summary = await asyncio.wait_for(bench.exp15_long_turn_after_a_short_fast_one(rig), 300)
    assert verdict == "PASS", (summary, lines)
    transitions = [line for line in lines if "end - target" in line]
    assert len(transitions) == 4 * bench._E15_REPEATS, lines
    assert all(line.endswith(" ok") for line in transitions), transitions
    assert all("ended by arrival" in line and "start read waited " in line and "longest pause inside the move " in line for line in transitions), transitions
    assert any("start read waited 0 ms" not in line for line in transitions), transitions  # right after a short arrival the library waits for stillness
    assert all(
        name not in vars(motor) for motor in motors for name in ("motor_count_tenths", "_wait_turned", "_halt_and_read_tenths")
    )
    healthy(nezha)


async def test_bench_experiment_15_reports_a_wait_that_ended_by_the_stillness_exit(nezha, monkeypatch):
    """E15 on the model with a forced miss: the shaft of each long turn stands 4.5 degrees behind the start read when the move frame arrives
    (the board's miss of run 42). The turn ends by the stillness exit, the line says so, and the verdict is FAIL (the stillness exit should
    not be needed once the library waits for stillness after an arrival)."""
    import types

    from test_planetx_zero_read_gate import _bench_with_stub_display

    bench = _bench_with_stub_display(nezha, monkeypatch)
    nezha.timed = True
    monkeypatch.setattr(bench, "_E15_REPEATS", 1)
    monkeypatch.setattr(bench, "_E15_LONG", (90, 50))

    async def unfinished(rig, i, moves, repeats):
        return [object()] * (2 * len(moves))

    monkeypatch.setattr(bench, "_run_moves", unfinished)
    monkeypatch.setattr(bench, "_ok", lambda result: True)
    timed_turn = bench._timed_turn

    async def forced_miss(rig, i, amount, direction, speed):
        result = await timed_turn(rig, i, amount, direction, speed)
        if amount == bench._E15_SHORT[0]:
            nezha.start_shift[3 + i] = -45
        return result

    monkeypatch.setattr(bench, "_timed_turn", forced_miss)
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(now=lambda: int(nezha.now)),
        begin=lambda steps: None, advance=lines.append, say=lines.append, tick=lambda: None,
    )
    verdict, summary = await asyncio.wait_for(bench.exp15_long_turn_after_a_short_fast_one(rig), 300)
    assert verdict == "FAIL" and "ended by the stillness exit" in summary, (summary, lines)
    transitions = [line for line in lines if "end - target" in line and "ended by" in line]
    assert len(transitions) == 4 and all("ended by the stillness exit" in line for line in transitions), transitions


def test_longest_pause_inside_a_move_counts_only_stretches_that_are_followed_by_movement(nezha, monkeypatch):
    """``_longest_still_then_moving`` on made-up counts: a pause of 40 ms (counts within 2 tenths) followed by movement counts, a stretch at the
    end of the list does not, and an empty or one-element list gives 0."""
    from test_planetx_zero_read_gate import _bench_with_stub_display

    bench = _bench_with_stub_display(nezha, monkeypatch)
    assert bench._longest_still_then_moving([]) == 0
    assert bench._longest_still_then_moving([(0, 10)]) == 0
    counts = [(0, 0), (10, 40), (20, 80), (30, 81), (60, 80), (70, 120), (80, 160), (90, 161), (200, 160)]
    assert bench._longest_still_then_moving(counts) == 40


async def test_bench_experiment_15_reports_a_hung_long_turn_and_an_unfinished_list(nezha, monkeypatch):
    """E15's failure paths on the model: a long turn whose wait never ends (the library's ``_wait_turned`` replaced by one that hangs for a
    move of 700 degrees or more) is stopped after ``_E15_LIMIT_S`` (here 0.05 s) and printed with the last counts of its wait, and a move list
    that does not end prints the start, target and end of the last wait; the verdict is FAIL and the motors are restored."""
    import types

    from test_planetx_zero_read_gate import _bench_with_stub_display

    bench = _bench_with_stub_display(nezha, monkeypatch)
    nezha.timed = True
    monkeypatch.setattr(bench, "_E15_LIMIT_S", 0.05)
    monkeypatch.setattr(bench, "_E15_REPEATS", 1)
    library_wait = PlanetXSmartMotor._wait_turned

    async def hangs_on_long_moves(self, token, start, target):
        if abs(target - start) >= 7000:
            await self.motor_count_tenths()  # one count inside the wait, for the printed tail
            await asyncio.Event().wait()
        await library_wait(self, token, start, target)

    monkeypatch.setattr(PlanetXSmartMotor, "_wait_turned", hangs_on_long_moves)

    async def unfinished(rig, i, moves, repeats):
        return []

    monkeypatch.setattr(bench, "_run_moves", unfinished)
    motors = [PlanetXSmartMotor(port=Nezha2.M3), PlanetXSmartMotor(port=Nezha2.M4)]
    lines = []
    rig = types.SimpleNamespace(
        motors=motors, names=["M3", "M4"], mon=types.SimpleNamespace(now=lambda: int(nezha.now)),
        begin=lambda steps: None, advance=lines.append, say=lines.append, tick=lambda: None,
    )
    verdict, summary = await asyncio.wait_for(bench.exp15_long_turn_after_a_short_fast_one(rig), 300)
    assert verdict == "FAIL" and summary.startswith("6 problems"), (summary, lines)
    assert sum("did not end within 0.05 s" in line for line in lines) == 4, lines
    assert sum("last counts of the wait" in line for line in lines) == 4, lines
    assert sum("E9 lists: a move did not end" in line for line in lines) == 2, lines
    assert all("motor_count_tenths" not in vars(motor) and "_wait_turned" not in vars(motor) for motor in motors)
