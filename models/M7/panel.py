"""M7 step 2: authority-by-year panel."""
import sys, re, numpy as np, pandas as pd
sys.path.insert(0,'models/M2'); sys.path.insert(0,'models/M7'); import ods
R='data/raw/'
def num(s):
    try: return float(str(s).replace(',','').strip())
    except ValueError: return np.nan
def decisions(codes):
    f=R+'mhclg_planning/PS2_202609.csv'; h=pd.read_csv(f,skiprows=2,nrows=0,encoding='cp1252').columns
    want={'gM':'Total granted; major dwellings (all)','rM':'Total refused; major dwellings (all)','gH':'Total granted; (other) householder developments (all)','rH':'Total refused; (other) householder developments (all)'}
    miss=[v for v in want.values() if v not in h]; assert not miss,(miss,[c for c in h if 'ouseholder' in c][:6])
    p=pd.read_csv(f,skiprows=2,dtype=str,encoding='cp1252',usecols=[2,3]+[list(h).index(v) for v in want.values()])
    p=p.rename(columns={v:k for k,v in want.items()}|{p.columns[0]:'code',p.columns[1]:'q'}); p=p[p.code.isin(codes)].copy()
    y=p.q.str[:4].astype(int); p['fy']=y-(p.q.str[-1]=='1')
    for k in want: p[k]=p[k].map(num)
    p=p[(p.fy>=2001)&(p.fy<=2025)]
    g=p.groupby(['code','fy']).agg(nq=('q','nunique'),**{k:(k,lambda s:s.sum(min_count=1)) for k in want}).reset_index(); return g
def table(f,sheet,ccol,hdrcell):
    r=ods.read(R+f'mhclg_supply/{f}.ods',sheet); h=next(q for q in r if hdrcell in [str(c) for c in q]); out=[]
    cols=[(i,str(c)) for i,c in enumerate(h)]; return r,cols
ALIAS={'E08000016':'E08000038','E08000019':'E08000039'}   # Barnsley and Sheffield were recoded; the supply tables hold the old codes
def supply(codes):
    a=lambda c: ALIAS.get(str(c),str(c))
    r,cols=table('LT122',3,3,'Current ONS code'); yrs=[(i,int(re.match(r'(\d{4})-\d\d',c).group(1))) for i,c in cols if re.match(r'\d{4}-\d\d',c)]
    na=[(a(q[3]),y,num(q[i])) for q in r if len(q)>5 and a(q[3]) in codes for i,y in yrs if i<len(q)]
    r=ods.read(R+'mhclg_supply/LT125.ods',4); h=next(q for q in r if sum(bool(re.search(r'(20\d\d)',str(c))) for c in q)>10)
    ys=[(i,int(re.search(r'(20\d\d)',str(c)).group(1))) for i,c in enumerate(h) if re.search(r'(20\d\d)',str(c))]
    st=[(a(q[1]),y,num(q[i])) for q in r if len(q)>5 and a(q[1]) in codes for i,y in ys if i<len(q)]
    N=pd.DataFrame(na,columns=['code','fy','net']).dropna(); d=N.groupby(['code','fy']).net; assert (d.max()-d.min()<1).all()
    return d.first().reset_index(),pd.DataFrame(st,columns=['code','fy','stock']),ys
def build():
    U=pd.read_csv('models/M7/results/units.csv'); C=set(U.code); D=decisions(C); N,S,ys=supply(C)
    X=U.merge(pd.DataFrame({'fy':range(2001,2026)}),how='cross'); X=X[(X.fy>=X.y0)&(X.fy<=X.y1)]
    X=X.merge(D,on=['code','fy'],how='left').merge(N,on=['code','fy'],how='left').merge(S,on=['code','fy'],how='left')
    X.loc[X.nq<4,['gM','rM','gH','rH']]=np.nan           # part-years (e.g. the year of abolition) are not used
    n=X.gM+X.rM; X['Y1']=np.where(n>=3,100*X.rM/n,np.nan); X['Y2']=1000*X.net/X.stock; X['Y3']=1000*X.gM/X.stock; m=X.gH+X.rH; X['P1']=np.where(m>=3,100*X.rH/m,np.nan)
    return X,ys
if __name__=='__main__':
    X,ys=build(); X.to_csv('models/M7/results/panel.csv',index=False); print(len(X),'rows',X.code.nunique(),'authorities; stock years',ys[0][1],ys[-1][1])
    print('non-missing by year\n',X.groupby('fy')[['Y1','Y2','Y3','P1','net','stock']].count().T.to_string()); print('England check: net additions summed over units',X.groupby('fy').net.sum().round(0).to_dict())
