"""M13, corrected after the second review (Fable 5.2, 2026-12-23). This is the version the report uses.
Homes (11.1): M7's effect weighted by the number of homes, because it is multiplied by a national stock, and councils created since 2019 are counted.
Delay (11.3): end dates slip by a third of the three-year figure each year; the loss runs from nothing (delay puts off costs as well as benefits) to the gross figure, for projects still under way. One share delivered applies to both infrastructure lines.
Tax relief: 0.1% to 0.2% of GDP, the source's figure for the end of the forecast and for the long run."""
import sys, json, re, numpy as np, pandas as pd
sys.path.insert(0,'models/M13'); from model import *
sys.path.insert(0,'models/M2'); import ods
rng=np.random.default_rng(1313); N=200000; U=lambda a,b:rng.uniform(a,b,N); L=lambda m,f:json.load(open(f'models/{m}/results/{f}.json'))
def homes():
    H=homes_without_plan(); r=ods.read('data/raw/mhclg_supply/LT125.ods',4); h=next(q for q in r if sum(bool(re.search(r'20\d\d',str(c))) for c in q)>10); last=max((int(re.search(r'(20\d\d)',str(c)).group(1)),i) for i,c in enumerate(h) if re.search(r'20\d\d',str(c))); num=lambda v:PN.num(v)
    st={}; 
    for q in r:
        code=[str(x) for x in q[:8] if re.fullmatch(r'E0[6-9]\d{6}',str(x))]
        if code and last[1]<len(q) and num(q[last[1]])==num(q[last[1]]): st[code[-1]]=num(q[last[1]])
    tot=sum(st.values())/1e6; assert abs(tot-25.826351)<1e-6; LL,_,_=CW.crosswalk(); REC={'E08000016':'E08000038','E08000019':'E08000039'}; k0=set(LL[LL.y1>=2025].code); known=k0|{n for n,o in REC.items() if o in k0}; new={c:v for c,v in st.items() if c not in known}; ws=sum(v for c,v in new.items() if c=='E07000245')/1e6
    recent=ws+.099     # West Suffolk, and the former Hambleton, Copeland and Purbeck districts (about 99,000 homes), have a plan adopted since December 2021
    return H|{'england_m':tot,'year':last[0],'new_councils':len(new),'new_councils_m':sum(new.values())/1e6,'old_or_none_all_m':H['stock_old_m']+sum(new.values())/1e6-recent}
H=homes(); print(H); assert abs(H['stock_all_m']+H['new_councils_m']-H['england_m'])<.001,'a council is counted twice or missed'; r7,m7=L('M7','robust'),L('M7','main'); eff={'by number of homes':r7['6_stock_weighted|Y2']['head'],'each council equal':m7['Y2']['head'],'replacing an old plan':r7['7_replacement_plan|Y2']['head'],'years three to seven':m7['Y2']['long'],'from the year before adoption':r7['4_no_anticipation|Y2']['head'],'plans since 2012':r7['5_post_nppf|Y2']['head']}
q8,q12=L('M8','second_review')['over_formula'],L('M12','second_review'); slip=L('M12','added')['slip']['mean']/3; gross=q12['delay_cost']['live']['gross_bn']
def draw(e=eff['by number of homes'],stock=H['old_or_none_all_m'],share=None,wide=False,delay=None):
    s=U(0,1) if share is None else np.full(N,share); nh=rng.normal(e['est'],e['se'],N)*stock*1e3; X={'P1':nh*60e3/1e9+nh*10*(2e9/170e3)/1e9,'P3':(18.8*U(.1,.25) if wide else U(1,2))*s,'P4':(U(0,gross) if delay is None else np.full(N,delay))*slip*s,'P2':rng.normal(q8['bn'],q8['sd'],N),'P5':6.7*s}
    con=(U(.3,.7)/.5)*(U(.25,.75)/.5); X['A1']=.004*GDP*(1/3+2/3*con)*U(.5,1.2); X['A2']=U(.003,.005)*GDP; X['A3']=U(.001,.002)*GDP; X['total']=X['P1']+X['P3']+X['P4']; return X
def out(X): 
    r={k:summ(v)|{'pct_gdp':[100*z/GDP for z in np.percentile(v,[5,50,95])]} for k,v in X.items()}; r['total_mean_without_homes_share']=float(1-X['P1'].mean()/X['total'].mean()); r|={a+'_beats_total':float((X[a]>X['total']).mean()) for a in('A1','A2','A3')}|{'below_tenth':float((X['total']<.001*GDP).mean()),'above_zero':float((X['total']>0).mean())}; return r
R={'gdp':GDP,'homes':H,'slip_per_year':slip,'gross_bn':gross,'effects':eff,'report':out(draw()),'variants':{}}
for k,kw in {**{f'homes: {n}':dict(e=e) for n,e in eff.items()},'homes: councils with a recent plan only':dict(stock=H['england_m']-H['old_or_none_all_m']),'homes: every council':dict(stock=H['england_m']),'delay: no costs put off':dict(delay=gross),'delay: costs put off cancel it':dict(delay=0.),'wider saving':dict(wide=True),'a tenth delivered':dict(share=.1),'all delivered':dict(share=1.)}.items():
    X=draw(**kw); z=out(X); R['variants'][k]={'P1':z['P1']['mid'],'P3':z['P3']['mid'],'P4':z['P4']['mid'],'total':z['total']['mid'],'lo':z['total']['lo'],'hi':z['total']['hi'],'pct':z['total']['pct_gdp'][1],'A2_beats':z['A2_beats_total'],'A1_beats':z['A1_beats_total']}
c=L('M13','main')['city']; a9=L('M9','part_a_added')['no_london_orbit']; R['city']={'high_bn':c['worth_bn'],'low_bn':c['gdp_share_pct']/100*GDP*a9['anchor1']['shortfall'],'low2_bn':c['gdp_share_pct']/100*GDP*a9['anchor2']['shortfall']}; R['planning_uncut_bn']=.004*GDP
print({k:{a:round(b,2) for a,b in v.items() if a in('lo','mid','hi','mean')}|{'pct':round(v['pct_gdp'][1],3)} for k,v in R['report'].items() if isinstance(v,dict)}); print({k:round(v,3) for k,v in R['report'].items() if not isinstance(v,dict)}); print(pd.DataFrame(R['variants']).T.round(2).to_string()); print(R['city'],R['planning_uncut_bn'],slip)
json.dump(R,open('models/M13/results/second_review.json','w'),indent=1,default=float)
