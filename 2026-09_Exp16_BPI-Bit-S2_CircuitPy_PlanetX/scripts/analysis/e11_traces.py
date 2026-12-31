"""Host analysis of the ``TRACE E11`` lines of a ``code_stage4c.py`` E11 log (low speeds: the raw count while driven and after a stop).

Usage: ``python3 scripts/analysis/e11_traces.py Notes/hardware/logs/<log>.txt``

Prints, per driven trace, the measured speed, the longest stretch in which every read stays within 2, 3 and 4 tenths of the stretch's first
read (the quiet stretch of the library's stillness rule, ``_read_until_still`` in ``lib/planetx/motor.py``: a quiet window shorter than this
can take a driven shaft for still), and the sizes of the count's steps between neighbour reads. Per stop trace: the final count, the time of
the last change, and when the rule would say "still" for a few pairs of (tenths, quiet window in ms), with the count still to come then.
"""

import collections
import re
import sys

_RULES = ((2, 20), (2, 40), (2, 50), (2, 60), (3, 60))


def read_traces(path):
    """``{(pass, motor, percent, "driven" or "stop"): [(ms, tenths), ...]}`` in log order; a pass starts at each ``step 1/`` line of E11."""
    traces = collections.OrderedDict()
    run = 0
    with open(path) as log:
        for line in log:
            if "[E11] step 1/" in line:
                run += 1
            match = re.search(r"TRACE E11 (M\d) (\d+)% (driven|stop): (.*)", line)
            if not match:
                continue
            key = (run, match.group(1), int(match.group(2)), match.group(3))
            for pair in match.group(4).split():
                t, count = pair.split(":")
                traces.setdefault(key, []).append((float(t), int(count)))
    return traces


def longest_quiet(samples, tenths):
    """Longest stretch (ms) in which every read stays within ``tenths`` of the stretch's first read."""
    best = 0.0
    for i, (t0, c0) in enumerate(samples):
        for t, count in samples[i + 1:]:
            if abs(count - c0) > tenths:
                break
            best = max(best, t - t0)
    return best


def still_at(samples, tenths, quiet_ms):
    """``(ms, count)`` of the read at which the stillness rule says "still", or ``None``."""
    anchor_t, anchor_count = samples[0]
    for t, count in samples[1:]:
        if abs(count - anchor_count) > tenths:
            anchor_t, anchor_count = t, count
        elif t - anchor_t >= quiet_ms:
            return t, count
    return None


def main(path):
    traces = read_traces(path)
    print("driven: pass, motor, percent | deg/s | longest quiet stretch (ms) within 2 / 3 / 4 tenths | step sizes (tenths: reads)")
    for key, samples in traces.items():
        if key[3] != "driven":
            continue
        speed = (samples[-1][1] - samples[0][1]) / 10 / ((samples[-1][0] - samples[0][0]) / 1000)
        steps = collections.Counter(abs(samples[i][1] - samples[i - 1][1]) for i in range(1, len(samples)))
        quiet = [round(longest_quiet(samples, k)) for k in (2, 3, 4)]
        print(key[:3], f"{speed:+6.1f}", quiet, dict(sorted(steps.items())))
    print()
    print("stop: pass, motor, percent | final count | last change (ms) | rule (tenths, ms) -> (still at ms, count still to come)")
    for key, samples in traces.items():
        if key[3] != "stop":
            continue
        final = samples[-1][1]
        last_change = max((samples[i][0] for i in range(1, len(samples)) if samples[i][1] != samples[i - 1][1]), default=0)
        results = []
        for tenths, quiet_ms in _RULES:
            hit = still_at(samples, tenths, quiet_ms)
            results.append(f"({tenths},{quiet_ms})->" + ("never" if hit is None else f"{round(hit[0])},{final - hit[1]:+d}"))
        print(key[:3], final, round(last_change), " ".join(results))


if __name__ == "__main__":
    main(sys.argv[1])
