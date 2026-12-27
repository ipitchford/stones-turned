"""M10, added after the second review (Fable 5.2, 2026-12-23): exact values of testing first and of starting with a check (normal formula, no simulation), with a decision after five years, because the outcome is jobs four years on;
the error of a trial that spends only a tenth of the budget; neighbourhood trials in places with at least 2,000 jobs; how often each side of break-even is judged rightly."""
import sys, json, io, contextlib, numpy as np, pandas as pd
sys.path.insert(0,'models/M10')
with contextlib.redirect_stdout(io.StringIO()): import part_ab as A; DEF=A.deflator()[0]
from scipy.stats import norm
J=pd.DataFrame({y:pd.read_csv(f'data/raw/nomis_bres_msoa/msoa11_total_{y}.csv').set_index('GEOGRAPHY_CODE').OBS_VALUE for y in(2015,2019)}).dropna(); pools={'over_500':J[(J>500).all(axis=1)],'over_2000':J[(J[2015]>=2000)&(J[2019]>500)]}; GPJ=58303.; FULL=4540e6/DEF; H=10; df=lambda a,b:sum(1.035**-t for t in range(a,b)); pv=df(0,H); rng=np.random.default_rng(23)
def err(P,money,m,n=1200,b=.2):      # error of the measured benefit per GBP 1 over ten years
    g=money/m; ef=np.log1p(b*g/GPJ/P[2019]).mean()/b; return float(np.sqrt(1/m+1/(n-m))*np.log(P[2019]/P[2015]).std()/ef*pv)
def found(P,m,b,k=2000,n=1200):
    X=P.to_numpy(float); g=b*FULL/m/GPJ; h=0; t=np.arange(n)<m
    for _ in range(k):
        s=X[rng.choice(len(X),n,replace=False)]; y=np.log((s[:,1]+t*g)/s[:,0]); h+=(y[t].mean()-y[~t].mean())/np.sqrt(y[t].var(ddof=1)/m+y[~t].var(ddof=1)/(n-m))>1.96
    return 100*h/k
def later(m,s,se,T): sp=s*s/np.sqrt(s*s+se*se); d=(m-1)/sp; return ((m-1)*norm.cdf(d)+sp*norm.pdf(d))*df(T,H)
test=lambda m,s,se,T,f=.1,c=.02:(m-1)*f*df(0,T)-c+later(m,s,se,T); check=lambda m,s,se,T,c=.02:(m-1)*df(0,T)-c+later(m,s,se,T); roll=lambda m:(m-1)*pv
R={'break_even_p':100/pv,'yardstick_returns':.2*pv,'ten_years':pv,'pools':{k:len(v) for k,v in pools.items()}}
R['found']={k:{str(m):{f'{round(100*b)}p':found(P,m,b) for b in(.1,.15,.2)} for m in(300,150,75,50)} for k,P in pools.items()}
R['error_full']={k:{str(m):err(P,FULL,m) for m in(300,150,75,50)} for k,P in pools.items()}; R['error_tenth']={k:{str(m):err(P,FULL/10,m) for m in(150,50,25,15,10)} for k,P in pools.items()}; R['project_size_m']={'full':{str(m):FULL/m/1e6 for m in(300,150,75,50)},'tenth':{str(m):FULL/10/m/1e6 for m in(150,50,25,15,10)}}
cells=[(m,s) for m in(.6,.8,1.,1.2,1.5,2.) for s in(.25,.5,.75,1.,1.5)]
def table(se_t,se_c,T):
    o={'test':{},'check':{},'best':{}}
    for m in(.8,1.,1.2,1.5): o['test'][str(m)]=test(m,.75,se_t,T)-max(roll(m),0); o['check'][str(m)]=check(m,.75,se_c,T)-max(roll(m),0)
    for m,s in cells:
        v={'roll':roll(m),'test':test(m,s,se_t,T),'check':check(m,s,se_c,T),'never':0.}; b=max(v.values()); w=[k for k in v if v[k]>b-1e-9]; k='tie' if len(w)>1 else w[0]; o['best'][k]=o['best'].get(k,0)+1
    o['test_loses']=int(sum(test(m,s,se_t,T)<max(roll(m),0)-1e-12 for m,s in cells)); return o
R['as_first_published']=table(.5,.5,3)
for k in pools: st,sc=R['error_tenth'][k]['15'],R['error_full'][k]['150' if k=='over_500' else '75']; R['policies_'+k]={'error_test':st,'error_check':sc,'year3':table(st,sc,3),'year5':table(st,sc,5)}
R['year5_error_half']=table(.5,.5,5)
def verdicts(se,s=.75,m=1.):      # chance of going ahead when the true return is B
    cut=1+(1-m)*se*se/(s*s); return {f'{round(100*b)}p':float(100*norm.sf((cut-b*pv)/se)) for b in(.05,.1,.15,.2)}
R['go_ahead']={k:{m:verdicts(R['error_full'][k][m]) for m in('150','75','50')} for k in pools}
print(json.dumps(R,indent=0)); json.dump(R,open('models/M10/results/second_review.json','w'),indent=1)
