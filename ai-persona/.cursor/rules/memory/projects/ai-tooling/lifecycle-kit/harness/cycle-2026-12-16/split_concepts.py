#!/usr/bin/env python3
"""Move `### ` sections verbatim from a concept hub to a topic file (cycle 2026-12-16).
usage: split_concepts.py <label> <hub.md> <topic.md> <title-line-for-new-file> <intro-line> <heading-prefix> [<heading-prefix> ...]
Each heading-prefix must match exactly one `### ` heading of the hub. The section (heading to the next `### `/`## ` heading) moves
verbatim, in hub order; the hub keeps the heading with a one-line stub pointer so inbound `hub § heading` refs still resolve."""
import os, re, sys, pl
label, hub, topic, title, intro = sys.argv[1:6]; prefixes = sys.argv[6:]
C = os.path.join(pl.mem(pl.snap(label)), 'concepts')
t = pl.read(os.path.join(C, hub))
parts = re.split(r'(?m)^(?=#{2,3} )', t)
moved = []
for pre in prefixes:
    hits = [i for i, p in enumerate(parts) if p.startswith('### ') and p.startswith(pre)]
    if len(hits) != 1:
        sys.exit(f'REFUSED: {pre!r} matches {len(hits)} sections')
    i = hits[0]; sec = parts[i]
    head = sec.split('\n', 1)[0]
    short = re.sub(r'^###\s+(concept:\s*)?', '', head)
    short = re.sub(r'\s+`(evidence-supported|unverified)`.*$', '', short).strip()
    moved.append((i, sec))
    trail = '\n---\n\n' if sec.rstrip().endswith('---') else '\n'
    parts[i] = f"{head}\nMoved to `{topic}` § {short} (2026-12-16, memory-maintenance cycle 2026-12-16 split; text unchanged).\n{trail}"
moved.sort()
body = ''.join(s if s.endswith('\n') else s + '\n' for _, s in moved)
tp = os.path.join(C, topic)
assert not os.path.exists(tp), 'topic file exists'
open(tp, 'w', encoding='utf-8').write(f'{title}\n\n{intro}\n\n' + body)
open(os.path.join(C, hub), 'w', encoding='utf-8').write(''.join(parts))
print(f'{hub}: moved {len(moved)} sections -> {topic}; hub {len("".join(parts).encode())} B, topic {os.path.getsize(tp)} B')
