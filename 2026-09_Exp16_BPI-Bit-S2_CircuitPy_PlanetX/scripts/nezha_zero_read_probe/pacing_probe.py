"""Pacing probe for the Nezha V2 motor controller (EF05071 smart motors on M3 and M4): experiments on the "zero-read bug".

Deploy as ``/code.py`` on the BPI-Bit-S2 (CircuitPython 10.3.0, no PlanetX library needed). It sends nothing on the bus until a host sends a command line over
the USB serial console (115200 baud); ``probe_ctl.py`` next to this file does that. One command per line; it answers with output lines and a final
``END <command>`` line. The motors turn: keep the shafts clear. Background, results and the reproduction procedure:
``Notes/hardware/EF05071_smart-brick-motor.md`` (section "Board findings: the zero-read bug").

The bug in one line: after some pairs of I2C frames to controller ``0x10`` every angle and speed read returns 0 (the motors still obey) until the Nezha is
power-cycled. A run whose RESULT says KILLED, or whose canary says DEAD, needs the Nezha switched off and on (the MCU board may stay on USB power), then ``reset``.

Frames (8 bytes ``FF F9 port arg opcode high mode low``): speed limit 30 percent ``FF F9 00 00 77 01 00 0E``; move ``FF F9 P d 70 00 02 deg`` (d 1 clockwise,
2 counterclockwise, deg degrees); stop ``FF F9 P 00 5F 00 F5 00``; start ``FF F9 P d 60 speed F5 00``; angle request ``FF F9 P 00 46 00 F5 00`` (reply: 4 bytes,
signed 32-bit little-endian, tenths of a degree, cumulative); speed request ``... 47 ...`` (2 bytes); version ``FF F9 00 00 88 00 00 00`` (3 bytes).
A "read" is: request frame (an I2C write), a 4 ms wait, the fetch (an I2C read). A "command" is a frame without reply.

Gaps are in MICROSECONDS. ``gr`` is the pause after a read (after its fetch), ``gw`` the pause after a write (a command, or a read request in the ``WIN_*``
kinds, before the second frame of the pair). 0 means no deliberate pause; about 20 us of Python overhead remain (``calib`` measures it). Up to 3000 us the pause
is a busy wait (``microcontroller.delay_us``), longer pauses use ``time.sleep`` (1 ms resolution).

Commands:
    ping                       answers ``pong``
    reset                      re-create the I2C bus (do this after every Nezha power cycle), scan, then run the canary
    calib                      clock step and pause accuracy, no bus traffic
    calibbus                   period of 50 writes and 20 reads at gap 0 (itself a gap-0 stress; run it deliberately)
    canary                     liveness probe: version, then M3 and M4 each 20 degrees out and back with 20 ms pauses (always safe). Prints ``ok`` or ``DEAD``
    rot P DEG DIR              turn motor P by DEG degrees (1 to 65535), DIR 1 clockwise or 2 counterclockwise, 20 ms pauses. Use it before the pair tests
                               (they need nonzero angles, and it spreads the wear over the shaft)
    sweep gr gw rounds         the library's turn pattern as in test bench E0: per round M3 and M4 each 20 degrees out and back, a monitor reading both motors
                               every 100 ms; canary before and after. RESULT says SURVIVED or FAILED in round r at M<p> direction <d>
    pat KIND gr gw n mv        pattern KIND, n repetitions, canary before and after; RESULT says SURVIVED or KILLED. ``mv`` 1: M3 turns 720 degrees meanwhile
        WW        writes only: limit, stop M3, stop M4, repeated, motors idle
        GS        writes only: M4 move 2 degrees, stop M4, repeated
        RR        reads only: angle M3, speed M3, angle M4, speed M4, repeated
        RW        alternating angle read of M3 and stop of M4
        UNREAD    angle requests whose reply is never fetched
        INWIN     older window test: request M3, pause gw, stop M4, 4 ms, fetch (no varied moves; prefer ``WIN_*``)
        pairs (``run_pairs``): two frames with gap ``gw`` between them, then a rest of 0.05 to 0.35 s, then a check read of the motor. Port p alternates M3, M4
        (q is the other); amount (15 to 60 degrees) and direction vary from pair to pair so no movement repeats. A zero reply is re-read 20 ms later:
        still zero = sticky (the run stops, ``died_at_pair``), else transient (counted in ``transient_zero_replies`` with its pair number). A motor that reads
        angle 0 before the run aborts it (turn the motors with ``rot`` first).
            PAIR_RS   move p, then angle read of p (same motor)
            PAIR_RO   move p, then angle read of q (other motor)
            PAIR_MO   move p, then move q
            PAIR_MS   move p, then stop p
            LIM_R     speed limit, then angle read of p
            LIM_M     speed limit, then move p
            STOP_R    stop p, then angle read of p
            START_R   start p at 20 percent, read p, 0.25 s later stop p
            WIN_S / WIN_M / WIN_R / WIN_SS / WIN_N   read request for p, after ``gw`` us a frame (stop q / move q / read request for q / stop p / nothing), 4 ms,
                      then the fetch; the reply is classified: ``reply_is_p``, ``reply_is_q``, ``reply_zero``, ``reply_other``

Output lines: ``[canary label] ok|DEAD: V 1.0.3, M3out <ms> <tenths>t, ...`` (a move that did not arrive within 4 s prints DEAD), ``[pattern] KIND gr= gw= n=: <ms>,
<stats dict>``, ``RESULT ...``, ``ERROR <type> <message>`` (for example ``OSError`` or ``RuntimeError No pull up found`` when the Nezha is off the bus).
"""

