# Protocol of the image test, third part: the year from the motion of the stars

Written on 28 December 2026 before any scan of the nine plates below was opened.

## Plates
All plates with a slip of more than four years, shown or likely, that have a scan: B5260b (recorded 1902, corrected 1927), B5480b (1902, 1928), B5853b (1939, 1930, only likely), D4849 (1837, 1937), D5028 (1838, 1938), D5029 (1838, 1938), D5158 (1842, 1942), G999 (1995, 1895), G1247 (1998, 1898, only likely). Slips of one or two years are left out, because the method cannot decide them (see below).

Control: every plate of the first two parts whose scan gave a position solution. Their years are not in doubt.

## Search
`pmclock.py`, as hashed. Input: the sources on the scan and the stars of Gaia DR3. The stars are matched to the sources with the catalogue moved to a start year, and one common time is fitted together with a polynomial of the fourth order and terms for the brightness. The fit is repeated from the year it finds. For each plate it is started twice, at the recorded and at the corrected year.

## Error
On six development scans (D4882, D4057, D4794, G1155, G724, B8904b) the years found differ from the archive's by 0.6, 1.8, 3.3, 2.4, 0.2 and 1.1 formal errors. The formal error is therefore doubled. It is then about 0.7 years for Bruce plates, 1.5 to 2 years for Wolf plates and 2.6 to 5 years for Walz plates.

## Rule and predictions
A recorded year is **refuted** if the year found differs from it by more than 1 year and by more than 4 doubled errors. A corrected year is **supported** if the year found lies within 3 doubled errors of it.
- **I6.** On all nine plates the recorded year is refuted and the corrected year supported.
- **I7.** On at least 95 per cent of the control plates the year found lies within 3 doubled errors of the recorded year, and none is refuted.

A plate without a position solution (fewer than 300 stars or a scatter above 1.6 pixels) counts as no answer. If B5853b or G1247 fulfil the rule, they are moved from likely to shown.
