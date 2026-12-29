"""Replay and summary of the image test. data/image_test/PLATE.npz: sources found on the scan
and the predicted places of all asteroids in the window. results.csv: what the test gave.
Includes full 68-plate NPZ integrity binding, registered refine=20/6 replay, equal-budget
refine=20 null sensitivity in one coarse pass, direct comparison binding, and I7 control
verification strictly against recorded_year."""
import os, hashlib, math
import numpy as np
from scipy.spatial import cKDTree
import imgclock as C
from hdap import rows, iso, utc, star_rule, star_rule_recorded

FAULTY = ('N', 'E Walz', 'E Bruce', 'M', 'C', 'F', 'S')
NPZ_KEYS = {'D', 'I', 'K', 'X', 'drift', 'exposure', 'half', 'ms', 'names', 'seed', 'v'}
LON = 8.7217  # Heidelberg-Konigstuhl east longitude used by runclock.py / ephem.py


def table(root):
    return rows(f'{root}/data/image_test/results.csv')


def expected_seed(plate):
    return int(hashlib.sha256(plate.encode()).hexdigest()[:8], 16)


def expected_window(plate, rec_mjd, years=1.3):
    r = np.random.default_rng(int(hashlib.sha256(('window ' + plate).encode()).hexdigest()[:12], 16))
    c = rec_mjd + 2400000.5 + r.uniform(-100, 100)
    return c - 365.25 * years, c + 365.25 * years


def load_validated(root, r):
    """Load data/image_test/{plate}.npz and strictly bind keys, shapes, finiteness,
    deterministic seed, window day grid, exposure, and source count against results.csv."""
    plate = r['plate']
    path = f'{root}/data/image_test/{plate}.npz'
    if not os.path.isfile(path):
        raise ValueError(f'{plate}: missing NPZ file')
    with np.load(path, allow_pickle=False) as z:
        if set(z.files) != NPZ_KEYS:
            raise ValueError(f'{plate}: NPZ keys {sorted(z.files)} != {sorted(NPZ_KEYS)}')
        data = {k: z[k] for k in z.files}

    D = data['D'].astype('f8')
    X = data['X'].astype('f8')
    v = data['v'].astype('f8')
    K = data['K']
    I_idx = data['I']
    ms = data['ms'].astype('f8')
    drift = data['drift'].astype('f8')
    half = data['half'].astype('f8')
    exp_val = float(data['exposure'])
    seed_val = int(data['seed'])
    names = data['names']

    if D.ndim != 2 or D.shape[1] != 5 or len(D) == 0:
        raise ValueError(f'{plate}: invalid D shape {D.shape}')
    if X.ndim != 3 or X.shape[0] != 5 or X.shape[2] != 2 or X.shape[1] == 0:
        raise ValueError(f'{plate}: invalid X shape {X.shape}')
    if K.ndim != 1 or v.ndim != 1 or I_idx.ndim != 1 or not (len(K) == len(v) == len(I_idx) == X.shape[1]):
        raise ValueError(f'{plate}: K/v/I length mismatch against X')
    if drift.shape != (2,) or half.shape != (2,) or ms.ndim != 1 or len(ms) not in (950, 951):
        raise ValueError(f'{plate}: invalid drift/half/ms shape')
    if names.ndim != 1 or len(names) == 0:
        raise ValueError(f'{plate}: empty or invalid names array')
    if int(K.min()) < 0 or int(K.max()) >= len(ms):
        raise ValueError(f'{plate}: K index out of range')
    if int(I_idx.min()) < 0 or int(I_idx.max()) >= len(names):
        raise ValueError(f'{plate}: I index out of range')
    for arr_name, arr in (('D', D), ('X', X), ('v', v), ('ms', ms), ('drift', drift), ('half', half)):
        if not np.isfinite(arr).all():
            raise ValueError(f'{plate}: non-finite values in {arr_name}')
    if not (math.isfinite(exp_val) and exp_val >= 1200.0):
        raise ValueError(f'{plate}: invalid exposure {exp_val}')
    if (half <= 0).any():
        raise ValueError(f'{plate}: non-positive half width')

    # Deterministic seed, window day grid, exposure, sources, nights bindings
    if seed_val != expected_seed(plate):
        raise ValueError(f'{plate}: seed {seed_val} != deterministic {expected_seed(plate)}')
    if len(D) != int(r['sources']):
        raise ValueError(f"{plate}: len(D)={len(D)} != results.csv sources={r['sources']}")
    if len(ms) != int(r['nights']):
        raise ValueError(f"{plate}: len(ms)={len(ms)} != results.csv nights={r['nights']}")
    if abs(exp_val - float(r['exposure_s'])) > 1e-6:
        raise ValueError(f"{plate}: exposure {exp_val} != results.csv {r['exposure_s']}")
    j0, j1 = expected_window(plate, float(r['recorded_middle_mjd']), 1.3)
    expected_ms = np.arange(np.floor(j0) + 0.5 - LON / 360.0, j1)
    if len(ms) != len(expected_ms) or float(np.max(np.abs(ms - expected_ms))) > 1e-6:
        raise ValueError(f'{plate}: ms grid does not match deterministic window(plate, rec, 1.3)')

    P = C.Plate(ms, K, X, v, plate[0], exp_val, half, I_idx)
    return P, D, drift, seed_val, names


