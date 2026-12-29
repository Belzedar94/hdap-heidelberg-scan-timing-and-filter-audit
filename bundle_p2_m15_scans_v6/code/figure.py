"""Draws the figures of the report from the tables. usage: figure.py BUNDLE TARGET_FOLDER"""
import sys, os, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hdap import *

INK, SOFT, GRID, BLUE, ORANGE, GRAY = '#191919', '#666666', '#e4e4e4', '#257de0', '#f47230', '#b4b4b4'
FONT = "font-family=\"system-ui, 'Segoe UI', Arial, sans-serif\""
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
def text(x, y, s, size=13, fill=INK, anchor='start', weight=400): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>'
def line(x1, y1, x2, y2, c=GRID, w=1, dash=''): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"' + (f' stroke-dasharray="{dash}"' if dash else '') + '/>'
def page(w, h, title, about, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(about)}" {FONT}>\n<title>{esc(title)}</title>\n<rect width="{w}" height="{h}" fill="#ffffff"/>\n' + '\n'.join(body) + '\n</svg>\n'
PANELS = (('no fault', 'Plates without a known fault', 'Bruce telescope, 1920 to 1965'), ('E', 'E  Past midnight', 'three telescopes'), ('N', 'N  Hours from noon', "Wolf's astrograph"), ('M', 'M  Minus minutes', 'Walz reflector'), ('C', 'C  Evening date', "Wolf's astrograph"))
SPAN = 30


def hours(root):
    """published times in the field of a plate, in whole hours after the middle that the archive gives"""
    P = rows(f'{root}/data/hdap_plates.csv')
    S = Positions(f'{root}/data/published_positions.txt')
    G = {x['file']: x['group'] for x in rows(f'{root}/outputs/corrections.csv')}
    R = {x['file']: x['result'] for x in rows(f'{root}/outputs/checked_plates.csv')}
    out = {k: [0] * (2 * SPAN + 1) for k, *_ in PANELS}
    n = dict.fromkeys(out, 0)
    years = {k: [] for k in out}
    for x in P:
        g = G.get(x['file'], '')
        y = int(x['start'][:4])
        if not g and x['plate'][0] == 'B' and 1920 <= y <= 1965 and not R[x['file']].startswith('single slip'):
            g = 'no fault'
        if g not in out or x['plate'][0] not in 'BDG' or not x['ra_deg']:
            continue
        m = float(x['date_obs_mjd'])
        q = S.near(dict(ra=float(x['ra_deg']), de=float(x['dec_deg'])), m, (SPAN + .5) * 60)
        if q:
            n[g] += 1
            years[g].append(y)
        for i in q:
            h = (float(S.t[i]) - m) * 24
            out[g][min(2 * SPAN, max(0, math.floor(h + .5) + SPAN))] += 1
    return out, n, {k: (min(v), max(v)) for k, v in years.items()}


