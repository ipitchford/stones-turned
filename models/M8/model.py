"""M8: where new homes go. Spatial equilibrium in proportional changes (closed form), scenarios, Monte Carlo and backtest."""
import sys, json, re, glob, numpy as np, pandas as pd
sys.path.insert(0,'models/M2'); sys.path.insert(0,'models/M7'); import ods; from panel import supply, num
A2={'E08000016':'E08000038','E08000019':'E08000039'}; fix=lambda c:A2.get(c,c)
CITY={'London':r'TLI','Greater Manchester':r'TLD3[3-7]','West Midlands':r'TLG3[1-9]','West Yorkshire':r'TLE4\d','South Yorkshire':r'TLE3\d','Merseyside':r'TLD7\d','North East cities':r'TLC4\d','West of England':r'TLK(51|52|61)'}
PRE={'County Durham':'Chester-le-Street|Derwentside|Durham|Easington|Sedgefield|Teesdale|Wear Valley','Northumberland':'Alnwick|Berwick-upon-Tweed|Blyth Valley|Castle Morpeth|Tynedale|Wansbeck','Cheshire East':'Congleton|Crewe and Nantwich|Macclesfield','Cheshire West and Chester':'Chester|Ellesmere Port and Neston|Vale Royal','Shropshire':'Bridgnorth|North Shropshire|Oswestry|Shrewsbury and Atcham|South Shropshire','Bedford':'Bedford','Central Bedfordshire':'Mid Bedfordshire|South Bedfordshire','Cornwall':'Caradon|Carrick|Kerrier|North Cornwall|Penwith|Restormel','Wiltshire':'Kennet|North Wiltshire|Salisbury|West Wiltshire','Bournemouth, Christchurch and Poole':'Bournemouth|Christchurch|Poole','Dorset':'East Dorset|North Dorset|Purbeck|West Dorset|Weymouth and Portland','East Suffolk':'Suffolk Coastal|Waveney','West Suffolk':'Forest Heath|St Edmundsbury','Buckinghamshire':'Aylesbury Vale|Chiltern|South Bucks|Wycombe','North Northamptonshire':'Corby|East Northamptonshire|Kettering|Wellingborough','West Northamptonshire':'Daventry|Northampton|South Northamptonshire','Cumberland':'Allerdale|Carlisle|Copeland','Westmorland and Furness':'Barrow-in-Furness|Eden|South Lakeland','North Yorkshire':'Craven|Hambleton|Harrogate|Richmondshire|Ryedale|Scarborough|Selby','Somerset':'Mendip|Sedgemoor|South Somerset|Taunton Deane|West Somerset|Somerset West and Taunton'}
def series():
    """homes and net additions by council on 2024 boundaries; merged councils are summed from their former districts for the years before the merger"""
    cl=lambda n:re.sub(r'\s+(UA|\(Met.*\)|\[.*\])$','',re.sub(r'[\u2019]',"'",str(n)).replace('&','and').replace('St. ','St ')).strip().lower(); back={}
    for new,o in PRE.items():
        for q in o.split('|'): back[q.lower()]=new
    out=[]
    for f,sh,pat in (('LT125',4,r'(20\d\d)'),('LT122',3,r'(20\d\d)-\d\d')):
        r=ods.read(f'data/raw/mhclg_supply/{f}.ods',sh); h=next(q for q in r if sum(bool(re.search(pat,str(c))) for c in q)>10); ys=[(i,int(re.search(pat,str(c)).group(1))) for i,c in enumerate(h) if re.search(pat,str(c))]; rows=[]
        for q in r:
            c=[str(x) for x in q[:8]]; code=[fix(x) for x in c if re.fullmatch(r'E0[6-9]\d{6}',x)]
            nm=[cl(x) for x in c if x and x[0]!='[' and not re.fullmatch(r'-?[\d.,]+|E\d+|\d{2}[A-Z]{2}|[A-Z]\d{4}',x)]
            for i,y in ys:
                if i<len(q) and num(q[i])==num(q[i]): rows.append((code[-1] if code else '',nm[-1] if nm else '',y,num(q[i])))
        out.append(pd.DataFrame(rows,columns=['code','nm','y','v']))
    return out,back
