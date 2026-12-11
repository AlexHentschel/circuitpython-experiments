#!/usr/bin/env python3
"""Generate `memory/universal/DIRECTIVES_INDEX.md`: one line per directive card of the two catalogs.

Session start reads this index instead of the whole `WORKING_STYLE.md` and `CODING_PRINCIPLES.md` (`04-multi-project.mdc § M5`), then
opens only the cards whose cue matches the task, by line number. The index is derived content: every word comes from a card, so it can be
regenerated, reshaped or dropped without losing anything. Line numbers move with every catalog edit, so regenerate after the last card
edit of a session; `--check` reports a stale index (the SessionStart hook runs it).

usage: gen_directive_index.py [RULES_DIR] [--check]
  RULES_DIR   the persona's `.cursor/rules` folder; default: found from this file's location.
  --check     write nothing; exit 1 if the index differs from what would be generated (missing counts as different).
Line format: `- <title> — <Evaluate cue> — <scope> · <count> · <status> · L<line>` under a `## <FILE>` heading. Title and cue are cut at a word boundary
(marked `…`); the card at `<FILE>:<line>` holds the full Goal / Evaluate / Act text. Standard library only.
"""
import os
import re
import sys

CATALOGS = ('WORKING_STYLE.md', 'CODING_PRINCIPLES.md')
INDEX = 'DIRECTIVES_INDEX.md'
TITLE_MAX = 66   # characters of the card title kept in the index line (index budget: `00-memory-system.mdc § Maintenance` item 7)
CUE_MAX = 38     # characters of the Evaluate cue kept in the index line
HEADER_CELLS = ('directive', 'principle', 'direction', 'card')
STATUS_SHORT = {'established': 'est', 'experimental': 'exp'}


def default_rules():
    here = os.path.dirname(os.path.abspath(__file__))
    # harness → lifecycle-kit → ai-tooling → projects → memory → rules
    return os.path.normpath(os.path.join(here, *(['..'] * 5)))


def cells(line):
    """Cells of a markdown table row; a `|` inside a backtick span or escaped as `\\|` does not split."""
    s = line.strip()
    if not (s.startswith('|') and s.endswith('|')) or len(s) < 2:
        return None
    out, cur, code, i = [], [], False, 1
    while i < len(s) - 1:
        ch = s[i]
        if ch == '\\' and s[i + 1] == '|':
            cur.append('|')
            i += 2
            continue
        if ch == '`':
            code = not code
        if ch == '|' and not code:
            out.append(''.join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    out.append(''.join(cur).strip())
    return out


def plain(text):
    """Card markdown to one line of plain text: no bold or italic markers, no backticks, collapsed whitespace."""
    text = text.replace('*', '').replace('`', '')
    return re.sub(r'\s+', ' ', text).strip()


def cut(text, n):
    """Shorten to at most n characters: at a clause break (`;`, ` — `) when one falls in the second half, else at a word boundary."""
    if len(text) <= n:
        return text
    head = text[:n - 1]
    brk = max(head.rfind('; '), head.rfind(' — '))
    if brk >= n // 2:
        return head[:brk].rstrip() + '…'
    return head.rsplit(' ', 1)[0].rstrip(' ,;:—-') + '…'


def parse_card(first_cell):
    """(title, status, cue) of a card's first cell: `**(status) Title.** **Goal**: … **Evaluate**: … **Act**: …`."""
    m = re.match(r'\s*\*\*(.+?)\*\*', first_cell)
    title = m.group(1) if m else first_cell
    rest = first_cell[m.end():] if m else ''
    status = 'established'
    sm = re.match(r'\((experimental[^)]*)\)\s*', title)
    if sm:
        status, title = sm.group(1), title[sm.end():]
    title = plain(title).rstrip('.')
    ev = re.search(r'\*\*Evaluate\*\*:?\s*(.*?)(?=\*\*Act\*\*|$)', rest, re.S)
    if ev:
        cue = plain(ev.group(1))
    else:  # a card without an Evaluate field: its Goal, else the text after the title
        goal = re.search(r'\*\*Goal\*\*:?\s*(.*?)(?=\*\*[A-Z][a-z]+\*\*:|$)', rest, re.S)
        cue = 'goal: ' + plain(goal.group(1)) if goal else plain(rest)
    return title, status, cue.strip('" “”')


def status_label(status):
    for word, short in STATUS_SHORT.items():
        if status.startswith(word):
            return short + status[len(word):]
    return status


def catalog_lines(rules, name):
    """Index lines of one catalog, grouped by `##` section; plus the line range of its header part (before the first card table)."""
    path = os.path.join(rules, 'memory', 'universal', name)
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    out, section, first_table = [], None, None
    for no, line in enumerate(lines, 1):
        if line.startswith('## '):
            section = line[3:].strip()
            continue
        c = cells(line)
        if not c or len(c) < 5 or set(c[0]) <= set('-: '):
            continue
        if c[0].strip('* ').lower() in HEADER_CELLS:
            first_table = first_table or no - 1
            continue
        title, status, cue = parse_card(c[0])
        scope = plain(c[1])
        count = plain(c[2])
        row = f'- {cut(title, TITLE_MAX)} — {cut(cue, CUE_MAX)} — {scope} · {count} · {status_label(status)} · L{no}'
        if not out or out[-1][0] != section:
            out.append((section, []))
        out[-1][1].append(row)
    return out, first_table or len(lines)


def generate(rules):
    text = [
        '# Directive index (generated — do not edit by hand)',
        '',
        'One line per directive card of `WORKING_STYLE.md` (collaboration) and `CODING_PRINCIPLES.md` (shape of code). Read this whole at',
        'session start (`04-multi-project.mdc § M5`); for every card whose title or cue matches the task, open the card at its line `L<n>`',
        'of the file named in the `##` heading and follow its Act text: this line is a pointer, not the directive. If that line does not',
        'hold the title, the index is stale: search the catalog for the title. Line: `title — Evaluate cue — scope · reinforcements ·',
        'status · L<line>`; status `est` = established, `exp` = experimental; `…` = cut. Regenerate after editing a catalog:',
        '`python3 memory/projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py` (`--check` reports a stale index).',
    ]
    for name in CATALOGS:
        groups, head_end = catalog_lines(rules, name)
        note = (f'Lines 1–{head_end} (header, scope legend, destructive-operations hard gate, Human Profile): read whole at session start.'
                if name == 'WORKING_STYLE.md' else f'Lines 1–{head_end}: header (file scope, card schema).')
        text += ['', f'## {name}', '', note]
        for section, rows in groups:
            text += ['', f'### {section}', ''] + rows
    return '\n'.join(text) + '\n'


def main(argv):
    check = '--check' in argv
    pos = [a for a in argv if not a.startswith('--')]
    rules = pos[0] if pos else default_rules()
    target = os.path.join(rules, 'memory', 'universal', INDEX)
    text = generate(rules)
    if check:
        current = open(target, encoding='utf-8').read() if os.path.exists(target) else ''
        if current != text:
            print(f'{INDEX} is stale: run python3 memory/projects/ai-tooling/lifecycle-kit/harness/gen_directive_index.py')
            return 1
        print(f'{INDEX} is up to date')
        return 0
    with open(target, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f'wrote {target}: {text.count(chr(10) + "- ")} cards, {len(text.encode("utf-8")):,} B')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
