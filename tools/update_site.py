"""Daily site update for the Esplanade pile wall.

usage (run from the repo root):
  python3 tools/update_site.py --night 2026-12-15 --poured BP42,BP56 [--drilling BP43] [--stuck BPx]
                               [--asof 16.12.2026] [--artifact live.html]

Before running, put one JSON per pile worked that night in tools/db/BP<n>.json
(same fields as the existing files; optional "acts": [{"a":"22:45","b":"23:37","k":"drill|pour","t":"..."}]).

What it does:
  1. D['piles'] status, legend counts and "ข้อมูลถึง" in index.html / report.html
  2. report.html: recs (+acts) for every pile in --poured/--drilling that has a JSON
  3. Record PDF (3 sheets) + page images + viewer page in reports/ for each poured pile with a JSON
  4. tools/pours.json, daily Progress Pile Wall sheet -> progress/pile_wall.jpg/pdf (+ overlay title)
  5. 90-day catch-up sheet
  6. with --artifact: patches the 3D artifact HTML file in place (statuses, legend, date, overlay image + title)
Outputs (PDF/PNG) also go to $OUT_DIR (default tools/out).
"""
import argparse, base64, datetime as dt, io, json, os, re, subprocess, sys, time
from PIL import Image

T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
OUTD = os.environ.get('OUT_DIR', os.path.join(T, 'out')); os.makedirs(OUTD, exist_ok=True)
ap = argparse.ArgumentParser()
ap.add_argument('--night', required=True); ap.add_argument('--poured', default=''); ap.add_argument('--drilling', default='')
ap.add_argument('--stuck', default=''); ap.add_argument('--asof'); ap.add_argument('--artifact')
A = ap.parse_args()
L = lambda s: [x.strip().upper().replace('BP0', 'BP').replace('BP0', 'BP') for x in s.split(',') if x.strip()]
POURED, DRILL, STUCK = L(A.poured), L(A.drilling), L(A.stuck)
night = dt.date.fromisoformat(A.night)
asof = A.asof or (night + dt.timedelta(1)).strftime('%d.%m.%Y')
V = str(int(time.time()))
pad = lambda p: 'BP%03d' % int(p[2:])

def getD(s):
    i = s.index('const D =') + len('const D ='); i += len(s[i:]) - len(s[i:].lstrip())
    D, e = json.JSONDecoder().raw_decode(s[i:]); return D, i, i + e

def putD(s, D, i, j):
    sep = (', ', ': ') if '": ' in s[i:i + 300] else (',', ':')
    return s[:i] + json.dumps(D, ensure_ascii=False, separators=sep) + s[j:]

def set_status(D):
    for p in D['piles']:
        if p['id'] in POURED: p['s'] = 'done'
        elif p['id'] in DRILL and p['s'] != 'done': p['s'] = 'drilling'
        elif p['id'] in STUCK and p['s'] not in ('done',): p['s'] = 'stuck'

def legend(s, D):
    from collections import Counter
    c = Counter(p['s'] for p in D['piles'])
    spans = [('var(--stuck)', 'ตอก Casing ติด', c['stuck']), ('#9b1c1c', 'แทงเหล็กติด', c['pstuck']),
             ('#f0961e', 'คาดว่าจะติด', c['pred'])]
    if c['drilling']: spans.append(('#2f6fd6', 'กำลังเจาะ', c['drilling']))
    spans += [('var(--done)', 'เทแล้ว', c['done']), ('#9aa5a0', 'ยังไม่ตรวจ', c['none'] + c['clear'])]
    new = ''.join(f'<span><i style="background:{b}"></i>{t} {n}</span>' for b, t, n in spans)
    s, k = re.subn(r'<span><i style="background:var\(--stuck\)"></i>ตอก Casing ติด \d+</span>.*?ยังไม่ตรวจ \d+</span>', new, s, flags=re.S)
    return s, k, c

def date(s): return re.sub(r'ข้อมูลถึง \d{2}\.\d{2}\.\d{4}', 'ข้อมูลถึง ' + asof, s)

def hrs(t):
    h, m = map(int, t.split(':')); return round((h + 24 if h < 12 else h) + m / 60, 3)

# 1-2 site files
recs = {}
for p in POURED + DRILL:
    f = os.path.join(T, 'db', p + '.json')
    if os.path.exists(f): recs[p] = json.load(open(f))
