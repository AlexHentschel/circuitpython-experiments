#!/usr/bin/env python3
"""Verbatim-move check for log archives (cycle 2026-12-16).

usage: blocks.py <label> <live-relpath> [<live-relpath> ...]   (paths relative to .cursor/rules/memory/)

For each live file F with an archive sibling F.archive.md (same folder, name with `.archive` before `.md`) in snapshot <label>:
the multiset of `## `-blocks (a heading line and everything up to the next `## ` heading) in F + archive equals the multiset in v0's F,
byte for byte. Blocks whose heading starts with '## Archive' (the pointer section) are ignored in the candidate. Exit 1 on any difference.
"""
import os
import re
import sys
import collections
import pl


def blocks(text):
    parts = re.split(r'(?m)^(?=## )', text)
    return [p.rstrip('\n') for p in parts[1:]]


def main():
    label, files = sys.argv[1], sys.argv[2:]
    bad = 0
    for f in files:
        v0 = pl.read(os.path.join(pl.mem(pl.snap('v0')), f))
        live_p = os.path.join(pl.mem(pl.snap(label)), f)
        arch_p = re.sub(r'\.md$', '.archive.md', live_p)
        cand = blocks(pl.read(live_p)) + (blocks(pl.read(arch_p)) if os.path.exists(arch_p) else [])
        cand = [b for b in cand if not b.startswith('## Archive')]
        a, b = collections.Counter(blocks(v0)), collections.Counter(cand)
        lost, added = a - b, b - a
        ok = not lost and not added
        bad += not ok
        print(f"{'OK ' if ok else 'BAD'} {f}: v0 blocks {sum(a.values())}, candidate {sum(b.values())} (live + archive); lost {sum(lost.values())}, added {sum(added.values())}")
        for x in list(lost)[:5]:
            print('   lost:', x.split('\n', 1)[0][:120])
        for x in list(added)[:5]:
            print('   added:', x.split('\n', 1)[0][:120])
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
