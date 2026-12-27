import sys, json, pandas as pd, numpy as np
sys.path.insert(0,'data/m1/scripts')
import bd_build
ROOT='data/'
R=ROOT+'raw/'
RC={'E08000016':'E08000038','E08000019':'E08000039'}
prod=R+'ons_productivity_lad/labourproductivitylad2026.xlsx'
def sheet(name,pref):
    d=pd.read_excel(prod,sheet_name=name,header=4)
    d=d[d.LAD_Code.astype(str).str.match(r'^E0[6-8]\d{6}$')]
    L=d.melt(id_vars=['LAD_Code','LAD_Name'],value_vars=[c for c in d.columns if str(c).startswith(pref)],var_name='v',value_name='val')
    L['year']=L.v.str.extract(r'(\d{4})').astype(int); L['val']=pd.to_numeric(L.val,errors='coerce')
    return L.drop(columns='v').rename(columns={'LAD_Code':'lad_code','LAD_Name':'lad_name'})
g=sheet('A3','Pounds_').rename(columns={'val':'gva_per_hour_nominal'})
h=sheet('Productivity Hours','Hours_')[['lad_code','year','val']].rename(columns={'val':'hours_worked'})
lads=g[['lad_code','lad_name']].drop_duplicates()
assert len(lads)==263
grid=lads.merge(pd.DataFrame({'year':range(2004,2026)}),how='cross')
p=grid.merge(g[['lad_code','year','gva_per_hour_nominal']],how='left').merge(h,how='left')
aps=pd.read_csv(R+'nomis_aps_emprate_v2/aps.csv')
aps=aps[['GEOGRAPHY_CODE','DATE_CODE','OBS_VALUE']]; aps['year']=aps.DATE_CODE.str[:4].astype(int)
aps['GEOGRAPHY_CODE']=aps.GEOGRAPHY_CODE.replace(RC)
aps=aps.rename(columns={'GEOGRAPHY_CODE':'lad_code','OBS_VALUE':'emp_rate_16_64'})[['lad_code','year','emp_rate_16_64']]
pop=pd.read_csv(R+'nomis_popest/pop.csv').rename(columns={'GEOGRAPHY_CODE':'lad_code','OBS_VALUE':'population'}); pop['lad_code']=pop.lad_code.replace(RC); pop['year']=pop.DATE_NAME.astype(int); pop=pop[['lad_code','year','population']]
bd=bd_build.bd.rename(columns={}) 
p=p.merge(aps,how='left').merge(bd[['lad_code','year','ent_births','ent_active']],how='left').merge(pop,how='left')
u=pd.DataFrame([x['attributes'] for x in json.load(open(R+'ons_lookup_lad23_utla23/lookup.json'))['features']])[['LTLA23CD','UTLA23CD','UTLA23NM']].rename(columns={'LTLA23CD':'lad_code','UTLA23CD':'utla_code','UTLA23NM':'utla_name'})
r=pd.DataFrame([x['attributes'] for x in json.load(open(R+'ons_lookup_lad23_rgn23/lookup.json'))['features']])[['LAD23CD','RGN23CD','RGN23NM']].rename(columns={'LAD23CD':'lad_code','RGN23CD':'rgn_code','RGN23NM':'rgn_name'})
u['lad_code']=u.lad_code.replace(RC); r['lad_code']=r.lad_code.replace(RC)
p=p.merge(u,how='left').merge(r,how='left')
p['gva_nominal_gbp_m']=np.nan
cols=['lad_code','lad_name','year','gva_per_hour_nominal','emp_rate_16_64','ent_births','ent_active','utla_code','utla_name','rgn_code','rgn_name','gva_nominal_gbp_m','hours_worked','population']
p=p[cols].sort_values(['lad_code','year'])
p.to_csv(ROOT+'m1/panel.csv',index=False)
# treatment
c23=pd.DataFrame([x['attributes'] for x in json.load(open(R+'ons_lookup_lad23_cauth23/lookup.json'))['features']])
c24=pd.DataFrame([x['attributes'] for x in json.load(open(R+'ons_lookup_lad24_cauth24/lookup.json'))['features']])
c23['LAD23CD']=c23.LAD23CD.replace(RC); c24['LAD24CD']=c24.LAD24CD.replace(RC)
L='https://www.legislation.gov.uk/uksi/'; G='https://www.gov.uk/government/publications/'
ONSL='ONS LAD-to-CAUTH lookups (Dec 2023 / May 2024): https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LAD24_CAUTH24_EN_LU/FeatureServer'
spec=[ # ca_name, 24-name, election, deal date, SI text, urls
 ('Greater Manchester','Greater Manchester','2017-05-04','2014-11-03','SI 2011/908 (establishment); SI 2016/448 (mayor)',[L+'2011/908',L+'2016/448',G+'devolution-to-the-greater-manchester-combined-authority-and-transition-to-a-directly-elected-mayor']),
 ('Liverpool City Region','Liverpool City Region','2017-05-04','2015-11-17','SI 2014/865 (establishment); SI 2016/782 (mayor)',[L+'2014/865',L+'2016/782',G+'liverpool-devolution-deal']),
 ('West Midlands','West Midlands','2017-05-04','2015-11-17','SI 2016/653 (establishment); SI 2016/933 (mayor)',[L+'2016/653',L+'2016/933',G+'west-midlands-devolution-deal']),
 ('West of England','West of England','2017-05-04','2016-03-16','SI 2017/126 (establishment and mayor)',[L+'2017/126',G+'west-of-england-devolution-deal']),
 ('Cambridgeshire and Peterborough','Cambridgeshire and Peterborough','2017-05-04','2016-03-16','SI 2017/251 (establishment and mayor)',[L+'2017/251',G+'cambridgeshire-and-peterborough-devolution-deal']),
 ('Tees Valley','Tees Valley','2017-05-04','2015-10-22','SI 2016/449 (establishment); SI 2016/783 (mayor)',[L+'2016/449',L+'2016/783',G+'tees-valley-devolution-deal']),
 ('Sheffield City Region / South Yorkshire','South Yorkshire','2018-05-03','2015-10-02','SI 2014/863 (establishment); SI 2016/800 (mayor); SI 2017/432 (election moved 4 May 2017 to 3 May 2018)',[L+'2014/863',L+'2016/800',L+'2017/432']),
 ('West Yorkshire','West Yorkshire','2021-05-06','2020-03-11','SI 2014/864 (establishment); SI 2021/112 (mayor)',[L+'2014/864',L+'2021/112',G+'west-yorkshire-devolution-deal']),
 ('York and North Yorkshire','York and North Yorkshire','2024-05-02','2022-08-01','SI 2023/1432 (establishment and mayor)',[L+'2023/1432',G+'york-and-north-yorkshire-devolution-deal']),
 ('East Midlands','East Midlands','2024-05-02','2022-08-30','SI 2024/232 (establishment and mayor)',[L+'2024/232',G+'east-midlands-devolution-deal']),
]
rows=[]
cn={a['CAUTH24NM']:a['CAUTH24CD'] for _,a in c24.iterrows()}
for ca,n24,el,deal,si,urls in spec:
    sub=c24[c24.CAUTH24NM==n24]
    for _,a in sub.iterrows():
        rows.append((ca,cn[n24],a.LAD24CD,a.LAD24NM,el,int(el[:4]),deal,int(deal[:4]),si,' ; '.join(urls+[ONSL])))
