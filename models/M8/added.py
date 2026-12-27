"""M8, added after the backtest failed: (1) how far population followed homes; (2) scenarios under that rule; (3) only part of an area productivity lead passes to people who move there (IFS 2022: the 10-90 pay gap of 21% falls to 6% for the same workers, so about 0.3; range 0.1 to 0.5)."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M8'); import model as M, statsmodels.api as sm
X=M.data(); D=M.agg(X,2024,2025); S,_,_=M.scen(X,D); R={}
def ch(a,b): p,q=M.agg(X,a),M.agg(X,b); return pd.DataFrame({'l':np.log(q.L/p.L),'h':np.log(q.H/p.H),'w':np.log(q.W/p.W),'s':p.L/p.L.sum()})
for a,b in ((2004,2024),(2004,2014),(2014,2024)):
    c=ch(a,b); m=sm.WLS(c.l,sm.add_constant(c[['h','w']]),weights=c.s).fit(cov_type='HC3'); R[f'{a}-{b}']={k:[float(m.params[k]),*map(float,m.conf_int().loc[k])] for k in ('h','w')}|{'r2':float(m.rsquared)}; print(a,b,{k:np.round(v,2).tolist() if isinstance(v,list) else round(v,2) for k,v in R[f'{a}-{b}'].items()})
c1,c2=ch(2004,2014),ch(2014,2024); m=sm.WLS(c1.l,sm.add_constant(c1.h),weights=c1.s).fit(); n=lambda c:np.log((c.s*np.exp(c.l)).sum()); k=m.params['h']; pr=k*c2.h; pr=pr-np.log((c2.s*np.exp(pr)).sum())+n(c2); e=lambda q:float(np.sqrt((c2.s*(c2.l-q)**2).sum())*100); R['oos']={'slope_2004_14':float(k),'rmse':e(pr),'uniform':e(n(c2)),'one_for_one':e(c2.h-np.log((c2.s*np.exp(c2.h)).sum())+n(c2))}; print('fitted 2004-14, tested 2014-24',R['oos'])
s=(D.L/D.L.sum()).to_numpy(); W=(D.W/(D.Y.sum()/D.J.sum())).to_numpy(); y=(D.Y/D.Y.sum()).to_numpy(); GV=float(D.Y.sum()/1e9); rng=np.random.default_rng(9)
def out(H,k,pi,e):
    # newcomers work at the national rate: an area's jobs per resident is mostly commuting and is not passed on
    l=k*np.log(H/D.H.to_numpy()); l=l-np.log((s*np.exp(l)).sum()); g=np.exp(l)-1
    return (s*g*W**pi).sum() + (y*(np.exp(e*l)-1)).sum()
dr=[(rng.uniform(.6,1.2),rng.uniform(.1,.5),rng.uniform(.02,.06)-rng.uniform(0,.13)) for _ in range(4000)]
for q in S:
    f=lambda a:100*(out(S[q],*a)-out(S['past'],*a)); v=[f(a) for a in dr]; R[q]={'central':f((.9,.3,-.01)),'lo':float(np.percentile(v,5)),'hi':float(np.percentile(v,95)),'full_premium':f((.9,1.,-.01)),'bn':f((.9,.3,-.01))/100*GV,'bn_lo':float(np.percentile(v,5))/100*GV,'bn_hi':float(np.percentile(v,95))/100*GV}; R[q]['moved_pct']=float(100*(s*np.clip(.9*np.log(S[q]/S['past']),0,None)).sum()); print(q,{a:round(float(b),3) for a,b in R[q].items()})
R['gva_bn']=GV; json.dump(R,open('models/M8/results/added.json','w'),indent=1)
