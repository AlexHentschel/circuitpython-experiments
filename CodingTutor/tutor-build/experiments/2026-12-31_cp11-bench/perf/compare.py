"""Compare per-call medians of two bench captures (or a capture against the CSV block of an EXPERIMENT.md). Host only.

Usage: python compare.py <baseline file> <new file>   Output: id,variant  baseline_us  new_us  delta_us  delta_pct
"""
import re
import sys


def load(path):
    d = {}
    for line in open(path, errors="replace"):
        m = re.match(r"^(P\d+,[^,]+),([\d.]+),([\d.]+),", line.strip())
        if m:
            d[m.group(1)] = (float(m.group(2)), float(m.group(3)))
    return d


base, new = load(sys.argv[1]), load(sys.argv[2])
print("%-24s %10s %10s %9s %7s" % ("id,variant", "base_us", "new_us", "delta_us", "pct"))
for k, (o, _) in base.items():
    if k in new:
        n = new[k][0]
        print("%-24s %10.1f %10.1f %9.1f %6.1f%%" % (k, o, n, n - o, 100 * (n - o) / o if o else 0.0))