def data():
    L=json.load(open('data/raw/ons_lookup_lad24_itl325/lookup.json')); L=[x.get('attributes',x) for x in (L.get('features') if isinstance(L,dict) else L)]; ck=lambda p:next(k for k in L[0] if re.match(p,k))
    m=pd.DataFrame([(fix(x[ck('LAD24CD')]),x[ck('LAD24NM')],x[ck('ITL325CD')],x[ck('ITL325NM')]) for x in L],columns=['code','lad','itl','itln']); m=m[m.code.str.startswith('E')].drop_duplicates('code')
    def area(r):
        for k,p in CITY.items():
            if re.match(p,r.itl): return k
        return r.itln
    m['area']=m.apply(area,axis=1); C=set(m.code)
    (S,N),back=series(); byname=dict(zip(m.lad,m.code)); got=[]
    for F in (S,N):
        own=F[F.code.isin(C)].drop_duplicates(['code','y']); have=set(zip(own.code,own.y)); o=F[F.nm.isin(back)&~F.code.isin(C)&(F.code!='')].drop_duplicates(['nm','y']).copy(); o['new']=o.nm.map(back).map(byname)
        cnt=o.groupby(['new','y']).agg(v=('v','sum'),n=('nm','nunique')).reset_index(); cnt=cnt[[(a,b) not in have for a,b in zip(cnt.new,cnt.y)]]; got.append(pd.concat([own[['code','y','v']],cnt.rename(columns={'new':'code'})[['code','y','v']]]).pivot(index='code',columns='y',values='v'))
    st=got[0]; st.columns=[f'H{c}' for c in st]; X_na=got[1]; na=X_na[[y for y in range(2015,2025)]].sum(axis=1,min_count=10).rename('na10')
    p=pd.read_csv('data/raw/nomis_pop/pop_lad.csv'); p=p[p.C_AGE_NAME=='All Ages']; p['code']=p.GEOGRAPHY_CODE.map(fix); p=p.pivot_table(index='code',columns='DATE_NAME',values='OBS_VALUE'); p.columns=[f'L{c}' for c in p]
    f='data/raw/ons_productivity_lad/labourproductivitylad2026.xlsx'
    def t(sh,pre):
        d=pd.read_excel(f,sheet_name=sh,header=None); h=next(i for i in range(8) if sum(bool(re.search(r'20[012]\d',str(v))) for v in d.iloc[i])>10); cc=next(j for j in range(5) if d[j].astype(str).str.match(r'E0[6-9]').sum()>100); o=d.iloc[h+1:].copy(); o['code']=o[cc].astype(str).map(fix); o=o[o.code.str.match(r'E0[6-9]')].set_index('code'); y={j:int(re.search(r'20[012]\d',str(d.iloc[h,j])).group(0)) for j in d.columns if re.search(r'20[012]\d',str(d.iloc[h,j]))}; o=o[list(y)].apply(pd.to_numeric,errors='coerce'); o.columns=[f'{pre}{v}' for v in y.values()]; return o
    W=t('B3','W'); J=t('Productivity Jobs','J')
    hp=glob.glob('data/raw/ons_hp_earnings/*.xlsx')[0]
    def a(sh,pre):
        d=pd.read_excel(hp,sheet_name=sh,header=1); d['code']=d['Local authority code'].map(fix); d=d.set_index('code'); c={k:int(str(k).split()[-1][:4]) for k in d.columns if re.search(r'(19|20)\d\d',str(k))}; d=d[list(c)].apply(pd.to_numeric,errors='coerce'); d.columns=[f'{pre}{v}' for v in c.values()]; return d
    X=m.set_index('code').join([st,na,p,W,J,a('5a','P'),a('5c','R')]); r=ods.read('data/raw/mhclg_lhn/lhn_outcome_new_method.ods',0); X.attrs['lhn_rows']=r
    lh={}
    for sh in range(6):
        try: r=ods.read('data/raw/mhclg_lhn/lhn_outcome_new_method.ods',sh)
        except IndexError: break
        for q in r:
            for i,c in enumerate(q[:4]):
                if re.fullmatch(r'E0[6-9]\d{6}',str(c)): lh.setdefault(fix(c),[num(x) for x in (q[i+3:i+5]+[''])[:2]])
    X['lhn']=[lh.get(c,[np.nan]*2)[1] for c in X.index]; X['lhn_prev']=[lh.get(c,[np.nan]*2)[0] for c in X.index]; return X
