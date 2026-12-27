"""Three-year changes in published cost, infrastructure projects, exactly as estimate.py defines them (log ratios, data errors left out)."""
import re, pathlib
def pairs():
    src=pathlib.Path('models/M12/estimate.py').read_text(); ns={}; exec(compile(src[:src.index('def bootci')],'estimate.py','exec'),ns)   # the definitions only, not the estimation
    a=ns['A']; return a[(a.k==3)&(a.G=='infrastructure')].cc.dropna()

if __name__=='__main__':
    import json, numpy as np
    x=100*(np.exp(pairs())-1); h=np.histogram(x,[-1e9,-10,10,50,100,1e9])[0]; json.dump({'n':int(len(x)),'shares':dict(zip(['fell','same','up50','up100','double'],(100*h/len(x)).tolist()))},open('models/M12/results/bins.json','w'),indent=1)
