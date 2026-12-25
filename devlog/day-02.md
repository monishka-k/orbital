# Day 02 — First SGP4 Orbit Propagation Script

- **Date:** 2026-12-25
- **Phase:** Phase 2 — Basic Orbital Calculations (initial prototype)

## What I Did Today
- Created [propagate_iss.py](../scripts/propagate_iss.py) using Python's standard library (`urllib.request`, `datetime`, `math`) and the `sgp4` package (`Satrec`, `jday`, `SGP4_ERRORS`):
  - Downloads the latest ISS (`CATNR=25544`) TLE from CelesTrak's GP API (`FORMAT=TLE`) with a 15-second timeout.
  - Builds an SGP4 satellite record with `Satrec.twoline2rv(line1, line2)`.
  - Reads the current UTC timestamp via `datetime.now(timezone.utc)` and converts it to a split Julian date (`jd, fr`) using `jday(...)` (preserving fractional seconds with microseconds).
  - Propagates position and velocity with `satellite.sgp4(jd, fr)` and checks the returned error code against `SGP4_ERRORS`.
  - Computes total distance from Earth's centre (`sqrt(x² + y² + z²)`) and orbital speed (`sqrt(vx² + vy² + vz²)`).
- Ran and verified the script on live data:
  - **Satellite:** `ISS (ZARYA)` (`25544`)
  - **Calculation time (UTC):** `2026-12-25 17:34:00.711506+00:00`
  - **Position (km):** `X = -3107.690`, `Y = -5859.550`, `Z = 1450.044`
  - **Velocity (km/s):** `VX = 3.70672`, `VY = -3.40594`, `VZ = -5.78502`
  - **Distance from Earth's centre:** `6789.307 km`
  - **Orbital speed:** `7.66855 km/s`

## What I Learned
- `Satrec.twoline2rv` + `satellite.sgp4(jd, fr)` turns static TLE orbital elements into time-varying 3D position (`km`) and velocity (`km/s`) vectors using UTC converted to a two-part Julian date (`jd, fr`) for numerical precision.
- SGP4 always returns an explicit status code (`error == 0` means success); checking `SGP4_ERRORS[error]` handles propagation failures cleanly.
- The resulting ISS distance (`6789.307 km` from Earth's centre) and speed (`7.66855 km/s`) match typical Low Earth Orbit values (~411–418 km above Earth's surface using a simple spherical approximation; exact altitude requires accounting for Earth's oblateness).
- Raw `sgp4` vectors are in an Earth-centred inertial frame rather than latitude/longitude/altitude — converting to a rotating Earth-fixed frame (ECEF) and geodetic coordinates is needed for ground tracks and map plotting.

## Decisions Made
- Use the `sgp4` Python library as the first propagation prototype rather than implementing perturbation math from scratch.
- Keep `propagate_iss.py` focused as a standalone script for learning before factoring out shared TLE fetching/parsing helpers.

## Blockers / Open Questions
- No dependency file yet (`requirements.txt` or `pyproject.toml`) to record `sgp4`.
- Still no local caching or saved sample fixtures — both scripts hit the live CelesTrak endpoint on every run.
- `propagate_iss.py` duplicates the TLE fetch logic from [inspect_tle.py](../scripts/inspect_tle.py) without the line-count/prefix validation or `try/except` handling (and does not `.strip()` the satellite name).
- Next calculation step still open: convert inertial `(x, y, z)` vectors to geodetic latitude, longitude, and altitude (e.g., via `skyfield` or manual frame transforms).
- Root [README.md](../README.md) status and directory tree still reflect docs-only + `devlog/` (not `scripts/`).

## Next Steps
- Convert propagated ISS positions into latitude, longitude, and altitude to begin plotting a ground track.
- Record the `sgp4` dependency in a `requirements.txt` (or `pyproject.toml`).
- Add local caching / sample TLE fixture and extract shared TLE fetch + validation helper used by both scripts.
- Propagate across a range of timestamps (e.g., one full ~93-minute orbit) to generate a trajectory series.
- Update root [README.md](../README.md) to reflect `scripts/inspect_tle.py` and `scripts/propagate_iss.py`.
