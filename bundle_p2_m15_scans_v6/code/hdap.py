"""Heidelberg plates (HDAP): read the tables with strict RFC 4180 CSV validation,
find the wrong times, correct them. Standard library and numpy only."""
import csv, math, re, os, collections
import numpy as np
from datetime import datetime, timedelta

DAY = 86400.0
SITE = {**dict.fromkeys('BDG', (49.3986, 8.7208)), **dict.fromkeys('ACEF', (37.224, -2.546)), 'H': (-29.257, -70.7346)}
TEL = {'B': 'Bruce double astrograph', 'D': 'Walz reflector', 'G': "Wolf's double astrograph", 'A': 'Calar Alto Schmidt', 'C': 'Calar Alto 1.23 m', 'E': 'Calar Alto 2.2 m', 'F': 'Calar Alto 3.5 m', 'H': 'La Silla 2.2 m'}
MJD0 = datetime(1858, 11, 17)
GROUPS = ('E', 'M', 'N', 'C', 'F')
ROWS_ABOVE = 12


def mjd(t):
    d = t - MJD0
    return d.days + (d.seconds + d.microseconds / 1e6) / DAY


def utc(m):
    return MJD0 + timedelta(seconds=round(m * DAY))


def iso(t):
    return t.strftime('%Y-%m-%dT%H:%M:%S') if t.year > 999 else t.isoformat(timespec='seconds')


def number(p):
    return int(re.match(r'[A-Z](\d+)', p).group(1))


def tod(t):
    return t.hour * 3600 + t.minute * 60 + t.second


def sidereal(m, lon):
    d = m - 51544.5
    T = d / 36525
    return (280.46061837 + 360.98564736629 * d + .000387933 * T * T + lon) % 360


def sun(m):
    n = m - 51544.5
    l = (280.460 + .9856474 * n) % 360
    g = math.radians(357.528 + .9856003 * n)
    lam = math.radians(l + 1.915 * math.sin(g) + .020 * math.sin(2 * g))
    e = math.radians(23.439 - 4e-7 * n)
    return math.degrees(math.atan2(math.cos(e) * math.sin(lam), math.cos(lam))), math.degrees(math.asin(math.sin(e) * math.sin(lam)))


def altitude(ra, de, m, site):
    la, lo = site
    h = math.radians(sidereal(m, lo) - ra)
    a, b = math.radians(la), math.radians(de)
    return math.degrees(math.asin(max(-1, min(1, math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(h)))))


def sun_alt(m, site):
    return altitude(*sun(m), m, site)


def possible(x, m):
    """Sun at least 6 degrees below the horizon and target at least 5 degrees above it (the Sun alone if the plate has no centre)"""
    return sun_alt(m, SITE[x['tel']]) <= -6 and (x['ra'] is None or altitude(x['ra'], x['de'], m, SITE[x['tel']]) >= 5)


def strict_csv_table(p):
    """Strict LF-dialect CSV parser: rejects unclosed quotes, stray quotes inside unquoted
    fields, trailing garbage after a closing quote (e.g. 1,"text"garbage), duplicate
    header names, empty files, and ragged rows."""
    bn = os.path.basename(p)
    try:
        with open(p, encoding='utf8', newline='') as f:
            raw = f.read()
    except (OSError, UnicodeDecodeError) as exc:
        raise ValueError(f'{bn}: cannot read UTF-8 CSV: {exc}') from exc
    if not raw:
        raise ValueError(f'{bn}: empty CSV file')
    records = []
    n = len(raw)
    i = 0
    row_num = 1
    while i < n:
        row = []
        while True:
            if i < n and raw[i] == '"':
                i += 1
                buf = []
                closed = False
                while i < n:
                    ch = raw[i]
                    if ch == '"':
                        if i + 1 < n and raw[i + 1] == '"':
                            buf.append('"')
                            i += 2
                        else:
                            i += 1
                            closed = True
                            break
                    else:
                        buf.append(ch)
                        i += 1
                if not closed:
                    raise ValueError(f'{bn}, line {row_num}: unclosed quoted CSV field')
                row.append(''.join(buf))
                if i < n and raw[i] == ',':
                    i += 1
                    continue
                if i < n and raw[i] == '\r':
                    if i + 1 < n and raw[i + 1] == '\n':
                        i += 2
                    else:
                        i += 1
                    break
                if i < n and raw[i] == '\n':
                    i += 1
                    break
                if i == n:
                    break
                raise ValueError(f'{bn}, line {row_num}: unexpected character {raw[i]!r} after closing quote')
            else:
                start = i
                while i < n and raw[i] not in ',\r\n':
                    if raw[i] == '"':
                        raise ValueError(f'{bn}, line {row_num}: unexpected quote inside unquoted CSV field')
                    i += 1
                row.append(raw[start:i])
                if i < n and raw[i] == ',':
                    i += 1
                    continue
                if i < n and raw[i] == '\r':
                    if i + 1 < n and raw[i + 1] == '\n':
                        i += 2
                    else:
                        i += 1
                    break
                if i < n and raw[i] == '\n':
                    i += 1
                    break
                break
        records.append((row_num, row))
        row_num += 1
    head = records[0][1]
    if not head or len(set(head)) != len(head) or any(h == '' for h in head):
        raise ValueError(f'{bn}, line 1: empty or duplicate column names in header')
    width = len(head)
    for ln, r in records[1:]:
        if len(r) != width:
            raise ValueError(f'{bn}, line {ln}: width {len(r)} != header width {width}')
    return head, [r for _, r in records[1:]]