for fn in ('index.html', 'report.html'):
    path = os.path.join(R, fn); s = open(path).read(); D, i, j = getD(s); set_status(D)
    if fn == 'report.html':
        for p, r in recs.items():
            acts = r.pop('acts', None)
            D['recs'] = [x for x in D['recs'] if x['pile'] != p] + [r]
            if acts:
                D['acts'] = [x for x in D['acts'] if not (x['pile'] == p and x['night'] == A.night)] + \
                    [dict(night=A.night, pile=p, a=hrs(x['a']), b=hrs(x['b']), k=x['k'], t=x['t']) for x in acts]
    s = putD(s, D, i, j)
    if fn == 'index.html': s, k, cnt = legend(s, D); print('legend', k, dict(cnt))
    s = date(s); open(path, 'w').write(s)

# 3 records
for p in POURED:
    if p not in recs: print('no JSON for', p, '- record skipped'); continue
    tag = pad(p); rec = os.path.join(OUTD, tag, tag + '_Record.pdf')
    subprocess.run([sys.executable, os.path.join(T, 'record.py'), os.path.join(T, 'db', p + '.json')], check=True, env={**os.environ, 'OUT_DIR': OUTD})
    tmp = os.path.join(OUTD, '_tmp.pdf')
    subprocess.run([sys.executable, os.path.join(T, 'section.py'), p, os.path.join(T, 'db'), rec, tmp], check=True, env={**os.environ, 'OUT_DIR': OUTD})
    os.replace(tmp, rec)
    dst = os.path.join(R, 'reports', tag + '_Record.pdf'); open(dst, 'wb').write(open(rec, 'rb').read())
    subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=80', '-r', '110', dst, os.path.join(R, 'reports', 'img', tag + '_Record')], check=True)
    v = open(os.path.join(R, 'reports', 'BP076.html')).read().replace('BP076', tag)
    open(os.path.join(R, 'reports', tag + '.html'), 'w').write(re.sub(r'v=\d{10}', 'v=' + V, v))

# 4-5 progress sheets
pj = json.load(open(os.path.join(T, 'pours.json')))
for p in POURED: pj['pours'][p] = A.night
pj['asof'] = A.night; json.dump(pj, open(os.path.join(T, 'pours.json'), 'w'))
this = [p for p, d in pj['pours'].items() if d == A.night]
prev = [p for p, d in pj['pours'].items() if d != A.night]
upd = night.strftime('%d.%m.%y')
subprocess.run([sys.executable, os.path.join(T, 'progress_sheet.py'), upd, ','.join(prev), ','.join(this) or 'none'], check=True, env={**os.environ, 'OUT_DIR': OUTD})
subprocess.run([sys.executable, os.path.join(T, 'target90.py')], check=True, env={**os.environ, 'OUT_DIR': OUTD})
ps = os.path.join(OUTD, 'Esplanade_Progress_Pile_Wall_' + upd.replace('.', '-'))
open(os.path.join(R, 'progress', 'pile_wall.pdf'), 'wb').write(open(ps + '.pdf', 'rb').read())
im = Image.open(ps + '.png').convert('RGB'); im.save(os.path.join(R, 'progress', 'pile_wall.jpg'), quality=80)
s = open(os.path.join(R, 'index.html')).read()
s = re.sub(r'Progress Pile Wall · update \d{2}\.\d{2}\.\d{2}', 'Progress Pile Wall · update ' + upd, s)
s = re.sub(r'(pile_wall\.(?:jpg|pdf))\?v=\d+', r'\1?v=' + V, s); open(os.path.join(R, 'index.html'), 'w').write(s)

# 6 artifact + combined page (rs-adit.html, embeds the progress image)
EMB = [f for f in [A.artifact, os.path.join(R, 'rs-adit.html')] if f and os.path.exists(f)]
w = 2600; sm = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); b = io.BytesIO(); sm.save(b, 'JPEG', quality=72)
for fpath in EMB:
    s = open(fpath).read(); D, i, j = getD(s); set_status(D); s = putD(s, D, i, j); s, k, _ = legend(s, D); s = date(s)
    s, n = re.subn(r'(<img data-k="pw" src="data:image/jpeg;base64,)[^"]+"', lambda m: m.group(1) + base64.b64encode(b.getvalue()).decode() + '"', s)
    s = re.sub(r'Progress Pile Wall · update \d{2}\.\d{2}\.\d{2}', 'Progress Pile Wall · update ' + upd, s)
    open(fpath, 'w').write(s); print('patched', os.path.basename(fpath), ': legend', k, 'image', n)

subprocess.run([sys.executable, os.path.join(T, 'chart_patch.py'), os.path.join(R, 'index.html')] + EMB, check=True)
print('poured total', len(pj['pours']), '| this night', this)
print('outputs in', OUTD)
