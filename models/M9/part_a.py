"""M9 part A: city size and productivity, UK against peers (OECD functional urban areas)."""
import json, numpy as np, pandas as pd, statsmodels.formula.api as smf
NW=['FR','DE','IT','ES','NL','BE','AT','DK','SE','FI','NO','CH','IE']; EIGHT=['West Midlands urban area','Manchester','Leeds','Liverpool','Sheffield','Bristol','Newcastle upon Tyne','Nottingham']
def load():
    d=pd.read_csv('data/raw/oecd_fua/economy.csv',dtype=str); d.columns=[c.split(':')[0] for c in d.columns]
    for c in ('MEASURE','UNIT_MEASURE'): d[c]=d[c].str.split(':').str[0]
    t=d.REF_AREA.str.split(': ',n=1,expand=True); d['code'],d['name']=t[0],t[1]; d['v']=pd.to_numeric(d.OBS_VALUE,errors='coerce'); d['yr']=d.TIME_PERIOD.astype(int)
    d['k']=d.MEASURE+'_'+d.UNIT_MEASURE; w=d.pivot_table(index=['code','name','yr'],columns='k',values='v').reset_index()
    w['gdp']=w.GDP_USD_PPP; w['pop']=1e6*w.GDP_USD_PPP/w.GDP_USD_PPP_PS; w['prod']=w.LAB_PROD_USD_PPP_WR; w['emp']=w.EMPW_PS
    iso3={'USA':'US','AUT':'AT','BEL':'BE','CHE':'CH','DEU':'DE','DNK':'DK','ESP':'ES','FIN':'FI','FRA':'FR','IRL':'IE','ITA':'IT','NLD':'NL','NOR':'NO','SWE':'SE'}
    w['cc']=w.code.str.extract(r'^([A-Z]+)')[0].map(lambda c:iso3.get(c,c)); return w
def period(w,a,b): 
    return w[w.yr.between(a,b)].groupby(['cc','code','name'])[['gdp','pop','prod','emp']].mean().dropna(subset=['prod','pop']).reset_index()
def planned(pe):
    """The interval named in the plan: standard error clustered by country, and a wild cluster bootstrap (all 2^G sign patterns), inverted for a 95% interval."""
    from itertools import product
    x=(pe.ls-pe.groupby('cc').ls.transform('mean')).to_numpy(); y=(pe.lp-pe.groupby('cc').lp.transform('mean')).to_numpy(); g=pd.factorize(pe.cc)[0]; G=g.max()+1; sxx=x@x; b=x@y/sxx; n=len(x); adj=G/(G-1)*(n-1)/(n-G-1)
    se=lambda e:np.sqrt(adj*sum((x[g==j]@e[g==j])**2 for j in range(G)))/sxx; s0=se(y-b*x); W=np.array(list(product([-1,1],repeat=G)))[:,g]
    def pv(h):
        r=y-h*x; t0=abs(b-h)/s0; k=0                       # null imposed
        for w in W: ys=h*x+r*w; bs=x@ys/sxx; k+=abs(bs-h)/se(ys-bs*x)>=t0-1e-12
        return k/len(W)
    grid=np.arange(b-.12,b+.1205,.002); ok=[h for h in grid if pv(h)>.05]; return dict(slope=float(b),cluster_se=float(s0),wild_p_zero=float(pv(0.)),wild_ci=[float(min(ok)),float(max(ok))],clusters=int(G))
