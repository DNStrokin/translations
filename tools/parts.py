"""The parts of Ferrite that are translated: where each one's .pot and .po files live, and its rules."""
import os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# name: (folder, template, title, limits)
PARTS = {
    'radio': ('radio', 'ferrite.pot', 'Radio', {'bytes': 255, 'placeholders': True}),
    'console': ('console', 'console.pot', 'Console', {'placeholders': True}),
    'site': ('website/site', 'site.pot', 'Website', {'markup': True}),
    'guide': ('website/guide', 'guide.pot', 'User guide', {'markup': True}),
}

def pot(part):
    folder, tmpl = PARTS[part][:2]
    return os.path.join(HERE, folder, tmpl)

def po(part, code):
    return os.path.join(HERE, PARTS[part][0], f'{code}.po')

def split(arg):
    """'console/fr' -> ('console', 'fr'); 'fr' -> ('radio', 'fr')."""
    return tuple(arg.split('/', 1)) if '/' in arg else ('radio', arg)

def codes(part):
    folder = os.path.join(HERE, PARTS[part][0])
    return sorted(f[:-3] for f in os.listdir(folder) if f.endswith('.po'))
