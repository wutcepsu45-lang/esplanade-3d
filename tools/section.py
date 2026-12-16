"""Per-pile report: A4 record + A3 plan (status colour marks) + A3 long section + A3 detail at the pile.
usage: python3 report.py <PILE e.g. BP3> <db_dir with BP*.json> <record_pdf> <out_pdf>
"""
import os
T = os.path.dirname(os.path.abspath(__file__)); OUTD = os.environ.get('OUT_DIR', os.path.join(T, 'out')); os.makedirs(OUTD, exist_ok=True)
import json, base64, subprocess, sys, os, glob, io, math
from PIL import Image
import numpy as np

PILE, DBDIR, RECORD, OUT = sys.argv[1:5]
P = json.load(open(os.path.join(T,'assets','piles.json')))
X = [p['x'] for p in P]
IDX = int(PILE[2:]) - 1
DB = {}
for f in glob.glob(os.path.join(DBDIR, 'BP*.json')):
    d = json.load(open(f)); d = d.get('data', d); DB[d['pile']] = d
def st(pid): return (DB.get(pid) or {}).get('status') or 'ยังไม่เจาะ'
COL = {'none': '#9AA4A0', 'prog': '#2F6FD6', 'done': '#1F8A4C', 'bad': '#C2352B'}
def key(s): return 'prog' if s == 'กำลังเจาะ' else 'done' if s == 'เทคอนกรีตแล้ว' else 'bad' if s in ('ติดอุปสรรค', 'รอแบบ / ยกเลิก') else 'none'
FLOOR = 97.519
BEAMS = [(-2.13, -0.39), (3.6, 6.1), (15.8, 18.0), (28.9, 30.4), (41.8, 43.3), (54.6, 56.1), (67.4, 68.9), (80.1, 81.6), (87.7, 89.4)]
LV = dict(floor=97.670, soffit=97.270, beam_top=97.620, beam_bot=94.120, pile_top=97.170, toe=81.170, crown=90.90, invert=84.60, soft=85.3, med=83.8)
GROUPS = [(1, 5), (6, 18), (19, 33), (34, 48), (49, 63), (64, 78), (79, 93), (94, 100)]
W, H = 420, 297
FS = "font-family:Loma,sans-serif"
DEFS = ('<defs><pattern id="soil" width="3" height="3" patternUnits="userSpaceOnUse"><path d="M0 3 L3 0" stroke="#C9C1AE" stroke-width=".15"/></pattern>'
        '<pattern id="conc" width="1.6" height="1.6" patternUnits="userSpaceOnUse"><circle cx=".8" cy=".8" r=".18" fill="#8E9A96"/></pattern>'
        '<pattern id="tun" width="2.5" height="2.5" patternUnits="userSpaceOnUse"><path d="M0 2.5 L2.5 0" stroke="#9FB4C4" stroke-width=".2"/></pattern></defs>')
HEAD = 'Pile wall Esplanade (Basement Top supermarket / Food court / Restaurant)'
def frame(title, sub):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" style="{FS}">', DEFS,
            f'<rect width="{W}" height="{H}" fill="#fff"/><rect x="8" y="8" width="{W-16}" height="{H-16}" fill="none" stroke="#18211E" stroke-width=".5"/>',
            f'<text x="{W-14}" y="15" font-size="2.6" fill="#5C6964" text-anchor="end">{HEAD} · {PILE.replace("BP", "BP")} REPORT</text>',
            f'<text x="14" y="17" font-size="5.2" font-weight="bold">{title}</text>', f'<text x="14" y="23" font-size="3" fill="#5C6964">{sub}</text>']
def obs_of(pid):
    d = DB.get(pid) or {}; fl = d.get('floor') or FLOOR
    return (fl - d['obs_depth']) if d.get('obs_depth') is not None else None
OBS = [(i, obs_of(p['id'])) for i, p in enumerate(P) if obs_of(p['id']) is not None]

# ---------------- plan (scanned 6213) ----------------
im = Image.open(os.path.join(T,'assets','p7.png')).convert('RGB')
p1 = np.array([1513.4, 1702.3]); p2 = np.array([3503.0, 1680.8]); L = 86.848
u = (p2 - p1) / np.linalg.norm(p2 - p1); MPP = L / np.linalg.norm(p2 - p1)
def ipt(i): return p1 + u * (X[i] / MPP)
R = 0.25 / MPP
def crop_b64(box, maxw):
    c = im.crop(tuple(int(v) for v in box)); c.thumbnail((maxw, maxw))
    b = io.BytesIO(); c.save(b, 'JPEG', quality=80); return base64.b64encode(b.getvalue()).decode(), c.size
