"""Where does the orbit put an asteroid at the corrected middle of a plate, at the recorded one, one day before and after the corrected one, and at the published time? JPL Horizons, station 024, one request at a time, generic client name. The answers are kept as they came.
usage: orbits.py OUTPUTS_FOLDER RESULT.csv ANSWERS.json"""
import csv, re, sys, time, json, urllib.request, urllib.parse, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'))
from orbit_time import selection, times, read_answer, HEAD, WHEN, miss
O, F, K = sys.argv[1:4]; mem = {}
if os.path.exists(K):
    with open(K, encoding='ascii') as f: mem = {(a['asteroid'], tuple(a['mjd'])): a for a in json.load(f)}
def ask(n, t):
    """t: MJD with five decimals, in order, no time twice"""
    q = dict(format='text', COMMAND=f"'{n};'", EPHEM_TYPE='OBSERVER', CENTER="'024@399'", TLIST="'" + ' '.join(f'{a + 2400000.5:.6f}' for a in t) + "'", TLIST_TYPE='JD', TIME_TYPE='UT', CAL_FORMAT='JD', QUANTITIES="'1'", ANG_FORMAT='DEG', CSV_FORMAT='YES', OBJ_DATA='NO', EXTRA_PREC='YES')
    for k in range(6):
        try:
            s = urllib.request.urlopen(urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'python-client'}), timeout=60).read().decode(); keep = [l.strip() for l in s.split('\n') if re.match(r'\s*(Target body name|Center body name|Center-site name|Center geodetic|Atmos refraction|RA format|Time format|EOP file|Date_+JDUT)', l)]
            a = dict(asteroid=n, mjd=list(t), asked_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), head=keep, table=[l.strip() for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]); assert len(read_answer(a)) == len(t); return a
        except Exception as e: err = e; time.sleep(5 * (k + 1))
    print('no answer', n, repr(err)[:80], flush=True)
rows = selection(O); out = []; used = []
for i, r in enumerate(rows):
    t = times(r); u = tuple(sorted(set(t))); j = (int(r['asteroid']), u)
    if j not in mem:
        a = ask(*j); time.sleep(.4)
        if not a: continue
        mem[j] = a
    if mem[j] not in used: used.append(mem[j])
    d = read_answer(mem[j])
    for w, m in zip(WHEN, t): r[f'orbit_ra_{w}'], r[f'orbit_dec_{w}'] = f'{d[m][0]:.6f}', f'{d[m][1]:.6f}'
    for w in WHEN: r[f'miss_{w}_arcsec'] = f'{miss(r, w):.1f}'
    out.append(r)
    if i % 20 == 0 or i == len(rows) - 1:
        with open(K, 'w', newline='\n', encoding='ascii') as f: f.write('[\n' + ',\n'.join(json.dumps(a) for a in (used if i == len(rows) - 1 else mem.values())) + '\n]\n')
with open(F, 'w', newline='', encoding='ascii') as g: w = csv.DictWriter(g, HEAD, lineterminator='\n'); w.writeheader(); w.writerows(out)
print('done', len(out), 'of', len(rows), 'requests', len(used))