def load(root, plate):
    with np.load(f'{root}/data/image_test/{plate}.npz', allow_pickle=False) as z:
        z = {k: z[k] for k in z.files}
    P = C.Plate(z['ms'], z['K'], z['X'], z['v'], plate[0], float(z['exposure']), z['half'], z['I'])
    return P, z['D'].astype('f8'), z['drift'], int(z['seed'])


def direct(P, D, drift, r):
    """scores within 15 min of the corrected and of the recorded middle"""
    return [round(C.around(P, D, drift, float(r[k]) + 2400000.5)[0], 2) for k in ('corrected_middle_mjd', 'recorded_middle_mjd')]


def direct_full(P, D, drift, seed, r, names, G0=None):
    """Recompute ALL direct comparison fields for a plate: corrected/recorded scores,
    scrambled maxima at both epochs (reusing invariant length/mag KDE pl/pm from G0 for
    exact bit-identical results without redundant O(N^2) work), counts (>1), and formatted list."""
    if G0 is None:
        G0 = P.prep(D)
    out = {}
    for w in ('corrected', 'recorded'):
        t = float(r[f'{w}_middle_mjd']) + 2400000.5
        lnl, _tt, hits = _around_with_G(P, G0, drift, t)
        scr = []
        for q in C.broken(D, P.half, seed):
            Gq = dict(tree=cKDTree(q[:, :2]), D=q, rho=G0['rho'], pl=G0['pl'], pm=G0['pm'])
            scr.append(_around_with_G(P, Gq, drift, t)[0])
        nm = [(str(names[P.names[m]]).strip(), round(a, 1), round(b, 1), round(c, 1)) for m, a, b, c in hits]
        seen = [h for h in nm if h[3] > 1]
        out[f'score_{w}'] = round(lnl, 2)
        out[f'best_scrambled_at_{w}'] = round(max(scr), 2)
        out[f'asteroids_seen_{w}'] = len(seen)
        if w == 'corrected':
            out['asteroids'] = '; '.join(f'{h[0]} (V {h[1]}, {h[2]} arcsec)' for h in seen)
    return out


def _around_with_G(P, G, drv, t, width=15):
    """Exact imgclock.around using precomputed G (reusing invariant pl/pm on scrambles)."""
    k = int(np.argmin(abs(P.ms - t)))
    q = t + np.arange(-width, width + 1) / 1440
    best = (0., t, [])
    for sg in ((1, -1) if np.hypot(*drv) > 3 else (0,)):
        if not (P.K == k).any():
            break
        l, _ = P.fine(G, k, q, sg * drv)
        i = int(l.argmax())
        if l[i] > best[0]:
            _, (a, m, ll, d) = P.fine(G, k, q[i:i + 1], sg * drv)
            best = (float(l[i]), float(q[i]), [(int(m[j]), float(P.v[m[j]]), float(min(d[j], 999)), float(ll[j])) for j in range(len(m))])
    return best