def marks(box, scale, focus=None, label_all=False, fsz=14):
    """svg elements in crop-pixel coords"""
    out = []
    for i, p in enumerate(P):
        x, y = ipt(i) - np.array(box[:2])
        k = key(st(p['id']))
        fill = COL[k] if k != 'none' else 'none'
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R*1.05:.1f}" fill="{fill}" fill-opacity="{0.85 if k!="none" else 0}" stroke="{COL[k] if k!="none" else "#6E7975"}" stroke-width="{1.6 if k!="none" else 0.8}"/>')
        if i == focus:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R*2.1:.1f}" fill="none" stroke="#111" stroke-width="2.4"/>')
            out.append(f'<text x="{x:.1f}" y="{y-R*2.6:.1f}" font-size="{fsz*1.3:.0f}" font-weight="bold" text-anchor="middle" fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke">{p["id"]}</text>')
        elif label_all and k != 'none':
            out.append(f'<text x="{x:.1f}" y="{y+R*3.2:.1f}" font-size="{fsz:.0f}" text-anchor="middle" fill="{COL[k]}" stroke="#fff" stroke-width="2.5" paint-order="stroke" font-weight="bold">{p["id"]}</text>')
    return out
legend = [('#1F8A4C', 'เทคอนกรีตแล้ว'), ('#2F6FD6', 'กำลังเจาะ'), ('#C2352B', 'ติดอุปสรรค / รอแบบ'), (None, 'ยังไม่เจาะ')]
def legend_svg(x, y):
    o = []
    for j, (c, t) in enumerate(legend):
        o.append(f'<circle cx="{x+j*42}" cy="{y}" r="1.8" fill="{c or "none"}" stroke="{c or "#6E7975"}" stroke-width=".4"/><text x="{x+j*42+3}" y="{y+1}" font-size="2.8">{t}</text>')
    o.append(f'<circle cx="{x+4*42}" cy="{y}" r="2.6" fill="none" stroke="#111" stroke-width=".7"/><text x="{x+4*42+4}" y="{y+1}" font-size="2.8" font-weight="bold">{PILE} (รายงานนี้)</text>')
    return o

box = (1150, 1290, 3820, 2010)
b64, (cw, ch) = crop_b64(box, 4000)
sc = cw / (box[2] - box[0])
pw, ph = 392, 392 * (box[3] - box[1]) / (box[2] - box[0])
s = frame('PILE WALL LAYOUT PLAN — STATUS MARK', f'ระบายสีตามสถานะในรายงานเข็มเจาะ ณ วันที่ออกรายงาน · พื้นหลังจากแบบ GFC 1-GE-PROJ-6213-002 Rev.A')
s.append(f'<svg x="14" y="30" width="{pw}" height="{ph}" viewBox="0 0 {box[2]-box[0]} {box[3]-box[1]}"><image href="data:image/jpeg;base64,{b64}" width="{box[2]-box[0]}" height="{box[3]-box[1]}"/>{"".join(marks(box, sc, IDX, True))}</svg>')
s.append(f'<rect x="14" y="30" width="{pw}" height="{ph}" fill="none" stroke="#5C6964" stroke-width=".3"/>')
# zoom inset around pile
c0 = ipt(IDX); zb = (c0[0] - 330, c0[1] - 230, c0[0] + 330, c0[1] + 230)
zb64, _ = crop_b64(zb, 2000)
zy = 30 + ph + 8; zw = 200; zh = zw * 460 / 660
s.append(f'<svg x="14" y="{zy}" width="{zw}" height="{zh}" viewBox="0 0 660 460"><image href="data:image/jpeg;base64,{zb64}" width="660" height="460"/>{"".join(marks(zb, 1, IDX, True, 11))}</svg>')
s.append(f'<rect x="14" y="{zy}" width="{zw}" height="{zh}" fill="none" stroke="#5C6964" stroke-width=".3"/>')
s.append(f'<text x="14" y="{zy+zh+5}" font-size="2.8" fill="#5C6964">ขยายบริเวณ {PILE} (±14 ม.) · แถบสีเทาในแบบ = คานรับ (Transfer beam)</text>')
# status table (right)
tx = 225; ty = zy + 4
s.append(f'<text x="{tx}" y="{ty}" font-size="3.4" font-weight="bold">สถานะเข็มที่บันทึกแล้ว</text>')
rows = [(p['id'], st(p['id']), DB[p['id']]) for p in P if p['id'] in DB]
for j, (pid, ss, d) in enumerate(rows[:14]):
    y = ty + 6 + j * 5
    o = obs_of(pid)
    s.append(f'<circle cx="{tx+2}" cy="{y-1}" r="1.6" fill="{COL[key(ss)]}"/><text x="{tx+6}" y="{y}" font-size="2.8" font-weight="{"bold" if pid==PILE else "normal"}">{pid}</text>'
             f'<text x="{tx+22}" y="{y}" font-size="2.8">{ss}</text><text x="{tx+62}" y="{y}" font-size="2.8">{".".join(reversed((d.get("date") or "").split("-")))} {d.get("start") or ""}–{d.get("finish") or ""}</text>'
             f'<text x="{tx+112}" y="{y}" font-size="2.8">{("ติด −%.2f ม. (+%.2f)" % (d["obs_depth"], o)) if o is not None else ""}</text>')
