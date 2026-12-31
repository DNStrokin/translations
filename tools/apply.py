#!/usr/bin/env python3
"""Apply suggestions sent from the site (a JSON block in an issue) to a .po file.

  tools/apply.py FILE    FILE: the issue body (or bare JSON):
                         {"part": "radio|console|site|guide", "lang": CODE, "changes": [{"ctx", "en", "tr", "ok"}]}

`tr` is the new translation; `ok` true means a native speaker checked it (the fuzzy mark goes). "part" defaults to
radio. Prints a summary; exits 1 if nothing applied.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import PARTS, po
from draft import field, esc

def main():
    body = open(sys.argv[1], encoding='utf-8').read()
    m = re.search(r'```json\s*(\{.*?\})\s*```', body, re.S)
    data = json.loads(m.group(1) if m else body)
    part, code = data.get('part', 'radio'), data['lang']
    if part not in PARTS or not re.fullmatch(r'[a-z]{2}(_[A-Za-z]{2,4})?', code) or not os.path.exists(po(part, code)):
        sys.exit(f'unknown part or language {part!r}/{code!r}')
    path = po(part, code)
    blocks = open(path, encoding='utf-8').read().split('\n\n')
    index = {}
    for i, b in enumerate(blocks):
        if re.search(r'^msgid "', b, re.M) and field(b, 'msgid'):
            index[(field(b, 'msgctxt'), field(b, 'msgid'))] = i
    done, missing = 0, []
    for c in data['changes']:
        i = index.get((c.get('ctx'), c.get('en')))
        if i is None or not isinstance(c.get('tr'), str) or not c['tr'].strip():
            missing.append(str(c.get('en', ''))[:60]); continue
        lines, cut = [], False
        for l in blocks[i].splitlines():
            if l.startswith('msgstr '):
                cut = True; continue
            if cut and l.startswith('"'):
                continue
            cut = False
            if not l.startswith('#, '):
                lines.append(l)
        if not c.get('ok'):
            k = next(j for j, l in enumerate(lines) if not l.startswith('#'))
            lines.insert(k, '#, fuzzy')
        lines.append('msgstr ' + esc(c['tr']))
        blocks[i] = '\n'.join(lines); done += 1
    open(path, 'w', encoding='utf-8').write('\n\n'.join(blocks))
    print(f'{part}/{code}: {done} applied' + (f', {len(missing)} not found: {missing}' if missing else ''))
    sys.exit(0 if done else 1)

if __name__ == '__main__':
    main()
