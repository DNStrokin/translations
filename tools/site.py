#!/usr/bin/env python3
"""Build a browsable site from every part's .po files into site/ (published by GitHub Pages).

  tools/site.py            -> site/index.html, site/<code>.html (the radio) and site/<part>-<code>.html
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import parse
from parts import PARTS, po, pot

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = 'https://github.com/FerriteFW/translations'
OUT = os.path.join(HERE, 'site')

CSS = """
:root{--bg:#fff;--fg:#1d1f24;--mut:#667085;--line:#e4e7ec;--card:#f7f8fa;--acc:#2563eb;--ok:#15803d;--draft:#b45309;--miss:#9ca3af;--warn:#b91c1c}
@media (prefers-color-scheme:dark){:root{--bg:#111318;--fg:#e6e8ec;--mut:#98a2b3;--line:#2a2f3a;--card:#181b22;--acc:#60a5fa;--ok:#4ade80;--draft:#fbbf24;--miss:#6b7280;--warn:#f87171}}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--fg)}
a{color:var(--acc);text-decoration:none}a:hover{text-decoration:underline}
header{padding:28px 24px 8px;max-width:1100px;margin:auto}header h1{margin:0 0 4px;font-size:26px}header p{margin:4px 0;color:var(--mut)}
main{max-width:1100px;margin:auto;padding:8px 24px 48px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px;margin-top:16px}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;color:var(--fg)}
.card:hover{border-color:var(--acc);text-decoration:none}.card h2{margin:0;font-size:17px;color:var(--fg)}.card .code{color:var(--mut);font-size:13px}
.bar{display:flex;height:8px;border-radius:4px;overflow:hidden;background:var(--line);margin:10px 0 6px;gap:2px}
.bar i{display:block}.bar .r{background:var(--ok)}.bar .d{background:var(--draft)}
.meta{font-size:13px;color:var(--mut)}.want{color:var(--draft);font-weight:600}
.help{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin-top:18px}
.help ol{margin:6px 0 0 18px;padding:0}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0 4px}.tabs a{border:1px solid var(--line);border-radius:8px;padding:5px 12px;color:var(--fg);background:var(--card)}
.tabs a.on{border-color:var(--acc);color:var(--acc);font-weight:600}.tabs small{color:var(--mut);margin-left:6px}
.parts{margin-top:8px;font-size:12px;color:var(--mut);line-height:1.6}
.tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;position:sticky;top:0;background:var(--bg);padding:10px 0;border-bottom:1px solid var(--line);z-index:2}
.tools button{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:16px;padding:4px 12px;cursor:pointer}
.tools button.on{border-color:var(--acc);color:var(--acc)}
.tools input{font:inherit;flex:1;min-width:180px;padding:6px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--fg)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:12px 0;border-bottom:1px solid var(--line)}
.row .en,.row .tr{white-space:pre-wrap;word-break:break-word}.row .tr.missing{color:var(--miss);font-style:italic}
.row .info{grid-column:1/-1;display:flex;flex-wrap:wrap;gap:10px;font-size:12px;color:var(--mut)}
.tag{border-radius:10px;padding:0 8px;font-size:12px;font-weight:600}.tag.r{color:var(--ok);border:1px solid var(--ok)}
.tag.d{color:var(--draft);border:1px solid var(--draft)}.tag.m{color:var(--miss);border:1px solid var(--miss)}.tag.l{color:var(--warn);border:1px solid var(--warn)}
.count{color:var(--mut);font-size:13px}
.tr{cursor:text;border-radius:6px;padding:2px 6px;margin:-2px -6px}.tr:hover{background:var(--card)}
.tr textarea{width:100%;min-height:3.2em;font:inherit;padding:6px 8px;border:1px solid var(--acc);border-radius:6px;background:var(--bg);color:var(--fg)}
.row.changed{background:linear-gradient(90deg,transparent,rgba(37,99,235,.08))}.row.changed .tr::after{content:" ✎ changed";color:var(--acc);font-size:12px}
.act{display:flex;gap:6px;margin-top:6px}.act button,.bar2 button{font:inherit;font-size:13px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;padding:2px 10px;cursor:pointer}
.act .ok{border-color:var(--ok);color:var(--ok)}.bar2 .send{background:var(--acc);border-color:var(--acc);color:#fff;font-weight:600}
.bar2{position:fixed;left:0;right:0;bottom:0;background:var(--card);border-top:1px solid var(--line);padding:10px 24px;display:none;gap:10px;align-items:center;justify-content:center;z-index:3}
.bar2.on{display:flex}main{padding-bottom:80px}
@media (max-width:700px){.row{grid-template-columns:1fr}}
"""

JS = r"""
<div class="bar2" id="bar"><span id="cnt"></span><button id="clr">Clear</button><button class="send" id="send">Send to GitHub</button></div>
<script>
const LANG='__LANG__',PART='__PART__',NAME='__NAME__',REPO='__REPO__',KEY='ferrite-tr-'+(PART=='radio'?'':PART+'-')+LANG;
let f='all',pend=JSON.parse(localStorage.getItem(KEY)||'{}');
const rows=[...document.querySelectorAll('.row')],q=document.getElementById('q'),n=document.getElementById('n'),bar=document.getElementById('bar');
function save(){localStorage.setItem(KEY,JSON.stringify(pend));const c=Object.keys(pend).length;bar.classList.toggle('on',c>0);
 document.getElementById('cnt').textContent=c+(c==1?' change':' changes')+' ready to send';}
function show(r){const p=pend[r.dataset.k],t=r.querySelector('.tr');if(t.querySelector('textarea'))return;
 const v=p?p.tr:r.dataset.t;t.textContent=v||'(English shows)';t.classList.toggle('missing',!v);r.classList.toggle('changed',!!p);
 let a=r.querySelector('.act');if(a)a.remove();a=document.createElement('div');a.className='act';
 if(r.dataset.s=='d'&&!p){const b=document.createElement('button');b.className='ok';b.textContent='✓ Correct';b.title='This draft reads right';
  b.onclick=e=>{e.stopPropagation();pend[r.dataset.k]={tr:r.dataset.t,ok:true};save();show(r)};a.appendChild(b)}
 if(p){const b=document.createElement('button');b.textContent='Undo';b.onclick=e=>{e.stopPropagation();delete pend[r.dataset.k];save();show(r)};a.appendChild(b)}
 if(a.children.length)r.querySelector('.tr').after(a);}
function edit(r){const t=r.querySelector('.tr');if(t.querySelector('textarea'))return;const p=pend[r.dataset.k];
 const ta=document.createElement('textarea');ta.value=p?p.tr:r.dataset.t;t.textContent='';t.classList.remove('missing');t.appendChild(ta);ta.focus();
 const done=keep=>{const v=ta.value;t.textContent='';if(keep&&v.trim()&&(v!==r.dataset.t||r.dataset.s!='r'))pend[r.dataset.k]={tr:v,ok:true};save();show(r)};
 ta.onkeydown=e=>{if(e.key=='Escape'){e.preventDefault();done(false)}if(e.key=='Enter'&&!e.shiftKey){e.preventDefault();done(true)}};
 ta.onblur=()=>done(true);}
rows.forEach(r=>{r.querySelector('.tr').onclick=()=>edit(r);show(r)});
function go(){const s=q.value.toLowerCase();let k=0;for(const r of rows){const ok=(f=='all'||(f=='l'?r.dataset.l=='1':r.dataset.s==f))
 &&(!s||r.textContent.toLowerCase().includes(s));r.style.display=ok?'':'none';k+=ok}n.textContent=k+' texts'}
document.querySelectorAll('.tools button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tools button').forEach(x=>x.classList.remove('on'));
 b.classList.add('on');f=b.dataset.f;go()});q.oninput=go;go();save();