def published_times(root):
    H, n, years = hours(root)
    W, left, right, top, ph, gap = 860, 250, 30, 100, 76, 30
    X = lambda h: left + (h + SPAN) / (2 * SPAN) * (W - left - right)
    b = []
    T = top + len(PANELS) * (ph + gap)
    b += [
        text(24, 36, 'Published MPC 024 times relative to the archive midpoint', 20, weight=600),
        text(24, 60, 'Offsets of published station 024 asteroid positions (within 4 deg) from the archived midpoint.', 13, SOFT),
        text(24, 78, 'Share of matched records within 30 hours, in per cent (twin cameras can share one record).', 13, SOFT),
    ]
    for i, (k, name_, sub) in enumerate(PANELS):
        y0 = top + 16 + i * (ph + gap) + ph
        tot = sum(H[k])
        Y = lambda v: y0 - v / 100 * ph
        top_ = max(range(len(H[k])), key=lambda j: H[k][j])
        sub = sub if '19' in sub else f'{sub}, {years[k][0]} to {years[k][1]}'
        b += [text(24, y0 - ph + 22, name_, 14, weight=600), text(24, y0 - ph + 41, sub, 12, SOFT), text(24, y0 - ph + 58, f'{n[k]:,} plates, {tot:,} records', 12, SOFT)]
        b += [line(left, Y(v), W - right, Y(v)) for v in (50, 100)] + [text(left - 8, Y(v) + 4, str(v), 11, SOFT, 'end') for v in (0, 50, 100)] + [line(X(0), y0 - ph - 6, X(0), y0, SOFT, 1.5, '6 4')]
        for j, v in enumerate(H[k]):
            if not v:
                continue
            h = v / tot * ph
            x = X(j - SPAN) - 3.5
            r = min(3, h)
            b.append(f'<path d="M{x:.1f} {y0:.1f}V{y0 - h + r:.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}h{7 - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}V{y0:.1f}z" fill="{BLUE}"><title>{j - SPAN:+d} h: {v} records, {100 * v / tot:.1f} per cent</title></path>')
        b += [line(left, y0, W - right, y0, '#9c9c9c'), text(X(top_ - SPAN) + 9, Y(100 * H[k][top_] / tot) + 11, f'{100 * H[k][top_] / tot:.0f} %', 12, weight=600)]
    b += [text(X(0), top + 2, "0 = the archive's midpoint", 12, SOFT, 'middle')] + [text(X(h), T + 14, f'{h:+d} h' if h else '0', 12, SOFT, 'middle') for h in (-24, -12, 0, 12, 24)]
    b += [text(24, T + 44, 'Group F is shown separately in figure 2 (per-plate shifts). Small secondary bars reflect repeat exposures of the same field.', 12, SOFT)]
    return page(W, T + 62, 'Published MPC 024 times relative to the archive midpoint', 'Bar charts, one for each group. Plates without a fault peak at 0 hours, groups E and N at plus 12 hours, groups M and C at plus 24 hours.', b), H, n


def copied(root):
    """plates of group F with published positions: clock in archive, clock in r9476, corrected hits and any archived hits (D4737)"""
    out_cor = {}
    C_ = {x['plate']: x for x in rows(f'{root}/outputs/corrections.csv') if x['group'] == 'F' and x['corrected_start'] and int(x['published_positions_at_corrected_middle'])}
    for m in rows(f'{root}/outputs/published_matches.csv'):
        if m['fault'] == 'F':
            out_cor.setdefault(m['plate'], set()).add(float(m['published_mjd']))
    # Also locate any archived-clock MPC 024 matches (specifically D4737!)
    S = Positions(f'{root}/data/published_positions.txt')
    P_by_file = {x['file']: x for x in rows(f'{root}/data/hdap_plates.csv')}
    out_rec = {}
    for p, c in C_.items():
        if int(c['published_positions_at_recorded_middle']):
            px = P_by_file[c['file']]
            q = S.near(dict(ra=float(px['ra_deg']), de=float(px['dec_deg'])), float(c['recorded_middle_mjd']))
            out_rec[p] = sorted({float(S.t[i]) for i in q})
    return [(p, C_[p], sorted(out_cor[p]), out_rec.get(p, [])) for p in sorted(C_, key=lambda p: (C_[p]['corrected_start'], p))]


