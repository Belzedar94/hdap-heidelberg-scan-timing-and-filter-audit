"""data/orbit_check.csv and data/orbit_check_in_outline.csv: where the orbit (JPL Horizons) puts an asteroid
at the middle of the plate, compared with the position that the observers measured on it.
Strict validation enforces exact requested vs returned key multisets (including multiplicity),
one-to-one finite epochs, exact Horizons row widths, valid calendar ISO-8601 UTC asked_utc,
exact EOP/target/site/frame/time-scale headers, and physical coordinate ranges."""
import csv, math, re, os
from datetime import datetime
import numpy as np
from hdap import rows, place, precise

WHEN = ('corrected', 'recorded', 'day_before', 'day_after', 'published')
KEY = ['fault', 'plate', 'file', 'asteroid', 'published_mjd', 'corrected_middle_mjd', 'recorded_middle_mjd', 'measured_ra_deg', 'measured_dec_deg', 'given_to_seconds', 'mpc_line']
HEAD = KEY[:-1] + [f'orbit_{a}_{w}' for w in WHEN for a in ('ra', 'dec')] + [f'miss_{w}_arcsec' for w in WHEN] + ['mpc_line']
UTC_RE = re.compile(r'^(20\d\d-\d\d-\d\d)T(\d\d:\d\d:\d\d)Z$')
EOP_RE = re.compile(r'^EOP file : eop\.\d{6}\.p\d{6}$')


def valid_utc(s):
    if type(s) is not str or not UTC_RE.fullmatch(s):
        return False
    try:
        datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')
        return True
    except ValueError:
        return False


def _is_finite_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))


def _parse_finite(s, label):
    if type(s) is not str or not s.strip():
        raise ValueError(f'missing numeric value for {label}')
    if re.fullmatch(r'[-+]?(nan|inf|infinity)', s.strip(), re.I):
        raise ValueError(f'non-finite value {s!r} for {label}')
    v = float(s)
    if not math.isfinite(v):
        raise ValueError(f'non-finite float {s!r} for {label}')
    return v


def selection(outputs, data_dir=None):
    """one numbered asteroid for each wrong plate with published positions: positions given to the second first, then nearest in time to the corrected middle"""
    if data_dir is None:
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
    files = {}
    for x in rows(os.path.join(outputs, 'corrections.csv')):
        files.setdefault((x['plate'], x['group']), (x['file'], x['recorded_middle_mjd']))
    rec = {x['file']: x['recorded_middle_mjd'] for x in rows(os.path.join(outputs, 'corrections.csv'))}
    M = {}
    for x in rows(os.path.join(outputs, 'single_slips.csv')):
        files[x['plate'], 'S'] = (x['file'], None)
    for x in rows(os.path.join(data_dir, 'hdap_plates.csv')):
        rec.setdefault(x['file'], f"{float(x['date_obs_mjd']):.5f}")
    for x in rows(os.path.join(outputs, 'published_matches.csv')):
        if re.match(r'\d{5}', x['mpc_line']):
            M.setdefault((x['fault'], x['plate']), []).append(x)
    out = []
    for (g, p), L in sorted(M.items()):
        x = min(L, key=lambda x: (not precise(x['mpc_line']), abs(float(x['difference_min'])), x['mpc_line']))
        f = files[p, g][0]
        a, d = place(x['mpc_line'])
        out.append(dict(fault=g, plate=p, file=f, asteroid=x['mpc_line'][:5], published_mjd=x['published_mjd'], corrected_middle_mjd=x['corrected_middle_mjd'], recorded_middle_mjd=rec[f], measured_ra_deg=f'{a:.6f}', measured_dec_deg=f'{d:.6f}', given_to_seconds='yes' if precise(x['mpc_line']) else 'no', mpc_line=x['mpc_line']))
    return out


