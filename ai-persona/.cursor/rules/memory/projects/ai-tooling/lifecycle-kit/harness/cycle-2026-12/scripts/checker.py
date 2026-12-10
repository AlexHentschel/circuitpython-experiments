#!/usr/bin/env python3
"""Mechanical checker for a persona snapshot.

usage: checker.py <label-or-path> [--json out.json] [--quiet]

Checks
  sizes      always-read budgets (Targets 1)
  tables     rows whose column count differs from the table header; blank lines inside a table
  dates      'Last updated: D' header older than the newest dated entry of the same file
  refs       unresolved path references (backtick paths, markdown links, bare a/b.md tokens)
  index      _INDEX <-> file coverage (concepts, projects, reference)
  dups       duplicate paragraphs / cells > 200 chars (normalized)
  cards      card status/count consistency in WS/CP (count integer, valid scope, status vs Notes, promotion-due)
"""
import os
import re
import sys
import json
import glob
import pl

BUDGETS = {
    'memory/universal/DIRECTIVES_INDEX.md': 20_000,
    'memory/universal/WORKING_STYLE.md': 50_000,
    'memory/universal/CODING_PRINCIPLES.md': 50_000,
    'memory/universal/MONITORING.md': 30_000,
    'memory/concepts/_INDEX.md': 20_000,
    'memory/projects/circuitpython-exp16-planetx/CONTEXT.md': 20_000,
    'memory/projects/_INDEX.md': 20_000,
}
CENTRAL_SL_BUDGET = 12_000  # living summary + Source-of-truth map
HOME = os.path.expanduser('~')
SCOPES = {'[universal]', '[user]', '[project]', '[task]'}


def central_sl_size(root):
    p = os.path.join(pl.mem(root), 'SESSION_LOG.md')
    t = pl.read(p).split('\n')
    size, on = 0, False
    for l in t:
        if l.startswith('## '):
            on = l.startswith('## Current State') or l.startswith('## Source-of-truth map')
        if l.startswith('# ') or on:
            size += len(l.encode()) + 1
    return size


def check_sizes(root):
    out = []
    R = pl.rules(root)
    for f, b in BUDGETS.items():
        p = os.path.join(R, f)
        if os.path.exists(p):
            s = os.path.getsize(p)
            out.append({'file': f, 'bytes': s, 'budget': b, 'ok': s <= b})
        else:
            out.append({'file': f, 'bytes': None, 'budget': b, 'ok': False, 'note': 'missing'})
    s = central_sl_size(root)
    out.append({'file': 'memory/SESSION_LOG.md (living summary + SoT map)', 'bytes': s, 'budget': CENTRAL_SL_BUDGET,
                'ok': s <= CENTRAL_SL_BUDGET})
    return out


def check_tables(root):
    out = []
    for p in pl.iter_text_files(root):
        if not p.endswith(('.md', '.mdc')):
            continue
        lines = pl.read(p).split('\n')
        width, in_code = None, False
        for i, l in enumerate(lines):
            if l.strip().startswith('```'):
                in_code = not in_code
            if in_code:
                continue
            c = pl.cells(l)
            if c is None:
                if width is not None and not l.strip() and i + 1 < len(lines):
                    nxt = pl.cells(lines[i + 1])
                    nn = pl.cells(lines[i + 2]) if i + 2 < len(lines) else None
                    if nxt is not None and not pl.is_sep(nn):
                        out.append({'file': pl.rel(root, p), 'line': i + 1, 'issue': 'blank line inside table'})
                        continue
                width = None
                continue
            if i + 1 < len(lines) and pl.is_sep(pl.cells(lines[i + 1])):
                width = len(c)
                continue
            if pl.is_sep(c):
                continue
            if not l.rstrip().endswith('|'):
                out.append({'file': pl.rel(root, p), 'line': i + 1, 'issue': 'row without closing pipe'})
            if width is not None and len(c) != width:
                out.append({'file': pl.rel(root, p), 'line': i + 1, 'issue': f'{len(c)} cells, header has {width}'})
    return out


DATE = re.compile(r'\b(20\d\d-\d\d-\d\d)\b')


def check_dates(root):
    out = []
    for p in pl.iter_text_files(root):
        t = pl.read(p)
        head = '\n'.join(t.split('\n')[:10])  # header only (CHANGELOG quotes old headers further down)
        m = re.search(r'^(?:\*\*)?Last updated(?:\*\*)?:?\s*(?:\*\*)?\s*(20\d\d-\d\d-\d\d)', head, re.M)
        if not m:
            continue
        newest = max(DATE.findall(t))
        if newest > m.group(1):
            out.append({'file': pl.rel(root, p), 'header': m.group(1), 'newest_date_in_file': newest})
    return out


