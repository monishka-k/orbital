# Day 03 — Geodetic Coordinates, Ground Track, Catalogue & `orbital_engine` Package

- **Date:** 2026-12-26
- **Phase:** Phase 2 → Phase 3 (coordinate conversion, ground track, catalogue & modular package refactor)

## What I Did Today
- Created [locate_iss.py](../scripts/locate_iss.py) using `sgp4` and `astropy` (`units`, `Time`, `TEME`, `ITRS`, `CartesianRepresentation`):
  - Downloads the latest ISS (`CATNR=25544`) TLE from CelesTrak's GP API and propagates the current UTC time with `Satrec.twoline2rv` and `satellite.sgp4(obstime.jd1, obstime.jd2)`.
  - Wraps the SGP4 `(x, y, z)` vector as a `TEME` coordinate, transforms it to Earth-fixed `ITRS` at the same `obstime`, and extracts geodetic latitude, longitude, and altitude via `itrs.earth_location.geodetic`.
  - Prints a formatted summary including East/West direction.
- Verified [locate_iss.py](../scripts/locate_iss.py) on live data:
  - **Calculation time (UTC):** `2026-12-25 18:31:58.186846+00:00` (`2026-12-26 00:01:58+05:30` local)
  - **Latitude:** `22.23748°` | **Longitude:** `78.33520°` (`78.335° East`)
  - **Altitude:** `420.675 km`
- Created [ground_track.py](../scripts/ground_track.py) using `sgp4`, `astropy`, `csv`, `pathlib`, and `matplotlib`:
  - Samples the ISS position over **3 hours** at **5-minute intervals** (`Step 00` through `Step 36`, 37 points total).
  - Writes `timestamp_utc`, `latitude`, and `longitude` to `output/iss_ground_track.csv`.
  - Plots the ground track on a `-180°..180°` × `-90°..90°` grid with green Start / red End markers and saves `output/iss_ground_track.png` (`150 dpi`).
  - Splits plotted segments whenever `abs(longitudes[i] - longitudes[i - 1]) > 180` to prevent wrap-around lines across the antimeridian.
- Verified [ground_track.py](../scripts/ground_track.py) end-to-end (with `MPLBACKEND=Agg` in a scratch directory to keep the repo clean; also run locally producing `output/iss_ground_track.csv` and `output/iss_ground_track.png`):
  - **Start (UTC):** `2026-12-25 18:32:12.981961+00:00` (`Step 00: Lat 22.949°, Lon 78.968°`)
  - **End:** `Step 36: Lat 6.008°, Lon 18.506°`
  - **Observed latitude range:** `-51.779°` to `51.738°` (crossing the ±180° boundary twice: Steps 04→05 and 24→25).
  - **Generated outputs:** `iss_ground_track.csv` (`2,697` bytes in scratch test; `2,691` bytes in local run) and `iss_ground_track.png` (`96,171` bytes in scratch test; `97,573` bytes in local run).
- Created [catalogue.py](../scripts/catalogue.py) to scale from a single satellite to CelesTrak's full `GROUP=STATIONS&FORMAT=TLE` feed:
  - Parses 3-line TLE records (checking `"1 "` / `"2 "` prefixes) and extracts catalogue ID (`line1[2:7]`), eccentricity, and mean motion.
  - Computes orbital period (`1440 / mean_motion`) and estimates semi-major axis and approximate altitude using Kepler's third law (`MU = 398600.4418 km³/s²`, `EARTH_RADIUS = 6378.137 km`).
  - Classifies orbit regime (`HEO candidate`, `LEO`, `MEO`, `GEO region`, or `High orbit`).
  - Propagates each satellite to current UTC via `sgp4`, converts `TEME → ITRS → geodetic` via `astropy`, and writes `output/satellite_catalogue.csv` with `csv.DictWriter`.
- Reviewed the generated `satellite_catalogue.csv` (`1,509` bytes, saved `2026-12-26 16:10+05:30`):
  - **11 satellites processed**, all classified as `LEO`: `ISS (ZARYA)` (`25544`), `POISK` (`36086`), `CSS (TIANHE)` (`48274`), `ISS (NAUKA)` (`49044`), `CSS (WENTIAN)` (`53239`), `CSS (MENGTIAN)` (`54216`), `SZ-21 MODULE` (`66515`), `DUPLEX` (`66906`), `KNACKSAT-2` (`67683`), `PROGRESS-MS 34` (`68837`), and `TIANZHOU-10` (`69049`).
  - Lowest altitude in the snapshot: `SZ-21 MODULE` at `214.83 km` (`88.98 min` period).
- Refactored the core TLE and propagation workflow into a reusable Python package, `orbital_engine/`, runnable via `python -m orbital_engine`:
  - [models.py](../orbital_engine/models.py) — `SatelliteRecord` and `SatellitePosition` dataclasses.
  - [tle.py](../orbital_engine/tle.py) — `fetch_satellite_group(group="STATIONS")` and `parse_tle_data(data)` (cleanly stepping `range(0, len(lines) - 2, 3)`).
  - [propagation.py](../orbital_engine/propagation.py) — `calculate_position(record)` performing `sgp4` → `TEME` → `ITRS` → geodetic conversion and orbital period calculation, raising `ValueError(SGP4_ERRORS[error])` on failure.
  - [__init__.py](../orbital_engine/__init__.py) — exports the public package API.
  - [__main__.py](../orbital_engine/__main__.py) — CLI entry point that fetches `"STATIONS"`, handles per-satellite `ValueError` exceptions, and prints positions.
