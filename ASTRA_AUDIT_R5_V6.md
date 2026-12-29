A . E2 . [INFRA]

# ASTRA_R5 | Final P2 review of the Heidelberg plate audit, revision 6

**I certify the v6 seal for the catalogue and its measured sample performance.** The single release correction in sections 1 and 9 of [R4](ASTRA_R4_JOSH_M15_SCANS_V5_AUDIT.md) is closed. The Gate report now credits the published catalogue for both one-day proposals and all 54 overlapping GAVO timing entries. I found no remaining contradiction on either point. The corrections, scans, figures and numerical results are unchanged from v5.

**Claim under review, 2026-12-29 UTC.** Applying the stated rules to 19,603 HDAP rows yields 579 distinct plate IDs with timing or filter warnings. Of these, 253 are additional to the 338 IDs in the [published v11 catalogue](https://doi.org/10.5281/zenodo.25728686). The catalogue can change which scans an astronomer retrieves and which epoch to test. Confidence varies by plate. A warning alone cannot establish a unique shutter interval.

I applied `DISCOVERY_CLASSIFICATION_SCALE.md` v1.0 and the reproducibility, prior-work and referee provisions of `PLAYBOOK_PRE_RELEASE_FORENSICS.md` to the [SkyDex hunt](https://skydex.org/hunts/misdated-historical-images). I reviewed the [v6 report](bundle_p2_m15_scans_v6/REPORT.md), README, column definitions, red-team audit, Gate report, verdict, entry point, implementation, templates, provenance, protocols and receipts. Bundle paths below refer to `bundle_p2_m15_scans_v6/` unless qualified. I confined the negative tests to the two R4 statements.

## 1. Attribution at the level of a plate and a fault

The only changes in both the [Gate template](bundle_p2_m15_scans_v6/code/templates/GATE_V0_REPORT.md) and [generated Gate report](bundle_p2_m15_scans_v6/GATE_V0_REPORT.md) are lines 12 and 21. In each file the complete replacement wording matches R4 section 9 exactly.

**Line 12**

> GAVO supplies earlier values. The published v11 companion already diagnosed 54 of the 185 timing entries in this crosswalk. The filter audit extends that work.

**Line 21**

> Sharda applied zero shift to B6132a and B6133b. The published v11 companion already proposed +1 day for each. This audit retains both proposals.

### Evidence for the Bruce pair

| Plate | Archived and Sharda UT on 1933-01-28 | v11 and v6 UT on 1933-01-29 | v11 / v6 slip lines | v6 crosswalk / index lines |
|---|---|---|---|---|
| B6132a | 00:15:19 to 02:15:19 | 00:15:19 to 02:15:19 | 53 / 58 | 164 to 166 / 6139 |
| B6133b | 00:15:31 to 02:15:31 | 00:15:31 to 02:15:31 | 54 / 59 | 167 to 169 / 6140 |

I checked the service checksums, member CRCs and relevant files of the three Zenodo deposits. The [v11 deposit](https://zenodo.org/records/25728686) contains **53/53 files identical** to the pinned companion, including its manifest. Its [single slips](bundle_p2_v11/outputs/single_slips.csv) already give both dates, endpoints, signs and magnitudes. The [v6 index](bundle_p2_m15_scans_v6/outputs/plate_index.csv) counts each once in the 326 overlaps and neither in the 253 additions.

In [Sharda's deposit](https://zenodo.org/records/25699371), `data/hdap/hdap_twin_plan.json` lines 7 to 31 give both ordinary forward intervals. The first pair in `data/v2/heidelberg_shutters.csv` has `rollover=False`, `shift_a_s=0` and 7,188 s of overlap. The shift column reports camera A only. I checked camera B separately against its planned midpoint and the rollover rule in `scripts/audit_archives_v2.py` lines 221 to 241. Neither camera moves. This pair is the entire intersection of the 276 planned IDs with the 579. The seven rollover pairs among 138 shutter rows are 14 different IDs, all in [Hill's](https://zenodo.org/records/24090376) Bruce E set and zero in the 579.

| Deposit | ZIP bytes | ZIP SHA-256 |
|---|---:|---|
| Companion 25728686 | 3,865,584 | `5e81210e4eb444dac4e403c9494a89589dba323136e0d50118a439758371067f` |
| Sharda 25699371 | 14,048,550 | `d4d5c16eca9a25ebcb597134371ae064ac12ae6b169d5edfb7247d8d734c48ae` |
| Hill 24090376 | 514,308 | `42243499584e34b626ed3a435b9cb4e9a443c3b23dfb88182f6a31ff682850c8` |

### The 54 entries and the larger population

I constructed the companion set from its non-Hill confirmed and provisional E and N rows and corroborated slips. This gives 130 E, 144 N and 64 S. The [crosswalk](bundle_p2_m15_scans_v6/receipts/prior_work_crosswalk.csv) has 1,127 distinct plate, source and fault relationships across 1,020 IDs. All 338 companion entries agree with my set. The 185 `time_catalogue` pairs match the union of the nonempty catalogue references in `outputs/corrections.csv` and `outputs/single_slips.csv`.

| Earlier value under the r9476-first rule | Timing entries, all statuses | Already diagnosed in v11 | Of these in the v6 timing count | Outside v11 |
|---|---:|---:|---:|---:|
| [r9476](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9476/hdinputs/lswscans/res/plattenkatalog.csv) | 149 | 18 S | 18 | 131 |
| [r9489 only](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9489/hdinputs/lswscans/res/plattenkatalog.csv) | 36 | 36 E | 33 | 0 |
| Total | 185 | **54** | **51** | 131 |

I recovered the same 54 independently by comparing the v11 interval midpoints with the SVN mean JDs at a 61 s tolerance. Three match r9476 alone, 15 both revisions and 36 r9489 alone. The largest distance to the closer matching JD is 4.62 s. **54/54 v6 endpoint pairs match v11.** D2887, D2894 and D5156 are now likely. This explains the 51 counted overlaps in the table. For B6132a and B6133b, both revisions retain January 28 in the date field. Their mean JDs agree with the January 29 proposals to 0.28 s and 3.64 s, respectively.

I checked the narrative and novelty claims across the documents, templates, machine records and receipts. All 54 notes attribute the timing proposal to v11. The two Sharda references also credit v11. All 12 filter entries with a v11 ID distinguish earlier timing work from the new filter diagnosis. The remaining novelty statements concern other faults, filter work or scan tests. I found **zero conflicting attributions**. Neither disputed plate appears in the blind scan sample.

### Reconciliation of the headline

- The 371 shown shared IDs outside Hill's Bruce E diagnosis comprise 125 E, 29 M, 137 N, 43 C and 37 F. Of these, 267 overlap v11. Of 92 shown slips, four were already in the 371 (D5128, G707, G709 and G711). This gives 459 timing flags. B7651b enters through its separate slip. Hill retains credit for its Bruce E fault.
- **459 + 132 - 12 = 579**, split into 447 timing only, 120 filter only and 12 both. I checked membership against all 19,591 index rows. Of 338 earlier IDs, 326 remain in the union and 12 are now likely. The 253 additions are 24 M, 43 C, 37 F, 29 other S and 120 filter only. Five further M IDs were already slips in v11. The difference in catalogue sizes is 241.
- Across all 338 v11 IDs, only G707, G709 and G711 change endpoints. Each adds a month correction outside the 54. Seven of the 459 lack a single proposed interval. The first-exposure split remains four shown and two likely with competing clocks, G701 and G702. Of the 137 N flags, 103 lack their own MPC match. Dropping 80 supported only by the run convention leaves 379 timing IDs and 499 in the union. Dropping all 100 without their own match or a shown slip leaves 359 and 479.

## 2. Scan arithmetic and independent physical checks

**`REPORT.md` line 121 is correct.** I used the I3 comparison in `protocol/image_test/IMAGE_PROTOCOL.md` and its extension to C and F. For each plate I considered the better of the two direct scores in the 15 minute windows on either side of the proposed and recorded midpoints. The cut is strictly greater than six on that maximum. The unit selected by this rule is the plate.

I recomputed all 94 direct scores from the 47 sealed arrays with a separate implementation, solving the five-node trajectory interpolation as a polynomial, matching nearby detections and evaluating the positional, trail, magnitude and drift terms on a one-minute grid. I counted contributions above one after rounding each contribution to one decimal as in `code/image_test.py`. Every two-decimal score and every count matched. The largest absolute difference from a stored score was 0.00498. The closest plate to the cut was 0.02828 away.

| Scored faulty population | Plates | Direct wins above cut | Detections at proposal | Detections at archive |
|---|---:|---:|---:|---:|
| Above six | 26 | 26/26 | **54** | **0** |
| At or below six | 21 | | 6 | 1 |
| All scored | 47 | | **60** | **1** |
| In the 459 and above six | 24 | 24/24 | 48 | 0 |
| In the 459, all scored | 43 | | 54 | 1 |

D4994 has direct scores 5.75 and 1.45, one detection at each epoch and no blind report. The blind peak of 8.61 does not govern I3. B8037b has a position solution and no bright trajectory, leaving 47 scored out of 48 solved.

**Where to verify the counts.** [`outputs/numbers.json`](bundle_p2_m15_scans_v6/outputs/numbers.json) gives the catalogue denominators, including 459. It contains no image-test detection totals. `code/make_docs.py` lines 19 to 37 enrich those numbers in memory with `image_test.summary` from [`data/image_test/results.csv`](bundle_p2_m15_scans_v6/data/image_test/results.csv). The all-score totals are in [`VERDICT.json`](bundle_p2_m15_scans_v6/VERDICT.json) lines 448 to 457 and 513 to 520. The above-cut detection totals are literal text in `code/templates/REPORT.md` line 111. The independent recount establishes their consistency. A byte-exact rendering alone would only repeat those literals.

**Blind recovery.** Of 81 attempted scans, 12 were replaced, 69 solved and 68 scored. Faulty plates give 16 successes within 30 minutes among 18 reports, or 16/48 solved. Median absolute error of those successes is 9.524 min, maximum 21.892 min. The two false reports remain B2168b and D4969, so I1 and I4 fail as universal rules. M has zero successes in eight. Within the 459, 14 of 16 reports succeed. General controls returned 0/11 reports, enriched controls 6/8 with six successes, and unknown-clock F 0/2. Enrichment followed the first result. The search window is archive-conditioned and upstream Gaia propagation uses the header year. Giving the 15 scrambled lists the same refinement budget as the real list changed zero decisions. They provide no universal false-alarm bound.

### Archive, astrometry and stellar photometry

I revisited [GAVO HDAP](https://dc.g-vo.org/hdap) through [TAP](https://dc.g-vo.org/tap) at 03:18:54 to 03:19:02 UTC. Joining `lsw.plates.accref` to the decoded HDAP `ivoa.obscore.obs_publisher_did` path recovered 19,603 unique files with 19,591 plate IDs. I reproduced `data/hdap_plates.csv` byte for byte. Both ObsCore endpoints have MJD fraction 0.5 on every row, with 15,121 zero widths, 76 inverted and 4,406 positive. These fields cannot decide the shutter time. The raw r9476 and r9489 files at 03:17 UTC matched both recorded hashes. My normalized projections also matched all 21,288 and 11,591 retained rows, respectively.

- **MPC 024.** I parsed 18,636 distinct fixed-width records with sexagesimal fractional minutes. The 1,223 witness rows represent 275 fault and plate pairs, 734 distinct lines and 156 of the 459 timing IDs. For each Bruce plate, the five-minute search with a four-degree box and the narrower 0.75 minute, three-degree comparison find zero lines at the archive time and the very same 18 lines for nine objects on January 29. All 18 are development records shared by the twins. They cannot count as 36 independent confirmations.
- **[JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html).** At 03:18:46 to 03:18:47 UTC I reissued the two numbered-target requests, `024@399`, UT JDs, airless ICRF, Earth DE441. All eight result lines match the frozen receipts despite a newer EOP file label. From the exported coordinates I obtain 4.95 versus 749.48 arcsec for B6132a with (1253) Frisia and 3.93 versus 792.15 for B6133b with (1234) Elyna, proposal versus archive. Here the archive and the minus-one-day alternative coincide. The primary comparison favors the proposal on 267/269, including 149/151 in the 459. The three in-outline replacements preserve 267/269. The two failures share one observation of (587). Selection by time and possible reuse in orbit fits limit independence.
- **Controls.** The held-out Walz result of 186/420 fails P3. Two held-out N pairings use a single MPC line. Duration alone cannot resolve a uniform 12-hour offset. The initial timing protocol covered E and N. M, C, F and individual slips were exploratory. These limits prevent a uniform accuracy claim.
- **Gaia DR3 proper motions.** I projected out fourth-order field and brightness terms, fitted the common epoch to the residual motion vectors and iterated clipping on all seven available stellar arrays. Retained counts agreed exactly, years within 0.01 yr and doubled errors within 0.011 yr. All seven support the proposed year. B5480b and D5158 give no answer. All 61 control summaries fit the recorded year at the standard start. Starting 30 years earlier gives one spurious refutation, B4190b. Their individual star lists are absent, so only the summary arithmetic and related identity checks are reproducible for those controls.
- **Filters.** Of 19,579 comparable IDs, 325 have multiple observers and 272 have truncated lists. Reconstructing the column shift recovers exactly 132 changed filters, 109 emulsions and 23 names. The red-filter selection RG610, RG630 or RG665 with optional spaces returns 198 of 236, missing 38 (16.1%) with zero spurious additions. The GSPC fits test an effective stellar colour response. Nine of 16 shifted red reads and three of three UG1 reads answer as expected. The red test is underfilled. The 47 main reads yield 32 answers, 14 no-answers and one uncertain case. The separate 1963 comparison gives red, blue and blue. G374 fails the universal old-plate blue prediction. The fits cannot uniquely identify the glass.

## 3. Custody and the exact v5 delta

I began my read-only inventory of the six source trees at 03:11:16 UTC and completed the repeat inventory at 03:30:50.153 UTC after testing. I independently enumerated files and directories, hashed each file and reconstructed every manifest using lowercase SHA-256, two spaces, sorted relative slash paths and LF, excluding the manifest itself. Each reconstruction equals the supplied file byte for byte and each file matches the external pin. File counts and sizes include the manifest.

| Tree | Files | Bytes | SHA-256 of `SHA256SUMS.txt` |
|---|---:|---:|---|
| Scans v2 | 339 | 24,651,297 | `194a61021795116fcd8a3586bc2b5f83d3e8949fc5b17d5c76db85688a329617` |
| Scans v3 | 345 | 29,630,766 | `a53b6b4470f123532c8f7a3562dc1c100532a3ea9cbd2b56c1d30fa0f3340cad` |
| Scans v4 | 345 | 30,295,270 | `80179ec0ebcd6de2011ae08f16b52781049082bf1f05414421e8519103a3c29b` |
| Scans v5 | 345 | 30,365,706 | `a61df281d76899141d538f3c723fac6df967c0e32171043f5153c7ef202c4166` |
| Companion v11 | 53 | 11,189,724 | `1ab93262d9f6e79f91212bba95618fe05169314b8552ddb78d9d57ee232f1522` |
| **Scans v6** | **345** | **30,367,256** | `28f22c16acaf36808c813b5603b7995d0342aac506cd6a366ffe346e6ea92ebc` |

All six trees passed. Paths, identities, creation and modification times, attributes, sizes, link counts and digests agreed between inventories. I found zero caches, unexpected files, case collisions, empty directories, reparse points, file hard links or named streams. This establishes pin agreement and stability over the review interval. Earlier custody history cannot be inferred from hashes alone.

**Target hygiene.** 344 payloads plus the manifest occupy 28.960472 MiB, below 40,000,000 bytes. I verified `verify_offline.py` against `bccb65055825ef6e7e42c094dc9e742401e8ec913a5491824fc59d156fb11203` before execution. `REPORT.md` begins exactly `A . E2 . [INFRA]`. `VERDICT.json` names revision 6, v5 and its pin, the correct hunt and 579. `certified`, `published` and `published_or_pushed` are all false.

I decoded 119 UTF-8 files, comprising 46 Python, 27 CSV, 21 Markdown, 14 JSON, seven text and four SVG files. I found zero U+2013 or U+2014 characters, including decoded JSON and XML. The ASCII escape sequences in `provenance_code/import_raw.py` line 7 implement input normalization. All 14 JSONs passed strict RFC 8259 parsing plus unique keys, scalar Unicode and finite binary64 checks. I checked the CSV widths and headers, parsed the Python and SVGs and verified CRCs in 209 NPZs and 17 PNGs. I inspected the four rendered figures and all 17 stamps. Figure 2 exposes the competing D4737 hit. Figure 3 embeds those same 17 selected stamps and points to the failed blind cases. Figure 4 places G374 below the blue threshold.

**Exact parity.** V5 and v6 have identical path sets. I compared the file buffers directly. The first five rows partition the 332 unchanged payloads.

| Unchanged | Equal / total | SHA-256 of the corresponding sorted digest list |
|---|---:|---|
| `data/` | 243/243 | `85fa03ecb8105f4edad3634ef8fa9e05c4cb1e6b3d6d936fefe974fede46c20f` |
| `outputs/` including `plate_index.csv` and `numbers.json` | 8/8 | `c6eff286e88a76c36d26908571ef37b1d52e1b455b7c27912c7b73d8f3d1bf13` |
| SVGs | 4/4 | `7c8b5123e0d1413f1125b3962abb15d697320882dd0ff7683d0e437f8b7f6232` |
| 18 protocol and 34 provenance files | 52/52 | `44386ac9cb87dec6f5eb275756dbc8ddcf321e3aa3483e22b20e15a27fdea6ad` |
| Entry script, ten other Python modules, 12 receipts, both COLUMNS files | 25/25 | `fd73a8fe7edceaa72869d63a52033b4ff0853e4d578e1241bbe45851115ae88c` |
| **Unchanged payloads** | **332/344** | `5163736bce13517050b3d11f09bdc9848d6546f5647d86fc5eb7319eaeb4607f` |

I separately resolved the latest applicable hash per embedded target in the two protocol hash lists. All **35/35** matched both versions, 15 protocol files and 20 provenance scripts. The subset digest is `c4cf18a0302ec1480287c99d4c9ed0ff83143f2ce6d1c83f38d542b190362f68`. The historical external files `mpc/num_seen.txt`, `plates.csv`, `b2/code/hdap.py` and `../run2/code/astclock.py` are outside that count. These lists establish internal consistency without independent timestamping.

**Exhaustive change list.** Four names changed both at root and under `code/templates/`, namely `GATE_V0_REPORT.md`, `README.md`, `RED_TEAM_AUDIT.md` and `REPORT.md`. The other four payloads are `VERDICT.json`, `code/checks.py`, `code/make_docs.py` and `receipts/prior_work_metadata.json`. Only `SHA256SUMS.txt` differs in addition. I found revision and lineage edits, the two attribution statements, the score-denominator clarification and the Gate check. No estimator, fit, plate value or draw changed.

## 4. Two sequential cold replays and a clean regeneration

Windows x64 build 19045, CPython 3.12.0, NumPy 2.3.5, SciPy 1.18.0. All execution used disposable copies in `D:/tmp_astra_hdap_m15_r5/`. I set `OPENBLAS_NUM_THREADS=1` and limited OMP, MKL and NumExpr to one thread. Each cold run used the same command.

~~~text
python -I -B verify_offline.py --pin 28f22c16acaf36808c813b5603b7995d0342aac506cd6a366ffe346e6ea92ebc
~~~

For each replay I created a new verified tree, interpreter, outer Win32 Job Object and empty private TEMP, TMP and TMPDIR directory. I created the process suspended, assigned it to the job, confirmed membership and one active process, then resumed the primary thread. I polled `JobObjectBasicAccountingInformation` about every 45 ms. **Only after `ActiveProcesses == 0`** did I query `PeakJobMemoryUsed` in `JobObjectExtendedLimitInformation`. I waited for the process handle and read the return code, logs, temporary directory and file inventory before starting the next cold run. The inner number measures the checking process's peak working set. The acceptance limit applies to the outer job. Separate diagnostic jobs could overlap. No OS page-cache flush or exclusive machine timing is implied.

| Measurement on 2026-12-29 UTC | Cold 1 | Cold 2 |
|---|---:|---:|
| Resumed | 03:12:04.726 | 03:21:14.542 |
| Drained | 03:21:12.397 | 03:29:28.438 |
| Wall seconds | 547.671 | 493.891 |
| PID / accounting polls after resume | 24232 / 12,047 | 31076 / 10,860 |
| Total / maximum active / final active | 3 / 3 / 0 | 3 / 3 / 0 |
| Outer peak bytes | 364,638,208 | 365,424,640 |
| **Outer peak MiB, limit 400.0** | **347.746** | **348.496** |
| Inner peak MiB | 311.0 | 310.8 |
| Exit / stderr bytes / remaining temp entries | 0 / 0 / 0 | 0 / 0 / 0 |
| stdout bytes / internal checks passed | 11,685 / 100 of 100 | 11,685 / 100 of 100 |
| File bytes equal to seal before and after | 345/345 | 345/345 |

Both runs passed the manifest check and all 100 internal checks, including 26 planted regression types. They reproduced the 192 scheduled image records, all 68 scored scans including 15 scrambles each with zero changes under equal refinement, and all 134 filter matrices with 40 resamples apiece. They rebuilt the linked outputs, figures and documents. I compared the actual files as well. **Sealed = cold 1 = cold 2 on 345/345 files**, including the manifest. The complete sorted inventory digest is `9d22284b5b147a36b4d7744897707f8cff0fd742eb3a61f54b4c8a311462f542`.

**Regeneration from absence.** A separate tree began with 327 files, retaining the original manifest and omitting all generated products. With `-I -B -W error` I invoked `build.main`, `figure.write` and `make_docs.write_docs` in order. All eight outputs, four SVGs, five Markdown files and `VERDICT.json` were recreated in 16.593 s. The job drained with exit 0, empty stderr and no temporary entries. The 18-file inventory digest was `9473f3c0193335c58c64e4e639b7dde0ce89046e485073d34cc73cc9a4b1816e`. The full tree again matched 345/345.

### Two targeted rejection tests

[`code/checks.py`](bundle_p2_m15_scans_v6/code/checks.py) lines 1440 to 1448 test crosswalk notes, reject the two stale phrases in both Gate files, REPORT and RED_TEAM_AUDIT, and require both explicit v11 credit sentences in each Gate file. These are literal checks. They do not enforce line positions or interpret arbitrary paraphrases. I checked the surrounding wording and line positions directly.

In two disposable derivatives I restored just one v5 line at a time in **both** the template and its generated report. I used separate scratch-only manifest digests to reach the unchanged validator. This keeps the two files mutually consistent even when their attribution is wrong.

| Reversion | Test manifest prefix | Document rebuild | Internal result | Exit / stderr bytes / active / temp entries |
|---|---|---|---|---|
| Line 12, GAVO | `d8f98bf0847f` | Pass | 99/100, Gate alone failed | 1 / 0 / 0 / 0 |
| Line 21, Sharda | `1aed65083d9d` | Pass | 99/100, Gate alone failed | 1 / 0 / 0 / 0 |

Each diagnostic listed both Gate files in `gate_prose` and `miss`, with empty `pr_ts` and `cw_v11`. The guard distinguishes the original narrative error from a broken render, an altered crosswalk or a timestamp conflict.

## 5. Live Gate V0

**Zero new competing HDAP reports found in the checked SkyDex scope.** I separated this result from the frozen SkyDex refresh of 00:12:28 UTC on December 29 and the external snapshot of 21:26:12 UTC on December 28. I reviewed the 29 search records and 48 assessments as historical receipts. R5 refreshed SkyDex, the named deposits and relevant archive evidence. The result is bounded by the sources, terms and times below.

- At 03:14:05 to 03:14:17 and 03:27:42 to 03:27:54 UTC I fetched the [hunt text](https://skydex.org/hunts.txt?id=misdated-historical-images), [HTML](https://skydex.org/hunts/misdated-historical-images), all 11 linked articles and [index](https://skydex.org/llms.txt). The ten articles in `receipts/fetched_pages.csv` still match their recorded lengths and SHA-256 values. The added [China-VO report](https://skydex.org/chinese-plate-archive-start-time-audit.md) concerns a different archive. Both live sets of 11 articles matched each other. The only relevant index line, 1063 then 1066, still matches the receipt and identifies [the same-project companion](https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md).
- I paged through the [latest PRs](https://api.github.com/repos/macrogrants/skydex/pulls?state=all&sort=created&direction=desc&per_page=100) by creation time, three pages of 100 distinct PRs per pass, 309 distinct overall. I searched titles, bodies and branch names and inspected file paths and available diffs for [all open PRs](https://api.github.com/repos/macrogrants/skydex/pulls?state=open&per_page=100). The first open response returned #5001, #5004 and #5005. The second returned #5001, #5013 and #5014. These concern charting, Roman transients, novae and a stellar system. PRs changed state during the check. Only [#4883](https://api.github.com/repos/macrogrants/skydex/pulls/4883) matched the HDAP block among recent PRs.
- PR #4883 was created at 19:54:47 and merged at 19:56:34 UTC on December 28, [commit 831b6e53](https://github.com/macrogrants/skydex/commit/831b6e53ff484212e4e474ae71cc0bd008b7b613). These events agree with all 338 companion notes. The historical `open_pull_requests` array in `receipts/gate.json` is empty even though [#4956](https://api.github.com/repos/macrogrants/skydex/pulls/4956) was open at the sealed refresh, as the Gate prose records. I did not use that array as an exhaustive list. The PR concerns Roman XMM-LSS and has no bearing on the attribution.
- I searched [SkyDex main at 9b8a5910](https://github.com/macrogrants/skydex/tree/9b8a5910ddf10ae357ab278a283a36b10166f22c) across Markdown, text, Python, JSON and CSV, including all 10,370 CSVs under `findings/code/`. I searched for HDAP, Heidelberg, lswscans, lsw.plates, plattenkatalog, observatory and instrument names, HEI identifiers and both Bruce IDs, then checked timing terms and context. The 122 lines in 40 paths include two timing-related lines, both matching the sealed excerpts. The [WFPDB follow-up](https://github.com/macrogrants/skydex/blob/9b8a5910ddf10ae357ab278a283a36b10166f22c/findings/followups/seven-plate-cameras-wrong-times/listed-time-is-often-the-middle.md#L117) names the host and the [companion](https://github.com/macrogrants/skydex/blob/9b8a5910ddf10ae357ab278a283a36b10166f22c/findings/hdap-heidelberg-catalogue-timing-audit.md#L58) covers the earlier catalogue. The [four WFPDB references](https://github.com/macrogrants/skydex/blob/9b8a5910ddf10ae357ab278a283a36b10166f22c/findings/code/seven-plate-cameras-wrong-times/single_dates.csv#L69-L72) map to B1606a, B1607b, B2511a and B2512b, all outside 579.
- At 03:30:14 UTC I completed the [comparison through 029787a0](https://github.com/macrogrants/skydex/compare/9b8a5910ddf10ae357ab278a283a36b10166f22c...029787a07a48740f1d43e48d52f640a8011d546e), reaching 50,077 paths and 10,382 `findings/code/` CSVs. Of 124 changed paths, I scanned 99 text files in full. Only two companion identifiers in the timestamp index matched. [Bloom's repository](https://github.com/profjsb/blinddate/tree/e34f5e2afc3a630672e8fcf8ae0fade51bcabc78) still pointed to the recorded revision. The two retained Heidelberg hits refer to asteroid (325) Heidelberga.
- The [hunt list](https://skydex.org/hunts.txt?id=misdated-historical-images) was unchanged at 03:30:06 UTC. A repeated open-PR response still carried the earlier HTTP date. At 03:30:24 UTC I obtained a fresh [open list sorted by update](https://api.github.com/repos/macrogrants/skydex/pulls?per_page=99&page=1&state=open&direction=desc&sort=updated) with only [#5001](https://github.com/macrogrants/skydex/pull/5001) and no next page. The newest PR in the refreshed recent list was still #5014.

## 6. Scale v1.0 decision and limits

**A . E2 . [INFRA]** applies to the reusable archive calibration catalogue, transformations and measured sample results. The impact is comparable to the controlled measurement in scale example #545 and the reusable recovery catalogue in #1452. The filter loss is a concrete change in retrieval. The stronger S anchor #1450 changed 55 of 56 scientific links. A similarly consequential change to downstream associations or a shared reference has yet to be demonstrated for this audit.

The rival archived epochs, shifted controls, instrument comparisons, matched scan tests, retained failures and cold regeneration support E2 for this bounded claim. Shared exposures and archive-derived times limit independence. Raw FITS extraction, upstream Gaia source IDs and quality flags, the 61 control star lists and independent shutter records remain outside the reproducible inputs. Original jackets favoring the recorded dates, a matched prospective sample favoring archived epochs or original filter records contradicting the inferred shifts could overturn the affected inferences. External replication of the same quantities or verified archive adoption would support E3.

**No R4 release correction remains.** This is a local P2 referee decision. The sealed machine flags remain false. I made no change to any bundle, no reseal of a source tree, no submission, publication or push.

VERDICT: ASTRA_CERTIFIED_P2_EUREKA
