A . E2 . [INFRA]

# 579 flagged Heidelberg plates (459 time, 132 filter): six shared faults, scan tests and colour-proxy audit

**Block:** the Heidelberg Digitized Astronomical Plates (HDAP), 19603 rows representing 19591 unique plates (raw starts `1837-07-08` to `2000-08-28`, normal observing span 1887-11-16 to 2000-08-28) at Heidelberg, Calar Alto and La Silla. Table `lsw.plates` at the GAVO Data Center, read on 28 December 2026.

**Scope of the grade (`A . E2 . [INFRA]`):** This package delivers a reproducible, versioned catalogue of archive metadata discrepancies, explicit correction transformations, and measured sample performance on historical astrometry and plate scans. The headline count **579** is the union of flagged HDAP plates outside Donal Hill's 419 Bruce Group E diagnosis under the stated rules (`447` time-only + `120` filter-only + `12` both; the exclusion baseline is the Bruce E fault diagnosis rather than disjoint plate IDs with Hill, because `B7651b` adds an independent `-1 d` slip and `25` Bruce F plates overlap Hill's prior logbook/pair/catalogue timing values). We explicitly separate (a) detection of a defective field, (b) inferred cause, and (c) confidence in the final proposed interval (`final_interval_confidence` in `outputs/plate_index.csv`), and we do **not** claim that every one of the 579 flagged plates carries an independently proven novel single-exposure epoch or a global first-discovery guarantee.

**Headline counts, strict sensitivity subsets, and companion crosswalk (recomputed from sets in `outputs/plate_index.csv`):**
- **Total flagged union outside Bruce E diagnosis:** **579** plates (`459` time flags = `371` shared faults + `88` additional single slips; `132` Group O shifted filters; `12` overlap).
- **Plate-specific timing subsets (accounting for Group N run-level support):** Of the 137 Group N plates counted in the `459` time union, 34 have own MPC 024 positions and 103 rest on run-level `+12 h` convention support (`20` also have a strict integer-second join or `r9476` next-day advance; `83` have no plate-specific Group N discriminator, though 3 of those (`G707`, `G709`, `G711`) independently carry a `shown` `+1 month` single slip). Excluding the 80 run-level-only N plates without a `shown` single slip leaves **379** time flags (**499** union); excluding all 100 non-MPC N plates without a `shown` single slip leaves **359** time flags (**479** union).
- **Companion SkyDex catalogue audit crosswalk (distinct from 579 flags):** Our own companion SkyDex entry `hdap-heidelberg-catalogue-timing-audit.md` (PR `#4883`, created `2026-12-28T19:54:47Z`, merged `2026-12-28T19:56:34Z`, merge commit `831b6e53ff484212e4e474ae71cc0bd008b7b613`, Zenodo `10.5281/zenodo.25728686`, from `run_04/bundle_p2_v11`) published 338 catalogue-only timing proposals outside Bruce E. Of the 579 flagged plates here, **326** overlap that catalogue audit and **253** are additional IDs here (`133` additional time IDs + `120` filter-only Group O IDs; note `5` shown M IDs `D4785, D4810, D4835, D4976, D4983` already appeared in `v11` via single slips, so `24` M incl. `D5128` are additional IDs alongside `43` C, `37` F, `29` other S, and `120` filter-only O; all `132` Group O filter entries and all scan-level Tests 3-5 are new here).
- **Distinct `likely` & unresolved populations (`outputs/plate_index.csv`):** Exactly **142** distinct IDs carry any `likely` time evidence (`43` likely shared union `101` likely slips; `B8260a` and `B8261b` occur in both); **140** have `time_status = likely` (excluding `B8216b` and `G722`, which also have a `shown` component and carry mixed-component `final_interval_confidence` flags), split into **118** `time_likely_only`, **15** `prior_bruce_E_Hill`, and **7** `flagged_filter_only`. Separately, **7** failed Sun/target screen plates (`B422a`, `B423b`, `B9092a`, `B9093b`, `D73`, `E167`, `G1833`) are preserved as `unresolved_impossible_time` with blank final endpoints (moving `passed_no_fault_seen` to **12641**).
- **Prior public values in GAVO SVN catalogues:** GAVO SVN `plattenkatalog.csv` `r9476` (30 October 2026) contains right dates/clocks/mean JDs for 78 of the 371 shared faults and 26 of the 88 additional single slips, plus all 132 Group O intended filter entries; `r9489` (4 November 2026) adds 33 more shared faults (`36` Walz E over all statuses); 260 shared faults stand in neither revision. Neither revision is applied to `lsw.plates`.
- **State:** Sealed locally (`bundle_p2_m15_scans_v6`, `machine_revision = 6`), `published = false`, `published_or_pushed = false`, `certified = false`.

## The six fault classes in plain words