def agg(X,y,yh=None):
    yh=yh or y; g=X.groupby('area'); D=pd.DataFrame({'L':g[f'L{y}'].sum(),'H':g[f'H{yh}'].sum(),'J':g[f'J{y}'].sum()}); D['Y']=(X[f'W{y}']*X[f'J{y}']).groupby(X.area).sum(); D['W']=D.Y/D.J; D['P']=(X[f'P{y}']*X[f'H{yh}']).groupby(X.area).sum()/D.H; return D
CEN=dict(b=.33,t=3.,z=.04,d=.05)
def solve(D,Hn,b,t,z,d,wx=None):
    """returns proportional changes. wx: outside change in log wages, for the backtest"""
    s=(D.L/D.L.sum()).to_numpy(); h=np.log(Hn/D.H.to_numpy()); e=z-d; wx=0*h if wx is None else wx
    k=1+t*b-t*(1-b)*e; l=(t*b*h+t*(1-b)*wx)/k; l=l-np.log((s*np.exp(l)).sum()); w=e*l+wx; p=w+l-h; y=(D.Y/D.Y.sum()).to_numpy(); u=(s*np.exp(t*(w-b*p))).sum()**(1/t)
    return dict(l=l,w=w,p=p,gdp=(y*np.exp(w+l)).sum()-1,real=u-1,rent=(s*np.exp(p)).sum()-1)
def scen(X,D,tot=1.5e6,cap=.15):
    st=X.H2025; aff=X[[f'R{y}' for y in range(2021,2026)]].mean(axis=1); q=D.sort_values('W',ascending=False); top=q.index[(q.H.cumsum()-q.H)/q.H.sum()<.2]; city8=[k for k in CITY if k!='London']; nott=X[X.itl.isin(['TLF14','TLF16'])].area.unique().tolist()
    S={'past':X.na10.clip(lower=0),'method':X.lhn,'stock':st,'unaffordable':st*(aff-5).clip(lower=0),'productive':st*X.area.isin(top),'cities':st*X.area.isin(city8+nott)}; out={}
    for k,v in S.items():
        a=v.fillna(0).groupby(X.area).sum().reindex(D.index); add=tot*a/a.sum(); room=cap*D.H
        for _ in range(200):
            over=(add-room).clip(lower=0).sum(); add=np.minimum(add,room)
            if over<1: break
            f=(a*(add<room)); f=f if f.sum()>0 else D.H*(add<room); add=add+over*f/f.sum()
        assert abs(add.sum()-tot)<5; out[k]=(D.H+add).to_numpy()
    return out,list(top),nott
