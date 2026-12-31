#!/usr/bin/env python3
"""After the extractors: bring every .po in step with its part's .pot (msgmerge), and start a .po for every
language in languages.tsv that a part doesn't have yet.

New English texts are added empty; a changed English text keeps its old translation marked fuzzy (to review);
texts no longer used are kept at the end as obsolete. Needs gettext (brew install gettext / apt install gettext).
"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import HERE, PARTS, pot, po

codes = [l.split('\t')[0] for l in open(os.path.join(HERE, 'languages.tsv'), encoding='utf-8').read().splitlines()[1:] if l.strip()]
for part in PARTS:
    if not os.path.exists(pot(part)):
        continue
    made = merged = 0
    for code in codes:
        p = po(part, code)
        if not os.path.exists(p):
            t = open(pot(part), encoding='utf-8').read()
            t = t.replace('"Content-Type: text/plain; charset=UTF-8\\n"',
                          f'"Content-Type: text/plain; charset=UTF-8\\n"\n"Language: {code}\\n"', 1)
            open(p, 'w', encoding='utf-8').write(t); made += 1
        subprocess.run(['msgmerge', '-q', '-U', '--backup=off', '--no-wrap', p, pot(part)], check=True, stderr=subprocess.DEVNULL)
        merged += 1
    print(f'{part}: {merged} merged, {made} started')
