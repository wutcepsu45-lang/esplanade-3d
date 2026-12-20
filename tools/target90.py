import os
T = os.path.dirname(os.path.abspath(__file__)); OUTD = os.environ.get('OUT_DIR', os.path.join(T, 'out')); os.makedirs(OUTD, exist_ok=True)
import datetime as dt, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as md
plt.rcParams['font.family']=['Loma','DejaVu Sans']
import json
PJ=json.load(open(os.path.join(T,'pours.json'))); ASOF=dt.date.fromisoformat(PJ['asof'])
TOT=100; DD=ASOF+dt.timedelta(1); CU0=dt.date(2026,11,15); CUF=CU0+dt.timedelta(89)
HOL=(dt.date(2026,12,29),dt.date(2027,1,3)); RAMP=(dt.date(2027,1,4),dt.date(2027,1,10))
cap=lambda d:0 if HOL[0]<=d<=HOL[1] else (0.5 if RAMP[0]<=d<=RAMP[1] else 1)
pours=sorted(dt.date.fromisoformat(v) for v in PJ['pours'].values())
act=len(pours)
days=[CU0+dt.timedelta(i) for i in range(90)]
# reference 90-day target (with holiday/ramp)
E90=sum(cap(d) for d in days); R90=TOT/E90
ref={};c=0
for d in days: c+=R90*cap(d); ref[d]=c
# catch-up from data date
wd=[d for d in days if d>=DD]; EF=sum(cap(d) for d in wd); CR=(TOT-act)/EF
cu={DD-dt.timedelta(1):act};c=act
for d in wd: c+=CR*cap(d); cu[d]=c
ad=[d for d in days if d<DD]; ac=[sum(1 for p in pours if p<=d) for d in ad]
fig=plt.figure(figsize=(16.54,11.69)); ax=fig.add_axes([0.06,0.40,0.72,0.48])
ax.plot(list(ref),list(ref.values()),color='#7A8B99',lw=2,ls='--',label='แผนงาน 90 วัน (เดิม)')
ax.plot(list(cu),list(cu.values()),color='#1F8A4C',lw=3.5,label='แผนงานเร่งรัด')
ax.plot(ad,ac,color='#E8730C',lw=3.5,label='Actual')
_pd=sorted(set(pours)); ax.scatter(_pd,[sum(1 for p in pours if p<=d) for d in _pd],color='#E8730C',s=20,zorder=5)
ax.axvline(DD,color='#C2352B',ls='--',lw=1.3); ax.text(DD,103,f'{ASOF:%d/%m} ',color='#C2352B',fontsize=12,ha='right')
ax.axvspan(HOL[0],HOL[1]+dt.timedelta(1),color='#999',alpha=.12); ax.text(HOL[0],3,' หยุด',fontsize=11,color='#666')

refdd=ref[DD-dt.timedelta(1)]
ax.annotate(f'{act}',(DD-dt.timedelta(1),act),xytext=(-22,6),textcoords='offset points',fontsize=13,color='#E8730C',weight='bold')
ax.scatter([CUF],[100],color='#1F8A4C',s=60,zorder=6); ax.annotate(f'{CUF:%d/%m}',(CUF,100),xytext=(-8,8),textcoords='offset points',fontsize=13,color='#1F8A4C',weight='bold',ha='right')
ax.set_xlim(CU0-dt.timedelta(1),CUF+dt.timedelta(2)); ax.set_ylim(0,110); ax.set_ylabel('ต้นสะสม',fontsize=13)
ax.xaxis.set_major_locator(md.WeekdayLocator(byweekday=0)); ax.xaxis.set_major_formatter(md.DateFormatter('%d/%m'))
ax.grid(True,alpha=.35); ax.legend(loc='upper left',fontsize=13,framealpha=.95)
fig.text(0.06,0.955,'แผนเร่งรัด 90 วัน : Curtain Pile Wall Esplanade',fontsize=24,weight='bold',color='#17607F')
fig.text(0.06,0.925,'15/11/2026 – 12/02/2027 · 100 ต้น',fontsize=13,color='#444')
# delay vs original 90-day plan
def dly(acum,at):
    pct=acum-ref[at]  # 100 piles total -> piles == %
    reach=next((d for d in days if ref[d]>=acum-1e-9),days[0])
    return pct,(at-reach).days if acum>0 else (at-days[0]).days+1
