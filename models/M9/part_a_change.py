"""M9 part A, ADDED AFTER REVIEW (2026-12-23): the change in the shortfall from 2004-06 to 2019-21 for a fixed set of cities and countries.
The same cities are redrawn in both periods, so that what is common to both does not count as noise. The earlier interval treated the
two periods as unrelated, and three towns (Guildford, Milton Keynes, Preston) entered the comparison group between them."""
import sys, json, numpy as np
sys.path.insert(0,'models/M9'); import part_a as A
w=A.load(); P=['FR','IT','ES','NL','BE','AT']; BIG=['FR','IT','ES','NL']; rng=np.random.default_rng(21)
def per(a,b): p=A.period(w,a,b); return p[(p['pop']>=250e3)&p.cc.isin(P+['UK'])]
e,l=per(2004,2006),per(2019,2021); both=set(e.code)&set(l.code); T=[t[t.code.isin(both)].sort_values('code').reset_index(drop=True) for t in (e,l)]; assert (T[0].code==T[1].code).all()
X=[dict(x=np.log(t['pop']).to_numpy(),y=np.log(t['prod']).to_numpy(),p=t['prod'].to_numpy(),n=t.emp.fillna(.47*t['pop']).to_numpy(),r=t.groupby('cc')['pop'].rank(ascending=False).to_numpy()) for t in T]
t=T[0]; I={c:np.where(t.cc==c)[0] for c in P+['UK']}; e8=np.where((t.cc=='UK')&t.name.isin(A.EIGHT))[0]; base=np.where((t.cc=='UK')&~t.name.isin(A.EIGHT)&(T[0]['pop'].between(250e3,600e3)|T[1]['pop'].between(250e3,600e3)))[0]; assert len(e8)==8
S={c:(I[c][(X[0]['r'][I[c]]>1)&(X[0]['r'][I[c]]<=9)],I[c][X[0]['r'][I[c]]>9]) for c in BIG+['UK']}
def one(q,ii,b0,b2,uu):
    a=b=0
    for i in ii: i=i[q['r'][i]>1]; xx=q['x'][i]-q['x'][i].mean(); a+=(xx*(q['y'][i]-q['y'][i].mean())).sum(); b+=(xx**2).sum()
    cf=q['y'][b0].mean()+a/b*(q['x'][e8]-q['x'][b0].mean()); g=np.exp(cf-q['y'][e8])-1; m=lambda i:np.average(q['p'][i],weights=q['n'][i]); return np.average(g,weights=q['p'][e8]*q['n'][e8]),np.mean([m(h)/m(k) for h,k in b2])/(m(uu[0])/m(uu[1]))-1
full=([I[c] for c in P],base,[S[c] for c in BIG],S['UK']); pt=[one(q,*full) for q in X]; pk=lambda i:rng.choice(i,len(i)); D=[]
for _ in range(3000):
    d=([pk(I[c]) for c in rng.choice(P,len(P))],pk(base),[tuple(map(pk,S[c])) for c in rng.choice(BIG,len(BIG))],tuple(map(pk,S['UK']))); D.append(np.subtract(one(X[1],*d),one(X[0],*d)))
R={'cities':len(both),'early':[float(100*v) for v in pt[0]],'late':[float(100*v) for v in pt[1]],'change':[float(100*(b-a)) for a,b in zip(*pt)],'ci':np.percentile(100*np.array(D),[2.5,97.5],axis=0).T.tolist()}
print(R); json.dump(R,open('models/M9/results/part_a_change.json','w'),indent=1)
