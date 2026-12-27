"""Independent re-implementation of M5 (PREREG.md only). See NOTES.md."""
import csv, json, os, sys, collections
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FES = os.path.join(ROOT, 'data/raw/m5_probe/fes2122_detailed/fes_geog_detailed_2016-17_to_2021-22.csv')
CA = os.path.join(ROOT, 'data/raw/ons_lookup_lad23_cauth23/lookup.json')
UT = os.path.join(ROOT, 'data/raw/ons_lookup_lad21_utla21/lookup.json')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results_reimpl.json')

YEARS = ['201617', '201718', '201819', '201920', '202021', '202122']
POST = {'201920', '202021', '202122'}
NDRAW, SEED = 5000, 20261221
WAVE1_CA = ['Cambridgeshire and Peterborough', 'Greater Manchester', 'Liverpool City Region',
            'Tees Valley', 'West of England', 'West Midlands']
LATER_CA = ['North of Tyne', 'South Yorkshire', 'West Yorkshire']
DROP = {'E06000053'}  # Isles of Scilly (deviation applied as instructed)

# abolished pre-2021 LADs -> 2021 UTLA (before merges)
ABOLISHED = {
    'E06000028': 'E06000058', 'E06000029': 'E06000058', 'E07000048': 'E06000058',  # Bournemouth, Poole, Christchurch -> BCP
    'E07000049': 'E06000059', 'E07000050': 'E06000059', 'E07000051': 'E06000059',
    'E07000052': 'E06000059', 'E07000053': 'E06000059',                            # Dorset districts -> Dorset
    'E07000004': 'E06000060', 'E07000005': 'E06000060', 'E07000006': 'E06000060', 'E07000007': 'E06000060',  # Bucks
    'E07000150': 'E06000061', 'E07000152': 'E06000061', 'E07000153': 'E06000061', 'E07000156': 'E06000061',  # N Northants
    'E07000151': 'E06000062', 'E07000154': 'E06000062', 'E07000155': 'E06000062',  # W Northants
    'E07000190': 'E10000027', 'E07000191': 'E10000027',                            # Taunton Deane, West Somerset -> Somerset
    'E07000201': 'E10000029', 'E07000204': 'E10000029', 'E07000205': 'E10000029', 'E07000206': 'E10000029',  # Suffolk
}
MERGE = {'E06000058': 'DORSET+BCP', 'E06000059': 'DORSET+BCP',
         'E06000061': 'NORTHANTS', 'E06000062': 'NORTHANTS'}


def num(v):
    if v == 'low':
        return 0.0
    try:
        return float(v)
    except ValueError:
        return None


def build_map():
    ca = {f['attributes']['LAD23CD']: f['attributes']['CAUTH23NM'] for f in json.load(open(CA))['features']}
    ut = {f['attributes']['LTLA21CD']: (f['attributes']['UTLA21CD'], f['attributes']['UTLA21NM'])
          for f in json.load(open(UT))['features']}
    utname = {v[0]: v[1] for v in ut.values()}
    utname.update({'DORSET+BCP': 'Dorset + Bournemouth, Christchurch and Poole', 'NORTHANTS': 'Northamptonshire (North + West)'})

    def area_of(lad):
        if lad in ABOLISHED:
            u = ABOLISHED[lad]
        elif lad in ut:
            u = ut[lad][0]
        else:
            return None, None
        if lad.startswith('E09'):
            return 'Greater London', 'treated'
        c = ca.get(lad)
        if c in WAVE1_CA:
            return c, 'treated'
        if c in LATER_CA:
            return c, 'excluded'
        if not u.startswith('E'):
            return None, None
        if lad in DROP or u in DROP:
            return utname.get(u, u), 'dropped'
        u = MERGE.get(u, u)
        return utname.get(u, u), 'comparison'
    return area_of


def load():
    keep = {('Education and training: Total', 'Total'), ('Community learning: Total', '19-24'),
            ('Community learning: Total', '25+'), ('Apprenticeships: Total', '19-24'),
            ('Apprenticeships: Total', '25+'), ('Further education and skills: Total', 'Total')}
    lad = {}
    nat = {}
    with open(FES) as fh:
        for r in csv.DictReader(fh):
            k = (r['level_or_type'], r['age_group'])
            if r['geographic_level'] == 'National' and k == ('Education and training: Total', 'Total'):
                nat[r['time_period']] = num(r['participation'])
            if r['geographic_level'] != 'Local authority district' or k not in keep:
                continue
            lad[(r['time_period'], r['lad_code'], k)] = (num(r['participation']), num(r['achievements']),
                                                        num(r['participation_rate_per_100000_population']))
    return lad, nat