document.getElementById('clr').onclick=()=>{if(confirm('Drop your '+Object.keys(pend).length+' unsent changes?')){pend={};save();rows.forEach(show)}};
document.getElementById('send').onclick=async()=>{
 const changes=Object.entries(pend).map(([k,v])=>{const [ctx,en]=JSON.parse(k);return {ctx,en,tr:v.tr,ok:v.ok}});
 const json=JSON.stringify({part:PART,lang:LANG,changes},null,1);
 const body='Suggestions for '+NAME+' from the translations site.\n\n- [ ] I agree to the contributor agreement (https://github.com/FerriteFW/ferrite/blob/main/CLA.md) for these and later translations.\n\nTick the box above, then press **Submit**. Your changes are prepared for review automatically.\n\n```json\n'+json+'\n```\n';
 const title='Translation suggestions: '+NAME+' ('+changes.length+')';
 let url=REPO+'/issues/new?labels=suggestion&title='+encodeURIComponent(title)+'&body='+encodeURIComponent(body);
 if(url.length>7500){try{await navigator.clipboard.writeText(body)}catch(e){}
  alert('That is a lot of changes, thank you! They have been copied: paste them into the issue that opens (Ctrl+V / Cmd+V).');
  url=REPO+'/issues/new?labels=suggestion&title='+encodeURIComponent(title)+'&body='+encodeURIComponent('(paste here)');}
 window.open(url,'_blank');
 setTimeout(()=>{if(confirm('Sent? Clear your changes from this browser?')){pend={};save();rows.forEach(show)}},1500);};