def copied_clocks(root):
    L = copied(root)
    n_excl = sum(1 for _, _, _, r_hits in L if not r_hits)
    W, left, right, top, rh = 860, 250, 30, 142, 24
    lo, hi = 16, 30
    X = lambda h: left + (h - lo) / (hi - lo) * (W - left - right)
    b = []
    T = top + rh * len(L)
    hm = lambda u: f'{int(u) % 24:02d}:{int(u % 1 * 60):02d}'
    b += [
        text(24, 36, 'Plates that carry the clock of another plate (group F)', 20, weight=600),
        text(24, 60, f'{len(L)} group F plates with a corrected-clock MPC hit ({n_excl} exclusive; D4737 has 1 hit at each clock).', 13, SOFT),
        text(24, 78, 'Gray bars show the copied archive clock, blue bars the r9476 catalogue clock.', 13, SOFT),
    ]
    x = 24
    for c, s, w in ((GRAY, 'copied archive clock', 165), (BLUE, 'r9476 catalogue clock', 175)):
        b += [f'<rect x="{x}" y="93" width="22" height="8" rx="4" fill="{c}"/>', text(x + 30, 101, s, 12)]
        x += w
    b += [f'<circle cx="{x + 6}" cy="97" r="4.5" fill="{ORANGE}"/>', text(x + 18, 101, 'MPC hit (corrected clock)', 12)]
    b += [f'<circle cx="{x + 190}" cy="97" r="4.5" fill="#ffffff" stroke="{ORANGE}" stroke-width="2"/>', text(x + 202, 101, 'archived-clock hit (D4737)', 12)]
    b += [line(X(h), top - 6, X(h), T) for h in range(lo, hi + 1, 2)] + [text(X(h), T + 18, f'{h % 24} h', 12, SOFT, 'middle') for h in range(lo, hi + 1, 2)]
    clock_ = lambda s: (lambda h: h + 24 if h < 12 else h)(tod(datetime.fromisoformat(s)) / 3600)
    for i, (p, c, t_cor, t_rec) in enumerate(L):
        y = top + rh * i + rh / 2
        base = math.floor(float(c['corrected_middle_mjd']) - .5)
        b += [text(24, y + 4, p, 13, weight=600), text(84, y + 4, c['corrected_start'][:10], 12, SOFT), text(left - 14, y + 4, f"{c['clock_copied_from']}, {c['date_of_that_plate'][:4]}", 12, SOFT, 'end')]
        for k, col, dy, what in (('recorded', GRAY, -5, 'archive'), ('corrected', BLUE, 5, 'r9476 catalogue')):
            u, v = clock_(c[k + '_start']), clock_(c[k + '_end'])
            v += 24 * (v < u)
            b.append(f'<rect x="{X(u):.1f}" y="{y + dy - 3:.1f}" width="{max(3, X(v) - X(u)):.1f}" height="6" rx="3" fill="{col}"><title>{p}, {what}: {hm(u)} to {hm(v)} UT</title></rect>')
        for q in t_rec:
            h = (q - base) * 24
            b.append(f'<circle cx="{X(h):.1f}" cy="{y - 5:.1f}" r="4.5" fill="#ffffff" stroke="{ORANGE}" stroke-width="2"><title>{p}: published time at archived clock {hm(h)} UT</title></circle>')
        for q in t_cor:
            h = (q - base) * 24
            b.append(f'<circle cx="{X(h):.1f}" cy="{y + 5:.1f}" r="4.5" fill="{ORANGE}" stroke="#ffffff" stroke-width="2"><title>{p}: published time at corrected clock {hm(h)} UT</title></circle>')
    b += [
        text(24, top - 10, 'plate, date', 11, SOFT),
        text(left - 14, top - 10, 'clock of', 11, SOFT, 'end'),
        text(24, T + 42, 'Hours are UT. Multi-exposure spans (e.g. B1716a/B1717b) show start-to-end brackets, not a single photon-weighted midpoint.', 12, SOFT),
    ]
    return page(W, T + 58, 'Copied clocks (group F)', 'For 21 group F plates with corrected-clock MPC hits (20 exclusive; D4737 has 1 hit on each clock): gray copied archive bar, blue r9476 bar, filled orange dots for corrected hits, open orange ring for D4737 archived hit.', b)


KIND = {'N': 'hours counted from noon (N)', 'C': 'date of the evening before (C)', 'F': 'clock of another plate (F)', 'E Walz': 'end before the start (E)', 'E Bruce': 'end before the start (E)', 'M': 'start below zero (M)', 'S': 'wrong year (single slip)'}