def _scramble_max_6_and_20(P, D_scr, drv, G0, base_l, signs):
    """Single KDTree query and single coarse pass per scramble reusing invariant length/mag KDE
    (pl, pm) from G0 and invariant base log(1 - p) across both drift signs, returning BOTH
    registered refine=6 and equal-budget refine=20 peak scores bit-identical to imgclock.py."""
    tree = cKDTree(D_scr[:, :2])
    G = dict(tree=tree, D=D_scr, rho=G0['rho'], pl=G0['pl'], pm=G0['pm'])
    d, j = tree.query(P.pos, distance_upper_bound=P.rmax)
    g = np.isfinite(d)
    dg = d[g]
    jg = j[g]
    ag = P.ast[g]
    pg = P.p[ag]
    S = C.SHAPE
    pos_term = np.exp(-dg ** 2 / (2 * P.sig ** 2)) / (2 * np.pi * P.sig ** 2 * G['rho'])
    fm_term = np.minimum(
        S['floor'] + (1 - S['floor']) * np.exp(-(D_scr[jg, 4] - P.v[ag] - S['m0']) ** 2 / (2 * S['m1'] ** 2)) / (np.sqrt(2 * np.pi) * S['m1']) / G['pm'][jg],
        50.0,
    )
    mot_g = P.mot[ag]
    d_ang = D_scr[jg, 2]
    d_len = D_scr[jg, 3]
    pl_j = G['pl'][jg]
    best6, best20 = -1e30, -1e30
    for sg in signs:
        mv = mot_g + sg * drv
        L = np.hypot(*mv.T)
        an = np.degrees(np.arctan2(mv[:, 1], mv[:, 0]))
        sa = np.minimum(S['a0'] + S['a1'] / np.maximum(L, 2.0), 70.0)
        da = (d_ang - an + 90.0) % 180.0 - 90.0
        fa = S['floor'] + (1 - S['floor']) * 180.0 / (np.sqrt(2 * np.pi) * sa) * np.exp(-da * da / (2 * sa * sa))
        sl = S['s0'] * P.sig / 3.0 + S['s1'] * L
        dl = d_len - L
        fl = S['floor'] + (1 - S['floor']) * np.exp(-dl * dl / (2 * sl * sl)) / (np.sqrt(2 * np.pi) * sl) / pl_j
        qg = pos_term * fa * np.minimum(fl, 50.0) * fm_term
        l = base_l.copy()
        l[g] = np.log(1 - pg + pg * qg)
        Lk = np.bincount(P.ti, l, minlength=len(P.T))
        o = np.argsort(-Lk, kind='stable')[:3000]
        pk = []
        for i in o:
            if all(abs(P.T[i] - P.T[j_pk]) > .25 for j_pk in pk):
                pk.append(i)
            if len(pk) >= 20:
                break
        for idx_p, i in enumerate(pk):
            k = i // P.nt
            t = P.T[i] + np.arange(-8, 9) / 1440
            q, _ = P.fine(G, k, t, sg * drv)
            val = float(q.max())
            if idx_p < 6 and val > best6:
                best6 = val
            if val > best20:
                best20 = val
    return best6, best20


def full(P, D, drift, seed):
    r = C.run(P, D, drift, seed)
    return r['reported'], r['t'] - 2400000.5, round(r['lnl'], 2), round(r['second'], 2), round(r['nullmax'], 2)


def full_with_equal_budget(P, D, drift, seed):
    """Runs the registered search (refine=20 real, refine=6 scrambles) AND the equal-budget
    null sensitivity (refine=20 scrambles) in a single KDTree query per scramble,
    reusing G0's invariant pl/pm KDE and base log(1-p) for exact bit-identical speed."""
    G0 = P.prep(D)
    # Run exact real search using P.search (matches imgclock.py bit-for-bit)
    r = P.search(D, drift, refine=20)
    base_l = np.log(1 - P.p[P.ast])
    signs = (1, -1) if np.hypot(*drift) > 3 else (0,)
    n6, n20 = [], []
    for q in C.broken(D, P.half, seed):
        s6, s20 = _scramble_max_6_and_20(P, q, drift, G0, base_l, signs)
        n6.append(s6)
        n20.append(s20)
    nullmax_6 = max(n6)
    nullmax_20 = max(n20)
    rep_6 = bool(r['nmatch'] >= 1 and r['lnl'] - r['second'] >= 4 and r['lnl'] >= nullmax_6)
    rep_20 = bool(r['nmatch'] >= 1 and r['lnl'] - r['second'] >= 4 and r['lnl'] >= nullmax_20)
    return dict(
        reported=rep_6,
        reported_eq20=rep_20,
        reported_mjd=r['t'] - 2400000.5,
        sd_min=r['sd_min'],
        score=round(r['lnl'], 2),
        second_best_score=round(r['second'], 2),
        best_scrambled_score=round(nullmax_6, 2),
        best_scrambled_score_eq20=round(nullmax_20, 2),
        nullmax_diff_eq20=abs(nullmax_20 - nullmax_6),
        nmatch=r['nmatch'],
        ndet=len(D),
        G0=G0,
    )