def analyse(w,a,b,minpop=250e3,drop_largest=True,peers=None,B=1999,seed=1,quiet=False):
    p=period(w,a,b); p=p[p['pop']>=minpop].copy(); p['lp']=np.log(p['prod']); p['ls']=np.log(p['pop']); p['rk']=p.groupby('cc')['pop'].rank(ascending=False)
    n=p.groupby('cc').size(); P=[c for c in (peers or NW) if n.get(c,0)>=5 or c in('FR','DE','IT','ES','NL') and n.get(c,0)>=5]
    q=p[(p.rk>1)|(not drop_largest)]; pe=q[q.cc.isin(P)]; uk=q[q.cc=='UK']
    fe=lambda z:((z.lp-z.groupby('cc').lp.transform('mean'))*(z.ls-z.groupby('cc').ls.transform('mean'))).sum()/((z.ls-z.groupby('cc').ls.transform('mean'))**2).sum()
    rng=np.random.default_rng(seed); r={'years':[a,b],'slope_peer_planned':planned(pe),'peers':{c:int(n[c]) for c in P},'n_uk':int(len(uk)),'slope_peer':float(fe(pe)),'slope_uk':float(fe(uk)),'slope_by_country':{c:float(fe(q[q.cc==c])) for c in P}}
    e8=p[(p.cc=='UK')&p.name.isin(EIGHT)]; base=p[(p.cc=='UK')&p['pop'].between(minpop,600e3)&~p.name.isin(EIGHT)]; assert len(e8)==8,e8.name.tolist()
    def anchor1(bp,b0): # counterfactual log productivity of each city = small-city mean + peer slope x size difference
        cf=b0.lp.mean()+bp*(e8.ls-b0.ls.mean()); g=np.exp(cf-e8.lp)-1; return float((g*e8['prod']*e8.emp).sum()/(e8['prod']*e8.emp).sum()),g
    def ratio(z):       # employment-weighted productivity of cities 2-9 over that of the other cities, excluding the largest
        s=z[z.rk.between(2,9)]; o=z[z.rk>9]; f=lambda t:(t['prod']*t.emp.fillna(t['pop']*.47)).sum()/t.emp.fillna(t['pop']*.47).sum(); return f(s)/f(o)
    big=[c for c in P if n[c]>=14]; r['anchor2_countries']=big; R={c:ratio(p[p.cc==c]) for c in big}; ruk=ratio(p[p.cc=='UK']); r['anchor2']={'uk':ruk,'peers':R,'peer_mean':float(np.mean(list(R.values()))),'shortfall':float(np.mean(list(R.values()))/ruk-1)}
    a1,g=anchor1(r['slope_peer'],base); r['anchor1']={'shortfall':a1,'by_city':{k:round(float(v),3) for k,v in zip(e8.name,g)},'base_cities':base.name.tolist()}
    bs=[]
    for _ in range(B):
        cs=rng.choice(P,len(P)); z=[]
        for i,c in enumerate(cs):
            t=pe[pe.cc==c]; t=t.iloc[rng.integers(0,len(t),len(t))].copy(); t['cc']=str(i); z.append(t)
        bp=fe(pd.concat(z)); u=uk.iloc[rng.integers(0,len(uk),len(uk))]; bu=fe(u); b0=base.iloc[rng.integers(0,len(base),len(base))]
        cb=rng.choice(big,len(big)); pk=lambda z:z.iloc[rng.integers(0,len(z),len(z))]      # large and smaller cities both redrawn (corrected 2026-12-23: large ones had been held fixed)
        draw=lambda c:(lambda t:ratio(pd.concat([pk(t[t.rk.between(2,9)]),pk(t[t.rk>9])])))(p[p.cc==c]); rr=[draw(c) for c in cb]; u2=draw('UK')
        bs.append((bp,bu,bp-bu,anchor1(bp,b0)[0],np.mean(rr)/u2-1))
    ci=np.percentile(np.array(bs),[2.5,97.5],axis=0).T
    for k,v in zip(['slope_peer','slope_uk','slope_diff','anchor1','anchor2'],ci): r[k+'_ci']=[float(x) for x in v]
    r['slope_diff']=r['slope_peer']-r['slope_uk']; gu=w[(w.cc=='UK')&w.yr.between(a,b)].groupby('code').gdp.mean().sum(); r['eight_share_of_uk_fua_gdp']=float(e8.gdp.sum()/gu); r['eight_prod']={k:round(float(v)) for k,v in zip(e8.name,e8['prod'])}; r['eight_gdp_usd_m']=float(e8.gdp.sum()); return r
if __name__=='__main__':
    w=load(); res={'main':analyse(w,2017,2019),'early':analyse(w,2004,2006,B=499),'late':analyse(w,2019,2021,B=499),'with_largest':analyse(w,2017,2019,drop_largest=False,B=499),'min_350k':analyse(w,2017,2019,minpop=350e3,B=499),'usa':analyse(w,2017,2019,peers=['US'],B=499)}
    json.dump(res,open('models/M9/results/part_a.json','w'),indent=1)
    for k,r in res.items():
        f=lambda c:'[%.3f, %.3f]'%tuple(r[c+'_ci']); print(f"{k:13s} peers {sum(r['peers'].values())} cities/{len(r['peers'])}; UK {r['n_uk']}; slope peer {r['slope_peer']:.3f} {f('slope_peer')} uk {r['slope_uk']:.3f} {f('slope_uk')} diff {r['slope_diff']:.3f} {f('slope_diff')} | A1 {r['anchor1']['shortfall']:.3f} {f('anchor1')} | A2 uk {r['anchor2']['uk']:.3f} peers {r['anchor2']['peer_mean']:.3f} short {r['anchor2']['shortfall']:.3f} {f('anchor2')}")
    m=res['main']; print(m['slope_by_country']); print(m['anchor1']); print(m['anchor2']); print(m['eight_prod'],m['peers'])