def on_the_glass(root):
    D = f'{root}/data/image_test'
    I = {r['plate']: r for r in rows(f'{D}/results.csv')}
    F = sorted(os.listdir(f'{D}/stamps'))
    plates = {}
    for f in F:
        plates.setdefault(f.split('_')[0], []).append(f)
    size, gap, left, top = 180, 24, 24, 118
    W = 860
    b = [
        text(24, 36, 'Asteroids on the glass from the blind 2.6-year scan search', 20, weight=600),
        text(24, 60, 'Cutouts centred on the predicted asteroid position at the corrected midpoint (selected reported plates).', 13, SOFT),
        text(24, 78, 'Dark hooks and lines near several trails are ink marks drawn on the original glass plates.', 13, SOFT),
    ]
    y = top
    hm = lambda m: iso(utc(float(m)))[:16].replace('T', ' ')
    for p, L in sorted(plates.items(), key=lambda q: (-len(q[1]), q[0])):
        r = I[p]
        b += [text(left, y, f'Plate {p}: ' + KIND.get(r['group'], r['group']), 14, weight=600), text(left, y + 18, f"archive {hm(r['recorded_middle_mjd'])}, corrected {hm(r['corrected_middle_mjd'])}, blind scan {hm(r['reported_mjd'])} UT (fit sd {float(r['uncertainty_min']):.1f} min)", 12, SOFT)]
        for i, f in enumerate(L):
            x = left + i * (size + gap)
            n = f[len(p) + 1:-4].replace('_', ' ')
            with open(f'{D}/stamps/{f}', 'rb') as h:
                q = base64.b64encode(h.read()).decode('ascii')
            c = (x + size / 2, y + 30 + size / 2)
            b += [f'<image x="{x}" y="{y + 30}" width="{size}" height="{size}" href="data:image/png;base64,{q}"><title>{p}, asteroid {n}</title></image>'] + [line(c[0] + a * 16, c[1] + z * 16, c[0] + a * 34, c[1] + z * 34, ORANGE, 1.5) for a, z in ((-1, 0), (0, -1))] + [text(x, y + 30 + size + 16, f"({n.split(' ')[0]}) {' '.join(n.split(' ')[1:])}", 12)]
        y += 30 + size + 52
    b.append(text(left, y - 10, 'Scans: HDAP (not rotated to north). Orange ticks mark the predicted asteroid position. See REPORT.md for the 2 false hits (B2168b, D4969).', 12, SOFT))
    return page(W, y + 8, 'Asteroids found on the scans', 'Small cutouts from selected scans with predicted asteroid positions and ink marks.', b)


ROWS4 = (
    ('control, none, panchromatic', 'No filter, red sensitive emulsion', 'entry "no", right'),
    ('shifted, red', 'Red filter in the catalogue', 'entry shifted: emulsion or a name'),
    ('control, red', 'Red filter', 'entry right'),
    ('control, none, blue emulsion', 'No filter, blue emulsion', 'entry "no", right'),
    ('shifted, ultraviolet', 'UG1 filter in the catalogue', 'entry shifted: emulsion'),
    ('control, ultraviolet', 'UG1 filter', 'entry right'),
    ('shifted, blue', 'GG385 filter in the catalogue', 'entry shifted: emulsion or a name'),
    ('shifted, yellow, green emulsion', 'Yellow filter in the catalogue', 'entry shifted: emulsion or a name'),
    ('control, yellow, green emulsion', 'Yellow filter', 'entry right'),
    ('Bruce plates of 15 October 1963', 'One night in 1963, two cameras', 'overlapping intervals, diff. emulsions'),
    ('old', 'Old Heidelberg plates', 'no filter named'),
)


