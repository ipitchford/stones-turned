"""M7 step 4: the seven fixed checks, plus two decompositions added after the results."""
import sys, json, os, numpy as np, pandas as pd
sys.path.insert(0,'models/M7'); from estimate import *
X=pd.read_csv('models/M7/results/panel.csv'); u=X.drop_duplicates('code').set_index('code'); EV=pd.read_csv('models/M7/results/plan_events.csv')
X['ref1k']=1000*X.rM/X.stock; X['dec1k']=1000*(X.gM+X.rM)/X.stock
gv=lambda P:u.g.reindex(P.index).fillna(INF).astype(int).to_numpy()
def job(a):
    name,y=a; Z=X.copy(); k={}; w=None
    if name=='2_region_demeaned':
        se=Z.region.isin(['London','South East','East of England']); Z[y]=Z[y]-Z.groupby([se,'fy'])[y].transform('mean')
    if name=='3_no_covid': Z.loc[Z.fy.isin([2020,2021]),y]=np.nan
    P=wide(Z,y); g=gv(P); Y=P.to_numpy(float).copy()
    if name=='1_late_controls': k={'late':5}     # adoption year >= t+6, 'at least six years later' (corrected 2026-12-23: 6 meant seven)
    if name.startswith('added_late_'): k={'late':int(name[-1])-1}     # comparison councils adopt at least this many years later (added after review, 2026-12-23)
    if name=='4_no_anticipation': k={'ant':0}
    if name=='5_post_nppf':          # adoption from 2012-13; earlier adopters leave the sample
        m=g>=2012; Y,g=Y[m],g[m]
    if name=='6_stock_weighted': w=Z.groupby('code').stock.mean().reindex(P.index); m=w.notna().to_numpy(); Y,g,w=Y[m],g[m],w[m].to_numpy()  # two authorities have no stock figure
    if name=='7_replacement_plan':
        full=EV.sort_values('fy').copy(); first=full.groupby('code').fy.first(); full['f']=full.code.map(first)
        part=full.row.str.contains('Partial|Single|Selective|Focussed|Alterations|Consequential|re-opened|Policy S1|part 1|Fast Track',case=False)
        s=full[(full.fy>=full.f+5)&~part].groupby('code').fy.min(); has=u.g.notna().reindex(P.index).to_numpy()
        g2=pd.Series(P.index).map(s).fillna(INF).astype(int).to_numpy(); fg=pd.Series(P.index).map(first).to_numpy(float)
        for i in range(len(g2)):      # only years after the first plan is in force
            if has[i]: Y[i,YRS<fg[i]]=np.nan
        Y,g=Y[has],g2[has]
    r=run(Y,g,w,B=299,**k); return name,y,r
def tryjob(a):
    try: return job(a)
    except Exception as e: return a[0],a[1],repr(e)
if __name__=='__main__':
    from multiprocessing import Pool
    N=['1_late_controls','2_region_demeaned','3_no_covid','4_no_anticipation','5_post_nppf','6_stock_weighted','7_replacement_plan']
    J=[(n,y) for n in N for y in ('Y1','Y2')]+[('added_refusals_per_1000','ref1k'),('added_decisions_per_1000','dec1k'),('added_late_4','Y1'),('added_late_5','Y1'),('5_post_nppf','P1'),('6_stock_weighted','P1')]
    with Pool(6) as p: R=p.map(tryjob,J,chunksize=1)
    out={}
    for n,y,r in R:
        if isinstance(r,str): print('FAILED',n,y,r); continue
        out[f'{n}|{y}']=r; print(f'{n:26s}{y:6s} head %.3f [%.3f, %.3f]  long %.3f [%.3f, %.3f]  pre %.3f [%.3f, %.3f]  treated %d'%(*[r[q][z] for q in ('head','long','pre') for z in ('est','lo','hi')],r['n_treated']))
    json.dump(out,open('models/M7/results/robust.json','w'),indent=1)
