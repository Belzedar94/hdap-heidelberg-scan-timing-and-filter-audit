A . E2 . [INFRA]

# ASTRA_R2 | Final P2 referee review of HDAP scans v3

Independent review conducted 28 to 29 December 2026 UTC. The subject is the local scan bundle. The previously released v11 catalogue is a comparison source.

**Decision. Withhold P2 certification for machine revision 3.** I reproduce the 579 flagged IDs, including 253 additional IDs relative to v11. Both cold runs return 98/98. The 16 successful blind dates on faulty plates have a median absolute error of 9.52 minutes against the proposed times. The export can nevertheless tell an observer that an unsolved clock passed screening. The reported median of 4.52 minutes includes six controls, and the orbit report assigns the largest error to the wrong plate. Those findings come directly from the pinned data and report. In separate trials on disposable copies the verifier also accepted an invalid UT minute and a changed Gate claim under a previously assessed path.

I reviewed `bundle_p2_m15_scans_v3` for SkyDex [misdated historical images](https://skydex.org/hunts/misdated-historical-images) against the 11 requirements of section 10 of [ASTRA_R1](ASTRA_R1_JOSH_M15_SCANS_V2_AUDIT.md), Scale v1.0 and the applicable P2, Gate V0 and archive checks of the pre-release forensics playbook. The proposed grade was visible. My grade applies to the measured metadata discrepancies, the transformation rules and performance on the stated samples. It does not certify 579 exact physical reconstructions, 579 first discoveries, or the release machinery. Times of inspection below are UTC. Historical dates use the nominal UT convention of the tables. The UT label alone cannot establish modern UTC precision on nineteenth-century observations.

## Closure at a glance

| R1 item | Finding at this seal |
|---|---|
| 1. Plate export | **Open.** Set arithmetic and the six requested compositions reproduce. Seven unsolved cases become passes, G1276 contradicts the null policy, and a count of likely cases mixes units. |
| 2. Clock evidence and figure | **Closed for the requested tests.** The 103 non-MPC N rows are qualified. Integer joins, solar cuts, F census and figure markers reproduce. |
| 3. MPC and Horizons | **Open in interpretation.** Both selectors reproduce. One held-out N observation is used twice. The claimed D3075 maximum is wrong. |
| 4. Gate and priority | **Open in receipts and wording.** The live overlap result stands. The source locator, merge time, assessment binding and novelty labels need repair. |
| 5. Draws and provenance | **Closed at the declared archive boundary.** Both schedules, prefixes, amendments and the repaired Sun tool check out. |
| 6. Asteroid clock | **Replay closed, reporting open.** All 68 scans and both null budgets reproduce. The faulty-stratum median must be recomputed. |
| 7. Stellar clock | **Qualified closure for summary arithmetic and seven final fits only.** An isolated control value remains unauthenticated. Apply the R1 summary-only exception explicitly. |
| 8. Filters | **Closed for the scoped measurements and decisions.** Small-sample uncertainty is solver-sensitive on three no-answers. |
| 9. Inputs and receipts | **Open.** The old combined counterexample is rejected. Canonical UT and assessment content are incompletely bound. |
| 10. Failure paths and presentation | **Open.** Resource and cleanup trials pass. Some errors lack a field locator and regenerated documents repeat factual errors. |
| 11. Independent retest | **Performed. Promotion conditions unmet.** Two clean passes and rejection of all eight original trials do not establish all component claims. |

## Custody and cold execution

I treated the three supplied trees as read-only. I independently re-enumerated files, checked the exact LF manifest serialization and all payload digests, checked the entry point before execution, and compared the full inventories before and after the review. I examined the source trees for links, reparse points, bytecode, cache folders and named NTFS streams. Only disposable copies under the stipulated D-drive scratch root were executed or changed. The report is the only audit deliverable outside that root.

| Tree | Payloads + manifest | Bytes | SHA-256 of `SHA256SUMS.txt` |
|---|---:|---:|---|
| `bundle_p2_m15_scans_v2` | 338 + 1 | 24,651,297 | `194a61021795116fcd8a3586bc2b5f83d3e8949fc5b17d5c76db85688a329617` |
| `bundle_p2_v11` | 52 + 1 | 11,189,724 | `1ab93262d9f6e79f91212bba95618fe05169314b8552ddb78d9d57ee232f1522` |
| `bundle_p2_m15_scans_v3` | 344 + 1 | 29,630,766 | `a53b6b4470f123532c8f7a3562dc1c100532a3ea9cbd2b56c1d30fa0f3340cad` |

All four external pins match. The SHA-256 of `verify_offline.py` is `bccb65055825ef6e7e42c094dc9e742401e8ec913a5491824fc59d156fb11203`. All three inventories have zero caches and no unexpected files or streams. The target is 28.258 MiB, below 40,000,000 bytes. The 34 image protocol and provenance files with applicable local hash records plus the main protocol give 35/35 byte-identical to their v2 counterparts and matching the applicable final hash records. The digest of those 35 inventory lines in the convention below is `c4cf18a0302ec1480287c99d4c9ed0ff83143f2ce6d1c83f38d542b190362f68`. Of 52 files across `protocol/` and `provenance_code/`, only the unpinned `provenance_code/sun_check.py` changed. This does not authenticate superseded script versions or supply an external timestamp.

All 119 text files decoded as UTF-8. I checked for U+2013 and U+2014 in source text, decoded JSON keys and values and parsed SVG text and attributes. Zero occurrences. The 14 JSON files satisfy RFC 8259 and the additional duplicate-key, scalar-value and finite-number checks. The 27 CSVs have consistent field counts and distinct headings. The 209 NPZ containers passed ZIP integrity checks. I also checked the 46 Python files as source and the four SVGs as XML. Line 1 of `REPORT.md` is `A . E2 . [INFRA]`. `VERDICT.json` has `machine_revision=3`, `claim_type=catalogue_and_scan_metadata_audit_batch`, `batch_count=579` and `published=certified=published_or_pushed=false`.

I used Windows x64, Python 3.12.0, NumPy 2.3.5 and SciPy 1.18.0. In each new complete copy I set `OPENBLAS_NUM_THREADS=1` and private TEMP, TMP and TMPDIR, and ran

```text
python -I -B verify_offline.py --pin a53b6b4470f123532c8f7a3562dc1c100532a3ea9cbd2b56c1d30fa0f3340cad
```

The supervising process created the interpreter suspended, assigned it to a new outer Win32 Job Object, confirmed one active member and resumed its main thread. I polled basic accounting until `ActiveProcesses == 0`, then queried `PeakJobMemoryUsed` from extended limits. Each job accounted for three processes, with a maximum of three live. The second started after the first drained and was rehashed. Cold means a new process family, copy and private scratch, without purging the operating system file cache. Independent negative trials ran in other jobs on this host. Wall times are descriptive only.

| UTC on 2026-12-28 | Wall s | Polls | Final active | Peak bytes | Peak MiB | Exit | stderr B | Checks | Left in TEMP | Equal files |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 23:25:56.538 to 23:35:33.366 | 576.826 | 14,181 | 0 | 361,512,960 | 344.7656 | 0 | 0 | 98/98 | 0 | 345/345 |
| 23:35:47.575 to 23:46:06.117 | 618.540 | 15,205 | 0 | 360,194,048 | 343.5078 | 0 | 0 | 98/98 | 0 | 345/345 |

Both peaks satisfy the 400.0 MiB cap. The 98-check summary excludes the separate initial manifest PASS line. Sealed, cold 1 and cold 2 match on every path including the manifest. I also started a separate build tree with **all 18 generated files absent**, ran `build.main`, `figure.write` and `make_docs.write_docs` in that order, and compared eight outputs, four figures, five Markdown documents and the verdict. All 18 were regenerated identically in 23.551 s, exit 0, zero stderr and no residue, giving 345/345 again. Raw source material was copied as input. For repeatability my inventory digest is SHA-256 of sorted lines `hex_digest  relative/path` with two spaces, forward slashes and LF including the last line. Including the manifest it is `5827f93b361ef0d75893419628dc17030acad0346bfd0a831b3d1595ddfc6eb1`. For just the rebuilt 18 it is `37ba849574914f632bba49eca8ebbcf2ae8ca82447235e605be2b0e62d615085`.

## 1. What a catalogue user would receive

I used a separate reader and classification script for the archived times, signed components, catalogue matches, donor search, field geometry, solar cuts, joins, intersections and interval arithmetic. I used the reported S decisions as hypotheses and reapplied the corresponding changes. I distinguished rechecking a transformation from independently establishing which plate was exposed. In the [GAVO HDAP table](https://dc.g-vo.org/tableinfo/lsw.plates) projection there are 19,603 file keys for 19,591 plate IDs, of which 12 have two files. All file keys map back to exactly one index row. Archived `dateObs` agrees with the arithmetic midpoint of the two supplied endpoints to 0.000021 s, even when the interval is backwards. It is not independent confirmation of the date.

### Set accounting

| Selection rule | Time IDs | O IDs | Both | Union |
|---|---:|---:|---:|---:|
| Shown under the package convention | 459 | 132 | 12 | 579 |
| Drop N supported by the run alone unless another shown fault survives | 379 | 132 | 12 | 499 |
| Drop every N without its own MPC match unless another shown fault survives | 359 | 132 | 12 | 479 |

The shared contribution is 125 non-Bruce E + 29 M + 137 N + 43 C + 37 F = 371. The slip table has 200 file rows for 196 IDs, 92 shown, 101 likely and three open. Four shown IDs are already in the 371, leaving 88 additional. Thus 447 are time-only, 120 filter-only and 12 both. The 12 are B9745b, C454, C459, C464, C1068, C1678, C2143, E9, E162, E163, E179 and E5911. All have intersection audit entries. All 28 open-point flags survive, nine for clocks and 19 for object/field conflicts, including 22 in the 579. These flags are distinct from the three open slips.

Of the 459 time flags, 452 have nonblank proposed intervals. Two C rows, G1262 and G1263, describe the first exposure of several nights. A bracket or a selected exposure should not be used as the photon-weighted midpoint of a stack. The baseline 0.20 and 0.62 minute absolute percentiles are conditional on finding nearby MPC positions within five minutes. They do not measure the probability of choosing the wrong day, observer, field or camera.

### Composition and exceptions

| Plate | Order verified | Final interval in nominal UT |
|---|---|---|
| B7651b | Add a day to the end, then subtract a day from both endpoints | 1957-05-01 23:55:52 to 1957-05-02 00:56:52 |
| D5128 | M adds one day, then S adds one year | 1939-05-23 23:57:27 to 1939-05-24 00:42:27 |
| G707 | N adds 12 h, then S adds one month | 1893-04-13 21:10:00 to 21:30:00 |
| G709 | Same sequence | 1893-04-13 21:50:00 to 22:10:00 |
| G711 | Same sequence | 1893-04-13 22:26:30 to 22:46:30 |
| G722 | Same arithmetic, N itself remains likely | 1893-04-17 20:52:00 to 21:02:00 |

There are nine `composed_once` trails in all. B8216b, B8260a and B8261b also have proposed month changes with only likely S evidence. On B8216b the shown E status does not establish the month. On G722 the shown S status does not settle the N interpretation. Its M44 field discrepancy is 70 degrees. D5128 retains a 105 degree Sebastiana discrepancy. An index consumer needs the confidence of the final interval separately from detection of a defective field.

**Four discrepancies require action.**

1. `outputs/checked_plates.csv` lines 755, 756, 8771, 8772, 9338, 13330 and 14702 say `impossible time, not solved` for B422a, B423b, B9092a, B9093b, D73, E167 and G1833. All seven become `passed_no_fault_seen` with empty time evidence in `outputs/plate_index.csv`. The fallback in `code/build.py` lines 602 to 609 omits this population. B422a, for example, has an archived midpoint with the Sun about 13.4 degrees above the horizon. Some of the other seven only cross a twilight margin. Preserve the failed screen as unresolved without promoting them to confirmed errors. This would move the pass count from 12,648 to 12,641.
2. All seven multi-night F, 13 unknown-clock F and the open slips B1588a, B8936b and B9714b have null final times. All 26 E? rows lack a shared-fault solution, but only **25 of 26** have blank index endpoints. `REPORT.md` line 36 is false for G1276. Compare `corrections.csv:817`, `single_slips.csv:166` and `plate_index.csv:14233`. A separate shown S substitution takes 1898-09-26 21:34:16 to 21:44:20 from r9476, MJD 14558.90229. The index attaches an 8.2 minute half-gap computed from the rejected minus 390 s raw interval versus 600 s logged. The substituted bracket is 604 s, a difference of four seconds. See `build.py:523-530,570-576` and the omission of E? from `checks.py:1076`. The four requested null lists cover 48 distinct IDs because B8936b appears twice, and 47 are blank. Retain the alternative explicitly while enforcing the stated null rule, or document and test the S exception with uncertainty from its own interval.
3. `VERDICT.json:84` gives `likely_only=144`. `make_docs.py:272` adds 43 likely shared classifications to 101 likely slip IDs. B8260a and B8261b occur in both, making 142 distinct IDs with some likely evidence. B8216b and G722 have another shown component. The index has **140** with `time_status=likely`, of which 118 have `population_disposition=time_likely_only`, 15 are prior Bruce E and seven are filter-only flags. Export separate set counts.
4. `REPORT.md:177` calls 4,375 ObsCore intervals containing the corrected exposure. Both boundaries of all 19,603 rows are at fractional MJD 0.5. There are 15,121 zero spans, 76 inverted spans and 4,406 positive spans. I recover 4,375 from the intermediate `cs,ce` rule in `numbers_.py`, including the fallback to a point at the raw midpoint for multi-night G809. Excluding that point gives 4,374. Substituting the index proposals wherever supplied and retaining the otherwise unchanged intervals gives **4,344**. Thirty positive spans lose containment, 21 shown and nine likely, including B2617a. This is a sensitivity to the stated definition, not an additional set of faulty plates. State the stage and exclude unknown exposures from claims of full containment. The separate Wolf table has 387 IDs, shifts of 2 to 246 s and a median absolute offset change from 2.68 to 0.22 min on the 66 with comparisons.

## 2. Shared clocks and visual checks

* **E and M.** There are 552 E file rows for 549 plates, 473 ordinary crossings and 76 signed end clocks. The one-day end repair fits within 61 s on 528 IDs and within 1,625 s on all. Solar limits reproduce at about +14.271 degrees minimum before and -15.905 maximum after. Of 419 Bruce E, 404 are shown and 15 likely. Of 130 other E, 125 are shown. M has 30 signed start cases, 27 joins, 29 shown and D4727 likely. The sign by itself cannot diagnose the day. The comparison set includes 24 signed starts consistent with the morning date.
* **N.** Applying the actual Sun height at most -6 degrees and target altitude at least +5 degrees gives 147 selected of 150 archived plates in G498 through G746. G515 and G637 are F and G585 is E?. The last selected plate is G745 on 1893-05-21. G746 is a catalogue entry outside the selected archive rows. The protocol's October date does not describe that endpoint. Outside the run I find 113 passing only as recorded, one failing both and zero passing only after 12 h. Of 147, 142 have positive archived solar altitude. G572, G574 and G635 have the Sun below zero and the target above zero but fail a margin. G594 and G636 put the target below the horizon. Revised solar altitude reaches at most about -11.489 degrees.
* **Discrimination.** Shifting both endpoints by 43,200 s leaves all 147 durations unchanged. Of 147, 34 have own MPC evidence, ten are likely and 103 are explicitly `shown, run-level support` in `corrections.csv`. On the 103 I recover 13 joins, nine one-day catalogue advances and two overlaps, G633 and G635. Thus 20 have either sign and 83 neither. G707, G709 and G711 survive through S, explaining the loss of 80 or 100 time IDs in the two sensitivities and the 100 literal run-level labels left in the index.
* **Joins.** I used integer seconds, same instrument, within six rows and a nonzero serial-number difference of at most three, separation below 1.5 degrees and `-36 < gap_s < 1200`. Sort by signed gap, numeric plate number and textual ID. I recover 17 N joins. G667 ends at 22:19 and G668 starts at 22:39 on 1893-02-06, exactly 1,200 s and excluded. G2582 picks G2581 over G2583 at 330 s. G2584 picks G2583 over G2585 at 270 s.
* **C and F.** C has 54 next-day cases, 41 shown single, two shown multi-night and 11 likely. F has 50 preceding-row candidates before veto, 24 immediately preceding. G973 has two archived matches and zero proposed. The remaining 49 plus G5 and G7 linked to D4441 give 51. The 31 proposed brackets include 30 shown and one likely, G748. Of the 31, 23 resolve a duration discrepancy. Seven multi-night cases bring the shown count to 37. Thirteen unknowns are excluded. Twenty of 31 have only proposed matches, D4737 has one at each clock, giving 21 with proposed support. B1716a and B1717b have excess spans of 3,561 and 3,573 s.
* **Figures.** I rendered and inspected all four sealed SVGs. Figure 1 separates the clock offsets. Figure 2 visibly shows 21 proposed rows, 20 exclusive, and the hollow orange ring for the archived hit on D4737 alongside its proposed hit. Figure 3 shows selected stamp examples, with failures disclosed. Figure 4 distinguishes the uncertain C387a, the G374 boundary case and A108 at 0.515. I saw no material clipping. These are illustrations of the tested subsets.

## 3. MPC 024 and Horizons

I parsed all 18,636 distinct fixed-width lines, checked station 024, converted sexagesimal coordinates including fractional minutes, used the wrapped RA difference projected by cosine of declination and separated the development 16,445 from the held-out 728 numbered, 1,274 unnumbered and 189 comet records. The coarse count is 4,138 with at least one coarse coordinate, including 4,124 with coarse RA. Applying the shared-fault box and time windows and the separate slip witness rule reproduces the multiset of 1,223 published matches for 275 fault/plate pairs. There are 734 distinct lines. Of the 459 time IDs, 156 have a witness. On a spherical four-edge test 1,199 of 1,223 pairings are inside, and each of the 275 pairs has at least one inside.

The following entries count matches within five minutes divided by matches within six hours. Control windows are centered on the record. A single MPC line can count on more than one plate. The last column sums the 12 signed shifts at 3, 5, 7, 17, 19 and 21 h.

| Stratum | Held out | Pooled | Pooled recorded within 5 min | Pooled shifted hits |
|---|---:|---:|---:|---:|
| E | 60/71 | 834/922 | 0 | 0 |
| E outside Bruce | 9/17 | 61/142 | 0 | 0 |
| M | 1/1 | 19/41 | 4 | 0 |
| N | 2/2 | 49/73 | 0 | 2 |
| C | 0/0 | 14/21 | 0 | 0 |
| F with interval | 4/5 | 93/104 | 1 | 0 |
| Bruce controls | 1,166/1,190 | 10,902/11,364 | 10,902 | 5 |
| Walz controls | 186/420 | 1,423/3,400 | 1,423 | 35 |
| Wolf controls | 18/19 | 90/128 | 90 | 0 |

P1 passes on the original E set. The post hoc non-Bruce split alone falls below 60 percent. Moving E back a day yields ten otherwise unexplained matches on B7445a and B7446b, five each. P3 fails on Walz at 44.3 percent. Multiple exposures make the wide denominator sensitive to other exposures of the same field. The failure must stand. M, C, F and the single slips were exploratory.

**P2 has only one distinct held-out observation.** G683 and G684 both use the same 80-character `I93F00C` line at 1893-03-21.91458. The two +3 h null matches on G677 and G678 likewise share the single `00104I93F00A` line at 1893-03-17.00. The held-out N shifted count is zero. Applying the P4 threshold to the pooled pairing count gives 2/49 = 4.08 percent, above 2 percent. The bundle preserves those hits, but `REPORT.md:88,95` and `RED_TEAM_AUDIT.md:16` call the held-out pairings two lines. The distinction matters for the evidential weight of the run.

### Orbit comparison and its limits

I reconstructed the numbered-object selector in precision, absolute time difference and line order, then repeated it after the outline cut. I used unit vectors for the outlines and angular separations. I validated the Earth DE441, station 024, airless, ICRF, degrees and JDUT contract of the [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) excerpts. Primary receipts contain 255 distinct requests and 1,165 epochs. The extra three contain 15 epochs. Multiple rows can share a request. Maximum discrepancies from the rounded position columns were at most 0.0000005 degree and from the displayed separations below 0.053 arcsec.

| Selection | Pairs | Distinct MPC lines | In outline | Corrected nearest | Median corrected / archived, arcsec |
|---|---:|---:|---:|---:|---:|
| Primary | 269 | 184 | 266 | 267 | 2.700 / 416.200 |
| Strict in-outline | 269 | 185 | 269 | 267 | 2.718 / 416.200 |
| Within 459, either selector | 151 | 115 | 151 | 149 | 4.415 / 543.565 |

All three primary positions outside the outlines are Bruce E. The replacements below were checked live on 2026-12-28 at 23:28:53 to 23:29:06 UTC, at 8.7216 degrees east, 49.3985363 degrees north, 0.570533 km. All 15 data lines matched. The EOP filename advanced from `eop.261225.p270323` to `eop.261228.p270326`. I did not re-request all 255 primary answers.

| Plate | Old ID | New ID | New corrected / archived miss, arcsec |
|---|---|---|---:|
| B7252b | 27131 | 00317 Roxane | 2.923 / 403.520 |
| B7490b | 00058 | 01150 Achaia | 14.417 / 335.050 |
| B9329a | 00133 | 00257 Silesia | 2.945 / 372.116 |

On 37 rows an archived epoch coincides with a one-day alternative at the stored precision. B2167a and B2168b reuse the same 00587 observation, about one degree off at all tested times. Both fail. The 32 other corrected misses over 15 arcsec include 24 coarse-RA rows and eight with seconds, B4974a, B4975b, G498, G499, G502, G503, G658 and G659. **The maximum in these 32 is 274.873 arcsec on D3075 (01047)**, against 646.604 archived. The 3,670.5 arcsec assigned to D3075 in `REPORT.md:112` is the rounded 3,670.499 on B2168b. See `data/orbit_check.csv:136,176-177`. `orbit_time.py:371-383` filters the count but takes a global maximum. Generate both the label and maximum from the same subset. Temporal selection, shared lines and possible reuse in orbit fits limit this to conditional clock consistency. Neither unique attribution to a piece of glass nor blind independence follows.

## 4. Live Gate V0 and priority

**Within the ten linked entries I found zero additional external HDAP correction overlaps.** I verified the same-project companion separately. The sealed pass is dated 2026-12-28 21:26:12 UTC. Its 29 search records are earlier, 09:46:49 to 09:53:39, comprising seven Zenodo, five repository, five issue, four code, four DataCite and four arXiv queries. I checked the 48 assessment rows and the actual positive sources. This is a bounded recheck of the defined block. I did not recreate every historical search result or establish global priority.

I fetched the [text index](https://skydex.org/hunts.txt?id=misdated-historical-images), [hunt page](https://skydex.org/hunts/misdated-historical-images), [site index](https://skydex.org/llms.txt) and all ten linked articles at 23:29:16 to 23:29:28 UTC. All three index hashes changed. Their respective refreshed SHA-256 values were

```text
e916ac5e6eca7bf9c68bb6888be2f309d2153f6259cdfd5b6a304087dcec3c4f
9eff7e34f58432876fe370d35c2fc4bdc549105b1be2162e132ed4e38e79d170
e2ec4064de05996f498912409f691312dbe8f0b74b30452940b3daf1c2b72813
```

The ten article lengths and hashes match `receipts/fetched_pages.csv`. Reapplying the original `BLOCK` expression reproduced every count and stored article excerpt. The two POSS entries, Harvard and Harvard FA, Victoria, early Moon, Tartu Juno and APPLAUSE give zero hits. [Seven cameras](https://skydex.org/seven-plate-cameras-wrong-times.md) gives five references. Its [auxiliary dates](https://github.com/macrogrants/skydex/blob/028e802c/findings/code/seven-plate-cameras-wrong-times/single_dates.csv) contain B1606a, B1607b, B2511a and B2512b, all outside the 579. The [companion](https://skydex.org/hdap-heidelberg-catalogue-timing-audit.md) gives 52 mentions and is the only corresponding site-index line.

I checked 300 distinct recent PRs, spanning numbers 4638 to 4941, and the open list, empty at inspection. The block match is [PR 4883](https://github.com/macrogrants/skydex/pull/4883). [GitHub's record](https://api.github.com/repos/macrogrants/skydex/pulls/4883) shows creation at 19:54:47 and merge at **19:56:34 UTC** on 2026-12-28, commit `831b6e53ff484212e4e474ae71cc0bd008b7b613`. The 107 s discrepancy comes from `provenance_code/gate.py` collecting `created_at`. Correct `REPORT.md:12`, `GATE_V0_REPORT.md:24` and `receipts/gate_notes.txt:3`.

The repository advanced from `028e802c` to `238bb7bec059a503a5d810c24d37518dfb7bae42`. I retrieved the 35 paths listed in the receipt at the sealed revision and checked the two source documents again at the later revision. Both documents are unchanged. Applying the repository line search to the listed files returned two correction passages. The auxiliary dates CSV was checked separately by ID. The WFPDB follow-up excerpt is at line 117. The alleged `FETCH_HEAD:findings/hdap-heidelberg-catalogue-timing-audit.md:1:` excerpt is line 1 of the rendered article. [The actual file](https://github.com/macrogrants/skydex/blob/028e802c/findings/hdap-heidelberg-catalogue-timing-audit.md#L1) opens with YAML delimiters. Its title is on line 4 and the repository search finds the qualifying passage on line 58. This is a source-locator error. Separate the web and Git extracts and bind their text to the assessment. The GitHub comparison response has a 300-file cut, so I make no whole-repository completeness claim beyond the stated sources.

### Crosswalk reconstructed by source and fault

I get 1,127 distinct rows for 1,020 IDs. The totals below count relationships. They cannot be subtracted as independent populations.

* **Donal Hill.** [Zenodo 24090376](https://doi.org/10.5281/zenodo.24090376) and the [registration sources](https://github.com/donalhill/lost-light-heidelberg/tree/registration/heidelberg) agree on the relevant files. The ZIP matched its deposited checksum. The prior diagnosis and procedure cover 427 inverted Bruce IDs, 419 E plus eight open. B7651b enters the 579 through its additional S fault. Saying the entire union is outside Hill's plate IDs is literally wrong. The exclusion is of the Bruce E diagnosis. The 25 Bruce F relationships document a prior procedure or value. I reproduced eight logbook transcriptions, B1340a through B1347b, to 0.1 s after the noon and local offset conversion. Six pair epochs cover 11 F IDs, adding B103b, B1680a and B1681b. They are shared epochs, with a largest difference of 28.23 s on B103b. Applying the catalogue procedure to all 25 agrees within 0.424 s at index precision. This is prior timing evidence. The copied-row diagnosis is a separate claim.
* **Gautam Sharda.** [Zenodo 25699371](https://doi.org/10.5281/zenodo.25699371) also matched its ZIP checksum. The 276-ID plan and 138 shutter pairs include seven rollover pairs, 14 E IDs already in Hill's set, with zero repaired-ID overlap with the 579. The pairs are B7445a/B7446b, B7573a/B7574b, B7622a/B7623b, B7660a/B7661b, B7703a/B7704b, B7725a/B7726b and B7731a/B7732b. B6132a and B6133b overlap the plan with zero shift.
* **GAVO.** The [r9476 catalogue](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9476/hdinputs/lswscans/res/plattenkatalog.csv) and [r9489 catalogue](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9489/hdinputs/lswscans/res/plattenkatalog.csv) matched both raw SHA-256 receipts and all normalized rows, 21,288 after ten nonplate rows and 11,591 respectively. I matched 149 and 36 time relationships across statuses and 132 prior filter entries. Under the shared precedence rule 78 of 371 have r9476 values, 33 more r9489 and 260 neither. Another 26 of 88 additional S have r9476 values. Prior values alone establish no prior diagnosis. All 21 selected lines of [calibrate.py](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9526/hdinputs/lswscans/bin/calibrate.py) and nine of [positions.rd](https://svn.ari.uni-heidelberg.de/svn/gavo/!svn/bc/9526/hdinputs/lswscans/res/positions.rd) agree after whitespace normalization. Fresh TAP GET and POST attempts for `lsw.plates` and `ivoa.obscore` timed out, including a small probe. My row-level claims about those tables apply to the pinned extract. The independent SVN verification succeeded.
* **Joshua Bloom.** At [blinddate e34f5e2](https://github.com/profjsb/blinddate/tree/e34f5e2afc3a630672e8fcf8ae0fade51bcabc78) both cited JSON records refer to asteroid (325) Heidelberga. Bloom is credited in metadata. There is no positive HDAP ID row to add.
* **Companion v11.** I downloaded the [published deposition](https://doi.org/10.5281/zenodo.25728686) at 23:54:51 UTC. The ZIP checksum matched and all 53 member files matched v11, including the externally pinned manifest. Its 338 proposals comprise 130 non-Bruce E, 144 N and 64 S. Of these, 326 overlap the time set and 12 provisional cases, five E and seven N, are likely here. All 12 O/time intersections are already v11 IDs. Thus **133 additional time IDs + 120 filter-only IDs = 253 additional IDs**. The disjoint 133 are 43 C, 37 F, 24 M including D5128 and 29 other S under precedence. Five shown M IDs already appear in v11 through slips, D4785, D4810, D4835, D4976 and D4983. Newly identified mechanisms and new IDs are different quantities.

`VERDICT.json:35,440-441` still gives unqualified `not_reported_before` counts of 459, 132 and 579 alongside the correct overlap numbers. Rename these fields to identify flags and the baseline. Retain 579 as the batch count, 326 as companion overlap and 253 as the increment against that companion alone.

## 5. Sampling, amendments and provenance

I ran both functions in `code/draw_replay.py` from a scratch copy. Each returned an empty error list. I separately recomputed SHA-256 order with the two literal prefixes `hdap image test ` and `hdap filter test `, checked file/plate identity, ranks, requested quotas and the exact attempted prefix in every stratum. I checked raw exposures and recorded midpoints against the image schedule, catalogue and archive fields against the filter schedule and full record equality of the initial two schedules combined with `sample_all.json`.

| Draw | Scheduled | Attempted | Replaced | Solved or read |
|---|---:|---:|---:|---:|
| Initial image strata | 127 | 54 | 7 | 47 |
| F, C and unknown F | 33 | 17 | 3 | 14 |
| Enriched controls | 32 | 10 | 2 | 8 |
| Image total | 192 | 81 | 12 | 69 |
| Nine main filter strata | 90 | 51 | 4 | 47 |
| Separate Bruce comparison | 3 | 3 | 0 | 3 |

I also rederived both scheduled epochs for all 192 entries, including reserves. The underlying endpoint arithmetic matters. For example B7687a rounds to MJD 35984.989062 from the endpoints, with a one-unit difference in the last decimal if one adds 0.5 to the stored floating-point midpoint instead. The first 160 entries plus 32 later entries account for all reserves. The five unknown-F ranks are -1. The image replacements all have reported RMS above 1.6 pixels, from 1.64 to 42.69. The four filter replacements are A313, F12, A584 and F7089. I checked the recorded reasons and order. The discarded astrometric fits cannot be reproduced from the final source lists.

The adapter preserves the historical M set, development exclusions and the S eligibility difference for D381, D382, G1382 and G1386. The late additions displace reserves at rank 12 or later, after the last used S rank 7. The adapter supplies the current interface for the historical `sample.py` and `sample2.py` logic. It does not reconstruct the missing `b2/code/hdap.py` or `../run2/code/astclock.py`. The hash histories and 13 image amendments support an internal chronology. The calendar protocol corrects its time to 00:32:27 UTC. The Bruce half-frame change followed known results for B7573a and D4994. D4704 stayed in the draw after downgrade. The service switch had seven known attempts, corrected from six. D5158 was skipped after six year cases. The enriched arm followed 64 initial outcomes. The Bruce comparison was planned after nine main reads, corrected from 11. The old-plate inventory was corrected from 69 to 89. These distinctions preclude treating every arm as a single externally preregistered experiment.

I ran the repaired `provenance_code/sun_check.py` in a scratch copy with new destinations. Live return code 0, zero stderr, all 23 CSV rows byte-identical. Ten pairs of solar altitudes agreed with the independent solar calculation within 0.00444 degree. The three geocentric Sun-Earth-Moon angles for D2050 are 168.0732, 173.7550 and 179.3344 degrees. The obsolete answer interface and positional Moon call no longer block execution.

## 6. Blind scan timing

Beyond the two full verifier runs I used a separate serial driver for the originally hashed `provenance_code/image/imgclock.py`, whose SHA-256 starts `65f004ec30802c7a`. I checked the 68-file identity, source count, exposure, seed derived from the plate name and the deterministic offset of the 2.6-year grid. There are 49 windows of 950 nights and 19 of 951, or 9,305,136 grid times before drift signs and scrambles. The 69th solved plate, B8037b, has a reported 1,926-star fit and no bright trajectory, hence no clock array. That upstream absence cannot be verified from an absent array.

I reran the original real-list search at `refine=20` and 15 reflected/translated nulls at `refine=6`. I separately used 20 for each null, reusing only invariant length and magnitude densities. I compared the real peak, distant rival, match rule, null maximum, report bit, reported epoch and width, both direct scores and scrambled maxima, counts and stored contributing names. All 68 agree at output precision, **24 reports and 44 nonreports**. All 1,020 individual null scores agree between budgets at two decimals, maximum change of the per-plate null maximum 0, decision changes 0/68. The individual null vectors are reconstructed during replay. The results CSV stores maxima. The reflected lists do not justify an analytic 1/16 bound.

| Stratum | Attempted | Solved | With arrays | Blind reports | Within 30 min of proposal | Direct wins when either score > 6 |
|---|---:|---:|---:|---:|---:|---:|
| C | 6 | 6 | 6 | 3 | 3 | 5/5 |
| E Bruce | 5 | 4 | 3 | 2 | 2 | 2/2 |
| E Walz | 10 | 8 | 8 | 2 | 2 | 2/2 |
| F with proposals | 6 | 6 | 6 | 5 | 4 | 4/4 |
| M | 8 | 8 | 8 | 1 | 0 | 2/2 |
| N | 8 | 8 | 8 | 3 | 3 | 5/5 |
| S | 8 | 8 | 8 | 2 | 2 | 6/6 |
| Faulty total | 51 | 48 | 47 | 18 | 16 | 26/26 |
| Of these, within 459 | 45 | 43 | 43 | 16 | 14 | 24/24 |

The conditional rate is 16/18, unconditional among solved 16/48, and across attempts 16/51. None of the 18 lands near the archived midpoint. D4969 is off by -773,317.90 min and B2168b by +1,536.26 min, both single-object hits. I1 and I4 fail as universal predictions. M has zero correct blind recoveries. Direct comparison under I3 is a different test, searching within 15 min of supplied times. Contributions are 60 versus one, or 54 versus one in the headline subset. Correlated fields, reused objects and selection prohibit a simple independent-trials significance claim.

**The faulty-stratum error median in `REPORT.md:120` is wrong.** For the 16 successes take `1440 * abs(reported_mjd - corrected_middle_mjd)`. The middle two errors are 9.16272 and 9.88560 min, so the median is **9.52416 min**, maximum 21.89232. `code/image_test.py:268-269` admits six enriched controls, giving 4.52448 min on 22 successes. The template places that pooled statistic in the faulty-only sentence. Label both populations in the report and verdict. No success count changes.

I repeated a dense one-minute real-list scan for all 24 reports over the nights with trajectory support. All 24 report decisions and best minutes survive with the original null maxima. B1712a's rival moves from 10.48789 to 10.60335, leaving margin 11.04437. B1712a and B1713b give epochs 34.00 min apart despite local widths of 6.9 and 4.8 min. The widths understate field and model uncertainty.

The original general controls yielded 0/11 reports and two direct scores above six, so I2 was untested. The later asteroid-enriched I8 arm gave 6/8 reports, all six correct and 8/8 direct scores above six. The five unknown-F attempts include three replacements and zero reports from the two solved cases. B7274b uses the same placeholder twice, so its Kleopatra match cannot adjudicate I5. The clock search is blind conditional on the supplied data. The extraction propagated Gaia to the header year plus 0.5 and the arrays already contain source selections and trajectories. Raw scans, the full extraction chain and the orbital inputs are outside this replay.

## 7. Stellar proper-motion clock

I independently fit the seven final matched-star arrays by least-squares projection. For each axis I removed the fourth-degree spatial polynomial and four brightness terms from the displacement and proper-motion vectors, fitted one common time coefficient, iterated the radial clipping and estimated its doubled error with `2n - 39` degrees of freedom. Retained star counts agree exactly. Maximum absolute differences are below 0.005 year in the fitted epoch, 0.009 year in doubled error and 0.005 arcsec in robust scatter. Repeating the final fit is weaker than redoing the two Gaia matching starts. The star fits below use the matched lists saved at the solution from the proposed start.

| Plate | Recorded year | Proposed | My fitted year | Doubled error | Retained |
|---|---:|---:|---:|---:|---:|
| B5260b | 1902.66 | 1927.24 | 1927.676 | 1.213 | 5,144 |
| B5853b | 1939.97 | 1930.97 | 1932.208 | 1.746 | 3,743 |
| D4849 | 1837.52 | 1937.52 | 1936.406 | 2.249 | 1,663 |
| D5028 | 1838.64 | 1938.64 | 1938.449 | 2.602 | 1,654 |
| D5029 | 1838.64 | 1938.64 | 1941.432 | 2.564 | 1,650 |
| G999 | 1995.22 | 1895.22 | 1896.436 | 1.349 | 8,237 |
| G1247 | 1998.69 | 1898.69 | 1899.083 | 2.006 | 5,297 |

Every fitted case refutes the recorded value by more than both one year and four doubled errors and supports the proposal within three. B5480b records no position solution and D5158 lacks archive coordinates. Both retain blank fits and remain no-answers. I6 gives seven double successes from nine, with B5853b and G1247 promoted under the stated rule. The alternative starts in the summaries retain the refutations. D5028 differs by 2.69 years between starts. Resetting seed 20261228 per plate and alternating permuted rows gives 14/14 supporting halves and 13/14 refuting halves. B5853b gives 4.246 and 2.558 doubled errors. The factor of two is calibrated on six development plates and has no guaranteed Gaussian coverage.

For I7 I intersected the 160 scheduled IDs with the solved attempts and recovered the exact 61 controls. Seventeen have different recorded and corrected year fields. `hdap.star_rule_recorded` correctly uses `recorded_year`. **61/61** primary summaries are within three doubled errors, none refuted. This clears the 95 percent primary threshold on the recorded summaries. The alternative start gives 60/61 within and one false refutation, B4190b, 1921.33 versus 1918.10 with doubled error 0.52. `collect_years.py` starts the controls at the proposed year and 30 years earlier. The comparator and the starting point are distinct. The sealed summary, script and acquisition references permit recomputing these statistics. They cannot authenticate the 61 fitted epochs. `controls_executable_refit=false` is appropriate. The B1532b trial below rules out any stronger interpretation.

## 8. Group O and Gaia photometry

I rebuilt the comma-split prediction from r9476 and the archived observer and emulsion fields. There are 19,591 comparable file rows for 19,579 IDs. The 325 multi-observer headers include 272 truncated and 53 intact. The rule reproduces each tested OBSERVER, FILTER, COLOR, OBJECT and REMARKS value and non-Bruce EMULSION. INSTRUME differs on 237 and all 137 Bruce EMULSION values are fixed to blue sensitive. The 132 wrong filter entries comprise 109 emulsions and 23 observer names. The intended fields are 92 named, 16 explicit no-filter and 24 missing. COLOR preserves 95 nonempty intended entries. Searching the three RG names with normalized spacing recovers 198 of 236 in the archived field, missing 38, or 16.1 percent.

For the 134 arrays, 44 scored main, three Bruce and 87 older including development, I separately projected the stellar magnitudes onto a numerical basis from a singular value decomposition. I scanned 93 wavelengths, 0.340 to 0.800 micrometres in steps of 0.005, with log-wavelength interpolation, clipped scatter, local parabolic refinement, the five band scatters and 40 star resamples per ID, 5,360 in total. The packaged algorithm reproduces the sealed values within its 0.00015 comparison tolerance on both cold runs. My independent implementation agrees to four decimals on all central wavelengths and scatter vectors, and on all ten quantities for 131/134. **Zero band or verdict changes** in the independent computation or comparing v2 and v3.

E5911, E5906 and E180, with 40, 45 and 65 stars, have solver-sensitive bootstrap summaries. Some resamples give essentially zero scatter after clipping and unstable wavelength minima. For example, E5911's stored upper quantile is 0.7439 micrometres and my projection gives 0.6750. A separate scalar least-squares check also encountered empty clipped subsets on the small samples. All three are already no-answers. C1068, 424 selected stars from 5,079, gives the same 0.0171 error and 0.6333 to 0.6944 interval by the scalar and packaged calculations. Keep the three exclusions and avoid claiming solver-independent bootstrap precision.

* Of 47 main reads, 32 qualify, 14 give no answer and C387a is uncertain at 0.566. C2143, E5907 and C380 lack scored arrays because only 18, 24 and 28 stars passed selection.
* F1 is underfilled, nine red answers from 16, seven no-answers, zero V and no withdrawal trigger. F2 gives 3/3 U. F3 gives 2/2 V plus the uncertain case. F4 gives one B answer. F5 gives 17/17 qualifying controls. A108 is 0.5148, displayed correctly as 0.515. Agreement in a broad band need not distinguish competing filter types.
* Among 86 non-development old plates, 81 qualify, 80 are B and five do not answer. G374 is 0.4047, interval 0.4009 to 0.4135, below the frozen 0.408 boundary at its central estimate. The universal blue prediction fails.
* The separate 1963 Bruce comparison gives B9527b 0.636 R, B9528a 0.461 B and B9530a 0.453 B. The exposures overlap and differ in emulsion. These are colour proxies conditional on stars, atmosphere, optics, emulsion and scan response. They cannot uniquely identify glass or calibrate throughput.

The acquisition scripts join Gaia DR3 to `gaiadr3.synthetic_photometry_gspc`, apply proper motions, positional matching, isolation, photometric and brightness selections. The main query requests JKC flags, but the fit uses finite magnitudes and plate cuts. Individual source IDs, per-star flags and raw strips are absent. I cannot independently reselect the stars or infer the original strip count from the retained rows alone.

## 9 to 11. Integrity, receipt validation and fresh-pin trials

An externally pinned replay and a fresh-pin challenge answer different questions. On the original pin any changed payload or manifest fails custody. In the following tests I kept `verify_offline.py` and all verifier code unchanged, altered only disposable inputs and recomputed the test manifest and its external argument. The ADS test keeps the manifest byte-identical by construction. The tests ask whether the verifier can catch an internally contradictory new submission. They say nothing about unauthorized changes to the three supplied trees.

### Validation scope

* I confirmed rejection of trailing text after a closing quote, stray and unclosed quotes, ragged records, duplicate JSON keys, NaN, overflow, unpaired surrogate escapes and decoded long dashes. A valid escaped pair succeeds. The CSV implementation enforces strict quoting and widths. All 27 sealed tables use LF, and `hdap.py:67-145` also accepts bare CR. It would be inaccurate to claim the literal CRLF grammar of [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180#section-2). Specify the LF dialect. [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259#section-6) syntax and the additional finite-binary64, key uniqueness and Unicode rules are distinct.
* The four calendar checks reject compact, week, datetime, impossible, missing and out-of-scope D2456 variants on the scan date. The exceptions belong to the catalogue projections. The malformed `192-06-23` date for D2456 belongs only to r9489. Exact header comparisons cover the eight `HEAD` entries and the four filter tables. Generic equal width and a finite-value test on nonempty cells cannot prove every table's schema, requiredness or numeric range.
* Primary, secondary and Sun/Moon answers match the requested unique keys, epochs and values. The orbit comparison deliberately reuses shared request keys. The reader rejects missing, additional, duplicate, short, too wide, non-object, wrong site, wrong scale, invalid epoch, impossible UTC, nonfinite and malformed header cases. I repeated targeted helper probes separately from the end-to-end trials. `orbit_time.py:134,146` enforces the asteroid number and the syntax of source and EOP tokens. Holding the number fixed while substituting `434 WRONG_NAME {source: JPL#1}` or another well-formed EOP filename returns no error from `bound`. Do not equate this syntax test with authenticated ephemeris metadata. Keep unverified parts explicit.
* I checked the one-to-one page URL list, UTC parsing and stored assessments. `checks.py:275-350,1140-1151` permits assessments by self-declared prefix, a companion substring, or a path plus a `"plate":` token. In a separate helper-only check I retained an assessed Bloom path and supplied a JSON plate record asserting an HDAP correction. The Gate predicate accepted it. The original verified records refer to Heidelberga. Bind the actual short excerpts and source identity, or explicitly require a live content check before clearance.
* `verify_offline.py:119-139` distinguishes normal Win32 stream EOF 38 from other errors. A real named stream on a disposable README, a listed `bogus.pyc` and a tree sized **exactly 40,000,000 bytes** each failed. The new `TEMP_DIRS` cleanup runs in `finally`. I checked the private temp area after drain in every trial, including `comets.json=[]`. No tested failure left a directory. This is measured behavior under the exercised failures. I did not induce operating system or storage faults.
* Diagnostics are usually useful, for example row 2 widths, the D4969 plate and the duplicate Sun request. A11, A12 and A13 instead report the Gate timestamp, 13 pages and 48 assessed, without identifying which fetched-page row and field failed. Malformed JSON variants are grouped under a generic file-level message. Preserve the file and row or offending key as required by item 10.

### Reconstruction of the eight R1 trials

I computed the predecessor test manifests in memory from the read-only v2 bytes. All eight prefixes reproduce. In particular the five-part R1 manifest is `6e87c41032a43aeee1c9c5035e79d7802e312dc136903bc3c2679d94cdcccd29`. The identical changes on the different v3 baseline give `632f786e9a9d643c1328050c5df1a77494a527c82f6ae6bdab93ac47e2d145a8`. Running the predecessor pin against v3 would test only pin mismatch. I used the actual derivative pin for every execution.

| R1 | Trial | v2 prefix | v3 prefix | Exit |
|---|---|---|---|---:|
| R01 | B1120a row short by one field | `9af9ba2b22ad` | `1bd8498dd02c` | 1 |
| R02 | B1120a row with extra field X | `ee7d7dbd2cec` | `60a6a5242470` | 1 |
| R03 | B1120a date 1904-02-31 | `08b380f19f28` | `e742e0853eb3` | 1 |
| R04 | Duplicate comets source key | `9bbe49a5d664` | `ca8f656cab72` | 1 |
| R05 | NaN literal in comets | `ade8252b06f6` | `f9e1dc07e17f` | 1 |
| R06 | Escaped U+2013 in comets | `f6e30d14eea4` | `bb0477ec1bf1` | 1 |
| R07 | Comets root changed to [] | `b5387fb0fc05` | `cb2092ce37f2` | 1 |
| R08 | All five parts together, A01 through A29 | `6e87c41032a4` | `632f786e9a9d` | 1 |

All eight exit 1, each with zero stderr bytes, zero active processes and zero residual temp entries. The combined test fails at input validation. That early rejection cannot establish rejection of all later-stage errors in isolation.

### Isolated tests and controls

The next table lists the 29 isolated edits constituting the five-part case, followed by three grouped retests, three release checks and two narrow probes of the exact R1 UT and assessment conditions. I used row indices starting at zero for JSON arrays. The inverted C1068 interval is one paired inconsistency. The tabulated digest prefixes identify fresh test manifests. **Exit 0 in this table means the altered input passed.**

| ID | Isolated or grouped change | v3 prefix | Exit |
|---|---|---|---:|
| A01 | B1120a date set to -- | `0d40efd0c7cf` | 1 |
| A02 | Comets numeric exponent 1e999 | `2691b792664e` | 1 |
| A03 | Orbit 0, first table line NaN and EXTRA | `cd4408e99eab` | 1 |
| A04 | Orbit 1, impossible asked_utc | `0d9b5d08dbdb` | 1 |
| A05 | Orbit 2, number 720 with WRONG_NAME and fictitious source | `dd093ae0b028` | 1 |
| A06 | Orbit 3, EOP file invalid | `cba55673eebf` | 1 |
| A07 | Orbit 4, extra unbound column | `f17746556e6a` | 1 |
| A08 | Duplicate of first Sun answer appended | `89ea7e84f1e9` | 1 |
| A09 | First repository correction replaced by bare HDAP claim | `e4979b87278e` | 1 |
| A10 | Unassessed pilot/results/random/HDAP entry | `a44f5ef5a4bc` | 1 |
| A11 | First fetched page byte count 1 | `1d4370279685` | 1 |
| A12 | First page digest all zeros | `7f54323641d5` | 1 |
| A13 | First page impossible UTC | `6cc5835bcb22` | 1 |
| A14 | First search time yesterday | `5705f47ae25d` | 1 |
| A15 | G1446 second score 0 | `97fe4922d6ad` | 1 |
| A16 | G1446 best scrambled score 0 | `655c506d40e8` | 1 |
| A17 | G1446 corrected count 0 | `56e1aeeba347` | 1 |
| A18 | G1446 corrected names empty | `13d2c06b1792` | 1 |
| A19 | G1447 corrected count 3 | `2d2e2d04c4b4` | 1 |
| A20 | G1447 names FALSE | `92e362cd26b3` | 1 |
| A21 | G1447 fit stars 2 | `5a23fde5afb2` | 1 |
| A22 | D4969 nights 1 | `f09b0dfce3f0` | 1 |
| A23 | D4969 best scrambled score 9999 | `a26c81cbb768` | 1 |
| A24 | B1532b stars 0 | `e4e49ae87af1` | 1 |
| A25 | B1532b fitted year 1906.49 | `106867869154` | **0** |
| A26 | B1532b scatter -9 | `7d6bddc5b7b1` | 1 |
| A27 | C1068 scatter_U 1e999 | `00a8737d5eeb` | 1 |
| A28 | C1068 quantiles 0.7900 and 0.3400 | `1687abf06d22` | 1 |
| A29 | C1068 strip count 1, retained count 424 | `cb65126c36aa` | 1 |
| cancel | G1446 and G1447 together, A15 to A21 | `4d31985e3b80` | 1 |
| d4969 | D4969 together, A22 and A23 | `da40e1347de7` | 1 |
| b1532 | B1532b together, A24 to A26 | `af0495b7073d` | 1 |
| pyc | Listed bogus.pyc | `954625ef826c` | 1 |
| size | Total size 40,000,000 bytes | `7451704d457b` | 1 |
| ads | Named README stream r2 | `a53b6b4470f1` | 1 |
| scope_ut | B1120a minute 72 in extended UT | `57cf04b7018d` | **0** |
| scope_gate | Same assessed path, changed claim | `210cf0f90465` | **0** |

All eight original trials, 28/29 isolated edits, all three grouped retests and all three release checks failed cleanly. The single isolated acceptance and the two further narrow acceptances each returned 0 and 98/98. Across these 45 runs I measured 42 exits of 1, three exits of 0, zero stderr bytes, zero active processes on receipt and zero remaining entries under the individual temp roots.

**A25.** In `data/image_test/years.csv:11` the only data change is B1532b `year_found` from 1907.27 to 1906.49. The second start remains 1907.27, the doubled error 3.32, star count 3,124 and scatter 0.7. The test pin is `1068678691548ae4f907ef07fe9ff575697722b915cd647b61594ef9d24649cb`. Both values support the recorded year by the I7 rule. This feasible change to an unauthenticated summary provides no evidence that the deposited fit is itself wrong. R1 items 7 and 11 allow this evidence to remain summary-only. They do not support `RED_TEAM_AUDIT.md:31` claiming every single component was fixed. Retain the summary qualification, explicitly remove individual control values from the verified claims and narrow the red-team assertion, or supply an independent extract that binds the values.

**UT.** In `data/scan_headers.csv:2` I changed only B1120a `ut` from `26:32:25` to `26:72:25`. The original extended hour is legitimate. Minute 72 is invalid. All 100,476 original UT, start and end tokens across the 613 scan-header rows and both catalogue projections pass a component check permitting historical signs and two-digit hours, with minute and second magnitudes below 60. The pin is `57cf04b7018d634bc8fe0838c7be4f04036042497cd323b1f744f04f5792ccba`. `unreal_scoped` validates `date_obs` alone on that table. Add a table-aware UT parser that preserves the actual signed historical encodings and extended hours.

**Gate.** In `receipts/gate.json:152` I preserved the original WFPDB follow-up path, line 117 and all identities. I replaced only the excerpt after that prefix with the R1 test text `HDAP lsw.plates misdated archive plates reported here`. The pin is `210cf0f904656ab9b5dfb691cacab7ab8c0baeb63464ed4e6b4eaea79ea25ace`. The same text without the prefix fails in A09. A path is insufficient to identify an assessed statement. This experiment uses synthetic text solely on the disposable copy and implies no such published claim.

## Scale v1.0 and release decision

**A . E2 . [INFRA]** is my independent grade for the bounded result. Even if the historical account of how a clerk or importer made each error changed, the reproducible map of metadata conflicts, useful repair candidates and measured retrieval differences would remain. Archive calibration is the single appropriate domain.

Class A is warranted by the reusable catalogue, the explicit competing epochs, the multi-instrument checks and the 38 additional red candidates in a defined selection. My comparison points are the controlled measurement in scale example #545 and the recovery catalogue in #1452. The case for S is the propagation of timing errors into a shared interface. The work has yet to demonstrate how many accepted associations, predictions or independent reference-sample memberships change. In scale anchor #1450 the Stripe 82 analysis connected a coordinate fault in 161,268 of 226,195 tracklets to 55 of 56 links in the extended study. That downstream measurement is the important difference. I apply the lower-class tie rule. The archive ceiling is S . E3 . [INFRA].

E2 applies to the internally reproduced aggregate evidence, including the failures, alternative selectors, comparable nulls, empirical controls and bounded scan tests. It does not extend to an inferred exact date for every plate, every causal explanation, or independently validated stellar control fits. A second analysis of the same packaged evidence, earlier discovery of a different subset and publication of v11 do not establish external validation of the v3 claim. I find no basis for E3. The known failures limit the scope without eliminating the underlying catalogue result.

Independent jacket or logbook times favoring the recorded dates in a prespecified run, or matched blind recoveries no better than the archive, would weaken the timing inference. Original filter records contradicting the predicted shifts or bare controls consistently returning red would challenge O. A measured change in accepted and false associations under one frozen downstream protocol could support reconsidering impact. These are scientific falsifiers and future opportunities. No new sky observations are required to resolve the present decision.

### Finite work remaining before promotion

1. Preserve every failed screen, resolve G1276's two evidence layers, and compute final confidence, likely-only, ObsCore and prior-work fields from the explicitly named populations. Keep the 579 flags separate from novelty.
2. Compute the MPC line multiplicities, D3075 maximum and blind timing medians from the exact populations printed beside them. Retain all failures and fix the PR event and source locator.
3. Enforce the scoped UT and receipt requirements, make the two accepted content probes diagnostic, and state exactly which stellar and upstream counts remain summary-only. Report the bad row or key on rejection.
4. Regenerate the documents and outputs together in a successor outside these seals. Recheck the affected IDs and counts, the R1 witnesses, the two bounded content probes and both drained cold jobs under new external pins. Do not edit the existing seals.

I found no basis to discard the catalogue. The current seal is reproducible with material errors in what it reports. The independent P2 release condition is unmet. No certification, publication, submission or push was performed.

VERDICT: ASTRA_NEEDS_FIX