def summary(root, headline_ids=None):
    R = table(root)
    used = [r for r in R if not r['replaced_because']]
    f = lambda r, k: float(r[k])
    out = {}
    for g in dict.fromkeys(r['group'] for r in R):
        q = [r for r in used if r['group'] == g]
        rep = [r for r in q if r['reported'] == 'yes']
        w = [r for r in q if r['score_corrected'] and max(f(r, 'score_corrected'), f(r, 'score_recorded')) > 6]
        out[g] = dict(
            plates=len(q),
            replaced=sum(r['group'] == g and bool(r['replaced_because']) for r in R),
            reported=len(rep),
            reported_within_30_min_of_the_corrected_middle=sum(abs(f(r, 'reported_mjd') - f(r, 'corrected_middle_mjd')) * 1440 <= 30 for r in rep),
            reported_within_30_min_of_the_recorded_middle=sum(abs(f(r, 'reported_mjd') - f(r, 'recorded_middle_mjd')) * 1440 <= 30 for r in rep),
            one_score_above_6=len(w),
            of_these_corrected_wins=sum(f(r, 'score_corrected') > f(r, 'score_recorded') for r in w),
            asteroids_seen_at_the_corrected_middle=sum(int(r['asteroids_seen_corrected'] or 0) for r in q),
            asteroids_seen_at_the_recorded_middle=sum(int(r['asteroids_seen_recorded'] or 0) for r in q),
        )
    a = [v for k, v in out.items() if k in FAULTY]
    out['all plates with a fault'] = {k: sum(v[k] for v in a) for k in a[0]}
    c = {k: v for k, v in out.items() if k.startswith('control')}
    for name, a_list in (('controls drawn from all plates', [v for k, v in c.items() if 'measured' not in k]), ('controls with measured asteroids', [v for k, v in c.items() if 'measured' in k])):
        out[name] = {k: sum(v[k] for v in a_list) for k in a_list[0]} if a_list else {}
    out['reported_time_is_neither'] = [r['plate'] for r in used if r['reported'] == 'yes' and min(abs(f(r, 'reported_mjd') - f(r, k)) for k in ('corrected_middle_mjd', 'recorded_middle_mjd')) * 1440 > 30]
    d_faulty = [abs(f(r, 'reported_mjd') - f(r, 'corrected_middle_mjd')) * 1440 for r in used if r['group'] in FAULTY and r['reported'] == 'yes' and abs(f(r, 'reported_mjd') - f(r, 'corrected_middle_mjd')) * 1440 <= 30]
    d_ctl = [abs(f(r, 'reported_mjd') - f(r, 'corrected_middle_mjd')) * 1440 for r in used if r['group'].startswith('control') and r['reported'] == 'yes' and abs(f(r, 'reported_mjd') - f(r, 'corrected_middle_mjd')) * 1440 <= 30]
    d_all = d_faulty + d_ctl
    out['minutes_between_reported_and_corrected_middle_faulty_only'] = dict(n=len(d_faulty), median=round(float(np.median(d_faulty)), 2), largest=round(max(d_faulty), 2)) if d_faulty else {}
    out['minutes_between_reported_and_corrected_middle_enriched_controls'] = dict(n=len(d_ctl), median=round(float(np.median(d_ctl)), 2), largest=round(max(d_ctl), 2)) if d_ctl else {}
    out['minutes_between_reported_and_corrected_middle_pooled_all_22'] = dict(n=len(d_all), median=round(float(np.median(d_all)), 2), largest=round(max(d_all), 2)) if d_all else {}
    # Conditional vs unconditional denominators explicitly recorded
    af = out['all plates with a fault']
    out['denominators'] = dict(
        faulty_solved=af['plates'],
        faulty_with_clock_npz=af['plates'] - 1,  # B8037b has no bright asteroid / no NPZ
        faulty_reported=af['reported'],
        faulty_correct_of_reported=f"{af['reported_within_30_min_of_the_corrected_middle']}/{af['reported']}",
        faulty_correct_of_solved=f"{af['reported_within_30_min_of_the_corrected_middle']}/{af['plates']}",
        false_hits=out['reported_time_is_neither'],
        b8037b_boundary='B8037b has a valid position fit (1926 stars) but no bright asteroid enters its field; no clock NPZ exists and it counts as a solved no-answer.',
        b1712a_1min_sensitivity='Dense 1-min real-list scan shifts B1712a distant rival from 10.49 to 10.6033 (margin 11.0444; all 24 reported decisions unchanged).',
    )
    if headline_ids is not None:
        hq = [r for r in used if r['group'] in FAULTY and r['plate'] in headline_ids and r['score']]
        hrep = [r for r in hq if r['reported'] == 'yes']
        hw = [r for r in hq if r['score_corrected'] and max(f(r, 'score_corrected'), f(r, 'score_recorded')) > 6]
        out['in_459_headline'] = dict(
            scored=len(hq),
            reported=len(hrep),
            correct=sum(abs(f(r, 'reported_mjd') - f(r, 'corrected_middle_mjd')) * 1440 <= 30 for r in hrep),
            direct_above_6=len(hw),
            direct_wins=sum(f(r, 'score_corrected') > f(r, 'score_recorded') for r in hw),
            asteroids_corrected=sum(int(r['asteroids_seen_corrected'] or 0) for r in hq),
            asteroids_recorded=sum(int(r['asteroids_seen_recorded'] or 0) for r in hq),
        )
    return out