# North of Tyne (2019) and North East (2024)
nt=c23[c23.CAUTH23NM=='North of Tyne']
for _,a in nt.iterrows():
    rows.append(('North of Tyne',a.CAUTH23CD,a.LAD23CD,a.LAD23NM,'2019-05-02',2019,'2018-03-28',2018,'SI 2018/1133 (establishment and mayor); wound up and succeeded by North East MCA under SI 2024/402',' ; '.join([L+'2018/1133',L+'2024/402',G+'north-of-tyne-combined-authority-devolution-deal','ONS LAD-to-CAUTH lookup Dec 2023: https://services1.arcgis.com/ESMARspQHYMw9BZ9/arcgis/rest/services/LAD23_CAUTH23_EN_LU/FeatureServer'])))
ne=c24[(c24.CAUTH24NM=='North East')&(~c24.LAD24CD.isin(nt.LAD23CD))]
for _,a in ne.iterrows():
    rows.append(('North East',cn['North East'],a.LAD24CD,a.LAD24NM,'2024-05-02',2024,'2022-12-28',2022,'SI 2024/402 (establishment and mayor)',' ; '.join([L+'2024/402',G+'north-east-devolution-deal--2',ONSL])))
t=pd.DataFrame(rows,columns=['ca_name','ca_code','lad_code','lad_name','first_mayoral_election_date','treatment_year','deal_signed_date','deal_year','establishment_si','source_urls'])
t.to_csv(ROOT+'m1/treatment.csv',index=False)
# integrity
print('== INTEGRITY ==')
print('panel rows',len(p),'LADs',p.lad_code.nunique(),'years',p.year.min(),'-',p.year.max())
for v in ['gva_per_hour_nominal','emp_rate_16_64','ent_births','ent_active','population','hours_worked','gva_nominal_gbp_m']:
    d=p[p[v].notna()]
    print(f'{v:22s} non-missing {len(d):5d}/{len(p)}  years {d.year.min() if len(d) else None}-{d.year.max() if len(d) else None}  LADs {d.lad_code.nunique()}')
print('missing utla/rgn:',p.utla_code.isna().sum(),p.rgn_code.isna().sum())
print('treatment rows',len(t),'unique LADs',t.lad_code.nunique(),'dupe LADs',t.lad_code[t.lad_code.duplicated()].tolist())
print('LADs by cohort (treatment_year):',t.groupby('treatment_year').lad_code.nunique().to_dict())
print('CAs by cohort:',t.groupby('treatment_year').ca_name.nunique().to_dict(), 'total CAs',t.ca_name.nunique())
print('treatment LAD codes not in panel:',sorted(set(t.lad_code)-set(p.lad_code)))
print('treatment name mismatches vs panel:',[(c,n) for c,n in zip(t.lad_code,t.lad_name) if c in set(p.lad_code) and p[p.lad_code==c].lad_name.iloc[0]!=n])
