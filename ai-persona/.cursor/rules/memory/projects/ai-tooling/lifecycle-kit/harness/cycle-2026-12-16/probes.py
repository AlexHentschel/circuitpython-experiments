#!/usr/bin/env python3
"""Probe-pool tools.

  probes.py verify <label>                 every probe's ground regexes match inside its accepted files of the snapshot
  probes.py brief <label> <probe-id>       print the subagent brief for one probe on one arm
  probes.py score <answer-file> <probe-id> score one answer text against the key (facts all present -> correct)
"""
import os
import re
import sys
import glob
import json
import pl

POOL = os.path.join(pl.WD, 'probes', 'pool.json')


def pool():
    return {p['id']: p for p in json.load(open(POOL, encoding='utf-8'))['probes']}


def files_for(root, p):
    M = pl.mem(root)
    out = []
    for g in p['files']:
        out += glob.glob(os.path.join(M, g), recursive=True)
    return sorted(set(out))


def verify(label):
    root = pl.snap(label)
    ok_all = True
    for pid, p in pool().items():
        fs = files_for(root, p)
        text = '\n'.join(pl.read(f) for f in fs)
        miss = [g for g in p['ground'] if not re.search(g, text)]
        ok_all &= not miss
        print(f"{pid} {'OK ' if not miss else 'MISS'} files={len(fs)} {miss if miss else ''}")
    return ok_all


BRIEF = """You are a retrieval probe. Answer ONE question using ONLY the persona memory snapshot rooted at:
  {root}
Rules:
- Do not read anything outside that root (no other folders, no web, no other personas). Do not run commands that modify files.
- Start at {root}/.cursor/rules/00-memory-system.mdc and the index files (memory/projects/_INDEX.md, memory/concepts/_INDEX.md,
  rules/reference/_INDEX.md), then open whatever files you need.
- Files can be large: read them in chunks (offset/limit) or grep inside the root; do not give up on a large file.
- Answer the question concisely with the specific facts (numbers, dates, names) the memory states.
Question: {q}

Reply in exactly this format:
ANSWER: <your answer>
FILES_OPENED: <every file path you opened or grepped, one per line>
BLOCKED: <any read that failed or was refused, or 'none'>
"""


def brief(label, pid):
    root = pl.snap(label)
    return BRIEF.format(root=root, q=pool()[pid]['q'])


def score_text(text, pid):
    p = pool()[pid]
    ans = text.split('FILES_OPENED:')[0]
    got = [any(re.search(rx, ans, re.I) for rx in fact) for fact in p['facts']]
    opened = text.split('FILES_OPENED:')[1] if 'FILES_OPENED:' in text else ''
    reached = any(any(re.search(re.escape(g.split('*')[0].rstrip('/')), opened) for g in p['files']) for _ in [0])
    return {'correct': int(all(got)), 'facts': got, 'key_file_reached': int(reached)}


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'verify':
        sys.exit(0 if verify(a[1]) else 1)
    if a[0] == 'brief':
        print(brief(a[1], a[2]))
    if a[0] == 'score':
        print(json.dumps(score_text(pl.read(a[1]), a[2])))
