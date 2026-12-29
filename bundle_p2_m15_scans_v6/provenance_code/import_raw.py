"""Makes hdap_plates.csv and the two catalogue tables from the files as they were read from the archives.
usage: import_raw.py RAW_FOLDER DATA_FOLDER   RAW_FOLDER: plates.csv (lsw.plates), obscore.csv (ivoa.obscore, HDAP), plattenkatalog_r9476.csv, plattenkatalog_r9489.csv"""
import csv, sys, re, os
csv.field_size_limit(10**9); R, D = sys.argv[1:3]
def w(n, h, rows):
    with open(os.path.join(D, n), 'w', newline='', encoding='utf8') as f: c = csv.writer(f, lineterminator='\n'); c.writerow(h); c.writerows(rows)
clean = lambda s: s.replace('\u2013', '-').replace('\u2014', '-').strip()
def read(n, **k):
    with open(os.path.join(R, n), encoding='utf8', errors='replace', newline='') as f: return list(csv.DictReader(f, **k))
P = read('plates.csv'); O = {x['obs_publisher_did'].split('?', 1)[1].replace('%2B', '+'): x for x in read('obscore.csv')}
key = lambda x: x['accref'].split('getproduct/')[1]; num = lambda p: (p[0], int(re.match(r'[A-Z](\d+)', p).group(1)), p)
P.sort(key=lambda x: (num(x['plateID']), x['accref'])); f4 = lambda s: '' if s == '' else f'{float(s):.4f}'
w('hdap_plates.csv', ['plate', 'file', 'start', 'end', 'exposure_s', 'date_obs_mjd', 'ra_deg', 'dec_deg', 'airmass', 'object', 'observer', 'filter', 'obscore_t_min', 'obscore_t_max'], [[x['plateID'], x['accref'].split('/data/')[1], x['startTime'], x['endTime'], x['exposure'], x['dateObs'], f4(x['centerAlpha']), f4(x['centerDelta']), x['airmass'], clean(x['object']), clean(x['observer']), clean(x['filter']), O[key(x)]['t_min'], O[key(x)]['t_max']] for x in P])
col = ('Plate', 'Date', 'UT', 'JD', 'TM_Start', 'TM_End', 'Exptime')
K = read('plattenkatalog_r9476.csv', delimiter=';')
K = [k for k in K if re.fullmatch(r'[A-Z]\d+\w*', k['Plate'])]     # ten rows have no plate name
w('observatory_catalogue_r9476.csv', ['plate', 'date', 'ut_mean', 'jd_mean', 'start', 'end', 'exposure_s', 'filter', 'object', 'remark'], [[*(k[c] for c in col), *(' '.join(clean(k[c] or '').split()) for c in ('Filter', 'Object', 'Remark'))] for k in K])
w('observatory_catalogue_r9489.csv', ['plate', 'date', 'ut_mean', 'jd_mean', 'start', 'end', 'exposure_s'], [[k[c] for c in col] for k in read('plattenkatalog_r9489.csv', delimiter=';')])
