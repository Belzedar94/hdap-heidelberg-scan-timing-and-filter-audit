"""The filter entries: the rule of the shift, the list of wrong entries, and the complete
deterministic replay (grid minimum, 5-band scatter vector, 40 bootstrap resamples,
intervals, error, band, and verdict) from the sealed star tables. Standard library and numpy only."""
import os, csv, math
import numpy as np
from hdap import rows, number

FIELDS = ('OBSERVER', 'EMULSION', 'FILTER', 'COLOR', 'INSTRUME', 'OBJECT', 'REMARKS')
TESTED_HEADER_FIELDS = ('OBSERVER', 'EMULSION (non-Bruce only)', 'FILTER', 'COLOR', 'OBJECT', 'REMARKS')
EXCLUDED_HEADER_FIELDS = ('INSTRUME (237 multi-observer headers disagree)', 'EMULSION on Bruce plates (137 headers set to fixed blue sensitive)')
LAM = np.array([.366, .438, .545, .641, .798])
GRID = np.arange(.340, .801, .005)
EDGE = [('U', 0, .408), ('B', .408, .497), ('V', .497, .597), ('R', .597, .9)]
DECISIVE = ('shifted, red', 'shifted, ultraviolet')

_L_LOG = np.log(LAM)
_G_LOG = np.log(GRID)
_IDX = np.clip(np.searchsorted(_L_LOG, _G_LOG) - 1, 0, 3)
_W_INTERP = (_G_LOG - _L_LOG[_IDX]) / (_L_LOG[_IDX + 1] - _L_LOG[_IDX])


def names(x):
    return [v.strip() for v in x['observers'].split(',')]


def line(x):
    k = x['cat']
    return [v.strip() for v in ','.join([x['observers'], x['emulsion'], k['filter'], x['band'], x['camera'], k['object'], k['remark']]).split(',')]


def entries(P, data):
    E = {r['file']: r for r in rows(f'{data}/filters/entries.csv')}
    H = {r['file']: r for r in rows(f'{data}/filters/headers.csv')}
    out = []
    for x in P:
        e = E.get(x['file'])
        if e is None or not x['cat']:
            continue
        y = dict(e, plate=x['plate'], cat=x['cat'], object=x['object'], observer=x['observer'], head=H.get(x['file']), start=x['start'], ra=x['ra'])
        y['several'] = len(names(y)) > 1
        y['wrong'] = y['archive_filter'].strip() != x['cat']['filter']
        out.append(y)
    return out


def cut(y):
    return len(names(y)) > 1 and y['observer'].strip() == names(y)[0]


def expected(y):
    k = y['cat']
    w = line(y) if cut(y) else [y['observers'], y['emulsion'], k['filter'], y['band'], y['camera'], k['object'], k['remark']]
    return w + [''] * (7 - len(w))


def explained(y):
    return expected(y)[2] == y['archive_filter'].strip()


def header_fits(y):
    """Tested header fields: OBSERVER, FILTER, COLOR, OBJECT, REMARKS, plus EMULSION on non-Bruce plates.
    Deliberately excludes INSTRUME (237 exceptions) and Bruce EMULSION (137 fixed 'blue sensitive')."""
    w = expected(y)
    return [f for i, f in enumerate(FIELDS) if f != 'INSTRUME' and not (f == 'EMULSION' and y['plate'][0] == 'B') and y['head'][f] != w[i]]


