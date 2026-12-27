"""M7, added after the second review (Fable 5.2, 2026-12-23). None of this was planned in advance.
(1) without London; (2) relative to each of the nine regions' own average each year; (3) the 3-year and 6-year comparison groups on the same councils and years, and the gap between them."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M7'); from estimate import *
from multiprocessing import Pool
X=pd.read_csv('models/M7/results/panel.csv'); u=X.drop_duplicates('code').set_index('code'); gv=lambda P:u.g.reindex(P.index).fillna(INF).astype(int).to_numpy()
def same_cells(Y,g,W,minc=10):
    o={}
    for c in np.unique(g[g<INF]):
        T=(g==c); b=c-3
        if b<YRS[0] or (T&(W>0)).sum()==0: continue
        for t in range(c,min(c+6,YRS[-1]+1)):
            d=Y[:,t-YRS[0]]-Y[:,b-YRS[0]]; ok=~np.isnan(d); a=T&ok; k3=(g>max(t,b)+2)&~T&ok; k6=(g>max(t,b)+5)&~T&ok
            if W[a].sum()==0 or (W[k6]>0).sum()<minc or (W[k3]>0).sum()<minc: continue
            m=np.average(d[a],weights=W[a]); o.setdefault(t-c,[]).append((m-np.average(d[k3],weights=W[k3]),m-np.average(d[k6],weights=W[k6]),W[a].sum()))
    f=lambda j:np.mean([np.average([v[j] for v in L],weights=[v[2] for v in L]) for L in o.values()]); return np.array([f(0),f(1),f(0)-f(1)])
def job(a):
    n,y=a; Z=X.copy()
    if n=='same_cells':
        P=wide(Z,y); g=gv(P); k=~drop_small(g); Y,g=P.to_numpy(float)[k],g[k]; e=same_cells(Y,g,np.ones(len(g))); rng=np.random.default_rng(7); bs=np.array([same_cells(Y,g,np.bincount(rng.integers(0,len(g),len(g)),minlength=len(g)).astype(float)) for _ in range(999)]); q=np.nanpercentile(bs,[2.5,97.5],axis=0); return n,y,{k:dict(est=float(e[i]),lo=float(q[0][i]),hi=float(q[1][i])) for i,k in enumerate(('three_years','six_years','gap'))}
    if n=='nine_regions': Z[y]=Z[y]-Z.groupby(['region','fy'])[y].transform('mean')
    P=wide(Z,y); g=gv(P); lon=P.index.str.startswith('E09'); m=~lon if n=='no_london' else np.ones(len(g),bool); r=run(P[m].to_numpy(float),g[m],B=999); return n,y,{q:r[q] for q in('head','pre')}|{'n':int(m.sum())}
if __name__=='__main__':
    with Pool(6) as p: R=p.map(job,[('no_london','Y1'),('no_london','Y2'),('nine_regions','Y1'),('nine_regions','Y2'),('same_cells','Y1'),('same_cells','Y2')],chunksize=1)
    out={f'{n}|{y}':r for n,y,r in R}; g=u.g.fillna(INF); L=u.index.str.startswith('E09'); out['london']={'boroughs':int(L.sum()),'adopted_2010_12':int((L&g.between(2010,2012)).sum())}
    for k,v in out.items(): print(k,{a:({b:round(c,3) for b,c in q.items()} if isinstance(q,dict) else q) for a,q in v.items()})
    json.dump(out,open('models/M7/results/second_review.json','w'),indent=1)
