"""Versioned offline replay adapter for the image and filter draws.
Keeps the originally hashed historical provenance scripts (provenance_code/image/sample*.py
and provenance_code/filters/sample5.py) and protocol/image_test/sample*.json immutable while
reproducing all 192 scheduled image records, all 81 attempted image prefixes and 12 replacements,
the 5 unknown-F census ranks (-1), and all 90 scheduled filter records across 9 strata
(51 main attempts, 4 replacements, 47 reads, plus 3 Bruce 1963 plates)."""
import os, json, hashlib, re
from hdap import load, rows, possible, Positions
import filters

KEY_IMG = lambda p: hashlib.sha256(('hdap image test ' + p).encode()).hexdigest()
KEY_FLT = lambda p: hashlib.sha256(('hdap filter test ' + p).encode()).hexdigest()

M_HISTORICAL = set(
    'D4650 D4661 D4672 D4700 D4711 D4713 D4716 D4727 D4750 D4762 D4785 D4800 D4810 '
    'D4821 D4835 D4877 D4956 D4962 D4969 D4976 D4983 D5009 D5019 D5023 D5030 D5035 '
    'D5057 D5113 D5128 D5140'.split()
)
DEV_IMG = {'G1155', 'D4882', 'B8904b', 'D4057', 'G724', 'D4794', 'B7359a'}
DOUBT_IMG = {'G965', 'G1214'}
# Exact b2-era historical S-stratum eligibility delta: D381, D382, G1382, G1386 entered single_slips
# as shown only after the initial sample.json draw (displacing unused reserves at rank >= 12,
# well past the last used S plate at rank 7).
HISTORICAL_S_POST_DRAW_ADDITIONS = {'D381', 'D382', 'G1382', 'G1386'}


def _read_json(path):
    with open(path, encoding='utf8') as fh:
        return json.load(fh)

DEV_FLT = set('A571 A301 A651 A412 A50 A417 A110 A72 E6877 E6885 H64'.split())
PAN = {'IIIaF', '098-04', 'Kodak IIIaF', 'Kodak 098-04', '103aF', 'Kodak 103aF', 'Kodak IIaF'}
BLUE = {'IIIaJ', 'IIaO', '103aO', 'Kodak IIIaJ', 'Kodak IIaO', 'Kodak 103aO', 'Kodak 103a-O', 'Kodak IIaJ'}
GREEN = {'IIaD', '103aD', 'Kodak IIaD'}


