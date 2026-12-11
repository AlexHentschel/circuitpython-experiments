#!/usr/bin/env python3
"""Check that every line of a snapshot's DIRECTIVES_INDEX.md points at the card it names, and that every card has one line.

usage: verify_index.py <rules-dir>
"""
import os
import re
import sys

rules = sys.argv[1]
U = os.path.join(rules, 'memory', 'universal')
idx = open(os.path.join(U, 'DIRECTIVES_INDEX.md'), encoding='utf-8').read().split('\n')
cur, bad, seen = None, 0, {}
for l in idx:
    if l.startswith('## '):
        cur = l[3:].strip()
        continue
    m = re.match(r'- (.*?) — .* · L(\d+)$', l)
    if not m:
        continue
    seen.setdefault(cur, set()).add(int(m.group(2)))
    t = m.group(1).split('…')[0][:25]
    row = open(os.path.join(U, cur), encoding='utf-8').read().split('\n')[int(m.group(2)) - 1]
    if t not in row.replace('*', '').replace('`', ''):
        bad += 1
        print('MISMATCH', cur, m.group(2), t)
for name, lines in seen.items():
    text = open(os.path.join(U, name), encoding='utf-8').read().split('\n')
    cards = {i for i, l in enumerate(text, 1) if l.startswith('| **')}
    missing = sorted(cards - lines)
    print(name, 'index lines', len(lines), 'card rows', len(cards), 'missing', missing)
print('mismatches', bad)
