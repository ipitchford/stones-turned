"""M8, corrected after the second review (Fable 5.2, 2026-12-23). The share of an area's lead that movers keep (0.3) comes from a study of pay, so it is applied here to the lead in pay
(median full-time workplace earnings, ONS Table 5b, weighted by jobs) and no longer to the lead in output per job. Same scenarios, rule and random draws as added.py and increment.py."""
import sys, json, glob, contextlib, io, numpy as np, pandas as pd
sys.path.insert(0,'models/M8')
with contextlib.redirect_stdout(io.StringIO()): import added as A
f=glob.glob('data/raw/ons_hp_earnings/*.xlsx')[0]; d=pd.read_excel(f,sheet_name='5b',header=1); d['code']=d['Local authority code'].map(A.M.fix); d=d.set_index('code'); col=[c for c in d.columns if '2024' in str(c)][-1]; E=pd.to_numeric(d[col],errors='coerce'); X=A.X.copy(); X['E']=E.reindex(X.index)
Z=X.dropna(subset=['E','J2024']); e=(Z.E*Z.J2024).groupby(Z.area).sum()/Z.J2024.groupby(Z.area).sum(); nat=(Z.E*Z.J2024).sum()/Z.J2024.sum(); Wp=(e/nat).reindex(A.D.index).to_numpy(); assert not np.isnan(Wp).any(); s,y=A.s,A.y
def out(H,k,pi,c,lead):
    l=k*np.log(H/A.D.H.to_numpy()); l=l-np.log((s*np.exp(l)).sum()); return (s*(np.exp(l)-1)*lead**pi).sum()+(y*(np.exp(c*l)-1)).sum()
def wq(v,q): i=np.argsort(v); c=np.cumsum(s[i])/s.sum(); return v[i][np.searchsorted(c,q)]
R={'column':str(col),'councils_without_pay_figure':int(X.E.isna().sum()),'ratio_90_10':{'output':float(wq(A.W,.9)/wq(A.W,.1)),'pay':float(wq(Wp,.9)/wq(Wp,.1))}}; R['mover_gain_90_10_pct']={k:100*(v**.3-1) for k,v in R['ratio_90_10'].items()}; C=(.9,.3,-.01); GV=A.GV
def gap(a,b,lead):
    g=lambda p:(out(A.S[a],*p,lead)-out(A.S[b],*p,lead))*GV; v=np.array([g(p) for p in A.dr]); return dict(bn=float(g(C)),lo=float(np.percentile(v,5)),hi=float(np.percentile(v,95)),mid=float(np.median(v)),mean=float(v.mean()),sd=float(v.std()),pct=float(100*g(C)/GV),below_tenth_pct=float(100*np.mean(100*v/GV<.1)),by_share={str(q):float(g((.9,q,-.01))) for q in(.1,.3,.5)})
R['old_check']=gap('productive','method',A.W); R['over_formula']=gap('productive','method',Wp); R['scenarios']={k:gap(k,'past',Wp) for k in('productive','unaffordable','method','stock','cities')}
S9,_,_=A.M.scen(A.X,A.D,cap=9.); R['no_limit_bn']=float((out(S9['productive'],*C,Wp)-out(A.S['past'],*C,Wp))*GV); R['gva_bn']=GV
pi6=float(np.log(1.06)/np.log(R['ratio_90_10']['output'])); R['calibrated']={'share':pi6,'over_past_bn':float((out(A.S['productive'],.9,pi6,-.01,A.W)-out(A.S['past'],.9,pi6,-.01,A.W))*GV),'over_formula_bn':float((out(A.S['productive'],.9,pi6,-.01,A.W)-out(A.S['method'],.9,pi6,-.01,A.W))*GV)}
print(json.dumps(R,indent=0)[:3500]); json.dump(R,open('models/M8/results/second_review.json','w'),indent=1)
