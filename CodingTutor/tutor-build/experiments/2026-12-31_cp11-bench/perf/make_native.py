"""Make bench_native.py from bench_all.py and compile it for the board's native emitter. Host only.

Puts @micropython.native on the library-shaped functions and on the timed p*_ functions. The measuring helpers (time_n, measure, main,
...) and the two functions that need exec stay bytecode. If mpy-cross rejects a function, that function loses its decorator and the
compile is repeated. Prints the excluded names.

Usage: python make_native.py <mpy-cross binary> <output .mpy>
"""
import re
import subprocess
import sys

MPY_CROSS, OUT_MPY = sys.argv[1], sys.argv[2]
LIB = {"fill_lut", "_write_column", "render_inline", "render_helper", "render_add", "render_mul", "render_three", "render_old",
       "render_branch", "write_current", "_while_margins", "_for_margins", "write_for", "write_styled", "write_old", "render_window",
       "window_add", "window_mul", "ring_split", "ring_mod", "clamp_if", "clamp_minmax", "start_if", "start_min", "column_count",
       "wider_than", "_cell", "xy_to_index", "_check_type", "_acquire"}
NEVER = {"p12_py", "p12_mpy"}
SOURCE = open("bench_all.py", encoding="utf-8").read().split("\n")


def build(excluded):
    out = []
    for line in SOURCE:
        m = re.match(r"def (\w+)\(", line)
        if m:
            name = m.group(1)
            if name not in excluded and name not in NEVER and (name in LIB or re.match(r"p\d+_", name)):
                out.append("@micropython.native")
        out.append(line)
    return out


excluded = set()
for attempt in range(40):
    lines = build(excluded)
    open("bench_native.py", "w", encoding="utf-8").write("\n".join(lines))
    run = subprocess.run([MPY_CROSS, "-march=xtensawin", "bench_native.py", "-o", OUT_MPY], capture_output=True, text=True)
    if run.returncode == 0:
        print("compiled after %d attempt(s); decorated functions: %d; excluded: %s" % (attempt + 1, sum(1 for x in lines if x == "@micropython.native"), sorted(excluded)))
        sys.exit(0)
    text = run.stderr + run.stdout
    m = re.search(r"line (\d+)", text)
    if not m:
        print("compile failed without a line number:\n" + text)
        sys.exit(1)
    i = int(m.group(1)) - 1
    while i >= 0 and not re.match(r"def (\w+)\(", lines[i]):
        i -= 1
    name = re.match(r"def (\w+)\(", lines[i]).group(1)
    print("rejected: %s (%s)" % (name, text.strip().splitlines()[-1]))
    if name in excluded:
        print("already excluded; stopping")
        sys.exit(1)
    excluded.add(name)
sys.exit(1)
