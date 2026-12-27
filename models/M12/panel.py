"""M12 step 1: one row per project per release, projects linked by ID and by normalised name."""
import sys, re, json, csv, pathlib, datetime as dt, collections
sys.path.insert(0,'models/M4'); from estimate import read_csv, records, pick, pdate, norm, DATA
import pandas as pd
SNAP={2012:2012.72,2013:2013.72,2014:2014.72,2015:2015.72,2016:2016.72,2017:2017.72,2018:2018.72,2019:2019.72,2021:2021.22,2022:2022.22,2023:2023.22,2024:2024.22,2025:2025.22,2026:2026.22}   # September to 2019, then March
def vint(name,page):
    if 'nista-major-projects-annual-report-2025-26' in page or '2025-26' in name: return 2026
    if 'nista-annual-report-2024-2025' in page or '2024-25' in name or '2025-20' in name: return 2025
    t=name.split('_',1)[-1]; g=re.search(r'-(20\d\d)(?:-+\d)?$',page)      # the page for year Y carries the data of September Y-1 (corrected 2026-12-23: file names alone misdated five files)
    if g and 2013<=int(g.group(1))<=2020: return int(g.group(1))-1
    if re.search(r'2012-13',t): return 2012
    if re.search(r'2013-14',t): return 2013
    m=re.search(r'(20\d\d)',t) or re.search(r'(20\d\d)$',page); y=int(m.group(1)) if m else None
    return 2019 if y==2020 else y
def month_first(recs):
    a=b=0                                                                # three files give dates month first
    for r in recs:
        for k in (r'start date',r'end date'):
            z=re.match(r'\s*(\d{1,2})/(\d{1,2})/\d{2,4}',pick(r,k) or '')
            if z: a+=int(z[1])>12; b+=int(z[2])>12
    return b>a
def day(s,mf):
    z=re.search(r'Mid:\s*(\d[\d/]*)',s or ''); s=z[1] if z else s
    z=re.fullmatch(r'\s*(\d{1,2})/(\d{1,2})/(\d{2,4})\s*',s or '') if mf else None
    return pdate(f'{z[2]}/{z[1]}/{z[3]}') if z else pdate(s)
def money(s):
    s=norm(s) if s else ''; z=re.search(r'Mid:\s*([\d,.]*\d)',s); s=z[1] if z else s      # a few entries give low, mid and high figures
    s=s.replace('£','').replace('œ','').replace('ÿ','').replace(',','').replace('m','')      # four files have the pound sign saved as another character; 50 costs had been lost (corrected 2026-12-23)
    try: v=float(s); return v if v>0 else None
    except ValueError: return None
nn=lambda s: re.sub(r'[^a-z0-9]','',re.sub(r'\(.*?\)|programme|program|project|the ','',norm(s).lower()))
def build(within=False):   # within=True links names only inside one department name, as the plan literally says; departments are renamed, so it cuts projects in two
    M=json.load(open(DATA/'gmpp_manifest.json')); R=[]; bad=[]
    for m in M:
        p=DATA/'gmpp'/pathlib.Path(m['path']).name; v=vint(p.name,m['page'])
        if v is None: bad.append(p.name); continue
        recs=records(read_csv(p)); mf=month_first(recs)
        for r in recs:
            nm=pick(r,r'project name') or ''; 
            if not nn(nm): continue
            wk=next((k for k in r if re.search(r'whole life cost',k,re.I) and not re.search('narrative|publishes',k,re.I)),None)
            bk=next((k for k in r if re.match(r'\W*(monetised )?benefits',k,re.I) and not re.search('narrative',k,re.I)),None)
            cat=norm(pick(r,r'annual report category') or '')
            R.append(dict(v=v,t=SNAP.get(v),name=norm(nm),k=nn(nm),id=re.sub(r'\s+','',pick(r,r'^\W*(GMPP ID|Major Projects ID)') or '').upper(),dept=norm(pick(r,r'^department$') or ''),wlc=money(r.get(wk)) if wk else None,wlc_raw=norm(r.get(wk) or '')[:40] if wk else '',basis='2024/25' if wk and '2024/25' in wk else 'as published',start=day(pick(r,r'start date'),mf),end=day(pick(r,r'end date'),mf),cat=cat,ben=money(r.get(bk)) if bk else None))
    d=pd.DataFrame(R).drop_duplicates(['v','k','id']); par={}
    def f(x):
        while par.setdefault(x,x)!=x: x=par[x]
        return x
    for r in d.itertuples():
        a='N'+(r.dept.upper()+'|' if within else '')+r.k
        if r.id: par[f('I'+r.id)]=f(a)
    d['pid']=[f('N'+(q.upper()+'|' if within else '')+k) for q,k in zip(d.dept,d.k)]; first=d.sort_values('v').groupby('pid').cat.agg(lambda s:next((x for x in s if x),'')); d['cat1']=d.pid.map(first)
    def g(c):
        c=c.lower()
        return 'infrastructure' if 'infra' in c else 'transformation' if 'transf' in c else 'military' if 'milit' in c else 'ict' if ('ict' in c or 'information' in c or 'digital' in c) else 'unknown'
    d['grp']=d.cat1.map(g); return d,bad
if __name__=='__main__':
    d,bad=build(); d.to_csv('models/M12/results/panel.csv',index=False); print('unplaced files',bad)
    print(d.groupby('v').agg(n=('k','size'),wlc=('wlc','count'),end=('end','count'),ids=('id',lambda s:(s!='').sum()),basis=('basis','first'),ben=('ben','count')).to_string()); print('projects',d.pid.nunique(),'groups',d.drop_duplicates('pid').grp.value_counts().to_dict())
    dup=d[d.duplicated(['pid','v'],keep=False)]; print('two rows in one release for a linked project:',len(dup)); print(dup.sort_values(['pid','v'])[['v','name','id']].head(12).to_string())
    w,_=build(within=True); w.to_csv('models/M12/results/panel_within.csv',index=False); print('linking names within department only: projects',w.pid.nunique())
    print('unparsed wlc examples',collections.Counter(d[d.wlc.isna()].wlc_raw).most_common(8))
