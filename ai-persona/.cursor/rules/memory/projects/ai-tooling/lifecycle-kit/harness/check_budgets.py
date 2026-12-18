#!/usr/bin/env python3
"""Size-budget check for the persona's session-start reads (regrowth guard).

The session-start read order (`04-multi-project.mdc § M5`) works only if each always-read file fits one whole Read call. This script
compares each file against its byte budget (`00-memory-system.mdc § Maintenance`) and lists the ones over budget.

usage: check_budgets.py [RULES_DIR] [--project SLUG] [--hook]
  Each line also shows the headroom (bytes and percent left); a maintenance pass aims for at least HEADROOM_TARGET percent
  (`00-memory-system.mdc § Maintenance` item 7), and a file below it is marked `low`.
  RULES_DIR   the persona's `.cursor/rules` folder; default: found from this file's location.
  --project   also check `memory/projects/<SLUG>/CONTEXT.md` (default: every project folder that has a CONTEXT.md).
  --hook      print only the over-budget lines, as one short warning block, and always exit 0 (for a SessionStart hook).
Exit code without --hook: 0 if every file is within budget, 1 otherwise. Standard library only.
"""
import os
import sys

# Bytes, not characters: the Read tool's size limit is in bytes. Keep in step with `00-memory-system.mdc § Maintenance`.
BUDGETS = {
    'memory/universal/DIRECTIVES_INDEX.md': 30_000,
    'memory/universal/MONITORING.md': 30_000,
    'memory/concepts/_INDEX.md': 20_000,
}
CENTRAL_SL = 'memory/SESSION_LOG.md'
CENTRAL_SL_BUDGET = 12_000  # only the sections read at session start: living summary + Source-of-truth map
CONTEXT_BUDGET = 20_000     # the active project's CONTEXT.md
HEADROOM_TARGET = 15        # percent of the budget left after a maintenance pass (room to learn before the next limit)
# The two directive catalogs have no file budget (never read whole; the index is the read path); each card stays short instead.
CATALOGS = ('memory/universal/WORKING_STYLE.md', 'memory/universal/CODING_PRINCIPLES.md')
CARD_MAX = 1_400            # bytes per card row; longer detail belongs in the card's *_EVIDENCE.md entry


def default_rules():
    here = os.path.dirname(os.path.abspath(__file__))
    # harness → lifecycle-kit → ai-tooling → projects → memory → rules
    return os.path.normpath(os.path.join(here, *(['..'] * 5)))


def session_start_part(path):
    """Bytes of the central SESSION_LOG that session start reads: the title plus the two named `##` sections."""
    size, on = 0, False
    with open(path, encoding='utf-8') as f:
        for line in f:
            if line.startswith('## '):
                on = line.startswith('## Current State') or line.startswith('## Source-of-truth map')
            if line.startswith('# ') or on:
                size += len(line.encode('utf-8'))
    return size


def rows(rules, project=None):
    out = []
    for rel, budget in BUDGETS.items():
        p = os.path.join(rules, rel)
        if os.path.exists(p):
            out.append((rel, os.path.getsize(p), budget))
    p = os.path.join(rules, CENTRAL_SL)
    if os.path.exists(p):
        out.append((CENTRAL_SL + ' (living summary + Source-of-truth map)', session_start_part(p), CENTRAL_SL_BUDGET))
    proj = os.path.join(rules, 'memory', 'projects')
    slugs = [project] if project else sorted(d for d in os.listdir(proj) if os.path.isfile(os.path.join(proj, d, 'CONTEXT.md')))
    for s in slugs:
        p = os.path.join(proj, s, 'CONTEXT.md')
        if os.path.exists(p):
            out.append((f'memory/projects/{s}/CONTEXT.md', os.path.getsize(p), CONTEXT_BUDGET))
    return out


def main(argv):
    hook = '--hook' in argv
    project = argv[argv.index('--project') + 1] if '--project' in argv else None
    pos = [a for i, a in enumerate(argv) if not a.startswith('--') and (i == 0 or argv[i - 1] != '--project')]
    rules = pos[0] if pos else default_rules()
    if not os.path.isdir(os.path.join(rules, 'memory')):
        print(f'check_budgets: no memory/ folder under {rules}', file=sys.stderr)
        return 0 if hook else 2
    res = rows(rules, project)
    over = [r for r in res if r[1] > r[2]]
    if hook:
        if over:
            print('## Memory size warning (regrowth guard, 00-memory-system.mdc § Maintenance)')
            for rel, size, budget in over:
                print(f'- {rel}: {size:,} B > budget {budget:,} B — it no longer reads whole in one Read call.')
            print('Read it in parts for now. Do not trim it mid-task; add an entry to memory/MAINTENANCE_BACKLOG.md and tell Alex.')
        return 0
    for rel in CATALOGS:
        p = os.path.join(rules, rel)
        if os.path.exists(p):
            with open(p, encoding='utf-8') as f:
                cards = [len(l.encode('utf-8')) for l in f if l.startswith('| **')]
            long_ = sum(1 for c in cards if c > CARD_MAX)
            print(f"{'long' if long_ else 'ok  '} {len(cards):>3} cards, {long_} over {CARD_MAX:,} B, largest {max(cards, default=0):,} B  {rel} (no file budget)")
    for rel, size, budget in res:
        left = budget - size
        pct = 100 * left / budget
        tag = 'OVER' if size > budget else ('low ' if pct < HEADROOM_TARGET else 'ok  ')
        print(f"{tag} {size:>7,} / {budget:>7,} B  headroom {left:>7,} B ({pct:4.1f}%)  {rel}")
    return 1 if over else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
