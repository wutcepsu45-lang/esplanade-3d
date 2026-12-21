"""Set RS Adit pile wall progress (P01-P43) in rs-adit.html.

usage: python3 tools/adit_patch.py <page.html> <done list, e.g. P01-P14,P27-P31> [<progress sheet image> <dd.mm.yy>]
With an image: adds/refreshes the "Pile wall Adit" tab in the Progress สี overlay (embedded) and saves progress/adit.jpg/.pdf.
Idempotent: piles in the list become done (green), all others not yet poured.
"""
import json, re, sys


def expand(spec):
    out = set()
    for part in spec.split(','):
        part = part.strip().upper()
        if not part: continue
        if '-' in part:
            a, b = part.split('-'); out.update(range(int(a.lstrip('P')), int(b.lstrip('P')) + 1))
        else: out.add(int(part.lstrip('P')))
    return out


fn, spec = sys.argv[1], sys.argv[2]
done = expand(spec)
s = open(fn).read()
i = s.index('const D =') + len('const D ='); i += len(s[i:]) - len(s[i:].lstrip())
D, e = json.JSONDecoder().raw_decode(s[i:]); e += i
for p in D['rs']['piles']:
    p['s'] = 'done' if int(p['id'][1:]) in done else 'none'
n = sum(p['s'] == 'done' for p in D['rs']['piles']); tot = len(D['rs']['piles'])
sep = (', ', ': ') if '": ' in s[i:i + 300] else (',', ':')
s = s[:i] + json.dumps(D, ensure_ascii=False, separators=sep) + s[e:]

reps = [
    ("const g = new THREE.CylinderGeometry(0.3, 0.3, L.pile_top - L.toe, 16), m = new THREE.Mesh(g, mP);",
     "const g = new THREE.CylinderGeometry(0.3, 0.3, L.pile_top - L.toe, 16), m = new THREE.Mesh(g, p.s === 'done' ? PC.done : mP);"),
    ("· ยังไม่บันทึกสถานะ` + dz;", "· ${p.s === 'done' ? 'เทแล้ว' : 'ยังไม่เท'}` + dz;"),
]
for a, b in reps:
    if a in s: s = s.replace(a, b)
    elif b not in s: sys.exit('pattern not found: ' + a[:60])
s, k = re.subn(r"\['rsp', 'RS Adit · เข็ม Ø0\.60[^']*', '#[0-9a-f]{6}'",
              f"['rsp', 'RS Adit · เข็ม Ø0.60 · เทแล้ว {n}/{tot}', '#1f8a4c'", s)
if len(sys.argv) > 4:
    import base64, io, os
    from PIL import Image
    img, upd = sys.argv[3], sys.argv[4]
    im = Image.open(img).convert('RGB')
    R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    im.save(os.path.join(R, 'progress', 'adit.jpg'), quality=85); im.save(os.path.join(R, 'progress', 'adit.pdf'), resolution=150)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80); b64 = base64.b64encode(b.getvalue()).decode()
    tab = f'<button class="pgtab" data-k="adit" data-pdf="progress/adit.pdf" data-t="Progress Pile Wall Adit · update {upd}">Pile wall Adit</button>'
    s = re.sub(r'<button class="pgtab" data-k="adit"[^>]*>Pile wall Adit</button>', '', s)
    s = s.replace('<b id="pgttl">', tab + '<b id="pgttl">', 1)
    s = re.sub(r'<img data-k="adit" hidden src="data:image/jpeg;base64,[^"]*" alt="[^"]*">', '', s)
    k2 = s.index('<div class="pgbody">') + len('<div class="pgbody">')
    s = s[:k2] + f'<img data-k="adit" hidden src="data:image/jpeg;base64,{b64}" alt="Progress pile wall Adit">' + s[k2:]
    print('Adit progress tab', upd)
open(fn, 'w').write(s)
print('Adit piles done', n, '/', tot, '| layer label', k)
