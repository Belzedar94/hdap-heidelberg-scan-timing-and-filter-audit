"""Places of the objects that the archive names on the plates of the five groups (without the Bruce plates of D. Hill): stars from the Bright Star Catalogue, clusters and nebulae from the Messier and NGC 2000 tables (all at HEASARC), numbered asteroids from JPL Horizons at the corrected middle. Used in code/build.py to mark plates whose listed centre does not fit the named object.
usage: named_objects.py OUTPUTS_FOLDER RESULT.csv"""
import csv, re, sys, time, urllib.request, urllib.parse
O, F = sys.argv[1:3]
with open(f'{O}/corrections.csv', encoding='utf8') as f: L = [x for x in csv.DictReader(f) if x['group'] in 'E M N C F'.split() and not x['fault_reported_before_by'] and x['object'] and x['corrected_middle_mjd']]
def get(u, d=None):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, d, headers={'User-Agent': 'python-client'}), timeout=60).read().decode('utf8', 'replace')
        except Exception as e: err = e; time.sleep(4 * (k + 1))
    print('no answer', u[:120], repr(err)[:80], flush=True); return ''
def table(q): return [[v.strip() for v in l.split('|')] for l in get('https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync', urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='text', MAXREC=20000, QUERY=q)).encode()).split('\n') if re.search(r'\|\s*-?\d+\.?\d*\s*$', l)]
star = {}
for n, a, r, d in table("SELECT name, alt_name, ra, dec FROM bsc5p WHERE vmag<7"):
    m = re.match(r'(\d*)\s*([A-Z][a-z]{1,2})?\s*(\d*)\s*([A-Z][A-Za-z]{2})$', a)
    if m:
        if m[1]: star.setdefault((m[1], m[4]), (float(r), float(d), n))
        if m[2]: star.setdefault((m[2], m[4]), (float(r), float(d), n))
neb = {' '.join(n.split()): (float(r), float(d), n) for t in ('messier', 'ngc2000') for n, r, d in table(f'SELECT name, ra, dec FROM {t}')}; print(len(star), 'star names', len(neb), 'nebulae')
GREEK = {'Jota': 'Iot', 'My': 'Mu', 'Ny': 'Nu', 'Theta': 'The', 'Pi': 'Pi', 'Xi': 'Xi'}; CON = {'Cnr': 'Cnc', 'Mi': 'UMi'}
def known(o):
    o = ' '.join(o.split()).replace('U Mi', 'UMi').replace('70 Rho Oph', 'Rho Oph'); m = re.fullmatch(r'(M|NGC|IC) ?(\d+)', o)
    if m: return neb.get(f'{m[1]} {m[2]}') or neb.get(m[1] + m[2])
    m = re.fullmatch(r'(\d+|[A-Z][a-z]+) ([A-Z][A-Za-z]{2})', o); return star.get((m[1] if m[1].isdigit() else GREEK.get(m[1], m[1][:3]), CON.get(m[2], m[2]))) if m else None
def horizons(n, t):
    q = dict(format='text', COMMAND=f"'{n};'", EPHEM_TYPE='OBSERVER', CENTER="'024@399'", TLIST=f"'{t + 2400000.5:.6f}'", TLIST_TYPE='JD', TIME_TYPE='UT', QUANTITIES="'1'", ANG_FORMAT='DEG', CSV_FORMAT='YES', OBJ_DATA='NO'); s = get('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q)); time.sleep(.4)
    return (*map(float, s.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')[3:5]), 'JPL Horizons') if '$$SOE' in s else None
out = []; no = set()
for x in L:
    m = re.match(r'\((\d+)\)', x['object']); r = horizons(int(m[1]), float(x['corrected_middle_mjd'])) if m else known(x['object'])
    if r: out.append([x['plate'], x['file'], x['object'], f'{r[0]:.4f}', f'{r[1]:.4f}', r[2]])
    else: no.add(x['object'])
with open(F, 'w', newline='', encoding='utf8') as f: csv.writer(f, lineterminator='\n').writerows([['plate', 'file', 'object', 'ra_deg', 'dec_deg', 'source']] + out)
print(len(out), 'of', len(L), 'not found:', sorted(no))