def rows(p):
    """a table as a list of dictionaries, parsed strictly under RFC 4180."""
    head, body = strict_csv_table(p)
    return [dict(zip(head, r)) for r in body]


def star_rule(r):
    """rule of the third image protocol for a slip-of-years row: (recorded year refuted, corrected year supported)"""
    y, e, a, b = (float(r[k]) for k in ('year_found', 'doubled_error', 'recorded_year', 'corrected_year'))
    return abs(y - a) > max(1, 4 * e), abs(y - b) <= 3 * e


def star_rule_recorded(r):
    """rule I7 for control plates: tested strictly against recorded_year (refuted, supported)."""
    y, e, a = (float(r[k]) for k in ('year_found', 'doubled_error', 'recorded_year'))
    return abs(y - a) > max(1, 4 * e), abs(y - a) <= 3 * e


def angle(field):
    t = field.replace('+', ' ').replace('-', ' ').split()
    return (-1 if '-' in field else 1) * sum(float(v) / 60 ** i for i, v in enumerate(t))


def precise(line):
    return len(line[32:44].split()) == 3 and len(line[44:56].replace('+', ' ').replace('-', ' ').split()) == 3


def place(line):
    return 15 * angle(line[32:44]), angle(line[44:56])


def signed(t):
    if not re.fullmatch(r'-?\d+:-?\d+:-?\d+', t or ''):
        return None
    return (-1 if '-' in t else 1) * sum(abs(int(v)) * u for v, u in zip(t.split(':'), (3600, 60, 1)))


def interval(k):
    a, b = signed(k['start']), signed(k['end'])
    if a is None or b is None or not re.fullmatch(r'\d{4}-\d\d-\d\d', k['date']):
        return None
    d = datetime.fromisoformat(k['date'])
    return d + timedelta(seconds=a), d + timedelta(seconds=b + (DAY if b < a else 0))


def composite(k):
    return bool(k) and bool(re.search(r'\d nights|exposure on \d', k['remark']))


def clock(k):
    a, b = signed(k['start']), signed(k['end'])
    return None if a is None or b is None else (a % 86400, b % 86400)


class Rows(dict):
    def __init__(s, path):
        s.all = rows(path)
        s.double = collections.defaultdict(list)
        for k in s.all:
            s.double[k['plate']].append(k)
            s.setdefault(k['plate'], k)
        s.orders = [sorted(s), sorted(s, key=lambda p: (p[0], number(p), p))]
        s.at = [{p: i for i, p in enumerate(o)} for o in s.orders]

    def pick(s, x):
        L = s.double.get(x['plate'], [])
        return next((k for k in L if clock(k) == x['clock']), L[0] if L else None)


def load(data):
    P = rows(os.path.join(data, 'hdap_plates.csv'))
    K = Rows(os.path.join(data, 'observatory_catalogue_r9476.csv'))
    K2 = {k['plate']: k for k in rows(os.path.join(data, 'observatory_catalogue_r9489.csv'))}
    H = {k['file']: k for k in rows(os.path.join(data, 'scan_headers.csv'))}
    by = {}
    for x in P:
        x['tel'] = x['plate'][0]
        x['s'], x['e'] = datetime.fromisoformat(x['start']), datetime.fromisoformat(x['end'])
        x['span'] = (x['e'] - x['s']).total_seconds()
        x['clock'] = tod(x['s']), tod(x['e'])
        x['exp'] = float(x['exposure_s']) if x['exposure_s'] else None
        x['ra'] = float(x['ra_deg']) if x['ra_deg'] else None
        x['de'] = float(x['dec_deg']) if x['dec_deg'] else None
        x['rec'] = float(x['date_obs_mjd'])
        x['cat'] = K.pick(x)
        x['cat2'] = K2.get(x['plate'])
        x['head'] = H.get(x['file'])
        x['two'] = composite(x['cat'])
        by.setdefault(x['plate'], x)
        x['ci'] = interval(x['cat']) if x['cat'] else None
        x['days'] = (datetime.fromisoformat(x['cat']['date']) - datetime(x['s'].year, x['s'].month, x['s'].day)).days if x['ci'] else 0
    for x in P:
        x['donor'] = donor(x, K, by)
    for x in P:
        classify(x)
    return P, K


def apart_s(c, d):
    return max(abs((u - v + 43200) % 86400 - 43200) for u, v in zip(c, d))


def fits(k):
    return bool(k['jd_mean']) and signed(k['ut_mean']) is not None and re.fullmatch(r'\d{4}-\d\d-\d\d', k['date']) is not None and abs(float(k['jd_mean']) - 2400000.5 - mjd(datetime.fromisoformat(k['date'])) - signed(k['ut_mean']) / DAY) < .01