def colours(root):
    D = f'{root}/data/filters'
    R = [r for r in rows(f'{D}/test.csv') + [dict(r, group='old') for r in rows(f'{D}/old_plates.csv') if r['development'] == 'no'] if r['verdict'] in ('answer', 'uncertain')]
    W, left, right, top = 860, 262, 30, 142
    lo, hi = .34, .76
    X = lambda v: left + (min(max(v, lo), hi) - lo) / (hi - lo) * (W - left - right)
    y = top
    b = []
    dots = []
    b += [
        text(24, 36, 'Effective stellar-colour proxy from Gaia DR3 GSPC fits', 20, weight=600),
        text(24, 60, 'Each dot is one plate with a qualifying answer or uncertain fit (40-99 stars): minimum-scatter wavelength proxy.', 13, SOFT),
        text(24, 78, 'Decisive shifted red (9/9) and UG1 (3/3) answers match the r9476 filter rather than the bare emulsion.', 13, SOFT),
    ]
    x = 24
    for c, s, w in ((ORANGE, 'filter entry shifted', 165), (BLUE, 'filter entry right (control)', 205), (GRAY, 'old plates, no filter named', 200)):
        b += [f'<circle cx="{x + 6}" cy="101" r="4.5" fill="{c}"/>', text(x + 18, 105, s, 12)]
        x += w
    b += [f'<circle cx="{x + 6}" cy="101" r="4" fill="#ffffff" stroke="{SOFT}" stroke-width="1.5"/>', text(x + 18, 105, '40 to 99 stars (uncertain)', 12)]
    for g, name_, sub in ROWS4:
        L = [(float(r['wavelength_um']), r) for r in R if r['group'] == g]
        lanes = []
        place_ = []
        small = len(L) > 40
        gap_, step, size_ = (6.2, 6, 2.9) if small else (10.5, 11, 4.75)
        for v, r in sorted(L, key=lambda q: (q[0], q[1]['plate'])):
            k = next((i for i, u in enumerate(lanes) if X(v) - u >= gap_), len(lanes))
            lanes[k:k + 1] = [X(v)]
            place_.append((v, r, k))
        n = max(1, len(lanes))
        h = max(40, step * n + 14)
        c = GRAY if g == 'old' else BLUE if g[:7] == 'control' else ORANGE
        mid_ = y + h / 2
        dots += [line(24, y, W - right, y), text(24, mid_ - 3, name_, 13, weight=600), text(24, mid_ + 13, f'{sub}, {len(L)} plates' if len(L) != 1 else f'{sub}, 1 plate', 11.5, SOFT)]
        for v, r, k in place_:
            e = float(r['error_um'])
            yy = mid_ + step * (k - (n - 1) / 2)
            open_ = r['verdict'] == 'uncertain'
            dots.append(f'<circle cx="{X(v):.1f}" cy="{yy:.1f}" r="{4 if open_ else size_}" ' + (f'fill="#ffffff" stroke="{c}" stroke-width="2"' if open_ else f'fill="{c}" stroke="#ffffff" stroke-width="{0.4 if small else 1}"') + f'><title>{r["plate"]}: {v:.3f} um, error {e:.3f} um, {r["stars_used"]} stars</title></circle>')
        y += h
    b += [line(X(v), top - 4, X(v), y, SOFT, 1, '4 4') for v in (.408, .497, .597)] + [text((X(a) + X(c)) / 2, top - 10, s, 12, SOFT, 'middle') for a, c, s in ((lo, .408, 'ultraviolet (U)'), (.408, .497, 'blue (B)'), (.497, .597, 'yellow green (V)'), (.597, hi, 'red (R)'))]
    b += dots + [line(24, y, W - right, y, '#9c9c9c')] + [text(X(v), y + 18, f'{v:.2f}', 12, SOFT, 'middle') for v in (.35, .4, .45, .5, .55, .6, .65, .7, .75)] + [text((left + W - right) / 2, y + 38, 'effective colour-proxy wavelength in micrometres', 12, SOFT, 'middle')]
    b += [text(24, y + 62, 'Frozen band cuts (0.408, 0.497, 0.597 um); 14 main reads and 5 old plates gave no answer. G374 (0.405 um) lies outside B.', 12, SOFT)]
    return page(W, y + 78, 'Effective stellar-colour proxy from Gaia DR3 GSPC fits', 'Dot chart of fitted colour-proxy wavelengths for qualifying shifted, control, 1963 Bruce, and old plates.', b)


def write(root, to):
    os.makedirs(to, exist_ok=True)
    a, H, n = published_times(root)
    for f, s in (('fig1_published_times.svg', a), ('fig2_copied_clocks.svg', copied_clocks(root)), ('fig3_asteroids_on_the_scans.svg', on_the_glass(root)), ('fig4_colour_of_the_light.svg', colours(root))):
        with open(f'{to}/{f}', 'w', encoding='utf8', newline='\n') as h:
            h.write(s)
    return H, n


if __name__ == '__main__':
    H, n = write(*sys.argv[1:3])
    for k in H:
        t = sum(H[k])
        print(k, n[k], t, {j - SPAN: v for j, v in enumerate(H[k]) if v > .02 * t})
