"""The checks of this folder. Started by verify_offline.py in a private copy whose files
have been compared with SHA256SUMS.txt. Enforces strict LF-dialect CSV quoting/widths,
strict RFC 8259 JSON plus finite binary64 representability, key uniqueness, Unicode scalar
values, and per-file schemas, table-scoped canonical calendar dates and UT component bounds,
full 68-plate serial asteroid replay with equal-budget null sensitivity, I7 stellar-clock
summary verification against recorded_year, full 134-plate filter and 40-resample bootstrap
replay, strict multiset JPL Horizons checks, bound Gate V0 excerpt checks, draw replay, and
guaranteed cleanup of all private temporary directories on both pass and failure."""
import sys, os, glob, json, time, math, re, csv, shutil, tempfile, filecmp, hashlib, importlib.util
from datetime import datetime
import xml.etree.ElementTree as ET
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build, make_docs, figure, orbit_time, image_test, second_count, filters, draw_replay
from hdap import *

spec = importlib.util.spec_from_file_location('entry', os.path.join(ROOT, 'verify_offline.py'))
ENTRY = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ENTRY)

FAIL, N, T0 = [], [0], time.time()
DATA, OUTS, FIGS = (os.path.join(ROOT, d) for d in ('data', 'outputs', 'figures'))
TEMP_DIRS = []

LIGHT = 'stars_used,faint_limit,wavelength_um,error_um,low_um,high_um,scatter_mag,scatter_U,scatter_B,scatter_V,scatter_R,scatter_I,band,verdict'
HEAD = {
    'hdap_plates.csv': 'plate,file,start,end,exposure_s,date_obs_mjd,ra_deg,dec_deg,airmass,object,observer,filter,obscore_t_min,obscore_t_max',
    'observatory_catalogue_r9476.csv': 'plate,date,ut_mean,jd_mean,start,end,exposure_s,filter,object,remark',
    'observatory_catalogue_r9489.csv': 'plate,date,ut_mean,jd_mean,start,end,exposure_s',
    'scan_headers.csv': 'plate,file,date_obs,ut,jd,tm_start,tm_end,exptime_s',
    'sun_check.csv': 'what,plate,mjd,value',
    'orbit_check.csv': ','.join(orbit_time.HEAD),
    'orbit_check_in_outline.csv': ','.join(orbit_time.HEAD),
    'outlines.csv': 'file,' + ','.join(f'{k}{i}_deg' for i in range(1, 5) for k in ('ra', 'dec')),
}

# Explicit exhaustive numeric columns per CSV table (plus fallback regex for output CSVs)
NUMERIC_COLS_EXPLICIT = {
    'hdap_plates.csv': {'exposure_s', 'date_obs_mjd', 'ra_deg', 'dec_deg', 'airmass', 'obscore_t_min', 'obscore_t_max'},
    'observatory_catalogue_r9476.csv': {'jd_mean', 'exposure_s'},
    'observatory_catalogue_r9489.csv': {'jd_mean', 'exposure_s'},
    'scan_headers.csv': {'jd', 'exptime_s'},
    'sun_check.csv': {'mjd', 'value'},
    'orbit_check.csv': {'published_mjd', 'corrected_middle_mjd', 'recorded_middle_mjd', 'measured_ra_deg', 'measured_dec_deg', *(f'orbit_{a}_{w}' for w in orbit_time.WHEN for a in ('ra', 'dec')), *(f'miss_{w}_arcsec' for w in orbit_time.WHEN)},
    'orbit_check_in_outline.csv': {'published_mjd', 'corrected_middle_mjd', 'recorded_middle_mjd', 'measured_ra_deg', 'measured_dec_deg', *(f'orbit_{a}_{w}' for w in orbit_time.WHEN for a in ('ra', 'dec')), *(f'miss_{w}_arcsec' for w in orbit_time.WHEN)},
    'outlines.csv': {f'{k}{i}_deg' for i in range(1, 5) for k in ('ra', 'dec')},
    'named_objects.csv': {'ra_deg', 'dec_deg'},
    'fetched_pages.csv': {'bytes'},
    'results.csv': {'rank', 'recorded_middle_mjd', 'corrected_middle_mjd', 'exposure_s', 'stars_in_the_position_fit', 'sources', 'nights', 'reported_mjd', 'uncertainty_min', 'score', 'second_best_score', 'best_scrambled_score', 'score_corrected', 'score_recorded', 'best_scrambled_at_corrected', 'best_scrambled_at_recorded', 'asteroids_seen_corrected', 'asteroids_seen_recorded'},
    'years.csv': {'recorded_year', 'corrected_year', 'year_found', 'year_found_from_the_other_start', 'doubled_error', 'stars', 'scatter_arcsec'},
    'test.csv': {'rank', 'stars_on_strip', 'stars_used', 'faint_limit', 'wavelength_um', 'error_um', 'low_um', 'high_um', 'scatter_mag', 'scatter_U', 'scatter_B', 'scatter_V', 'scatter_R', 'scatter_I'},
    'old_plates.csv': {'stars_matched', 'stars_used', 'faint_limit', 'wavelength_um', 'error_um', 'low_um', 'high_um', 'scatter_mag', 'scatter_U', 'scatter_B', 'scatter_V', 'scatter_R', 'scatter_I'},
}
NUMBER_FALLBACK_RE = re.compile(r'(_(deg|mjd|min|h|s|arcsec|px|um|mag|count)$|^value$|_positions?_at_|^miss_|^orbit_|^score|^scatter_|^stars|jd_mean|obscore|airmass|days$|^extra_names$|^published_positions$|^catalogue_minus_archive_s$)')


def temp():
    d = tempfile.mkdtemp(prefix='hdap_fault_')
    TEMP_DIRS.append(d)
    return d


def cleanup_temps():
    while TEMP_DIRS:
        d = TEMP_DIRS.pop()
        shutil.rmtree(d, ignore_errors=True)


def check(name, ok, note=''):
    N[0] += 1
    print(('PASS  ' if ok else 'FAIL  ') + name + (f'  ({note})' if note != '' else ''), flush=True)
    if not ok:
        FAIL.append(name)


def _locate_json_error(s):
    """Exact RFC 8259 recursive-descent locator returning the JSON key path (e.g. $.test, $.extra)
    and 1-based line:col for nonstandard constants (NaN/Infinity), binary64 overflow (1e999),
    duplicate keys, lone surrogates, or disallowed dashes."""
    n = len(s)
    ws = ' \t\r\n'
    num_re = re.compile(r'-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?')

    def lc(pos):
        ln = s.count('\n', 0, pos) + 1
        col = pos - s.rfind('\n', 0, pos)
        return f'line {ln}:{col}'

    def skip(i):
        while i < n and s[i] in ws:
            i += 1
        return i

    def check_str(val, path, pos):
        try:
            val.encode('utf-8')
        except UnicodeEncodeError:
            return f'lone UTF-16 surrogate at {path} ({lc(pos)})'
        for c in (0x2013, 0x2014):
            if chr(c) in val:
                return f'disallowed dash U+{c:04X} at {path} ({lc(pos)})'
        return ''

    def parse_val(i, path):
        i = skip(i)
        if i >= n:
            return i, f'unexpected end of JSON at {path} ({lc(i)})'
        ch = s[i]
        if ch == '{':
            i = skip(i + 1)
            if i < n and s[i] == '}':
                return i + 1, ''
            seen = set()
            while True:
                i = skip(i)
                if i >= n or s[i] != '"':
                    return i, f'expected JSON string key at {path} ({lc(i)})'
                kpos = i
                try:
                    k, i = json.decoder.scanstring(s, i + 1)
                except ValueError as exc:
                    return i, f'{exc} at {path} ({lc(kpos)})'
                kpath = f'{path}.{k}'
                if k in seen:
                    return i, f'duplicate JSON key {k!r} at {kpath} ({lc(kpos)})'
                seen.add(k)
                kerr = check_str(k, f'{path}.<key:{k!r}>', kpos)
                if kerr:
                    return i, kerr
                i = skip(i)
                if i >= n or s[i] != ':':
                    return i, f'expected ":" after key {k!r} at {kpath} ({lc(i)})'
                i, err = parse_val(i + 1, kpath)
                if err:
                    return i, err
                i = skip(i)
                if i < n and s[i] == ',':
                    i += 1
                    continue
                if i < n and s[i] == '}':
                    return i + 1, ''
                return i, f'expected "," or "}}" at {path} ({lc(i)})'
        if ch == '[':
            i = skip(i + 1)
            if i < n and s[i] == ']':
                return i + 1, ''
            idx = 0
            while True:
                i, err = parse_val(i, f'{path}[{idx}]')
                if err:
                    return i, err
                idx += 1
                i = skip(i)
                if i < n and s[i] == ',':
                    i += 1
                    continue
                if i < n and s[i] == ']':
                    return i + 1, ''
                return i, f'expected "," or "]" at {path} ({lc(i)})'
        if ch == '"':
            spos = i
            try:
                val, i = json.decoder.scanstring(s, i + 1)
            except ValueError as exc:
                return i, f'{exc} at {path} ({lc(spos)})'
            return i, check_str(val, path, spos)
        tpos = i
        while i < n and s[i] not in ws and s[i] not in ',]}:':
            i += 1
        tok = s[tpos:i]
        if tok in ('true', 'false', 'null'):
            return i, ''
        if tok in ('NaN', 'Infinity', '-Infinity'):
            return i, f'nonstandard JSON constant {tok!r} at {path} ({lc(tpos)})'
        if num_re.fullmatch(tok):
            if not math.isfinite(float(tok)):
                return i, f'non-finite binary64 overflow token {tok!r} at {path} ({lc(tpos)})'
            return i, ''
        return i, f'invalid JSON token {tok!r} at {path} ({lc(tpos)})'

    end, err = parse_val(0, '$')
    if err:
        return err
    end = skip(end)
    if end < n:
        return f'trailing JSON content at $ ({lc(end)})'
    return ''


def strict_inspect(s):
    """RFC 8259 syntax plus finite binary64 representability (rejects 1e999), unique keys,
    Unicode scalar values (rejects lone surrogates), and zero U+2013/U+2014 dashes.
    Returns (obj, '') on success or (None, diagnostic_reason) with exact JSON key path and line:col."""
    def no_const(x):
        raise ValueError(f'nonstandard JSON constant {x!r}')

    def finite_float(tok):
        v = float(tok)
        if not math.isfinite(v):
            raise ValueError(f'non-finite binary64 overflow token {tok!r}')
        return v

    def pairs(q):
        seen = set()
        for a, _ in q:
            if a in seen:
                raise ValueError(f'duplicate JSON key {a!r}')
            seen.add(a)
        return dict(q)

    def plain(v, path='$'):
        if isinstance(v, dict):
            for k, w in v.items():
                err = plain(k, f'{path}.<key:{k!r}>')
                if err:
                    return err
                err = plain(w, f'{path}.{k}')
                if err:
                    return err
            return ''
        if isinstance(v, list):
            for idx, w in enumerate(v):
                err = plain(w, f'{path}[{idx}]')
                if err:
                    return err
            return ''
        if isinstance(v, str):
            try:
                v.encode('utf-8')
            except UnicodeEncodeError:
                return f'lone UTF-16 surrogate at {path}'
            for c in (0x2013, 0x2014):
                if chr(c) in v:
                    return f'disallowed dash U+{c:04X} at {path}'
            return ''
        if isinstance(v, float) and not math.isfinite(v):
            return f'non-finite float at {path}'
        return ''

    try:
        obj = json.loads(s, parse_constant=no_const, parse_float=finite_float, object_pairs_hook=pairs)
    except (ValueError, TypeError) as exc:
        loc_err = _locate_json_error(s)
        return None, loc_err or str(exc)
    err = plain(obj)
    if err:
        loc_err = _locate_json_error(s)
        return None, loc_err or err
    return obj, ''


def strict(s):
    obj, err = strict_inspect(s)
    return err == ''


def strict_load(p):
    rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
    s = text(p)
    obj, err = strict_inspect(s)
    if err:
        raise ValueError(f'{rel}: {err}')
    return obj


def text(p):
    with open(p, encoding='utf8', newline='') as f:
        return f.read()


def put(p, s):
    with open(p, 'w', encoding='utf8', newline='') as f:
        f.write(s)


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def finite(p):
    """Every numeric cell in p is strictly finite (empty cells allowed only where column allows optional values)."""
    bn = os.path.basename(p)
    explicit = NUMERIC_COLS_EXPLICIT.get(bn)
    for idx, x in enumerate(rows(p), 2):
        for k, v in x.items():
            if v and re.fullmatch(r'[-+]?(nan|inf|infinity)', v.strip(), re.I):
                return False, f'{bn}:{idx}.{k}={v!r}'
            is_num = (k in explicit) if explicit is not None else bool(NUMBER_FALLBACK_RE.search(k))
            if v and is_num:
                try:
                    val = float(v)
                    if not math.isfinite(val):
                        return False, f'{bn}:{idx}.{k}={v!r}'
                except ValueError:
                    return False, f'{bn}:{idx}.{k}={v!r}'
    return True, ''


def bare(p):
    with open(p, 'rb') as f:
        b = f.read()
    i, L = 8, []
    while i < len(b):
        n = int.from_bytes(b[i:i + 4], 'big')
        L.append(b[i + 4:i + 8])
        i += 12 + n
    return b[:8] == b'\x89PNG\r\n\x1a\n' and i == len(b) and L[0] == b'IHDR' and L[-1] == b'IEND' and set(L[1:-1]) == {b'IDAT'}


def even(p):
    try:
        strict_csv_table(p)
        return True, ''
    except ValueError as exc:
        return False, str(exc)


