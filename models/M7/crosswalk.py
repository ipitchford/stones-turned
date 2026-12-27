"""M7 step 1: plan rows -> planning authorities. Uses names, codes and dates only; reads no outcome."""
import re, json, pandas as pd
R='data/raw/'
def norm(s):
    s=str(s).lower().replace('&',' ').replace('-',' ').replace('.',' ').replace(',',' ')
    return re.sub(r'[^a-z]','',re.sub(r'\b(district|borough|city|county|council|metropolitan|royal|london|of|the|unitary|authority|mbc|bc|dc|cc|and|upon)\b','',s))
def lpas():
    p=pd.read_csv(R+'mhclg_planning/PS2_202609.csv',skiprows=2,dtype=str,usecols=[0,1,2,3],encoding='cp1252')
    p.columns=['region','name','code','q']; y=p.q.str[:4].astype(int); m=p.q.str[-1].astype(int)
    p['fy']=y-(m==1)            # quarter 1 (Jan-Mar) belongs to the previous financial year
    p=p[(p.fy>=2001)&(p.fy<=2025)]
    p=p[(p.region!='National Parks')&~p.name.str.contains('National Park|Development Corporation|Partnership',case=False)]
    g=p.groupby('code').agg(name=('name','last'),region=('region','last'),y0=('fy','min'),y1=('fy','max'),ny=('fy','nunique')).reset_index()
    return g
def plans():
    x=pd.read_excel(R+'pins_localplans/strategic_202612.xlsx',header=0); x.columns=[c.strip() for c in x.columns]
    x=x[x['Local Council'].notna()].copy(); x['name']=x['Local Council'].str.replace('\n',' ').str.strip()
    x['adopted']=pd.to_datetime(x['Adopted'],errors='coerce'); x['review']=x['Review of Plan'].astype(str).str.upper().eq('YES')
    x=x[~x.name.str.contains('National Park')]      # park authorities are not councils: Northumberland and New Forest councils had been given their parks' plans (corrected 2026-12-23)
    return x[['name','adopted','review']].reset_index(drop=True)
GM=['Bolton','Bury','Manchester','Oldham','Rochdale','Salford','Tameside','Trafford','Wigan']
# row-name fragment -> authorities, for rows whose name is not simply one authority's name (hand-written from names only)
JOINT={'South East Lincs':['Boston','South Holland'],'Daventry Dictrict':['Daventry'],'Places for Everyone':GM,'Central Lincs':['North Kesteven','Lincoln','West Lindsey'],
 'Greater Norwich Local Plan':['Broadland','Norwich','South Norfolk'],'Joint North Essex (Colchester':['Braintree'],'Colchester BC (Joint':['Colchester'],'Tendring District Council (Joint':['Tendring'],
 'Copeland':['Copeland'],'South Worcestershire':['Malvern Hills','Worcester','Wychavon'],'Wirral Local Plan':['Wirral'],'South Buckinghamshire District Council':['South Bucks'],
 'Plymouth City Council, Plymouth':['Plymouth'],'South Hams District Council, Plymouth':['South Hams'],'West Devon Borough Council, Plymouth':['West Devon'],'Winchester City Council (inc':['Winchester'],
 'Milton Keynes Council (Plan':['Milton Keynes'],'North West Leicestershire District Council - Local Plan - Review':['North West Leicestershire'],'Wandsworth, London Borough of - Core':['Wandsworth'],'City of London Review':['City of London'],
 'Westminster, City of':['Westminster'],'Broadland District Council (Rev':['Broadland'],'Norwich City Council (Rev':['Norwich'],'South Norfolk Council (Rev':['South Norfolk']}
def crosswalk():
    L=lpas(); L=L[L.ny>=10].copy(); L['k']=L.name.map(norm); byk=dict(zip(L.k,L.code)); byn=dict(zip(L.name,L.code)); P=plans(); out=[]
    for r in P.itertuples():
        k=norm(r.name); hit=[byk[k]] if k in byk else None
        if hit is None:
            j=[v for f,v in JOINT.items() if f in r.name]
            if j:
                miss=[n for n in j[0] if n not in byn]; assert not miss,(r.name,miss); hit=[byn[n] for n in j[0]]
            else:                       # a review or part-review: the authority's name starts the row
                h=[c for n,c in byn.items() if r.name.lower().startswith(n.lower()+' ') or r.name.lower().startswith(n.lower()+',')]
                hit=h if len(h)==1 else []
        for c in hit: out.append((c,r.name,r.adopted,r.review))
    X=pd.DataFrame(out,columns=['code','row','adopted','review']).merge(L[['code','name','region','y0','y1']],on='code'); return L,P,X
if __name__=='__main__' and '--build' in __import__('sys').argv:
    L,P,X=crosswalk(); X=X.dropna(subset=['adopted']); X['fy']=X.adopted.dt.year-(X.adopted.dt.month<4); X=X[X.adopted<'2026-04-01']
    F=X.sort_values('adopted').groupby('code').agg(first=('adopted','first'),g=('fy','first'),row=('row','first')); T=L.drop(columns='k').merge(F,on='code',how='left')
    X[['code','name','row','adopted','fy','review']].to_csv('models/M7/results/plan_events.csv',index=False); T.to_csv('models/M7/results/units.csv',index=False)
    used=set(X.row); print('authorities',len(T),'with adoption',T.g.notna().sum()); print('never:',T[T.g.isna()].name.tolist()); print('cohorts',T.g.value_counts().sort_index().astype(int).to_dict())
    print('adopted rows not used:',[(n,str(a)[:10]) for n,a in zip(P.name,P.adopted) if pd.notna(a) and a<pd.Timestamp('2026-04-01') and n not in used])
elif __name__=='__main__':
    L,P=lpas(),plans(); print(len(L),'authorities;',(L.ny>=10).sum(),'with 10+ years'); K={norm(n) for n in L.name}
    P['hit']=P.name.map(norm).isin(K)
    for r in P[~P.hit].itertuples(): print(f"{r.Index}\t{r.name}\t{str(r.adopted)[:10]}\t{'R' if r.review else ''}")
