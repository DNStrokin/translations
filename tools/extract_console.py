#!/usr/bin/env python3
"""Write console/console.pot from a Ferrite Console checkout (before its code is wrapped in t()).

Finds the text people see: template text in .svelte files, the title/placeholder/aria-label/alt/label/hint
attributes, and prose-like strings in <script> blocks and .ts files (status lines, errors, toasts). An expression
inside a text ({count}, ${n}) becomes a {} placeholder, which is how Console's t("Saved {} channels", n) will take it.
The English is the key, so translations made now carry over once the code is wrapped. Some noise is expected.

Usage: tools/extract_console.py ../console
"""
import os, re, sys

ATTRS = r'(?:title|placeholder|aria-label|alt|label|hint|tip|help|summary|confirmLabel|empty|note)'
SKIP_CALL = re.compile(r'(?:console\.(?:log|warn|error|debug|info)|debuglog|dlog|log)\s*\(\s*$')

def prose(s):
    s2 = s.strip()
    if len(s2) < 2 or not re.search(r'[A-Za-z]{2}', s2):
        return False
    if re.search(r'https?://|=>|&&|\|\||::|var\(|rgba?\(|[<>]', s2):
        return False
    if re.fullmatch(r'[\w.\-/]+\.(svelte|ts|json|js|css|png|svg)', s2):
        return False
    return True

def looks_ui(s):
    """A script string that reads like a sentence or a label (not a key, path, class list or format)."""
    s2 = s.strip()
    if not prose(s2) or len(s2) > 400:
        return False
    if re.fullmatch(r'[a-z0-9_\-:./ ]+', s2):      # keys, classes, ids, paths
        return False
    if not s2[:1].isupper() and not re.search(r'[.:!?…]$', s2):
        return False
    if s2.isupper() and ' ' not in s2:
        return False
    if re.fullmatch(r'[A-Z][a-zA-Z0-9]*', s2) and not re.fullmatch(r'[A-Z][a-z]+', s2):  # CamelCase identifiers
        return False
    return True

def norm(s):
    s = re.sub(r'\$\{[^}]*\}', '{}', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def from_svelte(text):
    out = []
    lines = lambda i: text.count('\n', 0, i) + 1
    for m in re.finditer(r'<script[^>]*>(.*?)</script>', text, re.S):
        out += [(s, lines(m.start(1) + i)) for s, i in from_script(m.group(1))]
    body = re.sub(r'<(script|style)[^>]*>.*?</\1>', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    for m in re.finditer(rf'\s{ATTRS}=(["\'])(.*?)\1', body, re.S):
        v = re.sub(r'\{[^}]*\}', '{}', m.group(2))
        if prose(v) and v.strip() != '{}':
            out.append((norm(v), lines(m.start())))
    for m in re.finditer(r'>([^<>]+)<', body):
        raw = m.group(1)
        if not re.search(r'[A-Za-z]{2}', re.sub(r'\{[^}]*\}', '', raw)):
            continue
        for part in re.split(r'\{[#:/@][^}]*\}', raw):
            t = re.sub(r'\{[^}]*\}', '{}', part)
            t = norm(t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&middot;', '·').replace('&rarr;', '→').replace('&larr;', '←'))
            if t and re.search(r'[A-Za-z]{2}', t.replace('{}', '')) and prose(t):
                out.append((t, lines(m.start())))
    return out

STR = re.compile(r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'|`((?:[^`\\]|\\.)*)`', re.S)

def strip_comments(src):
    """Blank out /* */ and // comments (keeping line numbers), leaving strings alone."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c in '"\'`':
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == '\\': j += 1
                if c != '`' and src[j] == '\n': break
                j += 1
            out.append(src[i:j + 1]); i = j + 1
        elif src.startswith('/*', i):
            j = src.find('*/', i + 2); j = n if j < 0 else j + 2
            out.append(re.sub(r'[^\n]', ' ', src[i:j])); i = j
        elif src.startswith('//', i):
            j = src.find('\n', i); j = n if j < 0 else j
            out.append(' ' * (j - i)); i = j
        else:
            out.append(c); i += 1
    return ''.join(out)

def from_script(src):
    src = strip_comments(src)
    out = []
    for m in STR.finditer(src):
        s = next(g for g in m.groups() if g is not None)
        before = src[max(0, m.start() - 60):m.start()]
        if re.search(r'\b(import|from|require)\s*\(?\s*$', before) or SKIP_CALL.search(before):
            continue
        if re.search(r'(querySelector(All)?|getElementById|addEventListener|classList\.\w+|setAttribute|getItem|setItem|removeItem|invoke|fetch|new URL|startsWith|endsWith|includes|split|join|replace|===?|!==?|\bcase)\s*\(?\s*$', before):
            continue
        s = s.replace('\\n', ' ').replace("\\'", "'").replace('\\"', '"')
        if looks_ui(re.sub(r'\$\{[^}]*\}', 'X', s)):
            out.append((norm(s), m.start()))
    return out

def main():
    console = sys.argv[1] if len(sys.argv) > 1 else '../console'
    src = os.path.join(console, 'src')
    seen, order = {}, []
    for d, ds, fs in os.walk(src):
        ds[:] = sorted(x for x in ds if x not in ('harness', 'core-wasm', 'assets', 'fonts'))
        for f in sorted(fs):
            p = os.path.join(d, f)
            rel = os.path.relpath(p, console)
            if f.endswith('.svelte'):
                found = from_svelte(open(p, encoding='utf-8').read())
            elif f.endswith('.ts') and not f.endswith('.d.ts') and 'test' not in f:
                text = open(p, encoding='utf-8').read()
                found = [(s, text.count('\n', 0, i) + 1) for s, i in from_script(text)]
            else:
                continue
            for s, ln in found:
                bare = s.replace('{}', '')
                if '`' in s or re.search(r'\w\(\)', s) or '{' in bare or '}' in bare or re.search(r'\?\s*$|^\W*[:?]|\)\s*\}|\$\{', s):
                    continue
                if s not in seen:
                    seen[s] = []; order.append(s)
                if len(seen[s]) < 3:
                    seen[s].append(f'{rel}:{ln}')
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    esc = lambda s: '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\t', '\\t') + '"'
    with open(os.path.join(here, 'console/console.pot'), 'w', encoding='utf-8') as o:
        o.write('# Ferrite Console texts. Generated by tools/extract_console.py: do not edit by hand.\n')
        o.write('msgid ""\nmsgstr ""\n"Project-Id-Version: Ferrite Console\\n"\n"MIME-Version: 1.0\\n"\n'
                '"Content-Transfer-Encoding: 8bit\\n"\n"Content-Type: text/plain; charset=UTF-8\\n"\n\n')
        for s in order:
            o.write(f'#: {" ".join(seen[s])}\nmsgid {esc(s)}\nmsgstr ""\n\n')
    print(f'console/console.pot: {len(order)} texts, {sum(len(s.split()) for s in order)} words')

if __name__ == '__main__':
    main()