s += legend_svg(tx + 2, H - 22)
s.append('</svg>'); sheet_plan = '\n'.join(s)

# ---------------- long section ----------------
def hx(x): return 56 + (x + 5) * 3.55
def vy(z): return 38 + (98.6 - z) * 10.0
x0, x1 = -5, 92
s = frame('LONGITUDINAL SECTION ALONG PILE WALL BP1 – BP100', 'แนวราบประมาณ 1:280 · แนวดิ่ง 1:100 บน A3 · ร่างจากแบบ GFC 1-GE-PROJ-6213 ถึง 6218 Rev.A · สีเข็มตามสถานะ')
s.append(f'<rect x="{hx(x0)}" y="{vy(LV["soffit"])}" width="{hx(x1)-hx(x0)}" height="{vy(79.5)-vy(LV["soffit"])}" fill="url(#soil)"/>')
for z, t in ((LV['soft'], 'SOFT / MEDIUM STIFF CLAY ≈ +85.3 ถึง +86.6'), (LV['med'], 'MEDIUM STIFF / 1ST STIFF CLAY ≈ +83.5 ถึง +84.5')):
    s.append(f'<line x1="{hx(x0)}" y1="{vy(z)}" x2="{hx(x1)}" y2="{vy(z)}" stroke="#8A7F66" stroke-width=".25" stroke-dasharray="4 1.5 1 1.5"/>')
    s.append(f'<rect x="{hx(x1)-62}" y="{vy(z)-3.4}" width="61" height="3.2" fill="#fff" opacity=".9"/><text x="{hx(x1)-1}" y="{vy(z)-1}" font-size="2.3" fill="#6B624E" text-anchor="end">{t}</text>')
s.append(f'<rect x="{hx(x0)}" y="{vy(LV["crown"])}" width="{hx(x1)-hx(x0)}" height="{vy(LV["invert"])-vy(LV["crown"])}" fill="url(#tun)" stroke="#6F8DA3" stroke-width=".3" stroke-dasharray="2 1"/>')
s.append(f'<rect x="{hx(36)-70}" y="{vy(87.9)-3.2}" width="140" height="4.6" fill="#fff" opacity=".9"/><text x="{hx(36)}" y="{vy(87.9)}" font-size="2.8" fill="#4F6E85" text-anchor="middle">ระดับอุโมงค์ EB / WB Ø6.30 (อยู่สองข้างแนวเข็ม) · Crown ≈ +90.9 · Invert ≈ +84.6</text>')
for a, b in GROUPS:
    xa, xb = X[a-1] - 0.25, X[b-1] + 0.25
    s.append(f'<rect x="{hx(xa)}" y="{vy(LV["pile_top"])}" width="{hx(xb)-hx(xa)}" height="{vy(LV["toe"])-vy(LV["pile_top"])}" fill="#EEF3F0" stroke="#18211E" stroke-width=".3"/>')
    s.append(f'<text x="{(hx(xa)+hx(xb))/2}" y="{vy(LV["toe"])+4}" font-size="2.5" text-anchor="middle" font-weight="bold">BP{a}–BP{b}</text>')
