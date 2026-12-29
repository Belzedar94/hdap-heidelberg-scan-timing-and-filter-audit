A . E2 . [INFRA]

# ASTRA_R3 independent final P2 referee review of HDAP v4

**I withhold P2 certification for this seal (2026-12-29 UTC).** I reproduce the archive discrepancy catalogue, its 579 distinct flagged IDs and the increment of 253 IDs over the published companion. The two cold runs and the clean rebuild pass. The decisive problem is that a user selecting shown first exposures would receive **two likely intervals with unresolved competing clocks**. The generated numerical summary still assigns an unqualified priority label to 459 timing flags. Two Gate receipts mislabel the creation time of PR #4883. All 14 inputs requiring rejection failed as intended. Two JSON diagnostics still omit the offending keys.

The scientific grade applies to the bounded catalogue and scan tests. The release decision applies to the exact bytes of `run_04/bundle_p2_m15_scans_v4/` in the SkyDex `misdated-historical-images` hunt. None of the defects below requires discarding the underlying measurements.

| Finite item from `ASTRA_R2_JOSH_M15_SCANS_V3_AUDIT.md` | R3 result |
|---|---|
| 1. Export and set accounting | **Partial.** All named examples, nulls, set arithmetic and both ObsCore stages pass. G701 and G702 fail the general confidence claim. Some generated prior-work labels still lack a baseline. |
| 2. Population statistics, attribution and Gate | **Partial.** Timing medians, orbit populations, multiplicities and retained failures pass. Git source line 58 and the primary PR fields pass. The two CSV receipts disagree with the event history. |
| 3. UT, excerpts, evidence boundaries and diagnostics | **Partial.** The two formerly accepted probes and the Bloom variant fail for the intended reasons. Summary-only limits are explicit. R05 and the JSON portion of R08 identify a token without its key. |
| 4. Successor regeneration and retest | **Pass for reproducibility.** Two drained outer jobs, a separate build with the 18 products absent, and the specified witnesses reproduce the behavior below. The same export defects survive regeneration. |

