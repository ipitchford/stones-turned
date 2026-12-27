"""Build LAD-2023-vintage ent_births / ent_active from three ONS Business Demography releases.
Latest release wins per year: 2020-2025 <- 2025 file; 2014-2019 <- 2019 file; 2009-2013 <- 2014 file (names only)."""
import sys, re, pandas as pd, numpy as np
sys.path.insert(0,'data/m1/scripts')
import bd_parse as b
F25='ons_business_demography/businessdemographyexceltables2025.xlsx'
F19='ons_bd_2019/businessdemographyexceltables2019.xlsx'
F14='ons_bd_2014/businessdemographyexceltables2014.xls'
# old code -> LAD2023 code (structural changes; see SOURCES.md)
M={}
for c in ['E07000049','E07000050','E07000051','E07000052','E07000053']: M[c]='E06000059'      # Dorset (2019)
for c in ['E07000048','E06000028','E06000029']: M[c]='E06000058'                                # BCP (2019)
for c in ['E07000190','E07000191','E07000246']: M[c]='E06000066'                                # Somerset W&T -> Somerset (2023)
for c in ['E07000187','E07000188','E07000189']: M[c]='E06000066'                                # Somerset (2023)
for c in ['E07000004','E07000005','E07000006','E07000007']: M[c]='E06000060'                    # Buckinghamshire (2020)
for c in ['E07000150','E07000152','E07000153','E07000156']: M[c]='E06000061'                    # North Northants (2021)
for c in ['E07000151','E07000154','E07000155']: M[c]='E06000062'                                # West Northants (2021)
for c in ['E07000026','E07000028','E07000029']: M[c]='E06000063'                                # Cumberland (2023)
for c in ['E07000027','E07000030','E07000031']: M[c]='E06000064'                                # Westmorland & Furness (2023)
for c in ['E07000163','E07000164','E07000165','E07000166','E07000167','E07000168','E07000169']: M[c]='E06000065'  # North Yorkshire (2023)
M['E07000201']='E07000245'; M['E07000204']='E07000245'                                           # West Suffolk (2019)
M['E07000205']='E07000244'; M['E07000206']='E07000244'                                           # East Suffolk (2019)
M['E08000016']='E08000038'; M['E08000019']='E08000039'                                           # Barnsley, Sheffield recoded (2023)
# BCP/Dorset codes E06000058/59 and E07000244/245 themselves map to themselves
def norm(n):
    n=re.sub(r'\*','',str(n)); n=re.sub(r'\s+UA$','',n.strip()); n=n.replace(' City of',', City of') if n.endswith('City of') and ', City of' not in n else n
    return re.sub(r'[^a-z0-9]','',n.lower())
def load(f,sheets,has_code,var):
    out=[]
    for s in sheets:
        d=b.parse_sheet(f,s,has_code); d['var']=var; d['src']=f; out.append(d)
    return pd.concat(out)
t25=pd.concat([load(F25,['Table 1.1a','Table 1.1b','Table 1.1c'],True,'ent_births'),load(F25,['Table 3.1a','Table 3.1b','Table 3.1c'],True,'ent_active')])
t19=pd.concat([load(F19,['Table 1.1a','Table 1.1b','Table 1.1c'],True,'ent_births'),load(F19,['Table 3.1a','Table 3.1b','Table 3.1c'],True,'ent_active')])
t14=pd.concat([load(F14,['Table 1.1'],False,'ent_births'),load(F14,['Table 3.1'],False,'ent_active')])
# name -> code from the 2019 file
nm={}
for c,n in zip(t19.code,t19.name):
    if c.startswith(('E06','E07','E08')): nm.setdefault(norm(n),set()).add(c)
nm['bristolcityof']=nm.get('bristolcityof',nm.get('bristolcity',{'E06000023'}))
t14=t14[~t14.name.str.contains(r'County$|REGION|Metropolitan|^Inner|^Outer|UNITED|GREAT|ENGLAND|WALES|SCOTLAND|NORTHERN',regex=True)]
t14['key']=t14.name.map(norm)
unm=sorted(set(t14.key)-set(nm))
t14=t14[t14.key.isin(nm)].copy()
t14['code']=t14.key.map(lambda k:sorted(nm[k])[0])
assert all(len(nm[k])==1 for k in t14.key.unique())
t14=t14[t14.year<=2013]; t19=t19[(t19.year>=2014)&(t19.year<=2019)]; t25=t25[t25.year>=2020]
allr=pd.concat([t14.assign(rel='2014'),t19.assign(rel='2019'),t25.assign(rel='2025')])
allr=allr[allr.code.str.match(r'^E0[6-8]')].copy()
allr['value']=pd.to_numeric(allr.value,errors='coerce')
allr['new']=allr.code.map(lambda c:M.get(c,c))
# aggregate; all-or-nothing missing; record component count
g=allr.groupby(['new','year','var']).agg(value=('value',lambda s: s.sum() if s.notna().all() else np.nan),n=('code','nunique'),rel=('rel','first')).reset_index()
bd=g.pivot_table(index=['new','year'],columns='var',values='value',aggfunc='first').reset_index().rename(columns={'new':'lad_code'})
if __name__=='__main__':
    print('unmatched 2014-file names (non-LAD rows expected):',unm)
    print(bd.shape, bd.year.min(), bd.year.max())
    bd.to_csv('data/m1/scripts/_bd_long_tmp.csv',index=False)
