"""Add (or refresh) the progress chart panel in a 3D page and put D.pours in it.

usage: python3 tools/chart_patch.py <page.html> [...]   (reads tools/pours.json)
Idempotent: the chart block sits between <!--chart--> markers and is replaced each run.
"""
import json, os, re, sys

T = os.path.dirname(os.path.abspath(__file__))
PJ = json.load(open(os.path.join(T, 'pours.json')))

CSS = """#gr{position:fixed;inset:0;z-index:50;background:rgba(20,26,24,.6);display:flex;align-items:center;justify-content:center;padding:12px}#gr[hidden]{display:none}
#grbox{background:var(--panel);color:var(--fg);border:1px solid var(--line);border-radius:12px;width:min(980px,100%);max-height:100%;overflow:auto;padding:14px 16px;box-shadow:0 8px 30px rgba(0,0,0,.25)}
#grbox header{display:flex;align-items:center;gap:10px;margin-bottom:8px}#grbox header b{flex:1;font-size:15px}
#grstats{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:8px}#grstats div{border:1px solid var(--line);border-radius:8px;padding:6px 10px;min-width:96px}
#grstats span{display:block;font-size:11px;color:var(--muted)}#grstats strong{font:600 18px var(--f-mono)}
#grsvg{width:100%;height:auto;display:block}#grsvg text{font-family:var(--f-body);fill:var(--muted);font-size:12px}
#grleg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--muted);margin-top:4px}#grleg i{display:inline-block;width:18px;height:3px;margin-right:5px;vertical-align:3px}"""

HTML = """<div id="gr" hidden><div id="grbox" role="dialog" aria-label="กราฟความคืบหน้า"><header><b>ความคืบหน้าเข็ม · แผนเร่งรัด 90 วัน</b><button id="grclose">ปิด</button></header>
<div id="grstats"></div><svg id="grsvg" viewBox="0 0 900 400" role="img" aria-label="กราฟต้นสะสมเทียบแผน"></svg>
<div id="grleg"><span><i style="background:#E8730C"></i>Actual</span><span><i style="background:#1F8A4C"></i>แผนงานเร่งรัด</span><span><i style="background:repeating-linear-gradient(90deg,#7A8B99 0 5px,transparent 5px 9px)"></i>แผนงาน 90 วัน</span><span><i style="background:#2f6fd6;height:8px;vertical-align:0"></i>เทต่อวัน</span></div></div></div>"""