def selection_in_outline(root, outputs):
    """secondary strict in-outline selection: restricts candidate numbered-asteroid lines to positions inside the archived WCS outline"""
    D = {r['file']: [float(r[f'{k}{i}_deg']) for i in range(1, 5) for k in ('ra', 'dec')] for r in rows(f'{root}/data/outlines.csv')}
    files = {}
    for x in rows(os.path.join(outputs, 'corrections.csv')):
        files.setdefault((x['plate'], x['group']), (x['file'], x['recorded_middle_mjd']))
    rec = {x['file']: x['recorded_middle_mjd'] for x in rows(os.path.join(outputs, 'corrections.csv'))}
    for x in rows(os.path.join(outputs, 'single_slips.csv')):
        files[x['plate'], 'S'] = (x['file'], None)
    for x in rows(os.path.join(root, 'data', 'hdap_plates.csv')):
        rec.setdefault(x['file'], f"{float(x['date_obs_mjd']):.5f}")
    M = {}
    for x in rows(os.path.join(outputs, 'published_matches.csv')):
        if re.match(r'\d{5}', x['mpc_line']):
            f = files[x['plate'], x['fault']][0]
            a, d = place(x['mpc_line'])
            if outside(D[f], a, d) <= 0:
                M.setdefault((x['fault'], x['plate']), []).append(x)
    out = []
    for (g, p), L in sorted(M.items()):
        x = min(L, key=lambda x: (not precise(x['mpc_line']), abs(float(x['difference_min'])), x['mpc_line']))
        f = files[p, g][0]
        a, d = place(x['mpc_line'])
        out.append(dict(fault=g, plate=p, file=f, asteroid=x['mpc_line'][:5], published_mjd=x['published_mjd'], corrected_middle_mjd=x['corrected_middle_mjd'], recorded_middle_mjd=rec[f], measured_ra_deg=f'{a:.6f}', measured_dec_deg=f'{d:.6f}', given_to_seconds='yes' if precise(x['mpc_line']) else 'no', mpc_line=x['mpc_line']))
    return out


def times(r):
    """the five times of WHEN as MJD, five decimals"""
    c = _parse_finite(r['corrected_middle_mjd'], 'corrected_middle_mjd')
    return [c, _parse_finite(r['recorded_middle_mjd'], 'recorded_middle_mjd'), round(c - 1, 5), round(c + 1, 5), _parse_finite(r['published_mjd'], 'published_mjd')]


PLACE = {'Heidelberg-Konigstuhl': '8.7216, 49.3985363, .570533', 'GEOCENTRIC': '0.0, 0.0, -6378.137'}
COLUMNS = {'place': 'R.A.___(ICRF), DEC____(ICRF),', 'height': 'Azi_(a-app), Elev_(a-app),', 'angle': 'S-O-T,/r,'}
ORBIT_KEYS = {'asteroid', 'mjd', 'asked_utc', 'head', 'table'}
SUN_KEYS = {'plate', 'mjd', 'asked_utc', 'head', 'table'}


def head_fits(a, body, site, what):
    """strict header check: exact line count, exact target body + source tag, Earth (399) DE441,
    exact station coordinates, airless, DEG/JD, valid EOP file syntax, and exact ordered columns."""
    if not isinstance(a, dict):
        return False
    raw_head = a.get('head')
    if not isinstance(raw_head, list) or not all(type(l) is str for l in raw_head):
        return False
    if site not in PLACE or what not in COLUMNS:
        return False
    h = [' '.join(l.split()) for l in raw_head]
    want = [
        None,
        'Center body name: Earth (399) {source: DE441}',
        f'Center-site name: {site}',
        f'Center geodetic : {PLACE[site]} {{E-lon(deg),Lat(deg),Alt(km)}}',
        'Atmos refraction: NO (AIRLESS)',
        *(['RA format : DEG'] if what == 'place' else []),
        'Time format : JD',
        None,
    ]
    if len(h) != len(want) + 1:
        return False
    # Line 0: strict target body and source
    if what == 'place':
        if type(body) is not int or body <= 0:
            return False
        if not re.fullmatch(rf'Target body name: {body} [^\x00-\x1f{{}}]+ \{{source: JPL#\d+\}}', h[0]):
            return False
    elif what == 'height':
        if h[0] != f'Target body name: {body} {{source: DE441}}':
            return False
    elif what == 'angle':
        if h[0] != f'Target body name: {body} {{source: DE441}}':
            return False
    # Exact fixed middle lines
    if not all(w in (None, l) for w, l in zip(want, h)):
        return False
    # Strict EOP file syntax
    if not EOP_RE.fullmatch(h[-2]):
        return False
    # Exact ordered column header
    if h[-1].replace(' ', '') != ('Date_________JDUT,,,' + COLUMNS[what]).replace(' ', ''):
        return False
    return True