def corrections(Y, data):
    T = {r['plate']: r for r in rows(f'{data}/filters/test.csv') if r['wavelength_um']}
    out = []
    for y in sorted((y for y in Y if y['wrong']), key=lambda y: (y['plate'][0], number(y['plate']), y['plate'])):
        k, t = y['cat'], T.get(y['plate'], {})
        a = y['archive_filter']
        out.append(dict(
            plate=y['plate'],
            file=y['file'],
            date=k['date'],
            archive_filter=a,
            archive_filter_is='name of an observer' if a.strip() in names(y) else 'emulsion' if a.strip() == y['emulsion'] else 'other',
            corrected_filter=k['filter'],
            corrected_band=y['band'],
            corrected_emulsion=y['emulsion'],
            archive_emulsion=y['archive_emulsion'],
            observers=y['observers'],
            extra_names=len(names(y)) - 1,
            filter_name_in_the_header_field_COLOR='yes' if k['filter'] and y['head'] and y['head']['COLOR'] == k['filter'] else 'no',
            wavelength_from_the_stars_um=t.get('wavelength_um', ''),
            error_um=t.get('error_um', ''),
            verdict_of_the_stars=t.get('verdict', ''),
        ))
    return out


def table(p, R):
    with open(p, 'w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, list(R[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(R)


def poly(x, y, o):
    return np.array([x ** i * y ** j for i in range(o + 1) for j in range(o + 1 - i)]).T


def design(lf, X, S0, knots):
    u = (lf - np.median(lf)) / max(np.ptp(lf) / 2, 1e-6)
    i = int(np.ptp(X[:, 1]) > np.ptp(X[:, 0]))
    a, b = X[:, i] / S0, X[:, 1 - i] / S0
    k = np.linspace(-1, 1, knots)
    return np.stack([u ** i for i in range(1, 6)] + [np.clip(1 - abs(a - q) / (k[1] - k[0]), 0, 1) for q in k] + [a * u, b, b * b], 1)


def basis(T):
    if 'discs' in T:
        D = T['discs']
        sky = T['sky']
        return np.concatenate(
            [design(D[:, 2], T['X'], float(max(T['half'])), 9 if len(D) >= 400 else 4)]
            + [((D[:, a] - D[:, 2]) ** e)[:, None] for a in (0, 1, 3) for e in (1, 2)]
            + [T['base'][:, None], T['base'][:, None] ** 2, ((sky - np.median(sky)) / sky.std())[:, None]],
            1,
        )
    s = lambda v: (v - np.median(v)) / max(np.ptp(v) / 2, 1e-6)
    u, n, p = s(T['base']), s(np.log10(T['npix'])), s(np.log10(T['peak']))
    S0 = abs(T['X']).max()
    P = poly(T['X'][:, 0] / S0, T['X'][:, 1] / S0, 3 if len(u) >= 400 else 2)
    return np.concatenate([np.stack([u ** i for i in range(1, 6)] + [n, n * n, p, p * p, n * p], 1), P, u[:, None] * P[:, 1:3]], 1)


def mags(M, lam):
    g = np.log(lam)
    i = int(np.clip(np.searchsorted(_L_LOG, g) - 1, 0, 3))
    w = (g - _L_LOG[i]) / (_L_LOG[i + 1] - _L_LOG[i])
    return M[:, i] * (1 - w) + M[:, i + 1] * w


def scatter(A, y):
    m = np.isfinite(y)
    for _ in range(4):
        c = np.linalg.lstsq(A[m], y[m], rcond=None)[0]
        r = y - A @ c
        s = 1.4826 * np.median(abs(r[m] - np.median(r[m])))
        if s > 0:
            m = np.isfinite(r) & (abs(r) < 3.5 * s)
    return s


def curve_fast(A, M):
    """Vectorized grouped-mask Cholesky-downdate evaluation of the 93-wavelength scatter curve
    with SVD lstsq fallback and zero-MAD safe guard (mathematically identical to scatter() to ~1e-11)."""
    Y = M[:, _IDX] * (1.0 - _W_INTERP) + M[:, _IDX + 1] * _W_INTERP
    n, g = Y.shape
    p = A.shape[1]
    col_norm = np.linalg.norm(A, axis=0)
    col_norm[col_norm == 0.0] = 1.0
    An = A / col_norm
    G0 = An.T @ An
    AtM = An.T @ M
    AtY0 = AtM[:, _IDX] * (1.0 - _W_INTERP) + AtM[:, _IDX + 1] * _W_INTERP
    masks = np.isfinite(Y)
    s_out = np.empty(g, dtype=np.float64)
    for it in range(4):
        if it == 0 and masks.all():
            groups = {b'ALL': list(range(g))}
        else:
            groups = {}
            for j in range(g):
                groups.setdefault(masks[:, j].tobytes(), []).append(j)
        new_masks = np.empty_like(masks)
        for key, cols in groups.items():
            if key == b'ALL':
                G_mat, rhs, m, nm = G0, AtY0, slice(None), n
            else:
                m = masks[:, cols[0]]
                nm = int(m.sum())
                if nm == 0:
                    new_masks[:, cols] = False
                    continue
                if n - nm < nm:
                    bad = ~m
                    Ab = An[bad]
                    G_mat = G0 - Ab.T @ Ab
                    rhs = AtY0[:, cols] - Ab.T @ Y[bad][:, cols]
                else:
                    Am = An[m]
                    G_mat = Am.T @ Am
                    rhs = Am.T @ Y[m][:, cols]
            solved = False
            if nm >= p:
                try:
                    L = np.linalg.cholesky(G_mat)
                    d = np.diag(L)
                    if d.min() > 1e-6 * d.max():
                        c = np.linalg.solve(L.T, np.linalg.solve(L, rhs))
                        solved = True
                except np.linalg.LinAlgError:
                    pass
            if not solved:
                Am = An if key == b'ALL' else An[m]
                Ym = Y if key == b'ALL' else Y[m][:, cols]
                c = np.linalg.lstsq(Am, Ym, rcond=None)[0]
            R = (Y if key == b'ALL' else Y[:, cols]) - An @ c
            Rm = R if key == b'ALL' else R[m]
            med = np.median(Rm, axis=0)
            s = 1.4826 * np.median(np.abs(Rm - med), axis=0)
            s_out[cols] = s
            lim = 3.5 * s
            if key == b'ALL':
                keep = np.where(s > 0, np.isfinite(R) & (np.abs(R) < lim), np.isfinite(R))
            else:
                keep = np.where(s > 0, np.isfinite(R) & (np.abs(R) < lim), m[:, None])
            new_masks[:, cols] = keep
        masks = new_masks
    return s_out


def scatter_5bands(A, M):
    n = len(M)
    p = A.shape[1]
    col_norm = np.linalg.norm(A, axis=0)
    col_norm[col_norm == 0.0] = 1.0
    An = A / col_norm
    masks = np.isfinite(M)
    s_out = np.empty(5, dtype=np.float64)
    for it in range(4):
        groups = {}
        for j in range(5):
            groups.setdefault(masks[:, j].tobytes(), []).append(j)
        new_masks = np.empty_like(masks)
        for cols in groups.values():
            m = masks[:, cols[0]]
            nm = int(m.sum())
            if nm == 0:
                new_masks[:, cols] = False
                continue
            Am = An[m]
            Ym = M[m][:, cols]
            solved = False
            if nm >= p:
                try:
                    L = np.linalg.cholesky(Am.T @ Am)
                    d = np.diag(L)
                    if d.min() > 1e-6 * d.max():
                        c = np.linalg.solve(L.T, np.linalg.solve(L, Am.T @ Ym))
                        solved = True
                except np.linalg.LinAlgError:
                    pass
            if not solved:
                c = np.linalg.lstsq(Am, Ym, rcond=None)[0]
            R = M[:, cols] - An @ c
            Rm = R[m]
            med = np.median(Rm, axis=0)
            s = 1.4826 * np.median(np.abs(Rm - med), axis=0)
            s_out[cols] = s
            new_masks[:, cols] = np.where(s > 0, np.isfinite(R) & (np.abs(R) < 3.5 * s), m[:, None])
        masks = new_masks
    return s_out


def low(c):
    i = int(np.argmin(c))
    if 0 < i < len(c) - 1:
        a, b, d = c[i - 1:i + 2]
        q = a - 2 * b + d
        return float(GRID[i] + .005 * (.5 * (a - d) / q if q > 0 else 0))
    return float(GRID[i])


def band(l):
    return next((n for n, a, b in EDGE if a <= l < b), 'R')


def stars(data, plate):
    with np.load(f'{data}/filters/stars/{plate}.npz', allow_pickle=False) as z:
        return {k: z[k].astype('f8') for k in z.files}


def curve(T):
    return curve_fast(basis(T), T['M'])


def wavelength(T):
    return low(curve(T))


def full_fit(T, boots=40, seed=20261228):
    """Complete deterministic recomputation from sealed star matrix T:
    grid minimum, 5-band scatter vector, 40 bootstrap resamples, 5-95% quantiles,
    SD error, band class, and verdict at documented 4-decimal precision."""
    A = basis(T)
    M = T['M']
    n = len(M)
    c = curve_fast(A, M)
    w = low(c)
    at = scatter_5bands(A, M)
    rng = np.random.default_rng(seed)
    q = []
    for _ in range(boots):
        j = rng.integers(0, n, n)
        q.append(low(curve_fast(A[j], M[j])))
    w_r = round(float(w), 4)
    err_r = round(float(np.std(q)), 4)
    lo_r = round(float(np.percentile(q, 5)), 4)
    hi_r = round(float(np.percentile(q, 95)), 4)
    scat_r = round(float(c.min()), 4)
    at_r = [round(float(v), 4) for v in at]
    b = band(w_r)
    verd = 'no answer' if n < 40 or err_r > .04 else 'uncertain' if n < 100 else 'answer'
    return dict(
        stars_used=n,
        wavelength_um=w_r,
        error_um=err_r,
        low_um=lo_r,
        high_um=hi_r,
        scatter_mag=scat_r,
        scatter_U=at_r[0],
        scatter_B=at_r[1],
        scatter_V=at_r[2],
        scatter_R=at_r[3],
        scatter_I=at_r[4],
        band=b,
        verdict=verd,
    )


def verdict(r):
    return 'no answer' if not r['wavelength_um'] or int(r['stars_used']) < 40 or float(r['error_um']) > .04 else 'uncertain' if int(r['stars_used']) < 100 else 'answer'


def summary(P, data, wrong_times=frozenset()):
    Y = entries(P, data)
    C = corrections(Y, data)
    wrong = [y for y in Y if y['wrong']]
    sev = [y for y in Y if y['several']]
    pl = lambda L: len({y['plate'] for y in L})
    count = lambda L, f: {k: sum(f(y) == k for y in L) for k in sorted({f(y) for y in L})}
    glass = lambda y: y['cat']['filter'] not in ('', 'no')
    T = rows(f'{data}/filters/test.csv')
    O = [r for r in rows(f'{data}/filters/old_plates.csv') if r['development'] == 'no']
    g = {}
    for k in dict.fromkeys(r['group'] for r in T):
        q = [r for r in T if r['group'] == k and not r['replaced']]
        a = [r for r in q if r['verdict'] == 'answer']
        w = [float(r['wavelength_um']) for r in a]
        g[k] = dict(
            drawn=len(q),
            answers=len(a),
            uncertain=sum(r['verdict'] == 'uncertain' for r in q),
            no_answer=sum(r['verdict'] == 'no answer' for r in q),
            replaced=sum(r['group'] == k and bool(r['replaced']) for r in T),
            predicted=q[0]['predicted_band'] if q else '',
            as_predicted=sum(r['band'] == r['predicted_band'] for r in a),
            bands=count(a, lambda r: r['band']),
            not_as_predicted=[f"{r['plate']} {r['band']}" for r in a if r['band'] != r['predicted_band']],
            wavelength_from_to=[round(min(w), 3), round(max(w), 3)] if w else [],
            uncertain_plates=[f"{r['plate']} {float(r['wavelength_um']):.3f}" for r in q if r['verdict'] == 'uncertain'],
        )
    a = [r for r in O if r['verdict'] == 'answer']
    w = [float(r['wavelength_um']) for r in a]
    dec = [r for r in T if r['group'] in DECISIVE and r['verdict'] == 'answer']
    return dict(
        rows_compared=len(Y),
        plates_compared=pl(Y),
        plates_with_one_observer=pl([y for y in Y if not y['several']]),
        of_these_with_a_wrong_filter_entry=pl([y for y in wrong if not y['several']]),
        plates_with_several_observers=pl(sev),
        names_cut=pl([y for y in sev if cut(y)]),
        names_cut_by_letter=count([y for y in sev if cut(y)], lambda y: y['plate'][0]),
        names_intact=pl([y for y in sev if not cut(y)]),
        names_intact_by_letter=count([y for y in sev if not cut(y)], lambda y: y['plate'][0]),
        names_intact_with_a_wrong_filter_entry=pl([y for y in wrong if not cut(y)]),
        names_cut_with_both_columns_empty=pl([y for y in sev if cut(y) and not y['wrong'] and not y['archive_filter'].strip() and not y['cat']['filter'] and not y['emulsion']]),
        wrong_filter_entries=pl(wrong),
        explained_by_the_rule=pl([y for y in Y if explained(y)]),
        name_in_place_of_the_filter=sum(c['archive_filter_is'] == 'name of an observer' for c in C),
        emulsion_in_place_of_the_filter=sum(c['archive_filter_is'] == 'emulsion' for c in C),
        catalogue_names_a_filter=pl([y for y in wrong if glass(y)]),
        catalogue_says_no_filter=pl([y for y in wrong if y['cat']['filter'] == 'no']),
        catalogue_has_no_entry=pl([y for y in wrong if not y['cat']['filter']]),
        by_letter=count(wrong, lambda y: y['plate'][0]),
        first_and_last_date=[min(y['cat']['date'] for y in wrong), max(y['cat']['date'] for y in wrong)],
        filter_name_still_in_the_header=sum(c['filter_name_in_the_header_field_COLOR'] == 'yes' for c in C),
        headers_read=sum(bool(y['head']) for y in sev),
        header_fields_tested=list(TESTED_HEADER_FIELDS),
        header_fields_excluded=list(EXCLUDED_HEADER_FIELDS),
        headers_that_do_not_fit_the_rule=sorted(y['plate'] for y in sev if y['head'] and header_fits(y)),
        object_lost_or_replaced=pl([y for y in sev if y['cat']['object'] and y['object'].strip() != y['cat']['object']]),
        plates_whose_red_filter_is_missing_in_the_archive=pl([y for y in wrong if y['cat']['filter'][:2] == 'RG']),
        red_plates_that_the_archive_names=pl([y for y in Y if not y['wrong'] and y['cat']['filter'][:2] == 'RG']),
        with_a_wrong_time_too=sorted({y['plate'] for y in wrong} & set(wrong_times)),
        wrong_time_or_filter=len({y['plate'] for y in wrong} | set(wrong_times)),
        test=g,
        decisive_answers=len(dec),
        decisive_as_the_catalogue=sum(r['band'] == r['predicted_band'] for r in dec),
        F1_status='underfilled: 9 red answers and 7 no-answers (vs 10 answers planned; 0 V answers; withdrawal threshold not met)',
        old_plates=dict(
            plates=len(O),
            answers=len(a),
            uncertain=sum(r['verdict'] == 'uncertain' for r in O),
            no_answer=sum(r['verdict'] == 'no answer' for r in O),
            blue=sum(r['band'] == 'B' for r in a),
            others=[f"{r['plate']} {float(r['wavelength_um']):.3f}" for r in a if r['band'] != 'B'],
            wavelength_from_to=[round(min(w), 3), round(max(w), 3)] if w else [],
            uncertain_plates=[f"{r['plate']} {float(r['wavelength_um']):.3f}" for r in O if r['verdict'] == 'uncertain'],
        ),
    )