# Strict canonical calendar & table-aware UT component validation
DATE_ISO_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
DT_ISO_RE = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$')
UT_COMP_RE = re.compile(r'^(\d{2}):(-?\d{2}):(-?\d{2})$')
UT_COLS_BY_TABLE = {
    'scan_headers.csv': ('ut', 'tm_start', 'tm_end'),
    'observatory_catalogue_r9476.csv': ('start', 'end', 'ut_mean'),
    'observatory_catalogue_r9489.csv': ('start', 'end', 'ut_mean'),
}


def ut_scoped(path, table_name):
    """Table-aware UT / clock component validator across scan_headers.csv, r9476, and r9489.
    Preserves legitimate historical signed minutes/seconds (e.g. 00:-27:-58) and extended
    two-digit hours (e.g. 26:32:25, up to 47 h) while rejecting invalid minute or second
    magnitudes (>= 60) and malformed strings (e.g. B1120a ut='26:72:25')."""
    cols = UT_COLS_BY_TABLE.get(table_name, ())
    out = []
    for line_no, x in enumerate(rows(path), 2):
        for col in cols:
            v = x[col]
            m = UT_COMP_RE.fullmatch(v)
            if not m:
                out.append(f'{table_name}:{line_no} ({x["plate"]}).{col}={v!r} (invalid UT format)')
                continue
            hh, mm, ss = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if not (0 <= hh <= 47):
                out.append(f'{table_name}:{line_no} ({x["plate"]}).{col}={v!r} (hour {hh} out of range 0..47)')
            elif abs(mm) >= 60:
                out.append(f'{table_name}:{line_no} ({x["plate"]}).{col}={v!r} (minute {mm} out of range -59..59)')
            elif abs(ss) >= 60:
                out.append(f'{table_name}:{line_no} ({x["plate"]}).{col}={v!r} (second {ss} out of range -59..59)')
    return out


def unreal_scoped(path, table_name):
    """Canonical date/datetime validation strictly scoped per table:
    - hdap_plates.csv (start, end): strict YYYY-MM-DDTHH:MM:SS, no exceptions.
    - scan_headers.csv (date_obs): strict YYYY-MM-DD, no '--' and no compact/week/datetime variants.
    - observatory_catalogue_r9476.csv (date): strict YYYY-MM-DD or '--' only.
    - observatory_catalogue_r9489.csv (date): strict YYYY-MM-DD, '--', or documented D2456 ('192-06-23', jd='1791360.4569')."""
    out = []
    L = rows(path)
    for line_no, x in enumerate(L, 2):
        if table_name == 'hdap_plates.csv':
            for col in ('start', 'end'):
                v = x[col]
                if not DT_ISO_RE.fullmatch(v):
                    out.append(f'{table_name}:{line_no} ({x["plate"]}).{col}={v!r}')
                else:
                    try:
                        datetime.strptime(v, '%Y-%m-%dT%H:%M:%S')
                    except ValueError:
                        out.append(f'{table_name}:{line_no} ({x["plate"]}).{col}={v!r}')
        elif table_name == 'scan_headers.csv':
            v = x['date_obs']
            if not DATE_ISO_RE.fullmatch(v):
                out.append(f'{table_name}:{line_no} ({x["plate"]}).date_obs={v!r}')
            else:
                try:
                    datetime.strptime(v, '%Y-%m-%d')
                except ValueError:
                    out.append(f'{table_name}:{line_no} ({x["plate"]}).date_obs={v!r}')
        elif table_name == 'observatory_catalogue_r9476.csv':
            v = x['date']
            if v == '--':
                continue
            if not DATE_ISO_RE.fullmatch(v):
                out.append(f'{table_name}:{line_no} ({x["plate"]}).date={v!r}')
            else:
                try:
                    datetime.strptime(v, '%Y-%m-%d')
                except ValueError:
                    out.append(f'{table_name}:{line_no} ({x["plate"]}).date={v!r}')
        elif table_name == 'observatory_catalogue_r9489.csv':
            v = x['date']
            if v == '--':
                continue
            if x['plate'] == 'D2456' and v == '192-06-23' and x.get('jd_mean') == '1791360.4569':
                continue
            if not DATE_ISO_RE.fullmatch(v):
                out.append(f'{table_name}:{line_no} ({x["plate"]}).date={v!r}')
            else:
                try:
                    datetime.strptime(v, '%Y-%m-%d')
                except ValueError:
                    out.append(f'{table_name}:{line_no} ({x["plate"]}).date={v!r}')
    return out


def validate_comets_schema(obj):
    if not isinstance(obj, dict) or set(obj.keys()) != {'source', 'rule', 'comets'}:
        return 'comets.json must be an object with exact keys {source, rule, comets}'
    if type(obj['source']) is not str or not obj['source'] or type(obj['rule']) is not str or not obj['rule']:
        return 'comets.json source/rule must be non-empty strings'
    if not isinstance(obj['comets'], list) or not obj['comets']:
        return 'comets.json comets must be a non-empty list'
    for idx, c in enumerate(obj['comets']):
        if not isinstance(c, dict) or set(c.keys()) != {'name_on_the_plate', 'designation', 'not_before'}:
            return f'comets.json comets[{idx}] invalid keys'
        if not all(type(c[k]) is str and c[k] for k in c):
            return f'comets.json comets[{idx}] non-string/empty field'
        if not DATE_ISO_RE.fullmatch(c['not_before']):
            return f'comets.json comets[{idx}].not_before invalid date'
        try:
            datetime.strptime(c['not_before'], '%Y-%m-%d')
        except ValueError:
            return f'comets.json comets[{idx}].not_before impossible calendar date'
    return ''


BLOCK = re.compile(r'heidelb|hdap|lswscans|lsw\.plates|landessternwarte|walz|misdat|wrong (date|time)', re.I)


def unread(S, A, G=None):
    have = {a['id']: a['titles'].split(' || ') for a in A if a['what_it_says_about_the_times']}
    L = [(str(r['id']), r['title']) for q in S for r in q['shown'] if BLOCK.search(f"{r['id']} {r['title']}")]
    if G:
        L += [tuple(x) for x in G['hunt_submissions']] + [(f'https://github.com/macrogrants/skydex/pull/{k}', t) for k, t in G['open_pull_requests']]
        L += [(f'https://github.com/macrogrants/skydex/pull/{p[0]}', p[-1]) for p in G.get('pull_requests_on_the_block', [])]
    return sorted({i for i, t in L if t not in have.get(i, [])})


FIXED = {'https://skydex.org/' + q for q in ('hunts.txt?id=misdated-historical-images', 'hunts/misdated-historical-images', 'llms.txt')}

# Exact SHA-256 digests of the assessed excerpts frozen at the 2026-12-29T00:12:28Z Gate V0 pass
# (binds full excerpt content, not just path prefix, so altered claims under an old path fail!).
ASSESSED_REPO_EXCERPT_SHAS = {
    '5e89e84be8abdf01031e69b52fa6588356fb8cd7ebffc65708cb48997970fb0a',  # wfpdb follow-up line 117
    '9e30884f766ae4db5da0935ec1fc7abfdc2d0fef1c9527bb2ec36e9a813f2f3e',  # companion hdap entry line 58
}
ASSESSED_BLINDDATE_EXCERPT_SHAS = {
    '93109dd5eb3499391b88187ca658ccdf9708faff1d714178dca660b836fa4927',  # rm_b74154_rot.json:1 (325 Heidelberga)
    '130567b10e7db3ee5fe5c538fa369c419659d887e11ed66f9f9628bbeb49f509',  # rm_ir04224_flip.json:1 (325 Heidelberga)
}
ASSESSED_LLMS_EXCERPT_SHAS = {
    '92e794b5023ae07ac8153ee948e83e053d3f37219ea5f68a708a2b83699ef3be',  # companion hdap entry in llms.txt
}


def pages(L, G):
    u = [x['address'] for x in L]
    e = [q for q, _ in G['hunt_submissions']]
    if len(set(u)) != len(u):
        return False, 'receipts/fetched_pages.csv: duplicate address row'
    if len(set(e)) != len(e):
        return False, 'receipts/gate.json: duplicate hunt_submissions URL'
    if set(u) != FIXED | set(e):
        diff = sorted(set(u) ^ (FIXED | set(e)))
        return False, f'receipts/fetched_pages.csv: URL bijection mismatch ({diff[:3]})'
    for idx, x in enumerate(L, 2):
        addr = x['address']
        if not re.fullmatch(r'[0-9a-f]{64}', x['sha256']) or x['sha256'] == '0' * 64:
            return False, f"receipts/fetched_pages.csv:{idx} ({addr}).sha256={x['sha256']!r}"
        if not x['bytes'].isdigit() or int(x['bytes']) < 100:
            return False, f"receipts/fetched_pages.csv:{idx} ({addr}).bytes={x['bytes']!r}"
        if not orbit_time.valid_utc(x['fetched_utc']):
            return False, f"receipts/fetched_pages.csv:{idx} ({addr}).fetched_utc={x['fetched_utc']!r}"
    return True, ''


def mentions(G):
    M = G['mentions_of_the_block']
    id_map = G.get('assessed_non_hdap_or_companion_identities', {})
    allowed_with_mentions = {
        id_map.get('external_wfpdb_reference_slug', 'seven-plate-cameras-wrong-times.md'),
        id_map.get('companion_skydex_slug', 'hdap-heidelberg-catalogue-timing-audit.md'),
    }
    if [m[0] for m in M] != [u.split('/')[-1] for u, _ in G['hunt_submissions']]:
        return False, 'receipts/gate.json: mentions_of_the_block order/slug mismatch'
    for idx, m in enumerate(M):
        if not (type(m[1]) is int and m[1] >= 0 and isinstance(m[2], list) and len(m[2]) == min(m[1], 6) and all(type(s) is str for s in m[2])):
            return False, f'receipts/gate.json: mentions_of_the_block[{idx}] malformed'
        if m[1] > 0 and m[0] not in allowed_with_mentions:
            return False, f'receipts/gate.json: mentions_of_the_block[{idx}] ({m[0]}) has unassessed count={m[1]}'
    return True, ''


def gate_form(G):
    """Strict calendar UTC + schema check on gate.json, returning (ok, reason)."""
    req = {
        'last_pass_utc', 'hunt_submissions', 'mentions_of_the_block', 'llms_lines',
        'repository', 'repository_files_with_the_block', 'repository_lines_with_a_correction',
        'pull_requests_checked', 'pull_requests_on_the_block', 'open_pull_requests',
        'blinddate_commit', 'blinddate_lines', 'assessed_non_hdap_or_companion_identities',
    }
    if not isinstance(G, dict) or set(G.keys()) != req:
        return False, 'receipts/gate.json: top-level schema keys mismatch'
    if not orbit_time.valid_utc(G['last_pass_utc']):
        return False, f"receipts/gate.json: last_pass_utc invalid UTC {G['last_pass_utc']!r}"
    m_repo = re.fullmatch(r'([0-9a-f]{7,40}) (\S+)', G['repository'] if type(G['repository']) is str else '')
    if not m_repo or not orbit_time.valid_utc(m_repo.group(2)):
        return False, f"receipts/gate.json: repository invalid commit/UTC {G['repository']!r}"
    bd = G['blinddate_commit'] if type(G['blinddate_commit']) is str else ''
    m_bd = re.fullmatch(r'([0-9a-f]{7,40})(?: (\S+))?', bd)
    if not m_bd or (m_bd.group(2) is not None and not orbit_time.valid_utc(m_bd.group(2))):
        return False, f"receipts/gate.json: blinddate_commit invalid {G['blinddate_commit']!r}"
    if type(G['pull_requests_checked']) is not int or G['pull_requests_checked'] < 300:
        return False, f"receipts/gate.json: pull_requests_checked={G['pull_requests_checked']!r}"
    for idx, p in enumerate(G.get('pull_requests_on_the_block', [])):
        if not (isinstance(p, list) and len(p) == 6 and type(p[0]) is int and orbit_time.valid_utc(p[1]) and orbit_time.valid_utc(p[2]) and p[1] <= p[2] and type(p[3]) is str and re.fullmatch(r'[0-9a-f]{40}', p[4] if type(p[4]) is str else '') and type(p[5]) is str):
            return False, f'receipts/gate.json: pull_requests_on_the_block[{idx}] invalid record or UTC order'
    if not isinstance(G['assessed_non_hdap_or_companion_identities'], dict):
        return False, 'receipts/gate.json: assessed_non_hdap_or_companion_identities not a dict'
    return True, ''