PCT,DLY=dly(act,ASOF)
# summary
gap=act-refdd
txt=(f"ณ {ASOF:%d/%m/%Y}\n\nแผนงาน 90 วัน  {TOT} ต้น\nทำได้  {act} ต้น\nขาด  {TOT-act} ต้น\n\nแผนงาน {ref[ASOF]:.1f}%  ทำได้ {act}%\n% Delay  {PCT:+.1f}%\nDay Delay  {DLY} วัน\n\nเสร็จ  {CUF:%d/%m/%Y}\nต้องเท {CR:.2f} ต้น/วัน\n≈ {CR*7:.0f} ต้น/สัปดาห์\n\nหยุด 29/12–03/01")
fig.text(0.81,0.88,txt,fontsize=13,va='top',linespacing=1.3,bbox=dict(boxstyle='round,pad=0.7',fc='white',ec='#1F8A4C',lw=1.5))
# weekly table (Mon-based) covering 15/11..12/02
W0=CU0-dt.timedelta(CU0.weekday()); wks=[];d=W0
while d<=CUF: wks.append(d); d+=dt.timedelta(7)
cols=[];prevcu=None
for w in wks:
    e=w+dt.timedelta(6); rng=[x for x in days if w<=x<=e]
    rcum=ref[rng[-1]]
    if e>=DD-dt.timedelta(1):
        cuc=round(cu.get(min(e,CUF),0)); start=round(cu[max(w-dt.timedelta(1),DD-dt.timedelta(1))]) if w>DD-dt.timedelta(1) else act
        if w<=DD-dt.timedelta(1)<=e: start=act
        tw=str(cuc-start) if w>=DD-dt.timedelta(6) else ''; tc=str(cuc)
    else: tw=tc=''
    if w<DD:
        aw=sum(1 for p in pours if w<=p<=e); acum=sum(1 for p in pours if p<=e); a1,a2=str(aw),str(acum)
        at=e if e<DD else DD-dt.timedelta(1)
        diff=f'{acum-ref[at]:+.0f}'; pc,dy=dly(acum,at); pdl=f'{pc:+.1f}%'; ddl=str(dy)
    else: a1=a2=diff=pdl=ddl=''
    cols.append([f"{w:%d/%m}\n–{e:%d/%m}",f'{rcum:.0f}',tw,tc,a1,a2,diff,pdl,ddl])
labels=['สัปดาห์','แผนงาน 90 วัน สะสม','แผนงานเร่งรัด /สัปดาห์','แผนงานเร่งรัด สะสม','Actual /สัปดาห์','Actual สะสม','ขาด/เกิน (เทียบแผนงาน 90 วัน)','% Delay','Day Delay (วัน)']
tx=fig.add_axes([0.06,0.02,0.88,0.31]); tx.axis('off')
cell=[[lab]+[c[r] for c in cols] for r,lab in enumerate(labels)]
t=tx.table(cellText=cell[1:],colLabels=cell[0],loc='upper left',cellLoc='center',colWidths=[0.17]+[0.83/len(cols)]*len(cols))
t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1,1.65)
cw=f"{DD-dt.timedelta(DD.weekday()):%d/%m}"
for (r,cc),c in t.get_celld().items():
    if r==0: c.set_facecolor('#DCEBF2'); c.set_height(c.get_height()*1.5); c.set_text_props(weight='bold')
    if cc==0: c.set_text_props(weight='bold',ha='left'); c.set_facecolor('#DCEBF2' if r==0 else '#EEF2F4')
    if r in (2,3) and cc>0: c.set_text_props(color='#1F8A4C',weight='bold')
    if r in (4,5) and cc>0: c.set_text_props(color='#C05A00',weight='bold')
    if r in (6,7) and cc>0 and c.get_text().get_text().startswith('-'): c.set_text_props(color='#C2352B',weight='bold')
    if r==8 and cc>0 and c.get_text().get_text() not in ('','0'): c.set_text_props(color='#C2352B',weight='bold')
    if r==0 and cc>0 and cols[cc-1][0].startswith(cw): c.set_facecolor('#F6C9C4')
for e in ('png','pdf'): fig.savefig(os.path.join(OUTD,f'Esplanade_PileWall_Target90_Subcon_{ASOF:%d%m%y}.{e}'),dpi=170 if e=='png' else None)
print(R90,refdd,CR,[c[2] for c in cols],[c[3] for c in cols])
