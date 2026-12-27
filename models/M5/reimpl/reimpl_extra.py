"""Follow-up checks: full-sample permutation (E1, E3, Y1 leads) and LAD-level E4 with successor LADs."""
import json, os, sys, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reimpl as R

NDRAW, SEED = 5000, 20261221
YEARS, POST = R.YEARS, np.array([y in R.POST for y in R.YEARS])
OUTS = ['Y1', 'Y2', 'Y3', 'P1']

def did(Y, m):
    T, C = Y[m], Y[~m]
    return (T[:, POST].mean() - T[:, ~POST].mean()) - (C[:, POST].mean() - C[:, ~POST].mean())

def leads(Y, m):
    g = Y[m].mean(0) - Y[~m].mean(0); ref = YEARS.index('201819')
    return g[0] - g[ref], g[1] - g[ref]

def pval(obs, perm):
    perm = np.asarray(perm)
    return float((1 + np.sum(np.abs(perm) >= abs(obs) - 1e-12)) / (len(perm) + 1))

res = json.load(open(R.OUT))
panel = res['panel']; treated = res['treated_areas']; comp = res['comparison_areas']

def Ymat(out, alist):
    return np.array([[np.log(panel[a][y][out] * 1e5 / panel[a][y]['pop']) for y in YEARS] for a in alist])

# ---------- 1. full-sample permutation ----------
def fullperm(tlist, k):
    alist = tlist + comp; n = len(alist)
    rng = np.random.default_rng(SEED)
    draws = [rng.choice(n, k, replace=False) for _ in range(NDRAW)]
    obsm = np.zeros(n, bool); obsm[:len(tlist)] = True
    out = {'n_units': n, 'k_pseudo_treated': k}
    for o in OUTS:
        Y = Ymat(o, alist); b = did(Y, obsm)
        perm = []
        for d in draws:
            m = np.zeros(n, bool); m[d] = True; perm.append(did(Y, m))
        out[o] = {'beta': float(b), 'pct_change': float(100 * np.expm1(b)), 'perm_p': pval(b, perm),
                  'p95_abs_beta_perm': float(np.percentile(np.abs(perm), 95))}
        if o == 'Y1' and k == 7:
            l_obs = leads(Y, obsm); lp = np.array([leads(Y, np.isin(np.arange(n), d)) for d in draws])
            out['Y1_leads'] = {y: {'coef': float(l_obs[i]), 'perm_p': pval(l_obs[i], lp[:, i]),
                                   'p95_abs_perm': float(np.percentile(np.abs(lp[:, i]), 95))}
                               for i, y in enumerate(['201617', '201718'])}
    return out

res['E1_fullperm'] = fullperm(treated, 7)
res['E3_fullperm'] = fullperm([a for a in treated if a != 'Greater London'], 6)

# ---------- 2. LAD-level E4 with successor LADs ----------
SUCC = {'E06000028': 'E06000058', 'E06000029': 'E06000058', 'E07000048': 'E06000058',
        'E07000049': 'E06000059', 'E07000050': 'E06000059', 'E07000051': 'E06000059', 'E07000052': 'E06000059', 'E07000053': 'E06000059',
        'E07000004': 'E06000060', 'E07000005': 'E06000060', 'E07000006': 'E06000060', 'E07000007': 'E06000060',
        'E07000150': 'E06000061', 'E07000152': 'E06000061', 'E07000153': 'E06000061', 'E07000156': 'E06000061',
        'E07000151': 'E06000062', 'E07000154': 'E06000062', 'E07000155': 'E06000062',
        'E07000190': 'E07000246', 'E07000191': 'E07000246',
        'E07000201': 'E07000245', 'E07000204': 'E07000245',
        'E07000205': 'E07000244', 'E07000206': 'E07000244'}
area_of = R.build_map(); lad, _ = R.load()
K_FES = ('Further education and skills: Total', 'Total'); K_ET = ('Education and training: Total', 'Total')
agg = collections.defaultdict(lambda: collections.defaultdict(float)); area = {}
for (t, c, k), v in lad.items():
    if k != K_ET: continue
    a, st = area_of(c)
    if st not in ('treated', 'comparison'): continue
    s = SUCC.get(c, c); area[s] = a
    g = agg[(s, t)]
    fes = lad[(t, c, K_FES)]
    g['pop'] += fes[0] * 1e5 / fes[2]
    g['Y1'] += v[0]; g['Y3'] += v[1]
    g['Y2'] += lad[(t, c, ('Community learning: Total', '19-24'))][0] + lad[(t, c, ('Community learning: Total', '25+'))][0]
    g['P1'] += lad[(t, c, ('Apprenticeships: Total', '19-24'))][0] + lad[(t, c, ('Apprenticeships: Total', '25+'))][0]
lads_all = sorted(area)
tset = set(treated)

def twoway_demean(M):
    return M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + M.mean()

E4 = {'successor_map': SUCC}
rng = np.random.default_rng(SEED)
for o in OUTS:
    keep = [l for l in lads_all if all(agg[(l, y)][o] > 0 and agg[(l, y)]['pop'] > 0 for y in YEARS)]
    dropped = [l for l in lads_all if l not in keep]
    Y = np.array([[np.log(agg[(l, y)][o] * 1e5 / agg[(l, y)]['pop']) for y in YEARS] for l in keep])
    cl = np.array([area[l] for l in keep]); clusters = sorted(set(cl)); G = len(clusters)
    Yd = twoway_demean(Y)
    def beta_for(tr_areas):
        tl = np.isin(cl, list(tr_areas))
        D = np.outer(tl, POST).astype(float); Dd = twoway_demean(D)
        return (Dd * Yd).sum() / (Dd * Dd).sum(), Dd
    b, Dd = beta_for(tset)
    e = Yd - b * Dd
    N, nL = Y.size, len(keep); Kp = 1 + nL + (len(YEARS) - 1)
    meat = sum(((Dd * e)[cl == g].sum()) ** 2 for g in clusters)
    V = meat / (Dd * Dd).sum() ** 2 * G / (G - 1) * (N - 1) / (N - Kp)
    se = float(np.sqrt(V))
    # sanity: full OLS with dummies reproduces beta
    X = np.zeros((N, Kp)); X[:, 0] = np.outer(np.isin(cl, list(tset)), POST).ravel()
    for i in range(nL): X[i * 6:(i + 1) * 6, 1 + i] = 1
    for j in range(1, 6): X[j::6, nL + j] = 1
    assert abs(np.linalg.lstsq(X, Y.ravel(), rcond=None)[0][0] - b) < 1e-9
    perm = [beta_for(set(rng.choice(clusters, 7, replace=False)))[0] for _ in range(NDRAW)]
    E4[o] = {'n_lads': nL, 'n_clusters': G, 'n_treated_lads': int(np.isin(cl, list(tset)).sum()),
             'lads_dropped_nonpositive': dropped, 'beta': float(b), 'pct_change': float(100 * np.expm1(b)),
             'se_cr1': se, 'perm_p': pval(b, perm), 'p95_abs_beta_perm': float(np.percentile(np.abs(perm), 95))}
res['E4_successor'] = E4
json.dump(res, open(R.OUT, 'w'), indent=1)
print(json.dumps({k: res[k] for k in ['E1_fullperm', 'E3_fullperm', 'E4_successor']}, indent=1))