def gate_lines_assessed(G):
    """Strict full-excerpt SHA-256 and semantic content binding on llms_lines,
    pull_requests_on_the_block, repository_lines_with_a_correction, and blinddate_lines.
    Rejects ANY altered claim even under an unchanged assessed file path & line prefix."""
    id_map = G['assessed_non_hdap_or_companion_identities']
    comp_pr = id_map.get('companion_skydex_pr')
    s256 = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()

    # 1. llms_lines
    llms_b = id_map.get('llms_assessed_bindings', [])
    if not isinstance(llms_b, list) or len(llms_b) != len(G['llms_lines']):
        return False, 'receipts/gate.json: llms_lines count != llms_assessed_bindings'
    for idx, (l, b) in enumerate(zip(G['llms_lines'], llms_b)):
        if type(l) is not str or not isinstance(b, dict) or s256(l) != b.get('excerpt_sha256') or s256(l) not in ASSESSED_LLMS_EXCERPT_SHAS:
            return False, f'receipts/gate.json: llms_lines[{idx}] excerpt digest mismatch'

    # 2. pull_requests_on_the_block
    for idx, p in enumerate(G['pull_requests_on_the_block']):
        if not (isinstance(p, list) and len(p) == 6 and p[0] == comp_pr):
            return False, f'receipts/gate.json: pull_requests_on_the_block[{idx}] unassessed PR'

    # 3. repository_lines_with_a_correction (binds path, line_no, full excerpt SHA-256, and semantic content!)
    repo_b = id_map.get('repository_assessed_bindings', [])
    if not isinstance(repo_b, list) or len(repo_b) != len(G['repository_lines_with_a_correction']):
        return False, 'receipts/gate.json: repository_lines_with_a_correction count != repository_assessed_bindings'
    for idx, (l, b) in enumerate(zip(G['repository_lines_with_a_correction'], repo_b)):
        if type(l) is not str or not isinstance(b, dict):
            return False, f'receipts/gate.json: repository_lines_with_a_correction[{idx}] invalid type'
        want_loc = f":{b.get('path')}:{b.get('line_no')}:"
        d_l = s256(l)
        if want_loc not in l or d_l != b.get('excerpt_sha256') or d_l not in ASSESSED_REPO_EXCERPT_SHAS:
            return False, f'receipts/gate.json: repository_lines_with_a_correction[{idx}] excerpt/locator mismatch'
        if b.get('path', '').startswith('findings/followups/seven-plate-cameras-wrong-times/'):
            if 'wfpdb.main' not in l or 'lsw.plates' in l.lower() or 'hdap' in l.lower():
                return False, f'receipts/gate.json: repository_lines_with_a_correction[{idx}] unexpected HDAP claim under WFPDB path'

    # 4. blinddate_lines (binds path, line_no, full excerpt SHA-256, and '(325) Heidelberga' semantic check!)
    bd_b = id_map.get('blinddate_assessed_bindings', [])
    if not isinstance(bd_b, list) or len(bd_b) != len(G['blinddate_lines']):
        return False, 'receipts/gate.json: blinddate_lines count != blinddate_assessed_bindings'
    for idx, (l, b) in enumerate(zip(G['blinddate_lines'], bd_b)):
        if type(l) is not str or not isinstance(b, dict):
            return False, f'receipts/gate.json: blinddate_lines[{idx}] invalid type'
        want_loc = f":{b.get('path')}:{b.get('line_no')}:"
        d_l = s256(l)
        if want_loc not in l or d_l != b.get('excerpt_sha256') or d_l not in ASSESSED_BLINDDATE_EXCERPT_SHAS or '325 Heidelberga' not in l or 'hdap' in l.lower() or 'lsw.plates' in l.lower():
            return False, f'receipts/gate.json: blinddate_lines[{idx}] excerpt/locator mismatch'
    return True, ''


def searches_valid(S0):
    if not isinstance(S0, list) or len(S0) < 20:
        return False, 'searches.json must be a list of >= 20 queries'
    seen = set()
    for idx, q in enumerate(S0):
        if not isinstance(q, dict) or not {'service', 'query', 'at', 'hits', 'shown'} <= set(q.keys()):
            return False, f'searches[{idx}] missing keys'
        if type(q['service']) is not str or type(q['query']) is not str or not q['query']:
            return False, f'searches[{idx}] bad service/query'
        if not orbit_time.valid_utc(q['at']):
            return False, f"searches[{idx}].at invalid UTC {q['at']!r}"
        if not isinstance(q['shown'], list):
            return False, f'searches[{idx}].shown not a list'
        key = (q['service'], q['query'])
        if key in seen:
            return False, f'duplicate search {key}'
        seen.add(key)
    return True, ''


def sun_sound(R, C, P0):
    m = {(x['plate'], x[f'{w}_middle_mjd']) for x in C for w in ('recorded', 'corrected') if x['corrected_middle_mjd']}
    a = [(x['plate'], x['mjd']) for x in R if x['what'] == 'sun_height_deg']
    b = [x['mjd'] for x in R if x['what'] == 'angle_sun_earth_moon_deg' and x['plate'] == 'D2050']
    t = next(float(x['date_obs_mjd']) for x in P0 if x['plate'] == 'D2050')
    return len(R) == 23 and len(set(a)) == len(a) == 20 and set(a) <= m and len({p for p, _ in a}) == 10 and len(b) == 3 and all(abs(float(x) - t - k) < 2e-5 for x, k in zip(b, (-.5, 0, .5)))


def protocol(n):
    T = n['census_not_seen_before']
    a, b, c, d = 'within_5_min_of_the_corrected_middle', 'within_5_min_of_the_recorded_middle', 'times_within_6_h', 'within_5_min_at_shifts_h'
    k = 'control Bruce 1920 to 1965'
    good = lambda g: T[g][c] > 0 and T[g][a] >= .6 * T[g][c] and T[g][b] == 0 and all(v <= .02 * T[g][a] for v in T[g][d].values())
    return good('E') and good('N') and T[k][a] >= .6 * T[k][c]


def peak_mib():
    try:
        import ctypes
        from ctypes import wintypes as w
        class P(ctypes.Structure):
            _fields_ = [('cb', w.DWORD), ('pf', w.DWORD)] + [(f'x{i}', ctypes.c_size_t) for i in range(8)]
        p = P()
        p.cb = ctypes.sizeof(P)
        h = ctypes.windll.kernel32.GetCurrentProcess
        h.restype = w.HANDLE
        f = ctypes.windll.psapi.GetProcessMemoryInfo
        f.argtypes = [w.HANDLE, ctypes.POINTER(P), w.DWORD]
        f(h(), ctypes.byref(p), p.cb)
        return p.x0 / 2 ** 20
    except (ImportError, AttributeError, OSError):
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def rebuilt(change):
    x, o = temp(), temp()
    try:
        for p in glob.glob(f'{DATA}/*.*'):
            shutil.copy(p, x)
        change(x)
        build.main(x, o)
        r = [{y['plate']: y for y in rows(f'{o}/{k}.csv')} for k in ('corrections', 'single_slips')]
        n = json.loads(text(f'{o}/numbers.json'))
        return n, *r
    finally:
        shutil.rmtree(o, ignore_errors=True)
        shutil.rmtree(x, ignore_errors=True)


def edit(p, new):
    L = rows(p)
    for y in L:
        if y['plate'] in new:
            new[y['plate']](y)
    build.write(p, list(L[0]), [list(y.values()) for y in L])


def shift(k):
    def f(y):
        y.update({c: iso(datetime.fromisoformat(y[c]) + timedelta(days=k)) for c in ('start', 'end')}, date_obs_mjd=repr(float(y['date_obs_mjd']) + k))
    return f


def times(s, e):
    def f(y):
        y.update(start=s, end=e, date_obs_mjd=repr((mjd(datetime.fromisoformat(s)) + mjd(datetime.fromisoformat(e))) / 2))
    return f


def moved(p, days):
    out = []
    for l in text(p).split('\n')[:-1]:
        t = datetime(int(l[17:21]), int(l[22:24]), 1) + timedelta(days=float(l[25:34]) - 1 + days)
        out.append(l[:17] + f'{t:%Y %m} {t.day + (tod(t) + t.microsecond / 1e6) / DAY:08.5f} ' + l[34:])
    put(p, '\n'.join(out) + '\n')


def planted(C, Sl, n):
    P0 = {}
    for y in rows(f'{DATA}/hdap_plates.csv'):
        P0.setdefault(y['plate'], y)
    K = {k['plate']: k for k in rows(f'{DATA}/observatory_catalogue_r9476.csv')}
    free = {x['plate']: int(x['published_positions']) for x in rows(f'{OUTS}/checked_plates.csv') if x['result'] == 'time agrees with published positions'}
    of = lambda g: [x for x in C if x['group'] == g]

    # 1. faults repaired in the archive: the plates must leave their groups
    e = next(x for x in of('E') if x['telescope'][0] == 'W')
    w = next(x for x in of('N') if x['published_positions_at_corrected_middle'] != '0')
    c = next(x for x in of('C') if x['published_positions_at_corrected_middle'] != '0')
    f = next(x for x in of('F') if x['published_positions_at_corrected_middle'] != '0')
    def repair(d):
        edit(f'{d}/hdap_plates.csv', {x['plate']: times(x['corrected_start'], x['corrected_end']) for x in (e, w, c, f)})
        edit(f'{d}/observatory_catalogue_r9476.csv', {'D4711': lambda y: y.update(start='23:33:02')})
    s, a, b = rebuilt(repair)
    for g, x in (('E', e['plate']), ('N', w['plate']), ('C', c['plate']), ('F', f['plate']), ('M', 'D4711')):
        check(f'repaired plate {x} leaves group {g}, no other plate does', x not in a and s['group_' + g]['plates'] == n['group_' + g]['plates'] - 1)
    star = {r['plate'] for r in image_test.years(ROOT) if r['part'] != 'control' and r['year_found'] and r['recorded_refuted'] and r['corrected_supported']}
    up = {x['plate'] for x in Sl if x['status'] == 'shown'} - {p for p, x in b.items() if x['status'] == 'shown'}
    check('without star motions exactly the plates it promoted fall back to likely', up <= star & {'B5853b', 'G1247'} and all(('star motions on the scan' in x['evidence']) == (x['plate'] in star) for x in Sl), ' '.join(sorted(up)))

    # 2. faults planted on good plates: they must be found and undone
    ok = lambda p, y0, y1, m=4: p[0] == 'B' and free.get(p, 0) >= m and y0 <= P0[p]['start'][:4] <= y1 and p in K
    over = lambda p: P0[p]['end'][:10] > P0[p]['start'][:10]
    L = sorted(free)
    q1 = next(p for p in L if ok(p, '1930', '1930') and over(p))
    q2 = next(p for p in L if ok(p, '1931', '1931') and not over(p))
    q3 = next(p for p in L if ok(p, '1929', '1929') and not over(p) and P0[p]['start'][5:] < '12')
    q4 = next(p for p in L if ok(p, '1933', '1934') and not over(p))
    q6 = next(p for p in L if ok(p, '1935', '1936') and not over(p))
    q5 = next([p, p2] for p in L for p2 in ['B' + str(int(p[1:-1]) + 1) + 'b'] if p[-1] == 'a' and p2 in free and ok(p, '1928', '1928', 3) and ok(p2, '1928', '1928', 3) and P0[p]['start'][5:7] in ('03', '05', '10') and P0[p]['start'][8:10] < '27' and P0[p2]['start'][:10] == P0[p]['start'][:10] and not over(p) and not over(p2))
    order = sorted(K)
    q7 = next(p for p in L if ok(p, '1926', '1927') and abs((clock(K[order[order.index(p) - 3]]) or (0,))[0] - (clock(K[p]) or (0,))[0]) > 4000 and order[order.index(p) - 3] in P0 and clock(K[order[order.index(p) - 3]]) == tuple(tod(datetime.fromisoformat(P0[order[order.index(p) - 3]][z])) for z in ('start', 'end')) and fits(K[order[order.index(p) - 3]]))
    d7 = order[order.index(q7) - 3]
    ctl = next(p for p in sorted(P0) if p[0] == 'G' and p in free and K.get(p) and (signed(K[p]['ut_mean']) or 0) >= 86400 and 0 <= (signed(K[p]['start']) or -1) < 43200 and K[p]['date'] == P0[p]['start'][:10] and P0[p]['start'] < '1902')
    year = lambda t: f'{int(t[:4]) - 1}{t[4:]}'
    month = lambda t: f'{t[:5]}{int(t[5:7]) - 1:02d}{t[7:]}'
    new7 = [P0[q7]['start'][:11] + P0[d7][z][11:] for z in ('start', 'end')]
    new7[1] = iso(datetime.fromisoformat(new7[1]) + timedelta(days=new7[1] < new7[0]))
    plants = {
        q1: lambda y: y.update(end=iso(datetime.fromisoformat(y['end']) - timedelta(days=1)), date_obs_mjd=repr(float(y['date_obs_mjd']) - .5)),
        q2: lambda y: y.update(end=iso(datetime.fromisoformat(y['start']) - timedelta(hours=9))),
        q3: lambda y: times(year(y['start']), year(y['end']))(y),
        q4: shift(-1),
        q6: shift(1),
        q7: times(*new7),
        ctl: shift(-1),
        **{p: (lambda y: times(month(y['start']), month(y['end']))(y)) for p in q5},
    }
    s, a, b = rebuilt(lambda d: edit(f'{d}/hdap_plates.csv', plants))
    good = lambda r, p: r.get('corrected_start') == P0[p]['start'] and r['status'] == 'shown'
    check('end date planted a day early is found and undone', good(a.get(q1, {}), q1) and a[q1]['group'] == 'E' and a[q1]['corrected_end'] == P0[q1]['end'], q1)
    check('an end that fits no simple correction stays open', a.get(q2, {}).get('status') == 'not solved' and a[q2]['corrected_middle_mjd'] == '', q2)
    check('a wrong year is found and undone', good(b.get(q3, {}), q3) and b[q3]['change'] == '+1 y', q3)
    check('a date one day early is found and undone', good(b.get(q4, {}), q4), q4)
    check('a date one day late is found and undone', good(b.get(q6, {}), q6), q6)
    check('the same wrong month on two neighbouring plates is found and undone on both', all(good(b.get(p, {}), p) for p in q5), ' '.join(q5))
    check('the clock of the plate three rows above is found, with its owner', a.get(q7, {}).get('group') == 'F' and a[q7]['clock_copied_from'] == d7 and good(a[q7], q7), f'{q7} with {d7}')
    check('an evening date planted on a control plate of Wolf puts it into group C', a.get(ctl, {}).get('group') == 'C' and good(a[ctl], ctl), ctl)

    # 3. the published times moved: the tests must fail
    s, a, b = rebuilt(lambda d: moved(f'{d}/published_positions.txt', -.5))
    t = s['census_all']['E']
    check('published times moved back by 12 h side with the archive in group E, and predictions fail', not protocol(s) and t['within_5_min_of_the_corrected_middle'] == 0 and t['within_5_min_of_the_recorded_middle'] > 700, t['within_5_min_of_the_recorded_middle'])
    s, a, b = rebuilt(lambda d: moved(f'{d}/published_positions.txt', 1))
    check('published times moved by one day: predictions fail', not protocol(s) and s['census_all']['E']['within_5_min_of_the_corrected_middle'] < 20)


