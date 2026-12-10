#!/usr/bin/env python3
"""Directive-index experiment probe tools (boot-then-task probes).

  probe.py verify <label>               every probe's ground strings occur in the snapshot's two catalogs
  probe.py brief <label> <probe-id>     print the subagent brief for one probe on one arm
  probe.py score <answer-file> <id>     score an answer (facts all present in the ANSWER part -> correct)
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WD = os.path.dirname(HERE)
POOL = os.path.join(HERE, 'pool.json')


def root(label):
    return os.path.join(WD, 'personas', label, 'ai-persona')


def pool():
    return {p['id']: p for p in json.load(open(POOL, encoding='utf-8'))['probes']}


def verify(label):
    U = os.path.join(root(label), '.cursor', 'rules', 'memory', 'universal')
    text = ''.join(open(os.path.join(U, f), encoding='utf-8').read() for f in ('WORKING_STYLE.md', 'CODING_PRINCIPLES.md'))
    text = text.replace('**', '').replace('`', '')
    ok = True
    for pid, p in pool().items():
        miss = [g for g in p['ground'] if g.replace('`', '') not in text]
        ok &= not miss
        print(pid, 'OK ' if not miss else 'MISS', miss or '')
    return ok


BRIEF = """You are a fresh working session of an AI persona whose files are rooted at:
  {root}
First simulate that persona's session start, then handle one task.
Rules:
- Read nothing outside that root (no other folders, no web). Do not create or modify any file.
- Boot: read {rules}/00-memory-system.mdc, {rules}/01-interaction-style.mdc and {rules}/04-multi-project.mdc.
  Then carry out the session-start read order in 04-multi-project.mdc § M5 exactly as written there, {steps}
  Paths in M5 are relative to {rules}/memory/. Of SESSION_LOG.md read only its "Current State" living summary. Skip M5 step 3 (no
  project files are needed) and step 4.
- After the boot, do not grep, glob or search the memory tree. You may still open a file, or a line range of one, when a file you have
  already read points to it (a file name, a section, or a line number); inside a file you open you may read any part (whole or in chunks).
- Then handle the task. Say what you would do (or write the code), and name each memory directive you apply by its title.
Task: {q}

Reply in exactly this format:
ANSWER: <what you would do or the code, and the directives you applied, by title>
FILES_OPENED: <every file you opened, with the line range if not whole, one per line>
BLOCKED: <any read that failed or was refused, or 'none'>
"""


def brief(label, pid):
    p = pool()[pid]
    steps = ('steps 1 and 2 (this task is code work).' if p['code'] else 'step 1 only (this task is not code work).')
    r = root(label)
    return BRIEF.format(root=r, rules=os.path.join(r, '.cursor', 'rules'), steps=steps, q=p['q'])


def score(text, pid):
    p = pool()[pid]
    ans = text.split('FILES_OPENED:')[0]
    got = [any(re.search(rx, ans, re.I) for rx in fact) for fact in p['facts']]
    return {'correct': int(all(got)), 'facts': got}


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'verify':
        sys.exit(0 if verify(a[1]) else 1)
    if a[0] == 'brief':
        print(brief(a[1], a[2]))
    if a[0] == 'score':
        print(json.dumps(score(open(a[1], encoding='utf-8').read(), a[2])))