- Ran `python -m orbital_engine` inside `orbital/`: module imported and printed the banner cleanly, then hit `urllib.error.URLError: <urlopen error timed out>` after 20 seconds connecting to CelesTrak inside `fetch_satellite_group("STATIONS")`.
- Hardened `parse_tle_data()` in [tle.py](../orbital_engine/tle.py):
  - Raises `ValueError("Incomplete TLE record")` when `len(lines) % 3 != 0`.
  - Raises `ValueError("Invalid TLE record")` when line 1/2 prefixes aren't `"1 "` / `"2 "` (instead of silently skipping).
  - Raises `ValueError("TLE lines are incomplete")` when either TLE line is shorter than 69 characters.
  - Converts `catalogue_id` to `int` (`int(line1[2:7].strip())`).
- Added the first automated `pytest` suite under `tests/`:
  - [test_models.py](../tests/test_models.py) — tests `SatelliteRecord` and `SatellitePosition` creation, value bounds, and parametrized latitude cases (`-90`, `-45`, `0`, `45`, `90`).
  - [test_tle.py](../tests/test_tle.py) — tests valid TLE parsing (`ISS (ZARYA)`, `25544`), return type (`list`), and rejection of invalid TLE lines (`pytest.raises(ValueError)`).
- Added [catalogue.py](../orbital_engine/catalogue.py) (`SatelliteCatalogue`) and exported it from [__init__.py](../orbital_engine/__init__.py):
  - Indexes records by `catalogue_id` and raises `ValueError` on duplicate IDs.
  - Provides `all()` (returns a copy via `list(...)`), `find_by_catalogue_id(catalogue_id)` (lookup via `int(...)`, returns `None` if missing), and case-insensitive `search_by_name(query)` using `.strip().casefold()`.
- Added [test_catalogue.py](../tests/test_catalogue.py) with 6 `pytest` unit tests using a `sample_satellites` fixture covering `all()`, ID lookup, missing ID (`None`), name search, case-insensitive matching, and duplicate ID rejection.
- Tried a quick scratch runner (`tests/try_catalogue.py`, later removed), which caught calling `parse_tle_data()` on the list already returned by `fetch_satellite_group("STATIONS")` (`AttributeError: 'list' object has no attribute 'splitlines'`) — and confirmed CelesTrak was reachable again.
- Ran `pytest -v` inside `orbital/`: **16 passed in 1.13s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- `astropy` handles the heavy frame conversion from SGP4's inertial `TEME` output to rotating Earth-fixed `ITRS` and geodetic `(lat, lon, alt)` coordinates directly via `teme.transform_to(ITRS(obstime=obstime)).earth_location.geodetic`.
- Using `astropy.time.Time(now)` provides split Julian date parts (`obstime.jd1`, `obstime.jd2`) directly for `satellite.sgp4(...)`.
- Over 3 hours (~2 ISS orbits), the simulated ground track stays bounded near ±51.6°–51.8° latitude, matching the ISS orbital inclination, while shifting westward each orbit as Earth rotates underneath.
- Splitting line segments when longitude jumps by more than `180°` prevents ugly horizontal wrap-around lines across `[-180, 180]` plots.
- Kepler's third law (`a = (MU / n²)^(1/3)` with `n` in rad/s) gives a fast approximate orbit altitude straight from mean motion to classify orbit regimes.
- Docked station modules share virtually identical orbital elements and propagated coordinates in the `STATIONS` feed (e.g., `ISS (ZARYA)`, `POISK`, `ISS (NAUKA)`, and `PROGRESS-MS 34` all near `-3.118°, -4.075°, ~413.52 km`; `CSS (TIANHE)`, `CSS (WENTIAN)`, `CSS (MENGTIAN)`, and `TIANZHOU-10` all near `33.48°, 26.67°–26.68°, ~389.8 km`).
- Separating data models (`dataclass`), fetching/parsing, propagation, and CLI entry point (`__main__.py`) into a Python package makes the code much easier to test and reuse across future scripts or an API layer.
- Network calls to CelesTrak can time out even when URLs are valid, underscoring the need for local caching and sample TLE fixtures.
- Fail-fast validation in `parse_tle_data()` (line count `% 3`, `"1 "`/`"2 "` prefixes, minimum 69-char length) makes bad input surface loudly via `ValueError` and is easy to verify offline with `pytest`.
- Dictionary indexing (`_by_id`) in `SatelliteCatalogue` gives fast `O(1)` lookup by catalogue ID and prevents silent overwrites on duplicate IDs; `.casefold()` handles case-insensitive name search cleanly.
- Remember that `fetch_satellite_group()` already parses raw TLE text via `parse_tle_data()` and returns `list[SatelliteRecord]` — don't pass its return value back into `parse_tle_data()`.