def replay_image_draws(root):
    """Reproduce all 192 scheduled image records (sample.json 127 + sample2.json 33 = sample_all.json 160,
    plus sample4.json 32), verify exact SHA-256 order, census ranks, and all 81 attempted rows/12 replacements."""
    data = os.path.join(root, 'data')
    outs = os.path.join(root, 'outputs')
    proto = os.path.join(root, 'protocol', 'image_test')

    P_list, _ = load(data)
    P_by_file = {x['file']: x for x in P_list}
    C = rows(os.path.join(outs, 'corrections.csv'))
    Sl = {x['file']: x for x in rows(os.path.join(outs, 'single_slips.csv'))}
    Ck = {x['file']: x['result'] for x in rows(os.path.join(outs, 'checked_plates.csv'))}
    S_pos = Positions(os.path.join(data, 'published_positions.txt'))

    s1 = _read_json(os.path.join(proto, 'sample.json'))
    s2 = _read_json(os.path.join(proto, 'sample2.json'))
    sa = _read_json(os.path.join(proto, 'sample_all.json'))
    s4 = _read_json(os.path.join(proto, 'sample4.json'))
    res = rows(os.path.join(data, 'image_test', 'results.csv'))

    errors = []
    if len(s1) + len(s2) != len(sa) or len(sa) != 160 or len(s4) != 32:
        errors.append(f'scheduled counts mismatch: s1={len(s1)} s2={len(s2)} sa={len(sa)} s4={len(s4)}')
    if {(x['group'], x['plate'], x['rank']) for x in s1 + s2} != {(x['group'], x['plate'], x['rank']) for x in sa}:
        errors.append('sample_all.json does not equal sample.json union sample2.json')

    # Reconstruct sample.json (8 strata, 127 records)
    bad = {x['file'] for x in C} | set(Sl) | {x['file'] for x in P_list if x['plate'] in M_HISTORICAL}
    clean = lambda x: x['file'] not in Sl and x['plate'] not in M_HISTORICAL
    E_list = [P_by_file[x['file']] for x in C if x['group'] == 'E']
    N_list = [P_by_file[x['file']] for x in C if x['group'] == 'N']
    ok_ctl = lambda x: x['file'] not in bad and possible(x, x['rec'])

    strata_1 = {
        'N': ([x for x in N_list if clean(x)], 8),
        'E Walz': ([x for x in E_list if x['tel'] == 'D' and clean(x)], 8),
        'M': ([x for x in P_list if x['plate'] in M_HISTORICAL and x['plate'] != 'D5128'], 8),
        'E Bruce': ([x for x in E_list if x['tel'] == 'B' and clean(x)], 4),
        'S': (
            [
                P_by_file[f]
                for f, x in Sl.items()
                if x['status'] == 'shown'
                and not x['group_fault_in_addition']
                and x['plate'] not in M_HISTORICAL
                and x['plate'] not in DOUBT_IMG
                and x['plate'] not in HISTORICAL_S_POST_DRAW_ADDITIONS
                and x['change_days']
                and 1 <= abs(float(x['change_days'])) <= 400
            ],
            8,
        ),
        'control Wolf': ([x for x in P_list if x['tel'] == 'G' and 1892 <= x['s'].year <= 1896 and ok_ctl(x)], 4),
        'control Walz': ([x for x in P_list if x['tel'] == 'D' and 1925 <= x['s'].year <= 1942 and ok_ctl(x)], 4),
        'control Bruce': ([x for x in P_list if x['tel'] == 'B' and 1948 <= x['s'].year <= 1963 and ok_ctl(x)], 3),
    }
    for gname, (pool, want) in strata_1.items():
        L = sorted(
            [x for x in pool if x['ra'] is not None and x['exp'] and x['exp'] >= 1200 and x['plate'] not in DEV_IMG],
            key=lambda x: KEY_IMG(x['plate']),
        )[:want + 10]
        got = [x for x in s1 if x['group'] == gname]
        if [x['plate'] for x in L] != [x['plate'] for x in got]:
            errors.append(f'sample.json stratum {gname} plate order mismatch')
        if [x['rank'] for x in got] != list(range(len(got))) or any(x['wanted'] != want for x in got):
            errors.append(f'sample.json stratum {gname} rank/wanted mismatch')

    # Reconstruct sample2.json (3 strata, 33 records, including 5 census unknown-F with rank -1)
    ok2 = lambda r: P_by_file[r['file']]['ra'] is not None and float(r['logged_exposure_s'] or 0) >= 1200 and r['plate'][0] in 'BDG'
    strata_2 = {
        'F time not known': ([r for r in C if r['status'] == 'clock of another plate, right time not known' and r['plate'][0] == 'B' and ok2(r)], 99),
        'F': ([r for r in C if r['group'] == 'F' and r['status'] == 'shown' and r['corrected_middle_mjd'] and ok2(r)], 6),
        'C': ([r for r in C if r['group'] == 'C' and r['status'] == 'shown' and ok2(r)], 6),
    }
    for gname, (pool, want) in strata_2.items():
        L = sorted(pool, key=lambda r: KEY_IMG(r['plate']))
        w = min(want, len(L))
        L = L[:w + 8]
        got = [x for x in s2 if x['group'] == gname]
        if [r['plate'] for r in L] != [x['plate'] for x in got]:
            errors.append(f'sample2.json stratum {gname} plate order mismatch')
        want_ranks = [-1] * len(got) if w == len(L) else list(range(len(got)))
        if [x['rank'] for x in got] != want_ranks or any(x['wanted'] != w for x in got):
            errors.append(f'sample2.json stratum {gname} rank/wanted mismatch')

    # Reconstruct sample4.json (3 strata, 32 records)
    old_sa = {x['plate'] for x in sa}
    def good4(x):
        return (
            x['tel'] in 'BDG'
            and x['ra'] is not None
            and (x['exp'] or 0) >= 1200
            and Ck[x['file']] == 'time agrees with published positions'
            and x['plate'] not in old_sa
            and len({S_pos.line[i][:12] for i in S_pos.near(x, x['rec']) if re.match(r'\d{5}', S_pos.line[i])}) >= 2
        )
    for tel, gname, want, y0, y1 in (
        ('B', 'control Bruce, asteroids measured', 3, 1920, 1965),
        ('G', 'control Wolf, asteroids measured', 3, 1891, 1902),
        ('D', 'control Walz, asteroids measured', 2, 1920, 1942),
    ):
        L = sorted(
            {x['plate']: x for x in P_list if x['tel'] == tel and y0 <= x['s'].year <= y1 and good4(x)}.values(),
            key=lambda x: KEY_IMG(x['plate']),
        )[:want + 8]
        got = [x for x in s4 if x['group'] == gname]
        if [x['plate'] for x in L] != [x['plate'] for x in got]:
            errors.append(f'sample4.json stratum {gname} plate order mismatch')
        if [x['rank'] for x in got] != list(range(len(got))) or any(x['wanted'] != want for x in got):
            errors.append(f'sample4.json stratum {gname} rank/wanted mismatch')

    # Verify EVERY attempted prefix and replacement chain in results.csv (81 rows -> 12 replaced -> 69 solved)
    sched = sa + s4
    sched_by_group = {}
    sched_by_plate = {}
    for x in sched:
        sched_by_group.setdefault(x['group'], []).append(x)
        sched_by_plate[x['plate']] = x
    if len(res) != 81:
        errors.append(f'results.csv row count {len(res)} != 81')
    for g, L in sched_by_group.items():
        att = [r for r in res if r['group'] == g]
        want = L[0]['wanted']
        n_rep = sum(bool(r['replaced_because']) for r in att)
        n_ok = sum(not r['replaced_because'] for r in att)
        if g == 'F time not known':
            if {r['plate'] for r in att} != {x['plate'] for x in L}:
                errors.append(f'results.csv census mismatch for {g}')
        else:
            if n_ok != want:
                errors.append(f'results.csv solved count for {g}: {n_ok} != {want}')
            prefix = [x['plate'] for x in L[:len(att)]]
            got_p = [r['plate'] for r in sorted(att, key=lambda r: int(r['rank']))]
            if got_p != prefix:
                errors.append(f'results.csv attempted prefix mismatch for {g}: {got_p} != {prefix}')
        for r in att:
            sx = sched_by_plate.get(r['plate'])
            if not sx or sx['group'] != r['group'] or int(r['rank']) != sx['rank'] or r['file'] != sx['file']:
                errors.append(f"results.csv row {r['plate']} metadata mismatch against schedule")
            if abs(float(r['exposure_s']) - float(sx['exposure_s'])) > 1e-6:
                errors.append(f"results.csv row {r['plate']} exposure mismatch against schedule")
            if abs(float(r['recorded_middle_mjd']) - float(sx['recorded_middle_mjd'])) > 1e-6:
                errors.append(f"results.csv row {r['plate']} recorded_middle_mjd mismatch")
            if abs(float(r['corrected_middle_mjd']) - float(sx['corrected_middle_mjd'])) > 1e-6:
                errors.append(f"results.csv row {r['plate']} corrected_middle_mjd mismatch")
    return errors, dict(scheduled_image_records=len(sched), attempted=len(res), replaced=sum(bool(r['replaced_because']) for r in res), solved=sum(not r['replaced_because'] for r in res))


