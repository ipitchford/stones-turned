"""M10 parts C and D: which designs could detect a good programme, and what a test is worth."""
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0,'models/M10'); import part_ab as A
rng=np.random.default_rng(11); R={}
g,G,pop,L,key=A.data(); G,pop=G.loc[L.c],pop.loc[L.c]; per=1e6*G/pop; ok=(pop.min(axis=1)>20000); DEF=A.deflator()[0]; BUD=4540./DEF; Y=.2      # half the fund, GBP m in 2023 prices; GBP 0.20 of annual GDP per GBP 1
def council(N,conc,n=1500,b=Y):
    hit=0
    for _ in range(n):
        a=rng.integers(1999,2020); lo=per[str(a)]; el=lo.index[(lo<=lo[ok].median())&ok]; s=rng.choice(el,min(N,len(el)),False); t=np.zeros(len(s)); t[rng.permutation(len(s))[:len(s)//conc]]=1
        gr=np.log(per.loc[s,str(a+5)]/per.loc[s,str(a)]).to_numpy(); grant=1e6*BUD/pop.loc[s[t==1],str(a)].sum(); y=gr+t*np.log1p(b*grant/per.loc[s,str(a+5)].to_numpy()); X=np.column_stack([np.ones(len(s)),t,np.log(lo[s])]); V=np.linalg.inv(X.T@X); be=V@X.T@y; e=(y-X@be)/(1-((X@V)*X).sum(1)); se=np.sqrt((V@(X.T*e**2)@X@V)[1,1]); hit+=be[1]/se>1.96
    return hit/n
R['council']={f'{N}|{c}':council(N,c) for N in (50,100,150) for c in (2,4)}; print('councils drawn by lot (number|1 in): share of tests that find a good programme',{k:round(v,2) for k,v in R['council'].items()})
R['budget_m']=BUD; R['council_best_at']={b:council(50,4,600,b) for b in (.5,1,2)}; print('best design (50 councils, 1 in 4), by GDP gained per pound',R['council_best_at'])
R['council_mde']={}
for b in (.5,1,2,3,4,6): R['council_mde'][b]=council(150,2,600,b)
print('150 councils, by GDP gained per pound',{k:round(v,2) for k,v in R['council_mde'].items()})
# neighbourhoods, added after the results: 600 eligible projects of GBP 7.5m, half funded by lot; outcome jobs in the MSOA after four years (the 2024 file is blank for 2011 areas)
j={y:pd.read_csv(f'data/raw/nomis_bres_msoa/msoa11_total_{y}.csv').set_index('GEOGRAPHY_CODE').OBS_VALUE for y in (2015,2019)}; J=pd.DataFrame(j).dropna(); J=J[(J>500).all(axis=1)]; sd={f'{a}-{b}':float(np.log(J[b]/J[a]).std()) for a,b in ((2015,2019),)}; GPJ=58303.; new=.2*7.5e6/GPJ
def msoa(n,q,k=1500):
    h=0
    for _ in range(k):
        a,b=2015,2019; s=J.sample(n,random_state=int(rng.integers(1e9))); t=np.zeros(n); t[rng.permutation(n)[:n//2]]=1; y=np.log((s[b]+t*q*new)/s[a]).to_numpy(); d=y[t==1].mean()-y[t==0].mean(); h+=d/np.sqrt(y[t==1].var(ddof=1)/(n//2)+y[t==0].var(ddof=1)/(n-n//2))>1.96
    return h/k
R['msoa']={'sd':sd,'n_msoa':len(J),'median_jobs':float(J[2019].median()),'jobs_per_project':new,'power':{f'{n}|{q}':msoa(n,q) for n in (300,600,1200) for q in (1,5)}}; print('neighbourhoods',R['msoa'])
# concentrated designs, as the plan asked ("spread evenly or concentrated on fewer at the same total cost"): added after review, 2026-12-23
def msoa2(m,b=Y,n=1200,k=1500):
    h=0; g=b*BUD*1e6/m/GPJ
    for _ in range(k):
        s=J.sample(n,random_state=int(rng.integers(1e9))); t=np.zeros(n); t[rng.permutation(n)[:m]]=1; y=np.log((s[2019]+t*g)/s[2015]).to_numpy(); d=y[t==1].mean()-y[t==0].mean(); h+=d/np.sqrt(y[t==1].var(ddof=1)/m+y[t==0].var(ddof=1)/(n-m))>1.96
    return h/k
R['msoa']['concentrated']={m:{'size_m':BUD/m,'found':msoa2(m),'no_effect':msoa2(m,0.)} for m in (600,300,225,150)}; R['msoa']['all_areas']=int(len(pd.DataFrame(j))); print('neighbourhoods, same money on fewer projects',R['msoa']['concentrated'],R['msoa']['all_areas'])
# part D: value of testing first
H,r=10,.035; df=lambda a,b:sum((1+r)**-t for t in range(a,b)); pv=df(0,H); se=.5; z=rng.standard_normal((2,200000))
def vals(m,s,se=.5,T=3,f=.1,c=.02):
    B=m+s*z[0]; est=B+se*z[1]; post=(m/s**2+est/se**2)/(1/s**2+1/se**2); roll=(m-1)*pv; test=((B-1)*f).mean()*df(0,T)-c+(np.where(post>1,B-1,0)).mean()*df(T,H); return roll,0.,test
T=[]
for m in (.6,.8,1.,1.2,1.5,2.):
    for s in (.25,.5,.75,1.,1.5):
        a,b,c=vals(m,s); T.append(dict(m=m,s=s,p_worth=float(1-__import__('scipy.stats').stats.norm.cdf((1-m)/s)),roll=a,test=c,gain=c-max(a,0.)))
T=pd.DataFrame(T); R['voi']=T.to_dict('records'); print((T.pivot(index='m',columns='s',values='gain')).round(2).to_string()); base=vals(1.,.75); R['base']={'roll':base[0],'test':base[2],'per_100m':100*base[2]}; print('prior mean 1, sd 0.75: net value per GBP1 of annual budget: roll-out %.2f, test first %.2f'%(base[0],base[2]))
# a fourth policy, added after review: start at full size with a comparison built in, and stop after three years if it is judged a failure
def start_and_check(m,s,se=.5,T=3,c=.02):
    B=m+s*z[0]; est=B+se*z[1]; post=(m/s**2+est/se**2)/(1/s**2+1/se**2); return (m-1)*df(0,T)-c+np.where(post>1,B-1,0.).mean()*df(T,H)
for r_ in R['voi']: r_['check']=start_and_check(r_['m'],r_['s']); r_['check_gain']=r_['check']-max(r_['roll'],0.); r_['best']=max(('roll','test','check'),key=lambda k:r_[k]) if max(r_['roll'],r_['test'],r_['check'])>0 else 'never'
R['check_base']=start_and_check(1.,.75); R['ten_years']=pv; R['spread']={s:vals(1.,s)[2] for s in (.25,.5,.75,1.,1.5)}; R['best_policy']=pd.Series([r_['best'] for r_ in R['voi']]).value_counts().to_dict(); R['check_minus_roll_min']=min(r_['check']-r_['roll'] for r_ in R['voi'])
print('best policy by cell',R['best_policy'],'check first gain at base',round(R['check_base'],2),'ten years of budget',round(pv,2),'worst case of checking against rolling out unchecked',round(R['check_minus_roll_min'],3)); print(pd.DataFrame(R['voi']).pivot(index='m',columns='s',values='check_gain').round(2).to_string())
for e in (.25,.5,1.,2.,5.): R.setdefault('by_precision',{})[e]=vals(1.,.75,se=e)[2]
print('by test error',{k:round(v,2) for k,v in R['by_precision'].items()}); json.dump(R,open('models/M10/results/part_cd.json','w'),indent=1,default=float)
