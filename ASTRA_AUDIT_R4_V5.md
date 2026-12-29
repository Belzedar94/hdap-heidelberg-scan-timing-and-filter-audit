A . E2 . [INFRA]

# ASTRA_R4 | Final P2 review of the Heidelberg scan audit, revision 5

**Decision on 2026-12-29 UTC. I withhold P2 certification for this seal on one attribution issue.** The 579-ID archive result survives, including 253 flagged IDs beyond the [published v11 catalogue audit](https://doi.org/10.5281/zenodo.25728686). Both cold runs passed. The two erroneous first-exposure confidences are fixed. The remaining conflict is in the generated Gate report. It claims a new date diagnosis for two plates whose identical one-day corrections were already published in v11. The repaired CSV correctly credits that work.

**Scope.** I reviewed `bundle_p2_m15_scans_v5` for the [SkyDex historical-image hunt](https://skydex.org/hunts/misdated-historical-images) against `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0, the relevant forensic and prior-work rules of `PLAYBOOK_PRE_RELEASE_FORENSICS.md` and section 6 of `ASTRA_R3_JOSH_M15_SCANS_V4_AUDIT.md`. Paths below are relative to v5 unless another tree is named. I checked the report, definitions, red-team and Gate documents, verdict, entry point, implementation, templates, provenance, protocols and receipts against the actual data. I kept the challenge set to R3 and the specified R05 layout.

| R3 remedy | R4 disposition |
|---|---|
| 1A. Confidence and first exposures | Pass. Four shown, two likely with open clocks, zero violations across 19,591 rows. |
| 1B. Baselines and companion credit | Keys, sets, Group M and every specified CSV comparison pass. The generated Gate narrative still contradicts the plate-level credit. |
| 2. Event times, snapshots, angular precision and retained results | Pass for all named items. |
| 3. Diagnostics and bounded challenges | Pass. 14/14 rejected, both requested key paths and exact token locations recovered. |
| 4. Linked regeneration, custody and replays | Pass. 18/18 rebuilt from absence. Sealed = cold 1 = cold 2 across all 345 files. Regeneration reproduces the wording conflict too. |

## 1. Decisive evidence for the release decision

`GATE_V0_REPORT.md:21` says of B6132a and B6133b that "our single-slip date diagnosis is new here." That sentence also occurs in `code/templates/GATE_V0_REPORT.md:21`. The zero-shift statement about [Sharda](https://doi.org/10.5281/zenodo.25699371) is correct. The novelty clause has no such explicit baseline. In the Gate report "here" also distinguishes v5 additions from v11 on line 25. The published companion already identifies both slips, their sign, magnitude and endpoints.

| Plate | Archived UT date | v11 and v5 proposed UT interval on 1933-01-29 | Evidence in `outputs/single_slips.csv` | v5 crosswalk lines |
|---|---|---|---|---|
| B6132a | 1933-01-28 | 00:15:19 to 02:15:19 | v11 line 53, v5 line 58 | 164 to 166 |
| B6133b | 1933-01-28 | 00:15:31 to 02:15:31 | v11 line 54, v5 line 59 | 167 to 169 |

I matched the local v11 tree to the actual deposit. Both rows are corroborated `+1 d` proposals there. V5 `outputs/plate_index.csv:6139-6140` assigns both to the 326 overlaps and neither to the 253 additions. The contradiction concerns the **same diagnosis**, beyond a mere reuse of two identifiers. Line 12 of the Gate report also describes the archive diagnosis as new without separating earlier GAVO values from the 54 timing diagnoses already in v11. Read narrowly against the two external sources alone, these comparisons are defensible. As a release statement of what v5 contributes over its own published predecessor, the wording misattributes a concrete result.

This is the R3 priority question applied to the generated companion of the corrected crosswalk. The Gate report is byte-identical to v4. `code/checks.py:1439-1441` tests event wording across files but checks the new-diagnosis phrase only in crosswalk notes. Byte agreement with the template and the printed zero for CSV mismatches can therefore both be true. The scientific counts require no adjustment.

## 2. External custody and hygiene

I independently enumerated the source trees and rebuilt each manifest in memory from regular file bytes, using lowercase SHA-256, two spaces, sorted relative slash paths and LF. The manifest itself is excluded from its own payload list. Each rebuilt manifest matched its file byte for byte and that file matched the supplied external digest. Counts and bytes below include the manifest.

| Tree | Files | Bytes | SHA-256 of `SHA256SUMS.txt` |
|---|---:|---:|---|
| scans v2 | 339 | 24,651,297 | `194a61021795116fcd8a3586bc2b5f83d3e8949fc5b17d5c76db85688a329617` |
| scans v3 | 345 | 29,630,766 | `a53b6b4470f123532c8f7a3562dc1c100532a3ea9cbd2b56c1d30fa0f3340cad` |
| scans v4 | 345 | 30,295,270 | `80179ec0ebcd6de2011ae08f16b52781049082bf1f05414421e8519103a3c29b` |
| companion v11 | 53 | 11,189,724 | `1ab93262d9f6e79f91212bba95618fe05169314b8552ddb78d9d57ee232f1522` |
| scans v5 | 345 | 30,365,706 | `a61df281d76899141d538f3c723fac6df967c0e32171043f5153c7ef202c4166` |

Opening inventory at 02:15:19 UTC and post-test inventory at 02:34:18 UTC agreed on every path, digest, file identity, size, creation and modification time, attribute and link count. All five trees had zero caches, unexpected payloads, case collisions, empty directories, file hard links, reparse points or named streams. This establishes agreement with the pins and stability over the review. The pins alone cannot authenticate events before custody.

- V5 has 344 payloads and occupies 28.958994 MiB, below 40,000,000 bytes. `verify_offline.py` matched `bccb65055825ef6e7e42c094dc9e742401e8ec913a5491824fc59d156fb11203`. `REPORT.md` line 1 is exactly `A . E2 . [INFRA]`. `VERDICT.json` names revision 5, v4 and its pin, the hunt and 579. `certified`, `published` and `published_or_pushed` are all false.
- I decoded 119 UTF-8 files, comprising 46 Python, 27 CSV, 21 Markdown, 14 JSON, seven text and four SVG files. Zero U+2013 or U+2014 characters, including decoded JSON and XML. All 14 JSON files passed strict RFC 8259 parsing with additional duplicate-key, Unicode scalar and finite binary64 checks. CSV widths, headers and LF dialect passed. I parsed the Python and SVGs, verified 209 NPZ archives by CRC and checked 17 PNGs.
- V4 and v5 have identical path sets. Exactly 20 files differ including the manifest. I compared bytes for **243/243 data files, 18/18 protocol files, 34/34 provenance files, 35/35 distinct applicable embedded hash targets and 4/4 R2 SVGs**. All agree. The 35 are a subset, counted once using the applicable recorded digest. This verifies the surviving records. Historical external scripts, original input lists and an independent time seal for the protocols are outside that verification.
- On rendering, Figure 1 places control, E, N, M and C peaks at 0, +12, +12, +24 and +24 hours. Figure 2 exposes the two clocks of D4737. Figure 3 is a selected illustration of scan detections. Figure 4 places G374 just short of the blue cut. I inspected the 17 stamps as illustrations and found no hidden labels changing the conclusions.

For reproducible comparison, SHA-256 of the same sorted digest list restricted to `data/` was `85fa03ecb8105f4edad3634ef8fa9e05c4cb1e6b3d6d936fefe974fede46c20f`. For the 35 targets it was `c4cf18a0302ec1480287c99d4c9ed0ff83143f2ce6d1c83f38d542b190362f68` and for the four figures `7c8b5123e0d1413f1125b3962abb15d697320882dd0ff7683d0e437f8b7f6232`.

## 3. Two sequential outer-job measurements and a clean build

I used Windows x64 build 19045, CPython 3.12.0, NumPy 2.3.5 and SciPy 1.18.0. All execution used disposable copies under `D:/tmp_astra_hdap_m15_r4/`. I set `OPENBLAS_NUM_THREADS=1` and limited OMP, MKL and NumExpr to one thread. The two cold invocations used the same command.

```text
python -I -B verify_offline.py --pin a61df281d76899141d538f3c723fac6df967c0e32171043f5153c7ef202c4166
```

Each run had a fresh verified tree, interpreter, outer Win32 Job Object and empty private TEMP, TMP and TMPDIR target. I created the process suspended, assigned it to the new job, confirmed one active process, resumed its primary thread, and polled `JobObjectBasicAccountingInformation` about every 45 ms. Only after `ActiveProcesses == 0` did I read `PeakJobMemoryUsed` from `JobObjectExtendedLimitInformation`. I compared the files before starting the next cold run. Other isolated referee checks could run concurrently in separate jobs. Cold refers to process, tree and temporary state. I did not flush the Windows file cache or measure exclusive machine throughput.

| Measurement on 2026-12-29 UTC | Cold 1 | Cold 2 |
|---|---:|---:|
| Start | 02:15:21.662 | 02:24:11.010 |
| Drained | 02:24:07.407 | 02:33:20.075 |
| Elapsed seconds | 525.742 | 549.063 |
| Outer PID / accounting polls | 45984 / 11,552 | 44980 / 12,056 |
| Total / maximum active / final active | 3 / 3 / 0 | 3 / 3 / 0 |
| Outer peak bytes | 363,507,712 | 365,236,224 |
| **Outer peak MiB, limit 400.0** | **346.668** | **348.316** |
| Inner reading MiB | 310.4 | 311.2 |
| Exit code / stderr bytes / temporary entries left | 0 / 0 / 0 | 0 / 0 / 0 |
| stdout bytes / checks passed | 11,678 / 100 of 100 | 11,678 / 100 of 100 |
| Byte equality to seal before and after | 345/345 | 345/345 |

Both logs show a separate successful manifest check, 26 planted regression types, then the 100-check result and PASS. I compared the three trees directly, including the manifest. Their complete 345-line inventory digest was `1c7427d1a3c431b8b5e6e885de6ba1774736da66a2f0e8ef031965bbe03d17cf`.

**Independent clean build.** I started a third tree with 327 files, retaining the original manifest and omitting all 18 generated files. Under `-I -B -W error` I invoked `build.main`, `figure.write` and `make_docs.write_docs`. All eight outputs (seven CSVs and `numbers.json`), four SVGs, five Markdown documents and `VERDICT.json` were recreated byte for byte in 24.174 s. Exit code, stderr bytes, final active processes and temporary entries were all zero. The 18-file list digest was `6409542433b90aebe5ee408c923ef97a0167f5e4ce66bee86212cf184050e848`. The full tree again matched 345/345. Only those 18 files are generated products.

## 4. Exposure confidence, nulls and population arithmetic

I grouped all 19,603 distinct source paths by plate, checked membership and raw endpoints, and recovered 19,591 unique IDs, 12 with two files. For every proposed interval I checked the order, final component endpoints and recomputed midpoint to the five-decimal MJD rounding tolerance. The only index differences from v4 are `final_interval_confidence` and `time_uncertainty_class` on G701 and G702.

| First exposures | Status and exact confidence | Proposed first interval UT | In 459 and 579 |
|---|---|---|---|
| G1262, G1263 | C, shown for several nights, `shown_first_exposure_of_multinight` | 1898-09-16 00:13:12 to 03:27:07 | Both |
| G1381, G1382 | S, shown, `shown_first_exposure_of_multinight` | 1899-02-03 19:33:07 to 23:35:07 | Both |
| G701, G702 | N, likely, `likely_first_exposure_of_multinight_with_open_conflict` | 1893-04-09 21:30:00 to 1893-04-10 02:27:00 | Neither |

For G701 and G702, `plate_index.csv:13808-13809` retains `time_likely_only`, `multi_night_first_exposure_with_competing_catalogue_clock` and an open point. The raw clock reads 09:30 to 14:27, the alternative ends at 14:30. Adding 12 hours leaves 17,820 s versus 18,000 s logged, a 90 s half-gap. Neither plate has its own MPC match. The second six-hour exposure cannot be folded into that midpoint. The four shown rows also represent first exposures only. For G1381 and G1382 the separate 162 s catalogue clock difference remains relevant to absolute timing.

I checked `code/build.py:617-658` and independently repeated the invariant of `code/checks.py:1312-1354`. Across all **19,591** rows there were zero `shown*` confidences for likely evidence, zero for a non-shown status, and zero suppressed competing clocks on proposed intervals. I found nine open clock and 19 open field entries. The counts for every confidence and disposition agree with both JSON files. `outputs/numbers.json:1968,1976` and `VERDICT.json:126,134` give two likely and four shown. `REPORT.md:37` and `COLUMNS.md:10` list the correct IDs and labels. `RED_TEAM_AUDIT.md:3` identifies the two likely cases and the invariant, without repeating the four shown IDs or both counts. There is agreement at the level each document actually reports.

- The 43 likely shared and 101 likely slip IDs overlap on B8260a and B8261b. Of 142 with any likely evidence, B8216b and G722 have mixed confidence. The remaining 140 likely rows comprise 134 ordinary, four with open conflicts and the two first exposures. Their dispositions are 118 time-likely-only, 15 prior Hill E and seven filter-only.
- I verified nine one-time compositions on B7651b, D5128, G707, G709, G711, G722, B8216b, B8260a and B8261b. D5128 retains its open Sebastiana field conflict. The seven failed screens B422a, B423b, B9092a, B9093b, D73, E167 and G1833 remain `unresolved_impossible_time` with all three final fields blank. All seven fail the -6 degree solar cut in my approximate calculation.
- Of 26 E? cases, **25/25 without a shown replacement** have blank endpoints and midpoint. B8936b has an open S entry, so "non-slip" is shorthand. G1276 alone substitutes the shown r9476 S interval, 1898-09-26 21:34:16 to 21:44:20 UT, MJD 14558.90229. The rejected interval was -390 s. The new duration is 604 s versus 600 s logged. The two-second half-gap rounds to 0.03 min and measures duration consistency.
- Seven multi-night F, 13 unknown F, three open slips, the 25 E? and seven failed screens yield 54 distinct timing nulls after one overlap. Of 1,049 timing-status rows, 995 have proposals. Within the 459, 452 have endpoints. The separate pass dispositions contain 12,641 with no detected fault and 5,788 agreeing with MPC.

### Hill baseline and the published companion

I rebuilt the sets from the component tables and independently from the companion's confirmed or provisional non-Hill entries and corroborated slips. I then checked every membership flag, including both sensitivity cuts. `not_reported_before` is absent throughout `outputs/numbers.json`.

| Value in `numbers.json` | Independent reconstruction |
|---|---|
| `shared_faults.outside_hill_bruce_e_baseline` | 818 eligible shared IDs less 419 Bruce E = 399. Unknown-clock F excluded. |
| `shared_faults.outside_hill_bruce_e_baseline_and_shown` | 125 E + 29 M + 137 N + 43 C + 37 F = 371. |
| `of_371_shown_overlapping_v11_companion` and `of_371_shown_additional_beyond_v11_companion` | 267 and 104. |
| `flagged_time_outside_hill_bruce_e_baseline.together` | 200 S rows cover 196 IDs. Of 92 shown, D5128 and G707/709/711 are already shared. Thus 371 + 88 = 459. |
| `overlapping_v11_companion` and `additional_time_ids_beyond_v11_companion` | 326 and 133. |
| `denominators.companion_v11_338_overlap_with_flagged_union` | 326 of 579. |
| `denominators.net_new_flagged_beyond_companion_v11` and `net_new_beyond_v11_companion` | 253 total, split into `additional_time_ids` 133 and `additional_filter_only_ids` 120, with `overlapping_v11_338` 326. |

**459 + 132 - 12 = 579** distinct flags, comprising 447 timing only, 120 filter only and 12 both. B7651b enters through a separate -1 day slip although Hill diagnosed its Bruce E fault. The exclusion is by fault. For the 371, r9476 supplies prior values for 78, r9489 adds 33 and 260 have neither. A further 26 of the 88 additional S have r9476 values.

V11 has 130 non-Bruce E, 144 N and 64 S. Its 12 IDs outside the new union are provisional there and likely here, five E and seven N. Across all 338 I found 335 unchanged endpoint pairs. G707, G709 and G711 add the month correction. The 253 measures a set difference. The difference in catalogue sizes is 241. `REPORT.md:32` correctly separates the M mechanism from D4785, D4810, D4835, D4976 and D4983 already proposed as slips. The 133 additions comprise 24 M including D5128, 43 C, 37 F and 29 other S.

All 1,127 crosswalk relationships across 1,020 IDs persist from v4. The 537 changed notes cover 338 companion, 185 GAVO timing, 12 O and two Sharda entries. I joined `receipts/prior_work_crosswalk.csv` to v11 by ID and compared intervals. **54/185** GAVO `time_catalogue` rows overlap, 18 from r9476 and 36 from r9489. All 54 credit v11 and match its endpoints. B1120a on lines 71 and 72 (v11 `outputs/single_slips.csv:17`) moves to 1904-11-17 01:02:25 to 04:02:25 UT in both versions. Both Sharda plan references credit the earlier timing proposals. All 12 overlapping O rows identify timing-only coverage there. All 132 O diagnoses extend that timing audit.

## 5. Scientific checks on the archive and clocks

### Archive projections and rival epochs

I queried the [GAVO TAP service](https://dc.g-vo.org/tap) for [HDAP](https://dc.g-vo.org/hdap) on 2026-12-29 at 02:19 UTC. I joined `lsw.plates.accref` to the decoded `ivoa.obscore.obs_publisher_did` path, checked one-to-one coverage and independently formatted the sorted projection. I also downloaded both original SVN catalogues, verified their raw hashes against the receipts, and regenerated the projections.

| Source | Rows in reconstruction | SHA-256 of reconstructed CSV, identical to v5 |
|---|---:|---|
| Archive and ObsCore | 19,603 | `571a4fb0b60621951f2aa7ad38ca42b77916b9863079d15422e3120d4116fa21` |
| [SVN r9476](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9476/hdinputs/lswscans/res/plattenkatalog.csv) | 21,288 of 21,298 after the plate-ID cut | `871fabb4263e642fad80a59590c1489fef54f82e22ff262ec6ef8b9e912091dc` |
| [SVN r9489](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9489/hdinputs/lswscans/res/plattenkatalog.csv) | 11,591 | `408292ba126544c38a073db221506d8b2a2f90c224b5815fdca5b733ed17e19f` |

The 21 calibration and nine resource-definition excerpt lines also matched the [SVN import sources at r9526](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9526/hdinputs/lswscans/) after whitespace normalization. `dateObs` tracks the raw arithmetic midpoint within 0.000021 s. It can therefore repeat an endpoint error. All ObsCore endpoints fall at MJD fraction 0.5. Of 19,603 intervals, 15,121 have zero width, 76 are inverted and 4,406 positive. Positive windows contain 4,374 intermediate intervals and 4,344 final ones after composition with raw fallback on unaffected rows. The 30 losses are 21 shown and nine likely, with no gains. Noon truncation prevents using these windows as an independent shutter clock.

- **E.** Of 549 reversals, 473 have ordinary midnight crossings and 76 signed ending components. Adding a day to the end moves the midpoint 12 hours. I find 528 residuals within 61 s and a 1,625 s maximum. Independent approximate site and solar geometry puts every raw midpoint above about +14.27 degrees and every repaired one below about -15.90 degrees.
- **M and C.** The 30 Walz minus-start candidates have 27 same-field joins and ten own MPC matches, with D4727 likely. The 24 negative-start controls show why the date convention matters. All 54 C cases have an extended r9476 UT mean and next-day date. Eleven have evidence from corrected-only MPC positions. The 187 same-date comparators give 15 archive-only and zero next-day-only. The common header JD shift cannot distinguish the two sets.
- **N.** Of 147 selected, 142 have the Sun above the horizon as archived. The rest fail twilight or target cuts. Revised solar altitudes are about -11.48 degrees or lower. A uniform +12 h preserves durations. Of the 137 counted, 34 have own MPC evidence. Among the other 103, 13 have a strict join and nine have an r9476 next-day date, with G633 and G635 in both. This leaves 83 supported only by the convention, including three independently shown S cases. Keeping the latter gives 379 timing flags and 499 total under the first cut, 359 and 479 under the stronger cut. The digitized run ends at G745 on 1893-05-21.
- **F.** The above-row search produces 50 candidates. Archived matches veto G973, leaving 49 plus G5 and G7 sharing D4441's JD. Of 31 single-interval proposals, 20 have corrected-only MPC support and D4737 has a match on both sides. Seven multi-night F and 13 unknown-clock F stay unassigned. A plausible copy mechanism does not determine a unique photon-weighted midpoint.

### MPC station 024 and Horizons

I separately parsed 18,636 distinct 80-character records, with 16,445 D, 728 N, 1,274 U and 189 C, including 4,138 coarse records. I handled fractional minutes, wrapped RA scaled by cosine of declination and a separate declination cut. The five-minute, four-degree box and 0.75-minute, three-degree unused-line slip rule reproduced the complete multiset of **1,223 witness rows**, 275 fault/plate pairs and 734 distinct lines. There are 156 represented timing IDs in the 459. Shared reductions and repeated fields limit independence.

| Held-out comparison | My matches | Interpretation |
|---|---:|---|
| E | 60/71 | 45 distinct matching lines. Non-Bruce alone is 9/17. |
| N | 2/2 | G683 and G684 share one `I93F00C` line. |
| M / F / C | 1/1, 4/5, 0/0 | C has no held-out denominator. |
| Bruce / Wolf controls | 1,166/1,190 and 18/19 | Instrument-dependent recovery. |
| Walz controls | **186/420 (44.3%)** | **P3 fails.** Repeated same-field exposures confound identification. |

Pooled N gives 49/73 with 35 distinct matching lines. In the shifted trials the +3 h control gives two pairings from one `00104I93F00A` line on G677 and G678, or 2/49 = 4.08% pooled, zero held out. The only shared-group plates with archived hits are D4969 and D4737.

A spherical footprint calculation places 1,199/1,223 witnesses inside. I regenerated both selectors. Replacing the three outside primaries for B7252b, B7490b and B9329a with objects 317, 1150 and 257 changes 184 distinct primary lines to 185. Both selectors favor the corrected epoch over the archive and adjacent days on **267/269**, including **149/151** headline rows. For 37 rows an adjacent day and the recorded time coincide at the exported precision. Median primary misses are 2.7 versus 416.2 arcsec. The two failures share one observation of object 00587.

Using the haversine separation on the exported coordinates I obtain B2168b **3670.499115** arcsec and B2167a 3670.449446 arcsec. Excluding 00587, D3075 (01047) gives the maximum **274.872108** arcsec versus 646.602812 archived. Among the remaining 32 residuals above 15 arcsec, 24 have coarse coordinates and eight precise coordinates. `code/checks.py:1408-1410` obtains both maxima from the computed summary and formats them to three decimal places. Both offline replay logs print `D3075=274.872"` and `B2168b=3670.499"`.

I matched the orbit exports to 255 primary requests with 1,165 epochs and three replacement requests with 15 epochs. I reissued six [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) queries for D3075, the failed pair and all three replacements at 02:19:02 to 02:19:11 UTC using `024@399`, UT JDs, airless ICRF coordinates and the DE441 context. All 29 result rows matched. The EOP file label had advanced from `eop.261225.p270323` to `eop.261228.p270326`. This checks orbit consistency, conditional on measured positions, time-based selection and possible reuse of those observations in the orbit solution.

## 6. What the scans establish

**Asteroid clock.** The draw replay accounts for 192 scheduled records, 81 attempts, 12 replacements and 69 solved plates. The historical eligibility discrepancy affects unused S reserves. B8037b has a solution but no bright trajectory, leaving 68 scored NPZs. Both verifications repeated the 2.6-year searches and all 15 scrambles per plate. Equalizing refinement at 20 instead of 20 real and six scrambled changed zero decisions. The window depends on the catalogue date, upstream Gaia propagation uses header year plus 0.5, and the inputs are extracted sources and precomputed trajectories. These conditions limit the meaning of blind recovery. The finite transformed fields do not justify a 1/16 false-positive bound.

| Stratum | Recount from `data/image_test/results.csv` |
|---|---|
| Faulty plates | 48 solved, 47 scored, 18 reported, 16 within 30 min of proposal, zero near archive. Success is 16/18 conditional and 16/48 of solved. Median absolute error of successes 9.52416 min, maximum 21.89232 min. |
| Faulty subset in 459 | 43 scored, 14/16 reported recoveries within tolerance, 24/24 direct wins above threshold. |
| Ordinary controls | 0/11 reported. I2 untested by this sample. |
| Enriched controls | 6/8 reported and correct. Adding these six lowers the median for 22 successes to 4.52448 min. Enrichment changes selection. |
| Unknown-clock F | 0/2 reported after three replacements. The duplicated B7274b input epoch is a placeholder. |

B2168b (+1,536.26 min) and D4969 (-773,317.90 min) remain false hits. I1 and I4 fail as universal rules and M has zero successes in eight. A direct two-epoch preference is easier than a blind recovery. For clarity on `REPORT.md:121`, all 47 scored faulty plates give 60 versus one contributing detections, and the 43 headline plates give 54 versus one. **Restricting to score above six** gives 26/26 direct wins with 54 versus zero detections, and 24/24 with 48 versus zero for the headline subset. D4994 contributes the sole archived detection below the cut. The wider sums follow `code/image_test.py:242-264`. This denominator distinction does not change the wins.

**Gaia proper motions.** I independently projected out the fourth-order field and magnitude terms, fit the epoch from the residual motion vectors and iterated clipping on the seven available stellar arrays. Retained star counts agreed, recovered years agreed within 0.01 yr and doubled errors within 0.011 yr. All seven support the proposed year under the test rule. B5480b and D5158 give no answer, leaving 7/9. B5853b is sensitive to loss of stars. For I7, 17 of 61 recorded and proposed control years differ. Testing against the recorded year gives 61/61 fits and zero refutations. The offset start gives 60/61 and a spurious refutation of B4190b. **The 61 controls are summary-only.** Their individual matches, including B1532b, cannot be refit or authenticated from the supplied data.

**Shifted filters and stellar colours.** I reconstructed the column shift using the archived observer string and r9476 values. Among 19,579 comparable IDs there are 325 multi-observer rows, 272 truncated, and exactly 132 changed filters, comprising 109 emulsions and 23 observer names. The intended values split into 92 named, 16 explicit "no" and 24 blank. The predicted header fields agree within the stated scope. INSTRUME differs on 237 headers and Bruce EMULSION is fixed on 137. The RG610/RG630/RG665 selection with optional spaces returns 198 of 236 and loses **38 (16.1%)** without adding a spurious red match. That is a measurable retrieval effect.

I independently reproduced the central wavelength, minimum scatter and five band scatters to four decimals for 134 matrices, plus 40 seeded resamples each for A191, C1068, B9527b and G374. The two full verifier runs recomputed all 134 sets of 40. [Gaia DR3 GSPC](https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_performance_verification/ssec_dm_synthetic_photometry_gspc.html) supplies synthetic stellar magnitudes. The fitted wavelength is an effective colour proxy sensitive to emulsion and selection. It cannot identify a unique physical transmission curve.

Of 90 scheduled filter records, 51 main attempts gave 47 reads after four replacements. I count 32 answers, 14 no-answers and one uncertain C387a. F1 is underfilled at nine red answers in 16 versus ten planned, UG1 gives 3/3, and 17 controls answer as predicted. The three additional 1963 Bruce comparisons give R, B, B. Of 86 older non-development plates, 81 answer and 80 are blue. G374 at 0.404714 micrometres fails the frozen 0.408 lower cut although its 5th to 95th percentile interval of 0.4009 to 0.4135 spans it. P1 remains failed. The arrays enable downstream fits. Raw FITS extraction, strip measurement, full source-ID and Gaia flag selection, and independent jacket times remain outside this offline reproduction.

## 7. Live Gate V0 and event provenance

I distinguished the sealed observations from my 2026-12-29 UTC recheck. The live search supports an extension to existing work. I found no additional competing HDAP correction in the bounded sources. This cannot guarantee worldwide priority.

- The [PR 4883 event record](https://api.github.com/repos/macrogrants/skydex/pulls/4883) gives `created_at 2026-12-28T19:54:47Z` and `merged_at 2026-12-28T19:56:34Z`, 107 seconds later, with [merge commit 831b6e53ff484212e4e474ae71cc0bd008b7b613](https://github.com/macrogrants/skydex/commit/831b6e53ff484212e4e474ae71cc0bd008b7b613). I matched all three values on `receipts/assessed_hits.csv:49` and **338/338** companion rows. The Gate JSON, notes, prior-work metadata and rendered accounts agree. I found zero creation times used as merge or publication times.
- `receipts/prior_work_metadata.json:6-9` explicitly separates the external Zenodo/GitHub snapshot at 2026-12-28T21:26:12Z from the SkyDex refresh at 2026-12-29T00:12:28Z. This refresh covers the hunt, index and repository/PR metadata. Original article captures and structured search receipts retain their own dates.
- At 02:18:49 to 02:18:55 I reread the [hunt text](https://skydex.org/hunts.txt?id=misdated-historical-images), HTML, all live articles and [index](https://skydex.org/llms.txt). The full list, HTML and index have changed. The ten retained articles still match byte for byte. The eleventh [China-VO report](https://skydex.org/chinese-plate-archive-start-time-audit.md) concerns another archive. The one relevant index entry at line 1059 still matches the bound excerpt and points to [the companion](https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md).
- At 02:18:55 to 02:18:59 the latest 300 distinct PRs included only #4883 on this topic, with zero open PRs live. [PR 4956](https://api.github.com/repos/macrogrants/skydex/pulls/4956) opened at 00:11:40 and merged at 00:13:41. It was open at the sealed refresh, as the notes say. The empty `open_pull_requests` array in `receipts/gate.json:166` cannot serve as a complete contemporaneous open list. The PR concerns Roman XMM-LSS, with no HDAP consequence.
- At 02:21 I searched [SkyDex commit d6056433](https://github.com/macrogrants/skydex/tree/d6056433a308d550bd2d264c2da8c175e40a4142) across Markdown, text, Python, JSON and CSV, including 10,358 CSVs under `findings/code` among 49,888 paths. The broad search yielded 121 lines in 39 paths. The two date-related excerpts match the sealed revision `519bd398` at [WFPDB follow-up line 117](https://github.com/macrogrants/skydex/blob/519bd398/findings/followups/seven-plate-cameras-wrong-times/listed-time-is-often-the-middle.md#L117) and [companion line 58](https://github.com/macrogrants/skydex/blob/519bd398/findings/hdap-heidelberg-catalogue-timing-audit.md#L58). WFPDB references B1606a, B1607b, B2511a and B2512b all lie outside 579. In [Bloom's 921-path tree](https://github.com/profjsb/blinddate/tree/e34f5e2afc3a630672e8fcf8ae0fade51bcabc78), four Bruce metadata hits and two hits for asteroid (325) Heidelberga gave no HDAP correction. Both line-1 JSON excerpts and both SkyDex excerpts matched their path, line, content and digest.
- I revisited all 29 structured searches on GitHub, Zenodo, DataCite and arXiv from 02:21 to 02:24, comparing leading results with 48 assessments. Changes included the companion and unrelated hits. Rankings and indexing limit the negative result. At 02:19 I also checked the actual three deposits, including ZIP sizes, service checksums, member CRCs and relevant internal files.
- At 02:41:32 to 02:41:50 UTC I checked the hunt and open PRs again. The hunt text was unchanged and zero PRs were open. I reviewed the [six intervening commits through 93cb6e66](https://github.com/macrogrants/skydex/compare/d6056433a308d550bd2d264c2da8c175e40a4142...93cb6e667976c984796358d349a87aa42da821b8), including the full CSV omitted from the diff. PRs #4994 to #4996 concern a nova, Neptune Trojans and infrared eruptions. None alters the HDAP assessment.

| Deposit | Independent evidence | ZIP SHA-256 |
|---|---|---|
| [Hill 24090376](https://doi.org/10.5281/zenodo.24090376) | 427 inverted Bruce IDs, 419 E plus eight open. Eight logbook values, six pair epochs for 11 F IDs, and a procedure recovering 25 Bruce F midpoints within 0.425 s. Prior timing credit is warranted. | `42243499584e34b626ed3a435b9cb4e9a443c3b23dfb88182f6a31ff682850c8` |
| [Sharda 25699371](https://doi.org/10.5281/zenodo.25699371) | 276 planned IDs, 138 shutter rows, seven rollover pairs within Hill E, zero of those 14 in 579. B6132a and B6133b carry zero shift in the plan. | `d4d5c16eca9a25ebcb597134371ae064ac12ae6b169d5edfb7247d8d734c48ae` |
| [Companion 25728686](https://doi.org/10.5281/zenodo.25728686) | 53/53 local files including the pinned manifest match within 67 members. The 338 proposals constitute a public baseline. | `5e81210e4eb444dac4e403c9494a89589dba323136e0d50118a439758371067f` |

## 8. Bounded rejection record and exact diagnostic locations

I reproduced each historical edit against the v4 bytes in memory and matched all 14 R3 manifest prefixes. I applied the edits only to separate disposable v5 copies. For each I computed a derivative test manifest and passed its digest to the unchanged entry point. Each got past external custody and failed internally with **rc 1, stderr 0 B, zero active processes and zero temporary entries**. Prefixes below refer only to these test copies.

| Case | v5 test SHA-256 prefix | Observed rejection |
|---|---|---|
| R01 | `bb3bd4c3c0e1` | `scan_headers.csv:2` width 7, expected 8 |
| R02 | `467eb1e50d06` | Same row, width 9 |
| R03 | `457ca73540c3` | B1120a `date_obs` = `1904-02-31` on line 2 |
| R04 | `a2015d9eee22` | `data/comets.json` duplicate `$.source` at line 2:2 |
| R05 | `13623e24be75` | Compact historical `NaN` at `$.test (line 1:9)`. Requested multiline diagnostic below. |
| R06 | `ac3727a13649` | Decoded U+2013 at `$.test (line 1:9)` |
| R07 | `efae8095cb2d` | Empty array fails the exact object schema with `source`, `rule` and `comets` |
| R08 | `747da7d008e7` | `1e999` at `$.extra (line 1:10)`, `test.csv:45.scatter_U` overflow and `scan_headers.csv:2` invalid `--` |
| R2_scope_ut | `0020b4ca0bfa` | B1120a `ut` = `26:72:25` on line 2, invalid minute 72 |
| R2_scope_gate | `24758e2d08ce` | `repository_lines_with_a_correction[0]` mismatch despite retained WFPDB path and line 117 |
| Bloom | `84ace402c748` | `blinddate_lines[0]` mismatch despite retained path, line 1 and `"plate":` |
| A11 | `7f1c767d44c1` | `receipts/fetched_pages.csv:2` bytes set to 1 |
| A12 | `1a8fa0e6321a` | Same URL and row, SHA-256 set to 64 zeros |
| A13 | `4cf35b37fa8b` | Same URL and row, `fetched_utc` = `2026-02-31T30:00:00Z` |

All A11 to A13 messages identify the full hunt text URL. The two altered claims fail the dedicated Gate binding check as well as document parity. R08 is one combined 29-edit witness. Early termination gives no evidence that 29 isolated trials were performed.

**Numeric diagnostics.** `strict_inspect` and `_locate_json_error` in `code/checks.py:80-254` recover the field and the one-based start of the offending token. I verified the exact requested inputs directly on the clean copy and through the entry point. The multiline R05 whitespace variant (test prefix `4813dcba5f71`) is a layout check of the same rejection. It leaves the bounded count at 14. I obtained the following diagnostics.

```text
data/comets.json: nonstandard JSON constant 'NaN' at $.test (line 2:10)
data/comets.json: non-finite binary64 overflow token '1e999' at $.extra (line 1:10)
```

`NaN` violates JSON syntax. `1e999` is a legal numeric token rejected for overflowing finite binary64. The internal example at `code/checks.py:1020` has one extra space and correctly yields 1:11. The built-in assertions check the line prefix. I checked the actual columns separately.

**Scoped clocks.** I independently counted 1,839 scan-header, 63,864 r9476 and 34,773 r9489 tokens, totaling **100,476**. All satisfy component bounds. There are 307 tokens with a negative sign and 12,660 with extended hours, maximum hour 35. `ut_scoped()` accepts `26:32:25` and `00:-27:-58`. Catalogue date exceptions, including D2456's malformed historical date, do not admit `--` in scan-header `date_obs`. The summary-only qualifications on stellar controls survive.

## 9. Scale v1.0 and finite disposition

**A . E2 . [INFRA]** applies to the reproducible archive calibration catalogue, measured subset performance and concrete filter retrieval loss. The useful unit is a plate-level warning with a documented transformation and evidence level. This warrants A alongside the controlled measurement in scale example #545 and reusable recovery catalogue in #1452. S would require stronger demonstrated downstream impact here. The Stripe 82 example #1450 changed 55 of 56 links. No comparable measured change to scientific associations has been established for this catalogue. I use the lower grade at that boundary.

Competing epochs, shifted controls, instrument contrasts, repeatable fits, the failed predictions and my independent reductions support E2 for the aggregate. They do not authenticate every shutter interval. A same-project DOI, repeated local builds and selected ephemeris agreements provide insufficient independent validation for E3. Original exposure logs or jackets favoring the recorded clock, prospective matched blind dates favoring the archive, or original filter records contradicting the inferred shifts could overturn the affected inferences.

**Only release correction requested.** In an immutable successor, align the two priority statements in the Gate template and its generated report with the existing crosswalk. Suitable wording for line 21 is "Sharda applied zero shift to B6132a and B6133b. The published v11 companion already proposed +1 day for each. This audit retains both proposals." For line 12, "GAVO supplies earlier values. The published v11 companion already diagnosed 54 of the 185 timing entries in this crosswalk. The filter audit extends that work." Regenerate the linked products and verify their agreement under the successor's own pins. No change to a plate value, further synthetic campaign or new sky observation is indicated by this finding.

I accessed the sealed source trees only for reading. I made no certification-state change, reseal, submission, publication or push.

VERDICT: ASTRA_NEEDS_FIX