## Decisions Made
- Use `astropy` for `TEME → ITRS → geodetic` coordinate conversions rather than writing custom Earth-rotation/ellipsoid math from scratch.
- Export simulated ground-track points and the multi-satellite catalogue to CSV so outputs can be inspected or reused by future tools.
- Keep `ground_track.py` on a simple rectangular Matplotlib grid first before adding map coastlines or interactive web views.
- Test multi-satellite parsing and classification on CelesTrak's compact `STATIONS` group before querying larger catalogues.
- Introduce the `orbital_engine` package with dataclasses and a `python -m orbital_engine` entry point as the foundation for future scripts/backend code.
- Raise `ValueError` on malformed/incomplete TLEs in `parse_tle_data()` and store parsed `catalogue_id` as an `int`.
- Add offline `pytest` unit tests covering models, TLE parsing, and `SatelliteCatalogue` before expanding propagation tests.

## Blockers / Open Questions
- No dependency file yet (`requirements.txt` or `pyproject.toml`) to record `sgp4`, `astropy`, and `matplotlib`.
- `output/` is not listed in `.gitignore`, and because scripts use a relative `Path("output")`, running them from the outer workspace folder (`C:\Users\HP\orbital`) writes outputs outside the Git repo (`C:\Users\HP\orbital\output\`).
- All **five** standalone scripts and `orbital_engine/tle.py` still hit CelesTrak directly with no local caching, retry logic, or saved sample fixtures (`python -m orbital_engine` timed out after 20s during verification; `locate_iss.py` also omits the `len(lines) < 3` check).
- In `SatelliteCatalogue.__init__`, `self._satellites = satellites` stores a direct reference to the input list (using `list(satellites)` would protect against external mutation).
- Type annotation mismatch: `catalogue_id` is now converted to `int` in [tle.py](../orbital_engine/tle.py) and tested as `int` in `tests/`, while [models.py](../orbital_engine/models.py) still annotates `catalogue_id: str` on both dataclasses.
- `test_valid_latitudes` in [test_models.py](../tests/test_models.py) currently asserts on parametrized literals directly rather than exercising a model validator or propagation output.
- No tests yet for incomplete TLE line count (`len(lines) % 3 != 0`), short lines (`< 69` chars), or `calculate_position()` propagation.
- `calculate_position(record)` in [propagation.py](../orbital_engine/propagation.py) reads `datetime.now(timezone.utc)` internally rather than accepting an optional `obstime` argument, which limits reuse for time-series ground tracks and deterministic unit tests.
- The standalone scripts in `scripts/` have not yet been migrated to import from `orbital_engine`.
- Orbit classification order bug in [catalogue.py](../scripts/catalogue.py): `elif approximate_altitude < 35786:` runs before `elif abs(approximate_altitude - 35786) < 500:`, so satellites between `35,286 km` and `35,786 km` would be labelled `MEO` instead of `GEO region` (doesn't affect `STATIONS`, which are all LEO, but will matter for larger catalogues).
- Minor plot quirk in [ground_track.py](../scripts/ground_track.py): each antimeridian segment call to `plt.plot(...)` cycles Matplotlib to a different default color (can be fixed by passing an explicit `color=...`).
- No world coastline/basemap overlay yet on the ground-track plot.
- Root [README.md](../README.md) status and directory tree still do not list `scripts/` or `orbital_engine/`.

## Next Steps
- Add `SatelliteCatalogue` tests for empty/whitespace search queries and string ID lookup (e.g., `"25544"`), and copy `list(satellites)` inside `__init__`.
- Update `catalogue_id: int` type annotations in [models.py](../orbital_engine/models.py) to match [tle.py](../orbital_engine/tle.py) and the test suite (and add `pytest` coverage for incomplete/short TLE lines and `calculate_position`).
- Add a `requirements.txt` listing `sgp4`, `astropy`, `matplotlib`, and `pytest`, and decide whether to add `output/` to `.gitignore` (and anchor output paths relative to the repo/script root).
- Add local TLE caching, timeout/error handling, and a saved offline sample fixture to `orbital_engine/tle.py`.
- Accept an optional `obstime` parameter in `calculate_position(record, obstime=None)` so `orbital_engine` can power ground tracks and repeatable unit tests.
- Re-run `python -m orbital_engine` once CelesTrak responds and migrate `scripts/` to import from `orbital_engine`.
- Fix the `GEO region` condition order in [catalogue.py](../scripts/catalogue.py) before testing non-LEO groups (e.g., `GPS-OPS`, `GEO`, or `ACTIVE`).
- Give all ground-track segments a consistent color and add a world coastline/map overlay (e.g., `cartopy`, GeoJSON coastlines, or a web map).
- Add automated unit checks for `parse_tle_data`, orbit classification, antimeridian splitting, and coordinate outputs.
- Update root [README.md](../README.md) to reflect `scripts/`, `orbital_engine/`, and `tests/`.
