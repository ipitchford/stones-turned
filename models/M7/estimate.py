"""M7 step 3: Callaway-Sant'Anna group-time effects, not-yet-treated controls, base year g-3."""
import sys, json, numpy as np, pandas as pd
YRS=np.arange(2001,2026); INF=9999
def wide(X,y,w=None):
    P=X.pivot(index='code',columns='fy',values=y).reindex(columns=YRS); return P
def es(Y,g,W,ant=2,minc=10,mincoh=3,late=None):
    """event-study effects. Y: units x years, g: adoption year (INF never), W: unit weights (multiplicity x weight)."""
    out={}
    for c in np.unique(g[g<INF]):
        T=(g==c); b=c-ant-1
        if b<YRS[0] or (T&(W>0)).sum()==0: continue
        yb=Y[:,b-YRS[0]]
        for t in YRS:
            if t==b: continue
            C=(g>max(t,b)+(ant if late is None else late))&~T
            d=Y[:,t-YRS[0]]-yb; ok=~np.isnan(d); a=T&ok; k=C&ok
            if (W[k]>0).sum()<minc or W[a].sum()==0: continue
            out.setdefault(t-c,[]).append((np.average(d[a],weights=W[a])-np.average(d[k],weights=W[k]),W[a].sum()))
    return {e:np.average([v for v,_ in L],weights=[n for _,n in L]) for e,L in out.items()}
def summ(E):
    f=lambda r:np.mean([E[e] for e in r if e in E]) if any(e in E for e in r) else np.nan
    return {'head':f(range(0,6)),'long':f(range(3,8)),'pre':f(range(-8,-3))}
def drop_small(g,m=3):
    v,n=np.unique(g[g<INF],return_counts=True); return np.isin(g,v[n<m])
def run(Y,g,w=None,B=999,seed=20261223,**k):
    keep=~drop_small(g); Y,g=Y[keep],g[keep]; w=np.ones(len(g)) if w is None else w[keep]
    E=es(Y,g,w,**k); S=summ(E); rng=np.random.default_rng(seed); bs=[]; be=[]
    for _ in range(B):
        m=np.bincount(rng.integers(0,len(g),len(g)),minlength=len(g)); e=es(Y,g,w*m,**k); bs.append(summ(e)); be.append(e)
    r={'n_units':int(len(g)),'n_treated':int((g<INF).sum())}
    for q in S:
        d=np.array([b[q] for b in bs]); d=d[~np.isnan(d)]
        if len(d)<B/2: r[q]=dict(est=float(S[q]),lo=np.nan,hi=np.nan,se=np.nan,p=np.nan); continue      # window not observed
        se=d.std(ddof=1); lo,hi=np.percentile(d,[2.5,97.5]); pv=2*min((d<=0).mean(),(d>=0).mean()); r[q]=dict(est=float(S[q]),lo=float(lo),hi=float(hi),se=float(se),p=float(max(pv,1/B)))
    r['event']={int(e):dict(est=float(v),lo=float(np.nanpercentile([b.get(e,np.nan) for b in be],2.5)),hi=float(np.nanpercentile([b.get(e,np.nan) for b in be],97.5))) for e,v in sorted(E.items()) if -8<=e<=10}
    pre=[e for e in range(-8,-3) if e in E]; 
    if len(pre)<2: r['pretrend_joint_p']=None; return r
    M=np.array([[b.get(e,np.nan) for e in pre] for b in be]); M=M[~np.isnan(M).any(1)]; v=np.array([E[e] for e in pre]); from scipy import stats
    if len(M)<B/2: r['pretrend_joint_p']=None; return r
    r['pretrend_joint_p']=float(stats.chi2.sf(v@np.linalg.pinv(np.cov(M.T))@v,len(pre))); return r
def simtest():
    rng=np.random.default_rng(1); n=320; g=rng.choice([2007,2009,2011,2013,2015,2017,2019,INF],n,p=[.15,.15,.2,.15,.1,.1,.1,.05]); Y=rng.normal(0,5,(n,1))+rng.normal(0,3,(n,25))+np.linspace(0,8,25)
    for i in range(n):
        if g[i]<INF: Y[i,YRS>=g[i]]+= -4
    r=run(Y,g,B=199); return r['head']
if __name__=='__main__':
    print('simulated truth -4.0 ->',{k:round(v,2) for k,v in simtest().items()})
    X=pd.read_csv('models/M7/results/panel.csv'); u=X.drop_duplicates('code').set_index('code'); res={}
    G=lambda P:u.g.reindex(P.index).fillna(INF).astype(int).to_numpy()
    for y in ['Y1','Y2','Y3','P1']:
        P=wide(X,y); r=run(P.to_numpy(float),G(P)); pm=X[(X.fy<X.g-2)&(X.fy>=X.g-7)][y].mean(); r['pre_mean']=float(pm); res[y]=r
        print(y,'pre-mean %.2f'%pm,{q:'%.2f [%.2f, %.2f] p=%.3f'%(r[q]['est'],r[q]['lo'],r[q]['hi'],r[q]['p']) for q in ('head','long','pre')},'joint pre p=%.3f'%r['pretrend_joint_p'])
        print('   ',{e:round(v['est'],2) for e,v in r['event'].items()})
    json.dump(res,open('models/M7/results/main.json','w'),indent=1)
