# Protocol of the filter test (fifth part of the image test)

Written on 28 December 2026 before any scan of this sample was opened.

**Question.** On 132 plates of the archive the entry `filter` is the emulsion or a person's name. The catalogue of the observatory names a filter for most of them. Which of the two do the stars support?

**Why it can be decided.** An emulsion without a filter and the same emulsion behind a coloured glass record different light. Blue and red stars then change their order of brightness on the plate.

**Measurement** (`bands.py`). One strip of each scan is read: 10 per cent of the rows for the Schmidt telescope, 30 per cent for the other telescopes. The stars come from Gaia DR3, their magnitudes in U, B, V, R and I from the synthetic photometry of the same release (GSPC). For every wavelength from 0.34 to 0.80 micrometre the magnitudes are interpolated, and the brightness on the plate is fitted to them. The wavelength with the smallest scatter is the answer. Its error comes from 40 random redraws of the stars.

**Rules, fixed now.**

* Below 0.408: U. From 0.408 to 0.497: B. From 0.497 to 0.597: V. Above 0.597: red. The limits are the middles between the band centres (0.366, 0.45, 0.545, 0.65).
* 100 stars or more: an answer. 40 to 99 stars: uncertain. Fewer than 40 stars, or an error above 0.04 micrometre: no answer.
* A plate without a scan or without a position solution is replaced by the next one of its group.
* Plates taken through an objective prism are left out (remark in the catalogue).

**What was known before.** Eleven development plates, none of them in the sample: A571 (RG630) 0.694, H64 (RG 630) 0.648, E6877 (RG 610) 0.655, A301 (GG385, IIIaJ) 0.470, A72 (no filter, IIIaJ) 0.453, A651 (UG1) 0.377, A412 (GG475+BG18) 0.526, E6885 (GG 385 on the panchromatic IIIaF) 0.513, A417 and A110 (no filter, IIIaF) 0.537 and 0.540, A50 (prism) no answer. So a red filter and UG1 can be told from the bare emulsion. A yellow filter on a panchromatic emulsion cannot (0.526 against 0.537), and GG385 on a blue emulsion hardly (0.470 against 0.453). Plates of these two kinds can agree with the catalogue but cannot refute the archive.

**Sample** (`sample5.json`). Order inside each group: SHA-256 of "hdap filter test " and the plate name.

**Predictions.**

* F1. Shifted plates with a red filter in the catalogue: at least 9 of 10 answers are red, and none is V, the place of the bare emulsion.
* F2. Shifted plates with UG1 in the catalogue: all answers are U.
* F3. Shifted plates with a yellow filter on a green sensitive emulsion: V.
* F4. Shifted plates with GG385 on a blue emulsion: B.
* F5. Controls, whose entry in the archive agrees with the catalogue: each in the band of its filter. The plates without a filter on a panchromatic emulsion are V, none of them red.

**What would refute the claim.** If three or more plates of the first group come out as V, or if the controls without a filter come out red, the claim that the catalogue is right and the archive wrong is withdrawn.
