"""Set RS Adit pile wall progress (P01-P43) in rs-adit.html.

usage: python3 tools/adit_patch.py <page.html> <done list, e.g. P01-P14,P27-P31>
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
open(fn, 'w').write(s)
print('Adit piles done', n, '/', tot, '| layer label', k)
