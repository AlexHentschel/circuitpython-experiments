"""Host analysis of a ``code_stage4j.py`` log (moves of 1 to 3 degrees): the table of ``Notes/hardware/EF05071_smart-brick-motor.md``, C30.

Usage: ``python3 scripts/analysis/small_moves_4j.py Notes/hardware/logs/<log>.txt [<log> ...]``

Reads the ``[4j] M<port> <cw|ccw> <n>deg s<speed> #<k>: ...`` lines (the formats of the runs 26 to 28: run 26 prints ``rule`` and ``at``
instead of ``half``). Per motor and amount, over all given logs: the number of moves, the number that did not turn the shaft (flag ``NOMOVE``:
less than half the amount), the range of ``end`` (the progress at the end of the trace, tenths of a degree), and the range of ``half`` (ms from
the move frame to half the amount; runs 27 and 28 only). Then the same for 1 degree by direction and by speed. Prints the ``SPEEDSIGN`` lines too.
"""

import collections
import re
import sys

_MOVE = re.compile(
    r"\[4j\] (M\d) (cw|ccw) (\d)deg s(\d+) #(\d): want=(\d+) delay=(\S+) (?:half=(\S+) )?end=(-?\d+) (?:rule=\S+ at=\S+ )?still=(\d+) late=(-?\d+) ?(.*)"
)


def read_moves(path):
    """One dict per move line of the log at ``path``."""
    moves = []
    with open(path) as log:
        for line in log:
            found = _MOVE.search(line)
            if found:
                motor, direction, degrees, speed, rep, want, delay, half, end, still, late, flags = found.groups()
                moves.append(
                    {
                        "motor": motor, "direction": direction, "degrees": int(degrees), "speed": int(speed), "rep": int(rep),
                        "end": int(end), "half": None if half in (None, "None") else int(half), "nomove": "NOMOVE" in flags, "flags": flags,
                    }
                )
    return moves


def _summary(moves):
    ends = [move["end"] for move in moves]
    halves = [move["half"] for move in moves if move["half"] is not None]
    nomove = sum(move["nomove"] for move in moves)
    half = f"{min(halves)} to {max(halves)} ms" if halves else "-"
    return f"{len(moves):3d} moves, {nomove:2d} without movement, end {min(ends):2d} to {max(ends):2d} tenths, half {half}"


def main(paths):
    for path in paths:
        moves = read_moves(path)
        print(f"== {path}: {len(moves)} moves")
        for motor in sorted({move["motor"] for move in moves}):
            for degrees in (1, 2, 3):
                chosen = [move for move in moves if move["motor"] == motor and move["degrees"] == degrees]
                if chosen:
                    print(f"  {motor} {degrees} deg: {_summary(chosen)}")
        one = [move for move in moves if move["degrees"] == 1]
        by = collections.OrderedDict()
        for move in one:
            by.setdefault(("direction", move["direction"]), []).append(move)
        for move in one:
            by.setdefault(("speed", move["speed"]), []).append(move)
        for (kind, value), chosen in by.items():
            print(f"  1 deg by {kind} {value}: {len(chosen)} moves, {sum(move['nomove'] for move in chosen)} without movement")
        with open(path) as log:
            for line in log:
                if "SPEEDSIGN" in line:
                    print("  " + line.strip().split("] ", 1)[-1])


if __name__ == "__main__":
    main(sys.argv[1:])
