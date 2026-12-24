"""A results page for a finished request: one row per item, one column per model (compare mode), each picture with
its time, tries and any check problems. Pictures are embedded and nothing is loaded from the internet (system fonts
only), so the page is one file that works offline and can be sent to someone."""
import base64, html, io, json, os, re

from PIL import Image

from .config import DONE, project
from .recipes import LICENCES, RECIPES

CSS = """
:root{--bg:#f6f4f0;--panel:#fff;--fg:#1d2127;--muted:#5d646e;--line:#dcd7ce;--accent:#b5562a;--bad:#a23b3b;--chip:#efe9e0}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15181c;--panel:#1d2127;--fg:#e7e3dc;--muted:#9aa1ab;--line:#333941;--accent:#e08a5c;--bad:#e47f7f;--chip:#2a2f36;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#15181c;--panel:#1d2127;--fg:#e7e3dc;--muted:#9aa1ab;--line:#333941;--accent:#e08a5c;--bad:#e47f7f;--chip:#2a2f36;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font:14px/1.5 'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding-block:24px 48px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:20px}
h1{font:600 26px/1.2 'Segoe UI',system-ui,-apple-system,Helvetica,Arial,sans-serif;margin:0;text-wrap:balance}
p{margin:0;max-width:72ch;color:var(--muted)}
.scroll{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:var(--panel)}
table{border-collapse:collapse;min-width:100%}
th,td{padding:10px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}
th{font:600 12px/1.3 Consolas,'Cascadia Mono',Menlo,monospace;color:var(--muted);text-transform:uppercase;letter-spacing:.04em}
th small{display:block;text-transform:none;letter-spacing:0;font-weight:400}
td.item{font-weight:600;white-space:nowrap}
figure{margin:0;display:grid;gap:4px;width:180px}
figure img{width:180px;height:180px;object-fit:contain;border-radius:6px;background:var(--chip)}
figcaption{font:12px/1.4 Consolas,'Cascadia Mono',Menlo,monospace;color:var(--muted)}
.bad{color:var(--bad)}
.stats{display:flex;flex-wrap:wrap;gap:10px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;display:grid}
.stat b{font:600 18px Consolas,'Cascadia Mono',Menlo,monospace}
.stat span{color:var(--muted);font-size:12px}
"""
BG = {'sprite': (58, 54, 50), 'head': (58, 54, 50), 'fx': (0, 0, 0)}


def thumb(path, kind):
    if not os.path.exists(path):
        return ''
    im = Image.open(path).convert('RGBA')
    im.thumbnail((360, 360))
    if kind == 'tile':
        canvas = im.convert('RGB')
    else:
        canvas = Image.new('RGB', im.size, BG.get(kind, (58, 54, 50)))
        canvas.paste(im, (0, 0), im)
    buf = io.BytesIO()
    canvas.save(buf, 'JPEG', quality=82)
    return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def build(rid, out):
    try:
        with open(os.path.join(DONE, rid + '.result.json'), encoding='utf-8') as f:
            res = json.load(f)
    except OSError:
        print(f'No finished request "{rid}". The ids are the file names in requests/done (without ".result.json").')
        return 1
    proj = project(res['project'])
    pics = [p for p in res['pictures'] if '-draft__' not in p['file']]
    models = res['models'] if res['mode'] == 'compare' else sorted({p['model'] for p in pics})
    rows = {}
    for p in pics:
        base = re.sub(r'__v\d+\.png$', '', p['file'])
        for m in models:  # compare-mode names end in "-<model>" or carry a look number: strip the model part
            base = base[:-len(m) - 1] if base.endswith('-' + m) else base
        rows.setdefault((base, p['file'][-7:]), {})[p['model']] = p
    head = ''.join(f'<th>{html.escape(RECIPES[m]["label"])}<small>{RECIPES[m]["licence"]} · '
                   f'{"can sell" if LICENCES[RECIPES[m]["licence"]]["sell"] else "no selling"}</small></th>' for m in models)
    body = []
    for (base, _v), by_model in rows.items():
        cells = []
        for m in models:
            p = by_model.get(m)
            if not p:
                cells.append('<td>—</td>')
                continue
            src = thumb(os.path.join(proj['processed'], p['file']), p.get('kind', 'sprite'))
            probs = '; '.join(p.get('problems') or [])
            cap = (f'{p.get("seconds", "?")} s · {p.get("attempts", 1)} {"try" if p.get("attempts", 1) == 1 else "tries"}'
                   + (f'<br><span class="bad">{html.escape(probs)}</span>' if probs else ''))
            cells.append(f'<td><figure><img src="{src}" alt="{html.escape(p["file"])}"><figcaption>{html.escape(p["file"])}'
                         f'<br>{cap}</figcaption></figure></td>')
        body.append(f'<tr><td class="item">{html.escape(base)}</td>{"".join(cells)}</tr>')
    stats = []
    for m in models:
        ps = [p for p in pics if p['model'] == m and p.get('seconds')]
        if ps:
            avg = sum(p['seconds'] for p in ps) / len(ps)
            ok = sum(p['status'] == 'ok' for p in ps)
            stats.append(f'<div class="stat"><b>{avg:.0f} s</b><span>{html.escape(RECIPES[m]["label"])}: average per '
                         f'picture · {ok}/{len(ps)} passed the checks</span></div>')
    page = f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>{html.escape(res['title'] or rid)}</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<style>{CSS}</style>
<div class="wrap">
<div><h1>{html.escape(res['title'] or rid)}</h1></div>
<p>Request <code>{rid}</code> · mode <b>{res['mode']}</b> · finished {res['finished'].replace('T', ' ')}. Each picture shows how long it
took on the computer that drew it and how many tries the automatic checks needed. Red text means it still failed a check after every retry.</p>
<div class="stats">{''.join(stats)}</div>
<div class="scroll"><table><tr><th>Item</th>{head}</tr>{''.join(body)}</table></div>
</div>"""
    with open(out, 'w', encoding='utf-8') as f:
        f.write(page)
    print('page written:', out)
    return 0
