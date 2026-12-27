"""M9 part A, checks added after the results: comparison cities outside London's orbit; balanced panel for the trend; worth in pounds."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M9'); import part_a as A
from multiprocessing import Pool
ORBIT=['Reading','Guildford','Milton Keynes','Medway','Brighton and Hove','Oxford','Cambridge','Colchester','Portsmouth','Northampton','Southampton','Ipswich','Luton','Bournemouth']
w=A.load()
have=lambda a,b:set(A.period(w,a,b).code)
bal=w[w.code.isin(have(2004,2006)&have(2017,2019)&have(2019,2021))]
no=w[~((w.cc=='UK')&w.name.isin(ORBIT))]; nooil=w[~((w.cc=='UK')&w.name.isin(['Aberdeen']))]; noboth=no[no.name!='Aberdeen']
J={'no_london_orbit':(no,2017,2019),'no_aberdeen':(nooil,2017,2019),'no_orbit_no_aberdeen':(noboth,2017,2019),'balanced_early':(bal,2004,2006),'balanced_main':(bal,2017,2019),'balanced_late':(bal,2019,2021)}
def f(k):
    try: return k,A.analyse(*J[k],B=499)
    except Exception as e: return k,repr(e)
if __name__=='__main__':
    with Pool(6) as p: R=dict(p.map(f,J))
    for k,r in R.items():
        if isinstance(r,str): print(k,r); continue
        c=lambda q:'[%.3f, %.3f]'%tuple(r[q+'_ci']); print(f"{k:22s} UK {r['n_uk']} peers {r['peers']} slope {r['slope_peer']:.3f} v {r['slope_uk']:.3f} diff {c('slope_diff')} | A1 {r['anchor1']['shortfall']:.3f} {c('anchor1')} | A2 {r['anchor2']['shortfall']:.3f} {c('anchor2')}")
    m=json.load(open('models/M9/results/part_a.json'))['main']; uk=w[(w.cc=='UK')&w.yr.between(2017,2019)].groupby('code').gdp.mean().sum()
    d=pd.read_csv('data/raw/oecd_fua/economy.csv',dtype=str); print('eight cities GDP, USD PPP m',round(m['eight_gdp_usd_m']),'share of UK FUA GDP',round(m['eight_share_of_uk_fua_gdp'],3))
    s=w[(w.cc=='UK')&w.yr.between(2017,2019)&w.name.isin(A.EIGHT)].groupby('name').GDP_PT_NAT.mean(); print('share of national GDP %',s.round(2).to_dict(),round(s.sum(),1))
    json.dump(R|{'eight_pct_national_gdp':float(s.sum())},open('models/M9/results/part_a_added.json','w'),indent=1)