import time

import board
import busio
import microcontroller

ADDRESS = 0x10
PORTS = (3, 4)
SETTLE_S = 0.004  # between a read request and the read of its reply (the library value)
POLL_S = 0.023  # the library's wait between two angle reads during a turn
MONITOR_S = 0.1  # the test bench's monitor reads every motor's speed and angle this often
TIMEOUT_S = 4.0
SAFE_US = 20000  # the pause that always worked

LIMIT30 = bytes([0xFF, 0xF9, 0x00, 0x00, 0x77, 0x01, 0x00, 0x0E])
STOP = {p: bytes([0xFF, 0xF9, p, 0x00, 0x5F, 0x00, 0xF5, 0x00]) for p in PORTS}
ANGLE = {p: bytes([0xFF, 0xF9, p, 0x00, 0x46, 0x00, 0xF5, 0x00]) for p in PORTS}
SPEED = {p: bytes([0xFF, 0xF9, p, 0x00, 0x47, 0x00, 0xF5, 0x00]) for p in PORTS}
VERSION = bytes([0xFF, 0xF9, 0x00, 0x00, 0x88, 0x00, 0x00, 0x00])
GO_M4_2DEG = bytes([0xFF, 0xF9, 0x04, 0x01, 0x70, 0x00, 0x02, 0x02])
MOVE_M3_720 = bytes([0xFF, 0xF9, 0x03, 0x01, 0x70, 0x02, 0x02, 0xD0])

gr_us = SAFE_US  # pause after a read
gw_us = SAFE_US  # pause after a write
i2c = None


def pad(us):
    if us <= 0:
        return
    if us <= 3000:
        microcontroller.delay_us(us)
    else:
        time.sleep(us / 1000000)


def open_bus():
    global i2c
    if i2c is not None:
        i2c.deinit()
    i2c = busio.I2C(board.IO19, board.IO20, frequency=100000)


def write(frame):
    while not i2c.try_lock():
        pass
    try:
        i2c.writeto(ADDRESS, frame)
    finally:
        i2c.unlock()
    pad(gw_us)


def read(request, size):
    reply = bytearray(size)
    while not i2c.try_lock():
        pass
    try:
        i2c.writeto(ADDRESS, request)
        time.sleep(SETTLE_S)
        i2c.readfrom_into(ADDRESS, reply)
    finally:
        i2c.unlock()
    pad(gr_us)
    return reply


