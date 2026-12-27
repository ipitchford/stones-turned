"""M10 part F, ADDED AFTER A READER ASKED (2026-12-23): how often would the neighbourhood trials recognise a programme that is weaker
than the yardstick? Same data, budget and test as the concentrated designs in part C (part_cd.py, msoa2); only the size of the effect changes.
b = GBP of yearly output per GBP 1 of grant; the yardstick is .20 (repays the grant in five years), .15 repays in about seven and .10 in ten."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M10'); import part_ab as A
rng=np.random.default_rng(2612231); BUD=4540/A.deflator()[0]; GPJ=58303.
J=pd.DataFrame({y:pd.read_csv(f'data/raw/nomis_bres_msoa/msoa11_total_{y}.csv').set_index('GEOGRAPHY_CODE').OBS_VALUE for y in (2015,2019)}).dropna(); J=J[(J>500).all(axis=1)]; X=J.to_numpy(float)
def found(m,b,n=1200,k=4000):
    g=b*BUD*1e6/m/GPJ; h=0
    for _ in range(k):
        s=X[rng.choice(len(X),n,replace=False)]; t=np.arange(n)<m; y=np.log((s[:,1]+t*g)/s[:,0]); d=y[t].mean()-y[~t].mean(); h+=d/np.sqrt(y[t].var(ddof=1)/m+y[~t].var(ddof=1)/(n-m))>1.96
    return 100*h/k
R={str(m):{f'{round(100*b)}p':found(m,b) for b in (.05,.1,.15,.2)} for m in (300,225,150)}
print(pd.DataFrame(R).T.round(1).to_string()); json.dump(R,open('models/M10/results/part_f.json','w'),indent=1)