1. **Past midnight / negative end underflow (Group E, 549 plates: 419 Bruce credited to Hill, 130 non-Bruce).** Either the closing time crossed midnight without a day increment (473 plates) or an end before midnight UT was written with negative minutes/seconds (76 plates, e.g. `D4710` `00:-27:-58`). Averaging the reversed endpoints places `dateObs` 12 hours too early, in daylight.
2. **Negative start clock (Group M, 30 Walz plates).** Local-to-UT subtraction wrote negative minutes/seconds next to a UT start date already matching the evening before, shifting the archive 24 hours early.
3. **Hours counted from noon (Group N, 147 Wolf plates in `G498` to `G746`).** In 1892-1893 Max Wolf recorded astronomical hours from noon; `lsw.plates` interprets them from midnight, placing the run 12 hours early.
4. **Evening date on post-midnight clock (Group C, 54 Wolf plates).** Exposures starting after midnight carry the evening date in `lsw.plates`, whereas `r9476` carries the next calendar date with extended UT mean (`>= 24:00`).
5. **Copied clocks (Group F, 51 flags: 38 counted, 13 unknown-clock excluded).** Missing clocks were filled by copying a plate standing 1 to 12 rows above in lexical/numerical order (or sharing `D4441`'s JD).
6. **Comma-shifted filter column (Group O, 132 plates, 1963-1995).** On plates with multiple comma-separated observers whose observer list was truncated at the first comma, subsequent columns slid right: 109 `filter` entries hold the emulsion and 23 hold a co-observer's name. Querying `lsw.plates` for red filters `RG610`/`RG630`/`RG665` (with or without space) returns 198 of 236 plates and misses **38 (16.1%)**.

## Summary of shared timing groups

| Group | Plates | Shown (plate-specific) | Shown (run-level / multi-night) | Likely | Prior public status | Shift |
|---|---:|---:|---:|---:|---|---|
| E, Bruce telescope | 419 | 404 | 0 | 15 | **Prior diagnosis & procedure: Donal Hill (`24090376`)**, excluded from 459/579; 14 repaired by Sharda (`25699371`) | +12 h midpoint |
| E, other telescopes | 130 | 125 | 0 | 5 | `r9489` has mean JD for 36 Walz plates; companion SkyDex `v11` covers 130 non-Bruce E | +12 h midpoint |
| M, minus start | 30 | 29 | 0 | 1 | Group M minus-start diagnosis not in Hill, Sharda, or `v11` (5 shown M IDs `D4785, D4810, D4835, D4976, D4983` already appeared in `v11` via single slips; 24 M IDs incl. `D5128` are additional IDs beyond `v11`) | +24 h |
| N, hours from noon | 147 | 34 | 103 (`20` w/ join or cat. date, `83` run-level only) | 10 | Companion SkyDex `v11` covers 144 single-interval N; not in Hill/Sharda | +12 h |
| C, evening date | 54 | 41 | 2 multi-night | 11 | Right date in `r9476`; archive discrepancy not in Hill, Sharda, or `v11` | +24 h |
| F, copied clock | 38 (excl. 13 unknown) | 30 | 7 multi-night (null single midpoint) | 1 | Hill has 8 logbook transcriptions, 6 pair epochs (11 IDs), & catalogue procedure for 25 Bruce F; `r9476` has right clock for 36; copied-row diagnosis new here | minutes to 21 h |

In `outputs/plate_index.csv`, sequential fixes are composed **once** per plate (`B7651b`, `D5128`, `G707`, `G709`, `G711`, `G722`, plus likely-S compositions `B8216b`, `B8260a`, `B8261b`), and `final_interval_confidence` explicitly separates confidence in the final composed interval from defective-field detection (`B8216b` and `G722` carry mixed shown+likely confidence; `D5128` carries an open 105 deg Sebastiana conflict; the 6 multi-night first-exposure rows split strictly into **4 shown** `G1262`, `G1263`, `G1381`, `G1382` as `shown_first_exposure_of_multinight` and **2 likely** `G701`, `G702` as `likely_first_exposure_of_multinight_with_open_conflict`, retaining their open competing-clock uncertainty and excluded from the 579). Explicit blank/null final endpoints are enforced on multi-night F (`7`), unknown-clock F (`13`), open single slips (`3`), unresolved failed-screen plates (`7`), and all **25 of 26** unsolved `E?` plates lacking an independent `shown` slip (`G1276` is the sole documented `E?` exception: an independent `shown` `r9476` single-slip substitution replaces the rejected `-390 s` raw interval with `1898-09-26T21:34:16` to `21:44:20`, `604 s` vs `600 s` logged = `4 s` diff / `0.03 min` half-gap).

### Detailed notes on the five shared timing groups

- **Group E (`549` plates + `26` unsolved `E?`).** Adding 1 day to `endTime` matches `exposure_s` within 61 s on 528 plates and within 1,625 s on all 549. Two origins: 473 ordinary midnight crossings (Bruce double astrograph 419, Calar Alto 1.23 m 13, Calar Alto 2.2 m 11, Calar Alto 3.5 m 1, Walz reflector 29) and 76 negative end components (Walz reflector 75, Wolf's double astrograph 1). Archived solar altitude is at least `+14.27` deg (`+14.271` deg exact) and revised solar altitude is at most `-15.9` deg (`-15.905` deg exact). Testing `revised - 1 d` on otherwise unexplained MPC lines leaves 10 matches on B7445a, B7446b (both inside Hill's Bruce block, with better matches at our epoch). `r9476` carries the same wrong `jd_mean` on 552 of 552 rows.
- **Group M (`30` Walz plates, D4650 to D5140).** Exact integer-second same-field joins (`-36 < gap_s < 1200`) link 27 plates (maximum gap 9.0 min), and 10 have own MPC matches (`D4727` has neither and is `likely`). Control: 24 other negative-start plates next to the morning UT date are correct as recorded (17 joined, 6 with MPC at recorded time; B5009a, B5010b, D3020, G8379, G8380 with neither). `D4969` has 2 corrected and 4 archived matches (the latter belong to `D4962` on the prior night; coincidence alone cannot assign a reduction to one piece of glass).
- **Group N (`147` Wolf plates inside `G498` to `G746`).** Of 150 archived plates in `G498` to `G746`, 147 are selected by the frozen geometric rule (`Sun <= -6 deg` and `target >= +5 deg` failing as recorded and passing at `+12 h`), alongside `G515` and `G637` (Group F, whose `r9476` clocks also count from noon) and `G585` (`E?` unsolved). Outside the run (`G383..G497` and `G747..G792`), 113 pass only as recorded, 1 fails both, and 0 pass only at `+12 h`.
  - **Protocol date reconciliation:** `protocol/PROTOCOL.md` wrote `"27 June 1892 to 10 October 1893"`, which was a header slip for the end date; the actual archived run `G498..G746` ends at **`G745` on `1893-05-21`** (`G746` is in `r9476` on `1893-05-21`, not digitized in `lsw.plates`).
  - **Actual solar/target thresholds:** Exactly 142 archived N exposures have positive solar altitude (`> 0 deg`). The remaining 5 fail the `-6 deg` twilight or `+5 deg` elevation margins rather than having the Sun above the horizon: `G572`, `G574`, and `G635` have archived Sun slightly below `0 deg` and target above `0 deg`, while `G594` and `G636` place the target below `0 deg`. All 147 revised midpoints have `Sun <= -11.49 deg`.
  - **Run-level vs plate-specific evidence (critical distinction):** Adding `+43,200 s` preserves exposure duration identically on 147/147 N plates, so agreement with `exposure_s` does **not** discriminate between the archived and `+12 h` clocks. We therefore class only the 34 plates with own MPC 024 hits as plate-specific `shown`, and explicitly lower/distinguish the other 103 plates as `shown, run-level support`: 13 have a strict integer-second same-field join (`-36 < gap_s < 1200`; `G667/G668` at exact `1,200 s` are excluded, giving 17 total N joins), 9 have an `r9476` next-day calendar advance (`20` union with a per-row sign), and 83 rest solely on the block-level `+12 h` convention (`49` MPC hits at `+12 h`, `0` at `-12 h`, and `12/12` post-midnight `r9476` date advances).
- **Group C (`54` Wolf plates, 1892-1902).** All 54 have the next calendar date and extended UT mean (`>= 24:00`) in `r9476` (and small minute-level clock differences). Serial plate order improves on 40, ties on 13, and worsens on 1; 11 have MPC hits only at the corrected date (0 archived). Control: 187 comparator plates with matching archive/`r9476` dates show 15 archived-only vs 0 next-day-only MPC hits. Scan header JDs are shifted by +1 day on both sets and are not used as evidence.
- **Group F (`51` flags after veto: `49` above-row + `2` same-JD).** Searching 1 to 12 rows above in alphabetical or numerical order finds **50 pre-veto candidates** (`24` directly above); `G973` is vetoed because 2 MPC hits match the archived clock and 0 match `r9476`, leaving **49 post-veto above-row plates** plus **`G5` and `G7`** (sharing `D4441`'s JD) = **51 flags**: 31 with a single proposed `r9476` interval (23 fixing a mismatched duration), 7 multi-night plates without a single midpoint (G1192, G1193, G1216, G1217, G785, G787, G809), and 13 unknown-clock plates excluded from our 459/579 counts (B5409a, B7273a, B7274b, B7275a, B7276b, C363, D349, D4291, F7091, G5, G7, G218, H50). Among the 31 single-interval F plates, **21** have a corrected-clock MPC hit: **20 exclusive** plus **`D4737`** which has 1 MPC hit at **each** clock (plotted explicitly in Figure 2). Multi-exposure plates (`B1716a`, `B1717b`, residual spans `+3,561` and `+3,573 s`) show start-to-end brackets rather than a single photon-weighted midpoint. Reverse/distant controls find 1 below (`G965`), 0 at offsets 13-24, and 1 already-listed plate farther out (`H50`).

![Copied clocks in group F](figures/fig2_copied_clocks.svg)

## Group O: comma-shifted filter column and Gaia DR3 GSPC colour-proxy test

On 132 plates (1963-1995: Calar Alto Schmidt telescope 46, Bruce telescope 15, Calar Alto 1.23 m 42, Calar Alto 2.2 m 18, Calar Alto 3.5 m 11), multi-observer names separated by commas were split in an unembedded pre-header table so the `filter` field holds an emulsion (109) or co-observer name (23). The intended `r9476` entry names a filter on 92 plates, explicitly states `"no"` on 16, and is blank (missing information) on 24; the intended filter survives in scan-header `COLOR` on 95 plates, and `OBJECT` is lost or replaced on 162 multi-observer plates.

- **Exact scope of header-rule verification:** The comma-split rule reproduces `archive_filter` on all 19579 comparable plates (`0` wrong among 19254 single-observer plates and 53 intact Wolf two-observer plates; 140 cut plates had both source columns empty). Across the 325 multi-observer scan headers, the rule agrees on all **5 tested fields** (`OBSERVER`, `FILTER`, `COLOR`, `OBJECT`, `REMARKS`) plus non-Bruce `EMULSION`, with **two explicit exclusions**: `INSTRUME` (differs on 237 headers) and Bruce `EMULSION` (137 headers set to fixed `"blue sensitive"`).
- **Gaia DR3 GSPC stellar-colour proxy (Test 5, `IMAGE_PROTOCOL_5/6/7.md`):** Fitting strip photometry against Gaia DR3 synthetic U, B, V, R, I magnitudes (interpolated in log wavelength, 40 deterministic star resamples, seed `20261228`, 4-decimal CSV values recomputed from the sealed `.npz` arrays, 3-decimal summary wavelengths) yields an **effective stellar-colour proxy** (conditional on emulsion, optics, atmosphere, scan response, and stellar population; it does not identify unique glass types or calibrated throughput curves). Upstream limitation: individual Gaia `source_id`s, GSPC quality flags, and raw FITS strips are not embedded in the offline `.npz` matrices and require live ESA Gaia TAP recheck for star-by-star tracing.

| Plates | Read | With an answer | Expected light | As expected | Wavelength proxy in um (3 dec.) |
|---|---|---|---|---|---|
| Red filter in the catalogue, entry shifted | 16 | 9 | red | 9 | 0.640 to 0.724 |
| UG1 in the catalogue, entry shifted | 3 | 3 | ultraviolet | 3 | 0.362 to 0.372 |
| Yellow filter in the catalogue, green sensitive emulsion, entry shifted | 5 | 2 | yellow green | 2 | 0.563 to 0.581 |
| GG385 in the catalogue, blue emulsion, entry shifted | 5 | 1 | blue | 1 | 0.487 |
| Control: red filter, entry right | 5 | 5 | red | 5 | 0.654 to 0.684 |
| Control: UG1, entry right | 3 | 3 | ultraviolet | 3 | 0.362 to 0.369 |
| Control: yellow filter, entry right | 2 | 2 | yellow green | 2 | 0.568 to 0.579 |
| Control: no filter, red sensitive emulsion | 5 | 4 | yellow green | 4 | 0.515 to 0.531 |
| Control: no filter, blue emulsion | 3 | 3 | blue | 3 | 0.449 to 0.482 |

![Effective stellar-colour proxy from Gaia DR3 GSPC fits](figures/fig4_colour_of_the_light.svg)

- **Decisive strata (`shifted, red` and `shifted, ultraviolet`):** Of the 19 shifted plates with a red or ultraviolet filter in the catalogue 12 gave a qualifying answer (9 of 16 red reads, 3 of 3 UG1 reads; F1 was underfilled with 7 red no-answers vs 10 planned answers), and all 12 agree with the catalogue. The 4 bare panchromatic control answers lie at 0.515 to 0.531 um (A108 is 0.515 um). Note explicitly that **F1 was underfilled** (9 red answers + 7 no-answers vs 10 answers planned; 0 V answers, so the withdrawal condition of >= 3 V was not triggered). F2 passed 3/3; F3 (2/2 + 1 uncertain `C387a` at `0.566 um`) and F4 (1/1) are compatible on small numbers and cannot distinguish all competing filters; F5 controls passed 17/17 answers.
- **Unsuccessful and uncertain rows:** 14 plates gave no answer (A143, A421, C1678, C1680, C2143, C378, C380, C383, C453, E180, E5906, E5907, E5911, F7098), because fewer than 40 stars could be used or the bootstrap SD exceeded 0.04 um. 1 more has 40 to 99 stars and counts as uncertain (C387a 0.566 um).
- **15 October 1963 Bruce comparison (separate non-random test):** `B9527b` (`19:21-23:21 UT`, `103aE` + `"red"` in `r9476`, `"blue sensitive"` + `"103aE"` in archive) gives `0.636 um` (R, 5,544 stars), while overlapping shorter exposures `B9528a` (`19:35-20:20`, `103aO`) and `B9530a` (`21:44-22:29`, Agfa Astro) give `0.461 um` (B, 10,535 stars) and `0.453 um` (B, 7,130 stars). These exposures overlap rather than share endpoints and differ in emulsion as well as filter.
- **Old clock-test plates (86 non-development plates):** 81 gave a qualifying answer, and 80 of these fall in B (0.405 to 0.459 um). G374 at 0.405 um falls just below the frozen 0.408 um B lower edge and fails the universal blue prediction (its 5-95% bootstrap interval spans the boundary). 5 plates gave no answer.

## Test 1 & Test 2: MPC 024 timing census and JPL Horizons DE441 orbits

We parsed all 18636 station 024 records (`D`: 16445 development, `NUC`: held-out `728` numbered + `1274` unnumbered + `189` comets), reading fractional minutes (`09 46.9`) in their actual unit (`4138` coarse lines) and wrapping circular RA. Witness denominators: `outputs/published_matches.csv` holds **1223 witness rows**, **275 fault/plate pairs**, and **734 distinct MPC lines**; **156 of the 459 headline time plates** have an own MPC witness under this scheme. Common twin-camera exposures share lines, and time-based matching plus possible inclusion of historical MPC positions in modern JPL orbit fits mean these are conditional clock-consistency checks rather than 269 independent blind replications.

**Test 1: Held-out (`NUC`, unseen when `PROTOCOL.md` was hashed) vs pooled (`DNUC`) timing census (within 5 min / within 6 h):**

| Sample | Held-out (`NUC`) corrected | Held-out recorded | Pooled (`DNUC`) corrected | Pooled recorded | Pooled 12 shifted nulls (sum, max) |
|---|---|---|---|---|---|
| E, all | 60 of 71 | 0 | 834 of 922 | 0 | 0, at most 0 |
| E, other telescopes (subset) | 9 of 17 | 0 | 61 of 142 | 0 | 0, at most 0 |
| M (exploratory) | 1 of 1 | 0 | 19 of 41 | 4 | 0, at most 0 |
| N (`P2`: 2 of 2 pairings, 1 distinct line) | 2 of 2 | 0 | 49 of 73 | 0 | 2, at most 2 |
| C (exploratory) | 0 of 0 | 0 | 14 of 21 | 0 | 0, at most 0 |
| F, single clock (exploratory) | 4 of 5 | 0 | 93 of 104 | 1 | 0, at most 0 |
| Control Bruce 1920-1965 (`P3` pass) | 1166 of 1190 | same | 10902 of 11364 | same | 5, at most 5 |
| Control Walz 1920-1942 (**`P3` FAIL, 44.3%**) | 186 of 420 | same | 1423 of 3400 | same | 35, at most 18 |
| Control Wolf 1891-1895 | 18 of 19 | same | 90 of 128 | same | 0, at most 0 |

- **Explicit Test 1 limitations:** Held-out `P3` **fails** on Walz (`186/420 = 44.3%`, due to multiple exposures of the same field per night); non-Bruce E held-out is `9/17` (`52.9%`, below 60% alone, showing pooled E is Bruce-dominated); held-out `P2` on N consists of `2` pairings (`G683` and `G684`) sharing **1 distinct 80-char MPC line** (`I93F00C` at `1893-03-21.91458`); and pooled N has `2` null pairings at `+3 h` sharing **1 distinct line** (`00104I93F00A` on `G677`/`G678`; `2/49 = 4.08% > 2%` pooled, `0` held-out).

**Test 2: JPL Horizons DE441 topocentric orbits (`269` rows, `184` distinct MPC lines; primary vs strict in-outline selector):**

| Group | Plates | Primary selector nearest at corrected | Median miss corrected / recorded (arcsec) |
|---|---:|---:|---:|
| E, Bruce telescope (Hill) | 118 | 118 | 1.65 / 398.75 |
| E, other telescopes | 28 | 28 | 4.1 / 405.4 |
| M | 10 | 10 | 3.05 / 815.85 |
| N | 32 | 32 | 8.8 / 391.05 |
| C | 11 | 11 | 9.6 / 997.9 |
| F | 21 | 19 | 3.7 / 55.6 |
| Single slips (S) | 49 | 49 | 3.2 / 897.1 |
| **All selected** | **269** | **267 / 269** | **2.7 / 416.2** |
| **In the 459 headline (excl. Bruce E)** | **151** | **149 / 151** | **4.4 / 543.6** |
| **Secondary strict in-outline selector (all)** | **269** | **267 / 269** | **2.7 / 416.2** |

- **Orbit caveats and secondary in-outline sensitivity:** (1) On `37` rows the archived midpoint coincides with `corrected +/- 1 d` at 5-decimal precision (four hypotheses, three distinct instants). (2) `B2167a` and `B2168b` share one `00587` MPC line ~1 deg from the orbit at all four epochs (probable misidentification; supplies zero orbital support; overall global max miss across all 269 rows is `3670.499` arcsec on failed `B2168b`). (3) Among the 32 other rows with corrected miss > 15 arcsec, the maximum is **`274.872` arcsec on `D3075` (asteroid `01047`, vs `646.603` arcsec archived)**; 24 of those 32 have coarse sexagesimal RA and **8 include arcsec precision** (`B4974a, B4975b, G498, G499, G502, G503, G658, G659`; printed precision does not guarantee astrometric accuracy). (4) In the primary selector, 3 Bruce E witnesses (`B7252b by 0.25, B7490b by 0.05, B9329a by 0.52` deg) fall slightly outside the archived 4-corner WCS outline (while all `151/151` headline 459 rows lie inside). Replacing those 3 with the best strictly in-outline numbered asteroids (`B7252b -> 317` at `2.9"` vs `403.5"`, `B7490b -> 1150` at `14.4"` vs `335.1"`, `B9329a -> 257` at `2.9"` vs `372.1"`, frozen with live Horizons DE441 receipts in `data/orbit_check_in_outline.csv` and `receipts/horizons_orbits_in_outline.json`) yields **267/269** strictly inside the archived outlines.

## Test 3 & Test 4: Blind asteroid scan clock and stellar proper-motion clock

**Draw provenance and extraction boundary:** `code/draw_replay.py` reproduces all 192 scheduled image records (`sample_all.json` 160 + `sample4.json` 32; noting the exact `b2` historical eligibility delta `{D381, D382, G1382, G1386}` that shifted unused S reserves at ranks `>= 12`, after all 8 used S plates), all 81 attempted rows (`12` astrometric replacements with `rms > 1.6 px` -> `69` solved), and the 5 unknown-F census ranks (`-1`). Self-contained hash lists under `protocol/image_test/hashes.txt` support internal consistency only and do **not** provide third-party external timestamping; two early historical script references (`b2/code/hdap.py`, `../run2/code/astclock.py`) are not embedded. The frozen `.npz` files seal detected non-Gaia sources and predicted asteroid trajectories (not raw FITS frames); `B8037b` has a valid astrometric fit (`1,926` stars) but no bright asteroid enters its field (`0` trajectories, no `.npz`), so it is counted as a solved no-answer. Note also that upstream source extraction (`runtest.py`) propagated Gaia to `header_year + 0.5`.

**Test 3: Blind 2.6-year asteroid clock replay (all 68 NPZ plates serially replayed, registered `refine=20/6` + equal-budget `refine=20` null sensitivity):**

- **Faulty strata (`48` solved = `47` with NPZ + `B8037b`):** `18` reported -> **`16/18` conditional** (**`16/48` unconditional** of solved plates) lie within 30 min of our corrected midpoint (**faulty-only median `9.52` min**, max `21.89` min across the `16` faulty-plate successes; pooling with the `6` enriched control successes below gives `4.52` min across `22` successes), `0` near archived, and **`2` false hits** (`B2168b, D4969`), which **fail predictions I1 and I4 as universal rules**. Group M yields `0/8` blind recoveries (only 1 false hit, `D4969`). Direct comparison (`score > 6`): **26/26** won by corrected midpoint (54 vs 0 contributing detections above score 6; `60` vs `1` across all 47 scored faulty plates, where `D4994` contributes the sole archived detection below the cut; restricting to the 459 headline gives `43` scored, `14/16` blind, `24/24` direct wins above score 6 with 48 vs 0 detections, and `54`/`1` across all 43 scored headline plates).
- **Controls & unknown-clock F (strictly separated):**
  - Original general controls (`I2`): `0/11` reported (`I2` untested by this sample; 2 direct scores > 6).
  - Enriched controls selected for >= 2 measured asteroids (`I8`, added after `I2` returned 0 reports): **`6/8` reported, `6/6` within 30 min of archived midpoint**, `8/8` direct scores > 6. Enrichment alters reporting probability and is kept strictly separate from general controls.
  - Unknown-clock F (`I5`): `0/2` solved plates reported (`3` replaced). `B7274b` gives a direct match (`9.35`) near its copied time (`216 Kleopatra`), where the archived epoch was entered twice as a placeholder; it is **not** an independent prediction.
- **No `1/16` false-rate claim & sensitivity checks:** Because the 15 scrambled lists are reflected/translated finite fields rather than exchangeable i.i.d. draws, we make **no** `<= 1/16` analytical false-positive rate bound; the two false hits (`B2168b` at `+1,536.26 min`, `D4969` at `-773,317.90 min`, both single-asteroid hits) are reported as observed test failures. Equal-budget null reruns (`refine=20` on all 15 scrambles across all 68 plates) reproduce identical null maxima and change `0/68` decisions; dense 1-min real-list sensitivity shifts `B1712a`'s distant rival from `10.49` to `10.6033` (margin `11.0444`, decision unchanged). Shared-camera plates `B1712a` and `B1713b` differ by `~34 min`, showing formal fit widths understate true timing scatter.

| Plate | Group | Time in the archive | Corrected | Found on the scan (error) | Direct asteroids (corrected) |
|---|---|---|---|---|---|
| G1608 | C | 1899-09-03 02:10 | 1899-09-04 02:03 | 1899-09-04 02:17 (16 min) | 1 |
| G1613 | C | 1899-09-04 02:21 | 1899-09-05 02:25 | 1899-09-05 02:29 (8 min) | 1 |
| G1435 | C | 1899-03-10 01:23 | 1899-03-11 01:26 | 1899-03-11 01:15 (5 min) | 4 |
| B9048a | E Bruce | 1961-03-15 11:38 | 1961-03-15 23:38 | 1961-03-15 23:41 (4 min) | 4 |
| B8104a | E Bruce | 1958-04-14 12:24 | 1958-04-15 00:24 | 1958-04-15 00:29 (5 min) | 2 |
| D4837 | E Walz | 1937-06-07 11:12 | 1937-06-07 23:12 | 1937-06-07 23:13 (3 min) | 3 |
| D4712 | E Walz | 1936-05-25 11:07 | 1936-05-25 23:07 | 1936-05-25 23:05 (3 min) | 3 |
| B1713b | F | 1907-03-07 23:01 | 1907-03-07 20:39 | 1907-03-07 20:27 (5 min) | 4 |
| B1971a | F | 1908-01-30 20:37 | 1908-01-30 23:11 | 1908-01-30 23:17 (4 min) | 2 |
| B2168b | F | 1908-10-30 00:40 | 1908-10-29 22:03 | 1908-10-30 23:40 (12 min), **false** | 0 |
| B1681b | F | 1906-12-22 23:03 | 1906-12-22 02:47 | 1906-12-22 02:32 (7 min) | 3 |
| B1712a | F | 1907-03-07 23:01 | 1907-03-07 20:39 | 1907-03-07 21:01 (7 min) | 2 |
| D4969 | M | 1938-02-24 00:12 | 1938-02-25 00:12 | 1936-09-05 23:34 (3 min), **false** | 1 |
| G531 | N | 1892-08-29 09:47 | 1892-08-29 21:47 | 1892-08-29 22:00 (8 min) | 2 |
| G645 | N | 1893-01-15 09:30 | 1893-01-15 21:30 | 1893-01-15 21:44 (7 min) | 3 |
| G714 | N | 1893-04-14 10:15 | 1893-04-14 22:15 | 1893-04-14 22:05 (11 min) | 1 |
| G6899 | S | 1912-03-25 19:44 | 1913-03-25 19:44 | 1913-03-25 19:54 (8 min) | 3 |
| B4190b | S | 1918-02-06 19:11 | 1918-12-06 19:11 | 1918-12-06 19:12 (12 min) | 2 |
| B5981b | control Bruce | 1931-10-16 23:33 | the same | 1931-10-16 23:31 (5 min) | 2 |
| B5246b | control Bruce | 1927-02-23 23:33 | the same | 1927-02-23 23:36 (4 min) | 4 |
| D4077 | control Walz | 1931-10-05 22:41 | the same | 1931-10-05 22:45 (4 min) | 2 |
| G2348 | control Wolf | 1901-10-13 23:04 | the same | 1901-10-13 23:03 (6 min) | 4 |
| G2243 | control Wolf | 1901-08-09 00:36 | the same | 1901-08-09 00:32 (7 min) | 2 |
| G2339 | control Wolf | 1901-10-12 00:36 | the same | 1901-10-12 00:38 (5 min) | 6 |

![Asteroids found on the scans](figures/fig3_asteroids_on_the_scans.svg)

**Test 4: Stellar proper-motion clock (`IMAGE_PROTOCOL_3.md`):**

| Plate | Year in the archive | Corrected | Year from the stars (doubled error) |
|---|---|---|---|
| B5260b | 1902.66 | 1927.24 | 1927.68 (1.22) |
| B5480b | 1902.53 | 1928.54 | no answer, no position solution |
| B5853b | 1939.97 | 1930.97 | 1932.21 (1.74) |
| D4849 | 1837.52 | 1937.52 | 1936.41 (2.24) |
| D5028 | 1838.64 | 1938.64 | 1938.45 (2.60) |
| D5029 | 1838.64 | 1938.64 | 1941.43 (2.56) |
| D5158 | 1842.05 | 1942.05 | no answer, the archive gives no place for this plate |
| G999 | 1995.22 | 1895.22 | 1896.44 (1.34) |
| G1247 | 1998.69 | 1898.69 | 1899.08 (2.00) |

- **Slips > 4 yr (`I6`):** `7/9` double successes (7 refitted independently from sealed `*_stars.npz`; 2 no-answers: `B5480b` no position solution, `D5158` no archived coordinates). `B5853b` and `G1247` are promoted from `likely` to `shown` under the pre-specified rule. Split-half permutation check (seed `20261228`): 14/14 alternating halves support the proposal and 13/14 refute the archive, with `B5853b` (`4.25` and `2.56` doubled errors) sensitive to sample power on this shortest (9 yr) slip. Doubling the formal error from 6 development plates is an empirical sensitivity allowance, not a Gaussian tail guarantee.
- **Controls (`I7`, summary-only):** Tested strictly against **`recorded_year`** on the exact `61` solved control plates from Parts 1 and 2: **`61/61`** fit within 3 doubled errors and **`0`** are refuted. Starting 30 years earlier yields `60/61` passing and `1` spurious refutation (`B4190b, 3.23 years off recorded year 1918.1 with doubled error 0.52`). **Scope limit (explicit summary-only exception):** Raw matched star lists for the 61 controls are not embedded in this bundle (`data/image_test/years.csv` holds summary fit outputs only; `controls_executable_refit = false`, `individual_control_values_authenticated_offline = false`), so offline replay checks only the exact 61-ID identity, dates, feasible positive ranges, and I7 summary arithmetic; individual feasible control fit values (e.g. `B1532b` `year_found`) are not authenticated from raw pixel/star data inside this bundle.

## Single plates, open points, and smaller separate faults

- **Single slips (`outputs/single_slips.csv`):** `92` `shown` (`50` via MPC positions, `15` via reciprocal twin camera, `27` via multi-sign rules incl. `D2050` lunar eclipse with Horizons Sun-Earth-Moon angle `179.3344 deg` = `0.6656 deg` from exact opposition), `101` `likely`, and `3` `open` (`B1588a, B8936b, B9714b`). Six shifted-clock null trials (`+/-15, 25, 35 min`) test the position-matching route (`63` hits / `39` multi-body / `50` accepted at `0 min` vs `12` mean hits / `1.7` multi-body / `0` accepted across all 6 trials) and do not calibrate the non-position routes. Composed multi-fault plates (`B7651b, B8216b, B8260a, B8261b, D5128, G707, G709, G711, G722`) are audited once in `outputs/plate_index.csv`.
- **Open points (`28` plates):** `D2909, D2942, G500, G554, G641, G695, G696, G701, G702` carry a second competing clock (`> 61 s`) in `r9476` or `r9489`; `D2931, D4674, D5082, D5128, F0c, G502, G503, G504, G505, G600, G603, G605, G674, G675, G690, G691, G694, G722, G748` have a named object lying outside the archived field radius.
- **Separate faults not counted in 579:** All `19603` HDAP rows in `ivoa.obscore` truncate `t_min`/`t_max` to civil noon UT (`15121` zero-length, `76` inverted, `4406` positive spans; excluding unknown/multi-night exposures from full-containment claims, `4374` positive spans contain the intermediate `cs, ce` interval and **`4344`** contain the final `outputs/plate_index.csv` interval). Separately, `387` Wolf plates lack a 2-`246` s clock correction (`outputs/clock_corrections.csv`; median MPC offset improves from `2.68` to `0.22` min across `66` plates).

## Prior work, credits, and what we did not do

- **Donal Hill** (`10.5281/zenodo.24090376`, 9 Nov 2026): credited for diagnosing all `427` inverted Bruce plates (`419` Group E excluded from our counts + `8` open; `B7651b` adds an independent `-1 d` slip here), for `8` Group F logbook transcriptions (`B1340a-B1347b`), `6` overlapping `record_pairs.csv` pair epochs (`11` F IDs, 1 timestamp per pair), and `plate_times.py` recovering 25 headline Bruce F catalogue midpoints within 61 s (copied-row diagnosis is new here).
- **Gautam Sharda** (`10.5281/zenodo.25699371`, 27 Dec 2026): credited for applying the midnight-rollover repair to 7 Bruce pairs (`14` Bruce E plates, `0` in our 579 union); `B6132a`/`B6133b` appear in the broader 276-ID plan with zero applied shift.
- **Same-project companion entry (`hdap-heidelberg-catalogue-timing-audit.md`, PR `#4883`, created `2026-12-28T19:54:47Z`, merged `2026-12-28T19:56:34Z`, commit `831b6e53ff484212e4e474ae71cc0bd008b7b613`, Zenodo `10.5281/zenodo.25728686`):** 338 catalogue-only timing proposals (`bundle_p2_v11`); `326` overlap here and `253` are additional IDs here.
- **Archive & services:** Landessternwarte Heidelberg-Koenigstuhl (grant No. `00.071.2005` of the Klaus-Tschira-Foundation; H. Mandel, K. Birkle, M. Demleitner, GAVO Data Center), Max Wolf, Karl Reinmuth, Minor Planet Center (station 024), JPL Horizons, ESA Gaia DR3 GSPC, and Joshua Bloom (`https://github.com/profjsb/blinddate`, linked, no code copied).
- **Limits:** Scans and colour proxies were measured on random/targeted samples rather than all 19,591 plates; handwritten logbooks were not read (we did not bypass library access checks); raw FITS frames, 61 control star lists, and individual Gaia `source_id`s are not embedded; single-plate slips are not exhaustive; and known Bruce WCS defects are not corrected here.