</script>
"""

def page(title, body, extra=''):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body>{body}{extra}</body></html>')

def langs():
    out = []
    for line in open(os.path.join(HERE, 'languages.tsv'), encoding='utf-8').read().splitlines()[1:]:
        c, name, script, fonts, maint = (line.split('\t') + [''] * 5)[:5]
        out.append((c, name, script, fonts, maint.strip()))
    return out

def entries(part, code):
    path = po(part, code)
    text = open(path, encoding='utf-8').read()
    # line numbers of each msgid, for edit links; source refs from the #: comments
    refs, lines = [], []
    for block in re.finditer(r'(?:^#.*\n)*^(?:msgctxt .*\n)?msgid ', text, re.M):
        b = block.group(0)
        m = re.search(r'^#: (\S+)', b, re.M)
        n = re.search(r'^#\. (.*)$', b, re.M)
        refs.append((m.group(1) if m else '', n.group(1) if n else ''))
        lines.append(text.count('\n', 0, block.end()) + 1)
    es = parse(path)
    # parse() drops the header; refs/lines include it (msgid "" first)
    refs, lines = refs[1:], lines[1:]
    return list(zip(es, refs, lines))

def lang_page(part, code, name, script, maint, stats, parts, HELP, TITLE, fname):
    es = entries(part, code)
    rev, dr, total = stats[part]
    rows = []
    for e, (ref, note), ln in es:
        en, tr = e['msgid'], e.get('msgstr', '')
        state = 'm' if not tr else ('d' if e.get('fuzzy') else 'r')
        long_ = bool(tr) and len(tr) > max(12, 1.4 * len(en))
        ctx = e.get('msgctxt')
        label = {'r': 'reviewed', 'd': 'AI draft: needs review', 'm': 'not translated'}[state]
        info = [f'<span class="tag {state}">{label}</span>']
        if long_: info.append('<span class="tag l">may be too long</span>')
        if ctx == 'rm08': info.append('<span>RM-08 wording</span>')
        if ctx == 'xl': info.append('<span>Ferrite XL (big text): keep it short</span>')
        if note and ctx is None: info.append(f'<span>{html.escape(note)}</span>')
        if ref: info.append(f'<span>from <code>{html.escape(ref)}</code></span>')
        key = html.escape(json.dumps([ctx, en], ensure_ascii=False), quote=True)
        rows.append(f'<div class="row" data-s="{state}" data-l="{int(long_)}" data-k="{key}" data-t="{html.escape(tr, quote=True)}">'
                    f'<div class="en">{html.escape(en)}</div>'
                    f'<div class="tr{" missing" if not tr else ""}" title="Click to edit">{html.escape(tr) if tr else "(English shows)"}</div>'
                    f'<div class="info">{"".join(info)}</div></div>')
    pr, pd = 100 * rev / max(total, 1), 100 * dr / max(total, 1)
    names = [m.strip() for m in maint.split(',') if m.strip()]
    who = ('Reviewer' + ('s' if len(names) > 1 else '') + ': ' + ', '.join(f'<a href="https://github.com/{m}">@{m}</a>' for m in names)) if names else '<span class="want">Native speaker wanted</span>'
    later = ' · ships once its fonts are in' if part == 'radio' and script != 'Latin' else ''
    tabs = ''.join(f'<a href="{fname(p, code)}"{" class=on" if p == part else ""}>{TITLE[p]}'
                   f'<small>{100 * (stats[p][0] + stats[p][1]) // max(stats[p][2], 1)}%</small></a>' for p in parts)
    body = (f'<header><p><a href="index.html">← All languages</a></p><h1>{html.escape(name)} <span class="count">{code}</span></h1>'
            f'<nav class="tabs">{tabs}</nav>'
            f'<p>{TITLE[part]}: {rev} reviewed · {dr} AI drafts to review · {total - rev - dr} not translated · {who}{later}</p>'
            f'<div class="bar"><i class="r" style="width:{pr:.1f}%"></i><i class="d" style="width:{pd:.1f}%"></i></div></header>'
            f'<main><div class="help"><b>Click any translation to fix it</b>, or press <b>✓ Correct</b> on a draft that reads right. '
            f'Your changes are kept in this browser; when you are done, press <b>Send</b> at the bottom: it opens one GitHub issue '
            f'with everything filled in (a free GitHub account is all you need), and your changes are prepared for review from there. '
            f'{HELP[part]}</div>'
            f'<div class="tools"><button data-f="all" class="on">All</button><button data-f="d">Needs review</button>'
            f'<button data-f="r">Reviewed</button><button data-f="m">Not translated</button><button data-f="l">Too long?</button>'
            f'<input id="q" type="search" placeholder="Search English or {html.escape(name)}"><span class="count" id="n"></span></div>'
            f'{"".join(rows)}</main>')
    label = name if part == 'radio' else f'{name}, {TITLE[part]}'
    js = JS.replace('__LANG__', code).replace('__PART__', part).replace('__NAME__', html.escape(label)).replace('__REPO__', REPO)
    return page(f'Ferrite in {label}', body, js)

def build():
    os.makedirs(OUT, exist_ok=True)
    cards = []
    HELP = {
        'radio': 'Keep <code>{}</code>, key names (MENU, OK, PTT...) and menu paths like <code>MENU 0 7 2</code>. Short is good: the screen is 240 pixels wide.',
        'console': 'Keep <code>{}</code> (a number or name goes there), key names and menu paths. Buttons and labels sit in tight spaces: keep them short.',
        'site': 'Keep the HTML tags (<code>&lt;a href=...&gt;</code>, <code>&lt;b&gt;</code>...) and <code>{{ ... }}</code> as they are; translate the words around them.',
        'guide': 'Keep the HTML tags, and key tokens like <code>⟦MENU 0 7 2⟧</code> exactly as written: they become key caps. Use the same words as the radio\'s texts.',
    }
    TITLE = {'radio': 'Radio', 'console': 'Console', 'site': 'Website', 'guide': 'User guide'}
    fname = lambda part, code: f'{code}.html' if part == 'radio' else f'{part}-{code}.html'
    parts = [p for p in PARTS if os.path.exists(pot(p))]
    for code, name, script, fonts, maint in langs():
        stats = {}
        for part in parts:
            es = entries(part, code)
            n = len(es); r = sum(1 for e, _, _ in es if e.get('msgstr') and not e.get('fuzzy'))
            d = sum(1 for e, _, _ in es if e.get('msgstr') and e.get('fuzzy'))
            stats[part] = (r, d, n)
        for part in parts:
            stats_line = stats[part]
            page_html = lang_page(part, code, name, script, maint, stats, parts, HELP, TITLE, fname)
            open(os.path.join(OUT, fname(part, code)), 'w', encoding='utf-8').write(page_html)
        rev, dr, total = stats['radio']
        pr, pd = 100 * rev / total, 100 * dr / total
        other = ' · '.join(f'<a href="{fname(p, code)}">{TITLE[p]}</a> {100 * (stats[p][0] + stats[p][1]) // max(stats[p][2], 1)}%'
                           for p in parts if p != 'radio')
        cards.append(f'<div class="card"><a href="{code}.html"><h2>{html.escape(name)}</h2></a><span class="code">{code} · {html.escape(script)}</span>'
                     f'<div class="bar"><i class="r" style="width:{pr:.1f}%"></i><i class="d" style="width:{pd:.1f}%"></i></div>'
                     f'<div class="meta"><a href="{code}.html">Radio</a>: {rev} reviewed · {dr} drafts · {total} texts</div>'
                     f'<div class="parts">{other}<br>drafted, reviewed or both</div>'
                     f'<div class="meta">{", ".join("@" + html.escape(m.strip()) for m in maint.split(",")) if maint else "<span class=want>Native speaker wanted</span>"}</div></div>')
    body = (f'<header><h1>Ferrite translations</h1><p>Ferrite, the free firmware for the Radtel RT-950 Pro and RM-08, in your language: the radio\'s texts, Ferrite Console, the website and the user guide.</p>'
            f'<p>Every language starts as an AI draft. A native speaker checks it, and only checked texts ship. '
            f'<span style="color:var(--ok)">■</span> reviewed <span style="color:var(--draft)">■</span> AI draft</p></header>'
            f'<main><div class="help"><b>How you can help</b><ol><li>Pick your language below and read the drafts. Click a text to fix it; <b>Send</b> turns your changes into one GitHub issue.</li>'
            f'<li><a href="{REPO}/issues/new?template=reviewer.yml">Offer to review a language</a>: we list you as its reviewer.</li>'
            f'<li><a href="{REPO}/issues/new?template=wording.yml">Report one bad wording</a>, no GitHub editing needed.</li></ol>'
            f'<p class="meta">Source: <a href="{REPO}">FerriteFW/translations</a> · questions on the <a href="https://discord.gg/fYygBVD2Kx">Discord</a> · '
            f'contributions under the <a href="https://github.com/FerriteFW/ferrite/blob/main/CLA.md">contributor agreement</a></p></div>'
            f'<div class="grid">{"".join(cards)}</div></main>')
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page('Ferrite translations', body))
    print(f'site/: index and {len(cards)} languages x {len(parts)} parts')

if __name__ == '__main__':
    build()
