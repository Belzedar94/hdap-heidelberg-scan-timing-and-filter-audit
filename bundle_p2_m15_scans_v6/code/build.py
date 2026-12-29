"""Builds every table in outputs/ from data/, including the unified per-plate index
outputs/plate_index.csv. usage: build.py DATA_FOLDER OUTPUT_FOLDER"""
import sys, os, json, csv, calendar, collections, bisect
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hdap import *

C = collections.Counter
ECLIPSE = 'D2050'
WRONG_CENTRE = {'G722': 'M44'}
FIELD = {'D': 2.1, 'G': 7.3}


def write(path, head, body):
    with open(path, 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(body)


def objects(S, q):
    return sorted({n[:5] if re.match(r'\d{5}|[A-Za-z]\d{4}', n) else n for n in (name(S.line[i]) for i in q)})


def add(x, y=0, m=0):
    s = x['cs']
    Y, M = s.year + y, s.month + m
    if not 1 <= M <= 12 or s.day > calendar.monthrange(Y, M)[1]:
        return None
    return (datetime(Y, M, s.day) - datetime(s.year, s.month, s.day)).days


def shifts(x):
    c = {k: f'{k:+d} d' for k in range(-45, 46) if k}
    for m in range(-11, 12):
        c.update({add(x, 0, m): f'{m:+d} month'} if m and add(x, 0, m) is not None else {})
    for y in [y for y in range(-12, 13) if y] + [100, -100]:
        c.update({add(x, y): f'{y:+d} y'} if add(x, y) is not None else {})
    return c


def apart(x, y):
    return None if x['ra'] is None or y['ra'] is None else math.hypot(((x['ra'] - y['ra'] + 180) % 360 - 180) * math.cos(math.radians(x['de'])), x['de'] - y['de'])


class Series:
    """plates of one telescope in the order of their numbers. Plates without a known time are left out as neighbours"""
    def __init__(s, P):
        s.by = collections.defaultdict(list)
        for x in P:
            s.by[x['tel']].append(x)
        for L in s.by.values():
            L.sort(key=lambda x: (number(x['plate']), x['plate'], x['file']))
            for i, x in enumerate(L):
                x['i'] = i

    def beside(s, x, w=8, skip=()):
        L = s.by[x['tel']]
        n = number(x['plate'])
        a, b = [], []
        for y in reversed(L[:x['i']]):
            if len(a) == w:
                break
            if number(y['plate']) < n and y['file'] not in skip and y['cor'] is not None:
                a.append(y)
        for y in L[x['i'] + 1:]:
            if len(b) == w:
                break
            if number(y['plate']) > n and y['file'] not in skip and y['cor'] is not None:
                b.append(y)
        return a, b

    def joined(s, x):
        """Nearest plate of the same field (< 1.5 deg, distinct serial within 3 numbers and 6 rows)
        using EXACT integer seconds: strictly -36 < gap_s < 1200 (excludes exact 1200 s boundary
        such as G667/G668). Deterministic tie rule: smallest gap_s, then lowest numeric plate ID,
        then lexicographical plate ID (resolves G2582 -> G2581 at 330 s and G2584 -> G2583 at 270 s)."""
        L = s.by[x['tel']]
        out = []
        for y in L[max(0, x['i'] - 6):x['i'] + 7]:
            d = number(y['plate']) - number(x['plate'])
            r = apart(x, y)
            if y['cs'] and x['cs'] and d and abs(d) <= 3 and r is not None and r < 1.5:
                gap_s = int(round(((x['cs'] - y['ce']) if d < 0 else (y['cs'] - x['ce'])).total_seconds()))
                if -36 < gap_s < 1200:
                    out.append((gap_s, number(y['plate']), y['plate']))
        if not out:
            return None
        out.sort()
        return (out[0][2], out[0][0] / 60.0)

    def wrong(s, x, m, skip=()):
        a, b = s.beside(x, 8, skip)
        return sum(y['cor'] > m + .02 for y in a) + sum(y['cor'] < m - .02 for y in b)


def twins(ser):
    first = {}
    for tel in 'BG':
        N = collections.defaultdict(list)
        for x in ser.by[tel]:
            N[number(x['plate'])].append(x)
        for n in N:
            for x in N[n]:
                for y in N.get(n + 1, []):
                    d = abs(tod(x['s']) - tod(y['s']))
                    d = min(d, 86400 - d)
                    if d <= 20 and x['exp'] == y['exp'] and (apart(x, y) or 0) < 3 and (tel == 'G' or x['plate'][-1] + y['plate'][-1] == 'ab') and not x['donor'] and not y['donor']:
                        first.setdefault(x['file'], y)
                        first.setdefault(y['file'], x)
    return {f: y for f, y in first.items() if first[y['file']]['file'] == f}


SHIFT_H = (3, 5, 7, 17, 19, 21)
NULL = (-35, -25, -15, 15, 25, 35)


def count(c, x, S, parts):
    cor5 = S.near(x, x['cor'], 5, 4, parts)
    cor6h = S.near(x, x['cor'], 360, 4, parts)
    rec5 = S.near(x, x['rec'], 5, 4, parts)
    n = len(cor5)
    c['plates'] += 1
    c['plates_with_a_match'] += n > 0
    c['times_within_6_h'] += len(cor6h)
    c['within_5_min_of_the_corrected_middle'] += n
    c['within_5_min_of_the_recorded_middle'] += len(rec5)
    c['_lines_cor5'].update(S.line[i] for i in cor5)
    c['_lines_cor6h'].update(S.line[i] for i in cor6h)
    c['_lines_rec5'].update(S.line[i] for i in rec5)
    for h in SHIFT_H:
        for z in (-1, 1):
            sh = S.near(x, x['cor'] + z * h / 24, 5, 4, parts)
            c['within_5_min_at_shifts_h'][f'{z * h:+d}'] += len(sh)
            c['_lines_shifts'].update(S.line[i] for i in sh)


def control(x):
    y = x['s'].year
    if x['group'] or 'slip' in x:
        return ''
    if x['tel'] == 'G' and x['cat'] and x['days'] == 0 and (signed(x['cat']['ut_mean']) or 0) >= 86400 and 0 <= (signed(x['cat']['start']) or 0) < 43200 and y <= 1902:
        return 'control Wolf, begun after midnight, same date in the catalogue'
    return 'control Bruce 1920 to 1965' if x['tel'] == 'B' and 1920 <= y <= 1965 else 'control Walz 1920 to 1942' if x['tel'] == 'D' and 1920 <= y <= 1942 else 'control Wolf 1891 to 1895' if x['tel'] == 'G' and 1891 <= y <= 1895 else ''


def census(P, S, parts):
    R = {}
    for x in P:
        if x['tel'] not in 'BDG' or x['ra'] is None or x['cor'] is None:
            continue
        g = x['group'] if x['group'] in GROUPS else control(x)
        if not g:
            continue
        for g in ([g, 'E Bruce, reported before by D. Hill' if x['tel'] == 'B' else 'E other telescopes'] if g == 'E' else [g]):
            count(R.setdefault(g, dict(plates=0, plates_with_a_match=0, times_within_6_h=0, within_5_min_of_the_corrected_middle=0, within_5_min_of_the_recorded_middle=0, within_5_min_at_shifts_h={f'{z * h:+d}': 0 for h in SHIFT_H for z in (-1, 1)}, _lines_cor5=set(), _lines_cor6h=set(), _lines_rec5=set(), _lines_shifts=set())), x, S, parts)
    out = {}
    for k, v in sorted(R.items()):
        v2 = {a: b for a, b in v.items() if not a.startswith('_')}
        v2['distinct_mpc_lines_within_5_min'] = len(v['_lines_cor5'])
        v2['distinct_mpc_lines_within_6_h'] = len(v['_lines_cor6h'])
        v2['distinct_mpc_lines_recorded'] = len(v['_lines_rec5'])
        v2['distinct_mpc_lines_at_shifts'] = len(v['_lines_shifts'])
        out[k] = v2
    return out


def pick(hits, ser, byf, twin_no):
    skip = {f for f, h in hits.items() if max(h)[0] > 1} | set(twin_no)
    out = {}
    for f, h in hits.items():
        x = byf[f]
        n, q, _, k, t, idx = max(h, key=lambda a: a[:4])
        a, b = ser.wrong(x, x['cor'], skip), ser.wrong(x, x['cor'] + k, skip)
        out[f] = ((n > 1 and b <= a) or b < a, n, q, k, t, idx, a, b)
    return out, skip


def slips(P, S, ser, tw, comets):
    Q = [x for x in P if x['tel'] in 'BDG' and x['cor'] is not None]
    own = {}
    expl = set()
    byf = {x['file']: x for x in Q}
    for x in Q:
        own[x['file']] = q = S.near(x, x['cor'])
        expl.update(q)
    free = np.array([i for i in range(len(S.t)) if i not in expl], int)
    ft, fr, fd = S.t[free], S.ra[free], S.de[free]
    fc = np.cos(np.radians(fd))
    off = np.array((0,) + NULL)
    H = {o: {} for o in off.tolist()}
    for x in Q:
        if own[x['file']] or x['ra'] is None:
            continue
        m = np.flatnonzero((np.abs(fd - x['de']) < 3) & (np.abs((fr - x['ra'] + 180) % 360 - 180) * fc < 3))
        if not len(m):
            continue
        text = shifts(x)
        ks = np.array(list(text))
        gap = np.abs((ft[m] - x['cor'])[:, None, None] - ks[None, :, None] - off[None, None, :] / 1440) * 1440 < .75
        for a, b in sorted({(int(a), int(b)) for _, a, b in np.argwhere(gap)}):
            k, q = int(ks[a]), [int(z) for z in free[m[gap[:, a, b]]]]
            H[int(off[b])].setdefault(x['file'], []).append((len(objects(S, q)), len(q), -abs(k), k, text[k], q))
    twin_no = {}
    for x in Q:
        y = tw.get(x['file'])
        if y is not None and abs((x['cs'] - y['cs']).total_seconds()) > 20:
            twin_no[x['file']] = round((y['cs'] - x['cs']).total_seconds() / DAY)
    found, skip = pick(H[0], ser, byf, twin_no)
    moved = {o: pick(H[o], ser, byf, twin_no)[0] for o in NULL}
    for x in Q:
        f = x['file']
        ask = {}
        W = lambda k: (ser.wrong(x, x['cor'], skip), ser.wrong(x, x['cor'] + k, skip))
        hit = found.get(f)
        if hit and hit[0]:
            ask['published positions'] = hit[3]
        dd = x['days']
        k = x['cat']
        if k and dd and x['group'] in ('', 'N') and '-' not in k['start'] and not (x['group'] == 'N' and dd == 1) and not (x['two'] and abs(dd) < 20):
            ask['last catalogue'] = dd
        if f in twin_no and not own[f]:
            y = tw[f]
            d = twin_no[f]
            a, b = W(d)
            u, v = ser.wrong(y, y['cor'], skip), ser.wrong(y, y['cor'] - d, skip)
            if own[y['file']]:
                ask['twin plate with published positions'] = d
            elif b < a and u <= v and apart(x, y) is not None:
                ask['twin plate'] = d
        if ask and not own[f]:
            top = next(n for n in ('published positions', 'twin plate with published positions', 'last catalogue', 'twin plate') if n in ask)
            d = ask[top]
            a, b = W(d)
            ev = [n for n, v in ask.items() if v == d]
            no = [n for n, v in ask.items() if v != d]
            early = [c for c in comets if c['name_on_the_plate'] == x['object'] and iso(x['cs']) < c['not_before']]
            ev += ['plate order'] * (b < a) + ['impossible as recorded'] * (not possible(x, x['cor']) and possible(x, x['cor'] + d)) + ['comet not yet discovered'] * bool(early) + ['telescope not yet built'] * (x['tel'] == 'D' and x['s'].year < 1906)
            strong = any('published positions' in e for e in ev)
            st = 'open' if no else 'shown' if strong or len(ev) > 1 else 'likely'
            x['slip'] = dict(days=d, text=shifts(x).get(d, f'{d:+d} d'), status=st, by=', '.join(ev) + (', against it: ' + ', '.join(no) if no else ''), objects=hit[1] if hit and hit[3] == d else 0, positions=hit[2] if hit and hit[3] == d else 0, order=(a, b), lines=hit[5] if hit and hit[3] == d else [])
        elif own[f] and k and dd and x['group'] == '' and '-' not in k['start'] and not x['two']:
            x['against'] = 1
    for tel in 'BDG':
        order_slips([x for x in ser.by[tel] if x['cor'] is not None], ser, own, twin_no, skip, comets)
    return own, found, moved, skip, twin_no


def night(x):
    z = x.get('slip', {})
    return math.floor(x['cor'] + (z['days'] if z.get('status') == 'shown' else 0) - .5)


def order_slips(L, ser, own, twin_no, skip, comets):
    N = [night(x) for x in L]
    best, idx, prev = [], [], [-1] * len(L)
    for i, v in enumerate(N):
        j = bisect.bisect_right(best, v)
        best[j:j + 1] = [v]
        idx[j:j + 1] = [i]
        prev[i] = idx[j - 1] if j else -1
    k, S = idx[-1], []
    while k != -1:
        S.append(k)
        k = prev[k]
    S.reverse()
    inside = set(S)
    for i, x in enumerate(L):
        if i in inside or 'slip' in x or own[x['file']] or x['file'] in twin_no:
            continue
        p = bisect.bisect_left(S, i)
        lo = N[S[p - 1]] if p else N[S[0]]
        hi = N[S[p]] if p < len(S) else N[S[-1]]
        off = max(lo - N[i], N[i] - hi)
        if off <= 20:
            x['off'] = off
            continue
        fit = {k: t for k, t in shifts(x).items() if t[-1] in 'yh' and lo - 3 <= N[i] + k <= hi + 3 and possible(x, x['cor'] + k)}
        sky = possible(x, x['cor'])
        early = any(c['name_on_the_plate'] == x['object'] and iso(x['cs']) < c['not_before'] for c in comets)
        a = ser.wrong(x, x['cor'], skip)
        if len(fit) == 1:
            k, t = next(iter(fit.items()))
            x['slip'] = dict(days=k, text=t, status='shown' if early or not sky else 'likely', by='plate order' + ', comet not yet discovered' * early + ', impossible as recorded' * (not sky), objects=0, positions=0, order=(a, ser.wrong(x, x['cor'] + k, skip)), lines=[])
        else:
            x['slip'] = dict(days=None, text='', status='open', by=f'plate order, out of place by {off} nights, {len(fit) or "no"} changes of month or year fit', objects=0, positions=0, order=(a, None), lines=[])


def night_order(P, ser, own, skip):
    T = C()
    L = []
    for x in P:
        if x['tel'] not in 'BDGCEF' or x['cor'] is None or x['cs'].hour >= 9 or x['group'] == 'N' or x['exp'] is None or abs((x['ce'] - x['cs']).total_seconds() - x['exp']) > 1800:
            continue
        a, b = ser.beside(x, 14, skip)
        a = [y for y in a if y['cs'].hour >= 16]
        b = [y for y in b if y['cs'].hour >= 16]
        if not a or not b:
            continue
        m = mjd(x['cs'])
        lo, hi = mjd(a[0]['cs']), mjd(b[0]['cs'])
        r, n = lo < m < hi, lo < m + 1 < hi
        v = 'next date only' if n and not r else 'recorded date only' if r and not n else 'both' if r else 'neither'
        w = 'group C, corrected' if x['group'] == 'C' else 'Calar Alto, no published positions' if x['tel'] in 'CEF' else 'published positions at the date used' if own.get(x['file']) else 'next date shown' if x.get('slip', {}).get('days') == 1 and x['slip']['status'] == 'shown' else 'no published position'
        T[w, v] += 1
        if v == 'next date only' and 'no published position' in w and 'slip' not in x and not x['group']:
            L.append(x)
    return T, L


UNKNOWN = 'clock of another plate, right time not known'


def judge(x, m, ser, skip):
    """Status and grounds of a plate with a shared fault.
    For group N, duration is invariant under +12 h so the 103 rows without own MPC
    positions are explicitly classed as 'shown, run-level support' rather than claiming
    exposure-duration discrimination, with any per-row discriminating signs (strict
    integer-second same-field join or r9476 next-day advance) marked explicitly."""
    g, k = x['group'], x['cat'] or {}
    own = ['own published positions'] if m else []
    fit = x['gap'] is not None and abs(x['gap']) * 60 <= 61
    multi = 'multiple exposure' in k.get('remark', '') and (x['gap'] or 0) > 0
    if g == 'E':
        ev = own + (['corrected interval equals the logged exposure'] if fit else [])
    elif g == 'M':
        j = ser.joined(x)
        ev = own + (['joins plate ' + j[0] + ' of the same field'] if j else [])
    elif g == 'N':
        if own:
            return ('shown, exposures of several nights' if x['two'] else 'shown'), '; '.join(own)
        if x['plate'] not in WRONG_CENTRE and (fit or multi):
            j = ser.joined(x)
            ev_n = ['run-level +12 h convention (G498-G746)']
            if j:
                ev_n.append(f'joins plate {j[0]} of the same field ({round(j[1] * 60)} s)')
            if x['days'] == 1:
                ev_n.append('r9476 date advances to next day')
            if not j and x['days'] != 1:
                ev_n.append('no plate-specific timing discriminator (duration invariant under +12 h)')
            if multi:
                ev_n.append('catalogue notes multiple exposures')
            return ('shown, exposures of several nights' if x['two'] else 'shown, run-level support'), '; '.join(ev_n)
        return 'likely', ('Sun/target cut only; archive centre conflicts with named object M44' if x['plate'] in WRONG_CENTRE else 'run-level +12 h convention (G498-G746); exposure gap exceeds 61 s')
    elif g == 'C':
        a, b = ser.wrong(x, x['rec'], skip), ser.wrong(x, x['cor'], skip)
        ev = own + (['last catalogue and plate order'] if b < a else [])
    else:
        d = x['donor']
        ev = own + ([] if d['date'] == x['start'][:10] and x['tel'] == 'G' else [f"clock of {d['plate']}"])
        return (UNKNOWN if x['cor'] is None and not x['two'] else 'shown, exposures of several nights, see the last catalogue' if x['two'] else 'shown') if ev else 'likely', '; '.join(ev) or f"clock of {d['plate']} of the same night"
    return ('shown, exposures of several nights' if x['two'] else 'shown') if ev else 'likely', '; '.join(ev) or {'E': 'corrected interval fits the logged exposure within 30 min only', 'M': 'rule of the group only', 'N': 'Sun and target only', 'C': 'last catalogue only'}[g]


def donor_controls(P):
    K = P[0]['rows']
    by = {}
    for x in P:
        by.setdefault(x['plate'], x)
    f = lambda *a: sorted(x['plate'] for x in P if (donor(x, K, by, *a) or {}).get('rows'))
    return {'1 to 12 above': len(f()), '1 to 12 below': f(1, 12, 1), '13 to 24 above': f(13, 24, -1), '13 to 24 below': f(13, 24, 1), '25 to 36 above': f(25, 36, -1), '25 to 36 below': f(25, 36, 1), '101 to 112 above': f(101, 112, -1), '101 to 112 below': f(101, 112, 1)}


def close(x, k):
    v = interval(k) if k else None
    return bool(v and x['cs']) and max(abs((a - b).total_seconds()) for a, b in zip(v, (x['cs'], x['ce']))) <= 61


def states(x, k):
    if not k:
        return False
    if x['cs'] is None:
        return x['two'] and k is x['cat']
    a, b = signed(k['start']), signed(k['end'])
    return (a is not None and b is not None and b >= a and close(x, k)) or bool(k['jd_mean']) and abs(float(k['jd_mean']) - 2400000.5 - x['cor']) * DAY <= 61


def already(x, a, b):
    if a is None:
        return ''
    y = dict(x, cs=a, ce=b, cor=(mjd(a) + mjd(b)) / 2)
    return 'r9476' if states(y, x['cat']) else 'r9489' if states(y, x['cat2']) else ''


def open_points(x, named):
    out = []
    k, k2 = x['cat'], x['cat2']
    if x['group'] in 'EMN' and k and clock(k) and apart_s(clock(k), x['clock']) > 61:
        out.append(f"last catalogue has the clock {k['start']} to {k['end']}")
    if x['group'] in 'EMN' and k2 and k2['jd_mean'] and x['cor'] is not None and min(abs(float(k2['jd_mean']) - 2400000.5 - m) for m in (x['cor'], x['rec'])) * DAY > 61:
        out.append(f"revision 9489 has the clock {k2['start']} to {k2['end']}")
    if x['file'] in named and x['ra'] is not None:
        n, a, d = named[x['file']]
        r = 90 - altitude(a, d, 51544.5, (x['de'], (x['ra'] - sidereal(51544.5, 0)) % 360))
        if r > FIELD.get(x['tel'], 1.5):
            out.append(f'{n} lies {r:.0f} degrees from the listed centre')
    return '; '.join(out)


def main(data, out):
    os.makedirs(out, exist_ok=True)
    P, K = load(data)
    P[0]['rows'] = K
    S = Positions(os.path.join(data, 'published_positions.txt'))
    for x in P:
        if x['group'] == 'F' and len(S.near(x, x['rec'])) and not len(S.near(x, x['cor'])):
            x.update(group='', cs=x['s'], ce=x['e'], cor=x['rec'], donor=None, against=1)
    ser = Series(P)
    tw = twins(ser)
    with open(os.path.join(data, 'comets.json'), encoding='utf8') as f:
        comets = json.load(f)['comets']
    own, found, moved, skip, twin_no = slips(P, S, ser, tw, comets)
    T, late = night_order(P, ser, own, skip)
    for x in late:
        x['slip'] = dict(days=1, text='+1 d', status='likely', by='plate order, begun after midnight', objects=0, positions=0, order=(ser.wrong(x, x['cor'], skip), ser.wrong(x, x['cor'] + 1, skip)), lines=[])
    sunny = {x['file'] for x in P if sun_alt(x['rec'], SITE[x['tel']]) > -6}
    for x in P:
        if not x['group'] and 'slip' not in x and sun_alt(x['rec'], SITE[x['tel']]) > -6 and abs(x['span'] - (x['exp'] or 0)) < 1800 and possible(x, x['rec'] + .5):
            a, b = ser.beside(x, 1, sunny)
            q = (ser.wrong(x, x['cor'], skip), ser.wrong(x, x['cor'] + .5, skip))
            no = any(y['ce'] > x['cs'] + timedelta(hours=12) for y in a) or any(y['cs'] < x['ce'] + timedelta(hours=12) for y in b)
            m = x['plate'] == ECLIPSE
            c = close(dict(cs=x['cs'] + timedelta(hours=12), ce=x['ce'] + timedelta(hours=12)), x['cat'])
            x['slip'] = dict(days=.5, text='+12 h', status='shown' if m or c else 'open' if no else 'likely', by='impossible as recorded' + ', Moon in the shadow of the Earth' * m + ', last catalogue' * c + ', the next plate number objects' * no, objects=0, positions=0, order=q, lines=[])
        elif x['group'] in ('', 'E?') and 'slip' not in x and x['ci'] and not x['two'] and not x['days'] and 'against' not in x:
            c = x['ci']
            m = (mjd(c[0]) + mjd(c[1])) / 2
            d = m - x['rec']
            z = (c[1] - c[0]).total_seconds()
            if abs((d + .5) % 1 - .5) * 1440 > 5 and '-' not in x['cat']['start'] and abs(z - float(x['cat']['exposure_s'] or 0)) <= 1800:
                bad = x['span'] < 0
                x['slip'] = dict(days=d, text='other clock', status='shown' if bad else 'likely', by='last catalogue' + ', end before start as recorded' * bad, objects=0, positions=0, order=(ser.wrong(x, x['rec'], skip), ser.wrong(x, m, skip)), lines=[], interval=c)
    stars_p = os.path.join(data, 'image_test', 'years.csv')
    stars_set = {r['plate'] for r in rows(stars_p) if r['part'] != 'control' and r['year_found'] and star_rule(r) == (True, True)} if os.path.exists(stars_p) else set()
    for x in P:
        if 'slip' in x and x['plate'] in stars_set:
            x['slip']['by'] += ', star motions on the scan'
            x['slip']['status'] = 'shown'
    named = {y['file']: (y['object'], float(y['ra_deg']), float(y['dec_deg'])) for y in rows(os.path.join(data, 'named_objects.csv'))}
    for x in P:
        x['open'] = open_points(x, named) if x['group'] in GROUPS else ''
    tables(P, S, ser, tw, own, found, moved, skip, twin_no, T, late, out, data)


def _load_crosswalk(data):
    """Load receipts/prior_work_crosswalk.csv if present alongside data/."""
    cw_path = os.path.join(os.path.dirname(os.path.abspath(data)), 'receipts', 'prior_work_crosswalk.csv')
    by_plate = collections.defaultdict(list)
    if os.path.isfile(cw_path):
        for r in rows(cw_path):
            by_plate[r['plate']].append(r)
    return by_plate


def _build_plate_index(P, own, filt_rows, cw_by_plate, n_dict):
    """Build unified per-plate index (one row per unique plate ID = 19,591 rows).
    Composes sequential fixes ONCE (B7651b, D5128, G707, G709, G711, G722),
    preserves explicit nulls for multi-night/unknown/unsolved/open plates,
    carries all 12 O intersections, all 28 open-point flags, prior-work crosswalk,
    and dispositions for passed, unsolved, and excluded populations."""
    by_plate = collections.defaultdict(list)
    for x in P:
        by_plate[x['plate']].append(x)
    filt_by_plate = {r['plate']: r for r in filt_rows}
    med_nf = n_dict['median_and_68_and_95_per_cent_of_the_difference_min'].get('no fault', [0.0, 0.0, 0.0])

    head = [
        'plate', 'source_files', 'source_row_count', 'archive', 'archive_read_date', 'telescope',
        'population_disposition', 'in_579_flagged_union', 'in_459_time_union',
        'in_time_excl_run_level_only_N', 'in_time_excl_all_non_mpc_N',
        'in_companion_v11_338', 'net_new_beyond_v11_338',
        'time_fault_groups', 'filter_fault_group', 'time_status', 'final_interval_confidence', 'time_evidence',
        'raw_start_ut', 'raw_end_ut', 'raw_middle_mjd',
        'final_start_ut', 'final_end_ut', 'final_middle_mjd',
        'time_units', 'time_uncertainty_class', 'sequential_composition_audit',
        'raw_filter', 'final_filter', 'filter_status', 'filter_evidence',
        'open_points', 'prior_work_hill', 'prior_work_sharda', 'prior_work_gavo_svn',
        'prior_work_skydex_bloom',
    ]
    out_rows = []
    for plate in sorted(by_plate, key=lambda p: (p[0], number(p), p)):
        xs = by_plate[plate]
        # Primary representative row (if duplicated in lsw.plates, prefer faulty row first)
        x = next((q for q in xs if q['group'] in GROUPS or 'slip' in q), xs[0])
        src_files = '; '.join(q['file'] for q in xs)
        has_o = plate in filt_by_plate
        fr = filt_by_plate.get(plate)

        # Failed Sun/target screen with no simple solution (7 plates: B422a, B423b, B9092a, B9093b, D73, E167, G1833)
        is_unsolved_impossible = (
            not x['group']
            and 'slip' not in x
            and not any(own.get(q['file']) for q in xs)
            and any(not possible(q, q['rec']) and sun_alt(q['rec'], SITE[q['tel']]) > -6 for q in xs)
        )

        # Determine groups, composed status, and composed final timestamps (applied ONCE!)
        t_groups = []
        if x['group']:
            t_groups.append(x['group'])
        if 'slip' in x:
            t_groups.append('S')
        grp_str = '+'.join(t_groups)

        is_bruce_e = x['group'] == 'E' and x['tel'] == 'B'
        shared_shown = x['group'] in GROUPS and x['status'].startswith('shown')
        shared_likely = x['group'] in GROUPS and x['status'] == 'likely'
        slip_shown = 'slip' in x and x['slip']['status'] == 'shown'
        slip_likely = 'slip' in x and x['slip']['status'] == 'likely'
        in_459 = (shared_shown and not is_bruce_e) or slip_shown
        in_579 = in_459 or has_o
        is_n_run_only = (
            x['group'] == 'N'
            and x['status'] == 'shown, run-level support'
            and 'no plate-specific timing discriminator' in x['why']
            and not slip_shown
        )
        is_n_non_mpc = (
            x['group'] == 'N'
            and x['status'] == 'shown, run-level support'
            and not slip_shown
        )
        in_376 = in_459 and not is_n_run_only
        in_356 = in_459 and not is_n_non_mpc

        # Compose final start/end/middle ONCE!
        final_s = final_e = final_m = ''
        t_status = ''
        t_ev_parts = []
        audit_parts = []
        unc_class = ''
        effective_gap_min = None

        if x['group'] in GROUPS:
            t_status = x['status']
            t_ev_parts.append(f"{x['group']}: {x['why']}")
        elif x['group'] == 'E?':
            t_status = 'not_solved'
            t_ev_parts.append('E?: end before start with no exposure-matching simple fix')
        elif is_unsolved_impossible:
            t_status = 'impossible_time_not_solved'
            t_ev_parts.append('archived midpoint fails Sun/target screen; no simple shift solves it')

        if 'slip' in x:
            z = x['slip']
            t_ev_parts.append(f"S ({z['status']}, {z['text'] or 'open'}): {z['by']}")
            if x['group'] in GROUPS:
                if z['status'] == 'shown':
                    t_status = 'shown' if t_status != 'shown, exposures of several nights' else t_status
            else:
                t_status = z['status']

        # Compute composed final endpoints or explicit nulls
        if 'slip' in x and x['slip']['days'] is not None and x['cs'] is not None:
            z = x['slip']
            if 'interval' in z:
                fs_dt, fe_dt = z['interval']
                effective_gap_min = abs((fe_dt - fs_dt).total_seconds() - (x['exp'] or 0)) / 60.0 if x['exp'] is not None else 0.0
            else:
                fs_dt = x['cs'] + timedelta(days=z['days'])
                fe_dt = x['ce'] + timedelta(days=z['days'])
                effective_gap_min = abs(x['gap']) if x['gap'] is not None else 0.0
            final_s, final_e = iso(fs_dt), iso(fe_dt)
            final_m = f"{(mjd(fs_dt) + mjd(fe_dt)) / 2:.5f}"
            if x['group'] in GROUPS:
                audit_parts.append(
                    f"composed_once: raw {x['start']}..{x['end']} -> {x['group']} {iso(x['cs'])}..{iso(x['ce'])} -> S ({z['text']}) {final_s}..{final_e}"
                )
            elif x['group'] == 'E?':
                # Sole E? exception (G1276): independent shown r9476 substitution replaces rejected raw E? interval
                span_s = int(round((fe_dt - fs_dt).total_seconds()))
                exp_s = int(round(x['exp'] or 0))
                audit_parts.append(
                    f"E_unsolved_shown_S_substitution_exception: raw E? interval rejected; substituted r9476 interval {final_s}..{final_e} ({span_s}s vs {exp_s}s logged, diff {abs(span_s - exp_s)}s)"
                )
        elif x['group'] in GROUPS and x['cs'] is not None and not x['two']:
            final_s, final_e = iso(x['cs']), iso(x['ce'])
            final_m = f"{x['cor']:.5f}"
            effective_gap_min = abs(x['gap']) if x['gap'] is not None else 0.0
        elif x['group'] in GROUPS and x['cs'] is not None and x['two']:
            # Multi-night composite with first-exposure clock (group C multi-night: G1262, G1263)
            final_s, final_e = iso(x['cs']), iso(x['ce'])
            final_m = f"{x['cor']:.5f}"
            effective_gap_min = abs(x['gap']) if x['gap'] is not None else 0.0
            audit_parts.append('multi_night_composite: first-exposure interval only; see catalogue_remark')
        elif x['group'] == 'F' and x['two']:
            # Multi-night F: explicit null single midpoint
            audit_parts.append('multi_night_F_no_single_midpoint: explicit null endpoints; see catalogue_remark')
        elif x['group'] == 'F' and x['cor'] is None:
            audit_parts.append('copied_clock_right_time_unknown: explicit null endpoints; excluded from 459/579')
        elif x['group'] == 'E?':
            audit_parts.append('unsolved_end_before_start: explicit null endpoints')
        elif 'slip' in x and x['slip']['days'] is None:
            audit_parts.append('open_single_slip: explicit null endpoints')
        elif is_unsolved_impossible:
            audit_parts.append('unresolved_failed_sun_target_screen: explicit null endpoints; not counted as passed')

        if has_o and in_459:
            audit_parts.append('time_and_filter_intersection: independent timing and comma-shifted filter faults')
        if x['open']:
            audit_parts.append('open_point_flagged')

        # Final-interval confidence (strictly separate from detection of a defective field!)
        if not final_m:
            if is_unsolved_impossible:
                final_conf = 'unresolved_failed_screen'
            elif x['group'] == 'F' and x['two']:
                final_conf = 'null_multi_night_F'
            elif x['group'] == 'F':
                final_conf = 'null_copied_clock_unknown'
            elif x['group'] == 'E?' or ('slip' in x and x['slip']['days'] is None):
                final_conf = 'null_unsolved_or_open'
            elif any(own.get(q['file']) for q in xs):
                final_conf = 'archived_retained_mpc_verified'
            else:
                final_conf = 'archived_retained_no_fault_seen'
        else:
            if (shared_shown and slip_likely) or (shared_likely and slip_shown):
                # Mixed shown + likely composition (B8216b: shown E + likely S; G722: likely N + shown S + M44 conflict)
                final_conf = 'mixed_component_final_interval_likely_with_open_conflict' if x['open'] else 'mixed_component_final_interval_likely'
            elif t_status == 'likely':
                if x['two']:
                    # Likely multi-night first exposure (G701, G702): NEVER promote to shown*!
                    final_conf = 'likely_first_exposure_of_multinight_with_open_conflict' if x['open'] else 'likely_first_exposure_of_multinight'
                else:
                    final_conf = 'likely_only_with_open_conflict' if x['open'] else 'likely_only'
            elif x['two']:
                final_conf = 'shown_first_exposure_of_multinight_with_open_conflict' if x['open'] else 'shown_first_exposure_of_multinight'
            elif x['group'] == 'N' and x['status'] == 'shown, run-level support':
                if slip_shown:
                    final_conf = 'shown_run_level_N_plus_shown_S_with_open_conflict' if x['open'] else 'shown_run_level_N_plus_shown_S'
                else:
                    final_conf = 'shown_run_level_support_with_open_conflict' if x['open'] else 'shown_run_level_support'
            elif x['open']:
                final_conf = 'shown_plate_specific_with_open_conflict'
            else:
                final_conf = 'shown_plate_specific'

        # Uncertainty class (computed from final substituted interval on G1276, NOT rejected raw interval;
        # retains competing catalogue clock uncertainty on multi-night plates G701/G702!)
        if not final_m:
            if is_unsolved_impossible:
                unc_class = 'unresolved_failed_screen_no_midpoint'
            elif x['group'] == 'F' and x['two']:
                unc_class = 'multi_night_composite_no_single_midpoint'
            elif x['group'] == 'F':
                unc_class = 'clock_unknown_no_midpoint'
            elif x['group'] == 'E?' or ('slip' in x and x['slip']['days'] is None):
                unc_class = 'unsolved_or_open_no_midpoint'
            else:
                unc_class = ''
        else:
            gap_abs = effective_gap_min if effective_gap_min is not None else 0.0
            if x['two'] and x['open'] and 'clock' in x['open']:
                unc_class = f'multi_night_first_exposure_with_competing_catalogue_clock (baseline_68pct={med_nf[1]:.2f}m_95pct={med_nf[2]:.2f}m)'
            elif x['two']:
                unc_class = 'multi_night_composite_first_exposure_only'
            elif x['open'] and 'clock' in x['open']:
                unc_class = f'competing_catalogue_clock_open_point (baseline_68pct={med_nf[1]:.2f}m_95pct={med_nf[2]:.2f}m)'
            elif gap_abs > 1.02:
                unc_class = f'clock_plus_half_span_gap_{gap_abs / 2:.1f}min (baseline_68pct={med_nf[1]:.2f}m_95pct={med_nf[2]:.2f}m)'
            elif x['group'] == 'N' and x['status'] == 'shown, run-level support' and not slip_shown:
                unc_class = f'run_level_N_clock_scatter (baseline_68pct={med_nf[1]:.2f}m_95pct={med_nf[2]:.2f}m)'
            elif x['group'] == 'E?' and slip_shown:
                unc_class = f'substituted_r9476_clock_scatter_half_gap_{gap_abs / 2:.2f}min (baseline_68pct={med_nf[1]:.2f}m_95pct={med_nf[2]:.2f}m)'
            else:
                unc_class = f'clock_scatter (baseline_68pct={med_nf[1]:.2f}m_95pct={med_nf[2]:.2f}m)'

        # Crosswalk lookup
        cws = cw_by_plate.get(plate, [])
        pw_hill = '; '.join(f"{r['fault_scope']}:{r['prior_kind']}" for r in cws if 'Donal Hill' in r['source'])
        pw_sharda = '; '.join(f"{r['fault_scope']}:{r['prior_kind']}" for r in cws if 'Gautam Sharda' in r['source'])
        pw_gavo = '; '.join(f"{r['fault_scope']}:{r['prior_kind']}({r['source'].split('(')[-1].rstrip(')')})" for r in cws if 'GAVO SVN' in r['source'])
        pw_skydex = '; '.join(f"{r['prior_kind']}" for r in cws if 'SkyDex' in r['source'])
        in_v11 = any('companion_same_project_entry' in r['prior_kind'] for r in cws)
        net_new_v11 = in_579 and not in_v11

        # Population disposition (mutually exclusive across ALL 19,591 plates!)
        if in_459 and has_o:
            disp = 'flagged_time_and_filter'
        elif in_459:
            disp = 'flagged_time_only'
        elif has_o:
            disp = 'flagged_filter_only'
        elif is_bruce_e:
            disp = 'prior_bruce_E_Hill'
        elif x['group'] == 'F' and x['cor'] is None and not x['two']:
            disp = 'copied_clock_right_time_unknown'
        elif x['group'] == 'E?' or ('slip' in x and x['slip']['status'] == 'open'):
            disp = 'time_unsolved_or_open'
        elif is_unsolved_impossible:
            disp = 'unresolved_impossible_time'
        elif (x['group'] in GROUPS and x['status'] == 'likely') or ('slip' in x and x['slip']['status'] == 'likely'):
            disp = 'time_likely_only'
        elif any(own.get(q['file']) for q in xs):
            disp = 'passed_agrees_with_mpc'
        else:
            disp = 'passed_no_fault_seen'

        # Filter columns
        f_status = 'flagged_shifted_filter' if has_o else ''
        f_ev = ''
        if has_o:
            f_ev = f"comma_shift_rule({fr['archive_filter_is']}); extra_names={fr['extra_names']}"
            if fr['filter_name_in_the_header_field_COLOR'] == 'yes':
                f_ev += '; filter_in_COLOR_header'
            if fr['verdict_of_the_stars']:
                f_ev += f"; star_colour={fr['wavelength_from_the_stars_um']}um({fr['verdict_of_the_stars']})"

        out_rows.append([
            plate, src_files, len(xs), 'GAVO HDAP lsw.plates', '2026-12-28', TEL[x['tel']],
            disp, 'yes' if in_579 else 'no', 'yes' if in_459 else 'no',
            'yes' if in_376 else 'no', 'yes' if in_356 else 'no',
            'yes' if in_v11 else 'no', 'yes' if net_new_v11 else 'no',
            grp_str, 'O' if has_o else '', t_status, final_conf, ' | '.join(t_ev_parts),
            x['start'], x['end'], f"{x['rec']:.5f}",
            final_s, final_e, final_m,
            'ISO-8601 UTC / MJD', unc_class, '; '.join(audit_parts),
            fr['archive_filter'] if has_o else x['filter'],
            fr['corrected_filter'] if has_o else '',
            f_status, f_ev,
            x['open'], pw_hill, pw_sharda, pw_gavo, pw_skydex,
        ])
    return head, out_rows


def tables(P, S, ser, tw, own, found, moved, skip, twin_no, T, late, out, data):
    r1 = lambda v: '' if v is None else f'{v:.1f}'
    body, sl, pub, ck = [], [], [], []
    for x in P:
        k = x['cat'] or {}
        site = SITE[x['tel']]
        if x['group']:
            ok = x['group'] in GROUPS
            m = S.near(x, x['cor']) if ok and x['tel'] in 'BDG' else []
            q = S.near(x, x['rec']) if x['tel'] in 'BDG' else []
            pub += [(x, i, x['group'], x['cor']) for i in m]
            x['status'], why = judge(x, m, ser, skip) if ok else ('not solved', '')
            x['why'] = why
            h = x['head'] or {}
            g = ser.joined(x) if ok and x['cs'] else None
            d = x['donor'] or {}
            t = x['cor'] is not None and ok
            x['public'] = 'r9476' if ok and states(x, x['cat']) else 'r9489' if ok and states(x, x['cat2']) else ''
            body.append([x['plate'], TEL[x['tel']], x['group'] if ok else 'E, not solved', x['status'], why, x['start'], x['end'], f"{x['rec']:.5f}", iso(x['cs']) if t else '', iso(x['ce']) if t else '', f"{x['cor']:.5f}" if t else '', r1((x['cor'] - x['rec']) * 24) if t else '', x['exposure_s'], r1(x['gap']), r1(sun_alt(x['rec'], site)), r1(sun_alt(x['cor'], site)) if t else '', len(m), len(q), d.get('plate', ''), d.get('date', ''), 'D. Hill' if x['group'] == 'E' and x['tel'] == 'B' else '', x['public'], f"{x['slip']['text']}, {x['slip']['status']}" if 'slip' in x else '', x['open'], g[0] if g else '', r1(g[1]) if g else '', k.get('date', ''), k.get('start', ''), k.get('end', ''), k.get('ut_mean', ''), k.get('remark', ''), *(h.get(n, '') for n in ('date_obs', 'tm_start', 'tm_end')), x['object'], x['filter'], x['observer'], x['file']])
        else:
            x['why'] = ''
        if 'slip' in x:
            z = x['slip']
            n = z['days']
            f = lambda t: iso(t + timedelta(days=n)) if n is not None else ''
            iv = [iso(v) for v in z['interval']] if 'interval' in z else [f(x['cs']), f(x['ce'])]
            pub += [(x, i, 'S', x['cor'] + n) for i in z['lines'] if z['status'] == 'shown']
            z['public'] = already(x, *([None] * 2 if n is None else z['interval'] if 'interval' in z else (x['cs'] + timedelta(days=n), x['ce'] + timedelta(days=n))))
            sl.append([x['plate'], TEL[x['tel']], x['start'], *iv, z['text'], f'{n:.5g}' if n is not None else '', z['status'], z['by'], z['public'], z['objects'], z['positions'], z['order'][0], z['order'][1] if z['order'][1] is not None else '', tw[x['file']]['plate'] if x['file'] in tw else '', 'yes' if possible(x, x['cor']) else 'no', '' if n is None else 'yes' if possible(x, x['cor'] + n) else 'no', x['group'], 'yes' if x['two'] else 'no', k.get('date', ''), k.get('start', ''), k.get('end', ''), k.get('remark', ''), x['object'], x['filter'], x['observer'], x['file']])
        z = correction(x)
        if z:
            c = x['cor']
            near = [round((S.t[i] - c) * 1440, 2) for i in S.near(x, c)] if c is not None and x['tel'] in 'BDG' else []
            md = float(np.median(near)) if near else None
            inside = x['group'] == 'C'
            ck.append([x['plate'], x['start'], k['start'], z, x['group'], '' if md is None else f'{md + z / 60 * inside:.2f}', '' if md is None else f'{md - z / 60 * (not inside):.2f}', x['file']])

    write(f'{out}/corrections.csv', ['plate', 'telescope', 'group', 'status', 'grounds', 'recorded_start', 'recorded_end', 'recorded_middle_mjd', 'corrected_start', 'corrected_end', 'corrected_middle_mjd', 'middle_moves_by_h', 'logged_exposure_s', 'corrected_span_minus_exposure_min', 'sun_altitude_recorded_deg', 'sun_altitude_corrected_deg', 'published_positions_at_corrected_middle', 'published_positions_at_recorded_middle', 'clock_copied_from', 'date_of_that_plate', 'fault_reported_before_by', 'right_time_already_in_catalogue', 'single_slip_in_addition', 'open_points', 'neighbour_of_the_same_field', 'minutes_between_them', 'catalogue_date', 'catalogue_start', 'catalogue_end', 'catalogue_mean_ut', 'catalogue_remark', 'scan_header_date', 'scan_header_start', 'scan_header_end', 'object', 'filter', 'observer', 'file'], body)
    write(f'{out}/single_slips.csv', ['plate', 'telescope', 'recorded_start', 'corrected_start', 'corrected_end', 'change', 'change_days', 'status', 'evidence', 'right_time_already_in_catalogue', 'asteroids_at_corrected_middle', 'positions_at_corrected_middle', 'neighbours_out_of_order_recorded', 'neighbours_out_of_order_corrected', 'twin_plate', 'possible_as_recorded', 'possible_as_corrected', 'group_fault_in_addition', 'exposures_of_several_nights', 'catalogue_date', 'catalogue_start', 'catalogue_end', 'catalogue_remark', 'object', 'filter', 'observer', 'file'], sl)
    write(f'{out}/published_matches.csv', ['plate', 'fault', 'corrected_middle_mjd', 'published_mjd', 'difference_min', 'part', 'mpc_line'], [[x['plate'], g, f'{c:.5f}', f'{S.t[i]:.5f}', f'{(S.t[i] - c) * 1440:.2f}', S.part[i], S.line[i]] for x, i, g, c in pub])
    write(f'{out}/clock_corrections.csv', ['plate', 'recorded_start', 'catalogue_start', 'catalogue_minus_archive_s', 'group', 'published_minus_archive_min', 'published_minus_catalogue_min', 'file'], ck)
    write(f'{out}/checked_plates.csv', ['plate', 'result', 'published_positions', 'file'], [[x['plate'], (x['status'] if x['group'] == 'F' and x['cor'] is None and not x['two'] else f"time wrong, group {x['group']}, {x['status']}" if x['group'] in GROUPS else 'single slip, ' + x['slip']['status'] if 'slip' in x else 'end before start, not solved' if x['group'] else 'time agrees with published positions' if own.get(x['file']) else 'impossible time, not solved' if not possible(x, x['rec']) and sun_alt(x['rec'], SITE[x['tel']]) > -6 else 'no fault seen, not checked on the sky'), len(own.get(x['file']) or []), x['file']] for x in P])

    n = numbers(P, S, ser, tw, own, found, moved, skip, twin_no, T, late, pub, ck)
    filt_rows = []
    if os.path.isdir(os.path.join(data, 'filters')):
        bad = {x['plate'] for x in P if 'slip' in x and x['slip']['status'] == 'shown'} | {x['plate'] for x in P if x['group'] in GROUPS and x['status'].startswith('shown') and not (x['group'] == 'E' and x['tel'] == 'B')}
        n['filters'] = filters.summary(P, data, bad)
        filt_rows = filters.corrections(filters.entries(P, data), data)
        filters.table(f'{out}/filter_corrections.csv', filt_rows)
        # Recompute explicit denominator & subset summaries from sets
        n_run_only = {x['plate'] for x in P if x['group'] == 'N' and x['status'] == 'shown, run-level support' and 'no plate-specific timing discriminator' in x['why'] and not ('slip' in x and x['slip']['status'] == 'shown')}
        n_non_mpc = {x['plate'] for x in P if x['group'] == 'N' and x['status'] == 'shown, run-level support' and not ('slip' in x and x['slip']['status'] == 'shown')}
        o_set = {r['plate'] for r in filt_rows}
        cw_by_plate = _load_crosswalk(data)
        v11_set = {p for p, rs in cw_by_plate.items() if any('companion_same_project_entry' in r['prior_kind'] for r in rs)}
        shown_shared_outside_hill = {x['plate'] for x in P if x['group'] in GROUPS and x['status'].startswith('shown') and not (x['group'] == 'E' and x['tel'] == 'B')}
        n['shared_faults']['of_371_shown_overlapping_v11_companion'] = len(shown_shared_outside_hill & v11_set)
        n['shared_faults']['of_371_shown_additional_beyond_v11_companion'] = len(shown_shared_outside_hill - v11_set)
        n['flagged_time_outside_hill_bruce_e_baseline']['overlapping_v11_companion'] = len(bad & v11_set)
        n['flagged_time_outside_hill_bruce_e_baseline']['additional_time_ids_beyond_v11_companion'] = len(bad - v11_set)
        n['denominators'] = dict(
            flagged_union_total=len(bad | o_set),
            time_flagged_total=len(bad),
            filter_flagged_total=len(o_set),
            time_only=len(bad - o_set),
            filter_only=len(o_set - bad),
            time_and_filter_overlap=len(bad & o_set),
            time_excl_run_level_only_N=len(bad - n_run_only),
            time_excl_all_non_mpc_N=len(bad - n_non_mpc),
            flagged_union_excl_run_level_only_N=len((bad - n_run_only) | o_set),
            flagged_union_excl_all_non_mpc_N=len((bad - n_non_mpc) | o_set),
            companion_v11_338_overlap_with_flagged_union=len((bad | o_set) & v11_set),
            net_new_flagged_beyond_companion_v11=len((bad | o_set) - v11_set),
            net_new_beyond_v11_companion=dict(
                total=len((bad | o_set) - v11_set),
                additional_time_ids=len(bad - v11_set),
                additional_filter_only_ids=len((o_set - bad) - v11_set),
                overlapping_v11_338=len((bad | o_set) & v11_set),
            ),
        )
        pi_head, pi_rows = _build_plate_index(P, own, filt_rows, cw_by_plate, n)
        write(f'{out}/plate_index.csv', pi_head, pi_rows)
        n['plate_index_dispositions'] = dict(sorted(C(r[6] for r in pi_rows).items()))
        n['plate_index_final_interval_confidence'] = dict(sorted(C(r[16] for r in pi_rows).items()))
        # Exact distinct likely-time population accounting (no double counting of B8260a/B8261b!)
        pi_dict = {r[0]: dict(zip(pi_head, r)) for r in pi_rows}
        lik_shared = {x['plate'] for x in P if x['group'] in GROUPS and x['status'] == 'likely'}
        lik_slip = {x['plate'] for x in P if 'slip' in x and x['slip']['status'] == 'likely'}
        lik_union = lik_shared | lik_slip
        lik_pi_status = {p for p, r in pi_dict.items() if r['time_status'] == 'likely'}
        n['likely_time_populations'] = dict(
            likely_shared_fault_ids=len(lik_shared),
            likely_single_slip_ids=len(lik_slip),
            overlap_both_shared_and_slip=sorted(lik_shared & lik_slip),
            distinct_ids_with_any_likely_time_evidence=len(lik_union),
            mixed_with_other_shown_time_component=sorted(lik_union - lik_pi_status),
            plate_index_time_status_likely=len(lik_pi_status),
            by_population_disposition=dict(sorted(C(pi_dict[p]['population_disposition'] for p in lik_pi_status).items())),
        )
        # Exact ObsCore containment substituting final plate_index.csv intervals (excluding unknown/multi-night/unsolved/open rows!)
        ob_pi = 0
        for x in P:
            a_ob, b_ob = float(x['obscore_t_min']), float(x['obscore_t_max'])
            if b_ob <= a_ob:
                continue
            pr = pi_dict[x['plate']]
            if pr['final_start_ut'] and pr['final_end_ut']:
                e_ob = mjd(datetime.fromisoformat(pr['final_start_ut']))
                f_ob = mjd(datetime.fromisoformat(pr['final_end_ut']))
                if a_ob <= e_ob and b_ob >= f_ob:
                    ob_pi += 1
            elif pr['time_status'] == '' and not pr['time_fault_groups']:
                e_ob, f_ob = mjd(x['s']), mjd(x['e'])
                if a_ob <= e_ob and b_ob >= f_ob:
                    ob_pi += 1
        n['obscore']['contain_plate_index_final_interval_excl_unknown'] = ob_pi
    with open(f'{out}/numbers.json', 'w', newline='\n', encoding='ascii') as f:
        json.dump(n, f, indent=1)
        f.write('\n')


def correction(x):
    if not x['ci'] or x['donor']:
        return 0
    z = [(u - v + 43200) % 86400 - 43200 for u, v in zip(clock(x['cat']), x['clock'])]
    return z[0] if abs(z[0] - z[1]) <= 2 and 2 <= abs(z[0]) <= 300 else 0


from numbers_ import numbers
import filters

if __name__ == '__main__':
    main(*sys.argv[1:3])
