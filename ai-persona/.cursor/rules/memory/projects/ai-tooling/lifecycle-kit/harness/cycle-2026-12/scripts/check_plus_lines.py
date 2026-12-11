"""Every '+' line of the staged live patch must be found by content in personas/<ver> (exact line, else whitespace-normalized substring)."""
import sys, glob, os, re
ver = sys.argv[1] if len(sys.argv) > 1 else 'v10'
WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
root = f'{WD}/personas/{ver}/ai-persona'
corpus = {os.path.join(d, f): open(os.path.join(d, f)).read() for d, _, fs in os.walk(root) for f in fs if f.endswith(('.md', '.mdc'))}  # os.walk: glob skips the hidden .cursor/
lines_set = {l for t in corpus.values() for l in t.split('\n')}
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
blob = norm('\n'.join(corpus.values()))
plus = [l[1:] for l in open(f'{WD}/foldin/live-since-d2f592f.patch').read().split('\n') if l.startswith('+') and not l.startswith('+++')]
ok = exact = 0; miss = []; blank = 0
for l in plus:
    if not l.strip(): blank += 1; continue
    if l in lines_set: exact += 1
    elif norm(l) in blob: ok += 1
    else:
        # table row reshaped into card + evidence: check every cell
        cells = [c.strip() for c in l.strip().strip('|').split(' | ')] if l.startswith('|') else []
        if cells and all(norm(c) in blob for c in cells if c not in ('0', '1', '2', '`[user]`', '—')):
            ok += 1; print('found by cells:', l[:90])
        else: miss.append(l)
print(f'{ver}: + lines {len(plus)} (blank {blank}); exact line {exact}; by content {ok}; missing {len(miss)}')
for m in miss: print('MISSING:', m[:200])
