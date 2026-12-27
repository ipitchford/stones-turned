"""M9 part B: industry mix against output per job within industries, 2023, section level, real estate left out."""
import json, re, numpy as np, pandas as pd
SEC={'A':'Agriculture, forestry and fishing; mining and quarrying','C':'Manufacturing','D':'Electricity, gas, water; sewerage and waste management','F':'Construction','G':'Wholesale and retail trade; repair of motor vehicles','H':'Transportation and storage','I':'Accommodation and food service activities','J':'Information and communication','K':'Financial and insurance activities','M':'Professional, scientific and technical activities','N':'Administrative and support service activities','O':'Public administration and defence','P':'Education','Q':'Human health and social work activities','R':'Arts, entertainment and recreation','S':'Other service activities'}
BR={'A':'AB','B':'AB','D':'DE','E':'DE'}
CITY={'Tyneside':['TLC43','TLC44'],'Manchester':['TLD33','TLD34','TLD35','TLD36','TLD37'],'Liverpool':['TLD71','TLD72','TLD73','TLD74'],'Sheffield':['TLE32','TLE33','TLE34'],'Leeds':['TLE41','TLE42','TLE44','TLE45'],'Nottingham':['TLF14','TLF16'],'Birmingham':['TLG31','TLG32','TLG36','TLG37','TLG38','TLG39'],'Bristol':['TLK51','TLK52']}
def load(year=2023):
    f='data/raw/ons_gva_industry/regionalgrossvalueaddedbalancedbyindustryandallinternationalterritoriallevelsitlregions.xlsx'
    g=pd.read_excel(f,sheet_name='Table 3c',header=1); g=g[g['ITL code'].astype(str).str.match(r'TL[C-K]')]; inv={v:k for k,v in SEC.items()}; g['s']=g['SIC07 description'].str.strip().map(inv); g=g.dropna(subset=['s']); g['s']=g.s.replace({'A':'AB','D':'DE'})
    G=g.groupby(['ITL code','s'])[str(year)].sum().unstack()
    L=json.load(open('data/raw/ons_lookup_lad24_itl325/lookup.json')); L=[x.get('attributes',x) for x in (L.get('features') if isinstance(L,dict) else L)]; ck=lambda p:next(k for k in L[0] if re.match(p,k)); m={x[ck('LAD24CD')]:x[ck('ITL325CD')] for x in L}
    b=pd.read_csv(f'data/raw/nomis_bres/bres_lad_ind_{year}.csv'); b['s']=b.INDUSTRY_NAME.str[0].replace(BR); b=b[~b.s.isin(['L','T','U'])]; b['itl']=b.GEOGRAPHY_CODE.map(m); miss=b[b.itl.isna()&b.GEOGRAPHY_CODE.str.startswith('E')].GEOGRAPHY_NAME.unique(); assert len(miss)==0,miss
    E=b[b.GEOGRAPHY_CODE.str.startswith('E')].groupby(['itl','s']).OBS_VALUE.sum().unstack(); assert set(E.index)==set(G.index),set(E.index)^set(G.index); return G[E.columns],E
def kit(G,E,a,b):
    """gap b - a in output per job, split into mix and within"""
    ga,gb=G.loc[a].sum(),G.loc[b].sum(); ea,eb=E.loc[a].sum(),E.loc[b].sum(); sa,sb=ea/ea.sum(),eb/eb.sum(); pa,pb=1e6*ga/ea,1e6*gb/eb
    mix=((sb-sa)*(pa+pb)/2); wit=((pb-pa)*(sa+sb)/2); return dict(prod=float(1e6*ga.sum()/ea.sum()),ref=float(1e6*gb.sum()/eb.sum()),gap=float(mix.sum()+wit.sum()),mix=float(mix.sum()),within=float(wit.sum()),within_by=wit.round(0).to_dict(),jobs=float(ea.sum()))
if __name__=='__main__':
    out={}
    for yr in (2015,2019,2023,2024):
        G,E=load(yr); lon=[c for c in G.index if c.startswith('TLI')]; allc=sum(CITY.values(),[]); rest=[c for c in G.index if c not in lon]; other=[c for c in rest if c not in allc]
        r={'eight_v_england_ex_london':kit(G,E,allc,rest),'eight_v_other_england_ex_london':kit(G,E,allc,other),'eight_v_london':kit(G,E,allc,lon)}; r|={c:kit(G,E,v,lon) for c,v in CITY.items()}; out[yr]=r
        for k in list(r)[:3]+(list(r)[3:] if yr==2023 else []): z=r[k]; print(yr,f"{k:34s} £{z['prod']:.0f} v £{z['ref']:.0f} gap {z['gap']:.0f}: mix {z['mix']:.0f} ({100*z['mix']/z['gap']:.0f}%) within {z['within']:.0f}")
    print('within by section v London 2023',out[2023]['eight_v_london']['within_by']); json.dump(out,open('models/M9/results/part_b.json','w'),indent=1)
