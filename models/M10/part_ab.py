"""M10 parts A and B: dose-response of the Local Growth Fund, placebos, and the smallest effect that could have been seen."""
import json, re, numpy as np, pandas as pd, statsmodels.api as sm
f='data/raw/ons_gdp_lad/regionalgrossdomesticproductgdplocalauthorities.xlsx'
def tab(t): d=pd.read_excel(f,sheet_name=t,header=1); d.columns=[str(c).strip() for c in d.columns]; return d.set_index('LA code')[[str(y) for y in range(1998,2025)]].apply(pd.to_numeric,errors='coerce')
def deflator():
    """England's price level over the years when the fund was paid out (2015 to 2020), 2023 = 1. Awards are cash sums; GDP is in 2023 prices. Added 2026-12-23 after review."""
    n,q,p=tab('Table 7'),tab('Table 11'),tab('Table 6'); e=[c for c in n.index if str(c)[:3] in ('E06','E07','E08','E09')]; d=(n*p).loc[e].sum()/(q*p).loc[e].sum(); return float(d[[str(y) for y in range(2015,2021)]].mean()),d
def data():
    a=[x['attributes'] for x in json.load(open('data/raw/ons_lookup_lad_lep/lad23_lep23.json'))['features']]; lc=next(k for k in a[0] if re.match(r'LAD\d+CD',k)); ln=next(k for k in a[0] if re.match(r'LEP\d+NM1?$',k)); m={}
    for x in a: m.setdefault(x[lc],set()).add(x[ln])
    key=lambda s:re.sub(r'[^a-z]','',s.lower().replace('and','').replace('&',''))
    g=pd.read_csv('models/M10/results/lgf.csv'); g['tot']=g.r1+g.r2+g.r3; g['k']=g.lep.map(key); al={'derbyderbyshirenottinghamnottinghamshire':'dn','gloucestershire':'gfirst','gfirst':'gfirst','leicesterleicestershire':'leicesterleicestershire'}
    pop,gr=tab('Table 6'),tab('Table 10' if False else 'Table 11'); G=pop*gr/1e6   # real GDP, GBP m, 2023 money
    fix={'E08000038':'E08000016','E08000039':'E08000019'}; L=[]
    for c in G.index:
        if not str(c).startswith('E'): continue
        s=m.get(c) or m.get(fix.get(c,'')) or m.get({v:k for k,v in fix.items()}.get(c,'')); L.append((c,sorted(s)[0] if s else None,len(s) if s else 0))
    L=pd.DataFrame(L,columns=['c','lep','n']); L['k']=L.lep.map(lambda x:key(x) if isinstance(x,str) else None)
    ren={'buckinghamshire':'buckinghamshirethamesvalley','hulleastyorkshire':'humber','oxlep':'oxfordshire','southyorkshire':'sheffieldcityregion','thebusinessboard':'greatercambridgegreaterpeterborough','thelondoneconomicactionpartnership':'london','yorknorthyorkshire':'yorknorthyorkshireeastriding'}
    L['k']=L.k.replace(ren); bc=['E08000027','E08000028','E08000030','E08000031']; cw=['E08000026']+[f'E07000{n}' for n in range(218,223)]
    L.loc[L.c.isin(bc),'k']='blackcountry'; L.loc[L.c.isin(cw),'k']='coventrywarwickshire'; L.loc[L.c.isin(['E06000012','E06000013']),'k']='humber'   # North and North East Lincolnshire were in the Humber partnership for all three rounds
    g.loc[g.k=='southeastmidls','tot']+=76.3     # Northamptonshire, rounds 1 and 2 (2015 table)
    assert L.k.notna().all() and set(L.k)==set(g.k),(set(L.k)^set(g.k),L[L.k.isna()]); return g,G,pop,L,key
def lep():
    g,G,pop,L,key=data(); k=L.set_index('c').k; A=G.loc[k.index].groupby(k).sum(); P=pop.loc[k.index].groupby(k).sum(); y=np.log(1e6*A/P); d=g.set_index('k').tot; dose=1e6*d/P['2014']; return y,dose.reindex(y.index),1e6*A/P,g,P
def reg(y,dose,a,b,prior):
    X=pd.DataFrame({'dose':dose/100,'lev':y[str(a)]});
    if prior: X['prior']=y[str(prior[1])]-y[str(prior[0])]
    m=sm.OLS(100*(y[str(b)]-y[str(a)]),sm.add_constant(X)).fit(cov_type='HC3'); return m
if __name__=='__main__':
    DEF,dd=deflator(); print('price level when the fund was paid out, 2023 = 1:',round(DEF,3),dd[['2014','2015','2016','2019','2020']].round(3).to_dict())
    y,dose,lvl,g,P=lep(); R={'price_level':DEF,'n':len(y),'total_gbp_m':float(g.tot.sum()),'dose':{'min':float(dose.min()),'median':float(dose.median()),'max':float(dose.max()),'mean':float((dose*P['2014']).sum()/P['2014'].sum())}}; print(R); print(dose.sort_values().round(0).iloc[[0,1,2,-3,-2,-1]].to_dict())
    for nm,(a,b,pr) in {'main 2014-19':(2014,2019,(2004,2014)),'2014-24':(2014,2024,(2004,2014)),'placebo 2004-09':(2004,2009,(1999,2004)),'placebo 2009-14':(2009,2014,(2004,2009))}.items():
        m=reg(y,dose,a,b,pr); lv=lvl[str(b)].mean(); c,se=m.params['dose'],m.bse['dose']; ci=m.conf_int().loc['dose']; conv=lv/100/100*DEF   # % per GBP100 -> GBP of annual GDP per GBP1 of grant
        R[nm]={'pct_per_100':float(c),'ci':[float(v) for v in ci],'p':float(m.pvalues['dose']),'gdp_per_pound':float(c*conv),'gdp_per_pound_ci':[float(v*conv) for v in ci],'mde_per_pound':float(2.8*se*conv),'r2':float(m.rsquared)}; print(nm,{k:(np.round(v,3).tolist() if isinstance(v,list) else round(v,3)) for k,v in R[nm].items()})
    # part B: add a known effect to placebo windows, shuffle residual growth between areas
    rng=np.random.default_rng(10); W=[(a,a+5) for a in range(1999,2010)]; B=[0,.1,.2,.5,1,1.5,2,3,4,5]; D=(dose/100).to_numpy(); hit={b:0 for b in B}; n=0
    for a,b in W:
        lev=y[str(a)].to_numpy(); X=np.column_stack([np.ones(len(D)),D,lev]); XtXi=np.linalg.inv(X.T@X); H=X@XtXi; h=(H*X).sum(1); gr=100*(y[str(b)]-y[str(a)]).to_numpy(); Z=np.column_stack([np.ones(len(D)),lev]); fit=Z@np.linalg.lstsq(Z,gr,rcond=None)[0]; e=gr-fit; L0=lvl[str(b)].to_numpy()
        for _ in range(150):
            e2=rng.permutation(e); n+=1
            for q in B:
                yy=fit+e2+100*np.log1p(q*100*D/DEF/L0); beta=XtXi@X.T@yy; u=(yy-X@beta)/(1-h); V=XtXi@(X.T*(u**2))@X@XtXi; hit[q]+=(beta[1]/np.sqrt(V[1,1])>1.96)
    R['power']={str(q):hit[q]/n for q in B}; print('share of simulations in which the effect is found, by GDP gained per pound:',{k:round(v,2) for k,v in R['power'].items()})
    json.dump(R,open('models/M10/results/part_ab.json','w'),indent=1)
