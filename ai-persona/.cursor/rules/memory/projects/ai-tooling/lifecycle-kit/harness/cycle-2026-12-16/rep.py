#!/usr/bin/env python3
"""Exact-once text replacement in a snapshot file: rep.py <label> <relpath-under-memory-or-rules> <old-file> <new-file>.
Refuses unless <old> occurs exactly once. Paths starting with 'rules:' are relative to .cursor/rules/."""
import os, sys, pl
label, rp, of, nf = sys.argv[1:5]
base = pl.rules(pl.snap(label)) if rp.startswith('rules:') else pl.mem(pl.snap(label))
p = os.path.join(base, rp.split(':', 1)[1] if rp.startswith('rules:') else rp)
s = pl.read(p); old = open(of, encoding='utf-8').read(); new = open(nf, encoding='utf-8').read()
n = s.count(old)
if n != 1:
    sys.exit(f'REFUSED {rp}: old text occurs {n} times')
open(p, 'w', encoding='utf-8').write(s.replace(old, new))
print(f'ok {rp}: -{len(old)} +{len(new)} B')
