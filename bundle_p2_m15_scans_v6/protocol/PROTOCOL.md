# Protocol: Heidelberg Digitized Astronomical Plates (HDAP), wrong mid-exposure dates

Written 28 December 2026, 00:40 UTC. Data: table `lsw.plates` of the GAVO Data Center (19,603 rows), read on 28 December 2026, 00:24 UTC.

## What was seen before this was written
- The whole table: start, end, exposure, `dateObs`, positions.
- Published positions of station 024 in the first part of the numbered asteroid file of the Minor Planet Center (file position up to about 10 per cent, saved as `num_seen.txt`). These count as **development data**.

## Rules, frozen
- **Group E (end date).** A plate belongs to it if `endTime` is before `startTime`. Correction: `endTime` plus one day, middle = start + (corrected end - start)/2, if the corrected span agrees with the logged exposure within 30 min. The others are listed as not solved.
- **Group N (hours from noon).** Wolf's double astrograph, plates G498 to G746 (27 June 1892 to 10 October 1893), if at the recorded middle the Sun is higher than -6 degrees or the target lower than 5 degrees, and neither holds 12 hours later. Correction: start, end and middle plus 12 hours.

## Test with data not yet seen
The rest of the numbered file, the file of unnumbered asteroids and the comet file. A published position of station 024 counts for a plate if it lies within 4 degrees of the plate centre in both directions and within 5 min of the middle.
- **P1.** Group E: at least 60 per cent of the published times within 6 hours of the corrected middle lie within 5 min of it, and none lies within 5 min of the recorded middle.
- **P2.** Group N: the same.
- **P3, control.** Plates of the same telescopes and years with a consistent end time: published times gather at the recorded middle in the same way.
- **P4, control for chance.** Shifted by 3, 5, 7, 17, 19 and 21 hours, at most 2 per cent as many times fit.
Results are counted whatever they are.