if __name__=='__main__':
    X=data(); D=agg(X,2024,2025); print('councils',len(X),'areas',len(D),'missing cells',D.isna().sum().sum(),X[['H2025','L2024','W2024','J2024','P2024','na10','lhn']].isna().sum().to_dict()); off={2004:21684360.26,2014:23390000,2025:25826351}; assert abs(X.H2004.sum()-off[2004])<50 and abs(X.H2025.sum()-off[2025])<50,(X.H2004.sum(),X.H2025.sum()); print('national checks: 2004, 2014 homes',X.H2004.sum(),X.H2014.sum(),'gaps',X[['H2004','H2014','na10','lhn']].isna().sum().to_dict(),X[X.H2004.isna()].lad.tolist()); print('totals: homes',X.H2025.sum(),'net additions 10y',X.na10.sum(),'need figure',X.lhn.sum(),'previous',X.lhn_prev.sum())
    assert abs(X.na10.sum()-2260037)<1,X.na10.sum()      # England total of net additions, 2015-16 to 2024-25; three former districts with a negative year had been lost (corrected 2026-12-23)
    S,top,nott=scen(X,D); print('top fifth by output per job:',top); rng=np.random.default_rng(8); draws=[dict(b=rng.uniform(.25,.4),t=rng.uniform(1,6),z=rng.uniform(.02,.06),d=rng.uniform(0,.13)) for _ in range(2000)]
    dear=(D.P/D.W).sort_values(ascending=False).index; cs=D.H.reindex(dear).cumsum()/D.H.sum(); dear=D.index.isin(cs.index[(cs-D.H.reindex(dear)/D.H.sum())<.2]); lon=D.index=='London'; sw=(D.L/D.L.sum()).to_numpy(); GDP=float(X.eval('W2024*J2024').sum()/1e9)
    def rep(k,par):
        r=solve(D,S[k],**par); f=lambda m:(sw[m]*np.exp(r['p'][m])).sum()/sw[m].sum()-1; return np.array([r['gdp'],r['real'],r['rent'],f(lon),f(dear)])*100
    R={'gva_bn':GDP,'top':top,'areas':len(D)}; nm=['output','real income','rent','rent London','rent dearest fifth']
    for k in S:
        c=rep(k,CEN); dd=np.array([rep(k,q) for q in draws]); b0=rep('past',CEN); bd=np.array([rep('past',q) for q in draws]); df=np.percentile(dd-bd,[5,95],axis=0)
        R[k]={n:{'level':float(c[i]),'vs_past':float((c-b0)[i]),'lo':float(df[0][i]),'hi':float(df[1][i])} for i,n in enumerate(nm)}; R[k]['homes_london']=float((S[k]-D.H.to_numpy())[lon].sum()); print(f"{k:13s} London homes {R[k]['homes_london']/1e3:.0f}k | "+' | '.join(f"{n} {c[i]:+.3f} ({(c-b0)[i]:+.3f} [{df[0][i]:+.3f},{df[1][i]:+.3f}])" for i,n in enumerate(nm))+f" | £bn {(c-b0)[0]/100*GDP:.2f}")
    # backtest
    def bt(y0,y1,t):
        a,b_=agg(X,y0),agg(X,y1); wx=np.log(b_.W/a.W).to_numpy(); r=solve(a,b_.H.to_numpy(),CEN['b'],t,0,0,wx=wx); n=np.log(b_.L.sum()/a.L.sum()); act=np.log(b_.L/a.L).to_numpy(); pr=r['l']+n; h=np.log(b_.H/a.H).to_numpy(); hh=h-np.log((a.L/a.L.sum()*np.exp(h)).sum())+n; wt=(a.L/a.L.sum()).to_numpy(); e=lambda q:float(np.sqrt((wt*(act-q)**2).sum())*100); pc=np.log(b_.P/a.P).to_numpy()
        from scipy.stats import spearmanr
        return dict(period=[y0,y1],t=t,rmse_model=e(pr),rmse_uniform=e(n),rmse_homes=e(hh),price_rank_corr=float(spearmanr(r['p'],pc)[0]),corr_l=float(np.corrcoef(act,pr)[0,1]))
    R['backtest']=[bt(2004,2024,3.)]; ts=np.linspace(.25,8,63); best=min(ts,key=lambda q:bt(2004,2014,q)['rmse_model']); R['backtest'].append(bt(2004,2014,float(best))); R['backtest'].append(bt(2014,2024,float(best)))
    for q in R['backtest']: print(q)
    json.dump(R,open('models/M8/results/main.json','w'),indent=1)
