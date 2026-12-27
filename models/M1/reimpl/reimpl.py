import numpy as np, pandas as pd, sys
import pathlib; D = str(pathlib.Path(__file__).resolve().parents[3] / 'data/m1') + '/'  # repository-relative
p=pd.read_csv(D+'panel.csv'); t=pd.read_csv(D+'treatment.csv')
p=p[~p.lad_name.str.contains('Scilly')]
gmap=t.set_index('lad_code').treatment_year.to_dict()
camap=t.set_index('lad_code').ca_name.to_dict()

def prep(col,y0,y1):
    w=p.pivot(index='lad_code',columns='year',values=col)
    w=w[list(range(y0,y1+1))]
    if col=='gva_per_hour_nominal': w=np.log(w)
    assert not w.isna().any().any()
    G=np.array([gmap.get(c,np.inf) for c in w.index],float)
    G[G>y1]=np.inf   # treated after last data year -> never treated
    cl=np.array([camap.get(c,'ctl_'+c) if G[i]<np.inf or c in camap and gmap[c]<=y1 else 'ctl_'+c for i,c in enumerate(w.index)])
    return w.values,np.array(list(w.columns)),G,cl

def att_gt(Y,yrs,G,wt,base_lag,tmin,tmax):
    out={}
    for g in sorted(set(G[np.isfinite(G)])):
        b=int(g-base_lag)
        if b<yrs[0]: continue
        tr=(G==g)&(wt>0)
        if tr.sum()==0: continue
        wg=wt[tr].sum()
        for tt in yrs:
            if tt==b or tt-g<tmin or tt-g>tmax: continue
            ctl=(G>max(tt,b))&(G!=g)&(wt>0)
            if ctl.sum()==0: continue
            d=Y[:,list(yrs).index(tt)]-Y[:,list(yrs).index(b)]
            a=np.average(d[tr],weights=wt[tr])-np.average(d[ctl],weights=wt[ctl])
            out[(int(g),int(tt))]=(a,wg)
    return out

def aggs(out,emin=-8,emax=7):
    r={}
    pairs=[(g,tt,a,w) for (g,tt),(a,w) in out.items()]
    def wavg(sel):
        s=[(a,w) for g,tt,a,w in pairs if sel(tt-g)]
        return np.nan if not s else sum(a*w for a,w in s)/sum(w for a,w in s)
    r['simple']=wavg(lambda e:e>=0)
    r['full']=wavg(lambda e:e>=2)
    for e in range(emin,emax+1): r[e]=wavg(lambda x,e=e:x==e)
    return r

def est(Y,yrs,G,wt,lag): return aggs(att_gt(Y,yrs,G,wt,lag,-8,7))

def boot(Y,yrs,G,cl,lag,B,seed):
    rng=np.random.default_rng(seed)
    tcl=sorted(set(cl[np.isfinite(G)])); ccl=sorted(set(cl[~np.isfinite(G)]))
    idx={c:np.where(cl==c)[0] for c in tcl+ccl}
    res=[]
    for b in range(B):
        wt=np.zeros(len(G))
        for c in rng.choice(tcl,len(tcl)): wt[idx[c]]+=1
        for c in rng.choice(ccl,len(ccl)): wt[idx[c]]+=1
        res.append(est(Y,yrs,G,wt,lag))
    return res

def run(name,col,y0,y1,lag,B=499,seed=20261220):
    Y,yrs,G,cl=prep(col,y0,y1)
    n1=np.isfinite(G).sum(); print(name,'units',len(G),'treated',n1,'clusters',len(set(cl[np.isfinite(G)])),'cohorts',{int(g):int((G==g).sum()) for g in set(G[np.isfinite(G)])})
    pt=est(Y,yrs,G,np.ones(len(G)),lag)
    bs=boot(Y,yrs,G,cl,lag,B,seed)
    rows=[]
    for k in pt:
        v=np.array([r.get(k,np.nan) for r in bs]);v=v[~np.isnan(v)]
        if len(v)==0: rows.append((k,pt[k],np.nan,np.nan,np.nan,0)); continue
        rows.append((k,pt[k],v.std(ddof=1) if len(v)>1 else np.nan,*np.percentile(v,[2.5,97.5]),len(v)))
    df=pd.DataFrame(rows,columns=['est','coef','boot_se','lo95','hi95','nboot'])
    print(df.to_string(float_format=lambda x:f'{x:.4f}'));return df
if __name__=='__main__':
    a=run('PRIMARY log GVA/hr, base g-3','gva_per_hour_nominal',2006,2024,3)
    b=run('SECONDARY employment, base g-1','emp_rate_16_64',2004,2025,1)
    a.to_csv('primary.csv',index=False);b.to_csv('employment.csv',index=False)
