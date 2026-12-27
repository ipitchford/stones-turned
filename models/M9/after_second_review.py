"""M9, added after the second review (Fable 5.2, 2026-12-23): is the UK unusual among countries (one country against five); the three comparison towns that matter most; each country's own shortfall by the first measure; mix share under each price basis; cities whose productivity figure is shared."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M9'); from part_a import *
from scipy import stats
w=load(); p=period(w,2017,2019); p=p[p['pop']>=250e3].copy(); p['lp']=np.log(p['prod']); p['ls']=np.log(p['pop']); p['rk']=p.groupby('cc')['pop'].rank(ascending=False); a=json.load(open('models/M9/results/part_a.json'))['main']; ad=json.load(open('models/M9/results/part_a_added.json')); R={}
pe=np.array(list(a['anchor2']['peers'].values())); R['ratios']={'uk':a['anchor2']['uk'],'peers':a['anchor2']['peers']}
def one_against(uk): t=(uk-pe.mean())/(pe.std(ddof=1)*np.sqrt(1+1/len(pe))); return dict(t=float(t),p=float(2*stats.t.sf(abs(t),len(pe)-1)))
R['country_test']=one_against(a['anchor2']['uk']); uk_strict=pe.mean()/(1+ad['no_london_orbit']['anchor2']['shortfall']); R['country_test_strict']=one_against(uk_strict)|{'uk_ratio':float(uk_strict)}
e8=p[(p.cc=='UK')&p.name.isin(EIGHT)]; base=p[(p.cc=='UK')&p['pop'].between(250e3,600e3)&~p.name.isin(EIGHT)]; bp=a['slope_peer']
def short(b0,mid=False): c=b0.lp.median() if mid else b0.lp.mean(); g=np.exp(c+bp*(e8.ls-b0.ls.mean())-e8.lp)-1; q=e8['prod']*e8.emp; return float(100*(g*q).sum()/q.sum())
three=base.nlargest(3,'prod'); R['first_measure']={'all':short(base),'towns':len(base),'without_top_three':short(base.drop(three.index)),'top_three':three.name.tolist(),'median_base':short(base,True)}
z={}
for c in a['anchor2']['peers']:
    q=p[p.cc==c]; big=q[q.rk.between(2,9)]; sm=q[q['pop'].between(250e3,600e3)&(q.rk>9)]
    if len(sm)<3: continue
    g=np.exp(sm.lp.mean()+bp*(big.ls-sm.ls.mean())-big.lp)-1; v=big['prod']*big.emp.fillna(big['pop']*.47); z[c]=float(100*(g*v).sum()/v.sum())
R['same_measure_elsewhere']=z; d=p.copy(); d['r']=d['prod'].round(2); s=d[d.duplicated(['cc','r'],keep=False)].sort_values(['r','name'],kind='stable'); R['shared_figures']={c:g.name.tolist() for c,g in s.groupby('cc')}; R['shared_n']=int(len(s))
b=json.load(open('models/M9/results/part_b.json')); R['part_b_keys']=str(b['2023']['eight_v_london'])[:600]; print(json.dumps(R,indent=0)); json.dump(R,open('models/M9/results/second_review.json','w'),indent=1)