REF_PATTERNS = [
    re.compile(r'`([^`\s]+?\.(?:md|mdc|py|sh|json|txt|ya?ml))(?:\s*§[^`]*)?`'),
    re.compile(r'\]\(([^)\s#]+?\.(?:md|mdc|py|sh|json|txt))(?:#[^)]*)?\)'),
    re.compile(r'(?<![`\w/.\-])((?:\.\.?/|~/|/)?[\w.\-]+/[\w./\-]+?\.(?:md|mdc|py|sh))(?![\w`])'),
]


def resolve(root, src, ref):
    ref = ref.strip().rstrip('.,;:)')
    if any(x in ref for x in ('<', '>', '*', '{', '}', '…', '...', '$')):
        return True  # placeholder / glob
    if ref.startswith('http'):
        return True
    cands = []
    if ref.startswith('~/'):
        cands.append(os.path.join(HOME, ref[2:]))
    elif ref.startswith('/'):
        cands.append(ref)
    else:
        R = pl.rules(root)
        bases = [os.path.dirname(src), R, os.path.join(R, 'memory'), os.path.join(R, 'memory', 'universal'),
                 os.path.join(R, 'memory', 'concepts'), os.path.join(R, 'memory', 'projects'),
                 os.path.join(R, 'reference'), os.path.join(root, '.cursor'), os.path.join(root, '.cursor', 'skills'),
                 root, os.path.dirname(root), pl.REPO, os.path.join(R, 'memory', 'projects', 'ai-tooling', 'lifecycle-kit')]
        # live persona copy too: snapshot paths named relative to the real repo
        for b in bases:
            cands.append(os.path.join(b, ref))
        r2 = re.sub(r'^(?:CircuitPython/)?ai-persona/', '', ref)
        cands.append(os.path.join(root, r2))
        r3 = re.sub(r'^\.cursor/rules/', '', r2)
        cands.append(os.path.join(R, r3))
    for c in cands:
        if os.path.exists(c):
            return True
    tail = '/'.join(ref.split('/')[-2:]).lstrip('./')
    if tail in _snapshot_index(root):
        return True
    return tail in _external_index()


_SNAP_IDX = {}
_EXT_IDX = []
EXTERNAL_ROOTS = [pl.REPO, os.path.join(HOME, 'Projects/Family/Bamboo-Lamp'), os.path.join(HOME, 'Development/claude-code'),
                  os.path.join(HOME, 'Git/rnd-ai-skills'), os.path.join(HOME, 'Git/onflow/high-assurance-engineering'),
                  os.path.join(HOME, '.cursor/skills'), os.path.join(HOME, '.claude')]
SKIP_DIRS = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', 'personas', 'stubArchive', 'site-packages'}


def _walk_tails(base, acc):
    for d, ds, fs in os.walk(base):
        ds[:] = [x for x in ds if x not in SKIP_DIRS]
        for f in fs:
            acc.add(f)
            acc.add(os.path.basename(d) + '/' + f)


def _snapshot_index(root):
    if root not in _SNAP_IDX:
        acc = set()
        _walk_tails(os.path.join(root, '.cursor'), acc)
        _SNAP_IDX[root] = acc
    return _SNAP_IDX[root]


def _external_index():
    if not _EXT_IDX:
        acc = set()
        for b in EXTERNAL_ROOTS:
            if os.path.isdir(b):
                _walk_tails(b, acc)
        _EXT_IDX.append(acc)
    return _EXT_IDX[0]


def check_refs(root):
    out = []
    for p in pl.iter_text_files(root):
        if not p.endswith(('.md', '.mdc')):
            continue
        for i, l in enumerate(pl.read(p).split('\n'), 1):
            seen = set()
            for rx in REF_PATTERNS:
                for m in rx.finditer(l):
                    ref = m.group(1)
                    if ref in seen:
                        continue
                    seen.add(ref)
                    if not resolve(root, p, ref):
                        out.append({'file': pl.rel(root, p), 'line': i, 'ref': ref})
    return out