def read_answer(a, body=None, site='Heidelberg-Konigstuhl', what='place'):
    """an answer of JPL Horizons as it came: MJD -> the numbers asked for.
    Refused with ValueError on wrong type, bad schema, invalid UTC, bad header,
    wrong row column width, non-finite values, out-of-range coordinates, or epoch mismatch."""
    if not isinstance(a, dict):
        raise ValueError(f'Horizons answer must be an object, got {type(a).__name__}')
    want_keys = ORBIT_KEYS if what == 'place' else SUN_KEYS
    if set(a.keys()) != want_keys:
        raise ValueError(f'Horizons answer keys {sorted(a.keys())} != {sorted(want_keys)}')
    if not valid_utc(a.get('asked_utc')):
        raise ValueError(f"invalid Horizons asked_utc {a.get('asked_utc')!r}")
    if what == 'place':
        if type(a.get('asteroid')) is not int or a['asteroid'] <= 0:
            raise ValueError(f"invalid Horizons asteroid id {a.get('asteroid')!r}")
        tgt = body if body is not None else a['asteroid']
    else:
        if type(a.get('plate')) is not str or not a['plate']:
            raise ValueError(f"invalid Horizons plate id {a.get('plate')!r}")
        tgt = body
    if not head_fits(a, tgt, site, what):
        raise ValueError('Horizons header does not match query contract')
    m = a.get('mjd')
    tbl = a.get('table')
    if not isinstance(m, list) or not m or not all(_is_finite_num(t) for t in m):
        raise ValueError('Horizons mjd list is empty or contains non-finite entries')
    if not isinstance(tbl, list) or not all(type(l) is str for l in tbl):
        raise ValueError('Horizons table must be a list of strings')
    if len(tbl) != len(m) or len(set(m)) != len(m) or m != sorted(m):
        raise ValueError('Horizons table length or mjd uniqueness/ordering mismatch')

    out = {}
    for row_idx, (line, t) in enumerate(zip(tbl, m)):
        parts = [v.strip() for v in line.split(',')]
        # Every Horizons CSV line ends with a trailing comma -> exact 6 fields, last empty
        if len(parts) != 6 or parts[-1] != '':
            raise ValueError(f'Horizons row {row_idx} has width {len(parts)} (expected 6 with trailing comma)')
        jd = _parse_finite(parts[0], f'row[{row_idx}].jdut')
        if abs(jd - 2400000.5 - float(t)) > 1e-9:
            raise ValueError(f'Horizons row {row_idx} JDUT {jd} does not match requested MJD {t}')
        if what == 'place':
            ra = _parse_finite(parts[3], f'row[{row_idx}].ra')
            dec = _parse_finite(parts[4], f'row[{row_idx}].dec')
            if not (0.0 <= ra <= 360.0 and -90.0 <= dec <= 90.0):
                raise ValueError(f'Horizons row {row_idx} RA/Dec out of range ({ra}, {dec})')
            out[t] = (ra, dec)
        elif what == 'height':
            azi = _parse_finite(parts[3], f'row[{row_idx}].azi')
            elev = _parse_finite(parts[4], f'row[{row_idx}].elev')
            if not (0.0 <= azi <= 360.0 and -90.0 <= elev <= 90.0):
                raise ValueError(f'Horizons row {row_idx} Azi/Elev out of range ({azi}, {elev})')
            out[t] = (elev,)
        elif what == 'angle':
            ang = _parse_finite(parts[3], f'row[{row_idx}].angle')
            if not (0.0 <= ang <= 180.0):
                raise ValueError(f'Horizons row {row_idx} Sun-Earth-Moon angle out of range ({ang})')
            if parts[4] not in ('/T', '/L'):
                raise ValueError(f'Horizons row {row_idx} unexpected phase indicator {parts[4]!r}')
            out[t] = (ang,)
    return out