def angle(p):
    value = int.from_bytes(read(ANGLE[p], 4), "little")
    return value - 4294967296 if value >= 2147483648 else value


def speed(p):
    return int.from_bytes(read(SPEED[p], 2), "little")


def version():
    reply = read(VERSION, 3)
    return f"V {reply[0]}.{reply[1]}.{reply[2]}"


def sample(last):
    for p in PORTS:
        last[p] = (angle(p), speed(p))


def idle(seconds, last):
    end = time.monotonic() + seconds
    next_tick = time.monotonic()
    while time.monotonic() < end:
        if time.monotonic() >= next_tick:
            sample(last)
            next_tick += MONITOR_S
        time.sleep(0.005)


def turn(p, wire_direction, degrees, send_limit, last, timeout=TIMEOUT_S):
    """The library's ``turn``: limit (if due), read the start angle, send the move, poll until arrived. Returns (ms, moved tenths, ok)."""
    if send_limit:
        write(LIMIT30)
    start = angle(p)
    write(bytes([0xFF, 0xF9, p, wire_direction, 0x70, degrees >> 8, 0x02, degrees & 0xFF]))
    t0 = time.monotonic()
    next_tick = t0
    prev = start
    done = 0
    sign = 1 if wire_direction == 1 else -1
    while time.monotonic() - t0 < timeout:
        now = angle(p)
        done += ((now - prev) * sign) % 3600
        prev = now
        if done + 30 >= degrees * 10:
            return int((time.monotonic() - t0) * 1000), done, True
        if time.monotonic() >= next_tick:
            sample(last)
            next_tick += MONITOR_S
        time.sleep(POLL_S)
    return int((time.monotonic() - t0) * 1000), done, False


def canary(label):
    """Liveness probe with the safe pause: version, then each port 20 degrees out and back. Returns True when all four moves arrived."""
    global gr_us, gw_us
    saved = (gr_us, gw_us)
    gr_us = gw_us = SAFE_US
    last = {}
    parts = []
    ok = True
    try:
        parts.append(version())
        for p in PORTS:
            for wire_direction, send_limit in ((1, True), (2, False)):
                ms, done, arrived = turn(p, wire_direction, 20, send_limit, last)
                parts.append(f"M{p}{'out' if wire_direction == 1 else 'back'} {ms}ms {done}t")
                idle(0.25, last)
                if not arrived:
                    ok = False
                    break
            if not ok:
                break
    finally:
        gr_us, gw_us = saved
    print(f"[canary {label}] {'ok' if ok else 'DEAD'}: " + ", ".join(parts))
    return ok


def move_frame(p, d, degrees=20):
    return bytes([0xFF, 0xF9, p, d, 0x70, degrees >> 8, 0x02, degrees & 0xFF])


