"""Check of part_f.py without simulation: power of the two-group comparison from the normal distribution, written separately."""
import json, math, sys, pandas as pd, numpy as np
a,b=(pd.read_csv(f'data/raw/nomis_bres_msoa/msoa11_total_{y}.csv').set_index('GEOGRAPHY_CODE')['OBS_VALUE'] for y in (2015,2019))
d=pd.concat([a,b],axis=1,keys=['a','b']).dropna(); d=d[(d.a>500)&(d.b>500)]; money=4540e6/json.load(open('models/M10/results/headline.json'))['price_level']; phi=lambda z:.5*math.erfc(-z/math.sqrt(2)); sim=json.load(open('models/M10/results/part_f.json')); worst=0
for m in (300,225,150):
    for p in (5,10,15,20):
        jobs=p/100*money/m/58303; y1=np.log((d.b+jobs)/d.a); y0=np.log(d.b/d.a); se=math.sqrt(y1.var()/m+y0.var()/(1200-m)); pw=100*phi((y1.mean()-y0.mean())/se-1.96); s=sim[str(m)][f'{p}p']; worst=max(worst,abs(pw-s)); print(m,p,round(pw,1),round(s,1))
print('largest difference',round(worst,1),'points'); sys.exit(worst>5)
