"""Local Growth Fund awards by Local Enterprise Partnership, rounds 1 to 3, from the 38 factsheets; totals must add up and agree with the 2015 table."""
import re, glob, os, subprocess, pandas as pd
R=[]
for p in sorted(glob.glob('data/raw/lgf_allocations/factsheets/*.pdf')):
    t=re.sub(r'\s+',' ',subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout); n=os.path.basename(p)[:-4]
    i=t.find('Local Growth £'); i=i if i>=0 else t.find('Fund Award'); seg=t[max(0,i-20):i+260]; seg=re.sub(r'(£[\d.,]+ ?m)\d\b',r'\1',seg)
    v=[float(x.replace(',','')) for x in re.findall(r'£ ?([\d.,]*\d)\*? ?(?:m|million)',seg)][:4]; R.append((n,*(v+[None]*4)[:4],seg if len(v)<4 else ''))
d=pd.DataFrame(R,columns=['lep','r1','r2','r3','total','seg']); d['gap']=(d.r1+d.r2+d.r3-d.total).round(2)
if __name__=='__main__':
    print(len(d),d[d.gap.abs()>.15][['lep','r1','r2','r3','total','gap']].to_string()); print(d[d.total.isna()][['lep','seg']].to_string()); print('sum',d[['r1','r2','r3','total']].sum().round(1).to_dict()); d.drop(columns='seg').to_csv('models/M10/results/lgf.csv',index=False)