JS = r"""<script>
(function(){
const gr=document.getElementById('gr'),svg=document.getElementById('grsvg'),NS='http://www.w3.org/2000/svg';
const P=(D.pours||{}),TOT=100,DAY=864e5;
const d0=new Date('2026-11-15T00:00:00Z'),N=90,HOL=['2026-12-29','2027-01-03'],RAMP=['2027-01-04','2027-01-10'];
const iso=d=>d.toISOString().slice(0,10),add=(d,n)=>new Date(d.getTime()+n*DAY),dm=d=>iso(d).slice(8,10)+'/'+iso(d).slice(5,7);
const cap=d=>{const s=iso(d);return s>=HOL[0]&&s<=HOL[1]?0:(s>=RAMP[0]&&s<=RAMP[1]?0.5:1)};
const days=[...Array(N)].map((_,i)=>add(d0,i)),pd=Object.values(P).sort(),act=pd.length;
const asof=D.asof?new Date(D.asof+'T00:00:00Z'):(pd.length?new Date(pd[pd.length-1]+'T00:00:00Z'):d0),dd=add(asof,1);
const e90=days.reduce((a,d)=>a+cap(d),0),r90=TOT/e90;let c=0;const ref=days.map(d=>(c+=r90*cap(d)));
const wd=days.filter(d=>d>=dd),ef=wd.reduce((a,d)=>a+cap(d),0),cr=ef?(TOT-act)/ef:0;
c=act;const cu=[[asof,act]].concat(wd.map(d=>[d,(c+=cr*cap(d))]));
const cnt=d=>pd.filter(p=>p<=iso(d)).length,ad=days.filter(d=>d<dd);
const L=46,R=880,Tp=16,B=330,BB=388,x=d=>L+(d-d0)/DAY/(N-1)*(R-L),y=v=>B-v/TOT*(B-Tp);
const el=(t,a,txt)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(txt!=null)e.textContent=txt;svg.appendChild(e);return e};
function draw(){
  svg.innerHTML='';const st=getComputedStyle(document.documentElement),line=st.getPropertyValue('--line').trim()||'#ccc',fg=st.getPropertyValue('--fg').trim()||'#222';
  el('rect',{x:x(new Date(HOL[0]+'T00:00:00Z')),y:Tp,width:x(new Date(HOL[1]+'T00:00:00Z'))-x(new Date(HOL[0]+'T00:00:00Z'))+(R-L)/(N-1),height:B-Tp,fill:'#999','fill-opacity':.15});
  el('text',{x:x(new Date(HOL[0]+'T00:00:00Z'))+3,y:Tp+14},'หยุด');
  for(let v=0;v<=100;v+=20){el('line',{x1:L,x2:R,y1:y(v),y2:y(v),stroke:line});el('text',{x:L-8,y:y(v)+4,'text-anchor':'end'},v)}
  for(let i=0;i<N;i++){const d=days[i];if(d.getUTCDay()===1){el('line',{x1:x(d),x2:x(d),y1:B,y2:B+4,stroke:line});el('text',{x:x(d),y:B+17,'text-anchor':'middle','font-size':11},dm(d))}}
  // daily bars
  const mx=Math.max(2,...ad.map(d=>pd.filter(p=>p===iso(d)).length));
  ad.forEach(d=>{const n=pd.filter(p=>p===iso(d)).length;if(n){const h=n/mx*(BB-B-24);el('rect',{x:x(d)-3,y:BB-h,width:6,height:h,fill:'#2f6fd6',rx:1.5})}});
  el('line',{x1:L,x2:R,y1:BB,y2:BB,stroke:line});
  el('polyline',{points:days.map((d,i)=>x(d)+','+y(ref[i])).join(' '),fill:'none',stroke:'#7A8B99','stroke-width':2,'stroke-dasharray':'6 5'});
  el('polyline',{points:cu.map(([d,v])=>x(d)+','+y(v)).join(' '),fill:'none',stroke:'#1F8A4C','stroke-width':3});
  el('polyline',{points:ad.map(d=>x(d)+','+y(cnt(d))).join(' '),fill:'none',stroke:'#E8730C','stroke-width':3,'stroke-linejoin':'round'});
  [...new Set(pd)].forEach(s=>{const d=new Date(s+'T00:00:00Z');el('circle',{cx:x(d),cy:y(cnt(d)),r:3.2,fill:'#E8730C'})});
  el('line',{x1:x(asof),x2:x(asof),y1:Tp,y2:B,stroke:'#C2352B','stroke-dasharray':'4 4'});
  el('text',{x:x(asof)-5,y:Tp+12,'text-anchor':'end',fill:'#C2352B'},dm(asof));
  el('text',{x:x(asof)+6,y:y(act)-6,fill:'#E8730C','font-weight':700,'font-size':14},act);
  const fin=days[N-1];el('circle',{cx:x(fin),cy:y(100),r:5,fill:'#1F8A4C'});el('text',{x:x(fin)-8,y:y(100)-8,'text-anchor':'end',fill:'#1F8A4C','font-weight':700},dm(fin));
}
function stats(){
  const mon=add(dd,-(((dd.getUTCDay()+6)%7))),sun=add(mon,6),wk=pd.filter(p=>p>=iso(mon)&&p<=iso(sun)).length;
  let tgt=0;cu.forEach(([d,v])=>{if(d<=sun)tgt=v});const need=Math.max(0,Math.round(tgt)-act);
  const box=(k,v)=>'<div><span>'+k+'</span><strong>'+v+'</strong></div>';
  document.getElementById('grstats').innerHTML=box('เทแล้ว',act+'/100')+box('ต้องเท',cr.toFixed(2)+' ต้น/วัน')+box('สัปดาห์นี้ '+dm(mon)+'–'+dm(sun),wk+' ต้น')+box('ยังขาดถึง '+dm(sun),need+' ต้น')+box('% Delay',(()=>{const i=Math.round((asof-d0)/DAY);return (act-ref[i]).toFixed(1)+'%'})())+box('Day Delay',(()=>{const i=Math.round((asof-d0)/DAY),r=ref.findIndex(v=>v>=act-1e-9);return (act?i-r:i+1)+' วัน'})())+box('ข้อมูลถึง',dm(asof));
}
document.getElementById('grbtn').onclick=()=>{stats();draw();gr.hidden=false};
document.getElementById('grclose').onclick=()=>{gr.hidden=true};
gr.addEventListener('click',e=>{if(e.target===gr)gr.hidden=true});
addEventListener('keydown',e=>{if(e.key==='Escape')gr.hidden=true});
})();
</script>"""

BTN = '<button id="grbtn" class="tg on">กราฟ</button>'


def getD(s):
    i = s.index('const D =') + len('const D ='); i += len(s[i:]) - len(s[i:].lstrip())
    D, e = json.JSONDecoder().raw_decode(s[i:]); return D, i, i + e


def patch(fn):
    s = open(fn).read()
    D, i, j = getD(s)
    D['pours'] = dict(sorted(PJ['pours'].items(), key=lambda kv: (kv[1], int(kv[0][2:]))))
    D['asof'] = PJ['asof']
    sep = (', ', ': ') if '": ' in s[i:i + 300] else (',', ':')
    s = s[:i] + json.dumps(D, ensure_ascii=False, separators=sep) + s[j:]
    s = re.sub(r'<!--chart-->.*?<!--/chart-->', '', s, flags=re.S)
    s = s.replace(BTN, '')
    s = s.replace('<button id="pgbtn" class="tg on">Progress สี</button>', '<button id="pgbtn" class="tg on">Progress สี</button>' + BTN, 1)
    k = s.index('</style>') + len('</style>'); s = s[:k] + '<!--chart--><style>' + CSS + '</style><!--/chart-->' + s[k:]
    k = s.index('<div id="info"'); s = s[:k] + '<!--chart-->' + HTML + '<!--/chart-->\n  ' + s[k:]
    k = s.rindex('</body>'); s = s[:k] + '<!--chart-->' + JS + '<!--/chart-->\n' + s[k:]
    assert BTN in s
    open(fn, 'w').write(s); print('chart patched', fn, len(D['pours']), 'pours, asof', D['asof'])


if __name__ == '__main__':
    for f in sys.argv[1:]: patch(f)
