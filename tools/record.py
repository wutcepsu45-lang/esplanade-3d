"""Bored pile photo record (A4) — rebuilt to match the issued BP0xx_Record layout.
usage: python3 make_record.py <pile.json> [photo1.jpg ...] [--cap "c1|c2"]
"""
import os
T = os.path.dirname(os.path.abspath(__file__)); OUTD = os.environ.get('OUT_DIR', os.path.join(T, 'out')); os.makedirs(OUTD, exist_ok=True)
import json, sys, os, base64
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright

args = sys.argv[1:]; caps = []
if '--cap' in args:
    i = args.index('--cap'); caps = args[i + 1].split('|'); args = args[:i] + args[i + 2:]
rec = json.load(open(args[0])); rec = rec.get('data', rec)
photos = args[1:]
pid = rec['pile']; n = int(pid[2:]); tag = f'BP{n:03d}'
OUT = os.path.join(OUTD, tag); os.makedirs(os.path.join(OUT, 'Photos'), exist_ok=True)
datec = (rec.get('date') or '').replace('-', '')[2:]
def esc(s): return str(s if s is not None else '').replace('&', '&amp;').replace('<', '&lt;')
def d2(s): return '.'.join(reversed(s.split('-'))) if s else '-'
fl = rec.get('floor') or 97.519
cas = rec.get('casings') or []
t = f"{rec.get('start') or '-'} – {rec.get('finish') or '-'}"
if rec.get('start2'):
    t += f" (ช่วงที่ 1) · {d2(rec.get('date2'))} {rec['start2']} – {rec.get('finish2') or '-'} (ช่วงที่ 2 {rec.get('label2', 'เจาะต่อ')})"
cd = rec.get('casing_depth') if rec.get('casing_depth') is not None else (sum(cas) if cas else None)
if rec.get('obs_custom'): obs = rec['obs_custom']
elif rec.get('obs_depth') is not None: obs = f"ตอกท่อ Casing ไม่ลงที่ความลึก {rec['obs_depth']:.2f} m. (+{fl - rec['obs_depth']:.3f} mRL.)"
else: obs = rec.get('obs') or 'ไม่พบอุปสรรค'
if rec.get('pour_date'):
    pc = f"{d2(rec['pour_date'])} {rec.get('pour_time') or ''} – {rec.get('pour_end') or ''} (รวมถอนท่อ Casing)"
    if rec.get('pour_note'): pc += ' · ' + rec['pour_note']
    pc += f" · ปริมาณคอนกรีต load {rec['vol']} m³" if rec.get('vol') else ' · ปริมาณคอนกรีต: รออัปเดตข้อมูล'
else: pc = 'ยังไม่เท'
dep = rec.get('depth')
rows = [('วันที่เจาะ', d2(rec.get('date'))), ('เวลาเริ่ม – เสร็จ', t), ('สถานะ', rec.get('status') or '-'),
        ('ระดับพื้น Basement (B)', f'+{fl:.3f} mRL.'),
        ('จำนวนท่อ Casing', f"{len(cas)} pcs. / {sum(cas):.2f} m. ({' + '.join(f'{c:.2f}' for c in cas)})" if cas else 'รออัปเดตข้อมูล'),
        ('ความลึก Casing', f'{cd:.2f} m. / +{fl - cd:.3f} mRL.' if cd else '-'),
        ('ความลึกงานเจาะดินออก', (f'{dep:.2f} m. / +{fl - dep:.3f} mRL.' + (' (รอความลึกสุดท้าย)' if rec.get('depth_pending') else '')) if dep is not None else '-'),
        ('ปัญหาอุปสรรค', obs), ('เทคอนกรีต', pc), ('หมายเหตุ', '')]
figs = []
for k, p in enumerate(photos):
    im = ImageOps.exif_transpose(Image.open(p)).convert('RGB'); im.thumbnail((1600, 1600))
    cap = caps[k] if k < len(caps) else ''
    fn = f"{tag}_{datec}_{k + 1:02d}{('_' + cap.split(' ')[0]) if cap else ''}.jpg"
    dst = os.path.join(OUT, 'Photos', fn); im.save(dst, quality=86)
    figs.append((base64.b64encode(open(dst, 'rb').read()).decode(), cap, fn))
cls = ' four' if len(figs) > 6 else ' three' if len(figs) > 4 else ' two' if len(figs) > 1 else ' one'
stc = '#C2352B' if rec.get('status') in ('ติดอุปสรรค', 'รอแบบ / ยกเลิก') else '#1F8A4C' if rec.get('status') == 'เทคอนกรีตแล้ว' else '#2F6FD6'
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 12mm 13mm 13mm; }}
body {{ font-family: Loma, sans-serif; font-size: 10pt; color: #18211E; }}
.hd {{ display:flex; justify-content:space-between; font-size:8pt; color:#5C6964; border-bottom:1px solid #CDD3CF; padding-bottom:4px; }}
h1 {{ font-size:16pt; margin:8px 0 2px; }}
.sub {{ color:#5C6964; font-size:8.8pt; margin-bottom:8px; }}
table {{ border-collapse:collapse; width:100%; }}
td {{ border:1px solid #CDD3CF; padding:4px 7px; vertical-align:top; }}
td.k {{ width:30%; background:#EEF0EE; font-weight:bold; }}
.grid {{ display:grid; gap:6px; margin-top:10px; }}
.grid.one {{ grid-template-columns:1fr; }} .grid.two {{ grid-template-columns:1fr 1fr; }}
.grid.three {{ grid-template-columns:repeat(3,1fr); }} .grid.four {{ grid-template-columns:repeat(4,1fr); }}
figure {{ margin:0; break-inside:avoid; }}
figure img {{ width:100%; border:1px solid #CDD3CF; display:block; object-fit:cover; }}
.grid.two img {{ height:82mm; }} .grid.one img {{ height:70mm; object-fit:contain; }} .grid.three img {{ aspect-ratio:4/3; }} .grid.four img {{ aspect-ratio:3/2; }}
figcaption {{ font-size:8pt; color:#5C6964; margin-top:2px; }}
.sig {{ display:flex; gap:24px; margin-top:14px; font-size:9.5pt; }}
.sig div {{ flex:1; border-top:1px dotted #5C6964; padding-top:4px; }}
.st {{ font-weight:bold; color:{stc}; }}
</style></head><body>
<div class="hd"><span>Pile wall Esplanade (Basement Top supermarket / Food court / Restaurant)</span><span>BORED PILE RECORD</span></div>
<h1>{tag} — Bored pile Ø500 มม.</h1>
<div class="sub">กลุ่ม {rec.get('group', '-')} · หัวเข็ม +97.170 / ปลาย +81.170 mRL ตามแบบ 1-GE-PROJ-6217/6218 Rev.A · สถานะ <span class="st">{esc(rec.get('status'))}</span></div>
<table>{''.join(f'<tr><td class="k">{esc(k)}</td><td>{esc(v)}</td></tr>' for k, v in rows)}</table>
<div class="grid{cls}">{''.join(f'<figure><img src="data:image/jpeg;base64,{b}"><figcaption>รูปที่ {i + 1} · {esc(c) or esc(fn)}</figcaption></figure>' for i, (b, c, fn) in enumerate(figs))}</div>
<div class="sig"><div>ผู้บันทึก</div><div>ผู้ตรวจสอบ</div><div>วันที่</div></div>
</body></html>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.set_content(html)
    pg.pdf(path=os.path.join(OUT, tag + '_Record.pdf'), format='A4', print_background=True, prefer_css_page_size=True); b.close()
print('->', os.path.join(OUT, tag + '_Record.pdf'))
