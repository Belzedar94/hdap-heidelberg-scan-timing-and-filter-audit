# Amendments and results

1. **Time stamp.** The text of the protocol says "Written 28 December 2026, 00:40 UTC". That is a slip. The file was hashed at 00:32:27 UTC (`hashes.txt`), before the files used for the test were read.
2. **What was open when the protocol was hashed.** The numbered file was being read from its start. The first part (`num_seen.txt`, 170 250 lines of 19 stations, letter D in `data/published_positions.txt`) had been looked at. The rest of that file, the unnumbered asteroids and the comets had not.
3. **Order of the test.** The files of the unnumbered asteroids and the comets were tested first, then the rest of the numbered file was added. No rule was changed in between.
4. **Split of group E.** After the test we learned that Donal Hill had reported the fault on the Bruce plates. The results of group E are therefore also given without these plates. This split was not planned.
5. **Plates of the run G498 to G746 that are not in group N.** G585 ends before it starts and stays open. G515 and G637 carry the clock of another plate (group F).
6. **Single plates** (`outputs/single_slips.csv`) are not covered by the protocol. The search for them came later and is exploratory. Its control with moved clocks is in the report.
7. **Groups M, C and F** are not covered by the protocol. An independent reviewer found group M. Groups C and F were found when the archive was compared with the last catalogue of the observatory, after the outside check of the first version had named a copied clock. All of them were looked at with the published positions already read.
8. **Reading error.** The first version read `09 46.9` as 9 hours 46 minutes 9 seconds. The right reading is 46.9 minutes. All counts in this version were made again with the right reading.
9. **Copied clocks without a known right time.** 13 plates were first counted as wrong. The scan of B7274b showed an asteroid close to the place that belongs to the copied clock. The 13 plates were taken out of the count.

## Results of the predictions

See `outputs/numbers.json`, `census_not_seen_before`. P1 holds. P2 holds with very few cases. P3 holds for the Bruce plates and not for the Walz plates, whose fields were often taken several times in one night. P4 holds. The test on the scans has its own protocol in `image_test/`.
