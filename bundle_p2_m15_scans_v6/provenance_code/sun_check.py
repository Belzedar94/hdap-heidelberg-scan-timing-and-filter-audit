"""Height of the Sun from JPL Horizons for some plates, to test the short formula in code/hdap.py, and the angle Sun - Earth - Moon for plate D2050. The answers are kept as they came. usage: sun_check.py OUTPUTS_FOLDER RESULT.csv ANSWERS.json"""
import csv, sys, os, re, json, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'code'))
from orbit_time import read_answer
O, F, K = sys.argv[1:4]
with open(f'{O}/corrections.csv', encoding='utf8') as f: L = [x for x in csv.DictReader(f) if x['corrected_middle_mjd'] and x['telescope'][0] in 'BWS']
L = L[::len(L) // 10][:10]; R, keep = [], []
def ask(target, m, q, center='024@399'):
    p = dict(format='text', COMMAND=f"'{target}'", EPHEM_TYPE='OBSERVER', CENTER=f"'{center}'", TLIST="'" + ' '.join(f'{a + 2400000.5:.6f}' for a in m) + "'", TLIST_TYPE='JD', TIME_TYPE='UT', CAL_FORMAT='JD', QUANTITIES=f"'{q}'", ANG_FORMAT='DEG', CSV_FORMAT='YES', OBJ_DATA='NO'); s = urllib.request.urlopen(urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(p), headers={'User-Agent': 'python-client'}), timeout=60).read().decode(); time.sleep(.7)
    keep.append(dict(mjd=m, asked_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), head=[l.strip() for l in s.split('\n') if re.match(r'\s*(Target body name|Center body name|Center-site name|Center geodetic|Atmos refraction|Time format|EOP file|Date_+)', l)], table=[l.strip() for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])); return keep[-1]
for x in L: a = ask('10', sorted((float(x['recorded_middle_mjd']), float(x['corrected_middle_mjd']))), '4'); a['plate'] = x['plate']; R += [['sun_height_deg', x['plate'], f'{t:.5f}', f'{v[0]:.6f}'] for t, v in read_answer(a, 'Sun (10)', what='height').items()]
a = ask('301', [22446.02421, 22446.52421, 22447.02421], '23', '500@399'); a['plate'] = 'D2050'; R += [['angle_sun_earth_moon_deg', 'D2050', f'{t:.5f}', f'{v[0]:.4f}'] for t, v in read_answer(a, 'Moon (301)', 'GEOCENTRIC', what='angle').items()]
with open(F, 'w', newline='', encoding='ascii') as f: csv.writer(f, lineterminator='\n').writerows([['what', 'plate', 'mjd', 'value']] + R)
with open(K, 'w', newline='\n', encoding='ascii') as f: f.write('[\n' + ',\n'.join(json.dumps(a) for a in keep) + '\n]\n')
print(*R, sep='\n')
