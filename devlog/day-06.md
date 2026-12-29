# Day 06 — Time-Varying OMM Propagation & Ground Track Generator

- **Date:** 2026-12-29
- **Phase:** Phase 2 — Time-series propagation & reusable ground-track API

## What I Did Today
- Added the `GroundTrackPoint` dataclass to [models.py](../orbital_engine/models.py) (`timestamp: str`, `latitude: float`, `longitude: float`, `altitude_km: float`).
- Added `calculate_omm_position_at_time(record, sample_time)` to [omm_propagation.py](../orbital_engine/omm_propagation.py):
  - Rejects naive datetimes (`sample_time.tzinfo is None` → `ValueError`).
  - Converts `sample_time` to UTC via `.astimezone(timezone.utc)` and wraps it in `astropy.time.Time`.
  - Propagates with `satellite.sgp4(float(obstime.jd1), float(obstime.jd2))`, raises `RuntimeError` on non-zero SGP4 errors, converts via `teme_to_geodetic(position, obstime)`, computes `period_minutes = 1440 / record.mean_motion`, and returns a `SatellitePosition`.
- Created [ground_track.py](../orbital_engine/ground_track.py) with `generate_omm_ground_track(record, start_time, duration_hours=3, interval_minutes=5)`:
  - Validates that `start_time` is timezone-aware and that `duration_hours` and `interval_minutes` are positive (`ValueError`).
  - Converts `start_time` to UTC and generates `number_of_steps + 1` points (`duration_hours * 60 // interval_minutes + 1`).
  - Calls `calculate_omm_position_at_time` for each step and returns `list[GroundTrackPoint]` with ISO-8601 UTC timestamps.
- Added [test_ground_track.py](../tests/test_ground_track.py) with 3 `pytest` unit tests reusing `sample_omm_record()` from `tests/test_omm_propagation.py`:
  - Verifies a 1-hour / 5-minute ground track returns `13` points.
  - Verifies every point is a `GroundTrackPoint` with valid latitude (`[-90, 90]`), longitude (`[-180, 180]`), and positive altitude.
  - Verifies ISO-8601 timestamps are strictly ordered.
- Ran `pytest -v` inside `orbital/`: **29 passed in 2.46s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- Enforcing timezone-aware `datetime` inputs (`tzinfo is None`) and normalising to UTC prevents subtle local-time bugs in orbital calculations.
- Reusing `teme_to_geodetic` and `SatellitePosition` makes moving from epoch-only snapshots to arbitrary-time ground tracks clean and concise.
- ISO-8601 UTC timestamps sort lexicographically in chronological order, making ordering checks straightforward.

## Decisions Made
- Model each ground-track sample with a dedicated `GroundTrackPoint` dataclass rather than raw dictionaries or tuples.
- Keep validation explicit and fail fast with `ValueError` for naive timestamps and non-positive durations/intervals.

## Blockers / Open Questions
- `GroundTrackPoint`, `calculate_omm_position_at_time`, and `generate_omm_ground_track` are not yet exported from [__init__.py](../orbital_engine/__init__.py).
- Unused import `datetime` in [ground_track.py](../orbital_engine/ground_track.py).
- `generate_omm_ground_track` calls `calculate_omm_position_at_time` (which recreates the `Satrec` object) on every loop step — easy to optimize later by initializing `Satrec` once per track.
- `duration_hours * 60 // interval_minutes` assumes integer inputs (fractional floats yield a `float` and fail in `range(...)`).
- [test_ground_track.py](../tests/test_ground_track.py) uses `datetime.now(timezone.utc)` with a `2019-12-09` sample epoch; a fixed UTC timestamp near the epoch would make tests deterministic and realistic for SGP4 accuracy.
- Validation paths (naive timestamps, non-positive duration/interval) and `calculate_omm_position_at_time` do not have direct unit tests yet.
- Existing carry-over items remain: unused `Time` import in `coordinates.py`, reusing `teme_to_geodetic` in `propagation.py`, `catalogue_id: int` annotations in `models.py`, unifying `ValueError` vs. `RuntimeError` for SGP4 errors, `requirements.txt`, CelesTrak caching/fixtures, and updating root [README.md](../README.md).

## Next Steps
- Export `GroundTrackPoint`, `calculate_omm_position_at_time`, and `generate_omm_ground_track` from [__init__.py](../orbital_engine/__init__.py) and remove the unused `datetime` import in [ground_track.py](../orbital_engine/ground_track.py).
- Use a fixed epoch-near `start_time` in [test_ground_track.py](../tests/test_ground_track.py) and add negative tests for naive timestamps and non-positive duration/interval.
- Reuse a single `Satrec` inside `generate_omm_ground_track` (and consider `int(...)` or input checks for fractional durations/intervals).
- Update `scripts/ground_track.py` (or a new plotting/export module) to consume `orbital_engine.ground_track`.
- Clean up carry-over items (`models.py` annotations, `coordinates.py` unused import, `propagation.py` reuse, `requirements.txt`, root `README.md`).
