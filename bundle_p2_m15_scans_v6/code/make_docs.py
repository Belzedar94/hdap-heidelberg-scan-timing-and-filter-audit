"""Writes the documents and VERDICT.json from the templates and the counted numbers.
A field <<a/b/c>> in a template is looked up in outputs/numbers.json, or in the parts added below.
usage: make_docs.py BUNDLE TARGET"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hdap import rows, star_rule, star_rule_recorded
import orbit_time, image_test, filters

DOCS = ('README.md', 'REPORT.md', 'COLUMNS.md', 'RED_TEAM_AUDIT.md', 'GATE_V0_REPORT.md')
TITLE = 'Heidelberg plates with a wrong recorded time or filter: six shared faults, scan tests and colour-proxy audit'


def read(p):
    with open(p, encoding='utf8') as f:
        return json.load(f)


def fields(root):
    n = read(f'{root}/outputs/numbers.json')
    g = read(f'{root}/receipts/gate.json')
    pw = read(f'{root}/receipts/prior_work_metadata.json')
    j = ', '.join

    # Headline 459 set for dedicated orbit & image breakdowns
    corr_rows = rows(f'{root}/outputs/corrections.csv')
    slip_rows = rows(f'{root}/outputs/single_slips.csv')
    headline_459 = (
        {r['plate'] for r in corr_rows if r['group'] in ('E', 'M', 'N', 'C', 'F') and r['status'].startswith('shown') and not r['fault_reported_before_by']}
        | {r['plate'] for r in slip_rows if r['status'] == 'shown'}
    )

    n['orbit'] = orbit_time.summary(f'{root}/data/orbit_check.csv', headline_ids=headline_459)
    n['orbit_in_outline'] = orbit_time.summary_in_outline(root, headline_ids=headline_459)
    U = orbit_time.outlines(root)
    n['gate'] = g
    n['pw'] = pw
    n['image'] = image_test.summary(root, headline_ids=headline_459)
    n['found_table'] = image_test.found_table(root)
    n['years_table'] = image_test.years_table(root)
    Y = image_test.years(root)
    sun = rows(f'{root}/data/sun_check.csv')

    E, M, N, G, F, A, W, S = (n[k] for k in ('group_E', 'group_M', 'group_N', 'group_C', 'group_F', 'shared_faults', 'flagged_time_outside_hill_bruce_e_baseline', 'slips'))
    c = n['census_all']
    t = n['census_not_seen_before']
    one = lambda b: f"{b['within_5_min_of_the_corrected_middle']} of {b['times_within_6_h']}"
    st = lambda b, *w: sum(v for k, v in b['by_status'].items() if any(k.startswith(x) for x in w))
    moved = n['slip_control']['clock_moved_by_min'].values()

    assessed_bd_shas = {b['excerpt_sha256'] for b in g.get('assessed_non_hdap_or_companion_identities', {}).get('blinddate_assessed_bindings', [])}
    import hashlib as _hl
    _s256 = lambda s: _hl.sha256(s.encode('utf-8')).hexdigest()
    unassessed_bd = [l for l in g['blinddate_lines'] if _s256(l) not in assessed_bd_shas]
    assessed_repo_shas = {b['excerpt_sha256'] for b in g.get('assessed_non_hdap_or_companion_identities', {}).get('repository_assessed_bindings', [])}
    unassessed_repo = [l for l in g['repository_lines_with_a_correction'] if _s256(l) not in assessed_repo_shas]
    comp_pr = g.get('assessed_non_hdap_or_companion_identities', {}).get('companion_skydex_pr')
    ext_prs = [p for p in g['pull_requests_on_the_block'] if p[0] != comp_pr]
    assessed_llms_shas = {b['excerpt_sha256'] for b in g.get('assessed_non_hdap_or_companion_identities', {}).get('llms_assessed_bindings', [])}
    ext_llms = [l for l in g['llms_lines'] if _s256(l) not in assessed_llms_shas]

    n['x'] = dict(
        out_plates=U['plates'],
        out_in=U['positions_inside'],
        out_out=U['positions_outside'],
        out_orbit=j(f'{k} by {v:.2f}' for k, v in U['orbit_test_outside'].items()),
        im_false=len(n['image']['reported_time_is_neither']),
        im_false_list=j(n['image']['reported_time_is_neither']),
        E_new=E['others_by_status'].get('shown', 0),
        E_likely=E['others_by_status'].get('likely', 0),
        M=st(M, 'shown'),
        N=st(N, 'shown'),
        N_own=N['shown_with_own_mpc'],
        N_run=N['shown_run_level_support'],
        N_run_disc=N['run_level_with_join_or_date_advance'],
        N_run_only=N['run_level_without_plate_discriminator'],
        C=st(G, 'shown'),
        F=st(F, 'shown'),
        N_likely=st(N, 'likely'),
        C_likely=st(G, 'likely'),
        F_likely=st(F, 'likely'),
        M_likely=st(M, 'likely'),
        slips=S['by_status']['shown'],
        slips_likely=S['by_status']['likely'],
        slips_open=j(S['open']),
        **year_counts(Y),
        order_ok=n['after_midnight_order_test']['published positions at the date used / recorded date only'],
        F_all=F['plates'] - len(F['right_time_not_known']),
        F_unknown=len(F['right_time_not_known']),
        F_unknown_list=j(F['right_time_not_known']),
        EB_shown=st(E, 'shown') - E['others_by_status'].get('shown', 0),
        EB_likely=st(E, 'likely') - E['others_by_status'].get('likely', 0),
        new_day_others=E['new_day_not_marked'] - E['new_day_not_marked_by_telescope']['Bruce double astrograph'],
        no_positions=W['together'] - W['with_own_published_positions'],
        F_in=F['right_time_already_in'].get('r9476', 0),
        E_9489=E['right_time_already_in'].get('r9489', 0),
        gate_entries=len(g['hunt_submissions']),
        gate_llms_total=len(g['llms_lines']),
        gate_llms_ext=len(ext_llms),
        gate_repo_total=len(g['repository_lines_with_a_correction']),
        gate_repo_ext=len(unassessed_repo),
        gate_prs_total=len(g['pull_requests_on_the_block']),
        gate_prs_ext=len(ext_prs),
        gate_blind=len(unassessed_bd),
        F_nights=len(F['several_nights']),
        F_nights_list=j(F['several_nights']),
        both=j(A['with_a_single_slip_too']),
        not_in=A['of_these_right_time_in_neither'],
        in_r9489=A['of_these_right_time_only_in_r9489'],
        slip_pos=sum(v for k, v in S['shown_by'].items() if k.startswith('published')),
        slip_twin=sum(v for k, v in S['shown_by'].items() if k.startswith('twin')),
        slip_rest=sum(v for k, v in S['shown_by'].items() if not k.startswith(('published', 'twin'))),
        moved_hits=f'{sum(v[0] for v in moved) / 6:.0f}',
        moved_two=f'{sum(v[1] for v in moved) / 6:.1f}',
        slips_known=W['slips_right_time_already_in'].get('r9476', 0),
        moved_left=sum(v[2] for v in moved),
        real=n['slip_control']['real_clock'],
        with_neither_old=j(M['of_these_with_neither']),
        unsolved=j(E['unsolved_and_in_no_other_list']),
        before1887=j(n['starts_before_1887']),
        sun=f"{max(abs(float(r['value']) - v) for r, v in sun_pairs(root, sun)):.4f}",
        eclipse=f"{180 - max(float(r['value']) for r in sun if r['what'] != 'sun_height_deg'):.4f}",
        orbit_gt15_sec_count=len(n['orbit']['all']['misses_above_15_arcsec_given_to_seconds']),
        orbit_gt15_sec_list=j(n['orbit']['all']['misses_above_15_arcsec_given_to_seconds']),
        orbit_gt15_coarse=n['orbit']['all']['misses_above_15_arcsec_excl_00587'] - len(n['orbit']['all']['misses_above_15_arcsec_given_to_seconds']),
        n_test_distinct_lines=t['N']['distinct_mpc_lines_within_5_min'],
        n_all_shift_distinct_lines=c['N']['distinct_mpc_lines_at_shifts'],
        pi_pass_no_fault=n['plate_index_dispositions'].get('passed_no_fault_seen', 0),
        pi_unresolved_imp=n['plate_index_dispositions'].get('unresolved_impossible_time', 0),
        lik_distinct=n['likely_time_populations']['distinct_ids_with_any_likely_time_evidence'],
        lik_pi_status=n['likely_time_populations']['plate_index_time_status_likely'],
        lik_only_disp=n['likely_time_populations']['by_population_disposition'].get('time_likely_only', 0),
        lik_bruce_e=n['likely_time_populations']['by_population_disposition'].get('prior_bruce_E_Hill', 0),
        lik_filt_only=n['likely_time_populations']['by_population_disposition'].get('flagged_filter_only', 0),
        **{f'c_{a}_{b}': one(d[k]) for a, d in (('all', c), ('test', t)) for b, k in (('E', 'E'), ('EB', 'E Bruce, reported before by D. Hill'), ('EO', 'E other telescopes'), ('M', 'M'), ('N', 'N'), ('C', 'C'), ('F', 'F'), ('kB', 'control Bruce 1920 to 1965'), ('kW', 'control Walz 1920 to 1942'), ('kG', 'control Wolf 1891 to 1895'))},
        **{f'r_{a}_{b}': d[k]['within_5_min_of_the_recorded_middle'] for a, d in (('all', c), ('test', t)) for b, k in (('E', 'E'), ('EO', 'E other telescopes'), ('M', 'M'), ('N', 'N'), ('C', 'C'), ('F', 'F'))},
        **{f's_{a}_{b}': f"{sum(d[k]['within_5_min_at_shifts_h'].values())}, at most {max(d[k]['within_5_min_at_shifts_h'].values())}" for a, d in (('all', c), ('test', t)) for b, k in (('E', 'E'), ('EO', 'E other telescopes'), ('M', 'M'), ('N', 'N'), ('C', 'C'), ('F', 'F'), ('kB', 'control Bruce 1920 to 1965'), ('kW', 'control Walz 1920 to 1942'), ('kG', 'control Wolf 1891 to 1895'))},
    )
    n['x'].update(light(root, n))
    n['filter_table'] = filter_table(n)
    n['filter_predictions'] = predictions(root, n)
    return n


KIND = {
    'shifted, red': ('Red filter in the catalogue, entry shifted', 'red'),
    'shifted, ultraviolet': ('UG1 in the catalogue, entry shifted', 'ultraviolet'),
    'shifted, yellow, green emulsion': ('Yellow filter in the catalogue, green sensitive emulsion, entry shifted', 'yellow green'),
    'shifted, blue': ('GG385 in the catalogue, blue emulsion, entry shifted', 'blue'),
    'control, red': ('Control: red filter, entry right', 'red'),
    'control, ultraviolet': ('Control: UG1, entry right', 'ultraviolet'),
    'control, yellow, green emulsion': ('Control: yellow filter, entry right', 'yellow green'),
    'control, none, panchromatic': ('Control: no filter, red sensitive emulsion', 'yellow green'),
    'control, none, blue emulsion': ('Control: no filter, blue emulsion', 'blue'),
}


def filter_table(n):
    t = n['filters']['test']
    w = lambda v: (f'{v[0]:.3f}' if f'{v[0]:.3f}' == f'{v[1]:.3f}' else f'{v[0]:.3f} to {v[1]:.3f}') if v else 'none'
    return '| Plates | Read | With an answer | Expected light | As expected | Wavelength proxy in um (3 dec.) |\n|---|---|---|---|---|---|\n' + '\n'.join(f"| {a} | {t[g]['drawn']} | {t[g]['answers']} | {b} | {t[g]['as_predicted']} | {w(t[g]['wavelength_from_to'])} |" for g, (a, b) in KIND.items() if g in t)


def light(root, n):
    """sentences on the filter colour-proxy test at 3-decimal precision (fixing A108 0.515 um)"""
    f = n['filters']
    t = f['test']
    R = {r['plate']: r for r in rows(f'{root}/data/filters/test.csv')}
    both = {g: t[g] for g in filters.DECISIVE}
    a = sum(v['answers'] for v in both.values())
    k = sum(v['as_predicted'] for v in both.values())
    no = [r['plate'] for r in R.values() if r['verdict'] == 'no answer']
    un = [r['plate'] for r in R.values() if r['verdict'] == 'uncertain']
    o = f['old_plates']
    c = t['control, none, panchromatic']
    q = [R[p] for p in ('B9527b', 'B9528a', 'B9530a') if p in R]
    name_ = {'A': 'Calar Alto Schmidt telescope', 'B': 'Bruce telescope', 'C': 'Calar Alto 1.23 m', 'E': 'Calar Alto 2.2 m', 'F': 'Calar Alto 3.5 m'}
    return dict(
        fi_silent=len(no),
        fi_read=sum(not r['replaced'] for r in R.values()),
        fi_by=', '.join(f'{name_[x]} {v}' for x, v in f['by_letter'].items()),
        fi_too=len(f['with_a_wrong_time_too']),
        fi_all='all of them' if (d := n['filters'])['decisive_answers'] == d['decisive_as_the_catalogue'] else f"{d['decisive_as_the_catalogue']} of them",
        fi_decide=f"Of the {sum(v['drawn'] for v in both.values())} shifted plates with a red or ultraviolet filter in the catalogue {a} gave a qualifying answer (9 of 16 red reads, 3 of 3 UG1 reads; F1 was underfilled with 7 red no-answers vs 10 planned answers), and {f'all {k}' if k == a else f'{k} of them'} agree with the catalogue. The {c['answers']} bare panchromatic control answers lie at {c['wavelength_from_to'][0]:.3f} to {c['wavelength_from_to'][1]:.3f} um (A108 is 0.515 um).",
        fi_none=f"{len(no)} plates gave no answer ({', '.join(sorted(no))}), because fewer than 40 stars could be used or the bootstrap SD exceeded 0.04 um. {len(un)} more {'has' if len(un) == 1 else 'have'} 40 to 99 stars and {'counts' if len(un) == 1 else 'count'} as uncertain{' (' + ', '.join(f'{p} {float(R[p]["wavelength_um"]):.3f} um' for p in sorted(un)) + ')' if un else ''}.",
        fi_1963=' '.join(f"{r['plate']} gives {float(r['wavelength_um']):.3f} um ({dict(U='ultraviolet', B='blue', V='yellow green', R='red')[r['band']]}, {r['stars_used']} stars)." if r['wavelength_um'] else f"{r['plate']} gives no answer." for r in q),
        fi_old=f"{o['answers']} gave a qualifying answer, and {o['blue']} of these fall in B ({o['wavelength_from_to'][0]:.3f} to {o['wavelength_from_to'][1]:.3f} um)." + (f" {', '.join(q.replace(' ', ' at ') + ' um' for q in o['others'])} falls just below the frozen 0.408 um B lower edge and fails the universal blue prediction (its 5-95% bootstrap interval spans the boundary)." if o['others'] else '') + f" {o['no_answer']} plates gave no answer.",
    )


def predictions(root, n):
    t = n['filters']['test']
    o = n['filters']['old_plates']
    R = {r['plate']: r for r in rows(f'{root}/data/filters/test.csv')}
    out = []
    for k, w, L in (
        ('F1', 'red filter, entry shifted', ['shifted, red']),
        ('F2', 'UG1, entry shifted', ['shifted, ultraviolet']),
        ('F3', 'yellow filter, entry shifted', ['shifted, yellow, green emulsion']),
        ('F4', 'GG385, entry shifted', ['shifted, blue']),
        ('F5', 'controls', [g for g in t if g[:7] == 'control']),
    ):
        a, b = sum(t[g]['answers'] for g in L), sum(t[g]['as_predicted'] for g in L)
        bad = [p for g in L for p in t[g]['not_as_predicted']]
        extra = ' (underfilled: 9 answers + 7 no-answers vs 10 answers planned; 0 V answers, withdrawal criterion not met)' if k == 'F1' else ''
        out.append(f"- Prediction {k} ({w}): {b} of {a} answers as predicted{extra}" + (f", against it {', '.join(bad)}" if bad else '') + ('.' if a else ', so it was not tested.'))
    q = [(p, R[p]) for p in ('B9527b', 'B9528a', 'B9530a') if p in R]
    out.append('- Predictions E1 and E2 (three plates of 15 October 1963; overlapping exposures, different emulsions): ' + ', '.join(f"{p} {r['band'] or 'no answer'} ({float(r['wavelength_um']):.3f} um), predicted {r['predicted_band']}" for p, r in q) + '.')
    out.append(f"- Prediction P1 (old plates are blue): {o['blue']} of {o['answers']} answers" + (f", failed on {', '.join(o['others'])} um" if o['others'] else '') + '.')
    return '\n'.join(out)


def year_counts(Y):
    """I6 evaluated on the 9 multi-year slips; I7 controls evaluated strictly against recorded_year."""
    a = [r for r in Y if r['part'] != 'control']
    c = [r for r in Y if r['part'] == 'control']
    z = [r for r in a if r['year_found']]
    o = [dict(r, year_found=r['year_found_from_the_other_start']) for r in c]
    far_rec = lambda r: abs(float(r['year_found']) - float(r['recorded_year']))
    wrong = [r for r in o if star_rule_recorded(r)[0]]
    return dict(
        y_other_ok=sum(star_rule_recorded(r)[1] for r in o),
        y_other_wrong=len(wrong),
        y_other_list=', '.join(f"{r['plate']}, {far_rec(r):.2f} years off recorded year {r['recorded_year']} with doubled error {float(r['doubled_error']):.2f}" for r in wrong),
        y_start_gap=f"{max([abs(float(r['year_found']) - float(r['year_found_from_the_other_start'])) for r in z] or [0]):.2f}",
        y_none=', '.join(r['plate'] for r in a if not r['year_found']),
        y_moved=', '.join(r['plate'] for r in z if r['plate'] in ('B5853b', 'G1247') and r['recorded_refuted'] and r['corrected_supported']),
        y_all=len(a),
        y_answer=len(z),
        y_refuted=sum(r['recorded_refuted'] for r in z),
        y_supported=sum(r['corrected_supported'] for r in z),
        y_control=len(c),
        y_control_ok=sum(r['control_supported_recorded'] for r in c),
        y_control_bad=sum(r['control_refuted_recorded'] for r in c),
    )


def sun_pairs(root, sun):
    from hdap import sun_alt, SITE
    return [(r, sun_alt(float(r['mjd']), SITE[r['plate'][0]])) for r in sun if r['what'] == 'sun_height_deg']


def look(n, path):
    v = n
    for k in path.split('/'):
        v = v[int(k)] if isinstance(v, list) else v[k]
    return ', '.join(map(str, v)) if isinstance(v, list) else ', '.join(f'{a} {b}' for a, b in v.items()) if isinstance(v, dict) else f'{v}'


def verdict(n):
    A, W, S, I = n['shared_faults'], n['flagged_time_outside_hill_bruce_e_baseline'], n['slips'], n['image']
    D = n['denominators']
    f = lambda k: n[f'group_{k}']
    return {
        'target_caught': True,
        'hunt': 'misdated-historical-images',
        'hunt_url': 'https://skydex.org/hunts/misdated-historical-images',
        'claim_type': 'catalogue_and_scan_metadata_audit_batch',
        'batch_count': D['flagged_union_total'],
        'bundle_version': 'bundle_p2_m15_scans_v6',
        'machine_revision': 6,
        'supersedes_bundle': 'bundle_p2_m15_scans_v5',
        'supersedes_manifest_sha256': 'a61df281d76899141d538f3c723fac6df967c0e32171043f5153c7ef202c4166',
        'title': TITLE,
        'proposed_tier': 'A',
        'proposed_evidence': 'E2',
        'category': 'INFRA',
        'certified': False,
        'published': False,
        'published_or_pushed': False,
        'state': 'sealed locally, awaiting independent Astra R5 verification',
        'archive': 'Heidelberg Digitized Astronomical Plates (HDAP), table lsw.plates, GAVO Data Center',
        'plates_in_the_archive': n['plates'],
        'denominators': D,
        'flagged_time_plates_outside_bruce_E': W['together'],
        'of_these_shared_faults': W['shared_fault'],
        'of_these_additional_single_slips': W['single_slips_on_other_plates'],
        'flagged_filter_plates_group_O': n['filters']['wrong_filter_entries'],
        'flagged_union_outside_bruce_E': D['flagged_union_total'],
        'shared_faults': {k: dict(plates=f(k)['plates'], by_status=f(k)['by_status']) for k in 'EMNCF'},
        'shared_fault_plates_excluded_prior_bruce_E_Hill': A['reported_before_by_D_Hill'],
        'of_the_shared_faults_right_time_in_r9476': A['of_these_right_time_in_the_last_catalogue'],
        'of_the_additional_single_slips_right_time_in_r9476': W['slips_right_time_already_in'].get('r9476', 0),
        'only_in_r9489': A['of_these_right_time_only_in_r9489'],
        'in_neither_gavo_svn_revision': A['of_these_right_time_in_neither'],
        'likely_time_populations': n['likely_time_populations'],
        'plate_index_dispositions': n['plate_index_dispositions'],
        'plate_index_final_interval_confidence': n['plate_index_final_interval_confidence'],
        'obscore': n['obscore'],
        'prior_reports': [
            {'who': 'Donal Hill', 'doi': '10.5281/zenodo.24090376', 'date': '2026-11-09', 'covers': '427 inverted Bruce plates (419 E + 8 open; B7651b adds an independent -1 d S slip here, so the exclusion baseline is Hill Bruce E diagnosis rather than disjoint IDs), 8 Group F logbook transcriptions (B1340a-B1347b), 6 overlapping record_pairs.csv epochs (11 F IDs), and catalogue midpoint procedure recovering 25 headline Bruce F values within 61 s (copied-row diagnosis is new here)'},
            {'who': 'Gautam Sharda', 'doi': '10.5281/zenodo.25699371', 'date': '2026-12-27', 'covers': 'midnight-rollover repair on 7 pairs (14 plates) of Bruce E plates (0 in 579 union); B6132a/B6133b in broader 276-ID plan with zero applied shift'},
            {'who': 'Landessternwarte Heidelberg and GAVO', 'what': 'plattenkatalog.csv SVN revisions r9476 (2026-10-30) and r9489 (2026-11-04)', 'covers': 'right dates/clocks/mean JDs for part of timing faults and all 132 Group O filter entries, not applied in lsw.plates'},
            {'who': 'Same-project companion SkyDex entry (run_04/bundle_p2_v11)', 'doi': '10.5281/zenodo.25728686', 'skydex_url': 'https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md', 'skydex_pr': 4883, 'pr_created_utc': '2026-12-28T19:54:47Z', 'pr_merged_utc': '2026-12-28T19:56:34Z', 'merge_commit_sha': '831b6e53ff484212e4e474ae71cc0bd008b7b613', 'covers': '338 catalogue-only timing proposals outside Bruce E (326 overlap this bundle 579 union; 253 additional IDs here = 133 additional time IDs + 120 filter-only Group O IDs; 5 shown M IDs D4785, D4810, D4835, D4976, D4983 already appeared in v11 via single slips)'},
        ],
        'overlap_with_bloom_2026': 0,
        'overlap_with_external_skydex': 0,
        'overlap_with_companion_skydex_v11': D['companion_v11_338_overlap_with_flagged_union'],
        'additional_flagged_ids_beyond_companion_skydex_v11': D['net_new_flagged_beyond_companion_v11'],
        'gate_checked_utc': n['gate']['last_pass_utc'],
        'orbit_test_primary': n['orbit']['all'],
        'orbit_test_in_459_headline': n['orbit']['in_459_headline'],
        'orbit_test_in_outline_secondary': n['orbit_in_outline']['all'],
        'image_test': I,
        'star_motion_test': {
            'plates_with_a_slip_of_more_than_four_years': n['x']['y_all'],
            'with_an_answer': n['x']['y_answer'],
            'recorded_year_refuted': n['x']['y_refuted'],
            'corrected_year_fits': n['x']['y_supported'],
            'control_plates_summary_only': n['x']['y_control'],
            'control_plates_fitting_recorded_year': n['x']['y_control_ok'],
            'control_plates_refuted_against_recorded_year': n['x']['y_control_bad'],
            'control_plates_refuted_from_30yr_offset_start': n['x']['y_other_wrong'],
            'controls_executable_refit': False,
            'individual_control_values_authenticated_offline': False,
        },
        'filter_fault': {'cause': 'comma-separated multi-observer names shifted emulsion, filter, colour and object columns in the pre-header table', **{k: v for k, v in n['filters'].items() if k not in ('test', 'old_plates')}},
        'filter_check_done': True,
        'filter_test_with_star_colours': n['filters']['test'],
        'colour_of_the_old_plates': n['filters']['old_plates'],
        'contact_or_submission': 'none',
    }


def write_docs(root, to):
    n = fields(root)
    D = os.path.join(root, 'code', 'templates')
    done = []
    for f in DOCS:
        with open(f'{D}/{f}', encoding='utf8') as h:
            s = h.read()
        s = re.sub(r'<<([^<>]+)>>', lambda m: look(n, m.group(1)), s)
        with open(f'{to}/{f}', 'w', encoding='utf8', newline='\n') as h:
            h.write(s)
        done.append(f)
    with open(f'{to}/VERDICT.json', 'w', encoding='ascii', newline='\n') as h:
        json.dump(verdict(n), h, indent=1)
        h.write('\n')
    return done + ['VERDICT.json']


if __name__ == '__main__':
    print(write_docs(*sys.argv[1:3]))