for i, p in enumerate(P):  # coloured piles with records
    k = key(st(p['id']))
    if k == 'none': continue
    d = DB[p['id']]; fl = d.get('floor') or FLOOR
    zb_ = fl - d['depth'] if d.get('depth') is not None else LV['pile_top']
    s.append(f'<rect x="{hx(X[i]-0.25)}" y="{vy(LV["pile_top"])}" width="{hx(X[i]+0.25)-hx(X[i]-0.25)}" height="{vy(LV["toe"])-vy(LV["pile_top"])}" fill="{COL[k]}" opacity=".25"/>')
    s.append(f'<rect x="{hx(X[i]-0.25)}" y="{vy(min(fl, LV["pile_top"]))}" width="{hx(X[i]+0.25)-hx(X[i]-0.25)}" height="{max(0, vy(zb_)-vy(min(fl, LV["pile_top"])))}" fill="{COL[k]}"/>')
for a, b in BEAMS:
    s.append(f'<rect x="{hx(a)}" y="{vy(LV["beam_top"])}" width="{hx(b)-hx(a)}" height="{vy(LV["beam_bot"])-vy(LV["beam_top"])}" fill="#B9B2A1" stroke="#5E574A" stroke-width=".3"/>')
s.append(f'<rect x="{hx(x0)}" y="{vy(LV["floor"])}" width="{hx(x1)-hx(x0)}" height="{vy(LV["soffit"])-vy(LV["floor"])}" fill="#CFD5D2" stroke="#18211E" stroke-width=".35"/>')
s.append(f'<line x1="{hx(x0)}" y1="{vy(FLOOR)}" x2="{hx(x1)}" y2="{vy(FLOOR)}" stroke="#C2352B" stroke-width=".35" stroke-dasharray="3 1.5"/>')
for z, t, c, dy in ((LV['floor'], '+97.670 พื้นตามแบบ', '#18211E', -1.6), (FLOOR, f'+{FLOOR:.3f} พื้นวัดจริง', '#C2352B', 0.9), (LV['pile_top'], '+97.170 หัวเข็ม', '#18211E', 2.2), (LV['beam_bot'], '+94.120 ท้องคานรับ', '#18211E', 0), (LV['toe'], '+81.170 ปลายเข็ม', '#18211E', 0)):
    s.append(f'<path d="M{hx(x0)-3.2} {vy(z)-1.6} l1.4 1.6 l1.4 -1.6 z" fill="{c}"/><text x="{hx(x0)-4}" y="{vy(z)+0.8+dy}" font-size="2.3" fill="{c}" text-anchor="end">{t}</text>')
for i, zo in OBS:
    s.append(f'<circle cx="{hx(X[i])}" cy="{vy(zo)}" r="1.5" fill="#fff" stroke="#C2352B" stroke-width=".5"/><path d="M{hx(X[i])-1} {vy(zo)-1} l2 2 M{hx(X[i])+1} {vy(zo)-1} l-2 2" stroke="#C2352B" stroke-width=".45"/>')
fx = hx(X[IDX])
s.append(f'<rect x="{hx(X[IDX]-0.45)}" y="{vy(LV["pile_top"])-1.5}" width="{hx(X[IDX]+0.45)-hx(X[IDX]-0.45)}" height="{vy(LV["toe"])-vy(LV["pile_top"])+3}" fill="none" stroke="#111" stroke-width=".6"/>')
s.append(f'<text x="{fx}" y="{vy(LV["toe"])+8.5}" font-size="3" text-anchor="middle" font-weight="bold">▲ {PILE}</text>')
if OBS:
    names = ', '.join(P[i]['id'] for i, _ in OBS)
    s.append(f'<rect x="{hx(12.1)}" y="{vy(92.0)-2.4}" width="150" height="8" fill="#fff" stroke="#C2352B" stroke-width=".2"/>')
    s.append(f'<text x="{hx(12.3)}" y="{vy(92.0)+1}" font-size="2.5" fill="#C2352B"><tspan font-weight="bold">ติดอุปสรรค: {names}</tspan><tspan x="{hx(12.3)}" dy="3">ระดับที่ติด ≈ +{min(z for _, z in OBS):.2f} ถึง +{max(z for _, z in OBS):.2f} mRL · ท้องคานรับตามแบบ +94.12</tspan></text>')
for m in range(0, 91, 10):
    s.append(f'<line x1="{hx(m)}" y1="{vy(98.6)}" x2="{hx(m)}" y2="{vy(98.6)+1.5}" stroke="#5C6964" stroke-width=".25"/><text x="{hx(m)}" y="{vy(98.6)-1}" font-size="2.2" fill="#5C6964" text-anchor="middle">{m} ม.</text>')