def run_pairs(kind, n):
    """Pairs of frames with the gap ``gw`` between the two frames of a pair and a long rest after each pair. The port ``p`` alternates M3, M4
    (``q`` is the other one); direction and amount (15 to 60 degrees) vary from pair to pair so no movement repeats. Stops at the first zero reply and reports the pair
    number. The kinds (family_mode): PAIR_RS move p, then read p; PAIR_RO move p, read q; PAIR_MO move p, move q; PAIR_MS move p, stop p;
    LIM_R limit (port 0), read p; LIM_M limit, move p; STOP_R stop p, read p; START_R start p at 20% (0x60), read p, rest, stop p;
    WIN_S / WIN_M / WIN_R / WIN_SS: read request for p, then inside the settle window a stop of q / a move of q / a read request for q /
    a stop of p, WIN_N nothing (a delay control); the delay before the first inside frame, or before the fetch for WIN_N, is ``gw``; then the fetch (the reply is classified: it is p's value, q's value, zero or something else)."""
    family, mode = kind.split("_")
    ref = {3: angle(3), 4: angle(4)}
    if ref[3] == 0 or ref[4] == 0:
        raise ValueError("a motor reads angle 0, which would look like the bug: turn both motors first with rot (or the Nezha is already dead)")
    mask = 0xFFFFFFFF
    died = None
    transients = []  # (where, pair number): a zero reply that the re-read 20 ms later did not repeat

    def sticky():
        time.sleep(0.02)
        return angle(p) == 0

    window = {"reply_is_p": 0, "reply_is_q": 0, "reply_zero": 0, "reply_other": 0}
    other_samples = []
    done = 0
    for i in range(n):
        p = PORTS[i & 1]
        q = PORTS[(i + 1) & 1]
        d = 1 + ((i * 5 + (i >> 2)) & 1)  # mixed directions
        deg = 15 + (i * 37) % 46  # a different amount each pair, 15 to 60 degrees, so the shafts do not repeat one movement
        zero = False
        rest = 0.35
        if family == "PAIR":
            write(move_frame(p, d, deg))
            if mode == "RS":
                zero = angle(p) == 0
            elif mode == "RO":
                zero = angle(q) == 0
            elif mode == "MO":
                write(move_frame(q, d, deg))
            elif mode == "MS":
                write(STOP[p])
            else:
                raise ValueError("unknown mode " + kind)
        elif family == "LIM":
            write(LIMIT30)
            if mode == "R":
                zero = angle(p) == 0
                rest = 0.05
            elif mode == "M":
                write(move_frame(p, d, deg))
            else:
                raise ValueError("unknown mode " + kind)
        elif family == "STOP":
            write(STOP[p])
            zero = angle(p) == 0
            rest = 0.1
        elif family == "START":
            write(bytes([0xFF, 0xF9, p, d, 0x60, 20, 0xF5, 0x00]))
            zero = angle(p) == 0
            time.sleep(0.25)
            write(STOP[p])
            rest = 0.2
        else:  # WIN
            time.sleep(0.05)  # the move of q from the previous pair has ended
            ref[p] = angle(p)  # fresh references: p and q are idle, so p's reply must equal ref[p]
            ref[q] = angle(q)
            reply = bytearray(4)
            while not i2c.try_lock():
                pass
            try:
                i2c.writeto(ADDRESS, ANGLE[p])
                pad(gw_us)
                if mode == "S":
                    i2c.writeto(ADDRESS, STOP[q])
                elif mode == "M":
                    i2c.writeto(ADDRESS, move_frame(q, d, deg))
                elif mode == "R":
                    i2c.writeto(ADDRESS, ANGLE[q])
                elif mode == "SS":
                    i2c.writeto(ADDRESS, STOP[p])
                elif mode != "N":  # N: no frame in the window, only the delay ``gw`` plus the settle time before the fetch
                    raise ValueError("unknown mode " + kind)
                time.sleep(SETTLE_S)
                i2c.readfrom_into(ADDRESS, reply)
            finally:
                i2c.unlock()
            pad(gr_us)
            value = int.from_bytes(reply, "little")
            if value == ref[p] & mask:
                window["reply_is_p"] += 1
            elif value == ref[q] & mask:
                window["reply_is_q"] += 1
            elif value == 0:
                window["reply_zero"] += 1
            else:
                window["reply_other"] += 1
                if len(other_samples) < 3:
                    other_samples.append(reply.hex())
            rest = 0.35 if mode == "M" else 0.1
        done = i + 1
        if zero:
            if sticky():
                died = done
                break
            transients.append(("in pair", done))
        time.sleep(rest)
        if angle(p) == 0:  # check long after the pair
            if sticky():
                died = done
                break
            transients.append(("check", done))
    stats = {"pairs_run": done, "died_at_pair": died, "transient_zero_replies": len(transients), "where": transients[:12]}
    if family == "WIN":
        stats.update(window)
        stats["other_samples"] = other_samples
    return stats