def bound(R, answers):
    """Exact multiset binding between CSV table R and stored Horizons answers.
    Rejects duplicates, unrequested/surplus answers, missing answers, malformed rows,
    non-finite values, or coordinate discrepancies > 6e-7 deg."""
    if not isinstance(answers, list):
        return [f'answers root must be a list, got {type(answers).__name__}']
    A, bad = {}, []
    for idx, a in enumerate(answers):
        label = a.get('asteroid') if isinstance(a, dict) else f'index {idx}'
        try:
            parsed = read_answer(a)
            key = (a['asteroid'], tuple(a['mjd']))
            if key in A:
                raise ValueError('duplicate answer key')
            A[key] = parsed
        except (ValueError, KeyError, IndexError, TypeError) as e:
            bad.append(f'answer[{idx}] ({label}): {e}')
    want_keys = set()
    for row_idx, r in enumerate(R):
        try:
            t = times(r)
            ast_id = int(r['asteroid'])
            key = (ast_id, tuple(sorted(set(t))))
            want_keys.add(key)
            d = A.get(key)
            if d is None:
                bad.append(f"{r.get('plate', row_idx)}: missing Horizons answer {key[0]}")
                continue
            for w, m in zip(WHEN, t):
                ra_csv = _parse_finite(r[f'orbit_ra_{w}'], f'{r["plate"]}.orbit_ra_{w}')
                dec_csv = _parse_finite(r[f'orbit_dec_{w}'], f'{r["plate"]}.orbit_dec_{w}')
                if not (abs(ra_csv - d[m][0]) <= 6e-7 and abs(dec_csv - d[m][1]) <= 6e-7):
                    bad.append(f"{r['plate']}:{w}")
                    break
        except (ValueError, KeyError, TypeError) as e:
            bad.append(f"row[{row_idx}] ({r.get('plate', '?')}): {e}")
    surplus = sorted(set(A.keys()) - want_keys)
    for s in surplus:
        bad.append(f'surplus unrequested answer for asteroid {s[0]}')
    return bad


def read_sun_answers(answers):
    """Strict multiset parser for horizons_sun.json: rejects non-list, duplicates,
    and any malformed Sun/Moon answer instead of silently overwriting via dict.update()."""
    if not isinstance(answers, list):
        return {}, [f'horizons_sun.json root must be a list, got {type(answers).__name__}']
    out, seen_req, errs = {}, set(), []
    for idx, a in enumerate(answers):
        if not isinstance(a, dict):
            errs.append(f'sun answer[{idx}] must be an object, got {type(a).__name__}')
            continue
        plate = a.get('plate')
        try:
            if plate == 'D2050':
                parsed = read_answer(a, 'Moon (301)', 'GEOCENTRIC', 'angle')
            else:
                parsed = read_answer(a, 'Sun (10)', 'Heidelberg-Konigstuhl', 'height')
            req_key = (plate, tuple(a['mjd']))
            if req_key in seen_req:
                errs.append(f'sun answer[{idx}] ({plate}): duplicate request key')
                continue
            seen_req.add(req_key)
            for m, v in parsed.items():
                k = (plate, f'{m:.5f}')
                if k in out:
                    errs.append(f'sun answer[{idx}] ({plate}): duplicate epoch {k[1]}')
                else:
                    out[k] = v[0]
        except (ValueError, KeyError, IndexError, TypeError) as e:
            errs.append(f'sun answer[{idx}] ({plate!r}): {e}')
    return out, errs


