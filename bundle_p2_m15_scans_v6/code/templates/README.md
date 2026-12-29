# Heidelberg plates with a wrong recorded time or a wrong filter (Revision 6)

Local evidence package (`bundle_p2_m15_scans_v6`, `machine_revision = 6`) for the SkyDex hunt `misdated-historical-images`, sealed on 29 December 2026. Proposed class: **A . E2 . [INFRA]** for the reproducible catalogue of discrepancies, transformations, and measured sample performance. Private local build (`published = false`, `published_or_pushed = false`, `certified = false`).

**In one paragraph.** Rejoining the Heidelberg Digitized Astronomical Plates archive (`GAVO TAP lsw.plates`: <<rows>> rows, <<plates>> unique plates) against GAVO SVN `plattenkatalog.csv` (`r9476` and `r9489`), MPC station 024 observations, JPL Horizons DE441 orbits, and scan-level pixel samples flags **<<denominators/flagged_union_total>> distinct HDAP plates** outside Donal Hill's <<shared_faults/reported_before_by_D_Hill>> Bruce Group E diagnosis (`<<denominators/time_only>>` time-only + `<<denominators/filter_only>>` filter-only + `<<denominators/time_and_filter_overlap>>` both): `<<denominators/time_flagged_total>>` time flags (`<<flagged_time_outside_hill_bruce_e_baseline/shared_fault>>` shared faults across E, M, N, C, F + `<<flagged_time_outside_hill_bruce_e_baseline/single_slips_on_other_plates>>` additional single slips) and `<<denominators/filter_flagged_total>>` comma-shifted filter entries (Group O). Because `<<x/N_run>>` Group N plates rest on run-level `+12 h` convention support rather than own MPC positions (`<<x/N_run_disc>>` also have a strict integer-second join or `r9476` date advance, `<<x/N_run_only>>` are run-level-only, and 3 of those 83 (`G707`, `G709`, `G711`) independently carry a `shown` `+1 month` single slip), we also report the stricter plate-specific time subsets (`<<denominators/time_excl_run_level_only_N>>` excluding the 80 run-level-only N rows without a `shown` single slip -> `<<denominators/flagged_union_excl_run_level_only_N>>` union; `<<denominators/time_excl_all_non_mpc_N>>` excluding all 100 non-MPC N rows without a `shown` single slip -> `<<denominators/flagged_union_excl_all_non_mpc_N>>` union). Against our own companion catalogue-only SkyDex entry (`hdap-heidelberg-catalogue-timing-audit.md`, PR `#4883`, created `2026-12-28T19:54:47Z`, merged `2026-12-28T19:56:34Z`, `338` plates from `bundle_p2_v11`), `<<denominators/companion_v11_338_overlap_with_flagged_union>>` plates overlap and **`<<denominators/net_new_flagged_beyond_companion_v11>>` flagged IDs are additional here** (`133` additional time IDs + `120` filter-only Group O IDs, plus all scan-level Tests 3-5).

![Published MPC 024 times relative to the archive midpoint](figures/fig1_published_times.svg)

## Where to look

