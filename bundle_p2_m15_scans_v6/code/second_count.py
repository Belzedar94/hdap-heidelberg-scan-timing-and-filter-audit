"""A second count of the five groups, written apart from hdap.py and build.py: standard library only, own reading of the tables, own astronomy, own way of looking for copied clocks. usage: second_count.py DATA_FOLDER"""
import csv, math, os, re, sys, bisect
from datetime import date
EPOCH = date(1858, 11, 17).toordinal()
def table(p):
    with open(p, encoding='utf8', newline='') as f: return list(csv.DictReader(f))
def day(s): y, m, d = map(int, s[:10].split('-')); return date(y, m, d).toordinal() - EPOCH
def when(s): h, m, x = s[11:].split(':'); return day(s) * 86400 + int(h) * 3600 + int(m) * 60 + int(x)     # whole seconds
def clock(s):
    """25:09:13 or 00:-26:-58 in seconds, None if it is something else"""
    m = re.match(r'(-?)(\d+):(-?)(\d+):(-?)(\d+)$', s)
    if not m: return None
    v = int(m[2]) * 3600 + int(m[4]) * 60 + int(m[6]); return -v if m[1] or m[3] or m[5] else v
def sky(mjd, la, lo, ra=None, de=None):
    """height of the Sun, or of a point of the sky, in degrees"""
    d = mjd - 51544.5
    if ra is None: g = math.radians((357.529 + .98560028 * d) % 360); q = 280.459 + .98564736 * d; L = math.radians(q + 1.915 * math.sin(g) + .02 * math.sin(2 * g)); e = math.radians(23.439 - 3.6e-7 * d); ra, de = math.degrees(math.atan2(math.cos(e) * math.sin(L), math.cos(L))), math.degrees(math.asin(math.sin(e) * math.sin(L)))
    h = math.radians(280.46061837 + 360.98564736629 * d + lo - ra); a, b = math.radians(la), math.radians(de); return math.degrees(math.asin(math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(h)))
def dark(x, t): la, lo = SITE.get(x['plate'][0], (37.224, -2.546)); return sky(t / 86400, la, lo) <= -6 and (not x['ra_deg'] or sky(t / 86400, la, lo, float(x['ra_deg']), float(x['dec_deg'])) >= 5)
SITE = {'B': (49.3986, 8.7208), 'D': (49.3986, 8.7208), 'G': (49.3986, 8.7208), 'H': (-29.257, -70.7346)}
def count(D):
    P = table(f'{D}/hdap_plates.csv'); K = {}; A = {}; R = dict(E=set(), M=set(), N=set(), C=set(), F=set()); fix = {}; T = {}
    for k in table(f'{D}/observatory_catalogue_r9476.csv'): K.setdefault(k['plate'], []).append(k)
    for x in P: A.setdefault(x['plate'], x)
    first = {p: next((k for k in L if p in A and [clock(k['start']), clock(k['end'])] and clock(k['start']) is not None and clock(k['start']) % 86400 == when(A[p]['start']) % 86400), L[0]) for p, L in K.items()}
    # F: the clock of an archive row, looked up among the catalogue rows 1 to 12 places higher in two sorted lists
    num = lambda p: int(re.match(r'\D+(\d+)', p)[1]); copied = {}
    for order in (sorted(K), sorted(K, key=lambda p: (p[0], num(p), p))):
        for i, p in enumerate(order):
            if p not in A: continue
            k = first[p]; mine = when(A[p]['start']) % 86400, when(A[p]['end']) % 86400; a, b = clock(k['start']), clock(k['end'])
            if a is None or b is None: continue
            circ = lambda u, v: abs((u - v + 43200) % 86400 - 43200); mid = lambda u, v: u + (v - u) % 86400 / 2; near = circ(mid(*mine), mid(a, b)) <= 300; listed = [mid(int(h) * 3600 + int(m) * 60 + int(s), int(h2) * 3600 + int(m2) * 60 + int(s2)) for h, m, s, h2, m2, s2 in re.findall(r'(\d+)h(\d+)m(\d+)s ?UT ?- ?(\d+)h(\d+)m(\d+)s ?UT', k['remark'])]; near = near or any(circ(mid(*mine), v) <= 300 for v in listed)
            own_jd = k['jd_mean'] == '' or abs(float(k['jd_mean']) - 2400000.5 - day(k['date']) - clock(k['ut_mean']) / 86400) < .01 if clock(k['ut_mean']) is not None else k['jd_mean'] == ''
            if near and own_jd and 'no observation time' not in k['remark']: continue
            for q in order[max(0, i - 12):i]:
                j = first[q]; u, v = clock(j['start']), clock(j['end']); jd = j['jd_mean'] and clock(j['ut_mean']) is not None and abs(float(j['jd_mean']) - 2400000.5 - day(j['date']) - clock(j['ut_mean']) / 86400) < .01
                if q[0] != p[0] or u is None or v is None or not jd: continue
                own = (when(A[q]['start']) % 86400, when(A[q]['end']) % 86400) if q in A else (u % 86400, v % 86400)
                if max(circ(own[0], mine[0]), circ(own[1], mine[1])) <= 1 and max(circ(own[0], u), circ(own[1], v)) <= 300: copied.setdefault(p, []).append(q)
            if not own_jd and p not in copied and any(j['jd_mean'] == k['jd_mean'] and q != p and clock(j['ut_mean']) is not None and abs(float(j['jd_mean']) - 2400000.5 - day(j['date']) - clock(j['ut_mean']) / 86400) < .01 for q, j in first.items()): copied[p] = ['same Julian date']
    R['F'] = set(copied)
    for x in P:
        p = x['plate']; s, e = when(x['start']), when(x['end']); k = first.get(p); L = float(x['exposure_s'] or 0); T[x['file']] = s, e
        if p in copied: continue
        if e < s:
            if x['exposure_s'] and abs(e + 86400 - s - L) <= 1800: R['E'].add(p); fix[x['file']] = 'E', s, e + 86400
        elif k and p[0] == 'D' and num(p) > 4600 and (clock(k['start']) or 0) < 0: R['M'].add(p); fix[x['file']] = 'M', s + 86400, e + 86400
        elif k and p[0] == 'G' and k['date'] and re.match(r'\d{4}-\d\d-\d\d$', k['date']) and day(k['date']) == s // 86400 + 1 and (clock(k['ut_mean']) or 0) >= 86400 and 0 <= (clock(k['start']) or -1) < 43200: R['C'].add(p); a, b = clock(k['start']), clock(k['end']); fix[x['file']] = 'C', day(k['date']) * 86400 + a, day(k['date']) * 86400 + b + 86400 * (b < a)
        elif p[0] == 'G' and 498 <= num(p) <= 746 and not dark(x, (s + e) / 2) and dark(x, (s + e) / 2 + 43200): R['N'].add(p); fix[x['file']] = 'N', s + 43200, e + 43200
    # published positions: own reading of the 80 column lines
    def deg(f): v = f.split(); neg = v[0].startswith('-'); w = sum(abs(float(a)) / 60 ** i for i, a in enumerate(v)); return -w if neg else w
    O = []
    with open(f'{D}/published_positions.txt', encoding='ascii') as f:
        for l in f: l = l[2:]; O.append(((date(int(l[15:19]), int(l[20:22]), 1).toordinal() - EPOCH + float(l[23:32]) - 1) * 86400, deg(l[32:44]) * 15, deg(l[44:56])))
    O.sort(); t = [o[0] for o in O]; hits = {g: [0, 0] for g in 'EMNC'}; by = {x['file']: x for x in P}
    def near(x, m): r, d = float(x['ra_deg']), float(x['dec_deg']); return sum(abs(b - d) < 4 and abs((a - r + 180) % 360 - 180) * math.cos(math.radians(b)) < 4 for _, a, b in O[bisect.bisect_left(t, m - 300):bisect.bisect_left(t, m + 300)])
    for f, (g, a, b) in fix.items():
        x = by[f]
        if x['plate'][0] in 'BDG' and x['ra_deg']: hits[g][0] += near(x, (a + b) / 2); hits[g][1] += near(x, sum(T[f]) / 2)
    return R, fix, hits