s.append(f'<line x1="{hx(0)}" y1="{vy(98.6)}" x2="{hx(90)}" y2="{vy(98.6)}" stroke="#5C6964" stroke-width=".25"/>')
notes = ['หมายเหตุ', '1. ตำแหน่งคานรับ (TB) วัดจากแบบผัง 6213 ที่สแกน คลาดเคลื่อนประมาณ ±0.3 ม. ใช้ประกอบการพิจารณาเท่านั้น',
         f'2. ระดับตามแบบ GFC ยกเว้นเส้นประสีแดง = ผิวพื้นวัดจริง +{FLOOR:.3f} (ต่ำกว่าแบบ {97.670-FLOOR:.3f} ม.) ต้องยืนยันระดับอ้างอิง',
         '3. แนวอุโมงค์ไม่อยู่ในระนาบนี้ แสดงช่วงระดับเพื่อเทียบ · ชั้นดินจากหน้าตัด A–F',
         '4. แท่งสีเข้ม = ความลึกที่เจาะได้จากรายงาน · ⊗ = ระดับที่ติดอุปสรรค']
for i, t in enumerate(notes):
    s.append(f'<text x="14" y="{262+i*4.6}" font-size="{3 if i==0 else 2.6}" {"font-weight=\"bold\"" if i==0 else ""}>{t}</text>')
s += legend_svg(250, 270)
s.append('</svg>'); sheet_sec = '\n'.join(s)

# ---------------- detail at pile ----------------
c = X[IDX]; wa, wb = c - 3.4, c + 3.6
def dx(x): return 236 + (x - wa) * 20
def dz(z): return 40 + (98.0 - z) * 20
d0 = DB.get(PILE) or {}; fl0 = d0.get('floor') or FLOOR
s = frame(f'DETAIL AT {PILE}', f'ซ้าย: ผังจากแบบ 6213 ขยายบริเวณ {PILE} พร้อมสีสถานะ · ขวา: รูปตัดตามแนวเข็ม 1:50 บน A3 (ช่วง {wa:.1f} ถึง {wb:.1f} ม. จาก BP1)')
zb2 = (ipt(IDX)[0] - 200, ipt(IDX)[1] - 200, ipt(IDX)[0] + 200, ipt(IDX)[1] + 200)
zb64, _ = crop_b64(zb2, 1600)
s.append(f'<svg x="16" y="32" width="200" height="200" viewBox="0 0 400 400"><image href="data:image/jpeg;base64,{zb64}" width="400" height="400"/>{"".join(marks(zb2, 1, IDX, True, 9))}</svg>')
s.append('<rect x="16" y="32" width="200" height="200" fill="none" stroke="#5C6964" stroke-width=".3"/>')
near = [(a, b) for a, b in BEAMS if b > wa and a < wb]
gap = min([min(abs(X[IDX]-0.25-b), abs(a-(X[IDX]+0.25))) for a, b in BEAMS])
s.append(f'<text x="16" y="238" font-size="2.8">แถบสีเทาในแบบ = คานรับ (Transfer beam) · ขอบ {PILE} ห่างขอบคานรับที่ใกล้ที่สุดตามแบบ ≈ {gap:.2f} ม. (±0.3 ม.)</text>')
s.append(f'<rect x="{dx(wa)}" y="{dz(97.27)}" width="{dx(wb)-dx(wa)}" height="{dz(87.5)-dz(97.27)}" fill="url(#soil)"/>')
for a, b in near:
    aa, bb = max(a, wa), min(b, wb)
    s.append(f'<rect x="{dx(aa)}" y="{dz(97.62)}" width="{dx(bb)-dx(aa)}" height="{dz(94.12)-dz(97.62)}" fill="#B9B2A1" stroke="#5E574A" stroke-width=".4"/>')
    s.append(f'<text x="{(dx(aa)+dx(bb))/2}" y="{dz(95.9)}" font-size="2.8" text-anchor="middle">TB</text>')
