# Protocol of the image test: asteroids on the scans as a clock

Written on 28 December 2026 before any of the drawn scans was opened. Seven other scans were used to build the programs (G1155, D4882, B8904b, D4057, G724, D4794, B7359a). They are not part of the test.

## Plates
Drawn with `sample.py` by the SHA-256 of a fixed word and the plate name (`sample.json`): 8 plates of group N, 8 of group E on the Walz reflector, 8 of group M (Walz, minus start time in the header), 4 of group E on the Bruce telescope, 8 single slips of 1 to 400 days shown by other evidence, and 11 control plates without a known fault (4 Wolf, 4 Walz, 3 Bruce). Only plates exposed for at least 20 minutes. A plate is replaced by the next of its group only if its scan cannot be read or if the stars give no position solution (fewer than 300 stars or a scatter above 1.6 pixels). No plate is dropped for its result.

## Search
`imgclock.py`, as hashed. Input: the sources on the scan without a star of Gaia, the place of the field, the length of the exposure. The window is 2.6 years long. Its middle lies up to 100 days from the recorded date, by a random number made from the plate name. Every 10 minutes of the window are tried, by day and by night. The search is not told the recorded or the corrected date.

A time is **reported** if at least one asteroid matches, if it beats every other moment more than 6 hours away by at least 4 in log likelihood, and if it scores at least as high as the best of 15 scrambled source lists.

## Predictions
- **I1.** Every reported time of the groups N, E, M and S lies within 30 minutes of the corrected middle, none within 30 minutes of the recorded middle.
- **I2.** Every reported time of the control plates lies within 30 minutes of the recorded middle.
- **I3.** Direct comparison, all plates of the groups N, E, M and S: best score within 15 minutes of the corrected middle against best score within 15 minutes of the recorded middle. The corrected middle wins on every plate where one of the two scores is above 6.

A reported time elsewhere counts against the correction (I1) or against the method (I2). Plates without a reported time count as no answer. Results are given for all plates whatever they are.