def count_filters(D):
    """the filter entries, compared without the rule of the shift: (wrong plates, counts). Entries that differ only in spaces count as equal"""
    f = lambda s: ' '.join((s or '').split()); K, P, L = {}, {x['file']: x['plate'] for x in table(f'{D}/hdap_plates.csv')}, {}
    for k in table(f'{D}/observatory_catalogue_r9476.csv'): K.setdefault(k['plate'], k)
    H = {h['plate']: h for h in table(f'{D}/filters/headers.csv')}; tail = table(f'{D}/filters/entries.csv')
    for e in tail:
        if P[e['file']] in K: L.setdefault(P[e['file']], []).append((f(e['archive_filter']), f(K[P[e['file']]]['filter']), f(e['emulsion']), [f(v) for v in e['observers'].split(',')]))
    bad = {p for p, v in L.items() if any(a != b for a, b, _, _ in v)}; two = {p for p, v in L.items() if len(v[0][3]) > 1}; cut = {p for p in two if ',' not in H[p]['OBSERVER']}; one = {p: v[0] for p, v in L.items()}; red = {q for m in ('610', '630', '665') for q in ('RG' + m, 'RG ' + m)}; g, c = ({p for p, v in one.items() if v[i] in red} for i in (0, 1))
    return bad, dict(plates_compared=len(L), plates_with_one_observer=len(L) - len(two), of_these_with_a_wrong_filter_entry=len(bad - two), plates_with_several_observers=len(two), names_cut=len(cut), names_intact=len(two - cut), names_cut_with_both_columns_empty=sum(p not in bad and not one[p][1] and not one[p][2] for p in cut), wrong_filter_entries=len(bad), name_in_place_of_the_filter=sum(one[p][0] in one[p][3] for p in bad), emulsion_in_place_of_the_filter=sum(one[p][0] == one[p][2] != '' for p in bad), catalogue_names_a_filter=sum(one[p][1] not in ('', 'no') for p in bad), catalogue_says_no_filter=sum(one[p][1] == 'no' for p in bad), catalogue_has_no_entry=sum(one[p][1] == '' for p in bad), filter_name_still_in_the_header=sum(one[p][1] != '' and f(H[p]['COLOR']) == one[p][1] for p in bad), object_lost_or_replaced=sum(f(K[p]['object']) != '' and f(H[p]['OBJECT']) != f(K[p]['object']) for p in cut), red_plates_that_the_archive_names=len(g), plates_whose_red_filter_is_missing_in_the_archive=len(c - g))
if __name__ == '__main__':
    R, fix, hits = count(sys.argv[1]); print({g: len(v) for g, v in R.items()}, hits)