| File | What it is |
|---|---|
| `REPORT.md` | full finding, methods, measured performance, explicit failures, and scope limits (Line 1: `A . E2 . [INFRA]`) |
| `outputs/plate_index.csv` | unified per-plate index (one row per unique plate, `<<plates>>` rows): composed final endpoints or explicit nulls, uncertainty class, audit trail, prior-work crosswalk, open points, and dispositions for all populations |
| `outputs/corrections.csv` | archive rows with a shared timing fault (`E`, `M`, `N`, `C`, `F`, `E, not solved`), status, grounds, and exact integer-second joins |
| `outputs/single_slips.csv` | single-plate date/clock slips (`shown`, `likely`, `open`) |
| `outputs/filter_corrections.csv` | <<filters/wrong_filter_entries>> Group O shifted-filter plates with intended r9476 filter, emulsion, observers, and colour-proxy verdicts |
| `outputs/checked_plates.csv` | row-level summary across all <<rows>> archive rows |
| `outputs/published_matches.csv` | <<matches_listed>> MPC 024 witness rows (`<<matches_fault_plate_pairs>>` fault/plate pairs, `<<matches_distinct_mpc_lines>>` distinct lines) |
| `outputs/clock_corrections.csv` | Wolf plates with slow archive clocks up to <<clock_corrections/smallest_and_largest_s/1>> s (not counted in the 579 union) |
| `receipts/prior_work_crosswalk.csv` | plate-by-plate crosswalk against Hill (`24090376`), Sharda (`25699371`), GAVO `r9476`/`r9489`, Bloom (`blinddate`), SkyDex external entries, and companion `hdap-heidelberg-catalogue-timing-audit.md` |
| `figures/` | four deterministic SVGs (`fig1` published times, `fig2` copied clocks incl. D4737 archived hit, `fig3` scan stamps, `fig4` Gaia colour-proxy) |
| `COLUMNS.md` | exact column definitions, integer-second join tie rule, uncertainty classes, and input schema notes |
| `RED_TEAM_AUDIT.md` | adversarial audit, explicit failed predictions, and open limitations |
| `GATE_V0_REPORT.md` | live Gate V0 check (`<<gate/last_pass_utc>>`) and complete prior-work accounting |
| `VERDICT.json` | machine summary (`claim_type`, `batch_count`, exact denominators, `published_or_pushed = false`) |

## Check it offline

    OPENBLAS_NUM_THREADS=1 python -I -B verify_offline.py --pin SHA256_OF_SHA256SUMS.txt

Requires Python 3.10+, NumPy, and SciPy, with zero network access. `verify_offline.py` verifies lexical ancestors, strict LF `SHA256SUMS.txt`, single-link plain files, NTFS streams (failing closed on unexpected stream errors), zero caches (`__pycache__`, `.pyc`, `.pyo`), and bundle size `< 40,000,000 B`, copies verified bytes into an isolated temp directory, and runs `code/checks.py`: strict LF-dialect CSV quoting/widths, strict RFC 8259 JSON plus finite binary64/key-uniqueness/Unicode scalar checks, table-scoped canonical date & UT component checks (`100,476` clock tokens), full byte-for-byte rebuild of `outputs/`, `figures/`, and docs, second independent count, strict multiset JPL Horizons verification (primary + secondary in-outline), bound Gate V0 excerpt checks, complete **68-plate serial asteroid scan replay** (registered + equal-budget `refine=20` null sensitivity), **I7 stellar clock summary check against recorded years**, complete **134-plate filter & 40-resample bootstrap replay**, draw-order replay (`code/draw_replay.py`), and comprehensive planted-fault regressions. First verify `verify_offline.py` against its own digest in `SHA256SUMS.txt`: a script cannot vouch for itself.

## Lineage in `run_04/`

- `bundle_p2` through `bundle_p2_v11`: catalogue-only timing audit line (`bundle_p2_v11` certified `ASTRA_CERTIFIED_P2_EUREKA` in Astra R11 and published as `https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md`, PR `#4883`, merged `2026-12-28T19:56:34Z`, Zenodo `10.5281/zenodo.25728686`, `338` proposals outside Bruce E). Left 100% untouched.
- `bundle_p2_m15_scans_v2`: prior scan+filter package (`SHA256SUMS.txt` digest `194a61021795116fcd8a3586bc2b5f83d3e8949fc5b17d5c76db85688a329617`). Left 100% untouched.
- `bundle_p2_m15_scans_v3`: prior revision 3 (`SHA256SUMS.txt` digest `a53b6b4470f123532c8f7a3562dc1c100532a3ea9cbd2b56c1d30fa0f3340cad`). Left 100% untouched.
- `bundle_p2_m15_scans_v4`: prior revision 4 (`SHA256SUMS.txt` digest `80179ec0ebcd6de2011ae08f16b52781049082bf1f05414421e8519103a3c29b`). Left 100% untouched.
- `bundle_p2_m15_scans_v5`: prior revision 5 (`SHA256SUMS.txt` digest `a61df281d76899141d538f3c723fac6df967c0e32171043f5153c7ef202c4166`). Left 100% untouched.
- `bundle_p2_m15_scans_v6` (this folder): immutable successor closing the sole Gate attribution wording item of `ASTRA_R4_JOSH_M15_SCANS_V5_AUDIT.md`.
