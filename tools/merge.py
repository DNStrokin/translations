#!/usr/bin/env python3
"""After tools/extract.py: bring every radio/*.po in step with radio/ferrite.pot (msgmerge).

New English texts are added empty; a changed English text keeps its old translation marked fuzzy (to review);
texts the radio no longer has are kept at the end as obsolete. Needs gettext (brew install gettext / apt install gettext).
"""
import glob, os, subprocess
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pot = os.path.join(here, 'radio/ferrite.pot')
for po in sorted(glob.glob(os.path.join(here, 'radio/*.po'))):
    subprocess.run(['msgmerge', '-q', '-U', '--backup=off', '--no-wrap', po, pot], check=True)
    print('merged', os.path.basename(po))