s.append(f'<rect x="{dx(wa)}" y="{dz(97.67)}" width="{dx(wb)-dx(wa)}" height="{dz(97.27)-dz(97.67)}" fill="#CFD5D2" stroke="#18211E" stroke-width=".4"/>')
for i, p in enumerate(P):
    if not (wa - 0.3 < X[i] < wb + 0.3): continue
    k = key(st(p['id']))
    s.append(f'<rect x="{dx(X[i]-0.25)}" y="{dz(97.17)}" width="{dx(X[i]+0.25)-dx(X[i]-0.25)}" height="{dz(87.5)-dz(97.17)}" fill="{COL[k] if k!="none" else "#EEF3F0"}" fill-opacity="{0.3 if k!="none" else 1}" stroke="#18211E" stroke-width="{.6 if i==IDX else .3}"/>')
    s.append(f'<text x="{dx(X[i])}" y="{dz(87.5)+4}" font-size="2.6" text-anchor="middle" font-weight="{"bold" if i==IDX else "normal"}">{p["id"]}</text>')
    d = DB.get(p['id']) or {}; fl = d.get('floor') or FLOOR
    if d.get('depth') is not None:
        s.append(f'<rect x="{dx(X[i]-0.29)}" y="{dz(fl)}" width="{dx(X[i]+0.29)-dx(X[i]-0.29)}" height="{dz(max(fl-d["depth"],87.5))-dz(fl)}" fill="none" stroke="{COL[k]}" stroke-width=".8"/>')
    o = obs_of(p['id'])
    if o is not None:
        s.append(f'<circle cx="{dx(X[i])}" cy="{dz(o)}" r="2.2" fill="#fff" stroke="#C2352B" stroke-width=".6"/><path d="M{dx(X[i])-1.5} {dz(o)-1.5} l3 3 M{dx(X[i])+1.5} {dz(o)-1.5} l-3 3" stroke="#C2352B" stroke-width=".6"/>')
for z, lab, col in ((97.67, '+97.670 แบบ', '#18211E'), (FLOOR, f'+{FLOOR:.3f} จริง', '#C2352B'), (97.17, '+97.170 หัวเข็ม', '#18211E'), (94.12, '+94.120 ท้องคาน', '#5E574A')):
    s.append(f'<line x1="{dx(wb)}" y1="{dz(z)}" x2="{dx(wb)+4}" y2="{dz(z)}" stroke="{col}" stroke-width=".3"/><text x="{dx(wb)+5}" y="{dz(z)+1}" font-size="2.4" fill="{col}">{lab}</text>')
cas = d0.get('casings') or []
info = [f'{PILE} · {d0.get("status") or "ยังไม่เจาะ"}',
        f'วันที่ {".".join(reversed((d0.get("date") or "").split("-")))} {d0.get("start") or ""}–{d0.get("finish") or ""}',
        ('Casing ' + '+'.join(f'{x:.2f}' for x in cas) + f' = {sum(cas):.2f} ม.') if cas else 'Casing -',
        (f'เจาะได้ {d0["depth"]:.2f} ม. → ก้นเจาะ +{fl0-d0["depth"]:.3f}') if d0.get('depth') is not None else 'ยังไม่มีความลึกที่เจาะได้',
        (f'ติดอุปสรรคที่ −{d0["obs_depth"]:.2f} ม. (+{fl0-d0["obs_depth"]:.3f})') if d0.get('obs_depth') is not None else 'ไม่พบอุปสรรค']
s.append('<text x="236" y="257" font-size="3.2" font-weight="bold">ข้อมูลเข็ม</text>')
for i, t in enumerate(info):
    s.append(f'<text x="236" y="{263+i*4.4}" font-size="2.7" fill="{"#C2352B" if "ติด" in t and i==4 else "#18211E"}">{t}</text>')
s.append('</svg>'); sheet_det = '\n'.join(s)

html = f'<!doctype html><html><head><meta charset="utf-8"><style>@page{{size:420mm 297mm;margin:0}}body{{margin:0}}svg{{display:block;page-break-after:always}}</style></head><body>{sheet_sec}{sheet_det}</body></html>'
hp = os.path.join(OUTD,f'_{PILE}.html'); open(hp, 'w').write(html)
a3 = os.path.join(OUTD,f'_{PILE}_a3.pdf')
js = f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://{hp}');await p.pdf({{path:'{a3}',width:'420mm',height:'297mm',printBackground:true}});await b.close();}})();"
open(os.path.join(OUTD,'_rep.js'), 'w').write(js)
subprocess.run(['node', os.path.join(OUTD,'_rep.js')], check=True)
from pypdf import PdfReader, PdfWriter
w = PdfWriter()
for f in (RECORD, a3):
    for pg in PdfReader(f).pages: w.add_page(pg)
w.write(OUT); os.remove(hp); os.remove(a3)
print('->', OUT)