I used `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0, `PLAYBOOK_PRE_RELEASE_FORENSICS.md` and the R2 report as the decision framework. I examined `README.md`, `REPORT.md`, `RED_TEAM_AUDIT.md`, `GATE_V0_REPORT.md`, `COLUMNS.md`, `VERDICT.json`, `verify_offline.py`, the production and provenance code, protocols, receipts, data, tables and figures. Paths below are relative to `bundle_p2_m15_scans_v4/` unless otherwise indicated. CSV references count the header as line 1. The tests below address the four finite R2 items.

## 1. External custody and execution

I verified the supplied SHA-256 values before running any bundle code. I walked each tree, rebuilt the sorted LF manifest from the actual regular files, compared its bytes, and repeated the inventory after testing. All four pins and all payloads matched. File identities, sizes, creation and modification times, attributes and directory inventories were unchanged between checks. There were zero caches, extra or missing files, reparse points, multiply linked files or named data streams in these trees.

| Bundle | Payloads + manifest | Total bytes | Verified SHA-256 of `SHA256SUMS.txt` |
|---|---:|---:|---|
| scans v2 | 338 + 1 | 24,651,297 | `194a61021795116fcd8a3586bc2b5f83d3e8949fc5b17d5c76db85688a329617` |
| scans v3 | 344 + 1 | 29,630,766 | `a53b6b4470f123532c8f7a3562dc1c100532a3ea9cbd2b56c1d30fa0f3340cad` |
| companion v11 | 52 + 1 | 11,189,724 | `1ab93262d9f6e79f91212bba95618fe05169314b8552ddb78d9d57ee232f1522` |
| scans v4 | 344 + 1 | 30,295,270 | `80179ec0ebcd6de2011ae08f16b52781049082bf1f05414421e8519103a3c29b` |

`verify_offline.py` matched `bccb65055825ef6e7e42c094dc9e742401e8ec913a5491824fc59d156fb11203`. V4 occupies 28.892 MiB, below 40,000,000 bytes. `REPORT.md` begins exactly `A . E2 . [INFRA]`. `VERDICT.json` identifies the correct hunt, revision 4, v3 predecessor and batch of 579. `certified`, `published` and `published_or_pushed` are all false.

- All 119 text files decoded as UTF-8. I found zero U+2013 or U+2014 characters, also checking decoded JSON keys, values and XML. All 14 JSON files passed strict RFC 8259 parsing plus checks for duplicate names, nonfinite conversions and unpaired surrogates. The 27 CSVs had consistent widths and unique headers. I parsed 46 Python files and four SVGs, checked the 21 Markdown and seven text files, tested 209 NPZ archives for CRC errors and verified 17 PNGs.
- V3 byte equality held for 243/243 data files, 18/18 protocol files, 34/34 provenance files, **35/35 applicable distinct hash targets** and **4/4 R2 SVGs**. I used the last applicable entry per embedded protocol or provenance target in `protocol/hashes.txt` and `protocol/image_test/hashes.txt`. Those histories establish internal consistency. They supply no external timestamp and do not restore the early `b2/code/hdap.py` or `../run2/code/astclock.py`. The rendered figures preserve the dual D4737 outcome, the scan stamps and G374 on the short-wavelength side of the cut.
- For independent inventory comparisons I hashed ASCII records consisting of lowercase file SHA-256, two spaces, relative path with forward slashes and LF, sorted by path. The digest for the 35 targets was `c4cf18a0302ec1480287c99d4c9ed0ff83143f2ce6d1c83f38d542b190362f68` and for the four SVGs `7c8b5123e0d1413f1125b3962abb15d697320882dd0ff7683d0e437f8b7f6232`.

### Two sequential outer Win32 jobs (R2 item 4)

Windows x64 build 19045, CPython 3.12.0, NumPy 2.3.5, SciPy 1.18.0. I used independent byte copies and private `TEMP`, `TMP` and `TMPDIR` roots under `D:/tmp_astra_hdap_m15_r3/`. Cold means a new tree, interpreter, temporary root and job for each run. I did not flush the Windows filesystem cache. With `OPENBLAS_NUM_THREADS=1` and other numerical worker counts set to one, each process ran

```text
python -I -B verify_offline.py --pin 80179ec0ebcd6de2011ae08f16b52781049082bf1f05414421e8519103a3c29b
```

I created each root suspended, assigned it to a new outer Job Object, confirmed one active process, resumed its primary thread and polled `JobObjectBasicAccountingInformation.ActiveProcesses` about every 45 ms. Only after zero did I read `JobObjectExtendedLimitInformation.PeakJobMemoryUsed`. The second launch followed the first drain and byte comparison. Both processes ran with the pinned `verify_offline.py` as supplied. The timings are descriptive. Separate negative tests and the clean rebuild used their own jobs.

| Run | Start to drain, UTC on Dec 29 | Elapsed s | Polls | Processes total / max active / final | Outer peak bytes | MiB | rc / stderr bytes / temp entries | Checks |
|---|---|---:|---:|---|---:|---:|---|---|
| Cold 1 | 01:04:36.282 to 01:14:49.438 | 613.154 | 13,407 | 3 / 3 / 0 | 363,798,528 | 346.94531 | 0 / 0 / 0 | 100/100 |
| Cold 2 | 01:14:56.370 to 01:23:19.482 | 503.110 | 11,054 | 3 / 3 / 0 | 363,536,384 | 346.69531 | 0 / 0 / 0 | 100/100 |

Both outer peaks meet 400.0 MiB. The child reported 310.3 and 310.0 MiB respectively. Each stdout contained 11,496 bytes, a separate manifest pass and 100 checks including 26 types of planted fault or regression. Both runs rebuilt and compared the products in private snapshots. I independently compared every retained file with the seal. **Sealed = Cold 1 = Cold 2, 345/345 byte-identical**. The full inventory digest including the manifest was `20c0db4155a7d1ea9e3465abcb2869be8ce18458ce9f8b65d693244465bb1a51`.

For a separate clean build I copied only 327 files, retaining the pinned manifest and omitting every generated product. I ran `build.main`, `figure.write` and `make_docs.write_docs` with `-I -B -W error`. All eight outputs, four SVGs, five Markdown files and the verdict reappeared byte-identically, **18/18** with inventory digest `2bd7410b613948717de92921ad5d30973be8071d31bdbb1dcf571b9bf6500c6c`. The complete comparison was again 345/345. This job took 25.526 s, returned 0 and drained with zero stderr bytes and zero temporary entries.

## 2. Archive, intervals and set arithmetic (R2 item 1)

### External reconstruction and the seven failures

At 01:10:08 UTC I obtained 19,603 rows each from [GAVO TAP](https://dc.g-vo.org/tap), using [`lsw.plates`](https://dc.g-vo.org/tableinfo/lsw.plates) and `ivoa.obscore` restricted to `obs_collection='HDAP'`. Joining the file part of `accref` to `obs_publisher_did` gave 19,603 unique keys. After the stated projection, coordinate rounding, text normalization and row ordering, I reproduced `data/hdap_plates.csv` byte for byte. The largest difference between `dateObs` and the arithmetic midpoint of the two archived endpoints was about 0.000020 s. They are effectively the same evidence.

I downloaded the SVN originals and reconstructed the two packaged projections. [r9476](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9476/hdinputs/lswscans/res/plattenkatalog.csv) matched `54b1cf45585bfaa65415ce3e64965cbde23bd8aa677cdc6755a9016613969636` with 21,288 plate rows after excluding ten other records. [r9489](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9489/hdinputs/lswscans/res/plattenkatalog.csv) matched `b8e5af3b7c2dbc475edd6c8781506aadddaba2fb6b59da030dfb5bda2ce95368` with 11,591 rows. Both projected CSVs matched exactly. The 21 selected lines of [calibrate.py](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9526/hdinputs/lswscans/bin/calibrate.py) and nine of [positions.rd](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9526/hdinputs/lswscans/res/positions.rd) agreed after whitespace normalization.

I joined every source file to the index. The final index is one row per plate ID. Twelve IDs have two files each, leaving 19,591 IDs. All seven failed screens, **B422a, B423b, B9092a, B9093b, D73, E167 and G1833**, have `unresolved_impossible_time`, `unresolved_failed_screen` and three empty final time fields. An independent geometric solar calculation from mean longitude, equation of centre, obliquity and local sidereal angle gave archived altitudes of +13.43, +13.47, -4.87, -4.84, +5.51, -1.26 and -5.77 degrees respectively. Each fails the -6 degree cut. The approximation differed by at most 0.004 degrees on the 20 stored solar checks. All 549 E cases move from at least +14.27 degrees to at most -15.90 degrees. For N, 142/147 have the Sun above the horizon as archived. The cut also tests twilight and target altitude. The passing dispositions are exactly 12,641 `passed_no_fault_seen` and 5,788 `passed_agrees_with_mpc`. Passing a screen alone does not establish a correct date.

### What the final intervals mean

I checked every populated start, end and five-decimal MJD against its source row and recomputed all nine sequential transformations. B7651b takes the E rollover and a one-day subtraction. D5128 takes one day then one year. G707, G709, G711 and G722 take 12 hours then one month. B8216b, B8260a and B8261b take the E rollover then the signed month change. No second application is needed.

- The 26 unresolved `E?` rows have blank shared fixes. **25/25 without a shown S** retain empty final fields. B8936b has an open S, so only 24 literally have no S row. The null sets comprise those 25, seven multi-night F, 13 unknown F, three open S and the seven failed screens. B8936b overlaps, yielding 54 distinct affected IDs with no proposed interval. The 1,049 IDs with a timing status or fault group thus split into 995 with a proposal and 54 without. Among the 459 time flags, 452 have endpoints. A first exposure cannot stand in for the whole stack.
- **G1276** is the sole exception. Compare `outputs/corrections.csv:817`, `outputs/single_slips.csv:166` and `outputs/plate_index.csv:14233`. The 1898-09-26 archived 21:34:07 to 21:27:37 interval is -390 s. The separate shown S uses `data/observatory_catalogue_r9476.csv:18352`, 21:34:16 to 21:44:20 UT, midpoint MJD 14558.90229. The catalogue itself gives 604 s. The 600 s comparator is in `data/hdap_plates.csv:14245` and `data/scan_headers.csv:547`. The discrepancy is 4 s, the half-gap 2 s or 0.0333 min, exported as 0.03 min. This is a bracket allowance, with no claim of two-second absolute accuracy. The specific substitution, uncertainty and exception marker are tested in `code/checks.py:1209-1213`.
- **B8216b** carries mixed shown E and likely S. **G722** carries likely N and shown S, a likely final interval and a separate M44 conflict of 70 degrees. **D5128** retains shown timing with a 105 degree Sebastiana conflict. **G1262 and G1263** show only 1898-09-16 00:13:12 to 03:27:07 UT, the first exposure of a three-night stack. Across the index I found 28 open flags, nine clocks and 19 fields, including 22 in the 579.

### Material exception in the confidence column

`outputs/plate_index.csv:13808-13809` assigns **G701 and G702** `shown_first_exposure_of_multinight`. Both rows simultaneously carry `time_likely_only`, `time_status=likely` and an open competing clock. These are the only two likely-status IDs with a shown final confidence. Neither has a shown slip. `outputs/corrections.csv:765-766` gives likely N, zero MPC hits at either time and a failed duration criterion.

| Evidence for both plates | First interval | Span |
|---|---|---:|
| `data/hdap_plates.csv:13820-13821` | 1893-04-09 09:30 to 14:27 | 17,820 s |
| V4 proposal after +12 h | Apr 9 21:30 to Apr 10 02:27 | 17,820 s |
| `r9476` projection, G701 line 15715 and G702 line 15705 | 09:30 to 14:30, or 21:30 to 02:30 under the same shift | 18,000 s |

The logged exposure is 18,000 s. The catalogue separately describes six hours on a second night. The block convention explains daylight, yet it preserves the 180 s deficit. The two candidate first midpoints are 90 s apart. A reasonable block shift alone cannot select one of them. `code/build.py:328-343` returns likely. Lines 620-623 check the multi-night flag before the likely branch, and lines 648-651 similarly suppress the competing-clock uncertainty label. `code/checks.py:1200-1205` tests the named examples without testing these two.

Consequently `VERDICT.json:127` counts six shown first exposures. Only **four** have shown components, G1262, G1263, G1381 and G1382. The remaining two need a likely first-exposure designation retaining the open clock. Their exclusion from the 579 is correct. The defect matters whenever the confidence column is used to select epochs.

### Independent distinct-ID accounting

| Calculation | Recovered result |
|---|---|
| Shared timing outside Hill's Bruce E diagnosis | 125 E + 29 M + 137 N + 43 C + 37 F = 371 |
| S from 200 rows and 196 IDs | 92 shown, 101 likely, 3 open. D5128, G707, G709 and G711 already have shown shared timing, leaving 88 additional IDs. |
| Flags | 459 time + 132 O - 12 both = **579**. Disjoint parts are 447 time only, 120 filter only and 12 both. |
| N support | 34 own MPC and 103 run-level. Of the latter, 13 joins and nine date advances overlap at G633 and G635, giving 20 with an extra sign. Of 83 without one, three have shown S. |
| N sensitivities | Drop 80 without either discriminator or shown S to get 379 time and 499 total. Drop all 100 non-MPC N lacking shown S to get 359 and 479. The strict integer-second join excludes 1,200 s at G667/G668. |
| `likely_time_populations` | 43 shared + 101 S - B8260a - B8261b = **142** with any likely evidence. B8216b and G722 also have shown evidence. **140** likely statuses split into **118** `time_likely_only`, **15** prior Bruce E and **7** filter-only. |
| GAVO prior values | Of 371 shared, 78 in r9476, 33 more in r9489 and 260 in neither. Of 88 additional S, 26 in r9476. All 132 O source entries were public. |

I reconstructed v11 from its own confirmed or provisional non-Hill corrections (130 E, 144 N) and 64 corroborated slips. The resulting 338 IDs exactly match the companion indicator and crosswalk. **326** are in v4's timing union, including all 12 time/filter intersections. Twelve provisional v11 IDs (five E and seven N) are now likely. The **253** additional IDs are 133 timing (24 M including D5128, 43 C, 37 F, 29 other S) and 120 filter-only. **D4785, D4810, D4835, D4976 and D4983** already appeared as v11 slips. The M statement at `REPORT.md:32` can apply to the group diagnosis only. Line 12 gives the correct ID distinction.

**Remaining baseline defect.** The index and `VERDICT.json:21-39,175-176` now distinguish the counts correctly. `outputs/numbers.json:543-544,650-654` still emits `not_reported_before=399`, `not_reported_before_and_shown=371` and `wrong_plates_not_reported_before.together=459`. In `code/numbers_.py:37-39,199-200,223-229` the only prior exclusion is Bruce E. Of the 371, 267 are in v11. Of the 459, 326 are in v11. Moreover, 54 of 185 GAVO time crosswalk rows asserting a new diagnosis share a v11 ID. For example, `receipts/prior_work_crosswalk.csv:71-72` calls B1120a new beside the companion record. V11 already proposed the identical 1904-11-17 01:02:25 start. Credit the prior value, diagnosis and new scan evidence separately. The 253 measures an increment over this specific companion.

### ObsCore containment

All 19,603 pairs of bounds end in .5 MJD. There are 15,121 zero, 76 inverted and 4,406 positive spans. I tested both endpoints against each positive span. Using the shared-fix stage or retained raw interval gives **4,374**. Substituting a point for the missing multi-night interval of G809 would incorrectly give 4,375. Using the composed proposal or retained raw interval for unaffected rows gives **4,344**. Thirty files lose containment (21 shown, nine likely) and none gain it. These are file counts. The noon truncation and the separate 387 small Wolf clock corrections do not enlarge the headline.

## 3. Timing statistics, attribution and failures (R2 item 2)

### MPC 024 and JPL Horizons

I independently parsed all 18,636 unique 80-character station 024 records (16,445 D, 728 N, 1,274 U and 189 C), including coordinates given in fractional minutes. I used wrapped RA differences scaled by cosine of declination and separate declination cuts. I matched the five-minute, four-degree box and the narrower unused-line slip rule of 0.75 min and three degrees. I recovered the full multiset in `outputs/published_matches.csv`, 1,223 pairings across 275 plate/fault combinations with 734 distinct lines. There are 156 represented IDs in the 459. A second exposure or twin can reuse one reduction.

| Sample | Within 5 min / within 6 h | Interpretation |
|---|---:|---|
| Held-out E | 60/71 | 45 distinct close lines, zero at recorded time. Non-Bruce alone is 9/17, below 60 percent. |
| Held-out N | 2/2 | G683 and G684 share **one** `I93F00C` line at 1893-03-21.91458. Zero at recorded time and zero shifted. |
| Pooled N | 49/73 | 35 distinct close lines, zero at recorded time. The only two shifted hits are +3 h, G677 and G678 sharing **one** `00104I93F00A` line at 1893-03-17.00. |
| Held-out controls | Bruce 1,166/1,190, Wolf (1891 to 1895) 18/19, Walz 186/420. | **Walz P3 fails at 44.3 percent** on the registered pairings. Counting 186/222 distinct lines instead would change the estimand. |
| Other held-out samples | M 1/1, F 4/5, C 0/0 | Sparse or empty, with no reliable general success rate. |

Held-out means parts N, U and C, excluding development part D. I checked both signs of 3, 5, 7, 17, 19 and 21 h. Pooled N gives 2/49 = 4.08 percent, above the 2 percent criterion. Held-out N passes the numerical rule on one independent line at most. The concentration in E is convincing, while association with a particular piece of glass is weaker on repeated fields. D4969 and D4737 illustrate this ambiguity.

Using spherical edge tests on the four-corner outlines I found 1,199/1,223 witnesses inside. I rebuilt the numbered-asteroid selectors by precision, time difference and line tie-break. The primary yields 269 rows from 184 lines. Its three outside witnesses are B7252b, B7490b and B9329a, all Bruce E. Enforcing the outline first substitutes 00317, 01150 and 00257 respectively, yielding 185 lines. Both selectors prefer the revised epoch over all alternatives on **267/269**, including **149/151** in the headline sample. On 37 rows an archived time duplicates a one-day alternative at the exported precision.

I matched the unique target and epoch lists to 255 primary Horizons answers covering 1,165 epochs and three replacement answers covering 15. I calculated angular distances by the haversine formula. Using the exported coordinates gives primary medians of 2.700 arcsec at the proposed times and 416.198 arcsec as archived. The summary based on the one-decimal miss column gives 2.7 and 416.2.

- **Filtered maximum** from the six-decimal coordinates in `data/orbit_check.csv` is **274.872 arcsec** on **D3075**, asteroid `01047`, versus 646.603 archived. I obtain 274.872108 and 646.602812. The 32 non-`00587` corrected misses above 15 arcsec include 24 coarse and eight seconds-format positions. Printed precision alone does not establish accuracy.
- **Global maximum** across all 269 is **3,670.499 arcsec** on failed **B2168b**, asteroid `00587`. B2167a is at 3,670.449 arcsec. Both reuse one discrepant line. Neither supports the assigned date through this test, even though its revised residual is smaller than the archived residual.
- The verifier prints a fixed `274.873` in `code/checks.py:1273` and allows a 0.002 arcsec difference. Independently using the original sexagesimal position and unrounded receipt gives 274.873313. This explains the last digit. The v4 exported-coordinate statistic is correct. Printing the computed value with its input precision would avoid the inconsistent claim of exactness.

At 01:06:20 to 01:06:27 UTC I repeated six requests through [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) for D3075, both `00587` rows and all three replacements. I used `024@399`, observer JD UT, airless ICRF degrees, extra precision and the sealed lists of epochs. The site in the DE441 headers is 8.7216 degrees east, 49.3985363 degrees north, 0.570533 km. **29/29 numerical table lines matched**. The Earth-orientation file changed from `eop.261225.p270323` to `eop.261228.p270326`. Offline syntax and multiset checks test consistency. This live comparison authenticates agreement only for the requests repeated. Epoch-based selection and possible reuse of historic observations in orbit fitting limit independence.

### Blind dating of the scans

The schedule contains 192 records, 81 attempted plates, 12 astrometric replacements and 69 solved plates. I checked the attempted identities, groups, files and ranks. B8037b has no bright trajectory and remains a solved no-answer. Both cold runs replayed all 68 available asteroid arrays, including negatives. The registered refinement budgets were 20 for the real list and 6 for each of 15 scrambles. Matching the null budget to 20 changed zero decisions. The shifted and reflected fields do not justify a universal 1/16 false-positive bound. Blindness is conditional on the prepared source lists, fields and jittered 2.6-year window. Upstream extraction propagated Gaia to header year + 0.5. Raw plates are outside this replay.

I computed `1440 * abs(reported_mjd - reference_mjd)` in decimal arithmetic on the reported successes within 30 minutes. Faulty plates use the revised midpoint. Controls use the archived midpoint.

| Population | Successes | Median absolute error, min | Maximum, min |
|---|---:|---:|---:|
| Faulty only | 16 of 18 reports, 48 solved and 47 scored | **9.524160** | **21.892320** |
| Enriched controls | 6 of 6 reports, 8 solved | 2.495520 | 4.586400 |
| Pooled successes | 22 | **4.524480** | 21.892320 |

The middle faulty values are G6899 at 9.162720 and G714 at 9.885600 min. The result is **9.52 min**, with maximum **21.89 min** on B1712a. The **4.52 min** figure is valid only for the pooled successes. B1712a and B1713b differ by 33.999840 min despite shared exposure. Conditional timing errors do not measure yield or absolute accuracy across the archive.

None of the faulty reports lands within 30 min of the archived epoch. The two false reports are B2168b (+1,536.264 min) and D4969 (-773,317.904 min). I1 and I4 fail as universal predictions. M has 0/8 successful blind recoveries. General controls give no reports in 11, leaving I2 untested. The enriched selection followed that outcome. Unknown-clock F gives 0/2 with three replacements. B7274b's repeated placeholder time cannot demonstrate a blind recovery. In the separate direct comparison above score 6, revised times win 26/26, with 60 versus one asteroid contributions. Restricting to the 459 gives 43 scored, 14/16 correct reports, 24/24 direct wins and 54 versus one contributions.

## 4. Live Gate V0 and provenance of prior work

The sealed Gate is dated 2026-12-29 00:12:28 UTC. I refreshed the [hunt text](https://skydex.org/hunts.txt?id=misdated-historical-images), [HTML](https://skydex.org/hunts/misdated-historical-images), ten listed articles and [site index](https://skydex.org/llms.txt) at 01:06 UTC. Both hunt pages and all ten articles matched their sealed sizes and hashes. The moving index changed to 1,065,030 bytes, SHA-256 `12e101efe839d49b5b6612a259f589e15342ea04235fc49d971785460d3b72f3`. Its one matching line, 1044, still matched the assessed 463-character companion entry exactly.

- The [seven-camera article](https://skydex.org/seven-plate-cameras-wrong-times.md) uses B1606a, B1607b, B2511a and B2512b as WFPDB references. All four are outside the 579. I found one [same-project companion](https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md) and no additional external correction of this block in the examined hunt entries.
- I inspected the 300 most recent PRs at the check (#4972 through #4671) and the open list, then empty. The only relevant PR was [#4883](https://github.com/macrogrants/skydex/pull/4883). Across a [fresh Git snapshot](https://github.com/macrogrants/skydex/tree/eadc079093d3c481eca3b5be2d064cfecfa17e58) with 49,674 paths I searched Markdown, text, CSV, JSON and Python, including 10,311 CSVs under `findings/code`. The broad search returned 121 lines in 39 paths. The two correction passages agreed with the sealed revision `519bd398`, namely the [WFPDB follow-up at line 117](https://github.com/macrogrants/skydex/blob/519bd398/findings/followups/seven-plate-cameras-wrong-times/listed-time-is-often-the-middle.md#L117) and [`findings/hdap-heidelberg-catalogue-timing-audit.md:58`](https://github.com/macrogrants/skydex/blob/519bd398/findings/hdap-heidelberg-catalogue-timing-audit.md#L58).
- In [Bloom's blinddate tree](https://github.com/profjsb/blinddate/tree/e34f5e2afc3a630672e8fcf8ae0fade51bcabc78), the two Heidelberg lines in `rm_b74154_rot.json` and `rm_ir04224_flip.json` describe (325) Heidelberga. Four additional broad Bruce matches concern series or scale metadata. None reports a competing HDAP correction.
- The 29 structured searches behind the 48 assessments retain their earlier 2026-12-28 09:46:49 to 09:53:39 UTC dates. I revisited their queries on GitHub (repositories, code, issues and PRs), Zenodo, DataCite and arXiv. Three Zenodo timeouts succeeded on retry. I checked the returned leading results against the earlier assessments. Additional companion records and unrelated hits did not change the attribution. Rankings, search limits, differing update times and restricted indexing preclude a global priority guarantee.

I fetched all three relevant Zenodo ZIPs, checked their deposit checksums and compared their contents with the 1,127 crosswalk relationships covering 1,020 IDs.

| Prior source | Independent finding |
|---|---|
| [Hill, 24090376](https://doi.org/10.5281/zenodo.24090376) | 427 inverted Bruce plates = 419 E and eight open. B7651b enters through S. Eight F logbook transcriptions agree within 0.1 s, six pair epochs cover 11 IDs with largest difference 28.232 s, and the catalogue procedure recovers 25 Bruce F midpoints within 0.425 s. Prior values and a copied-row diagnosis are different contributions. |
| [Sharda, 25699371](https://doi.org/10.5281/zenodo.25699371) | 276 planned IDs, 138 shutter rows, seven rollover pairs or 14 plates, all within Hill E and zero in 579. B6132a and B6133b appear in the plan with zero shift. |
| [Companion, 25728686](https://doi.org/10.5281/zenodo.25728686) | All 53 local v11 files, including its manifest, match within the 67-member deposit. Its 338 timing proposals are a published baseline. |

### Residual PR event error

The [PR record](https://api.github.com/repos/macrogrants/skydex/pulls/4883) gives `created_at = 2026-12-28T19:54:47Z` and `merged_at = 2026-12-28T19:56:34Z`, a difference of **107 seconds**. The [merge commit](https://github.com/macrogrants/skydex/commit/831b6e53ff484212e4e474ae71cc0bd008b7b613) is `831b6e53ff484212e4e474ae71cc0bd008b7b613`. `receipts/gate.json:158-162`, the Gate notes, main report, Gate report, companion metadata and verdict now separate the two events.

**The correction did not reach all receipts.** `receipts/assessed_hits.csv:49` still calls 19:54:47Z the merge. All 338 companion notes in `receipts/prior_work_crosswalk.csv`, including lines 48, 49 and 1128, call that instant publication. It establishes PR creation only. A deployment time requires separate evidence. Both CSVs are byte-identical to v3. Also, `receipts/prior_work_metadata.json:2-5` identifies an earlier v3-over-v2 snapshot checked at 21:26:12Z on Dec 28, despite the updated companion fields. Identify its snapshot scope explicitly. The newer Gate and live overlap assessment stand. The event labels remain inconsistent within the seal.

## 5. What the offline data establish (R2 item 3)

### Stellar motions and Gaia synthetic photometry

For I6 I independently fitted a common epoch displacement by projecting the two coordinate residuals and proper motions off a fourth-order spatial model and magnitude terms, iterating the clipping. All seven retained-star counts agreed. Epochs agreed within 0.01 yr and doubled errors within 0.011 yr. All seven support the proposed year and reject the archived one by the stated rules. B5480b lacks a position solution and D5158 lacks archive coordinates, giving 7/9 successes. Alternating halves after permutation with seed 20261228 give 14/14 supporting the proposal and 13/14 refuting the archive. B5853b gives 4.246 and 2.558 doubled errors against the archive. This is a useful power limitation on the shortest slip. The empirical error multiplier has no assured Gaussian coverage.

For I7 I recovered precisely the 61 solved controls from the original sample. Seventeen have different recorded and revised years. Using `recorded_year` gives 61/61 within three doubled errors and zero refutations. Starting 30 years earlier gives 60/61 and a false refutation of B4190b. In `data/image_test/years.csv:11`, B1532b's 1907.27 is 0.235 doubled errors from 1906.49. The A25 substitution 1906.49 also passes. I checked this counterfactual arithmetically. It was not counted as a rejection trial. `VERDICT.json:525-526` sets `controls_executable_refit = false` and `individual_control_values_authenticated_offline = false`. The missing control star lists prevent authenticating an individual feasible value. The v4 qualification is adequate.

For Group O I reconstructed the column-shift outcome on 19,579 comparable IDs. There are 325 multi-observer rows, 272 truncated, and 132 wrong filter entries, 109 emulsions and 23 observer names. The intended fields split into 92 named, 16 explicit no-filter and 24 missing. The red-filter query recovers 198/236, losing **38 (16.1 percent)**. On the 325 headers I retained the stated five-field scope and non-Bruce emulsion check, with 237 instrument and 137 Bruce emulsion exceptions. The data support the displacement pattern. The exact upstream conversion history remains an inference.

The sealed code repeats all 134 fitted matrices with 40 resamples. I separately solved the central fits using scalar least squares on the 93-point 0.340 to 0.800 micrometre grid, with interpolation in log wavelength. The central wavelengths, scatter minima and five band scatters agree at the four exported decimals. I recovered the same bands and decisions using the recorded errors. I independently repeated 40 resamples on C1068, G374, E5911, E5906 and E180.

- The draw replay covers 90 scheduled filter records, 51 main attempts, four replacements and three separate Bruce attempts. The 47 main reads give 32 answers, 14 no-answers and one uncertain C387a. The 17 answering controls agree. Red is 9/16, one short of ten planned answers. UG1 is 3/3. All 12 decisive answers agree with the source entries. C1068 gives 0.63973 micrometres with standard deviation 0.0171.
- The 40, 45 and 65 retained stars on E5911, E5906 and E180 respectively leave the resamples sensitive to the solver and clipping. In the scalar calculation some wavelength trials had empty retained samples and were excluded from minimization. For example, E5911's 95th percentile was 0.65279 versus 0.7439 stored. All three remain excluded no-answers. Among 86 old non-development plates, 80/81 answers fall in B and five give no answer. G374 at 0.404714 is below 0.408 with its interval crossing the cut. The universal blue prediction fails.
- `REPORT.md:57` and `RED_TEAM_AUDIT.md:39` place the correct boundary on the [Gaia DR3 GSPC](https://gea.esac.esa.int/archive/documentation/GDR3/index.html) test. Fitted matrices constrain retained counts and an effective stellar-colour proxy. Raw FITS strips, upstream `stars_on_strip` totals, individual Gaia IDs, quality flags and the original source selection cannot be recovered from them. The proxy does not uniquely identify glass or calibrate throughput.

### Scoped clocks and bound text

I separately checked the three columns per table with two-digit hours from 00 to 47 and signed minute and second magnitudes below 60. `code/checks.py:210-239` implements the scoped rule. The sign counts refer to tokens containing a minus sign.

| Table | Rows | Tokens | Signed | Hour at least 24 | Maximum hour |
|---|---:|---:|---:|---:|---:|
| `scan_headers.csv` | 613 | 1,839 | 142 | 393 | 27 |
| `observatory_catalogue_r9476.csv` | 21,288 | 63,864 | 157 | 8,067 | 33 |
| `observatory_catalogue_r9489.csv` | 11,591 | 34,773 | 8 | 4,200 | 35 |
| **Total** | **33,492** | **100,476** | **307** | **12,660** | **35** |

All original tokens pass, including `00:-27:-58` and `26:32:25`. The scoped missing-date marker is confined to the catalogue tables. D2456's historical r9489 value `192-06-23` is preserved separately. Inspection of `gate_lines_assessed()` in `code/checks.py:414-461` and comparison against remote files confirm the full UTF-8 excerpt digests, code allowlists, path and line checks for the Git and Bloom excerpts, and the WFPDB and Heidelberga content tests. The index line has its own full digest. I compared the actual source lines, including both long single-line Bloom records. The hashed Git strings include their locator prefixes. The two Git texts have 667 and 3,093 characters, the two Bloom texts 1,176 and 1,106. The PR event times were checked separately against GitHub.

### Bounded rejection record

I recreated the historical witnesses on disposable copies, checked the earlier manifest prefixes for the original cases, and ran the unmodified v4 entry point against each test copy with its own recomputed test digest. This exercises the internal checks past the manifest step. No source manifest was rewritten. Each of the 14 runs returned **1**, with zero stderr bytes, zero active processes on receipt and zero remaining entries under its private temporary root. The following prefixes identify the derivative test manifests only.

| Case | SHA-256 prefix | Observed location and reason |
|---|---|---|
| R01 | `62011d4fe441` | `scan_headers.csv:2`, width 7 instead of 8 |
| R02 | `0ba84592fb73` | `scan_headers.csv:2`, width 9 instead of 8 |
| R03 | `7887840c77ee` | `scan_headers.csv:2 (B1120a).date_obs='1904-02-31'` |
| R04 | `7bdcc75298d7` | `data/comets.json` duplicate key `source` |
| R05 | `f9f2eb861176` | `data/comets.json`, nonstandard constant `NaN`. Missing `$.test` in diagnostic. |
| R06 | `2aff770c606e` | `data/comets.json`, U+2013 at `$.test` after decoding |
| R07 | `09918dd4b8d0` | `comets.json` root must be an object with exact keys `source`, `rule` and `comets` |
| R08 | `118eb0968ac0` | Combined historical witness. `scan_headers.csv:2 (B1120a).date_obs='--'`, `test.csv:45.scatter_U='1e999'`, `data/comets.json` overflow `1e999`. Missing `$.extra` in diagnostic. |
| R2_scope_ut | `7d5b3ae2027f` | `scan_headers.csv:2 (B1120a).ut='26:72:25'`, minute 72 outside -59 to 59 |
| R2_scope_gate | `6b0376be4289` | `receipts/gate.json`, `repository_lines_with_a_correction[0]` mismatch with original WFPDB prefix and line 117 preserved |
| Bloom | `21d035463c0f` | `receipts/gate.json`, `blinddate_lines[0]` mismatch despite retained path, line 1 and a `"plate":` token |
| A11 | `d296273fd6ba` | `receipts/fetched_pages.csv:2`, hunt text URL, `bytes='1'` |
| A12 | `65b4436554b8` | Same row and URL, `sha256` of 64 zeros |
| A13 | `61687c443dba` | Same row and URL, `fetched_utc='2026-02-31T30:00:00Z'` |

The A11 to A13 messages name the full URL `https://skydex.org/hunts.txt?id=misdated-historical-images`. Both altered statements triggered the dedicated Gate check in addition to document mismatch. R08 was one combined 29-edit witness. Early termination cannot establish 29 separate rejections. For R05 and R08, `code/checks.py:84-90,130-137` raises during numeric conversion before the key path is available. The file and token suffice to find these particular edits by hand. The explicit R2 request for the offending row or key is only partly met. There was **no acceptance** of either invalid JSON input.

