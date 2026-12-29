# What the tables contain

All times are UT (`ISO-8601` `YYYY-MM-DDTHH:MM:SS` or `YYYY-MM-DD`). MJD is the modified Julian date. Every table in `outputs/` is generated deterministically by `code/build.py` from `data/` and `receipts/prior_work_crosswalk.csv`.

## outputs/plate_index.csv (unified per-plate data model)
One row per unique plate ID in HDAP (`<<plates>>` rows; duplicate archive rows are grouped in `source_files` with `source_row_count = 2`). Sequential fixes (`B7651b`, `D5128`, `G707`, `G709`, `G711`, `G722`, plus likely-S compositions `B8216b`, `B8260a`, `B8261b`) are composed **once** into `final_start_ut`, `final_end_ut`, `final_middle_mjd`. Multi-night F (7), unknown-clock F (13), open single slips (3), unresolved failed-screen plates (7: `B422a`, `B423b`, `B9092a`, `B9093b`, `D73`, `E167`, `G1833`), and 25 of 26 unsolved `E?` plates carry explicit empty/null final endpoints (`G1276` is the sole documented `E?` exception with an independent `shown` `r9476` single-slip substitution, `604 s` vs `600 s` logged = `0.03 min` half-gap).
- `plate`, `source_files`, `source_row_count`, `archive`, `archive_read_date`, `telescope`: plate identity and archive provenance.
- `population_disposition`: mutually exclusive disposition across all `<<plates>>` unique plates (`flagged_time_and_filter`, `flagged_time_only`, `flagged_filter_only`, `prior_bruce_E_Hill`, `time_likely_only`, `copied_clock_right_time_unknown`, `time_unsolved_or_open`, `unresolved_impossible_time`, `passed_agrees_with_mpc`, `passed_no_fault_seen`).
- `in_579_flagged_union`, `in_459_time_union`, `in_time_excl_run_level_only_N`, `in_time_excl_all_non_mpc_N`, `in_companion_v11_338`, `net_new_beyond_v11_338`: exact set-membership indicators (`yes`/`no`).
- `time_fault_groups`, `filter_fault_group`, `time_status`, `final_interval_confidence`, `time_evidence`: combined fault tags (`+` denotes multiple groups), defective-field status, separate confidence in the final composed interval (distinguishing `shown_plate_specific`, `shown_plate_specific_with_open_conflict` e.g. `D5128`, `mixed_component_final_interval_likely` e.g. `B8216b`/`G722`, `shown_first_exposure_of_multinight` for the 4 shown rows `G1262`/`G1263`/`G1381`/`G1382`, `likely_first_exposure_of_multinight_with_open_conflict` for the 2 likely rows `G701`/`G702`, `shown_run_level_support`, `likely_only`, and explicit null/unresolved classes; enforced by a whole-index status-vs-confidence invariant across all 19,591 rows), and evidence summary.
- `raw_start_ut`, `raw_end_ut`, `raw_middle_mjd`: archived values from `lsw.plates`.
- `final_start_ut`, `final_end_ut`, `final_middle_mjd`: final composed endpoints (or explicit blank/null where no single interval is established).
- `time_units`, `time_uncertainty_class`, `sequential_composition_audit`: explicit units, error/uncertainty class (referencing baseline `68% = <<median_and_68_and_95_per_cent_of_the_difference_min/no fault/1>> min`, `95% = <<median_and_68_and_95_per_cent_of_the_difference_min/no fault/2>> min` scatter plus half span gap or competing-clock flag), and step-by-step audit trail for composed fixes, multi-night/unknown/open plates, and all 12 O-intersections.
- `raw_filter`, `final_filter`, `filter_status`, `filter_evidence`: Group O filter fields.
- `open_points`: all 28 open-point flags (competing catalogue clocks or named objects outside listed field).
- `prior_work_hill`, `prior_work_sharda`, `prior_work_gavo_svn`, `prior_work_skydex_bloom`: plate-level prior-work crosswalk distinguishing diagnosis, prior value, prior procedure, applied repair, and companion SkyDex entry.

