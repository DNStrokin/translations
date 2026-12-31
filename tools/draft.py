#!/usr/bin/env python3
"""Help for AI drafts (never for reviewed text).

  CODE is a language (the radio's texts) or PART/CODE: console/fr, site/fr, guide/fr.
  tools/draft.py dump CODE [FROM TO]   numbered untranslated entries as JSON lines: {"n", "ctx", "en", "note"}
  tools/draft.py fill CODE FILE.json   FILE: {"N": "translation", ...}; writes each as msgstr, marked fuzzy

Entries a person already reviewed (non-empty and not fuzzy) are never overwritten.
"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import po, split

def blocks(code):
    text = open(po(*split(code)), encoding='utf-8').read()
    return text.split('\n\n')

def field(b, name):
    m = re.search(rf'^{name} (".*")$((?:\n".*")*)', b, re.M)
    if not m:
        return None
    return ''.join(json.loads(x) for x in [m.group(1)] + re.findall(r'^(".*")$', m.group(2), re.M))

def esc(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\t', '\\t').replace('\r', '\\r').replace('\n', '\\n') + '"'

def entries(bs):
    return [(i, b) for i, b in enumerate(bs) if re.search(r'^msgid "', b, re.M) and field(b, 'msgid')]

def main():
    cmd, code = sys.argv[1], sys.argv[2]
    bs = blocks(code)
    es = entries(bs)
    if cmd == 'dump':
        lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, len(es))
        for n, (i, b) in enumerate(es):
            if lo <= n < hi and field(b, 'msgstr') == '':
                note = ' '.join(l[3:] for l in b.splitlines() if l.startswith('#. '))
                print(json.dumps({'n': n, 'ctx': field(b, 'msgctxt'), 'en': field(b, 'msgid'), 'note': note}, ensure_ascii=False))
        return
    tr = json.load(open(sys.argv[3], encoding='utf-8'))
    done = 0
    for n, (i, b) in enumerate(es):
        if str(n) not in tr:
            continue
        if field(b, 'msgstr') and '#, fuzzy' not in b:
            continue  # reviewed by a person: keep
        lines, cut = [], False
        for l in b.splitlines():
            if l.startswith('msgstr '):
                cut = True; continue
            if cut and l.startswith('"'):
                continue
            cut = False
            if not l.startswith('#, '):
                lines.append(l)
        k = next(j for j, l in enumerate(lines) if not l.startswith('#'))
        lines.insert(k, '#, fuzzy')
        lines.append('msgstr ' + esc(tr[str(n)]))
        bs[i] = '\n'.join(lines); done += 1
    open(po(*split(code)), 'w', encoding='utf-8').write('\n\n'.join(bs))
    print(f'{code}: {done} drafts written')

if __name__ == '__main__':
    main()
