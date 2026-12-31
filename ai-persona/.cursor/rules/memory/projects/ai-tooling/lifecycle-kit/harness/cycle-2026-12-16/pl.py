"""Shared helpers for the 2026-12 memory-maintenance cycle scripts (snapshot layout, parsing, normalization)."""
import os
import re
import json

WD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(WD, '..', '..', '..'))  # CircuitPython/
LIVE_AP = os.path.join(REPO, 'ai-persona')


def snap(label_or_path):
    """Return the persona root (the dir holding .cursor/) of a snapshot label like 'v0' or of a path."""
    p = label_or_path
    if not os.path.isabs(p):
        p = os.path.join(WD, 'personas', p)
    if os.path.isdir(os.path.join(p, 'ai-persona')):
        p = os.path.join(p, 'ai-persona')
    return p


def rules(root):
    return os.path.join(root, '.cursor', 'rules')


def mem(root):
    return os.path.join(rules(root), 'memory')


def iter_text_files(root):
    """All text files of the edit set (.md/.mdc/.py/.sh/.txt) under .cursor/ plus .gitignore."""
    base = os.path.join(root, '.cursor')
    for d, _, fs in os.walk(base):
        for f in sorted(fs):
            if f.endswith(('.md', '.mdc', '.py', '.sh', '.txt', '.json', '.yml', '.yaml')):
                yield os.path.join(d, f)


def read(p):
    with open(p, encoding='utf-8') as fh:
        return fh.read()


def rel(root, p):
    return os.path.relpath(p, root)


SPLIT_CELL = re.compile(r'(?<!\\)\|')


def cells(line):
    """Split a markdown table row into cells; '|' inside backtick code spans or escaped as '\\|' does not split."""
    s = line.strip()
    if not s.startswith('|') or len(s) < 2:
        return None
    if not s.endswith('|') or s.endswith('\\|'):
        s = s + ' |'  # malformed row without the closing pipe: still a row (checker reports it)
    out, cur, in_code, i = [], [], False, 1
    while i < len(s) - 1:
        ch = s[i]
        if ch == '\\' and i + 1 < len(s) - 1 and s[i + 1] == '|':
            cur.append('\\|'); i += 2; continue
        if ch == '`':
            in_code = not in_code
        if ch == '|' and not in_code:
            out.append(''.join(cur)); cur = []
        else:
            cur.append(ch)
        i += 1
    out.append(''.join(cur))
    if in_code:  # unbalanced backticks: fall back to the plain split
        return SPLIT_CELL.split(s)[1:-1]
    return out


def is_sep(c):
    return c is not None and all(set(x.strip()) <= set('-: ') and x.strip() for x in c)


def norm(s):
    s = s.replace('\\|', '|').replace('**', '')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def norm_loose(s):
    """Context-free looser form for content matching: drops all asterisks and backticks, collapses whitespace."""
    s = s.replace('\\|', '|').replace('*', '').replace('`', '')
    return re.sub(r'\s+', ' ', s).strip()


TITLE_RE = re.compile(r'^\s*\*\*(.+?)\*\*')
STATUS_PREFIX = re.compile(r'^\((experimental[^)]*)\)\s*')


def directive_from_row(c):
    """Parse a 5-column directive row: Principle | Scope | Reinforcements | Last Applied | Notes."""
    d = c[0].strip()
    status = 'established'
    m = TITLE_RE.match(d)
    title = m.group(1).strip() if m else d[:120]
    sm = STATUS_PREFIX.match(title)
    if sm:
        status = sm.group(1)
        title = title[sm.end():].strip()
    else:
        # status prefix outside the bold span: "(experimental) **Title**"
        sm2 = re.match(r'^\s*\((experimental[^)]*)\)\s*\*\*(.+?)\*\*', d)
        if sm2:
            status = sm2.group(1)
            title = sm2.group(2).strip()
    title = title.rstrip('.').strip()
    return {
        'title': title,
        'status': status,
        'scope': norm(c[1]) if len(c) > 1 else '',
        'count': norm(c[2]) if len(c) > 2 else '',
        'last_applied': norm(c[3]) if len(c) > 3 else '',
    }


def joined_lines(text):
    """Yield (lineno, line) with a table row that lacks its closing pipe joined to its continuation row (blank lines between
    them skipped) when the pieces add up to a full row. v0 has such broken rows (WS L100+L102)."""
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if s.startswith('|') and not s.endswith('|'):
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith('|') and not lines[j].strip().startswith('|-'):
                a = cells(l) or []
                b = cells(lines[j]) or []
                if len(a) + len(b) >= 5 and len(a) < 5:
                    yield i + 1, s + ' ' + lines[j].strip()
                    i = j + 1
                    continue
        yield i + 1, l
        i += 1


def directive_rows(path):
    """Yield (lineno, section, cells, meta) for every directive row of a WS/CP-shaped catalog."""
    section = ''
    for i, line in joined_lines(read(path)):
        if line.startswith('#'):
            section = line.lstrip('#').strip()
            continue
        c = cells(line)
        if not c or len(c) < 5 or is_sep(c):
            continue
        h = norm(c[0]).lower()
        if h in ('principle', 'directive', 'direction', 'card') or h.startswith('principle'):
            continue
        yield i, section, c, directive_from_row(c)


SENT_SPLIT = re.compile(r'(?<=[.!?;])\s+(?=[A-Z(*`"“\[0-9_])')


def fragments(text, minlen=30):
    """Split a line/cell into sentence fragments for content-coverage items."""
    out = []
    for part in SENT_SPLIT.split(text):
        p = norm_loose(part)
        p = re.sub(r'^[-*>|\s]+', '', p).strip()
        if len(p) >= minlen:
            out.append(p)
    return out


QUOTE_RE = re.compile(r'"([^"\n]{12,}?)"|“([^”\n]{12,}?)”')


def quotes(text):
    out = []
    for m in QUOTE_RE.finditer(text):
        q = m.group(1) or m.group(2)
        out.append(re.sub(r'\s+', ' ', q.replace('\\|', '|')).strip())
    return out


def load_jsonl(p):
    with open(p, encoding='utf-8') as fh:
        return [json.loads(l) for l in fh if l.strip()]


def load_tsv(p):
    if not os.path.exists(p):
        return []
    rows = []
    for l in read(p).split('\n'):
        if l.strip() and not l.startswith('#'):
            rows.append(l.split('\t'))
    return rows
