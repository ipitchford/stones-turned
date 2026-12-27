"""M12 step 2: changes in published cost and end date; out-of-sample test; forecast."""
import json, os, numpy as np, pandas as pd
d=pd.read_csv(os.environ.get('M12_PANEL','models/M12/results/panel.csv'),parse_dates=['start','end']); rng=np.random.default_rng(20261223)
dep=d.groupby('pid').dept.first().str.lower().fillna('')
def grp(p,g):
    if g=='infrastructure' or g=='military': return g
    if g=='unknown':
        x=dep.get(p,''); 
        if any(s in x for s in ('transport','dft','decc','energy')): return 'infrastructure'
        if any(s in x for s in ('defence','mod')): return 'military'
    return 'other'
d['G']=[grp(p,g) for p,g in zip(d.pid,d.grp)]; d['ey']=(d.end-pd.Timestamp('2000-01-01')).dt.days/365.25
def pairs():
    a=d.merge(d,on='pid',suffixes=('0','1')); a=a[a.t1>a.t0]; a['gap']=a.t1-a.t0; a['k']=np.floor(a.gap+.5+1e-6).astype(int)
    a['c']=np.where((a.v1<2026)&a.wlc0.notna()&a.wlc1.notna(),np.log(a.wlc1/a.wlc0),np.nan); a['big']=a.c.abs()>np.log(10); a['cc']=a.c.where(~a.big); a['s']=a.ey1-a.ey0; a['far']=a.s.abs()>30; a.loc[a.far,'s']=np.nan
    return a[['pid','G0','v0','v1','gap','k','c','cc','big','s','far','wlc0','wlc1','name0','ey0','t0']].rename(columns={'G0':'G'})
A=pairs()
def bootci(x,f,B=1999):   # x: frame with pid
    ids=x.pid.unique(); I={p:g for p,g in x.groupby('pid').indices.items()}; v=[]
    for _ in range(B): v.append(f(x.iloc[np.concatenate([I[p] for p in rng.choice(ids,len(ids))])]))
    return [float(q) for q in np.nanpercentile(v,[2.5,97.5])]
def desc(x,B=799):
    y=x.dropna(subset=['cc']); w=lambda z:100*((z.wlc1.sum()/z.wlc0.sum())-1); s=x.dropna(subset=['s']); r={}
    if len(y)>9: r|=dict(n=len(y),projects=int(y.pid.nunique()),dropped=int(x.big.sum()),mean_pct=float(100*(np.exp(y.cc).mean()-1)),median_pct=float(100*(np.exp(y.cc.median())-1)),q={q:float(100*(np.exp(y.cc.quantile(q/100))-1)) for q in (10,25,75,90)},up10=float(100*(y.cc>np.log(1.1)).mean()),weighted_pct=float(w(y)),median_ci=bootci(y,lambda z:100*(np.exp(z.cc.median())-1),B),mean_ci=bootci(y,lambda z:100*(np.exp(z.cc).mean()-1),B),weighted_ci=bootci(y,w,B),up10_ci=bootci(y,lambda z:100*(z.cc>np.log(1.1)).mean(),B))
    if len(s)>9: r|=dict(n_s=len(s),slip_mean=float(s.s.mean()),slip_median=float(s.s.median()),slip_q={q:float(s.s.quantile(q/100)) for q in (10,25,75,90)},late=float(100*(s.s>.08).mean()),late1y=float(100*(s.s>=1).mean()),slip_mean_ci=bootci(s,lambda z:z.s.mean(),B),late_ci=bootci(s,lambda z:100*(z.s>.08).mean(),B))
    return r
def pin(y,q,t): e=y-q; return np.maximum(t*e,(t-1)*e)
def oos(col,k=3,v0=2019,v1=2022):
    tr=A[(A.k==k)&(A.v1<=v0)].dropna(subset=[col]); te=A[(A.v0==v0)&(A.v1==v1)].dropna(subset=[col]); T=np.arange(.05,.96,.05); r={'n_train':len(tr),'n_test':len(te)}
    Q=te.G.map(lambda g: tuple(np.quantile(tr[tr.G==g][col] if (tr.G==g).sum()>=20 else tr[col],T))); Q=np.array(Q.tolist()); y=te[col].to_numpy(); ix=lambda p:int(round(p*20))-1
    r['cover50']=float(((y>=Q[:,ix(.25)])&(y<=Q[:,ix(.75)])).mean()*100); r['cover80']=float(((y>=Q[:,ix(.10)])&(y<=Q[:,ix(.90)])).mean()*100); r['median_error']=float(np.median(y-Q[:,ix(.5)])); r['pinball']=float(np.mean([pin(y,Q[:,i],t) for i,t in enumerate(T)])); r['pinball_nochange']=float(np.mean([pin(y,0*y,t) for t in T])); r['pass']=bool(abs(r['cover50']-50)<=10 and abs(r['cover80']-80)<=10 and r['pinball']<r['pinball_nochange']); return r
if __name__=='__main__':
    res={'desc':{}}
    for G in ('all','infrastructure','military','other'):
        for k in (1,3,5):
            x=A[(A.k==k)&((A.G==G)|(G=='all'))]; r=desc(x,B=399); res['desc'][f'{G}|{k}']=r
            if 'n' in r: print(f"{G:15s}k={k} cost n={r['n']}/{r['projects']} median {r['median_pct']:.1f}% [{r['median_ci'][0]:.1f},{r['median_ci'][1]:.1f}] mean {r['mean_pct']:.1f}% [{r['mean_ci'][0]:.1f},{r['mean_ci'][1]:.1f}] weighted {r['weighted_pct']:.1f}% [{r['weighted_ci'][0]:.1f},{r['weighted_ci'][1]:.1f}] up>10%: {r['up10']:.0f}% p90 {r['q'][90]:.0f}% dropped {r['dropped']} | slip n={r.get('n_s')} median {r.get('slip_median',np.nan):.2f} mean {r.get('slip_mean',np.nan):.2f} later {r.get('late',np.nan):.0f}% 1y+ {r.get('late1y',np.nan):.0f}%")
    res['oos_cost']=oos('cc'); res['oos_slip']=oos('s'); print('OOS cost',res['oos_cost']); print('OOS slip',res['oos_slip'])
    json.dump(res,open('models/M12/results/main.json','w'),indent=1)
