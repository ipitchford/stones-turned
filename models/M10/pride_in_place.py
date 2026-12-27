"""M10, added 23 December 2026 at the suggestion of the second review: what an evaluation of Pride in Place could detect, if places were chosen by lot (the best case) and judged by jobs.
Plan, written before the run: 379 places and GBP 5.8bn over ten years, spent evenly (S0078). Horizons of 3, 5 and 10 years; growth noise for h years from the job counts (2015 to 2019 for up to 4 years, 2015 to 2023 beyond that, scaled by the square root of time to 10).
A programme in which each GBP 1 adds 10p, 20p or 40p a year. Neighbourhoods with more than 500 jobs, and with at least 2,000. Comparison group: as many places again. The result to report: the chance of recognising it (one test, 1.96 standard errors)."""
import json, io, contextlib, sys, glob, numpy as np, pandas as pd
sys.path.insert(0,'models/M10')
from scipy.stats import norm
ys=sorted(int(f.split('_')[-1][:4]) for f in glob.glob('data/raw/nomis_bres_msoa/msoa11_total_*.csv')); print('years held',ys)
J=pd.DataFrame({y:pd.read_csv(f'data/raw/nomis_bres_msoa/msoa11_total_{y}.csv').set_index('GEOGRAPHY_CODE').OBS_VALUE for y in ys}); GPJ=58303.; R={'years':ys}
J=J[J.index.str.startswith('E02')]; end=max(y for y in ys if y<=2023 and J[y].notna().sum()>6000); D=J[[2015,2019,end]].dropna(); pools={'over_500':D[(D>500).all(axis=1)],'over_2000':D[(D[2015]>=2000)&(D>500).all(axis=1)]}; R['long_end']=end
N,TOT=379,5800e6
for k,P in pools.items():
    s4=float(np.log(P[2019]/P[2015]).std()); sL=float(np.log(P[end]/P[2015]).std()); o=R.setdefault(k,{'n':len(P),'sd4':s4,'sd_long':sL,'found':{}})
    for h in (3,5,10):
        sd=s4*np.sqrt(h/4) if h<=4 else sL*np.sqrt(h/(end-2015)); per=TOT*h/10/N; se=sd*np.sqrt(2/N)
        for b in (.1,.2,.4): ef=np.log1p(b*per/GPJ/P[2019]).mean(); o['found'][f'{h}|{round(100*b)}p']=round(float(100*norm.sf(1.96-ef/se)),1)
    print(k,{q:round(v,3) if isinstance(v,float) else v for q,v in o.items()})
R['per_place_m']=TOT/N/1e6; json.dump(R,open('models/M10/results/pride_in_place.json','w'),indent=1)