def replay_filter_draws(root):
    """Reproduce all 90 scheduled filter records across all 9 strata in sample5.json,
    plus all 51 main attempts (4 replacements, 47 reads) and 3 Bruce 1963 plates."""
    data = os.path.join(root, 'data')
    proto = os.path.join(root, 'protocol', 'image_test')
    P_list, _ = load(data)
    Y_flt = filters.entries(P_list, data)
    s5 = _read_json(os.path.join(proto, 'sample5.json'))
    T = rows(os.path.join(data, 'filters', 'test.csv'))

    errors = []
    X5 = []
    for y in Y_flt:
        n = y['plate']
        if n in DEV_FLT or y['ra'] is None or not y['archive_filter'].strip() or 'prism' in y['cat']['remark']:
            continue
        fl = y['cat']['filter'].replace(' ', '')
        em = y['emulsion']
        s = ',' in y['observers'] and y['archive_filter'].strip() != y['cat']['filter']
        kind = (
            'red' if fl[:2] == 'RG'
            else 'ultraviolet' if fl[:3] == 'UG1' and em in BLUE
            else 'yellow, green emulsion' if fl in ('GG495', 'OG530', 'OG550') and em in GREEN
            else 'blue' if fl == 'GG385' and em in BLUE
            else 'none, panchromatic' if fl == 'no' and em in PAN
            else 'none, blue emulsion' if fl == 'no' and em in BLUE
            else ''
        )
        if kind:
            X5.append((n, y['file'], s, kind))

    W5 = {
        ('red', True): (16, 'R'),
        ('ultraviolet', True): (9, 'U'),
        ('yellow, green emulsion', True): (5, 'V'),
        ('blue', True): (5, 'B'),
        ('red', False): (5, 'R'),
        ('ultraviolet', False): (3, 'U'),
        ('yellow, green emulsion', False): (2, 'V'),
        ('none, panchromatic', False): (5, 'V'),
        ('none, blue emulsion', False): (3, 'B'),
    }
    sched_by_g = {}
    for (k, s), (want, bnd) in W5.items():
        gname = ('shifted, ' if s else 'control, ') + k
        L = sorted([x for x in X5 if x[3] == k and x[2] == s], key=lambda x: KEY_FLT(x[0]))
        w = min(want, len(L))
        L = L[:w + 6]
        got = [x for x in s5 if x['group'] == gname]
        sched_by_g[gname] = got
        if [x[0] for x in L] != [x['plate'] for x in got]:
            errors.append(f'sample5.json stratum {gname} plate order mismatch')
        if [x['rank'] for x in got] != list(range(len(got))) or any(x['wanted'] != w or x['predicted_band'] != bnd for x in got):
            errors.append(f'sample5.json stratum {gname} rank/wanted/band mismatch')

    # Verify attempted prefixes in test.csv (51 main + 3 Bruce 1963 = 54 rows)
    main_T = [r for r in T if r['group'] in sched_by_g]
    bruce_T = [r for r in T if r['group'] == 'Bruce plates of 15 October 1963']
    if len(main_T) != 51 or len(bruce_T) != 3 or len(T) != 54:
        errors.append(f'filters/test.csv split mismatch: main={len(main_T)} bruce={len(bruce_T)} total={len(T)}')
    if [r['plate'] for r in bruce_T] != ['B9527b', 'B9528a', 'B9530a']:
        errors.append('filters/test.csv Bruce 1963 plate list mismatch')
    for g, L in sched_by_g.items():
        att = [r for r in main_T if r['group'] == g]
        want = L[0]['wanted']
        n_ok = sum(not r['replaced'] for r in att)
        if n_ok != want:
            errors.append(f'filters/test.csv read count for {g}: {n_ok} != {want}')
        prefix = [x['plate'] for x in L[:len(att)]]
        got_p = [r['plate'] for r in sorted(att, key=lambda r: int(r['rank']))]
        if got_p != prefix:
            errors.append(f'filters/test.csv attempted prefix mismatch for {g}: {got_p} != {prefix}')
    return errors, dict(scheduled_filter_records=len(s5), main_attempted=len(main_T), replaced=sum(bool(r['replaced']) for r in main_T), main_read=sum(not r['replaced'] for r in main_T), bruce_1963=len(bruce_T))