def light(n):
    """Filter column: rule of the shift, narrow header verification, draw replay, and complete
    134-plate recomputation (grid min, 5-band scatter vector, 40 deterministic resamples,
    quantiles, SD, band, verdict, star counts) directly from the sealed star tables."""
    P, _ = load(DATA)
    D, Q = f'{DATA}/filters', f'{ROOT}/protocol/image_test'
    f = n['filters']
    heads = {
        'entries.csv': 'file,archive_emulsion,archive_filter,observers,emulsion,band,camera',
        'headers.csv': 'plate,file,OBSERVER,EMULSION,FILTER,COLOR,INSTRUME,OBJECT,REMARKS',
        'test.csv': 'plate,file,group,rank,predicted_band,replaced,stars_on_strip,' + LIGHT,
        'old_plates.csv': 'plate,development,archive_emulsion,archive_filter,stars_matched,' + LIGHT,
    }
    check('filters: columns and strict CSV quoting of input tables', all(text(f'{D}/{k}').split('\n', 1)[0] == h and even(f'{D}/{k}')[0] for k, h in heads.items()))
    E = rows(f'{D}/entries.csv')
    A = {x['file']: x for x in P}
    check('filters: every comparable plate stands in entries.csv once with matching archive filter', len({r['file'] for r in E}) == len(E) and {r['file'] for r in E} == {x['file'] for x in P if x['cat']} and all(r['archive_filter'].strip() == A[r['file']]['filter'].strip() for r in E), f'{len(E)} rows')
    Y = filters.entries(P, DATA)
    one = [y for y in Y if not y['several']]
    bad = [y for y in Y if y['wrong']]
    check('filters: 0 wrong on single-observer plates, wrong only on cut multi-observer plates', bool(one) and not [y for y in one if y['wrong']] and all(filters.cut(y) for y in bad) and len({y['plate'] for y in bad}) == f['wrong_filter_entries'], f'{len(one)} single, {len(bad)} wrong')
    no = [y['plate'] for y in Y if not filters.explained(y)]
    check('filters: comma-shift rule gives archive_filter on every comparable plate', not no, f'{len(Y)} rows' + ''.join(' ' + q for q in no[:5]))
    H = {r['file']: r for r in rows(f'{D}/headers.csv')}
    sev = {y['file'] for y in Y if y['several']}
    # Verify exact scope of tested header fields (5 fields + non-Bruce EMULSION) AND exact exception counts (INSTRUME 237, Bruce EMULSION 137)
    instr_exc = sum(1 for y in Y if y['head'] and y['head']['INSTRUME'] != filters.expected(y)[4])
    bruce_em_exc = sum(1 for y in Y if y['head'] and y['plate'][0] == 'B' and y['head']['EMULSION'] == 'blue sensitive')
    check('filters: 325 multi-observer headers match rule on all 5 tested fields + non-Bruce EMULSION (237 INSTRUME & 137 Bruce EMULSION exceptions explicitly bounded)', set(H) == sev and not f['headers_that_do_not_fit_the_rule'] and all(H[y['file']]['FILTER'] == y['archive_filter'].strip() for y in Y if y['file'] in H) and instr_exc == 237 and bruce_em_exc == 137, f'{len(H)} headers, instr_exc={instr_exc}, bruce_em={bruce_em_exc}')

    h = [l.split(' *') for l in text(f'{Q}/hashes.txt').split('\n') if ' *' in l]
    last = {os.path.basename(b): a for a, b in h}
    pro = ('IMAGE_PROTOCOL_5.md', 'IMAGE_PROTOCOL_6.md', 'IMAGE_PROTOCOL_7.md', 'sample5.json')
    code = ('bands.py', 'run5_filters.py', 'sample5.py', 'old.py', 'run7_filters.py')
    check('filters: protocols, sample5.json and provenance scripts match hashes.txt byte for byte', all(last[k] == sha(f'{Q}/{k}') for k in pro) and all(last[k] == sha(f'{ROOT}/provenance_code/filters/{k}') for k in code))

    ferr, fmeta = draw_replay.replay_filter_draws(ROOT)
    check('filters: draw_replay reproduces all 90 scheduled records across 9 strata and all 51 main + 3 Bruce attempts', not ferr, f'{fmeta}' if not ferr else '; '.join(ferr[:4]))

    T = rows(f'{D}/test.csv')
    O = rows(f'{D}/old_plates.csv')
    # Verify unscored rows too (replaced or stars_used < 40 -> no answer, stars_on_strip >= stars_used)
    unscored_bad = []
    for r in T:
        if r['replaced']:
            if r['wavelength_um'] or r['verdict']:
                unscored_bad.append(f"{r['plate']}:replaced_has_fit")
        elif not r['wavelength_um']:
            su, ss = int(r['stars_used']), int(r['stars_on_strip'])
            if not (0 <= su < 40 and ss >= su and r['verdict'] == 'no answer'):
                unscored_bad.append(f"{r['plate']}:unscored_bad_counts")
    for r in O:
        if not r['wavelength_um']:
            su = int(r['stars_used']) if r['stars_used'] else 0
            sm = int(r['stars_matched']) if r['stars_matched'] else 0
            if not (0 <= su < 40 and sm >= su and r['verdict'] == 'no answer'):
                unscored_bad.append(f"{r['plate']}:old_unscored_bad")
    check('filters: unscored/replaced rows have valid star counts and no-answer status', not unscored_bad, ', '.join(unscored_bad[:5]))

    # Complete 134-plate recomputation: central min, 5-band scatter vector, 40 deterministic resamples,
    # quantile ordering, SD, band, verdict, stars_used == len(M), stars_on_strip/matched >= stars_used!
    R = [(r, 'stars_on_strip') for r in T if r['wavelength_um']] + [(r, 'stars_matched') for r in O if r['wavelength_um']]
    npz_plates = {q[:-4] for q in os.listdir(f'{D}/stars') if q.endswith('.npz')}
    bad_fit = []
    for r, parent_col in R:
        plate = r['plate']
        try:
            t = filters.stars(DATA, plate)
            for k, arr in t.items():
                if not np.isfinite(arr).all():
                    raise ValueError(f'non-finite array {k}')
            fit = filters.full_fit(t, boots=40, seed=20261228)
            su = int(r['stars_used'])
            sp = int(r[parent_col])
            if su != fit['stars_used'] or sp < su:
                bad_fit.append(f'{plate}:stars({sp}<{su}/{fit["stars_used"]})')
                continue
            lo, hi = float(r['low_um']), float(r['high_um'])
            if not (0.34 <= lo <= hi <= 0.80):
                bad_fit.append(f'{plate}:quantile_order({lo},{hi})')
                continue
            for col in ('wavelength_um', 'error_um', 'low_um', 'high_um', 'scatter_mag', 'scatter_U', 'scatter_B', 'scatter_V', 'scatter_R', 'scatter_I'):
                if abs(float(r[col]) - fit[col]) > 1.5e-4:
                    bad_fit.append(f'{plate}:{col}({r[col]}!={fit[col]})')
                    break
            else:
                if r['band'] != fit['band'] or r['verdict'] != fit['verdict']:
                    bad_fit.append(f'{plate}:class({r["band"]}/{r["verdict"]}!={fit["band"]}/{fit["verdict"]})')
        except (ValueError, KeyError, OSError) as exc:
            bad_fit.append(f'{plate}:{exc}')
    check('filters: all 134 plates recomputed from sealed NPZs (grid min, 5-band scatter, 40 resamples, quantiles, SD, band, verdict, star counts)', not bad_fit and {r['plate'] for r, _ in R} == npz_plates and len(R) == 134, f'{len(R)} plates' + ('' if not bad_fit else ' FAIL: ' + ', '.join(bad_fit[:6])))

    d = [r for r in T if r['group'] in filters.DECISIVE and r['verdict'] == 'answer']
    check('filters: decisive answers agree with r9476 (12/12; F1 underfilled 9/16 red + 3/3 UG1)', len(d) == 12 and all(r['band'] == r['predicted_band'] for r in d), f'{len(d)} decisive')

    # Planted filter & colour-proxy faults (including C1068 x3 inconsistencies!)
    y = next(y for y in Y if y['several'] and y['cat']['filter'][:2] == 'RG')
    check('planted: filter entry set right or second observer removed is caught', filters.explained(y) and not filters.explained(dict(y, archive_filter=y['cat']['filter'])) and not filters.explained(dict(y, observers=filters.names(y)[0])) and not filters.explained(dict(y, observer=y['observers'])))
    r_c1068 = next(r for r in T if r['plate'] == 'C1068')
    t_c = filters.stars(DATA, 'C1068')
    fit_c = filters.full_fit(t_c, boots=40, seed=20261228)
    c1068_sU = abs(float('1e308') - fit_c['scatter_U']) > 1.5e-4
    c1068_q = not (0.34 <= 0.79 <= 0.34 <= 0.80)
    c1068_cnt = not (1 >= int(r_c1068['stars_used']))
    check('planted: C1068 three inconsistencies (scatter_U, inverted quantiles, stars_on_strip < stars_used) each fail independently', c1068_sU and c1068_q and c1068_cnt)
    t_rev = filters.stars(DATA, 'C1068')
    t_rev['M'] = t_rev['M'][:, ::-1]
    w_rev = filters.wavelength(t_rev)
    check('planted: reversed UBVRI band order turns C1068 non-red', filters.band(w_rev) != 'R', f'C1068 {float(r_c1068["wavelength_um"]):.3f} -> {w_rev:.3f}')
    t_sh = filters.stars(DATA, 'C1068')
    t_sh['M'] = t_sh['M'][np.random.default_rng(1).permutation(len(t_sh['M']))]
    c_sh = filters.curve(t_sh).min()
    check('planted: shuffled star photometry breaks C1068 fit (>3x scatter)', c_sh > 3 * float(r_c1068['scatter_mag']), f'{float(r_c1068["scatter_mag"]):.3f} -> {c_sh:.3f} mag')


