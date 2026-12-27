"""M13: gain, cost and rank of the main proposals beside the alternatives. Follows PREREG.md."""
import sys, json, re, numpy as np, pandas as pd, openpyxl
sys.path.insert(0,'models/M7'); import crosswalk as CW, panel as PN
rng=np.random.default_rng(13); N=20000; U=lambda a,b:rng.uniform(a,b,N)
# UK GDP 2024, current prices
f='data/raw/ons_gdp_lad/regionalgrossdomesticproductgdplocalauthorities.xlsx'
def tab(t): d=pd.read_excel(f,sheet_name=t,header=1); d.columns=[str(c).strip()[:4] if re.match(r'\d{4}',str(c).strip()) else str(c).strip() for c in d.columns]; return d.set_index([c for c in d.columns if 'code' in c.lower()][0])['2024'].apply(pd.to_numeric,errors='coerce')
p,h=tab('Table 6'),tab('Table 7'); k=p.index.astype(str).str.match(r'(E0[6-9]|W06|S12|N09)'); GDP=float((p[k]*h[k]).sum()/1e9)
def coverage():
    """homes in councils with no adopted plan, or one more than five years old, at December 2026"""
    wb=openpyxl.load_workbook('data/raw/pins_localplans/strategic_202612.xlsx',read_only=True); r=[x for x in wb['Core Strategies'].iter_rows(values_only=True,min_row=2) if x[0]]
    d=pd.DataFrame([(str(x[0]).strip(),x[5]) for x in r],columns=['name','ad']); d['ad']=pd.to_datetime(d.ad,errors='coerce'); return d
def summ(x): q=np.percentile(x,[5,50,95]); return dict(lo=float(q[0]),mid=float(q[1]),hi=float(q[2]),mean=float(np.mean(x)),pos=float(np.mean(x>0)))
def run(homes_m,share=None,p2=(3.7,1.65)):
    s=lambda: U(0,1) if share is None else np.full(N,share); X={}
    nh=rng.normal(.42,.47,N)*homes_m*1e3; X['P1']=nh*60e3/1e9+nh*10*(2e9/170e3)/1e9
    X['P2']=rng.normal(*p2,N); X['P3']=239.9/10*U(.10,.25)*s(); X['P4']=9.9/10*1.6*s(); X['P5']=6.7*s()
    con=(U(.3,.7)/.5)*(U(.25,.75)/.5); X['A1']=.004*GDP*(1/3+2/3*con)*U(.5,1.2); X['A2']=U(.003,.005)*GDP; X['A3']=U(.0005,.002)*GDP; return X
def homes_without_plan():
    L,P,X=CW.crosswalk(); last=X.dropna(subset=['adopted']).groupby('code').adopted.max(); L=L[L.y1>=2025].copy(); L['last']=L.code.map(last)
    C=set(L.code); n,S,ys=PN.supply(C); st=S.dropna().sort_values('fy').groupby('code').stock.last(); L['stock']=L.code.map(st); cut=pd.Timestamp('2021-12-23')
    old=L['last'].isna()|(L['last']<cut); return dict(councils=len(L),never=int(L['last'].isna().sum()),older=int((L['last']<cut).sum()),current=int((L['last']>=cut).sum()),stock_all_m=float(L.stock.sum()/1e6),stock_old_m=float(L[old].stock.sum()/1e6),missing_stock=int(L.stock.isna().sum()))
def corrected(homes_m,share=None,cut=True,wide=False,grid=None):
    """After review (2026-12-23). In the 2035 total: P1, P3 and P4. Beside it: where homes go (P2), which the report asks to have examined and does not propose; and the grid (P5), whose published cost is for 2030."""
    s=lambda: U(0,1) if share is None else np.full(N,share); X={}; h=json.load(open('models/M7/results/main.json'))['Y2']['head']; q=json.load(open('models/M8/results/increment.json')); D=json.load(open('models/M12/results/added.json')); d=float(D['delay_checked']['loss_bn'])
    nh=rng.normal(h['est'],h['se'],N)*homes_m*1e3; X['P1']=nh*60e3/1e9+nh*10*(2e9/170e3)/1e9
    X['P3']=(18.6*U(.10,.25) if wide else U(1,2))*s(); X['P4']=d/10*D['slip']['mean']*s()      # NIC's own figure for the saving, transport alone; wide: 10% to 25% of this year's forecast spending on the infrastructure list
    X['P2']=rng.normal(float(q['bn']),q['sd'],N); X['P5']=(6.7 if grid is None else grid)*s()
    con=(U(.3,.7)/.5)*(U(.25,.75)/.5); X['A1']=.004*GDP*(1/3+2/3*con)*(U(.5,1.2) if cut else 1); X['A2']=U(.003,.005)*GDP; X['A3']=U(.0005,.0015)*GDP; return X      # A3 centred on the 0.1% in the source
