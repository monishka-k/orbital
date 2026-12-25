# Day 03 — Geodetic Coordinates & ISS Ground Track Visualisation

- **Date:** 2026-12-26
- **Phase:** Phase 2 → Phase 3 kickoff (coordinate conversion & minimal ground-track plot)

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
- Verified [ground_track.py](../scripts/ground_track.py) end-to-end (with `MPLBACKEND=Agg` in a scratch directory to keep the repo clean):
  - **Start (UTC):** `2026-12-25 18:32:12.981961+00:00` (`Step 00: Lat 22.949°, Lon 78.968°`)
  - **End:** `Step 36: Lat 6.008°, Lon 18.506°`
  - **Observed latitude range:** `-51.779°` to `51.738°` (crossing the ±180° boundary twice: Steps 04→05 and 24→25).
  - **Generated outputs:** `iss_ground_track.csv` (`2,697` bytes) and `iss_ground_track.png` (`96,171` bytes).

## What I Learned
- `astropy` handles the heavy frame conversion from SGP4's inertial `TEME` output to rotating Earth-fixed `ITRS` and geodetic `(lat, lon, alt)` coordinates directly via `teme.transform_to(ITRS(obstime=obstime)).earth_location.geodetic`.
- Using `astropy.time.Time(now)` provides split Julian date parts (`obstime.jd1`, `obstime.jd2`) directly for `satellite.sgp4(...)`.
- Over 3 hours (~2 ISS orbits), the simulated ground track stays bounded near ±51.6°–51.8° latitude, matching the ISS orbital inclination, while shifting westward each orbit as Earth rotates underneath.
- Splitting line segments when longitude jumps by more than `180°` prevents ugly horizontal wrap-around lines across `[-180, 180]` plots.

## Decisions Made
- Use `astropy` for `TEME → ITRS → geodetic` coordinate conversions rather than writing custom Earth-rotation/ellipsoid math from scratch.
- Export simulated ground-track points to CSV alongside the PNG plot so the data can be reused or inspected separately.
- Keep `ground_track.py` on a simple rectangular Matplotlib grid first before adding map coastlines or interactive web views.

## Blockers / Open Questions
- No dependency file yet (`requirements.txt` or `pyproject.toml`) to record `sgp4`, `astropy`, and `matplotlib`.
- `output/` is not listed in `.gitignore`, so running `ground_track.py` inside the repo creates untracked CSV/PNG files.
- All four scripts now duplicate the CelesTrak TLE download logic with no local caching or saved sample fixtures (`locate_iss.py` also omits the `len(lines) < 3` check).
- Minor plot quirk: each antimeridian segment call to `plt.plot(...)` cycles Matplotlib to a different default color (can be fixed by passing an explicit `color=...`).
- No world coastline/basemap overlay yet on the ground-track plot.
- Root [README.md](../README.md) status and directory tree still do not list the `scripts/` folder.

## Next Steps
- Add a `requirements.txt` listing `sgp4`, `astropy`, and `matplotlib`, and decide whether to add `output/` to `.gitignore`.
- Extract a shared TLE fetch/cache/validation helper module used by all scripts.
- Give all ground-track segments a consistent color and add a world coastline/map overlay (e.g., `cartopy`, GeoJSON coastlines, or a web map).
- Add automated unit checks for TLE parsing, antimeridian splitting, and coordinate outputs.
- Update root [README.md](../README.md) to reflect the current Phase 2–3 prototype scripts.