def main():
    area_of = build_map()
    lad, nat = load()
    rowkeys = sorted({(t, c) for (t, c, _) in lad})
    # ---------- data checks ----------
    checks = {}
    tot = {}
    for y in YEARS:
        s_e = sum(v[0] for (t, c, k), v in lad.items() if t == y and k == ('Education and training: Total', 'Total') and c.startswith('E') and v[0] is not None)
        s_all = sum(v[0] for (t, c, k), v in lad.items() if t == y and k == ('Education and training: Total', 'Total') and v[0] is not None)
        tot[y] = {'national': nat[y], 'sum_english_lads': s_e, 'ratio_english_lads': s_e / nat[y],
                  'sum_incl_unknown_row': s_all, 'ratio_incl_unknown_row': s_all / nat[y],
                  'pass_within_5pct': abs(s_e / nat[y] - 1) <= 0.05}
    checks['totals_Y1'] = tot
    n_rows = len(rowkeys)
    mapped = sum(1 for (t, c) in rowkeys if area_of(c)[0] is not None)
    mapped_analysis = sum(1 for (t, c) in rowkeys if area_of(c)[1] in ('treated', 'comparison'))
    unmapped = sorted({c for (t, c) in rowkeys if area_of(c)[0] is None})
    checks['matching'] = {'lad_year_rows': n_rows, 'mapped_to_any_area': mapped, 'share_mapped': mapped / n_rows,
                          'mapped_to_treated_or_comparison': mapped_analysis, 'unmapped_codes': unmapped,
                          'pass_95pct': mapped / n_rows >= 0.95}

    # ---------- area aggregation ----------
    agg = collections.defaultdict(lambda: collections.defaultdict(float))
    status = {}
    years_seen = collections.defaultdict(set)
    for (t, c) in rowkeys:
        a, st = area_of(c)
        if st not in ('treated', 'comparison'):
            continue
        status[a] = st
        fes = lad.get((t, c, ('Further education and skills: Total', 'Total')))
        if fes is None or fes[0] is None or not fes[2]:
            raise SystemExit(f'no population for {t} {c}')
        g = agg[(a, t)]
        g['pop'] += fes[0] * 1e5 / fes[2]
        et = lad[(t, c, ('Education and training: Total', 'Total'))]
        g['Y1'] += et[0]
        g['Y3'] += et[1]
        g['Y2'] += lad[(t, c, ('Community learning: Total', '19-24'))][0] + lad[(t, c, ('Community learning: Total', '25+'))][0]
        g['P1'] += lad[(t, c, ('Apprenticeships: Total', '19-24'))][0] + lad[(t, c, ('Apprenticeships: Total', '25+'))][0]
        years_seen[a].add(t)
    areas = sorted(status)
    incomplete = [a for a in areas if years_seen[a] != set(YEARS)]
    checks['completeness'] = {'n_areas': len(areas), 'areas_missing_years': incomplete, 'pass': not incomplete}
    treated = [a for a in areas if status[a] == 'treated']
    comp = [a for a in areas if status[a] == 'comparison']

    res = {'treated_areas': treated, 'n_treated': len(treated), 'n_comparison': len(comp),
           'comparison_areas': comp, 'data_checks': checks}

    # ---------- estimation ----------
    rng = np.random.default_rng(SEED)
    draws7 = [rng.choice(len(comp), 7, replace=False) for _ in range(NDRAW)]
    draws6 = [d[:6] for d in draws7]  # E3 uses the first 6 of each same draw

    def Ymat(out, alist):
        return np.array([[np.log(agg[(a, y)][out] * 1e5 / agg[(a, y)]['pop']) for y in YEARS] for a in alist])

    post = np.array([y in POST for y in YEARS])

    def design(n_area, treat_idx, event=False):
        rows = []
        for i in range(n_area):
            for j, y in enumerate(YEARS):
                ae = np.zeros(n_area); ae[i] = 1
                ye = np.zeros(len(YEARS) - 1)
                if j > 0: ye[j - 1] = 1
                tr = i in treat_idx
                if event:
                    d = [1.0 if (tr and j == jj) else 0.0 for jj in range(len(YEARS)) if YEARS[jj] != '201819']
                else:
                    d = [1.0 if (tr and post[j]) else 0.0]
                rows.append(np.concatenate([d, ae, ye]))
        return np.array(rows)

    def ols(Y, treat_idx, event=False):
        X = design(Y.shape[0], set(treat_idx), event)
        b, *_ = np.linalg.lstsq(X, Y.reshape(-1), rcond=None)
        return b[:5] if event else b[0]

    def did(Y, tmask):  # closed form, identical to TWFE OLS on balanced panel
        T, C = Y[tmask], Y[~tmask]
        dT = T[:, post].mean() - T[:, ~post].mean(); dC = C[:, post].mean() - C[:, ~post].mean()
        return dT - dC

    def event_cf(Y, tmask):
        ref = YEARS.index('201819')
        g = Y[tmask].mean(0) - Y[~tmask].mean(0)
        return np.array([g[j] - g[ref] for j in range(len(YEARS)) if j != ref])

    def perm_stats(stat_obs, perm):
        perm = np.asarray(perm)
        p = (1 + np.sum(np.abs(perm) >= abs(stat_obs) - 1e-12)) / (len(perm) + 1)
        return p, [float(np.percentile(perm, 2.5)), float(np.percentile(perm, 97.5))]

    def run(out, tlist, draws):
        alist = tlist + comp
        Y = Ymat(out, alist)
        nt = len(tlist)
        tmask = np.zeros(len(alist), bool); tmask[:nt] = True
        b_ols = ols(Y, range(nt))
        b_cf = did(Y, tmask)
        assert abs(b_ols - b_cf) < 1e-10, (b_ols, b_cf)
        Yc = Y[nt:]
        perm = []
        for d in draws:
            m = np.zeros(len(comp), bool); m[d] = True
            perm.append(did(Yc, m))
        # spot-check permutation closed form against full OLS
        m0 = np.zeros(len(comp), bool); m0[draws[0]] = True
        assert abs(ols(Yc, draws[0]) - perm[0]) < 1e-10
        p, band = perm_stats(b_cf, perm)
        cls = ('increase' if b_cf > 0 else 'decrease') if p < 0.05 else 'not distinguishable from zero'
        mde = max(abs(band[0]), abs(band[1]))
        return {'beta': float(b_cf), 'pct_change': float(100 * (np.exp(b_cf) - 1)), 'perm_p': float(p),
                'perm_band95_beta': band, 'perm_band95_pct': [float(100 * (np.exp(x) - 1)) for x in band],
                'mde_beta_abs': float(mde), 'mde_pct': float(100 * (np.exp(mde) - 1)),
                'classification': cls}, Y, tmask, Yc

    E1, E3 = {}, {}
    for out in ['Y1', 'Y2', 'Y3', 'P1']:
        E1[out], Y, tmask, Yc = run(out, treated, draws7)
        if out == 'Y1':
            ev = event_cf(Y, tmask)
            ev_ols = ols(Y, range(len(treated)), event=True)
            assert np.allclose(ev, ev_ols, atol=1e-10)
            labels = [y for y in YEARS if y != '201819']
            pre_mean = (ev[0] + ev[1]) / 2
            perm_pre = []
            for d in draws7:
                m = np.zeros(len(comp), bool); m[d] = True
                e = event_cf(Yc, m); perm_pre.append((e[0] + e[1]) / 2)
            p_pre, band_pre = perm_stats(pre_mean, perm_pre)
            E2 = {'reference_year': '201819', 'coefficients': dict(zip(labels, map(float, ev))),
                  'pretrend_mean_201617_201718': float(pre_mean), 'pretrend_perm_p': float(p_pre),
                  'pretrend_perm_band95': band_pre, 'pretrend_flag_p_lt_0.10': bool(p_pre < 0.10)}
        E3[out] = run(out, [a for a in treated if a != 'Greater London'], draws6)[0]
    res['E1'] = E1; res['E2_Y1'] = E2; res['E3_excl_London'] = E3
    res['placebo_flag_P1_p_lt_0.05'] = bool(E1['P1']['perm_p'] < 0.05)
    res['settings'] = {'n_draws': NDRAW, 'seed': SEED, 'rng': 'numpy default_rng(seed).choice without replacement',
                       'permutation_pool': 'comparison areas only (real treated areas excluded from permutation fits)',
                       'suppressed_low_as': 0}
    # area-level panel for audit
    res['panel'] = {a: {y: {k: agg[(a, y)][k] for k in ['pop', 'Y1', 'Y2', 'Y3', 'P1']} for y in YEARS} for a in areas}
    json.dump(res, open(OUT, 'w'), indent=1)
    s = {k: v for k, v in res.items() if k not in ('panel', 'comparison_areas')}
    print(json.dumps(s, indent=1))


if __name__ == '__main__':
    main()