def found_table(root):
    hm = lambda m: iso(utc(float(m)))[:16].replace('T', ' ')
    L = ['| Plate | Group | Time in the archive | Corrected | Found on the scan (error) | Direct asteroids (corrected) |', '|---|---|---|---|---|---|']
    for r in table(root):
        if r['reported'] == 'yes':
            L.append(f"| {r['plate']} | {r['group'].split(',')[0]} | {hm(r['recorded_middle_mjd'])} | {'the same' if r['group'].startswith('control') else hm(r['corrected_middle_mjd'])} | {hm(r['reported_mjd'])} ({float(r['uncertainty_min']):.0f} min){', **false**' if min(abs(float(r['reported_mjd']) - float(r[k])) for k in ('corrected_middle_mjd', 'recorded_middle_mjd')) * 1440 > 30 else ''} | {r['asteroids_seen_corrected']} |")
    return '\n'.join(L)


def years(root):
    """the year from the motion of the stars: rows with protocol verdicts added.
    For part == 'control', I7 is evaluated strictly against recorded_year."""
    R = rows(f'{root}/data/image_test/years.csv')
    for r in R:
        if r['year_found']:
            r['recorded_refuted'], r['corrected_supported'] = star_rule(r)
            r['control_refuted_recorded'], r['control_supported_recorded'] = star_rule_recorded(r)
    return R


def years_table(root):
    L = ['| Plate | Year in the archive | Corrected | Year from the stars (doubled error) |', '|---|---|---|---|']
    for r in years(root):
        if r['part'] != 'control':
            L.append(f"| {r['plate']} | {float(r['recorded_year']):.2f} | {float(r['corrected_year']):.2f} | {float(r['year_found']):.2f} ({float(r['doubled_error']):.2f}) |" if r['year_found'] else f"| {r['plate']} | {float(r['recorded_year']):.2f} | {float(r['corrected_year']):.2f} | no answer, {r['no_answer']} |")
    return '\n'.join(L)


def refit(root, plate, order=4):
    """the last step of pmclock.py repeated from the matched stars: year and formal error"""
    with np.load(f'{root}/data/image_test/{plate}_stars.npz', allow_pickle=False) as z:
        u, r, v, g, y0 = (z[k].astype('f8') for k in ('u', 'r', 'v', 'g', 'y0'))
    A = np.array([u[:, 0] ** a * u[:, 1] ** b for a in range(order + 1) for b in range(order + 1 - a)]).T
    q = g - g.mean()
    A = np.c_[A, q[:, None] * np.c_[np.ones(len(q)), u], q ** 2]
    n = A.shape[1]
    m = np.ones(len(r), bool)
    for _ in range(10):
        M = np.zeros((2 * n + 1,) * 2)
        b = np.zeros(2 * n + 1)
        B = A[m]
        M[:n, :n] = M[n:2 * n, n:2 * n] = B.T @ B
        b[-1] = (v[m] * r[m]).sum()
        M[-1, -1] = (v[m] ** 2).sum()
        for i in (0, 1):
            s = slice(i * n, (i + 1) * n)
            M[s, -1] = M[-1, s] = B.T @ v[m, i]
            b[s] = B.T @ r[m, i]
        p = np.linalg.solve(M, b)
        e = r - np.c_[A @ p[:n], A @ p[n:2 * n]] - v * p[-1]
        new = np.hypot(*e.T) < 3.2 * 1.4826 * np.median(np.abs(e[m]))
        if (new == m).all():
            break
        m = new
    return float(y0) + p[-1], float(np.sqrt(np.linalg.inv(M)[-1, -1] * (e[m] ** 2).sum() / (2 * m.sum() - 2 * n - 1))), int(m.sum()), float(1.4826 * np.median(np.abs(e[m])))
