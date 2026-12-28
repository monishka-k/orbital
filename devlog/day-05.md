# Day 05 — Reusable Coordinate Conversion & OMM Geodetic Propagation

- **Date:** 2026-12-28
- **Phase:** Phase 2 — Modular orbital propagation & coordinate transforms

## What I Did Today
- Created [coordinates.py](../orbital_engine/coordinates.py) with reusable `teme_to_geodetic(position, epoch)`:
  - Wraps SGP4's `(x, y, z)` vector as a `TEME` `CartesianRepresentation` in `km`.
  - Transforms `TEME` → Earth-fixed `ITRS` at `obstime=epoch`.
  - Converts via `EarthLocation.from_geocentric(...)` and `.to_geodetic()`, returning `(latitude, longitude, altitude)` in degrees, degrees, and km.
- Added `calculate_omm_geodetic_position(record)` to [omm_propagation.py](../orbital_engine/omm_propagation.py):
  - Initializes a `Satrec` from the `OMMRecord` via `create_satrec_from_omm(record)`.
  - Builds the `astropy.time.Time` epoch using split Julian date `(satellite.jdsatepoch, satellite.jdsatepochF, format="jd", scale="utc")`.
  - Propagates at epoch, converts position via `teme_to_geodetic(position, epoch)`, computes `period_minutes = 1440 / record.mean_motion`, and returns a `SatellitePosition`.
- Exported `teme_to_geodetic` and `calculate_omm_geodetic_position` from [__init__.py](../orbital_engine/__init__.py).
- Removed the temporary root helper script `try_omm_propagation.py`.
- Added 3 new tests in [test_omm_propagation.py](../tests/test_omm_propagation.py) verifying:
  - `calculate_omm_geodetic_position` returns a `SatellitePosition`.
  - Latitude (`[-90, 90]`), longitude (`[-180, 180]`), and altitude (`> 0`) are valid.
  - Output preserves `record.name` and `record.catalogue_id`.
- Ran `pytest -v` inside `orbital/`: **26 passed in 2.05s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- Extracting `TEME → ITRS → geodetic` conversion into a dedicated `coordinates.py` helper lets both TLE and OMM propagation pipelines return the same `SatellitePosition` dataclass.
- Passing `satellite.jdsatepoch` and `satellite.jdsatepochF` directly into `astropy.time.Time(..., format="jd", scale="utc")` keeps epoch precision aligned with SGP4 without re-parsing the ISO epoch string.
- Using `to_value(u.deg)` / `to_value(u.km)` returns plain Python floats directly from Astropy quantities.

## Decisions Made
- Standardise geodetic output around `SatellitePosition` for both TLE and OMM workflows.
- Remove the ad-hoc `try_omm_propagation.py` script in favour of automated `pytest` tests.

## Blockers / Open Questions
- Unused import `from astropy.time import Time` in [coordinates.py](../orbital_engine/coordinates.py).
- [propagation.py](../orbital_engine/propagation.py) (the TLE path) still contains its own inline `TEME → ITRS → geodetic` conversion instead of calling `teme_to_geodetic`.
- `calculate_omm_geodetic_position` only evaluates at epoch (no optional target `obstime` yet), duplicates the `sgp4` call from `calculate_omm_position_at_epoch`, and still raises `RuntimeError` vs. `ValueError` in `propagation.py`.
- `SatelliteRecord` and `SatellitePosition` in [models.py](../orbital_engine/models.py) still annotate `catalogue_id: str` while `OMMRecord` and `calculate_omm_geodetic_position` pass `int`.
- No direct unit tests for `teme_to_geodetic` yet, no local caching/fixtures for CelesTrak, and no `requirements.txt`.

## Next Steps
- Remove the unused `Time` import in [coordinates.py](../orbital_engine/coordinates.py) and reuse `teme_to_geodetic` inside [propagation.py](../orbital_engine/propagation.py).
- Add an optional `obstime` parameter to `calculate_omm_geodetic_position` (and unify `ValueError` vs. `RuntimeError` for SGP4 errors) so OMM records can power live positions and ground tracks.
- Fix `catalogue_id: int` annotations in [models.py](../orbital_engine/models.py).
- Add direct tests for `teme_to_geodetic`, local CelesTrak caching/fixtures, and a `requirements.txt`.
