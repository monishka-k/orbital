# Day 06 — Time-Varying Propagation, Multi-Track Helpers, Dateline Splitting & Web Frontend

- **Date:** 2026-12-29
- **Phase:** Phase 2 → Phase 3 (time-series propagation, reusable track helpers & interactive local web UI)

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
- Added 3 direct tests for `calculate_omm_position_at_time` in [test_omm_propagation.py](../tests/test_omm_propagation.py) (with `get_sample_epoch(record)` helper): calculation at OMM epoch, position changing after `+10 min`, and rejecting naive datetimes (`ValueError`).
- Expanded [ground_track.py](../orbital_engine/ground_track.py) and exported `generate_omm_ground_track`, `generate_multiple_ground_tracks`, and `split_ground_track_at_dateline` from [__init__.py](../orbital_engine/__init__.py):
  - `generate_multiple_ground_tracks(records, start_time, duration_hours=3, interval_minutes=5)` — returns `{catalogue_id: track}` for a collection of satellite records.
  - `split_ground_track_at_dateline(points)` — splits a point list into separate segments whenever `abs(current.longitude - previous.longitude) > 180` (returns `[]` for empty input).
- Added [test_ground_track_segments.py](../tests/test_ground_track_segments.py) (5 tests: empty list, single segment, `+ → -` crossing, `- → +` crossing, and multiple crossings → `4` segments) and [test_multiple_ground_tracks.py](../tests/test_multiple_ground_tracks.py) (4 `monkeypatch` unit tests covering dict return type, keys, per-satellite mapping, and empty input).
- Created a standalone local web frontend under `frontend/` (zero existing files modified):
  - [server.py](../frontend/server.py) — Python stdlib HTTP server importing `orbital_engine` read-only (`/api/health`, `/api/satellites`, `/api/track`), caching, corrected `GEO` regime classification order, and offline fallback to the ISS sample fixture.
  - [index.html](../frontend/index.html), [styles.css](../frontend/styles.css), [world-data.js](../frontend/world-data.js), and [app.js](../frontend/app.js) — dark mission-control UI with offline simplified coastlines, interactive Canvas 2D ground-track map (antimeridian splitting, solar terminator, inclination band, past trail + forecast track, hover tooltips, click-to-scrub, playback), searchable/filterable catalogue sidebar, group switcher, CSV export, and **Orbital Math** drawer.
  - Verified live on `http://127.0.0.1:8000`: static assets HTTP `200`, `/api/satellites?group=STATIONS` returned **17 live satellites** from CelesTrak, and `/api/track` for `ISS (ZARYA)` (`25544`) returned `37` forecast points + `6` trail points.
- Added `SatelliteTrajectory` dataclass to [models.py](../orbital_engine/models.py) (`name`, `catalogue_id: int`, `start_time`, `end_time`, `points: list[GroundTrackPoint]`).
- Added `generate_omm_trajectory(...)` and `generate_multiple_omm_trajectories(...)` to [ground_track.py](../orbital_engine/ground_track.py) and exported them (plus `SatelliteTrajectory`) from [__init__.py](../orbital_engine/__init__.py).
- Added [test_trajectory.py](../tests/test_trajectory.py) with 6 `pytest` unit tests (using `monkeypatch` + `SimpleNamespace`) covering model creation, return type, satellite identity, `start_time`/`end_time` boundaries, multi-satellite dictionary keys/types, and identity preservation.
- Ran `pytest -v` inside `orbital/`: **47 passed in 2.33s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- Enforcing timezone-aware `datetime` inputs (`tzinfo is None`) and normalising to UTC prevents subtle local-time bugs in orbital calculations.
- Reusing `teme_to_geodetic` and `SatellitePosition` makes moving from epoch-only snapshots to arbitrary-time ground tracks clean and concise.
- ISO-8601 UTC timestamps sort lexicographically in chronological order, making ordering checks straightforward.
- Using `monkeypatch` + `SimpleNamespace` lets `test_multiple_ground_tracks.py` test orchestration logic fast and offline without invoking SGP4/Astropy.
- Putting antimeridian segmentation (`split_ground_track_at_dateline`) into `orbital_engine` turns a plotting detail into a clean, reusable, unit-testable function.
- A zero-dependency Python `http.server` bridge + embedded simplified coastlines lets the frontend showcase live `orbital_engine` data and still work cleanly offline.

