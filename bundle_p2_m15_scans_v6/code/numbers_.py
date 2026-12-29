"""All numbers of the report, counted from the plates (outputs/numbers.json)"""
import collections
from hdap import *

C = collections.Counter
K_ = lambda c: {' / '.join(map(str, k)) if isinstance(k, tuple) else str(k): v for k, v in sorted(c.items())}


def ids(L):
    return {x['plate'] for x in L}


def mid(v):
    return float(np.median(v)) if v else -1.0


def julian(x):
    k = x['cat']
    if not k or not k['jd_mean']:
        return 'none'
    t = float(k['jd_mean']) - 2400000.5
    near = lambda m: abs(t - m) * 1440 < 2
    return 'right' if near(x['cor']) else 'as in the archive' if near(x['rec']) else 'one day too late' if near(x['cor'] + 1) else 'other'


def numbers(P, S, ser, tw, own, found, moved, skip, twin_no, T, late, pub, ck):
    from build import census, donor_controls, control, correction, close
    n = lambda L: len(ids(L))
    one = lambda L: list({x['plate']: x for x in L}.values())
    al = lambda x, m: sun_alt(m, SITE[x['tel']])
    g = {k: [x for x in P if x['group'] == k] for k in GROUPS + ('E?',)}
    E, M, N, G, F, U = (g[k] for k in ('E', 'M', 'N', 'C', 'F', 'E?'))
    Z = [x for x in E + M + N + G + F if not x['status'].startswith('clock of another')]
    lost = [x for x in F if x['status'].startswith('clock of another')]
    shown = [x for x in Z if x['status'].startswith('shown')]
    old = lambda x: x['group'] == 'E' and x['tel'] == 'B'
    Sl = [x for x in P if 'slip' in x]
    Ss = [x for x in Sl if x['slip']['status'] == 'shown']
    new = [x for x in shown if not old(x)]
    day = lambda x: x['s'].strftime('%Y-%m-%d')
    span = lambda L: [min(day(x) for x in L), max(day(x) for x in L)]
    pos = lambda x, m: S.near(x, m) if x['tel'] in 'BDG' and m is not None else []
    base = lambda L: dict(
        rows=len(L),
        plates=n(L),
        first_and_last_recorded_date=span(L),
        by_telescope=K_(C(TEL[x['tel']] for x in one(L))),
        by_status=K_(C(x['status'] for x in one(L))),
        with_own_published_positions=n([x for x in L if pos(x, x['cor'])]),
        with_positions_at_the_recorded_time=n([x for x in L if pos(x, x['rec'])]),
        right_time_already_in=K_(C(x['public'] or 'neither' for x in one(L))),
        sun_up_at_recorded_middle=n([x for x in L if al(x, x['rec']) > 0]),
        sun_up_at_corrected_middle=n([x for x in L if x['cor'] is not None and al(x, x['cor']) > 0]),
    )
    minus = lambda x, k: bool(x['cat']) and '-' in x['cat'][k]
    vals = [(x['plate'], signed(x['cat'][k]) / 60) for x in P if x['tel'] == 'D' for k in ('start', 'end') if minus(x, k)]
    run = [x for x in P if x['tel'] == 'G' and 383 <= number(x['plate']) <= 792]
    blk = [x for x in run if 498 <= number(x['plate']) <= 746]
    kind = lambda x: 'only 12 h later' if not possible(x, x['rec']) and possible(x, x['rec'] + .5) else 'only as recorded' if possible(x, x['rec']) and not possible(x, x['rec'] + .5) else 'both' if possible(x, x['rec']) else 'neither'
    late24 = [x for x in P if x['tel'] == 'G' and x['cat'] and not x['two'] and x['days'] == 0 and x['s'].year <= 1902 and (signed(x['cat']['ut_mean']) or 0) >= 86400 and 0 <= (signed(x['cat']['start']) or 0) < 43200]
    only = lambda L, a, b: n([x for x in L if pos(x, a(x)) and not pos(x, b(x))])
    old18 = [x for x in P if not x['group'] and minus(x, 'start')]
    joined = lambda L: [x for x in L if ser.joined(x)]
    heads = [x for x in P if x['head']]
    same = lambda x: all(x['head'][a] == x['cat'][b] or signed(x['head'][a]) == signed(x['cat'][b]) for a, b in (('tm_start', 'start'), ('tm_end', 'end')))
    tm = [(float(x['obscore_t_min']), float(x['obscore_t_max']), (mjd(x['cs']), mjd(x['ce'])) if x['cs'] is not None else None) for x in P]
    med = lambda L: [round(float(np.median(L)), 2), round(float(np.percentile(np.abs(L), 68)), 2), round(float(np.percentile(np.abs(L), 95)), 2)] if len(L) else []
    e_prev = [(x['plate'], i) for x in E if x['tel'] in 'BDG' for i in S.near(x, x['cor'] - 1) if i not in {j for q in own.values() for j in q}]
    cc = [r for r in ck if r[5] != '']
    both = lambda L: ids(L) & ids(Sl)

    # Detailed Group N run-level breakdown
    N_run_shown = [x for x in N if x['status'] == 'shown, run-level support']
    N_run_join = [x for x in N_run_shown if ser.joined(x)]
    N_run_cat = [x for x in N_run_shown if x['days'] == 1]
    N_run_either = ids(N_run_join) | ids(N_run_cat)
    N_run_only = ids(N_run_shown) - N_run_either
    N_below_zero_sun = sorted(ids([x for x in N if al(x, x['rec']) <= 0]))
    N_target_below_zero = sorted(ids([x for x in N if x['ra'] is not None and altitude(x['ra'], x['de'], x['rec'], SITE['G']) < 0]))
    N_margin_only = sorted(set(N_below_zero_sun) - set(N_target_below_zero))
    N_last = max(blk, key=lambda x: number(x['plate']))

    # Detailed Group F pre/post-veto & D4737 breakdown
    F_both_clocks = sorted(ids([x for x in F if x['cor'] is not None and pos(x, x['cor']) and pos(x, x['rec'])]))
    F_above_post = n([x for x in F if x['donor']['rows'] > 0])
    F_same_jd = sorted(ids([x for x in F if x['donor']['rows'] == 0]))

    # Detailed MPC witness denominators
    pub_distinct_lines = len({S.line[i] for _, i, _, _ in pub})
    pub_fault_plate_pairs = len({(g_, x['plate']) for x, _, g_, _ in pub})

    return {
        'rows': len(P),
        'plates': n(P),
        'plates_twice_in_the_table': len(P) - n(P),
        'first_and_last_date': [min(day(x) for x in P if x['s'].year > 1880), max(day(x) for x in P if x['s'].year < 2005)],
        'starts_before_1887': sorted(x['plate'] for x in P if x['s'].year < 1887),
        'by_telescope': K_(C(TEL[x['tel']] for x in one(P))),
        'rows_with_a_filter_entry': sum(bool(x['filter']) for x in P),
        'plates_with_a_shared_fault_and_a_filter_entry': n([x for x in Z if x['filter']]),
        'rows_with_a_catalogue_row': sum(bool(x['cat']) for x in P),
        'plates_without_a_catalogue_row': sorted(ids([x for x in P if not x['cat']])),
        'scan_headers_read': len(heads),
        'scan_headers_that_differ_from_the_catalogue_clock_by_more_than_300_s': sorted(x['plate'] for x in heads if x['cat'] and not same(x) and apart_h(x) > 300),
        'published_positions_024': len(S.t),
        'published_positions_by_part': K_(C(S.part)),
        'published_positions_with_fractional_minutes_or_less': sum(not precise(l) for l in S.line),
        'date_obs_is_the_mean_of_the_recorded_times': sum(abs(x['rec'] - (mjd(x['s']) + mjd(x['e'])) / 2) * DAY < 1.5 for x in P),
        'group_E': dict(
            base(E),
            bruce=n([x for x in E if x['tel'] == 'B']),
            others=n([x for x in E if x['tel'] != 'B']),
            bruce_ending_before_start_all=n([x for x in E + U if x['tel'] == 'B']),
            new_day_not_marked=n([x for x in E if not minus(x, 'end')]),
            new_day_not_marked_by_telescope=K_(C(TEL[x['tel']] for x in one(E) if not minus(x, 'end'))),
            end_below_zero=n([x for x in E if minus(x, 'end')]),
            end_below_zero_by_telescope=K_(C(TEL[x['tel']] for x in one(E) if minus(x, 'end'))),
            exact_within_61_s=n([x for x in E if abs(x['gap']) * 60 <= 61]),
            others_by_status=K_(C(x['status'] for x in one(E) if x['tel'] != 'B')),
            lowest_sun_at_recorded_middle=round(min(al(x, x['rec']) for x in E), 2),
            highest_sun_at_corrected_middle=round(max(al(x, x['cor']) for x in E), 2),
            a_day_earlier_not_explained_5_min_4_deg=len(e_prev),
            these_plates=sorted({p for p, _ in e_prev}),
            unsolved=n(U),
            unsolved_and_in_no_other_list=sorted(ids([x for x in U if x.get('slip', {}).get('status') != 'shown'])),
        ),
        'group_M': dict(
            base(M),
            first_and_last_plate=[min(ids(M), key=number), max(ids(M), key=number)],
            joined_to_a_plate_of_the_same_field=n(joined(M)),
            longest_gap_min=round(max(ser.joined(x)[1] for x in joined(M)), 1),
            with_neither=sorted(ids([x for x in M if not ser.joined(x) and not pos(x, x['cor'])])),
            other_plates_with_a_start_below_zero=n(old18),
            of_these_by_telescope=K_(C(TEL[x['tel']] for x in one(old18))),
            of_these_dates=span(old18),
            of_these_joined_at_the_recorded_time=n(joined(old18)),
            of_these_with_positions_at_the_recorded_time=n([x for x in old18 if own.get(x['file'])]),
            of_these_with_neither=sorted(ids([x for x in old18 if not own.get(x['file']) and not ser.joined(x)])),
            walz_clock_values_below_zero=dict(values=len(vals), plates=len({p for p, _ in vals}), lowest_min=round(min(v for _, v in vals), 2), highest_min=round(max(v for _, v in vals), 2)),
        ),
        'group_N': dict(
            base(N),
            run_G498_to_G746=K_(C(kind(x) for x in blk)),
            run_plates=n(blk),
            run_actual_last_archived_plate=N_last['plate'],
            run_actual_last_archived_date=day(N_last),
            before_and_after_G383_to_G792=K_(C(kind(x) for x in run if x not in blk)),
            run_plates_in_other_groups={x['plate']: x['group'] for x in blk if x['group'] != 'N'},
            shown_with_own_mpc=n([x for x in N if x['status'] == 'shown']),
            shown_run_level_support=n(N_run_shown),
            run_level_with_strict_join=n(N_run_join),
            run_level_with_r9476_date_advance=n(N_run_cat),
            run_level_with_join_or_date_advance=len(N_run_either),
            run_level_without_plate_discriminator=len(N_run_only),
            strict_int_s_joins_total=n(joined(N)),
            archived_below_zero_sun_and_above_zero_target_margins=N_margin_only,
            archived_target_below_zero=N_target_below_zero,
            catalogue_date_is_the_corrected_date_and_not_the_archive_date=n([x for x in N if x['days'] == 1 and x['cat']['date'] == iso(x['cs'])[:10]]),
            corrected_time_after_midnight=n([x for x in N if iso(x['cs'])[:10] != day(x)]),
            published_positions_12_h_later=sum(len(pos(x, x['rec'] + .5)) for x in N),
            published_positions_12_h_earlier=sum(len(pos(x, x['rec'] - .5)) for x in N),
            highest_sun_at_corrected_middle=round(max(al(x, x['cor']) for x in N), 2),
        ),
        'group_C': dict(
            base(G),
            plate_order_better=n([x for x in G if ser.wrong(x, x['cor'], skip) < ser.wrong(x, x['rec'], skip)]),
            plate_order_worse=n([x for x in G if ser.wrong(x, x['cor'], skip) > ser.wrong(x, x['rec'], skip)]),
            positions_only_at_the_corrected_time=only(G, lambda x: x['cor'], lambda x: x['rec']),
            control_same_clock_style_same_date=n(late24),
            control_positions_only_at_the_recorded_time=only(late24, lambda x: x['rec'], lambda x: x['rec'] + 1),
            control_positions_only_a_day_later=only(late24, lambda x: x['rec'] + 1, lambda x: x['rec']),
            control_the_plates=sorted(ids([x for x in late24 if pos(x, x['rec'] + 1) and not pos(x, x['rec'])])),
        ),
        'group_F': dict(
            base(F),
            sources=len({x['donor']['plate'] for x in F}),
            pre_veto_above_row_candidates=F_above_post + 1,
            vetoed_by_archived_mpc=['G973'],
            post_veto_above_row=F_above_post,
            same_jd_via_D4441=F_same_jd,
            right_time_known=n([x for x in F if x['cor'] is not None]),
            right_time_not_known=sorted(ids([x for x in F if x['cor'] is None and not x['two']]), key=lambda p: (p[0], number(p))),
            several_nights=sorted(ids([x for x in F if x['two']])),
            rows_above=K_(C(x['donor']['rows'] for x in one(F))),
            years_between_the_plates_up_to=max(abs(int(x['donor']['date'][:4]) - x['s'].year) for x in F),
            positions_at_corrected_time=n([x for x in F if x['cor'] is not None and pos(x, x['cor'])]),
            positions_only_at_the_corrected_time=only([x for x in F if x['cor'] is not None], lambda x: x['cor'], lambda x: x['rec']),
            positions_at_both_clocks=F_both_clocks,
            exposure_fits_the_catalogue_interval_and_not_the_archive=n([x for x in F if x['gap'] is not None and abs(x['gap']) * 60 <= 61 and abs(x['span'] % 86400 - x['exp']) > 61]),
            found_with_other_rows=donor_controls(P),
        ),
        'julian_date_in_the_last_catalogue': {k: K_(C(julian(x) for x in g[k] if x['cor'] is not None)) for k in GROUPS},
        'shared_faults': dict(
            plates=n(Z),
            shown=n(shown),
            likely=n(Z) - n(shown),
            not_counted_clock_of_another_plate_right_time_not_known=n(lost),
            reported_before_by_D_Hill=n([x for x in Z if old(x)]),
            outside_hill_bruce_e_baseline=n([x for x in Z if not old(x)]),
            outside_hill_bruce_e_baseline_and_shown=n(new),
            of_these_right_time_in_the_last_catalogue=n([x for x in new if x['public'] == 'r9476']),
            of_these_right_time_only_in_r9489=n([x for x in new if x['public'] == 'r9489']),
            of_these_right_time_in_neither=n([x for x in new if not x['public']]),
            of_these_exposures_of_several_nights=sorted(ids([x for x in new if x['two']])),
            in_two_groups=sum(len(ids(g[a]) & ids(g[b])) for i, a in enumerate(GROUPS) for b in GROUPS[i + 1:]),
            with_a_single_slip_too=sorted(both(Z)),
            start_moves_to_another_date=n([x for x in Z if x['cs'] and x['cor'] is not None and iso(x['cs'])[:10] != day(x)]),
        ),
        'slips': dict(
            by_status=K_(C(x['slip']['status'] for x in one(Sl))),
            shown_by=K_(C(x['slip']['by'] for x in one(Ss))),
            shown_changes=K_(C(x['slip']['text'] for x in one(Ss))),
            likely_by=K_(C(x['slip']['by'] for x in one(Sl) if x['slip']['status'] == 'likely')),
            open=sorted(ids([x for x in Sl if x['slip']['status'] == 'open'])),
            shown_with_the_right_date_in_the_last_catalogue=n([x for x in Ss if 'catalogue' in x['slip']['by']]),
            shown_right_time_already_in=K_(C(x['slip']['public'] or 'neither' for x in one(Ss))),
            reciprocal_twin_pairs=len(tw) // 2,
            twins_with_other_dates=len(twin_no) // 2,
            wrong_by_200_days_or_more=n([x for x in Ss if abs(x['slip']['days']) >= 200]),
            archive_right_and_catalogue_wrong=sorted(ids([x for x in P if x.get('against')])),
            exposures_of_several_nights=sorted(ids([x for x in Ss if x['two']])),
        ),
        'flagged_time_outside_hill_bruce_e_baseline': dict(
            shared_fault=n(new),
            single_slips_on_other_plates=len(ids(Ss) - ids(new)),
            together=len(ids(Ss) | ids(new)),
            slips_right_time_already_in=K_(C(x['slip']['public'] or 'neither' for x in one(Ss) if x['plate'] not in ids(new))),
            single_slips_on_plates_of_D_Hill=sorted(ids(Ss) & ids([x for x in Z if old(x)])),
            with_own_published_positions=len({x['plate'] for x in new if pos(x, x['cor'])} | {x['plate'] for x in Ss if x['slip']['lines']}),
        ),
        'open_points': dict(
            plates=n([x for x in Z if x['open']]),
            other_clock_in_a_catalogue=sorted(ids([x for x in Z if 'clock' in x['open']])),
            named_object_outside_the_field=sorted(ids([x for x in Z if 'lies' in x['open']])),
        ),
        'slip_control': dict(
            real_clock=[len(found), sum(v[1] > 1 for v in found.values()), sum(v[0] for v in found.values())],
            clock_moved_by_min={str(o): [len(v), sum(r[1] > 1 for r in v.values()), sum(r[0] for r in v.values())] for o, v in moved.items()},
            meaning='plates with a hit, with two or more asteroids, accepted',
        ),
        'after_midnight_order_test': K_(T),
        'census_not_seen_before': census(P, S, 'NUC'),
        'census_development': census(P, S, 'D'),
        'census_all': census(P, S, 'DNUC'),
        'median_and_68_and_95_per_cent_of_the_difference_min': {a or 'no fault': med([(S.t[i] - x['cor']) * 1440 for x in P if x['group'] == a and x['tel'] in 'BDG' for i in S.near(x, x['cor'])]) for a in GROUPS + ('',)},
        'clock_corrections': dict(
            rows=len(ck),
            plates=len({r[0] for r in ck}),
            by_telescope=K_(C(TEL[r[0][0]] for r in ck)),
            smallest_and_largest_s=[min(r[3] for r in ck), max(r[3] for r in ck)],
            dates=[min(r[1] for r in ck)[:10], max(r[1] for r in ck)[:10]],
            plates_with_published_positions=len(cc),
            median_distance_archive_min=round(mid([abs(float(r[5])) for r in cc]), 2),
            median_distance_catalogue_min=round(mid([abs(float(r[6])) for r in cc]), 2),
            catalogue_nearer=sum(abs(float(r[6])) < abs(float(r[5])) for r in cc),
            of_60_s_and_more=[sum(r[3] >= 60 for r in cc), sum(r[3] >= 60 and abs(float(r[6])) < abs(float(r[5])) for r in cc)],
        ),
        'obscore': dict(
            rows=len(tm),
            at_half_a_day=sum(a % 1 == .5 and b % 1 == .5 for a, b, _ in tm),
            zero_length=sum(a == b for a, b, _ in tm),
            end_before_start=sum(b < a for a, b, _ in tm),
            longer_than_zero=sum(b > a for a, b, _ in tm),
            contain_intermediate_cs_ce_excl_unknown=sum(b > a and iv is not None and a <= iv[0] and b >= iv[1] for a, b, iv in tm),
        ),
        'matches_listed': len(pub),
        'matches_fault_plate_pairs': pub_fault_plate_pairs,
        'matches_distinct_mpc_lines': pub_distinct_lines,
        'plates_with_published_positions_at_their_time': n([x for x in P if own.get(x['file'])]),
    }


def apart_h(x):
    a = [signed(x['head'][k]) for k in ('tm_start', 'tm_end')]
    b_cat = clock(x['cat'])
    return 0 if None in a or b_cat is None else apart_s([v % 86400 for v in a], b_cat)
