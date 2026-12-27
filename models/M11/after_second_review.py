"""M11, added after the second review (Fable 5.2, 2026-12-23): what 'money that would have moved' would be if the same awards had been handed out at random, or matched as well as they could be; the same 38 areas on both formulas; a scale that tapers only near the line."""
import sys, json, io, contextlib, numpy as np, pandas as pd
sys.path.insert(0,'models/M10'); sys.path.insert(0,'models/M11')
with contextlib.redirect_stdout(io.StringIO()): import estimate as E
rng=np.random.default_rng(20261223); f=E.f; f=f[f.code!='E06000053'] if (f.code=='E06000053').any() else f; y,p=f.amt.to_numpy(float),f['pop'].to_numpy(float); F={'equal':p,'category1':p*(f['cat']==1).to_numpy(),'gdp':(f['pop']*E.sh(f.gdp)).fillna(0).to_numpy(float)}; mv=E.moved; R={'councils':len(f),'winners':int((y>0).sum())}
def best(a,t):      # give each award in turn, largest first, to the council furthest below its formula share, one award each; then try swaps
    t=t/t.sum()*a.sum(); o=np.sort(a)[::-1]; x=np.zeros(len(a)); i=np.argsort(-t); x[i]=o; return x
for k,t in F.items():
    q=np.array([mv(rng.permutation(y),t) for _ in range(4000)]); R[k]=dict(actual=mv(y,t),random=float(q.mean()),random_lo=float(np.percentile(q,2.5)),random_hi=float(np.percentile(q,97.5)),best=mv(best(y,t),t))
R['winners_equal_per_head']=mv(p*(y>0),p); R['nothing_under_gdp_formula_pct']=float(100*np.mean(F['gdp']==0))
k_=dict(zip(E.L.c,E.L.k)); lep=f.now.map(k_).to_numpy(); G=pd.DataFrame({'lep':lep,'amt':y,'pop':p}).groupby('lep').sum(); P14,e14=E.P['2014'],E.e; g=lambda yr:(E.P[yr]*(E.ukph[yr]-E.lvl[yr]).clip(lower=0)).reindex(G.index); assert not g('2019').isna().any()
R['areas38']={'equal':mv(G.amt,G['pop']),'gdp_2019':mv(G.amt,g('2019')),'gdp_2014':mv(G.amt,g('2014')),'local_growth_fund_gdp':E.R['lgf']['moved_pct']['population x shortfall in GDP per head'],'local_growth_fund_equal':E.R['lgf']['moved_pct']['equal per head']}; z=[]
for _ in range(4000): h=pd.DataFrame({'lep':lep,'amt':rng.permutation(y)}).groupby('lep').amt.sum().reindex(G.index); z.append(mv(h,G['pop']))
R['areas38']['equal_random']=float(np.mean(z)); R['areas38']['equal_random_ci']=[float(v) for v in np.percentile(z,[2.5,97.5])]
def taper(rel,b):
    r5=rel[E.ys].T.rolling(5).mean().T; a=E.pt*((1-r5)/b).clip(0,1); a=(a/a.sum()).dropna(axis=1); c=a[[q for q in a.columns if int(q)>=2003]].diff(axis=1).iloc[:,1:].abs(); return dict(moved_a_year=float(50*c.sum().mean()),largest_one_area=float(100*c.max().max()))
R['taper']={lab:{str(int(100*b)):taper(rel,b) for b in(.05,.1)} for lab,rel in(('constant',E.rel),('current',E.reln))}; R['same_years_2003']={lab:{k:v for k,v in E.R['design_both'][q].items() if k!='crossings'} for lab,q in(('constant','constant prices'),('current','current prices'))}
print(json.dumps(R,indent=0)); json.dump(R,open('models/M11/results/second_review.json','w'),indent=1)