def run_pattern(kind, n):
    """Run ``n`` frames or pairs of pattern ``kind`` with the current gaps. Returns a dict of counters for the log."""
    stats = {}
    if kind == "WW":
        frames = (LIMIT30, STOP[3], STOP[4])
        for i in range(n):
            write(frames[i % 3])
    elif kind == "GS":
        for i in range(n):
            write(GO_M4_2DEG if i % 2 == 0 else STOP[4])
    elif kind == "RR":
        angle_nonzero = speed_nonzero = 0
        seen = False
        drop = -1
        for i in range(n):
            k = i & 3
            p = PORTS[k >> 1]
            if k & 1:
                v = speed(p)
                if v:
                    speed_nonzero += 1
                if p == 3:
                    if v:
                        seen = True
                    elif seen and drop < 0:
                        drop = i
            else:
                if angle(p):
                    angle_nonzero += 1
        stats = {"angle_nonzero": angle_nonzero, "speed_nonzero": speed_nonzero, "m3_speed_first_zero_after_nonzero_at_read": drop}
    elif kind == "RW":
        zero = 0
        for i in range(n):
            if angle(3) == 0:
                zero += 1
            write(STOP[4])
        stats = {"zero_angle_reads_m3": zero}
    elif kind == "UNREAD":
        for i in range(n):
            while not i2c.try_lock():
                pass
            try:
                i2c.writeto(ADDRESS, ANGLE[PORTS[i & 1]])
            finally:
                i2c.unlock()
            pad(gw_us)
    elif kind.split("_")[0] in ("PAIR", "LIM", "STOP", "START", "WIN"):
        stats = run_pairs(kind, n)
    elif kind == "INWIN":
        reference = angle(3)  # motors idle, so every reply of M3 should equal this
        equal = zero = other = 0
        samples = []
        for i in range(n):
            reply = bytearray(4)
            while not i2c.try_lock():
                pass
            try:
                i2c.writeto(ADDRESS, ANGLE[3])
                pad(gw_us)
                i2c.writeto(ADDRESS, STOP[4])
                time.sleep(SETTLE_S)
                i2c.readfrom_into(ADDRESS, reply)
            finally:
                i2c.unlock()
            pad(gr_us)
            value = int.from_bytes(reply, "little")
            if value == reference & 0xFFFFFFFF:
                equal += 1
            elif value == 0:
                zero += 1
            else:
                other += 1
                if len(samples) < 3:
                    samples.append(reply.hex())
        stats = {"reference_tenths": reference, "reply_equals_reference": equal, "reply_zero": zero, "reply_other": other, "other_samples": samples}
    else:
        raise ValueError("unknown kind " + kind)
    return stats


def cmd_pat(kind, gr, gw, n, mv):
    global gr_us, gw_us
    if not canary("before"):
        print("RESULT ABORTED: the Nezha was already dead before the pattern ran. Power-cycle it.")
        return
    if mv:
        write(LIMIT30)
        write(MOVE_M3_720)
    gr_us, gw_us = gr, gw
    t0 = time.monotonic()
    try:
        stats = run_pattern(kind, n)
    finally:
        gr_us = gw_us = SAFE_US
    ms = int((time.monotonic() - t0) * 1000)
    if mv:
        write(STOP[3])
        time.sleep(0.6)
    print(f"[pattern] {kind} gr={gr}us gw={gw}us n={n} mv={mv}: {ms} ms, {ms * 1000 / max(n, 1):.0f} us per item, {stats}")
    ok = canary("after")
    print(f"RESULT pat {kind} gr={gr} gw={gw} n={n} mv={mv}: " + ("SURVIVED" if ok else "KILLED THE READS: power-cycle the Nezha"))


def cmd_sweep(gr, gw, rounds):
    global gr_us, gw_us
    if not canary("before"):
        print("RESULT ABORTED: the Nezha was already dead before the sweep ran. Power-cycle it.")
        return
    last = {}
    failed = None
    gr_us, gw_us = gr, gw
    try:
        idle(0.6, last)
        for number in range(rounds):
            for p in PORTS:
                for wire_direction, send_limit in ((1, True), (2, False)):
                    ms, done, ok = turn(p, wire_direction, 20, send_limit, last)
                    idle(0.25, last)
                    if not ok:
                        failed = (number + 1, p, wire_direction, ms, done)
                        break
                if failed:
                    break
            if failed:
                break
            print(f"[sweep] gr={gr}us gw={gw}us round {number + 1}: ok")
    finally:
        gr_us = gw_us = SAFE_US
    if failed:
        print(f"RESULT sweep gr={gr} gw={gw}: FAILED in round {failed[0]} at M{failed[1]} direction {failed[2]} ({failed[3]} ms, {failed[4]} tenths moved): power-cycle the Nezha")
    else:
        ok = canary("after")
        print(f"RESULT sweep gr={gr} gw={gw} rounds={rounds}: " + ("SURVIVED" if ok else "KILLED THE READS AFTER THE SWEEP: power-cycle the Nezha"))


