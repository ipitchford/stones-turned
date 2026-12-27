"""M12 check: names linked only inside one department name, as the plan literally says (python linking.py). Also end-date changes of over 30 years, which the main run leaves out."""
import os, sys, json
os.environ['M12_PANEL']='models/M12/results/panel_within.csv'; sys.path.insert(0,'models/M12')
import estimate as E, pandas as pd
o={f'{g}|{k}':E.desc(E.A[(E.A.k==k)&((E.A.G==g)|(g=='all'))],B=399) for g in('all','infrastructure') for k in(3,)}; o['projects']=int(E.d.pid.nunique())
m=pd.read_csv('models/M12/results/panel.csv',parse_dates=['start','end']); a=E.A[(E.A.k==3)&(E.A.G=='infrastructure')]; o['infra3_far_dates']=a[a.far][['name0','v0','v1']].astype(str).values.tolist()
json.dump(o,open('models/M12/results/linking.json','w'),indent=1); print(o['projects'],o['infra3_far_dates']); [print(k,{q:v[q] for q in('n','projects','median_pct','weighted_pct','weighted_ci','up10','slip_mean','late')}) for k,v in o.items() if '|' in k]
