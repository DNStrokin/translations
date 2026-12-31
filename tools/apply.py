#!/usr/bin/env python3
"""Apply suggestions sent from the site (a JSON block in an issue) to radio/*.po.

  tools/apply.py FILE    FILE: the issue body (or bare JSON): {"lang": CODE, "changes": [{"ctx", "en", "tr", "ok"}]}

`tr` is the new translation; `ok` true means a native speaker checked it (the fuzzy mark goes). Prints a summary;
exits 1 if nothing applied.
"""
import json, os, re, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def esc(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\t', '\\t').replace('\r', '\\r').replace('\n', '\\n') + '"'

def main():
    body = open(sys.argv[1], encoding='utf-8').read()
    m = re.search(r'```json\s*(\{.*?\})\s*```', body, re.S)
    data = json.loads(m.group(1) if m else body)
    code = data['lang']
    if not re.fullmatch(r'[a-z]{2}(_[A-Za-z]{2,4})?', code) or not os.path.exists(os.path.join(here, f'radio/{code}.po')):
        sys.exit(f'unknown language {code!r}')
    path = os.path.join(here, f'radio/{code}.po')
    blocks = open(path, encoding='utf-8').read().split('\n\n')
    index = {}
    for i, b in enumerate(blocks):
        mid = re.search(r'^msgid (".*")$', b, re.M)
        if not mid:
            continue
        ctx = re.search(r'^msgctxt (".*")$', b, re.M)
        index[(json.loads(ctx.group(1)) if ctx else None, json.loads(mid.group(1)))] = i
    done, missing = 0, []
    for c in data['changes']:
        i = index.get((c.get('ctx'), c['en']))
        if i is None or not isinstance(c.get('tr'), str) or not c['tr'].strip():
            missing.append(c.get('en', '')[:60]); continue
        lines = [l for l in blocks[i].splitlines() if not l.startswith('#, ') and not l.startswith('msgstr ')]
        if not c.get('ok'):
            k = next(j for j, l in enumerate(lines) if not l.startswith('#'))
            lines.insert(k, '#, fuzzy')
        lines.append('msgstr ' + esc(c['tr']))
        blocks[i] = '\n'.join(lines); done += 1
    open(path, 'w', encoding='utf-8').write('\n\n'.join(blocks))
    print(f'{code}: {done} applied' + (f', {len(missing)} not found: {missing}' if missing else ''))
    sys.exit(0 if done else 1)

if __name__ == '__main__':
    main()