if __name__=='__main__':
    H=homes_without_plan(); print(H); R={'gdp_2024':GDP,'coverage':H}; own=['P1','P2','P3','P4','P5']; cost={'P1':0,'P2':0,'P3':0,'P4':0,'P5':0,'A1':0,'A2':20.,'A3':10.935}
    q=json.load(open('models/M8/results/increment.json')); now=(q['bn'],q['sd'])   # added after the results: P2 against the need formula already in force
    for lab,sh,p2 in (('main',None,(3.7,1.65)),('tenth',.1,(3.7,1.65)),('half',.5,(3.7,1.65)),('current',None,now),('current_tenth',.1,now)):
        X=run(H['stock_old_m'],sh,p2); T=sum(X[c] for c in own); E=X['P1']+X['P2']; r={k:summ(v)|{'pct_gdp':[100*q/GDP for q in np.percentile(v,[5,50,95])],'cost':cost[k]} for k,v in X.items()}; r['total']=summ(T)|{'pct_gdp':[100*q/GDP for q in np.percentile(T,[5,50,95])]}; r['evidenced']=summ(E)|{'pct_gdp':[100*q/GDP for q in np.percentile(E,[5,50,95])]}
        M=np.column_stack([X[k] for k in X]); rk=(-M).argsort(1).argsort(1); r['rank_first']={k:float((rk[:,i]==0).mean()) for i,k in enumerate(X)}; r['top_three']={k:float((rk[:,i]<3).mean()) for i,k in enumerate(X)}
        r['share_assumed']=float(1-E.mean()/T.mean()); r['A1_beats_total']=float((X['A1']>T).mean()); r['A2_beats_total']=float((X['A2']>T).mean()); r['A3_beats_total']=float((X['A3']>T).mean()); R[lab]=r
        print('\n==',lab); print(pd.DataFrame({k:dict(low=v['lo'],mid=v['mid'],high=v['hi'],pct=v['pct_gdp'][1],cost=v.get('cost')) for k,v in r.items() if isinstance(v,dict) and 'mid' in v}).T.round(2).to_string()); print({k:(round(v,2) if isinstance(v,float) else {a:round(b,2) for a,b in v.items()}) for k,v in r.items() if k in('rank_first','top_three','share_assumed','A1_beats_total','A2_beats_total','A3_beats_total')})
    # ---- corrected version, used in the report
    C={}
    for lab,kw in (('report',{}),('tenth',dict(share=.1)),('all',dict(share=1.)),('reforms_uncut',dict(cut=False)),('wider_saving',dict(wide=True))):
        X=corrected(H['stock_old_m'],**kw); T=X['P1']+X['P3']+X['P4']; r={k:summ(v)|{'pct_gdp':[100*q/GDP for q in np.percentile(v,[5,50,95])]} for k,v in X.items()}|{k:summ(v)|{'pct_gdp':[100*q/GDP for q in np.percentile(v,[5,50,95])]} for k,v in (('total',T),('total_with_P2',T+X['P2']),('total_with_P2_P5',T+X['P2']+X['P5']))}
        r['share_assumed']=float(1-X['P1'].mean()/T.mean()); r|={k+'_beats_total':float((X[k]>T).mean()) for k in('A1','A2','A3')}|{k+'_beats_total_with_P2':float((X[k]>T+X['P2']).mean()) for k in('A1','A2','A3')}
        M=np.column_stack([X[k] for k in X]); rk=(-M).argsort(1).argsort(1); r['median_rank']={k:float(np.median(rk[:,i])+1) for i,k in enumerate(X)}; r['rank_first']={k:float((rk[:,i]==0).mean()) for i,k in enumerate(X)}; C[lab]=r
        print('\n== corrected',lab); print(pd.DataFrame({k:dict(low=v['lo'],mid=v['mid'],high=v['hi'],pct=v['pct_gdp'][1]) for k,v in r.items() if isinstance(v,dict) and 'mid' in v}).T.round(2).to_string()); print({k:(round(v,2) if isinstance(v,float) else v) for k,v in r.items() if k in('share_assumed','rank_first') or 'beats' in k})
    C['per_1bn']={'A2':C['report']['A2']['mid']/20,'A3':C['report']['A3']['mid']/10.935}; C['monitor_10m']={'grid_2030_pct':100*.010/6.7,'nic_saving_pct':100*.010/1.5}; R['corrected']=C; print(C['per_1bn'],C['monitor_10m'])
    per={'A2':R['main']['A2']['mid']/20,'A3':R['main']['A3']['mid']/10.935}; pots={'P3':239.9/10*.175,'P4':9.9/10*1.6,'P5':6.7}; R['breakeven']={'gain_per_1bn':per,'pots':pots,'share_to_match_1bn_A2':{k:per['A2']/v for k,v in pots.items()},'share_to_match_1bn_A3':{k:per['A3']/v for k,v in pots.items()},'monitor_10m_share':{k:.010/v for k,v in pots.items()}}; print(json.dumps(R['breakeven'],indent=0))
    # shortfall is the gain relative to the eight cities' actual output, so worth = their share of UK GDP x 2024 GDP x shortfall
    a=json.load(open('models/M9/results/part_a.json'))['main']; sh=json.load(open('models/M9/results/part_a_added.json'))['eight_pct_national_gdp']/100
    w=lambda q:float(sh*GDP*q); R['city']={'gdp_share_pct':100*sh,'shortfall_pct':100*a['anchor1']['shortfall'],'worth_bn':w(a['anchor1']['shortfall']),'worth_ci_bn':[w(q) for q in a['anchor1_ci']],'worth2_bn':w(a['anchor2']['shortfall']),'worth2_ci_bn':[w(q) for q in a['anchor2_ci']],'per_point_bn':sh*GDP/100}; print(R['city']); json.dump(R,open('models/M13/results/main.json','w'),indent=1,default=float)