def bend(r):
    a, b, c = (vec(float(r[f'orbit_ra_{w}']), float(r[f'orbit_dec_{w}'])) for w in ('day_before', 'corrected', 'day_after'))
    return math.degrees(float(np.linalg.norm(b - (a + c) / 2))) * 3600


def ahead(r):
    dt, w = float(r['corrected_middle_mjd']) - float(r['recorded_middle_mjd']), 'recorded'
    if not .2 < abs(dt) < 1.01:
        dt, w = float(r['corrected_middle_mjd']) - float(r['published_mjd']), 'published'
    if abs(dt) < 1e-4:
        return None
    q = {w: vec(float(r[f'orbit_ra_{w}']), float(r[f'orbit_dec_{w}'])) for w in WHEN}
    u, v = (q['corrected'] - q[w]) * math.copysign(1, dt), q['day_after'] - q['day_before']
    return float(u @ v / np.linalg.norm(u) / np.linalg.norm(v))


def outside(L, a, d):
    V = [vec(L[i], L[i + 1]) for i in range(0, 8, 2)]
    c = sum(V)
    x = vec(a, d)
    w = []
    for i in range(4):
        n = np.cross(V[i], V[(i + 1) % 4])
        n = n / np.linalg.norm(n)
        w.append(math.degrees(math.asin(max(-1, min(1, float(n @ x) * math.copysign(1, float(n @ c)))))))
    return -min(w)


def outlines(root):
    D = {r['file']: [float(r[f'{k}{i}_deg']) for i in range(1, 5) for k in ('ra', 'dec')] for r in rows(f'{root}/data/outlines.csv')}
    F = {}
    for t in ('corrections', 'single_slips'):
        for r in rows(f'{root}/outputs/{t}.csv'):
            F.setdefault(r['plate'], r['file'])
    n, best = [0, 0], {}
    for r in rows(f'{root}/outputs/published_matches.csv'):
        o = outside(D[F[r['plate']]], *place(r['mpc_line']))
        n[o > 0] += 1
        best[r['plate']] = min(o, best.get(r['plate'], 99))
    return dict(
        positions_inside=n[0],
        positions_outside=n[1],
        plates=len(best),
        plates_without_one_inside=sorted(p for p, o in best.items() if o > 0),
        orbit_test_outside={r['plate']: round(o, 2) for r in rows(f'{root}/data/orbit_check.csv') for o in [outside(D[r['file']], float(r['measured_ra_deg']), float(r['measured_dec_deg']))] if o > 0},
    )


def vec(a, d):
    a, d = math.radians(a), math.radians(d)
    return np.array([math.cos(d) * math.cos(a), math.cos(d) * math.sin(a), math.sin(d)])


def miss(r, w):
    u, v = vec(float(r['measured_ra_deg']), float(r['measured_dec_deg'])), vec(float(r[f'orbit_ra_{w}']), float(r[f'orbit_dec_{w}']))
    return math.degrees(math.atan2(float(np.linalg.norm(np.cross(u, v))), float(u @ v))) * 3600


