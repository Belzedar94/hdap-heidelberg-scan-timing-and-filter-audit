# How the data were fetched

These scripts need the network or files that are not in this folder. `verify_offline.py` does not run them. All requests used a generic client name.

- `import_raw.py`: cuts the tables in `data/` out of the raw files. Run again on the raw files it gives the same bytes. Sources and SHA-256 of the raw files:

| Raw file | Source | SHA-256 |
|---|---|---|
| `plates.csv` | table `lsw.plates` at https://dc.g-vo.org/tap, 28 December 2026, 00:24 UTC | `abf7ccbc9f59a14cfd866977036e46d48302c175457418047d8b40e67d6595c6` |
| `obscore.csv` | table `ivoa.obscore`, collection HDAP, same service, 00:32 UTC | `d8c62e59f8d42419370aca75342c25a0af4faa319f295e5a3b4f78c64d7add87` |
| `plattenkatalog_r9476.csv` | `hdinputs/lswscans/res/plattenkatalog.csv` in https://svn.ari.uni-heidelberg.de/svn/gavo, revision 9476 | `54b1cf45585bfaa65415ce3e64965cbde23bd8aa677cdc6755a9016613969636` |
| `plattenkatalog_r9489.csv` | the same file, revision 9489 | `b8e5af3b7c2dbc475edd6c8781506aadddaba2fb6b59da030dfb5bda2ce95368` |

- `positions_of_station_024.py`: reads NumObs, UnnObs and CmtObs of the Minor Planet Center (https://www.minorplanetcenter.net/iau/ECS/MPCAT-OBS/MPCAT-OBS.html) as a stream and keeps the lines of some stations. `make_position_table.py` keeps station 024 and marks the part.
- `orbits.py`, `sun_check.py`: JPL Horizons, one request at a time. The answers are kept in `receipts/`. `named_objects.py`: places of the objects named on the plates.
- `data/outlines.csv` holds the column `coverage` of `lsw.plates` (`SELECT accref, coverage FROM lsw.plates`, 28 December 2026, 05:18 UTC), rounded to five decimals, for the plates with published positions.
- `gate.py`: the live search for earlier reports.
- `image/`: the test on the scans. `sample.py`, `sample2.py` and `sample4.py` draw the plates, `fetch.py` reads a scan, `gaia.py` the reference stars, `sources.py` finds the sources and fits the position, `imgclock.py` searches the night, `runtest.py` runs all of it, `stars_esa.py` is its star loop with other services, `collect.py` writes the tables. `pmclock.py`, `pmrun.py` and `collect_years.py` do the same for the year from star motions. `stamps.py` cuts out the small pictures.

## filters/

The filter column and the test with star colours, 28 December 2026.

- `shift.py`: joins the archive's columns `object`, `emulsion`, `filter`, `observer` (`lsw.plates`, read at 06:44 UTC) with the catalogue of revision 9476. `heads.py`: reads the headers of all plates with several observers.
- `bands.py`: reads a strip of a scan, asks the Gaia archive of ESA for the stars on it (`gaiadr3.gaia_source` joined with `gaiadr3.synthetic_photometry_gspc`), finds the position of the strip and measures the wavelength.
- `sample5.py` draws the plates, `run5_filters.py` reads them one after the other with a pause of one minute, `run7_filters.py` does the same for three plates of 15 October 1963, `old.py` measures the source lists of the clock test.
- `collect_filters.py`: writes `data/filters/`.

These programs import `fetch.py` and `sources.py` from `image/`.
