"""Add a +/- button that collapses the right-hand button column of a 3D page.

usage: python3 tools/menu_patch.py <page.html> [...]
Idempotent (block between <!--vmin--> markers). Collapsed by default on screens under 700 px.
"""
import re, sys

CSS = """<!--vmin--><style>.views.min>:not(#vmin){display:none!important}
#vmin{font-weight:700;color:var(--accent);border-color:var(--accent)}
#tog{min-width:40px;font-size:16px;line-height:1}
@media (max-width:700px){#sheet.closed #legend,#sheet.closed .hint{display:none}#sheet.closed{left:auto;width:auto}#sheet.closed header{gap:10px}.views{max-width:44vw}.views button{padding:6px 8px;font-size:11.5px}.views .tg{margin-top:2px!important}}</style><!--/vmin-->"""
BTN = '<button id="vmin" aria-expanded="true" aria-label="ซ่อนหรือแสดงปุ่ม">− ซ่อนปุ่ม</button>'
JS = """<!--vmin--><script>(function(){const v=document.querySelector('.views'),b=document.getElementById('vmin');if(!v||!b)return;
const set=m=>{v.classList.toggle('min',m);b.textContent=m?'+ ปุ่ม':'− ซ่อนปุ่ม';b.setAttribute('aria-expanded',String(!m))};
set(innerWidth<700);b.onclick=()=>set(!v.classList.contains('min'));})();</script><!--/vmin-->"""

for fn in sys.argv[1:]:
    s = open(fn).read()
    s = re.sub(r'<!--vmin-->.*?<!--/vmin-->\n?', '', s, flags=re.S)
    s = s.replace(BTN, '')
    s = s.replace("tog.textContent = c ? 'เปิด' : 'ปิด'", "tog.textContent = c ? '+' : '−'")
    s = s.replace('<button id="tog" aria-expanded="false">เปิด</button>', '<button id="tog" aria-expanded="false" aria-label="เปิดหรือปิดชั้นข้อมูล">+</button>')
    k = s.index('</style>') + len('</style>'); s = s[:k] + CSS + s[k:]
    s = s.replace('<div class="views">', '<div class="views">' + BTN, 1)
    k = s.rindex('</body>'); s = s[:k] + JS + '\n' + s[k:]
    assert BTN in s
    open(fn, 'w').write(s); print('menu toggle added', fn)
