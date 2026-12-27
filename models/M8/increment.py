"""M8, added after the results: gain from building where output per job is highest over the government's need formula, already in force (same draws for both)."""
import sys, json, contextlib, io, numpy as np
sys.path.insert(0,'models/M8')
with contextlib.redirect_stdout(io.StringIO()): import added as A
f=lambda a:100*(A.out(A.S['productive'],*a)-A.out(A.S['method'],*a)); v=np.array([f(a) for a in A.dr])*A.GV/100
r={'bn':f((.9,.3,-.01))/100*A.GV,'bn_lo':float(np.percentile(v,5)),'bn_hi':float(np.percentile(v,95)),'mean':float(v.mean()),'sd':float(v.std()),'pct':f((.9,.3,-.01))}; H=A.D.H; sh=lambda k:100*float((A.S[k]-H.to_numpy())[H.index=='London'][0]/1.5e6); r|={'london_pct_productive':sh('productive'),'london_pct_method':sh('method'),'london_pct_past':sh('past')}; 
# added after review, 2026-12-23: other shares of the pay lead passed on; the share of homes that the 15% limit lets into the chosen areas; the pattern without the limit
r['by_share']={str(q):f((.9,q,-.01))/100*A.GV for q in (.1,.3,.5)}; r['by_density']={str(q):f((.9,.3,q))/100*A.GV for q in (-.11,-.01,.06)}; r['below_threshold_pct']=float(100*np.mean(np.array([100*(A.out(A.S['productive'],*a)-A.out(A.S['past'],*a)) for a in A.dr])<.1))
S9,top,nott=A.M.scen(A.X,A.D,cap=9.); city=[k for k in A.M.CITY if k!='London']+nott; share=lambda Z,k,ar:float(100*(Z[k]-H.to_numpy())[H.index.isin(ar)].sum()/1.5e6); r['share_in_chosen']={'productive':share(A.S,'productive',top),'cities':share(A.S,'cities',city)}; r['no_limit_bn']=100*(A.out(S9['productive'],.9,.3,-.01)-A.out(A.S['past'],.9,.3,-.01))/100*A.GV; r['no_limit_london_pct']=share(S9,'productive',['London'])
json.dump(r,open('models/M8/results/increment.json','w'),indent=1); print(r)