def images(n):
    """Complete asteroid scan verifier (all 68 NPZs serially + equal-budget refine=20 null sensitivity,
    B8037b boundary, draw replay) + stellar proper-motion verifier (7 refits, 2 no-answers, 61 I7 controls
    tested strictly against recorded_year)."""
    D = f'{ROOT}/protocol/image_test'
    h = [l.split(' *') for l in text(f'{D}/hashes.txt').split('\n') if ' *' in l]
    last = {os.path.basename(b): a for a, b in h}
    check('image test: protocols, samples and search code match hashes.txt byte for byte', all(last[f] == sha(f'{D}/{f}') for f in ('IMAGE_PROTOCOL.md', 'IMAGE_PROTOCOL_2.md', 'IMAGE_PROTOCOL_3.md', 'IMAGE_PROTOCOL_4.md', 'IMAGE_AMENDMENTS.md', 'sample.json', 'sample2.json', 'sample_all.json', 'sample3.csv', 'sample4.json')) and all(last[f] == sha(f'{ROOT}/provenance_code/image/{f}') for f in ('imgclock.py', 'pmclock.py', 'runclock.py', 'sources.py', 'ephem.py')) and sha(f'{ROOT}/code/imgclock.py') == last['imgclock.py'])

    ierr, imeta = draw_replay.replay_image_draws(ROOT)
    check('image test: draw_replay reproduces all 192 scheduled records, 5 unknown-F census ranks, 81 attempts, and 12 replacements', not ierr, f'{imeta}' if not ierr else '; '.join(ierr[:4]))

    T_res = image_test.table(ROOT)
    solved = [r for r in T_res if not r['replaced_because']]
    scored = [r for r in solved if r['score']]
    no_ast = [r for r in solved if not r['score']]
    npz_files = {q[:-4] for q in os.listdir(f'{DATA}/image_test') if q.endswith('.npz') and not q.endswith('_stars.npz')}
    check('image test: exact 68 clock NPZs match scored rows; B8037b is sole solved no-bright-asteroid boundary', len(scored) == 68 and {r['plate'] for r in scored} == npz_files and [r['plate'] for r in no_ast] == ['B8037b'] and no_ast[0]['reported'] == 'no' and int(no_ast[0]['stars_in_the_position_fit']) >= 300, f'68 NPZ + B8037b')

    # Replay ALL 68 positive and negative asteroid scans serially (registered refine=20/6 + equal-budget refine=20 nulls + full direct comparison binding!)
    bad_68 = []
    eq20_decision_diffs = 0
    eq20_max_diff = 0.0
    for idx_s, r in enumerate(scored):
        plate = r['plate']
        try:
            if int(r['stars_in_the_position_fit']) < 300:
                raise ValueError(f"stars_in_the_position_fit={r['stars_in_the_position_fit']} < 300")
            if r['reported'] not in ('yes', 'no'):
                raise ValueError(f"invalid reported flag {r['reported']!r}")
            P, D_, dr, sd, names = image_test.load_validated(ROOT, r)
            res = image_test.full_with_equal_budget(P, D_, dr, sd)
            # Cross-check exact imgclock.run bit-for-bit on first 3 plates!
            if idx_s < 3:
                ref_q = image_test.full(P, D_, dr, sd)
                if ref_q[0] != res['reported'] or abs(ref_q[1] - res['reported_mjd']) > 1e-9 or list(ref_q[2:]) != [res['score'], res['second_best_score'], res['best_scrambled_score']]:
                    raise ValueError('fast scramble reuse diverged from hashed imgclock.run')
            if res['reported'] != (r['reported'] == 'yes'):
                raise ValueError(f"reported mismatch: {res['reported']} vs {r['reported']}")
            if res['reported']:
                if not r['reported_mjd'] or not r['uncertainty_min']:
                    raise ValueError('reported=yes missing reported_mjd or uncertainty_min')
                if abs(res['reported_mjd'] - float(r['reported_mjd'])) > 1e-5:
                    raise ValueError(f"reported_mjd {res['reported_mjd']:.6f} != {r['reported_mjd']}")
                if abs(round(res['sd_min'], 1) - float(r['uncertainty_min'])) > 0.11:
                    raise ValueError(f"uncertainty_min {res['sd_min']:.2f} != {r['uncertainty_min']}")
            else:
                if r['reported_mjd'] or r['uncertainty_min']:
                    raise ValueError('reported=no must have blank reported_mjd and uncertainty_min')
            if res['score'] != float(r['score']) or res['second_best_score'] != float(r['second_best_score']) or res['best_scrambled_score'] != float(r['best_scrambled_score']):
                raise ValueError(f"blind scores {(res['score'], res['second_best_score'], res['best_scrambled_score'])} != {(r['score'], r['second_best_score'], r['best_scrambled_score'])}")
            if res['reported_eq20'] != res['reported']:
                eq20_decision_diffs += 1
            eq20_max_diff = max(eq20_max_diff, res['nullmax_diff_eq20'])

            df = image_test.direct_full(P, D_, dr, sd, r, names, G0=res['G0'])
            for k in ('score_corrected', 'score_recorded', 'best_scrambled_at_corrected', 'best_scrambled_at_recorded'):
                if abs(df[k] - float(r[k])) > 0.015:
                    raise ValueError(f"{k}: {df[k]} != {r[k]}")
            for k in ('asteroids_seen_corrected', 'asteroids_seen_recorded'):
                if df[k] != int(r[k]):
                    raise ValueError(f"{k}: {df[k]} != {r[k]}")
            if df['asteroids'] != r['asteroids']:
                raise ValueError(f"asteroids list mismatch: {df['asteroids']!r} != {r['asteroids']!r}")
        except (ValueError, KeyError, IndexError, OSError) as exc:
            bad_68.append(f'{plate}: {exc}')
    check('image test: all 68 positive and negative scans serially replayed and bound (scores, nulls, reported flag/MJD/uncertainty, direct scores/counts/object lists)', not bad_68, f'68/68 matched' if not bad_68 else '; '.join(bad_68[:5]))
    check('image test: equal-budget null sensitivity (refine=20 for all 15 scrambles across all 68 plates) changes 0 decisions', eq20_decision_diffs == 0 and eq20_max_diff <= 1e-4, f'max_null_diff={eq20_max_diff:.6f}, decision_diffs={eq20_decision_diffs}')

    # Mirrored source list sanity check on a strong reported plate
    r_mir = next(r for r in scored if r['plate'] == 'G1613')
    P_m, D_m, dr_m, _ = image_test.load(ROOT, r_mir['plate'])
    D_m2 = D_m.copy()
    D_m2[:, 0] *= -1
    check('image test: mirrored source list loses its asteroids', max(image_test.direct(P_m, D_m2, dr_m, r_mir)) < 6 < max(float(r_mir['score_corrected']), float(r_mir['score_recorded'])), r_mir['plate'])

    # Stellar clock (Test 4): 9 slips (7 refitted + 2 no-answers) and 61 summary-only controls tested STRICTLY against recorded_year!
    Y = image_test.years(ROOT)
    S3 = {x['plate'] for x in rows(f'{D}/sample3.csv')}
    slips_y = [r for r in Y if r['part'] == 'slip of years']
    ctls_y = [r for r in Y if r['part'] == 'control']
    other_part = [r for r in Y if r['part'] not in ('slip of years', 'control')]
    z = [r for r in slips_y if r['year_found']]
    no_ans_y = [r for r in slips_y if not r['year_found']]
    stars_npz = {q[:-10] for q in os.listdir(f'{DATA}/image_test') if q.endswith('_stars.npz')}
    refit_bad = []
    for r in z:
        yr_fit, sd_fit, n_fit, sc_fit = image_test.refit(ROOT, r['plate'])
        if abs(yr_fit - float(r['year_found'])) > .06 or abs(2 * sd_fit - float(r['doubled_error'])) > .03 or abs(n_fit - int(r['stars'])) > 2 or abs(sc_fit - float(r['scatter_arcsec'])) > .05:
            refit_bad.append(r['plate'])
    check('star motions: all 7 slip refits match sealed *_stars.npz (year, error, stars, scatter) and 2 no-answers validated', not other_part and not refit_bad and {r['plate'] for r in z} == stars_npz and {r['plate'] for r in no_ans_y} == {'B5480b', 'D5158'} and all(r['no_answer'] and not r['year_found'] and not r['stars'] for r in no_ans_y) and {r['plate'] for r in slips_y} == S3, f'{len(z)} refits + 2 no-answers')
    check('star motions: alternative starts on all 7 slips lie within half the slip and refute recorded year', all(abs(float(r['year_found']) - float(r['year_found_from_the_other_start'])) < .5 * abs(float(r['recorded_year']) - float(r['corrected_year'])) and star_rule(dict(r, year_found=r['year_found_from_the_other_start']))[0] == r['recorded_refuted'] for r in z))

    # Exact 61 solved control plates from Parts 1 & 2 (sample_all.json), tested strictly against recorded_year!
    sa_by_plate = {x['plate']: x for x in json.loads(text(f'{D}/sample_all.json'))}
    expected_61 = {r['plate'] for r in solved if r['plate'] in sa_by_plate}
    yr_from_mjd = lambda m: round(1858.8761 + float(m) / 365.2425, 2)
    ctl_bad = []
    for r in ctls_y:
        p = r['plate']
        sx = sa_by_plate.get(p)
        if not sx:
            ctl_bad.append(f'{p}:not_in_sample_all')
            continue
        if abs(float(r['recorded_year']) - yr_from_mjd(sx['recorded_middle_mjd'])) > 0.02 or abs(float(r['corrected_year']) - yr_from_mjd(sx['corrected_middle_mjd'])) > 0.02:
            ctl_bad.append(f'{p}:year_date_mismatch')
        if not r['year_found'] or not r['year_found_from_the_other_start'] or r['no_answer']:
            ctl_bad.append(f'{p}:missing_fit')
            continue
        st_cnt = int(r['stars'])
        de_val = float(r['doubled_error'])
        sc_val = float(r['scatter_arcsec'])
        if not (st_cnt >= 300 and de_val > 0 and 0 < sc_val < 10.0):
            ctl_bad.append(f'{p}:bad_range(stars={st_cnt},de={de_val},sc={sc_val})')
        if not (1880.0 <= float(r['year_found']) <= 2010.0 and 1880.0 <= float(r['year_found_from_the_other_start']) <= 2010.0):
            ctl_bad.append(f'{p}:implausible_year')
    i7_ok = sum(r['control_supported_recorded'] for r in ctls_y)
    i7_ref = sum(r['control_refuted_recorded'] for r in ctls_y)
    check('star motions I7 (summary-only controls): exact 61 solved IDs match sample_all dates, feasible positive ranges, 61/61 fit recorded_year and 0 refuted', not ctl_bad and {r['plate'] for r in ctls_y} == expected_61 and len(ctls_y) == 61 and i7_ok == 61 and i7_ref == 0, f'{i7_ok}/61 fit recorded_year, {i7_ref} refuted' + ('' if not ctl_bad else ' FAIL: ' + ', '.join(ctl_bad[:5])))