## outputs/corrections.csv
One row per archive row with a shared timing fault (`<<plates_twice_in_the_table>>` archive plates occur twice).
- `plate`, `telescope`, `group` (`E`, `M`, `N`, `C`, `F`, `E, not solved`), `status` (`shown`, `shown, run-level support`, `shown, exposures of several nights`, `shown, exposures of several nights, see the last catalogue`, `likely`, `clock of another plate, right time not known`, `not solved`), `grounds`.
- `recorded_start`, `recorded_end`, `recorded_middle_mjd`, `corrected_start`, `corrected_end`, `corrected_middle_mjd`, `middle_moves_by_h`: raw and shared-fault-only times (for multi-fault plates marked in `single_slip_in_addition`, use `outputs/plate_index.csv` or `outputs/single_slips.csv` for the composed final endpoints).
- `logged_exposure_s`, `corrected_span_minus_exposure_min`, `sun_altitude_recorded_deg`, `sun_altitude_corrected_deg`, `published_positions_at_corrected_middle`, `published_positions_at_recorded_middle`.
- `clock_copied_from`, `date_of_that_plate`, `fault_reported_before_by`, `right_time_already_in_catalogue`, `single_slip_in_addition`, `open_points`.
- `neighbour_of_the_same_field`, `minutes_between_them`: computed in **exact integer seconds** (`-36 < gap_s < 1200`, strictly excluding exact `1,200 s` boundaries such as `G667/G668`); exact ties (e.g. `G2582` at `330 s`, `G2584` at `270 s`) are broken deterministically by lowest numeric plate ID.
- `catalogue_*`, `scan_header_*`, `object`, `filter`, `observer`, `file`.

## outputs/single_slips.csv
One row per single-plate date/clock slip (`shown`, `likely`, `open`). For plates with `group_fault_in_addition` populated (`B7651b`, `D5128`, `G707`, `G709`, `G711`, `G722`), `corrected_start` and `corrected_end` include both the shared fault and the single slip.

## outputs/filter_corrections.csv
One row per plate with a Group O shifted filter entry (`<<filters/wrong_filter_entries>>` plates): `archive_filter`, `archive_filter_is` (`emulsion` or `name of an observer`), `corrected_filter` (named filter, explicit `no`, or blank when `r9476` has no entry), `corrected_band`, `corrected_emulsion`, `archive_emulsion`, `observers`, `extra_names`, `filter_name_in_the_header_field_COLOR`, and 4-decimal Gaia colour-proxy fields (`wavelength_from_the_stars_um`, `error_um`, `verdict_of_the_stars`) when sampled.

## outputs/clock_corrections.csv, outputs/checked_plates.csv, outputs/published_matches.csv
- `clock_corrections.csv`: `<<clock_corrections/plates>>` Wolf plates where `r9476` shifts both start and end by the same 2 to 300 s (not counted in 579).
- `checked_plates.csv`: row-level disposition for all <<rows>> archive rows.
- `published_matches.csv`: <<matches_listed>> MPC 024 witness rows (`part`: `D` development, `N`/`U`/`C` held-out).

## data/ and receipts/
- `data/hdap_plates.csv`, `data/observatory_catalogue_r9476.csv`, `data/observatory_catalogue_r9489.csv`: frozen archive and normalized 10-/7-column projections of GAVO SVN `plattenkatalog.csv`. Missing dates use `--` strictly in `r9476` and `r9489`; `r9489` retains one real upstream archive source defect on plate **`D2456`** (`date = '192-06-23'`, `jd_mean = 1791360.4569`), which is preserved verbatim and never fed to ISO date parsing.
- `data/published_positions.txt`, `data/scan_headers.csv` (canonical `YYYY-MM-DD` date-only schema), `data/comets.json`, `data/named_objects.csv`, `data/outlines.csv`.
- `data/orbit_check.csv` (269 primary rows) & `data/orbit_check_in_outline.csv` (3 strict in-outline replacement rows for `B7252b`, `B7490b`, `B9329a`), bound to `receipts/horizons_orbits.json` and `receipts/horizons_orbits_in_outline.json`; `data/sun_check.csv` bound to `receipts/horizons_sun.json`.
- `data/filters/{entries.csv, headers.csv, test.csv, old_plates.csv, stars/*.npz}`: 4-decimal wavelength proxy, 5-band scatter vector, 40-resample bootstrap SD and 5-95% quantiles (`default_rng(20261228)` with zero-MAD safe guard), band, and verdict recomputed directly from the sealed `float32` star matrices (`stars/*.npz`).
- `data/image_test/{results.csv, years.csv, *.npz, *_stars.npz, stamps/*.png}`: 68 asteroid clock NPZs (all 68 replayed serially in `checks.py`, `B8037b` has no NPZ because no bright asteroid enters its field), 7 multi-year slip `*_stars.npz` files, and summary-only control rows (`61` controls in `years.csv`, raw control star lists not embedded).
- `receipts/{gate.json, fetched_pages.csv, searches.json, assessed_hits.csv, gate_notes.txt, prior_work_crosswalk.csv, prior_work_metadata.json}`: live Gate V0 and prior-work receipts.
