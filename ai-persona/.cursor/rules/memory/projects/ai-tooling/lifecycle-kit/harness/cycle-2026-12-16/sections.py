#!/usr/bin/env python3
"""Section-ref check: every `<file>.md § <Section>` mention whose file is a known memory file must name a heading in that file.
usage: sections.py <label> [--root DIR ...]  (extra roots: staged outside-repo copies, scanned but resolved against the snapshot)"""
import os, re, sys
import pl
R = pl.snap(sys.argv[1]); RULES = os.path.join(R, '.cursor', 'rules')
extra = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == '--root']
files = {}
for dp, _, fs in os.walk(R):
    for f in fs:
        if f.endswith(('.md', '.mdc')):
            files.setdefault(f, []).append(os.path.join(dp, f))
heads = {}
def headings(p):
    if p not in heads:
        hs = []
        for l in open(p, encoding='utf-8', errors='replace'):
            m = re.match(r'#{1,6}\s+(.*)', l)
            if m:
                hs.append(re.sub(r'[`*]', '', m.group(1)).strip().lower())
        heads[p] = hs
    return heads[p]
REF = re.compile(r'`?([\w./-]+\.mdc?)`?\s*§\s*([^`|;,()\n]{3,80})')
def norm(x):
    return re.sub(r'[`*]', '', x).strip().lower()
bad = []
scan = [p for ps in files.values() for p in ps]
for root in extra:
    for dp, _, fs in os.walk(root):
        scan += [os.path.join(dp, f) for f in fs if f.endswith(('.md', '.mdc', '.sh'))]
for p in scan:
    for n, l in enumerate(open(p, encoding='utf-8', errors='replace'), 1):
        for m in REF.finditer(l):
            fn = os.path.basename(m.group(1)); sec = norm(m.group(2))
            sec = re.split(r'\s[—–-]\s|\.\s|:\s', sec)[0].strip().rstrip('·.: "').strip().strip('"')
            if fn not in files or len(sec) < 3:
                continue
            ok = False
            # cycle 2026-12-16: a log's archive sibling (<name>.archive.md) resolves <name>.md refs; the live file's pointer names it
            for t in files[fn] + files.get(fn[:-3] + '.archive.md', []):
                hs = headings(t)
                if any(h.startswith(sec[:25]) or sec[:25] in h for h in hs):
                    ok = True; break
            if not ok:
                bad.append((os.path.relpath(p, R) if p.startswith(R) else p, n, m.group(1), m.group(2).strip()[:60]))
for b in bad:
    print('\t'.join(map(str, b)))
print(f'# {len(bad)} unresolved section refs', file=sys.stderr)
