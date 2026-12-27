"""M12, added after the second review (Fable 5.2, 2026-12-23): the rise by period; the same results by project; delay net of the costs it puts off, without programmes that had already ended."""
import sys, json, io, contextlib, numpy as np, pandas as pd
sys.path.insert(0,'models/M12')
import os, shutil; keep=open('models/M12/results/added.json').read()
with contextlib.redirect_stdout(io.StringIO()): import added as Q
assert open('models/M12/results/added.json').read()==keep,'added.py no longer reproduces its results'
R={}; I=Q.I3; y=I.dropna(subset=['cc']); w=lambda z:float(100*(z.wlc1.sum()/z.wlc0.sum()-1)); t1=y.t0+y.gap; R['by_period']={'to_2019':{'n':int((t1<2020).sum()),'rise':w(y[t1<2020])},'later':{'n':int((t1>=2020).sum()),'rise':w(y[t1>=2020])},'all':w(y)}
g=y.groupby('pid').agg(a=('wlc0','sum'),b=('wlc1','sum')); r=100*(g.b/g.a-1); s=I.dropna(subset=['s']).groupby('pid').s.mean(); R['by_project']={'projects':len(g),'rose_pct':float(100*(r>0).mean()),'rose_over_tenth_pct':float(100*(r>10).mean()),'median_rise':float(r.median()),'delay_projects':len(s),'delay_mean':float(s.mean()),'delay_median':float(s.median())}
S=I.dropna(subset=['s']); R['delay']={'mean':float(S.s.mean()),'moves_over_ten_years':int((S.s.abs()>10).sum()),'mean_without_them':float(S.s[S.s.abs()<=10].mean())}
b=Q.b2.copy(); k=1-1/1.035; col=[c for c in b.columns if 'end' in c.lower() or c in('e','t1','fin')]; R['columns']=list(map(str,b.columns)); ended=b.name.str.contains('Nature for Climate|Flood and Coastal|FLOOD',case=False); R['ended']=b[ended][['name','ben','wlc']+col].astype(str).values.tolist(); live=b[~ended]
R['delay_cost']={'pct':100*k,'all':{'n':len(b),'benefits_bn':float(b.ben.sum()/1e3),'gross_bn':float(b.ben.sum()/1e3*k)},'live':{'n':len(live),'benefits_bn':float(live.ben.sum()/1e3),'gross_bn':float(live.ben.sum()/1e3*k),'with_cost':int(live.wlc.notna().sum()),'costs_bn':float(live.wlc.sum()/1e3),'costs_put_off_bn':float(live.wlc.sum()/1e3*k)}}
print(json.dumps(R,indent=0)); json.dump(R,open('models/M12/results/second_review.json','w'),indent=1)