def cmd_rot(p, degrees, wire_direction):
    global gr_us, gw_us
    saved = (gr_us, gw_us)
    gr_us = gw_us = SAFE_US
    try:
        ms, done, ok = turn(p, wire_direction, degrees, True, {}, TIMEOUT_S + degrees / 100)
    finally:
        gr_us, gw_us = saved
    print(f"[rot] M{p} {degrees} degrees direction {wire_direction}: {ms} ms, {done} tenths counted, {'arrived' if ok else 'DID NOT ARRIVE'}")


def cmd_calib():
    # 1. clock resolution
    steps = set()
    previous = time.monotonic_ns()
    for _ in range(3000):
        now = time.monotonic_ns()
        if now != previous:
            steps.add(now - previous)
            previous = now
    print(f"[calib] monotonic_ns distinct steps seen (ns, up to 5 smallest): {sorted(steps)[:5]}")
    # 2. pause accuracy
    for us in (50, 100, 200, 500, 1000):
        t0 = time.monotonic_ns()
        for _ in range(200):
            pad(us)
        print(f"[calib] pad({us}) x200: {(time.monotonic_ns() - t0) / 200000:.0f} us each")
    t0 = time.monotonic_ns()
    for _ in range(50):
        time.sleep(0.001)
    print(f"[calib] time.sleep(0.001) x50: {(time.monotonic_ns() - t0) / 50000:.0f} us each")


def cmd_calibbus():
    """Bus period at gap 0 (no motion: stop frames and angle reads)."""
    global gr_us, gw_us
    saved = (gr_us, gw_us)
    gr_us = gw_us = 0
    try:
        t0 = time.monotonic_ns()
        for _ in range(50):
            write(STOP[4])
        print(f"[calib] write period at gw=0: {(time.monotonic_ns() - t0) / 50000:.0f} us each (8-byte frame at 100 kHz needs about 850 us on the wire)")
        t0 = time.monotonic_ns()
        for _ in range(20):
            read(ANGLE[3], 4)
        print(f"[calib] read period at gr=0: {(time.monotonic_ns() - t0) / 20000:.0f} us each (includes the {SETTLE_S * 1000:.0f} ms settle)")
    finally:
        gr_us, gw_us = saved


def handle(line):
    parts = line.split()
    if not parts:
        return
    name = parts[0]
    nums = [int(x) for x in parts[2:]] if name == "pat" else [int(x) for x in parts[1:]]
    if name == "ping":
        print("pong")
    elif name == "reset":
        open_bus()
        print("I2C devices that answer:", [hex(a) for a in scan()])
        canary("reset")
    elif name == "calib":
        cmd_calib()
    elif name == "calibbus":
        cmd_calibbus()
    elif name == "rot":
        cmd_rot(nums[0], nums[1], nums[2])
    elif name == "canary":
        canary("manual")
    elif name == "pat":
        cmd_pat(parts[1], nums[0], nums[1], nums[2], nums[3])
    elif name == "sweep":
        cmd_sweep(nums[0], nums[1], nums[2])
    else:
        print("unknown command", name)


def scan():
    while not i2c.try_lock():
        pass
    try:
        return i2c.scan()
    finally:
        i2c.unlock()


open_bus()
print("READY pacing probe")
while True:
    line = input().strip()
    try:
        handle(line)
    except Exception as error:  # report and keep serving
        print("ERROR", type(error).__name__, error)
    print("END", line)
