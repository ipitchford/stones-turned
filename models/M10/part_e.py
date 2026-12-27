"""M10 part E, ADDED AFTER THE RESULTS. Parts B and C found that tests on whole councils or neighbourhoods could not
detect the yardstick effect. This asks what kind of support could be tested, and what such a test is worth.
Units per arm for 80% power at 5% (two-sided): n = 2 (1.96+0.84)^2 (sd / effect)^2, effect = b g / Y, b = GBP of annual output per GBP 1 of support,
g = support per unit, Y = annual output per unit, sd = spread of growth between units that has nothing to do with the policy."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0,'models/M10'); import part_ab as A
K=2*(1.959964+.841621)**2
g_,G,pop,L,key=A.data(); G,pop=G.loc[L.c],pop.loc[L.c]; per=1e6*G/pop; ok=pop.min(axis=1)>20000; el=per.index[(per['2014']<=per.loc[ok,'2014'].median())&ok]
csd=float(np.mean([np.log(per.loc[el,str(a+5)]/per.loc[el,str(a)]).std() for a in range(1999,2020)])); cY=float(G.loc[el,'2014'].mean()*1e6)
v12=.014*np.sqrt(9452*.75*.25); v24=.022*np.sqrt(8855*.75*.25)          # spread of turnover growth implied by the voucher trial's standard errors
nb=json.load(open('models/M10/results/part_cd.json'))['msoa']; j=pd.read_csv('data/raw/nomis_bres_msoa/msoa11_total_2015.csv').OBS_VALUE; mY=float(j[j>500].mean()*58303)
DEF=A.deflator()[0]; BUD=4540e6/DEF; j19=pd.read_csv('data/raw/nomis_bres_msoa/msoa11_total_2019.csv').OBS_VALUE; j19=j19[j19>500]
T=[('Whole councils, half of the Local Growth Fund',BUD/(len(el)/2),cY,csd,len(el)),
   ('Neighbourhood projects of GBP 7.5m',BUD/600,mY,nb['sd']['2015-2019'],nb['n_msoa']),
   ('Neighbourhood projects of GBP 30m',BUD/150,mY,nb['sd']['2015-2019'],nb['n_msoa']),
   ('Advice vouchers (Growth Vouchers trial)',1714*.33,.35*773e3,v24,None)]
for Y in (250e3,1e6,2.5e6): T.append((f'Grants of GBP 315,000 to firms with output of GBP {Y/1e6:g}m',531e6/1688,Y,v24,None))
R=[]
for nm,g,Y,s,avail in T:
    r=dict(design=nm,support=g,output=Y,ratio=g/Y,sd=s,available=avail)
    for b in (.2,.4,1.):
        ef=float(np.log1p(b*g/58303/j19).mean()) if nm.startswith('Neigh') else b*g/Y      # neighbourhoods: average percentage effect over actual areas, as in the simulation (corrected 2026-12-23)
        n=K*(s/ef)**2; r[f'n_{b}']=n; r[f'spend_bn_{b}']=n*g/1e9
    R.append(r)
d=pd.DataFrame(R); pd.set_option('display.width',250); print(d.round({'ratio':4,'sd':3}).to_string(float_format=lambda x:f'{x:,.4g}'))
# support needed, as a share of the recipient's yearly output, for a test with n units an arm to detect the yardstick
need={f'{lab}|{n}':float(np.sqrt(K/n)*s/.2) for lab,s in (('firm, 12-month spread',v12),('firm, 24-month spread',v24)) for n in (250,500,1000,2500,5000)}; print('support needed as share of yearly output:',{k:round(v,2) for k,v in need.items()})
# precision of such a test in the units of part D (benefit per GBP 1, ten years at 3.5%), and the value of testing first
rng=np.random.default_rng(11); z=rng.standard_normal((2,200000)); df=lambda a,b:sum(1.035**-t for t in range(a,b)); pv=df(0,10)
def gain(m,s,se,T=3,f=.1,c=.02):
    B=m+s*z[0]; est=B+se*z[1]; post=(m/s**2+est/se**2)/(1/s**2+1/se**2); return float(((B-1)*f).mean()*df(0,T)-c+np.where(post>1,B-1,0).mean()*df(T,10)-max((m-1)*pv,0))
prec={}
for nm,g,Y,s,n in (('council trial, 150 councils',BUD/75,cY,csd,75),('neighbourhoods, 150 projects among 1,200',BUD/150,BUD/150/(float(np.log1p(.2*BUD/150/58303/j19).mean())/.2),nb['sd']['2015-2019'],2/(1/150+1/1050)),('grants of GBP 315,000, firms of GBP 250,000, 500 an arm',531e6/1688,250e3,v24,500),('same grants, firms of GBP 1m, 1,000 an arm',531e6/1688,1e6,v24,1000)):
    se=np.sqrt(2/n)*s*Y/g*pv; prec[nm]={'se_benefit_per_pound':float(se),'gain':{f'{m}|{sd}':gain(m,sd,se) for m in (.8,1.,1.2) for sd in (.5,.75,1.)}}; print(nm,'se',round(se,2),{k:round(v,2) for k,v in prec[nm]['gain'].items()})
be={}
for m in (.8,1.,1.2):
    lo=[se for se in (.1,.25,.5,.75,1,1.5,2,3,4,6,8,10) if gain(m,.75,se)>0]; be[m]=max(lo) if lo else None
print('largest test error at which testing first still pays (prior sd 0.75):',be)
grid=json.load(open('models/M10/results/part_cd.json'))['voi']; print('part D cells where testing first is worth less than the better alternative:',sum(r['gain']<0 for r in grid),'of',len(grid))
json.dump({'designs':R,'need':need,'precision':prec,'breakeven_error':be,'eligible_councils':len(el),'council_sd':csd},open('models/M10/results/part_e.json','w'),indent=1,default=float)
