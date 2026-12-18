#!/usr/bin/env python3
"""Build the claims inventory from v0 (run once in I0; frozen afterwards — bug fixes are logged in HEARTBEAT § Decisions).

Output: WD/ledger/inventory.jsonl, one item per line:
  directive — title/scope/count/status/last_applied of a WS/CP catalog row (checked against cards structurally)
  quote     — quoted text (verbatim, whitespace-normalized)
  heading   — a heading of a concept / project file (must survive as text)
  text      — a sentence fragment >= 30 chars (normalized; must survive somewhere in the candidate tree)
"""
import os
import re
import json
import glob
import hashlib
import pl

ROOT = pl.snap('v0')
M = pl.mem(ROOT)
R = pl.rules(ROOT)

# cycle 2026-12-16: every memory .md (the cycle moves text between files: session-log archives, concept splits,
# CONCLUSIONS archive, MONITORING compaction), except the read-only lifecycle-kit archive, which this cycle does not touch.
FILES = sorted(
    os.path.relpath(os.path.join(d, f), M)
    for d, _, fs in os.walk(M) for f in fs
    if f.endswith('.md') and '/lifecycle-kit/archive' not in os.path.join(d, f)
)
RULE_FILES = sorted(os.path.relpath(os.path.join(d, f), R) for d, _, fs in os.walk(R) for f in fs
                    if f.endswith(('.mdc', '.md')) and not os.path.join(d, f).startswith(M))


def iid(*parts):
    return hashlib.sha1('\x1f'.join(parts).encode()).hexdigest()[:12]


def main():
    items = []
    seen = set()

    def add(kind, f, line, **kw):
        key = (kind, kw.get('text') or kw.get('title'))
        if key in seen:
            return
        seen.add(key)
        it = {'id': iid(kind, f, str(line), json.dumps(kw, sort_keys=True)), 'kind': kind, 'file': f, 'line': line}
        it.update(kw)
        items.append(it)

    targets = [('memory/' + f, os.path.join(M, f)) for f in FILES] + [(f, os.path.join(R, f)) for f in RULE_FILES]
    for f, p in targets:
        lines = pl.read(p).split('\n')
        is_catalog = f.endswith(('WORKING_STYLE.md', 'CODING_PRINCIPLES.md'))
        if is_catalog:
            for ln, sec, c, meta in pl.directive_rows(p):
                add('directive', f, ln, section=sec, **meta)
        for ln, line in enumerate(lines, 1):
            if not line.strip():
                continue
            if line.startswith('#'):
                h = pl.norm_loose(line.lstrip('#'))
                if len(h) >= 8:
                    add('heading', f, ln, text=h)
                continue
            for q in pl.quotes(line):
                add('quote', f, ln, text=q)
            c = pl.cells(line)
            if c is not None:
                if pl.is_sep(c):
                    continue
                parts = c
            else:
                parts = [line]
            for part in parts:
                for frag in pl.fragments(part):
                    add('text', f, ln, text=frag)
    out = os.path.join(pl.WD, 'ledger', 'inventory.jsonl')
    with open(out, 'w', encoding='utf-8') as fh:
        for it in items:
            fh.write(json.dumps(it, ensure_ascii=False) + '\n')
    by = {}
    for it in items:
        by[it['kind']] = by.get(it['kind'], 0) + 1
    print('inventory items:', len(items), by, '->', out)


if __name__ == '__main__':
    main()