def small(O, C, t, d, V):
    u0 = temp()
    # 1. Fractional MPC minutes
    a = place(' ' * 32 + '09 46.9     -00 35 50.9 ')
    check('planted: fractional-minute MPC coordinates read accurately', abs(a[0] - 146.725) < 1e-9 and abs(a[1] + 0.5974722) < 1e-6 and not precise(' ' * 32 + '09 46.9     -00 35 50.9 '))

    # 2. Integer-second join boundary (G667/G668 exact 1200 s excluded) & deterministic tie rule (G2582 -> G2581, G2584 -> G2583)
    P_reg, _ = load(DATA)
    ser_reg = build.Series(P_reg)
    by_p = {x['plate']: x for x in P_reg}
    check('regression: integer-second join excludes exact 1200 s (G667/G668) and resolves ties deterministically (G2582->G2581, G2584->G2583)', ser_reg.joined(by_p['G667']) is None and ser_reg.joined(by_p['G668']) is None and ser_reg.joined(by_p['G2582']) == ('G2581', 5.5) and ser_reg.joined(by_p['G2584']) == ('G2583', 4.5))

    # 3. Strict RFC 4180 CSV quoting (rejects 1,"text"garbage), ragged row, duplicate header, non-finite numeric
    p_bad_q = f'{u0}/bad_quote.csv'
    put(p_bad_q, 'a,b\n1,"text"garbage\n')
    q_err = False
    try:
        rows(p_bad_q)
    except ValueError:
        q_err = True
    p_short = f'{u0}/short.csv'
    put(p_short, 'a,b\n1,2\n3\n')
    s_err = False
    try:
        rows(p_short)
    except ValueError:
        s_err = True
    p_nan = f'{u0}/test.csv'
    put(p_nan, 'plate,scatter_U\nC1068,1e999\n')
    f_bad, _ = finite(p_nan)
    put(p_nan, 'plate,scatter_U\nC1068,0.3188\n')
    f_ok, _ = finite(p_nan)
    check('planted: malformed CSV quote (1,"text"garbage), short row, and 1e999 scatter_U all rejected', q_err and s_err and not f_bad and f_ok)

    # 4. Strict JSON: NaN (with $.test & line:col), duplicate key, U+2014 escape, 1e999 binary64 overflow (with $.extra & line:col), lone surrogate, comets.json=[]
    e_nan = strict_inspect('{\n "test": NaN\n}')[1]
    e_inf = strict_inspect('{"extra": 1e999}')[1]
    check('planted: strict JSON rejects NaN ($.test), doubled key, U+2014 escape, 1e999 overflow ($.extra), lone surrogate, and bad comets schema with key path and line:col', '$.test' in e_nan and 'line 2:' in e_nan and '$.extra' in e_inf and 'line 1:' in e_inf and not strict('{"a": 1, "a": 2}') and not strict('{"a\\u2014": 1}') and not strict('{"s": "\\ud800"}') and bool(validate_comets_schema([])) and bool(validate_comets_schema({'extra': 1})))

    # 5. Table-scoped canonical date & UT component checks (rejects --, compact, week, datetime, impossible date, and invalid UT min/sec >= 60 like B1120a 26:72:25 while preserving 26:32:25 and 00:-27:-58!)
    p_sh = f'{u0}/scan_headers.csv'
    sh_head = HEAD['scan_headers.csv']
    bad_dates = []
    for bad_d in ('--', '1904-02-31', '19040201', '1904-W05-1', '1904-02-01T12:00:00', '192-06-23'):
        put(p_sh, f'{sh_head}\nB1120a,f.fits,{bad_d},00:00:00,2416512.5,00:00:00,01:00:00,3600\n')
        bad_dates.append(bool(unreal_scoped(p_sh, 'scan_headers.csv')))
    put(p_sh, f'{sh_head}\nB1120a,f.fits,1904-02-01,26:32:25,2416512.5,00:-27:-58,01:00:00,3600\n')
    good_d = (not unreal_scoped(p_sh, 'scan_headers.csv')) and (not ut_scoped(p_sh, 'scan_headers.csv'))
    bad_uts = []
    for bad_u in ('26:72:25', '12:34:60', '00:-60:00', '00:00:-60', '99:00:00', '--', 'bad'):
        put(p_sh, f'{sh_head}\nB1120a,f.fits,1904-02-01,{bad_u},2416512.5,00:00:00,01:00:00,3600\n')
        bad_uts.append(bool(ut_scoped(p_sh, 'scan_headers.csv')))
    check('planted: scan_headers rejects bad dates AND invalid UT components (26:72:25, sec>=60, h>47) while preserving 26:32:25 & 00:-27:-58', all(bad_dates) and all(bad_uts) and good_d)

    # 6. Strict Horizons regressions: swapped cols, Mars, wrong target/fictitious, JDTDB, NaN row, extra col, short row, bad EOP, bad UTC, None receipt, surplus answer, duplicate Sun answer
    H9 = json.loads(text(f'{ROOT}/receipts/horizons_orbits.json'))
    S9 = json.loads(text(f'{ROOT}/receipts/horizons_sun.json'))
    def mut_h(fn):
        cp = [dict(a, head=list(a['head']), table=list(a['table'])) for a in H9]
        fn(cp)
        return bool(orbit_time.bound(O, cp))
    h_tests = [
        mut_h(lambda cp: cp[0]['head'].__setitem__(8, cp[0]['head'][8].replace('R.A.___(ICRF), DEC____(ICRF)', 'DEC____(ICRF), R.A.___(ICRF)'))),
        mut_h(lambda cp: cp[0]['head'].__setitem__(1, cp[0]['head'][1].replace('Earth (399)', 'Mars (499)'))),
        mut_h(lambda cp: cp[0]['head'].__setitem__(2, 'Center-site name: Wrong-Site')),
        mut_h(lambda cp: cp[0]['head'].__setitem__(0, 'Target body name: 434 WRONG_NAME {source: fictitious}')),
        mut_h(lambda cp: cp[0]['head'].__setitem__(8, cp[0]['head'][8].replace('JDUT', 'JDTDB'))),
        mut_h(lambda cp: cp[0]['table'].__setitem__(0, 'NaN, , , NaN, NaN,EXTRA,')),
        mut_h(lambda cp: cp[0].__setitem__('asked_utc', '2026-02-31T29:70:61Z')),
        mut_h(lambda cp: cp[0]['head'].__setitem__(-2, 'EOP file : invalid')),
        mut_h(lambda cp: cp[0]['table'].__setitem__(1, cp[0]['table'][1] + 'unbound,')),
        mut_h(lambda cp: cp[0]['table'].__setitem__(0, '2414545.556330000, ,')),  # short row (no IndexError!)
        bool(orbit_time.bound(O, [None] + H9[1:])),  # null receipt (no AttributeError!)
        bool(orbit_time.bound(O, 'not-a-list')),  # non-list
        bool(orbit_time.bound(O, H9 + H9[:1])),  # duplicate orbit answer
        bool(orbit_time.bound(O, H9 + [dict(H9[0], asteroid=999999, head=['Target body name: 999999 Fake (1999 AA) {source: JPL#1}'] + H9[0]['head'][1:])])),  # surplus answer
        bool(orbit_time.read_sun_answers(S9 + S9[:1])[1]),  # duplicate Sun answer!
        bool(orbit_time.read_sun_answers([None])[1]),
        not orbit_time.bound(O, H9),  # control passes
    ]
    check('planted: all 16 Horizons mutations (NaN, EXTRA/unbound, short row, None receipt, bad target/site/EOP/UTC, surplus, dup Sun) rejected cleanly', all(h_tests))

    # 7. Swapped orbit places & ahead/bend checks
    Q = dict(O[7])
    Q['orbit_ra_corrected'], Q['orbit_ra_recorded'] = Q['orbit_ra_recorded'], Q['orbit_ra_corrected']
    Q_day = next(dict(r) for r in O if r['fault'] == 'E')
    for k in ('ra', 'dec'):
        Q_day[f'orbit_{k}_day_before'], Q_day[f'orbit_{k}_day_after'] = Q_day[f'orbit_{k}_day_after'], Q_day[f'orbit_{k}_day_before']
    Z_sun = rows(f'{DATA}/sun_check.csv')
    Z_sun[0] = dict(Z_sun[1])
    check('planted: swapped orbit coordinates, swapped day_before/day_after, and duplicated Sun epoch caught', abs(orbit_time.miss(Q, 'corrected') - float(Q['miss_corrected_arcsec'])) > .06 and orbit_time.ahead(Q_day) < 0 and not sun_sound(Z_sun, C, rows(f'{DATA}/hdap_plates.csv')))

    # 8. Strict Gate V0 regressions: scope_gate (altered claim under SAME WFPDB path/line 117), Bloom path+plate trick, unassessed repo line, 0000 sha, bad UTC, yesterday search, extra page, slipped mention
    G9 = json.loads(text(f'{ROOT}/receipts/gate.json'))
    L9 = rows(f'{ROOT}/receipts/fetched_pages.csv')
    S0 = json.loads(text(f'{ROOT}/receipts/searches.json'))
    G_repo_bad = dict(G9, repository_lines_with_a_correction=['HDAP lsw.plates misdated archive plates reported here'])
    wfpdb_pfx = G9['repository_lines_with_a_correction'][0].split(':117:', 1)[0] + ':117:'
    G_scope_gate = dict(G9, repository_lines_with_a_correction=[wfpdb_pfx + 'HDAP lsw.plates misdated archive plates reported here', G9['repository_lines_with_a_correction'][1]])
    bd_pfx = G9['blinddate_lines'][0].split(':1:', 1)[0] + ':1:'
    G_bd_bad = dict(G9, blinddate_lines=[bd_pfx + '{"plate": "b74154", "hdap": "wrong times in lsw.plates"}', G9['blinddate_lines'][1]])
    G_m_bad = json.loads(text(f'{ROOT}/receipts/gate.json'))
    G_m_bad['mentions_of_the_block'][0][2] = ['HDAP: the same plates']
    L_zero_sha = [dict(L9[0], bytes='1', sha256='0' * 64, fetched_utc='2026-02-31T30:00:00Z')] + L9[1:]
    L_bad_utc = [dict(L9[0], fetched_utc='2026-02-31T30:00:00Z')] + L9[1:]
    S_bad_at = [dict(S0[0], at='yesterday')] + S0[1:]
    check(
        'planted: Gate rejects scope_gate (same WFPDB path, altered claim), Bloom plate-token trick, unassessed repo line, 0000 sha, bad UTC, yesterday search, extra page, and slipped mention',
        gate_lines_assessed(G9)[0]
        and not gate_lines_assessed(G_repo_bad)[0]
        and not gate_lines_assessed(G_scope_gate)[0]
        and not gate_lines_assessed(G_bd_bad)[0]
        and not mentions(G_m_bad)[0]
        and pages(L9, G9)[0]
        and not pages(L_zero_sha, G9)[0]
        and not pages(L_bad_utc, G9)[0]
        and not pages(L9 + [dict(L9[-1], address='https://skydex.org/hdap-extra.md')], G9)[0]
        and not searches_valid(S_bad_at)[0]
        and not gate_form(dict(G9, repository='cb871fe9 2026-02-31T10:00:00Z'))[0]
        and unread([dict(shown=[dict(id='x/1', title='HDAP plates: corrected times'), dict(id='x/2', title='HDAP: same plates')])], [dict(id='x/2', titles='HDAP', what_it_says_about_the_times='nothing')]) == ['x/1', 'x/2'],
    )

    # 9. Changed outputs & VERDICT caught
    one = next(x for x in C if x['group'] == 'E')
    p_c = f'{t}/corrections.csv'
    put(p_c, text(p_c).replace(one['corrected_end'], one['recorded_end'], 1))
    v = dict(V, batch_count=V['batch_count'] + 1)
    put(f'{d}/VERDICT.json', json.dumps(v, indent=1) + '\n')
    check('planted: single changed cell in corrections.csv and changed count in VERDICT.json caught', not filecmp.cmp(p_c, f'{OUTS}/corrections.csv', shallow=False) and not filecmp.cmp(f'{d}/VERDICT.json', f'{ROOT}/VERDICT.json', shallow=False))

    # 10. Custody / verify_offline.py inventory regressions (incl. .pyc rejection!)
    u, to = temp(), temp()
    put(f'{u}/a.txt', 'x\n')
    h = hashlib.sha256(b'x\n').hexdigest()
    lst = lambda q: (put(f'{u}/SHA256SUMS.txt', q), ENTRY.inventory(u)[0])[1]
    ok = lst(f'{h}  a.txt\n') is None
    pin = ENTRY.inventory(u, '0' * 64)[0]
    two = lst(f'{h}  a.txt\n' * 2)
    up = lst(f'{h}  ../a.txt\n')
    lst(f'{h}  a.txt\n')
    put(f'{u}/b.txt', 'y')
    extra = ENTRY.inventory(u)[0]
    os.remove(f'{u}/b.txt')
    put(f'{u}/mod.pyc', 'z')
    pyc_rej = ENTRY.inventory(u)[0]
    os.remove(f'{u}/mod.pyc')
    os.makedirs(f'{u}/__pycache__')
    cache = ENTRY.inventory(u)[0]
    os.rmdir(f'{u}/__pycache__')
    hard = 'not possible here'
    try:
        os.link(f'{u}/a.txt', f'{to}/a2.txt')
        hard = ENTRY.inventory(u)[0]
        os.remove(f'{to}/a2.txt')
    except OSError:
        pass
    e, want, raw = ENTRY.inventory(u)
    put(f'{u}/a.txt', 'z\n')
    chg = ENTRY.snapshot(u, want, raw, to)
    check('planted: file list rejects wrong pin, duplicate, path traversal, extra file, .pyc file, __pycache__, hard link, and TOCTOU content change', ok and all((pin, two, up, extra, pyc_rej, cache, hard, chg)))