## 6. Grade, release decision and finite remedies

**A . E2 . [INFRA]** is my independent Scale v1.0 grade. The surviving result is an archive calibration resource with reproducible candidate transformations, measured sample behavior, and a concrete retrieval effect. It remains useful even where the historical mechanism is uncertain. I place its impact alongside the controlled measurement in scale example #545 and the reusable recovery catalogue in #1452. I considered S because these errors propagate into a shared interface. The Stripe 82 anchor #1450 demonstrated a change in 55 of 56 downstream links. An equivalent effect on associations, predictions or reference membership has yet to be demonstrated for this catalogue. I apply the lower-class tie rule.

The competing epochs, comparable shifted tests, instrument contrasts, independent reductions of the packaged data, disclosed failures and repeatable builds support E2 for the bounded aggregate. They confer no blanket validation of every proposed exposure. The companion publication, repeated local runs and selected live ephemeris agreements do not establish independent external validation of the v4 claim. I find no basis for E3. Independent logbook or jacket times favoring the recorded clock, prospective matched blind recoveries favoring the archive, or original filter records contradicting the inferred shifts would weaken the relevant claims.

The following finite changes would address my release decision in a successor while preserving the existing seals.

1. Keep the two likely multi-night first exposures visibly likely with an open clock. Reconcile all six first-exposure labels and counts. Check the entire confidence column against evidence status. Qualify the remaining generated priority keys by the Hill baseline and reconcile the GAVO notes with v11, including B1120a.
2. Propagate the PR creation and merge events consistently to both CSV receipts and distinguish the earlier metadata snapshot. Print the computed D3075 value at the stated precision. Preserve the correct populations, nulls and failures.
3. Include the missing JSON field or a precise source location in the two numeric rejection messages. Retain the scoped clock, bound excerpts and summary-only qualifications.
4. Regenerate the linked tables, figures, documents and verdict together. Repeat the affected ID and receipt comparisons, the bounded witnesses and both drained jobs against the new external pins. No further synthetic campaign or new sky observations are necessary to resolve these items.

I made no change to any of the four sealed trees. No certification, publication, submission or push was performed.

VERDICT: ASTRA_NEEDS_FIX