def exposures(k):
    return [clock(k)] + [((a * 60 + b) * 60 + c, (d * 60 + e) * 60 + f) for a, b, c, d, e, f in (map(int, m) for m in re.findall(r'(\d+)h(\d+)m(\d+)s ?UT ?- ?(\d+)h(\d+)m(\d+)s ?UT', k['remark']))]


def donor(x, K, by, first=1, last=ROWS_ABOVE, step=-1):
    k = x['cat']
    if not k or not x['ci']:
        return None
    mid = lambda c: ((c[0] + (c[1] - c[0]) % 86400 / 2) / DAY) % 1
    far = lambda c: abs((mid(c) - mid(x['clock']) + .5) % 1 - .5) * 1440 > 5
    known = all(far(c) for c in exposures(k))
    lost = 'no observation time' in k['remark']
    alien = bool(k['jd_mean']) and not fits(k)
    if not (known or lost or alien):
        return None
    for name_, order, at in zip(('alphabetical', 'numerical'), K.orders, K.at):
        i = at[x['plate']]
        for n in range(first, last + 1):
            j = i + step * n
            if not 0 <= j < len(order) or order[j][0] != x['tel']:
                break
            q = K[order[j]]
            c = by[q['plate']]['clock'] if q['plate'] in by else clock(q)
            if c and clock(q) and apart_s(c, x['clock']) <= 1 and apart_s(clock(q), c) <= 300 and fits(q):
                return dict(plate=q['plate'], date=q['date'], order=name_, rows=n, known=known and not lost and not alien and not x['two'])
    if alien or lost:
        q = next((q for q in K.all if q['jd_mean'] == k['jd_mean'] and fits(q) and q['plate'] != x['plate']), None)
        if q:
            return dict(plate=q['plate'], date=q['date'], order='same Julian date', rows=0, known=False)
    return None


def classify(x):
    k = x['cat']
    x['group'], x['cs'], x['ce'], x['clear'] = '', x['s'], x['e'], True
    D = timedelta(days=1)
    H12 = timedelta(hours=12)
    wolf = x['tel'] == 'G' and 498 <= number(x['plate']) <= 746
    if x['donor']:
        x['group'] = 'F'
        x['cs'], x['ce'] = x['ci'] if x['donor']['known'] else (None, None)
        if x['cs'] and wolf and not possible(x, mean(x)) and possible(x, mean(x) + .5):
            x['cs'], x['ce'] = x['cs'] + H12, x['ce'] + H12
    elif x['span'] < 0:
        e = x['e'] + D
        ok = x['exp'] is not None and abs((e - x['s']).total_seconds() - x['exp']) <= 1800
        x['group'], x['ce'] = ('E', e) if ok else ('E?', x['e'])
    elif k and x['tel'] == 'D' and number(x['plate']) > 4600 and '-' in k['start']:
        x['group'], x['cs'], x['ce'] = 'M', x['s'] + D, x['e'] + D
    elif k and x['days'] == 1 and (signed(k['ut_mean']) or 0) >= 86400 and 0 <= signed(k['start']) < 43200:
        x['group'] = 'C'
        x['cs'], x['ce'] = x['ci']
    elif wolf and not possible(x, x['rec']) and possible(x, x['rec'] + .5):
        x['group'], x['cs'], x['ce'] = 'N', x['s'] + H12, x['e'] + H12
    x['cor'] = x['rec'] if x['group'] in ('', 'E?') else mean(x) if x['cs'] else None
    x['gap'] = ((x['ce'] - x['cs']).total_seconds() - x['exp']) / 60 if x['cs'] and x['exp'] else None


def mean(x):
    return (mjd(x['cs']) + mjd(x['ce'])) / 2


class Positions:
    def __init__(s, path):
        L = []
        with open(path, encoding='ascii') as f:
            for l in f:
                part, q = l[0], l[2:].rstrip('\n')
                L.append(((datetime(int(q[15:19]), int(q[20:22]), 1) - MJD0).days + float(q[23:32]) - 1, *place(q), part, q))
        L.sort(key=lambda a: (a[0], a[4]))
        s.t = np.array([a[0] for a in L])
        s.ra = np.array([a[1] for a in L])
        s.de = np.array([a[2] for a in L])
        s.part = [a[3] for a in L]
        s.line = [a[4] for a in L]

    def near(s, x, m, tol_min=5, radius=4, parts=None):
        if x['ra'] is None or m is None:
            return []
        i, j = np.searchsorted(s.t, [m - tol_min / 1440, m + tol_min / 1440])
        q = np.arange(i, j)
        if len(q):
            q = q[(np.abs((s.ra[q] - x['ra'] + 180) % 360 - 180) * np.cos(np.radians(s.de[q])) < radius) & (np.abs(s.de[q] - x['de']) < radius)]
        return [k for k in q.tolist() if parts is None or s.part[k] in parts]


def name(line):
    return line[:12].strip()