def check_index(root):
    out = []
    M = pl.mem(root)
    R = pl.rules(root)
    ci = pl.read(os.path.join(M, 'concepts', '_INDEX.md'))
    for p in sorted(glob.glob(os.path.join(M, 'concepts', '**', '*.md'), recursive=True)):
        b = os.path.relpath(p, os.path.join(M, 'concepts'))
        if b.startswith('_'):
            continue
        if b not in ci and os.path.basename(b) not in ci:
            out.append({'index': 'concepts/_INDEX.md', 'missing_file_entry': b})
    for m in set(re.findall(r'`([\w\-/]+\.md)`', ci)):
        if not os.path.exists(os.path.join(M, 'concepts', m)) and not m.startswith(('universal/', 'projects/')) \
                and not os.path.exists(os.path.join(M, m)):
            out.append({'index': 'concepts/_INDEX.md', 'entry_without_file': m})
    pi = pl.read(os.path.join(M, 'projects', '_INDEX.md'))
    for d in sorted(os.listdir(os.path.join(M, 'projects'))):
        if os.path.isdir(os.path.join(M, 'projects', d)) and d not in pi:
            out.append({'index': 'projects/_INDEX.md', 'missing_project': d})
    ri = pl.read(os.path.join(R, 'reference', '_INDEX.md'))
    for p in sorted(glob.glob(os.path.join(R, 'reference', '*.md'))):
        b = os.path.basename(p)
        if b != '_INDEX.md' and b not in ri:
            out.append({'index': 'reference/_INDEX.md', 'missing_file_entry': b})
    return out


def check_dups(root):
    seen = {}
    for p in pl.iter_text_files(root):
        if not p.endswith(('.md', '.mdc')):
            continue
        rp = pl.rel(root, p)
        if 'lifecycle-kit/archive' in rp:
            continue
        for i, l in enumerate(pl.read(p).split('\n'), 1):
            c = pl.cells(l)
            parts = c if c else [l]
            for part in parts:
                n = pl.norm_loose(part)
                n = re.sub(r'^[-*>\s]+', '', n)
                if len(n) > 200:
                    seen.setdefault(n, []).append(f'{rp}:{i}')
    return [{'text': k[:120], 'at': v} for k, v in seen.items() if len(v) > 1]


def check_cards(root):
    out = []
    for f in ('memory/universal/WORKING_STYLE.md', 'memory/universal/CODING_PRINCIPLES.md'):
        p = os.path.join(pl.rules(root), f)
        for ln, sec, c, m in pl.directive_rows(p):
            notes = c[4] if len(c) > 4 else ''
            iss = []
            if not re.fullmatch(r'\d+', m['count']):
                iss.append(f"count not an integer: {m['count']!r}")
            if m['scope'].strip('`') not in SCOPES:
                iss.append(f"scope not a valid tag: {m['scope']!r}")
            if m['status'].startswith('experimental') and re.search(r'[Ss]tatus[^.]{0,20}`?established`?(?! after)', notes) \
                    and not re.search(r'established` (after|once)|promote to `established`', notes):
                iss.append('experimental prefix but Notes mention established status')
            if m['status'] == 'established' and re.search(r'Status[:\s]+`?\(?experimental', notes):
                iss.append('no experimental prefix but Notes say experimental')
            cnt = int(m['count']) if m['count'].isdigit() else 0
            if m['status'].startswith('experimental') and cnt >= 3:
                iss.append(f'promotion-due candidate (experimental, count {cnt}) — check the file bar')
            if iss:
                out.append({'file': f, 'line': ln, 'title': m['title'][:90], 'issues': iss})
    return out


def main():
    a = sys.argv[1:]
    label = a[0]
    root = pl.snap(label)
    res = {
        'label': label,
        'sizes': check_sizes(root),
        'tables': check_tables(root),
        'dates': check_dates(root),
        'refs': check_refs(root),
        'index': check_index(root),
        'dups': check_dups(root),
        'cards': check_cards(root),
    }
    if '--delta' in a:
        base = pl.snap(a[a.index('--delta') + 1])
        old = {x['ref'] for x in check_refs(base)}
        res['new_dangling'] = [x for x in res['refs'] if x['ref'] not in old]
    if '--json' in a:
        with open(a[a.index('--json') + 1], 'w', encoding='utf-8') as fh:
            json.dump(res, fh, ensure_ascii=False, indent=1)
    print(f'== checker {label}')
    for s in res['sizes']:
        print(f"  size {'OK ' if s['ok'] else 'OVER'} {s['bytes']!s:>7} / {s['budget']:>6}  {s['file']}")
    for k in ('tables', 'dates', 'refs', 'index', 'dups', 'cards', 'new_dangling'):
        if k in res:
            print(f'  {k}: {len(res[k])}')
    if '--quiet' not in a:
        for k in ('new_dangling', 'tables', 'dates', 'index', 'cards', 'dups') + (('refs',) if '--refs' in a else ()):
            if k not in res:
                continue
            for x in res[k][:80]:
                print(f'   [{k}]', json.dumps(x, ensure_ascii=False)[:230])


if __name__ == '__main__':
    main()
