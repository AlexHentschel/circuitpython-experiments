#!/usr/bin/env python3
"""Window rule for on-demand logs (cycle 2026-12-16): archive_logs.py <label> <relpath> [--target BYTES] [--min-keep N] [--dry]

Splits the file into a preamble and `## ` blocks. A block is dated if its heading has a YYYY-MM-DD date (first one in the heading).
Non-dated blocks stay live. Dated blocks: sorted newest first by date (ties keep file order); the newest are kept until adding the next
date would push the live file past --target (default 60000 B); at least --min-keep (default 2) dated blocks stay; the cut is at a date
boundary (all blocks of one date stay together). Moved blocks go verbatim, in their original order, to <name>.archive.md (created with a
header, or appended). A pointer line is inserted into the live preamble. Prints the cut date and sizes."""
import os, re, sys, pl

def split(t):
    parts = re.split(r'(?m)^(?=## )', t)
    return parts[0], parts[1:]

KEEP_LIVE = ('## Open Questions', '## Project living summary', '## Sessions', '## Current State (living summary)',
             '## Source-of-truth map', '## Cross-project & tooling sessions')


def raw_date(b):
    """Date of an entry: the heading starts with YYYY-MM-DD (optionally after 'Session N — ')."""
    m = re.match(r'## (?:Session \d+\S* )?(\d{4}-\d{2}-\d{2})', b)
    return m.group(1) if m else None


def assign(blocks, move_headings=()):
    """Effective date per block: dated blocks their own; a non-dated block inherits the preceding dated block's date
    (relocated sub-sections travel with their entry), except KEEP_LIVE sections and leading non-dated blocks (None = stays).
    A heading listed in move_headings is treated as dated by the date inside its heading."""
    out, cur = [], None
    for b in blocks:
        h = b.split('\n', 1)[0]
        d = raw_date(b)
        if any(h.startswith(m) for m in move_headings):
            d = re.search(r'(\d{4}-\d{2}-\d{2})', h).group(1)
        if d:
            cur = d; out.append(d)
        elif any(h.startswith(k) for k in KEEP_LIVE):
            out.append(None)
        else:
            out.append(cur)
    return out

def main():
    a = sys.argv[1:]
    label, rel = a[0], a[1]
    target = int(a[a.index('--target') + 1]) if '--target' in a else 60000
    mink = int(a[a.index('--min-keep') + 1]) if '--min-keep' in a else 2
    p = os.path.join(pl.mem(pl.snap(label)), rel)
    t = pl.read(p)
    pre, blocks = split(t)
    mh = [a[i + 1] for i, x in enumerate(a) if x == '--move-heading']
    ds = assign(blocks, mh)
    bd = list(zip(blocks, ds))
    dated = sorted({d for _, d in bd if d}, reverse=True)
    fixed = len(pre.encode()) + sum(len(b.encode()) for b, d in bd if not d) + 400
    keep_dates, size, nkept = set(), fixed, 0
    for d in dated:
        s = sum(len(b.encode()) for b, x in bd if x == d)
        n = sum(1 for b, x in bd if x == d)
        if size + s > target and nkept >= mink:
            break
        keep_dates.add(d); size += s; nkept += n
    cut = min(keep_dates)
    live = [b for b, d in bd if not d or d in keep_dates]
    moved = [b for b, d in bd if d and d not in keep_dates]
    mdates = [d for b, d in bd if d and d not in keep_dates]
    print(f'{rel}: blocks {len(blocks)}, kept {len(live)}, moved {len(moved)}, oldest kept date {cut}, live ≈ {size} B')
    if '--dry' in a or not moved:
        return
    arch_rel = re.sub(r'\.md$', '.archive.md', rel)
    ap = os.path.join(pl.mem(pl.snap(label)), arch_rel)
    name = os.path.basename(rel); aname = os.path.basename(arch_rel)
    oldest_moved = min(mdates); newest_moved = max(mdates)
    ptr = (f'**Archive**: {len(moved)} entries dated {oldest_moved} to {newest_moved} (all entries older than {cut}) moved verbatim, in their original '
           f'order, to `{aname}` on 2026-12-16 (memory-maintenance cycle 2026-12-16), so this file reads in one call. Search there for older dates.\n\n')
    body = ''.join(b if b.endswith('\n') else b + '\n' for b in moved)
    if os.path.exists(ap):
        arch = pl.read(ap).rstrip('\n') + '\n\n' + body
    else:
        arch = (f'# {name.replace(".md", "")} — archive\n\nOlder entries of `{name}`, moved verbatim and in their original order on 2026-12-16 '
                f'(memory-maintenance cycle 2026-12-16; window rule: the live file keeps the newest entries that fit one Read call). '
                f'Not a session-start read.\n\n' + body)
    # pointer goes after the first paragraph that follows the H1 title
    lines = pre.split('\n')
    i = next((k for k in range(1, len(lines)) if lines[k].strip() and not lines[k].startswith('#')), 1)
    while i < len(lines) and lines[i].strip():
        i += 1
    pre2 = '\n'.join(lines[:i]) + '\n\n' + ptr.rstrip('\n') + '\n' + '\n'.join(lines[i:])
    new = pre2 + ''.join(live)
    open(p, 'w', encoding='utf-8').write(new)
    open(ap, 'w', encoding='utf-8').write(arch)
    print(f'  live {len(new.encode())} B, archive {len(arch.encode())} B -> {arch_rel}')

if __name__ == '__main__':
    main()