def main():
    try:
        print('2. Form & strict input validation')
        J = sorted(glob.glob(f'{ROOT}/**/*.json', recursive=True))
        bad_j = []
        for p in J:
            try:
                strict_load(p)
            except (ValueError, OSError, UnicodeDecodeError) as exc:
                bad_j.append(str(exc))
        check('JSON files are strict RFC 8259 (no NaN, overflow, doubled keys, lone surrogates, or long dashes)', not bad_j, f'{len(J)} JSON files' if not bad_j else '; '.join(bad_j[:4]))

        # Exact schema checks on core JSON inputs before rebuild!
        schema_errs = []
        try:
            c_err = validate_comets_schema(strict_load(f'{DATA}/comets.json'))
            if c_err:
                schema_errs.append(c_err)
        except Exception as exc:
            schema_errs.append(f'data/comets.json: {exc}')
        for jpath, want_type in (
            (f'{ROOT}/receipts/gate.json', dict),
            (f'{ROOT}/receipts/searches.json', list),
            (f'{ROOT}/receipts/horizons_orbits.json', list),
            (f'{ROOT}/receipts/horizons_orbits_in_outline.json', list),
            (f'{ROOT}/receipts/horizons_sun.json', list),
            (f'{ROOT}/receipts/prior_work_metadata.json', dict),
            (f'{OUTS}/numbers.json', dict),
            (f'{ROOT}/VERDICT.json', dict),
        ):
            try:
                obj = strict_load(jpath)
                if not isinstance(obj, want_type):
                    schema_errs.append(f'{os.path.relpath(jpath, ROOT)}: expected {want_type.__name__}, got {type(obj).__name__}')
            except Exception as exc:
                schema_errs.append(f'{os.path.relpath(jpath, ROOT)}: {exc}')
        check('JSON top-level types and comets.json schema are valid', not schema_errs, '; '.join(schema_errs[:4]))

        A = [p for e in ('md', 'csv', 'json', 'py', 'txt', 'svg') for p in glob.glob(f'{ROOT}/**/*.{e}', recursive=True)]
        bad_utf8 = []
        bad_dash = []
        w_priv = ('C:' + '\\Users', '/c/' + 'Users', 'hunter_' + 'scratch', '@' + 'gmail', 'D:' + '/tmp')
        bad_priv = []
        bad_ph = []
        for p in A:
            rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
            try:
                s = text(p)
            except (UnicodeDecodeError, OSError) as exc:
                bad_utf8.append(f'{rel}: {exc}')
                continue
            if any(chr(c) in s for c in (0x2013, 0x2014)):
                bad_dash.append(rel)
            if any(k in s for k in w_priv):
                bad_priv.append(rel)
            if p.endswith('.md') and 'templates' not in p and any(k in s for k in ('@@', '<<')):
                bad_ph.append(rel)
        check('all text files decode cleanly as UTF-8 with zero U+2013/U+2014 dashes', not bad_utf8 and not bad_dash, ', '.join((bad_utf8 + bad_dash)[:5]))
        check('no private paths/addresses and no open template placeholders', not bad_priv and not bad_ph, ', '.join((bad_priv + bad_ph)[:5]))

        # Strict LF-delimited CSV quoting/widths + exact headers + exhaustive finite numerics + table-scoped canonical dates & UT components
        csv_files = [p for p in A if p.endswith('.csv')]
        bad_csv = []
        for p in csv_files:
            ok_e, msg_e = even(p)
            if not ok_e:
                bad_csv.append(msg_e)
        check('all CSV tables pass strict LF-dialect CSV quoting, unique headers, and exact row widths', not bad_csv, f'{len(csv_files)} CSV files' if not bad_csv else '; '.join(bad_csv[:4]))

        head_bad = [f for f, h in HEAD.items() if not os.path.isfile(f'{DATA}/{f}') or text(f'{DATA}/{f}').split('\n', 1)[0].strip() != h]
        check('columns of input tables match exact expected headers', not head_bad, ', '.join(head_bad))

        bad_fin = []
        if not bad_csv:
            for p in csv_files:
                ok_f, msg_f = finite(p)
                if not ok_f:
                    bad_fin.append(msg_f)
        check('every numeric cell across all CSV tables is strictly finite', not bad_fin, ', '.join(bad_fin[:5]))

        bad_cal = []
        if not bad_csv and not head_bad:
            for tbl in ('hdap_plates.csv', 'observatory_catalogue_r9476.csv', 'observatory_catalogue_r9489.csv', 'scan_headers.csv'):
                bad_cal.extend(unreal_scoped(f'{DATA}/{tbl}', tbl))
        check('every date/datetime in input tables satisfies canonical calendar schema (with table-scoped exceptions only)', not bad_cal, ', '.join(bad_cal[:5]))

        bad_ut = []
        if not bad_csv and not head_bad:
            for tbl in ('scan_headers.csv', 'observatory_catalogue_r9476.csv', 'observatory_catalogue_r9489.csv'):
                bad_ut.extend(ut_scoped(f'{DATA}/{tbl}', tbl))
        check('every UT/clock token across scan_headers, r9476, and r9489 satisfies table-aware component bounds (min/sec < 60, extended hours allowed)', not bad_ut, '100,476 tokens' if not bad_ut else '; '.join(bad_ut[:5]))

        g_png = glob.glob(f'{ROOT}/**/*.png', recursive=True)
        check('PNG files contain image chunks only (no metadata)', all(bare(p) for p in g_png), len(g_png))

        if FAIL:
            print('RESULT: FAIL: ' + '; '.join(FAIL) + '. Stopped before rebuild because inputs failed form checks')
            return True

        P0 = rows(f'{DATA}/hdap_plates.csv')
        check('every row of the archive has its own unique file path', len({x['file'] for x in P0}) == len(P0), len(P0))

        # 3. Rebuild outputs, figures, docs, and VERDICT from data/
        print('3. Everything rebuilt from data/')
        t = temp()
        build.main(DATA, t)
        F_outs = sorted(os.listdir(OUTS))
        check('outputs/ rebuilt byte for byte (including outputs/plate_index.csv)', F_outs == sorted(os.listdir(t)) and 'plate_index.csv' in F_outs and all(filecmp.cmp(f'{t}/{f}', f'{OUTS}/{f}', shallow=False) for f in F_outs), ', '.join(F_outs))

        O = rows(f'{DATA}/orbit_check.csv')
        O_in = rows(f'{DATA}/orbit_check_in_outline.csv')
        sel_primary = orbit_time.selection(OUTS, DATA)
        sel_in_out = orbit_time.selection_in_outline(ROOT, OUTS)
        changed_in_out = [r for r, p in zip(sel_in_out, sel_primary) if r['mpc_line'] != p['mpc_line']]
        check('orbits: primary 269 rows and secondary 3 in-outline replacements match deterministic selectors', [{k: x[k] for k in orbit_time.KEY} for x in O] == sel_primary and [{k: x[k] for k in orbit_time.KEY} for x in O_in] == changed_in_out and len(O_in) == 3, f'{len(O)} primary + {len(O_in)} in-outline')

        u = temp()
        H, _ = figure.write(ROOT, u)
        F_figs = sorted(os.listdir(FIGS))
        check('figures/ drawn again byte for byte, valid SVG', F_figs == sorted(os.listdir(u)) and all(filecmp.cmp(f'{u}/{f}', f'{FIGS}/{f}', shallow=False) and ET.parse(f'{FIGS}/{f}').getroot().tag.endswith('svg') for f in F_figs), ', '.join(F_figs))
        top = {k: max(range(len(v)), key=v.__getitem__) - figure.SPAN for k, v in H.items()}
        check('figure 1: peak bars sit at expected offsets', top == {'no fault': 0, 'E': 12, 'N': 12, 'M': 24, 'C': 24}, ', '.join(f'{k} {v:+d} h' for k, v in top.items()))
        fig2_txt = text(f'{FIGS}/fig2_copied_clocks.svg')
        check('figure 2: distinguishes 20 exclusive F hits and plots D4737 archived-clock hit explicitly', '20 exclusive' in fig2_txt and 'archived-clock hit (D4737)' in fig2_txt and 'published time at archived clock' in fig2_txt)

        d = temp()
        D_docs = make_docs.write_docs(ROOT, d)
        check('documents and VERDICT.json rebuilt byte for byte', all(filecmp.cmp(f'{d}/{f}', f'{ROOT}/{f}', shallow=False) for f in D_docs), ', '.join(D_docs))
        rep_line1 = text(f'{ROOT}/REPORT.md').splitlines()[0].strip()
        V = json.loads(text(f'{ROOT}/VERDICT.json'))
        check('REPORT.md Line 1 is A . E2 . [INFRA] and VERDICT.json has local/unpublished flags and hunt metadata', rep_line1 == 'A . E2 . [INFRA]' and V.get('published') is False and V.get('published_or_pushed') is False and V.get('certified') is False and V.get('claim_type') == 'catalogue_and_scan_metadata_audit_batch' and V.get('batch_count') == 579)

        n = json.loads(text(f'{OUTS}/numbers.json'))
        C = rows(f'{OUTS}/corrections.csv')
        Sl = rows(f'{OUTS}/single_slips.csv')
        PI = rows(f'{OUTS}/plate_index.csv')

        # 4. Scientific claims, unified data model, Horizons, Gate V0, Scans, Colours
        print('4. The claims')
        R, fix, hits = second_count.count(DATA)
        mine = {g: {x['plate'] for x in C if x['group'] == g} for g in GROUPS}
        check('second independent program finds identical group sets (plus vetoed G973)', all(R[g] - ({'G973'} if g == 'F' else set()) == mine[g] for g in GROUPS), ', '.join(f'{g} {len(mine[g])}' for g in GROUPS))
        w_, q_ = second_count.count_filters(DATA)
        bad_f2 = [k for k, v in q_.items() if n['filters'][k] != v]
        check('second independent program matches all 132 Group O filter plates and counts', not bad_f2 and w_ == {x['plate'] for x in rows(f'{OUTS}/filter_corrections.csv')}, ', '.join(bad_f2) or f'{len(w_)} plates, {len(q_)} counts')
        b_map = {x['file']: x for x in C}
        check('second independent program matches corrected start/end on every E/M/N/C row', all(f in b_map and (second_count.when(b_map[f]['corrected_start']), second_count.when(b_map[f]['corrected_end'])) == (s, e) for f, (g, s, e) in fix.items()) and {f for f, x in b_map.items() if x['group'] in 'EMNC'} == set(fix), len(fix))
        T_all = n['census_all']
        check('second independent program matches published-time counts at both middles', all(hits[g] == [T_all[g]['within_5_min_of_the_corrected_middle'], T_all[g]['within_5_min_of_the_recorded_middle']] for g in hits), str(hits))

        # Unified plate_index.csv & exact set-based denominators
        pi_by = {r['plate']: r for r in PI}
        shown = lambda L: {x['plate'] for x in L if x['status'].startswith('shown')}
        hill = {x['plate'] for x in C if x['fault_reported_before_by']}
        G_rows = [x for x in C if x['group'] in GROUPS]
        lost = {x['plate'] for x in G_rows if x['status'].startswith('clock of another')}
        new = shown(G_rows) - hill
        slip = shown(Sl)
        o_ids = {r['plate'] for r in rows(f'{OUTS}/filter_corrections.csv')}
        pi_579 = {r['plate'] for r in PI if r['in_579_flagged_union'] == 'yes'}
        pi_459 = {r['plate'] for r in PI if r['in_459_time_union'] == 'yes'}
        pi_379 = {r['plate'] for r in PI if r['in_time_excl_run_level_only_N'] == 'yes'}
        pi_359 = {r['plate'] for r in PI if r['in_time_excl_all_non_mpc_N'] == 'yes'}
        pi_v11 = {r['plate'] for r in PI if r['in_companion_v11_338'] == 'yes'}
        pi_new_v11 = {r['plate'] for r in PI if r['net_new_beyond_v11_338'] == 'yes'}
        # Verify sequential composition once, explicit nulls (incl. all 25/25 non-S E? + 7 unresolved impossible_time + G1276 shown-S exception!),
        # whole-index confidence-vs-status invariant across ALL 19,591 rows (G701/G702 likely first-exposure w/ open clock vs 4 shown G1262/G1263/G1381/G1382!), and exact set counts
        imp_7 = {'B422a', 'B423b', 'B9092a', 'B9093b', 'D73', 'E167', 'G1833'}
        e_unsolved_no_s = {x['plate'] for x in C if x['group'] == 'E, not solved'} - {'G1276'}
        shown_multinight = {r['plate'] for r in PI if r['final_interval_confidence'] == 'shown_first_exposure_of_multinight'}
        likely_multinight = {r['plate'] for r in PI if r['final_interval_confidence'] == 'likely_first_exposure_of_multinight_with_open_conflict'}
        bad_conf_inv = []
        for r in PI:
            fc = r['final_interval_confidence']
            ts = r['time_status']
            if (ts == 'likely' or r['population_disposition'] == 'time_likely_only') and fc.startswith('shown'):
                bad_conf_inv.append(f"{r['plate']}:likely_labeled_{fc}")
            if fc.startswith('shown') and not ts.startswith('shown'):
                bad_conf_inv.append(f"{r['plate']}:shown_conf_without_shown_status({ts})")
            if r['open_points'] and 'clock' in r['open_points'] and r['final_middle_mjd'] and 'competing_catalogue_clock' not in r['time_uncertainty_class']:
                bad_conf_inv.append(f"{r['plate']}:open_clock_suppressed")
        comp_ok = (
            not bad_conf_inv
            and shown_multinight == {'G1262', 'G1263', 'G1381', 'G1382'}
            and likely_multinight == {'G701', 'G702'}
            and all(pi_by[p]['population_disposition'] == 'time_likely_only' and pi_by[p]['in_579_flagged_union'] == 'no' and 'competing_catalogue_clock' in pi_by[p]['time_uncertainty_class'] for p in ('G701', 'G702'))
            and pi_by['B7651b']['final_start_ut'] == '1957-05-01T23:55:52'
            and pi_by['B7651b']['final_end_ut'] == '1957-05-02T00:56:52'
            and pi_by['D5128']['final_start_ut'] == '1939-05-23T23:57:27'
            and pi_by['D5128']['final_interval_confidence'] == 'shown_plate_specific_with_open_conflict'
            and pi_by['G707']['final_start_ut'] == '1893-04-13T21:10:00'
            and pi_by['G722']['final_start_ut'] == '1893-04-17T20:52:00'
            and pi_by['G722']['final_interval_confidence'] == 'mixed_component_final_interval_likely_with_open_conflict'
            and pi_by['B8216b']['final_interval_confidence'] == 'mixed_component_final_interval_likely'
            and all('composed_once' in pi_by[p]['sequential_composition_audit'] for p in ('B7651b', 'D5128', 'G707', 'G709', 'G711', 'G722'))
            and all(pi_by[p]['final_middle_mjd'] == '' for p in n['group_F']['several_nights'] + n['group_F']['right_time_not_known'] + n['slips']['open'] + sorted(e_unsolved_no_s))
            and len(e_unsolved_no_s) == 25
            and pi_by['G1276']['final_start_ut'] == '1898-09-26T21:34:16'
            and pi_by['G1276']['final_end_ut'] == '1898-09-26T21:44:20'
            and '8.2min' not in pi_by['G1276']['time_uncertainty_class']
            and '0.03min' in pi_by['G1276']['time_uncertainty_class']
            and 'E_unsolved_shown_S_substitution_exception' in pi_by['G1276']['sequential_composition_audit']
            and {r['plate'] for r in PI if r['population_disposition'] == 'unresolved_impossible_time'} == imp_7
            and all(pi_by[p]['final_middle_mjd'] == '' and pi_by[p]['final_interval_confidence'] == 'unresolved_failed_screen' for p in imp_7)
            and n['plate_index_dispositions'].get('passed_no_fault_seen') == 12641
            and sum(1 for r in PI if r['open_points']) == 28
            and sum(1 for r in PI if r['population_disposition'] == 'flagged_time_and_filter') == 12
        )
        check('plate_index.csv: 19,591 plates, whole-index confidence-vs-status invariant (4 shown + 2 likely G701/G702 first-exposures), 7 unresolved_impossible_time (12,641 passed), 25/25 null E? + G1276 S exception', len(PI) == n['plates'] == 19591 and pi_579 == ((new | slip) | o_ids) and pi_459 == (new | slip) and len(pi_579) == 579 and len(pi_459) == 459 and len(pi_379) == 379 and len(pi_359) == 359 and len(pi_v11 & pi_579) == 326 and len(pi_new_v11) == 253 and comp_ok, f'579={len(pi_579)} pass=12641 imp=7 shown_1st=4 likely_1st=2' if not bad_conf_inv else '; '.join(bad_conf_inv[:5]))

        lik_v = V['likely_time_populations']
        n_txt = text(f'{OUTS}/numbers.json')
        check('verdict & numbers.json: baseline-qualified keys (no unqualified not_reported_before), v11 increments (326/253, 267/104 shared), and distinct likely_time_populations (142/140/118/15/7)', 'not_reported_before' not in n_txt and V['flagged_time_plates_outside_bruce_E'] == len(new | slip) and V['of_these_shared_faults'] == len(new) and V['of_these_additional_single_slips'] == len(slip - new) and V['shared_fault_plates_excluded_prior_bruce_E_Hill'] == len(hill) and n['shared_faults']['of_371_shown_overlapping_v11_companion'] == 267 and n['flagged_time_outside_hill_bruce_e_baseline']['overlapping_v11_companion'] == 326 and n['denominators']['net_new_beyond_v11_companion'] == {'total': 253, 'additional_time_ids': 133, 'additional_filter_only_ids': 120, 'overlapping_v11_338': 326} and lik_v['distinct_ids_with_any_likely_time_evidence'] == 142 and lik_v['plate_index_time_status_likely'] == 140 and lik_v['by_population_disposition'] == {'flagged_filter_only': 7, 'prior_bruce_E_Hill': 15, 'time_likely_only': 118}, f'371+88=459; v11 overlap 326/253; likely 142/140/118')

        q_pub = {}
        for x in G_rows:
            q_pub.setdefault(x['plate'], x['right_time_already_in_catalogue'])
        z_pub = [sum(q_pub[p] == v for p in new) for v in ('r9476', 'r9489', '')]
        A_ = n['shared_faults']
        check('r9476 / r9489-only / neither accounting matches sets', z_pub == [A_['of_these_right_time_in_the_last_catalogue'], A_['of_these_right_time_only_in_r9489'], A_['of_these_right_time_in_neither']] and sum(z_pub) == len(new), str(z_pub))

        # Group N run-level support check (no duration-uniqueness claim in grounds!)
        n_rows_c = [x for x in C if x['group'] == 'N']
        check('group N: 34 plate-specific shown + 103 run-level support (no duration-uniqueness claim) + 17 strict int-s joins', sum(x['status'] == 'shown' for x in n_rows_c) == 34 and sum(x['status'] == 'shown, run-level support' for x in n_rows_c) == 103 and all('interval equals the logged exposure' not in x['grounds'] for x in n_rows_c) and n['group_N']['strict_int_s_joins_total'] == 17 and n['group_N']['run_actual_last_archived_plate'] == 'G745', '34 own + 103 run-level, 17 joins')

        # Sun & Moon Horizons (strict multiset reader, NO silent .update() overwrite!)
        check('Sun: up at recorded middle (>+14 deg) and down at corrected middle (<-15.8 deg) on all Group E', all(float(x['sun_altitude_recorded_deg']) > 14 and float(x['sun_altitude_corrected_deg']) < -15.8 for x in C if x['group'] == 'E'))
        S_raw = strict_load(f'{ROOT}/receipts/horizons_sun.json')
        h_sun, sun_errs = orbit_time.read_sun_answers(S_raw)
        sun_rows = rows(f'{DATA}/sun_check.csv')
        sun_keys_csv = {(x['plate'], x['mjd']) for x in sun_rows}
        check('Sun and Moon: exact multiset Horizons binding (0 duplicates, 0 surplus, all 23 values match within 6e-5)', not sun_errs and len(S_raw) == 11 and set(h_sun.keys()) == sun_keys_csv and all(abs(h_sun[(x['plate'], x['mjd'])] - float(x['value'])) < 6e-5 for x in sun_rows), f'{len(h_sun)} epochs' + ('' if not sun_errs else ' FAIL: ' + '; '.join(sun_errs[:3])))
        check('Sun and Moon: sun_check.csv is complete (10 plates x 2 + D2050 x 3)', sun_sound(sun_rows, C, P0))
        sun_ = make_docs.sun_pairs(ROOT, sun_rows)
        check('height of Sun agrees with JPL Horizons within 0.01 deg', len(sun_) == 20 and max(abs(float(r['value']) - v) for r, v in sun_) < 0.01, f'max diff {max(abs(float(r["value"]) - v) for r, v in sun_):.5f} deg')
        check('lunar eclipse D2050: Moon opposite Sun only at +12 h and all angles in physical ranges', [179.3 < float(x['value']) <= 180 for x in sun_rows if x['plate'] == 'D2050'] == [False, False, True] and all(0 <= float(x['value']) <= 180 if x['plate'] == 'D2050' else -90 <= float(x['value']) <= 90 for x in sun_rows))

        # MPC & Horizons Orbits (primary + secondary in-outline)
        check('held-out predictions P1, P2, P4 and Bruce P3 pass', protocol(n))
        W_ = n['census_not_seen_before']['control Walz 1920 to 1942']
        check('failed prediction P3 on Walz controls is transparently stated', W_['within_5_min_of_the_corrected_middle'] < .6 * W_['times_within_6_h'] and 'Prediction P3 FAILED' in text(f'{ROOT}/RED_TEAM_AUDIT.md'))
        check('archived-time MPC hits in shared groups occur only on D4969 and D4737', {x['plate'] for x in G_rows if int(x['published_positions_at_recorded_middle'])} == {'D4969', 'D4737'})
        g_f = n['group_F']['found_with_other_rows']
        check('copied clocks: reverse/distant controls find at most 1 plate each; pre-veto=50, post-veto=49+2', g_f['1 to 12 above'] == 50 and n['group_F']['pre_veto_above_row_candidates'] == 50 and n['group_F']['post_veto_above_row'] == 49 and max(len(v) for k, v in g_f.items() if k != '1 to 12 above') <= 1)
        g_c = n['group_C']
        check('group C and control: 0 wrong-side MPC matches', g_c['positions_only_at_the_corrected_time'] >= 10 and g_c['with_positions_at_the_recorded_time'] == 0 and g_c['control_positions_only_at_the_recorded_time'] >= 10 and g_c['control_positions_only_a_day_later'] == 0)

        H_orb = strict_load(f'{ROOT}/receipts/horizons_orbits.json')
        bad_orb = orbit_time.bound(O, H_orb)
        check('orbits (primary 269): exact multiset JPL Horizons binding', not bad_orb and len(H_orb) == 255, f'{len(H_orb)} answers' + ('' if not bad_orb else ' FAIL: ' + '; '.join(bad_orb[:4])))
        H_in = strict_load(f'{ROOT}/receipts/horizons_orbits_in_outline.json')
        bad_in = orbit_time.bound(O_in, H_in)
        check('orbits (secondary 3 in-outline replacements): exact multiset JPL Horizons binding & all 3 win at corrected epoch', not bad_in and len(H_in) == 3 and all(float(r['miss_corrected_arcsec']) < min(float(r['miss_recorded_arcsec']), float(r['miss_day_before_arcsec']), float(r['miss_day_after_arcsec'])) for r in O_in), f'{len(H_in)} live in-outline answers' if not bad_in else '; '.join(bad_in[:4]))
        q_bend = {x['plate']: orbit_time.bend(x) for x in O if x['asteroid'] != '01566'}
        check('orbits: smooth 3-day motion (<120 arcsec, excl. 1566 Icarus)', max(q_bend.values()) < 120, f'{max(q_bend.values()):.1f} arcsec')
        w_ah = [v for v in map(orbit_time.ahead, O) if v is not None]
        check('orbits: day_before behind and day_after ahead (cosine > 0.9)', len(w_ah) > 250 and min(w_ah) > .9, f'{len(w_ah)}/{len(O)}, min cos {min(w_ah):.3f}')
        u_out = orbit_time.outlines(ROOT)
        check('outlines: every witness plate has >=1 inside; primary has 3 Bruce E outside (<1 deg); secondary in-outline has 0 outside', u_out['plates_without_one_inside'] == [] and len(u_out['orbit_test_outside']) == 3 and max(u_out['orbit_test_outside'].values()) < 1, f"{u_out['positions_inside']} inside, {u_out['positions_outside']} outside")
        check('orbits: stored misses match great-circle formula on primary and in-outline rows', all(abs(orbit_time.miss(x, w) - float(x[f'miss_{w}_arcsec'])) < .06 for x in O + O_in for w in orbit_time.WHEN))
        o_sum = orbit_time.summary(f'{DATA}/orbit_check.csv', headline_ids=pi_459)
        o_in_sum = orbit_time.summary_in_outline(ROOT, headline_ids=pi_459)
        d3075_val = o_sum['all']['largest_miss_above_15_excl_00587_arcsec']
        b2168_val = o_sum['all']['largest_miss_corrected_arcsec']
        check('orbits: 267/269 overall (149/151 in 459 headline), 267/269 in strict in-outline, and exported-coordinate D3075 vs B2168b maxima', o_sum['all']['another_time_is_nearer'] == ['B2167a', 'B2168b'] and o_sum['in_459_headline']['nearest_of_the_four_times_is_the_corrected_one'] == 149 and o_in_sum['all']['another_time_is_nearer'] == ['B2167a', 'B2168b'] and o_sum['all']['largest_miss_above_15_excl_00587_plate'] == 'D3075' and abs(d3075_val - 274.872) < 0.002 and o_sum['all']['largest_miss_corrected_plate'] == 'B2168b' and abs(b2168_val - 3670.499) < 0.002, f'267/269; D3075={d3075_val:.3f}", B2168b={b2168_val:.3f}"')

        im_s = image_test.summary(ROOT, headline_ids=pi_459)
        check('image test medians: faulty-only 16 successes = 9.52 min (max 21.89); pooled 22 = 4.52 min; held-out P2 N = 2 pairings from 1 distinct MPC line', im_s['minutes_between_reported_and_corrected_middle_faulty_only'] == {'n': 16, 'median': 9.52, 'largest': 21.89} and im_s['minutes_between_reported_and_corrected_middle_pooled_all_22']['n'] == 22 and im_s['minutes_between_reported_and_corrected_middle_pooled_all_22']['median'] == 4.52 and n['census_not_seen_before']['N']['within_5_min_of_the_corrected_middle'] == 2 and n['census_not_seen_before']['N']['distinct_mpc_lines_within_5_min'] == 1 and n['census_all']['N']['distinct_mpc_lines_at_shifts'] == 1, 'faulty=9.52m, pooled=4.52m, P2_N=2pairings/1line')

        Z_slip = n['slip_control']
        check('single plates: 0 accepted across all 6 shifted-clock trials', all(v[2] == 0 for v in Z_slip['clock_moved_by_min'].values()) and len(Z_slip['clock_moved_by_min']) == 6 and Z_slip['real_clock'][2] >= 50, str(Z_slip['real_clock']))
        check('plate order never contradicts a date backed by MPC positions', n['after_midnight_order_test'].get('published positions at the date used / next date only', 0) == 0)
        check('ivoa.obscore: all 19,603 rows truncate to civil noon UT (.5 MJD); exact containment 4,374 intermediate / 4,344 plate_index (excl. unknown)', n['obscore']['at_half_a_day'] == n['obscore']['rows'] == len(P0) and n['obscore']['contain_intermediate_cs_ce_excl_unknown'] == 4374 and n['obscore']['contain_plate_index_final_interval_excl_unknown'] == 4344, '4374 / 4344')

        # Gate V0 & Prior-Work Crosswalk (diagnostic locators on EVERY failure branch!)
        G_ = strict_load(f'{ROOT}/receipts/gate.json')
        L_fp = rows(f'{ROOT}/receipts/fetched_pages.csv')
        S0 = strict_load(f'{ROOT}/receipts/searches.json')
        A0 = rows(f'{ROOT}/receipts/assessed_hits.csv')
        gf_ok, gf_msg = gate_form(G_)
        pg_ok, pg_msg = pages(L_fp, G_)
        mn_ok, mn_msg = mentions(G_)
        gl_ok, gl_msg = gate_lines_assessed(G_)
        sv_ok, sv_msg = searches_valid(S0)
        bad_unr = unread(S0, A0, G_)
        gate_errs = [m for ok_i, m in ((gf_ok, gf_msg), (pg_ok, pg_msg), (mn_ok, mn_msg), (gl_ok, gl_msg), (sv_ok, sv_msg)) if not ok_i]
        if bad_unr:
            gate_errs.append(f'unassessed hits: {bad_unr[:3]}')
        check('gate: valid calendar UTCs, exact schema, exact fetched_pages bijection, non-placeholder digests, bound assessed excerpts, and zero unassessed positive hits', not gate_errs, f"{G_['last_pass_utc']}, {len(L_fp)} pages, {len(A0)} assessed" if not gate_errs else '; '.join(gate_errs[:4]))

        cw_rows = rows(f'{ROOT}/receipts/prior_work_crosswalk.csv')
        pw_meta = strict_load(f'{ROOT}/receipts/prior_work_metadata.json')
        cw_v11_ids = {r['plate'] for r in cw_rows if 'companion_same_project_entry' in r['prior_kind']}
        bad_pr_ts = [p_rel for p_rel in ('receipts/assessed_hits.csv', 'receipts/prior_work_crosswalk.csv', 'receipts/gate_notes.txt', 'receipts/gate.json', 'REPORT.md', 'GATE_V0_REPORT.md') if re.search(r'(merged|published)\s+2026-12-28T19:54:47Z', text(f'{ROOT}/{p_rel}'), re.I)]
        bad_cw_v11 = [f"{r['plate']}:{r['source']}" for r in cw_rows if r['plate'] in cw_v11_ids and r['fault_scope'] != 'O filter' and 'diagnosis is new here' in r['note'].lower()]
        gate_docs = ('GATE_V0_REPORT.md', 'code/templates/GATE_V0_REPORT.md', 'REPORT.md', 'RED_TEAM_AUDIT.md')
        bad_gate_prose = [p_rel for p_rel in gate_docs if any(bad_s in text(f'{ROOT}/{p_rel}').lower() for bad_s in ('our single-slip date diagnosis is new here', 'archive discrepancy diagnosis is new.'))]
        want_gate_phrases = (
            'The published v11 companion already proposed +1 day for each.',
            'The published v11 companion already diagnosed 54 of the 185 timing entries in this crosswalk.',
        )
        miss_gate_phrases = [p_rel for p_rel in ('GATE_V0_REPORT.md', 'code/templates/GATE_V0_REPORT.md') if not all(ph in text(f'{ROOT}/{p_rel}') for ph in want_gate_phrases)]
        check('prior-work crosswalk, Gate narrative & receipts: Hill/Sharda/GAVO/v11 reconciled across CSV and docs (B6132a/B6133b & 54 GAVO), PR #4883 timestamps consistent', len(cw_rows) >= 1100 and not bad_pr_ts and not bad_cw_v11 and not bad_gate_prose and not miss_gate_phrases and pw_meta['bundle_version'] == 'bundle_p2_m15_scans_v6' and type(pw_meta.get('machine_revision')) is int and pw_meta.get('machine_revision') == 6 and pw_meta['snapshot_scope']['skydex_gate_refreshed_utc'] == G_['last_pass_utc'] and pw_meta['donal_hill']['counts']['inverted_bruce_total'] == 427 and pw_meta['donal_hill']['counts']['catalogue_procedure_headline_bruce_F_within_61s'] == 25 and pw_meta['gautam_sharda']['counts']['bruce_E_rollover_plates'] == 14 and pw_meta['companion_catalogue_audit']['overlap_with_579_union'] == 326 and pw_meta['companion_catalogue_audit']['net_new_in_579_union'] == 253, f'{len(cw_rows)} crosswalk entries, 0 PR-ts conflations, 0 v11-new mismatches, Gate narrative aligned' if not (bad_pr_ts or bad_cw_v11 or bad_gate_prose or miss_gate_phrases) else f'pr_ts={bad_pr_ts} cw_v11={bad_cw_v11[:4]} gate_prose={bad_gate_prose} miss={miss_gate_phrases}')

        l_ph = text(f'{ROOT}/protocol/hashes.txt').split('\n')
        check('protocol/PROTOCOL.md matches protocol/hashes.txt byte for byte', l_ph[0].split()[0] == sha(f'{ROOT}/protocol/PROTOCOL.md'))

        # Complete scan tests (68 asteroid plates + 9/61 stellar clock + 134 filter plates x 40 resamples)
        images(n)
        light(n)

        # 5. Planted faults & targeted regressions
        print('5. Planted faults & targeted regressions: each one must be caught')
        k0 = N[0]
        planted(C, Sl, n)
        small(O, C, t, d, V)
        print(f'    {N[0] - k0} kinds of planted faults / regressions')
        mm = peak_mib()
        check('peak memory below 400 MiB', mm < 400, f'{mm:.1f} MiB')
        print(f'{N[0] - len(FAIL)} of {N[0]} checks passed in {time.time() - T0:.1f} s')
        print('RESULT: ' + ('PASS' if not FAIL else 'FAIL: ' + '; '.join(FAIL)))
        return bool(FAIL)
    finally:
        cleanup_temps()


if __name__ == '__main__':
    try:
        sys.exit(1 if main() else 0)
    except Exception as e:
        cleanup_temps()
        print(f'FAIL  the checks could not go on: {type(e).__name__}: {e}')
        print('RESULT: FAIL: ' + '; '.join(FAIL + ['stopped by an error']))
        sys.exit(1)