## Decisions Made
- Model each ground-track sample with a dedicated `GroundTrackPoint` dataclass rather than raw dictionaries or tuples.
- Keep validation explicit and fail fast with `ValueError` for naive timestamps and non-positive durations/intervals.
- Keep the first frontend strictly decoupled inside `frontend/` using read-only imports from `orbital_engine` and zero external CDN dependencies.
- Wrap raw ground-track point lists in `SatelliteTrajectory` so callers get satellite identity and time boundaries together in one structured object.

## Blockers / Open Questions
- `GroundTrackPoint` and `calculate_omm_position_at_time` are not yet exported from [__init__.py](../orbital_engine/__init__.py) (the three ground-track functions now are).
- Unused import `datetime` in [ground_track.py](../orbital_engine/ground_track.py) and unused helper `xyToLonLat` in [app.js](../frontend/app.js).
- `generate_multiple_ground_tracks` and `generate_multiple_omm_trajectories` do not guard against duplicate `catalogue_id` entries (later records silently overwrite earlier ones), and `generate_omm_trajectory` indexes `points[0]`/`points[-1]` assuming a non-empty list.
- [scripts/ground_track.py](../scripts/ground_track.py) does not yet reuse `orbital_engine.ground_track` / `split_ground_track_at_dateline`.
- Automated browser visual check for `frontend/` could not run because Chrome remote debugging wasn't enabled (`DevToolsActivePort` missing); API endpoints and assets were verified over HTTP.
- `generate_omm_ground_track` calls `calculate_omm_position_at_time` (which recreates the `Satrec` object) on every loop step — easy to optimize later by initializing `Satrec` once per track.
- `duration_hours * 60 // interval_minutes` assumes integer inputs (fractional floats yield a `float` and fail in `range(...)`).
- [test_ground_track.py](../tests/test_ground_track.py) uses `datetime.now(timezone.utc)` with a `2019-12-09` sample epoch; a fixed UTC timestamp near the epoch would make tests deterministic and realistic for SGP4 accuracy.
- Validation paths for `generate_omm_ground_track` (naive timestamps, non-positive duration/interval) do not have direct unit tests yet.
- Existing carry-over items remain: unused `Time` import in `coordinates.py`, reusing `teme_to_geodetic` in `propagation.py`, `catalogue_id: int` annotations in `models.py`, unifying `ValueError` vs. `RuntimeError` for SGP4 errors, `requirements.txt`, CelesTrak caching/fixtures, and updating root [README.md](../README.md).

## Next Steps
- Export `GroundTrackPoint` and `calculate_omm_position_at_time` from [__init__.py](../orbital_engine/__init__.py) and remove unused `datetime` (`ground_track.py`) and `xyToLonLat` (`frontend/app.js`).
- Visually review and refine the `frontend/` UI in Chrome (and reuse `split_ground_track_at_dateline` in `scripts/ground_track.py`).
- Use a fixed epoch-near `start_time` in [test_ground_track.py](../tests/test_ground_track.py) and add negative tests for `generate_omm_ground_track` (naive timestamps, non-positive duration/interval), duplicate IDs in `generate_multiple_ground_tracks` / `generate_multiple_omm_trajectories`, and empty record lists for `generate_multiple_omm_trajectories`.
- Reuse a single `Satrec` inside `generate_omm_ground_track` (and consider `int(...)` or input checks for fractional durations/intervals).
- Update `scripts/ground_track.py` (or a new plotting/export module) to consume `orbital_engine.ground_track`.
- Clean up carry-over items (`models.py` annotations, `coordinates.py` unused import, `propagation.py` reuse, `requirements.txt`, root `README.md`).
