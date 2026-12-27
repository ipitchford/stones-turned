"""M12 step 3: cost of a year's delay (pre-registered item 4); largest-project check and data-error check (added after the results)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M12'); from estimate import *
o={}
for nm,x in {'all k=3':A[A.k==3],'infrastructure k=3':A[(A.k==3)&(A.G=='infrastructure')]}.items():
    y=x.dropna(subset=['cc']); w=lambda z:100*(z.wlc1.sum()/z.wlc0.sum()-1); hs=y.name0.str.contains('High Speed|HS2',case=False)
    top=y.groupby('pid').wlc0.max().nlargest(5).index; o[nm]={'weighted':w(y),'without_hs2':w(y[~hs]),'without_hs2_ci':bootci(y[~hs],w,499),'without_5_largest':w(y[~y.pid.isin(top)]),'hs2_pairs':int(hs.sum()),'largest':[y[y.pid==p].name0.iloc[0] for p in top]}
    z=x.dropna(subset=['c']); o[nm]['with_dropped_changes_median_pct']=float(100*(np.exp(z.c.median())-1)); o[nm]['n_dropped']=int(z.big.sum()); print(nm,{k:(round(v,1) if isinstance(v,float) else v) for k,v in o[nm].items()})
b=d[(d.v==2026)&(d.G=='infrastructure')]; bb=b.dropna(subset=['ben']); o['delay']={'infra_projects_2026':len(b),'with_benefits':len(bb),'benefits_bn':float(bb.ben.sum()/1e3),'loss_one_year_pct':100*(1-1/1.035),'loss_bn':float(bb.ben.sum()/1e3*(1-1/1.035)),'top':bb.nlargest(6,'ben')[['name','ben','wlc']].values.tolist()}; print(o['delay'])
# ---- added after review, 2026-12-23
# (1) benefits that can be treated as present values: two programmes say theirs are not discounted, and two entries are far above the figure in their own notes, which is used instead
nd=bb.name.str.contains('NEW HOSPITAL PROGRAMME|Smart Metering',case=False); fixb={'Drive 35':2397.4,'AUTOMOTIVE TRANSFORMATION FUND':1427.4}; b2=bb[~nd].copy(); assert nd.sum()==2
for k,v in fixb.items(): m=b2.name.str.contains(k,case=False); assert m.sum()==1,(k,m.sum()); b2.loc[m,'ben']=v
o['delay_checked']={'projects':len(b2),'benefits_bn':float(b2.ben.sum()/1e3),'loss_bn':float(b2.ben.sum()/1e3*(1-1/1.035)),'left_out_bn':float(bb.ben[nd].sum()/1e3)}; print(o['delay_checked'])
# (2) general prices over the same periods (implied GDP deflator, ONS; the 2023-24 rate is carried on after mid-2024)
import re
f='data/raw/ons_gdp_lad/regionalgrossdomesticproductgdplocalauthorities.xlsx'
def tab(t): q=pd.read_excel(f,sheet_name=t,header=1); q.columns=[str(c).strip()[:4] if re.match(r'\d{4}',str(c).strip()) else str(c).strip() for c in q.columns]; q=q.set_index([c for c in q.columns if 'code' in c.lower()][0]); return q.loc[q.index.astype(str).str.match(r'(E0[6-9]|W06|S12|N09)'),[str(y) for y in range(2010,2025)]].apply(pd.to_numeric,errors='coerce')
P_,N_,Q_=tab('Table 6'),tab('Table 7'),tab('Table 11'); de=np.log((P_*N_).sum()/(P_*Q_).sum()).to_numpy(); yy=np.arange(2010,2025)+.5; g=de[-1]-de[-2]; ld=lambda t:np.where(t<=yy[-1],np.interp(t,yy,de),de[-1]+g*(t-yy[-1]))
I3=A[(A.k==3)&(A.G=='infrastructure')].copy(); I3['dl']=ld(I3.t0+I3.gap)-ld(I3.t0); y=I3.dropna(subset=['cc']).copy(); y['r1']=y.wlc1/np.exp(y.dl); wr=lambda z:100*(z.r1.sum()/z.wlc0.sum()-1)
o['real']={'prices_pct':float(100*((y.wlc0*np.exp(y.dl)).sum()/y.wlc0.sum()-1)),'weighted':wr(y),'weighted_ci':bootci(y,wr,999),'median':float(100*(np.exp((y.cc-y.dl).median())-1))}; print(o['real'])
# (3) delay: median and share that did not move; (4) with the two rises of more than tenfold
s_=I3.dropna(subset=['s']); o['slip']={'n':len(s_),'mean':float(s_.s.mean()),'mean_ci':bootci(s_,lambda z:z.s.mean(),999),'median':float(s_.s.median()),'median_ci':bootci(s_,lambda z:z.s.median(),999),'later_pct':float(100*(s_.s>.08).mean()),'unmoved_pct':float(100*(s_.s.abs()<=.08).mean())}; z=I3.dropna(subset=['c']); o['with_dropped']={'weighted':float(100*(z.wlc1.sum()/z.wlc0.sum()-1)),'names':z[z.big][['name0','v0','v1','wlc0','wlc1']].astype(str).values.tolist()}; print(o['slip'],o['with_dropped'])
e=d[(d.v==2026)]; print('2026 release: projects',len(e),'cost total £bn',round(e.wlc.sum()/1e3,1),'infra cost £bn',round(b.wlc.sum()/1e3,1)); json.dump(o,open('models/M12/results/added.json','w'),indent=1,default=str)
