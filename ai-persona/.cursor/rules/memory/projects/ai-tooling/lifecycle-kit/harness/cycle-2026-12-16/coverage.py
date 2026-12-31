#!/usr/bin/env python3
"""Claims-coverage checker: is every v0 inventory item present by content in a candidate snapshot?

usage: coverage.py <label-or-path> [--json out.json] [--spot N]

Rules
- text / heading: normalized fragment is a substring of the normalized concatenation of every text file under the
  candidate's .cursor/ (relocation anywhere in the tree counts).
- quote: whitespace-normalized verbatim substring of the raw concatenation (only whitespace/table-escape normalized).
- directive: a card with that title exists in candidate WS/CP (or the title is merged per ledger/merges.tsv into a card
  that exists); scope equal; count >= v0 count (merged target: >= sum of member v0 counts); Last Applied >= v0 date;
  status equal unless ledger/status_changes.tsv records the change.
- Any miss listed in ledger/waivers.tsv (item id <TAB> reason) counts as covered-by-waiver and is reported separately.
"""
import os
import re
import sys
import json
import random
import pl

LED = os.path.join(pl.WD, 'ledger')


def corpus(root):
    raw, loose = [], []
    for p in pl.iter_text_files(root):
        if '/lifecycle-kit/archive/' in p:  # cycle 2026-12-16: read-only records quote live text; a loss must not hide behind them
            continue
        t = pl.read(p)
        raw.append(re.sub(r'\s+', ' ', t.replace('\\|', '|')))
        loose.append(pl.norm_loose(t))
    return '\n'.join(raw), '\n'.join(loose)


def cards(root):
    out = {}
    for f in ('universal/WORKING_STYLE.md', 'universal/CODING_PRINCIPLES.md'):
        p = os.path.join(pl.mem(root), f)
        if not os.path.exists(p):
            continue
        for ln, sec, c, meta in pl.directive_rows(p):
            meta['file'] = f
            meta['line'] = ln
            out[pl.norm_loose(meta['title']).lower()] = meta
    return out


def intval(s):
    m = re.search(r'\d+', s or '')
    return int(m.group(0)) if m else 0


def dateval(s):
    m = re.findall(r'\d{4}-\d{2}-\d{2}', s or '')
    return max(m) if m else ''


def main():
    args = sys.argv[1:]
    label = args[0]
    root = pl.snap(label)
    inv = pl.load_jsonl(os.path.join(LED, 'inventory.jsonl'))
    raw, loose = corpus(root)
    loose_l = loose.lower()
    cs = cards(root)
    merges = {pl.norm_loose(r[0]).lower(): pl.norm_loose(r[1]).lower() for r in pl.load_tsv(os.path.join(LED, 'merges.tsv'))}
    stch = {pl.norm_loose(r[0]).lower(): r for r in pl.load_tsv(os.path.join(LED, 'status_changes.tsv'))}
    waivers = {r[0]: r[1] if len(r) > 1 else '' for r in pl.load_tsv(os.path.join(LED, 'waivers.tsv'))}
    v0dir = {pl.norm_loose(i['title']).lower(): i for i in inv if i['kind'] == 'directive'}

    misses, waived = [], []
    for it in inv:
        ok, why = True, ''
        k = it['kind']
        if k in ('text', 'heading'):
            ok = it['text'].lower() in loose_l
            why = 'text not found'
        elif k == 'quote':
            # a quote item that spans table cells (inventory regex ran per line) is checked per cell piece
            parts = [x.strip() for x in re.split(r'(?<!\\)\s\|\s', it['text']) if x.strip()] if ' | ' in it['text'] else [it['text']]
            ok = all(x in raw for x in parts)
            why = 'quote not found verbatim'
        elif k == 'directive':
            t = pl.norm_loose(it['title']).lower()
            target = t
            members = [t]
            if t not in cs and t in merges:
                target = merges[t]
                members = [m for m, tg in merges.items() if tg == target] + ([target] if target in v0dir else [])
            card = cs.get(target)
            if card is None and len(target) >= 40:
                # v0 rows without a bold title were keyed by their first 120 chars: accept a card whose title is a prefix match
                hits = [v for k2, v in cs.items() if k2.startswith(target[:100]) or target.startswith(k2)]
                card = hits[0] if len(hits) == 1 else None
            if card is None:
                ok, why = False, 'no card'
            else:
                problems = []
                if card['scope'] != it['scope'] and t not in stch:
                    problems.append(f"scope {it['scope']} -> {card['scope']}")
                need = sum(intval(v0dir[m]['count']) for m in set(members) if m in v0dir)
                if intval(card['count']) < need:
                    problems.append(f"count {card['count']} < {need}")
                if dateval(card['last_applied']) < dateval(it['last_applied']):
                    problems.append(f"last_applied {card['last_applied']} < {it['last_applied']}")
                if target == t and card['status'] != it['status'] and t not in stch:
                    problems.append(f"status {it['status']} -> {card['status']}")
                if problems:
                    ok, why = False, '; '.join(problems)
        if not ok:
            if it['id'] in waivers:
                waived.append({**it, 'waiver': waivers[it['id']]})
            else:
                misses.append({**it, 'why': why})
    n = len(inv)
    cov = 100.0 * (n - len(misses)) / n
    print(f'{label}: items {n}, misses {len(misses)}, waived {len(waived)}, coverage {cov:.2f}%')
    kinds = {}
    for m in misses:
        kinds[m['kind']] = kinds.get(m['kind'], 0) + 1
    if misses:
        print('misses by kind:', kinds)
        for m in misses[:25]:
            print(' -', m['kind'], m['file'], m['line'], (m.get('title') or m.get('text'))[:110], '|', m['why'])
    if '--json' in args:
        out = args[args.index('--json') + 1]
        with open(out, 'w', encoding='utf-8') as fh:
            json.dump({'label': label, 'items': n, 'misses': misses, 'waived': waived, 'coverage': cov}, fh, ensure_ascii=False, indent=1)
    if '--spot' in args:
        k = int(args[args.index('--spot') + 1])
        rnd = random.Random(label)
        print('spot-check sample:')
        for it in rnd.sample(inv, k):
            print(' *', it['id'], it['kind'], it['file'], it['line'], (it.get('title') or it.get('text'))[:140])
    sys.exit(0 if not misses else 1)


if __name__ == '__main__':
    main()