def _summarize_rows(R, headline_ids=None):
    out = {}
    groups = [
        ('E Bruce', lambda x: x['fault'] == 'E' and x['plate'][0] == 'B'),
        ('E other telescopes', lambda x: x['fault'] == 'E' and x['plate'][0] != 'B'),
        *((g, lambda x, g=g: x['fault'] == g) for g in 'MNCFS'),
        ('all', lambda x: True),
    ]
    if headline_ids is not None:
        groups.append(('in_459_headline', lambda x: x['plate'] in headline_ids and not (x['fault'] == 'E' and x['plate'][0] == 'B')))
    for g, pickd in groups:
        q = [x for x in R if pickd(x)]
        m = {w: [float(x[f'miss_{w}_arcsec']) for x in q] for w in WHEN}
        dt = []
        for x in q:
            move = float(x['corrected_middle_mjd']) - float(x['recorded_middle_mjd'])
            if x['given_to_seconds'] == 'no' or abs(move) > 1.01:
                continue
            u, v, z = (vec(float(x[a]), float(x[b])) for a, b in (('orbit_ra_corrected', 'orbit_dec_corrected'), ('orbit_ra_recorded', 'orbit_dec_recorded'), ('measured_ra_deg', 'measured_dec_deg')))
            d = u - v
            L = float(d @ d)
            if math.degrees(L ** .5) * 3600 > 60:
                dt.append(float((z - u) @ d / L) * move * 1440)
        coinc = sum(1 for x in q if times(x)[1] in (times(x)[2], times(x)[3]))
        gt15 = [x for x in q if x['plate'] not in ('B2167a', 'B2168b') and float(x['miss_corrected_arcsec']) > 15.0]
        gt15_max = max(gt15, key=lambda x: float(x['miss_corrected_arcsec'])) if gt15 else None
        all_max = max(q, key=lambda x: float(x['miss_corrected_arcsec'])) if q else None
        out[g] = dict(
            plates=len(q),
            different_positions=len({x['mpc_line'] for x in q}),
            given_to_seconds=sum(x['given_to_seconds'] == 'yes' for x in q),
            archived_coincides_with_1d_alternative=coinc,
            misses_above_15_arcsec_excl_00587=len(gt15),
            misses_above_15_arcsec_given_to_seconds=sorted(x['plate'] for x in gt15 if x['given_to_seconds'] == 'yes'),
            largest_miss_above_15_excl_00587_arcsec=round(miss(gt15_max, 'corrected'), 3) if gt15_max else None,
            largest_miss_above_15_excl_00587_plate=gt15_max['plate'] if gt15_max else None,
            largest_miss_above_15_excl_00587_asteroid=gt15_max['asteroid'] if gt15_max else None,
            largest_miss_above_15_excl_00587_recorded_arcsec=round(miss(gt15_max, 'recorded'), 3) if gt15_max else None,
            nearer_at_the_corrected_than_at_the_recorded_middle=sum(a < b for a, b in zip(m['corrected'], m['recorded'])),
            nearest_of_the_four_times_is_the_corrected_one=sum(a < min(b) for a, *b in zip(m['corrected'], m['recorded'], m['day_before'], m['day_after'])),
            another_time_is_nearer=sorted(x['plate'] for x, a, *b in zip(q, m['corrected'], m['recorded'], m['day_before'], m['day_after']) if a >= min(b)),
            median_miss_corrected_arcsec=round(float(np.median(m['corrected'])), 3),
            largest_miss_corrected_arcsec=round(miss(all_max, 'corrected'), 3) if all_max else None,
            largest_miss_corrected_plate=all_max['plate'] if all_max else None,
            median_miss_recorded_arcsec=round(float(np.median(m['recorded'])), 3),
            smallest_miss_recorded_arcsec=min(m['recorded']),
            times_from_orbits=len(dt),
            time_from_orbit_minus_corrected_median_min=round(float(np.median(dt)), 1) if dt else None,
            half_of_them_within_min=round(float(np.median(np.abs(dt))), 1) if dt else None,
            farthest_min=round(float(max(np.abs(dt))), 1) if dt else None,
        )
    return out


def summary(path, headline_ids=None):
    return _summarize_rows(rows(path), headline_ids=headline_ids)


def summary_in_outline(root, headline_ids=None):
    """Secondary strict in-outline orbit summary: replaces the 3 outside-outline witnesses
    (B7252b, B7490b, B9329a) with their live Horizons in-outline counterparts from data/orbit_check_in_outline.csv."""
    base = rows(f'{root}/data/orbit_check.csv')
    rep = {(r['fault'], r['plate']): r for r in rows(f'{root}/data/orbit_check_in_outline.csv')}
    merged = [rep.get((r['fault'], r['plate']), r) for r in base]
    return _summarize_rows(merged, headline_ids=headline_ids)
