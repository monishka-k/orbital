# Day 04 — OMM CSV Support, Six-Digit IDs & OMM-to-SGP4 Propagation

- **Date:** 2026-12-27
- **Phase:** Phase 1 / Phase 2 — Data ingestion modernisation & OMM propagation

## What I Did Today
- Added the `OMMRecord` dataclass to [models.py](../orbital_engine/models.py) with typed fields for orbital elements: `name`, `catalogue_id: int`, `epoch: str`, `mean_motion`, `eccentricity`, `inclination`, `raan`, `argument_of_pericenter`, `mean_anomaly`, `bstar`, and `raw_fields: dict` (populated with `dict(row)` in [omm.py](../orbital_engine/omm.py) so `sgp4.omm.initialize` receives every OMM column verbatim).
- Created [omm.py](../orbital_engine/omm.py) with:
  - `parse_omm_csv(data)` — parses CelesTrak OMM CSV text via `csv.DictReader(io.StringIO(data))`, verifies headers are present and include all 10 required fields (`OBJECT_NAME`, `NORAD_CAT_ID`, `EPOCH`, `MEAN_MOTION`, `ECCENTRICITY`, `INCLINATION`, `RA_OF_ASC_NODE`, `ARG_OF_PERICENTER`, `MEAN_ANOMALY`, `BSTAR`), raises `ValueError` otherwise, and returns `list[OMMRecord]`.
  - `fetch_omm_group(group="STATIONS")` — downloads `gp.php?GROUP={group}&FORMAT=CSV` from CelesTrak (`timeout=20`) and passes the response text to `parse_omm_csv(data)`.
- Exported `OMMRecord`, `parse_omm_csv`, and `fetch_omm_group` from [__init__.py](../orbital_engine/__init__.py).
- Added [test_omm.py](../tests/test_omm.py) with 5 `pytest` unit tests covering:
  - Returning the expected number of parsed records (`2`).
  - Creating `OMMRecord` instances with the right name and integer `catalogue_id`.
  - Supporting 6-digit NORAD catalogue IDs (`100001`).
  - Integrating `OMMRecord` seamlessly with `SatelliteCatalogue` (`find_by_catalogue_id(100001)`).
  - Rejecting CSV input with missing required headers (`pytest.raises(ValueError)`).
- Added [omm_propagation.py](../orbital_engine/omm_propagation.py) and exported both helpers from [__init__.py](../orbital_engine/__init__.py):
  - `create_satrec_from_omm(record)` — builds a `Satrec` via `sgp4.omm.initialize(satellite, record.raw_fields)`.
  - `calculate_omm_position_at_epoch(record)` — propagates at `(satellite.jdsatepoch, satellite.jdsatepochF)`, raises `RuntimeError` if `error != 0`, and returns `(position, velocity)`.
- Added [test_omm_propagation.py](../tests/test_omm_propagation.py) with 2 offline `pytest` tests verifying `satellite.satnum == 25544` and that `calculate_omm_position_at_epoch` returns 3-element `float` tuples for both position and velocity.
- Added [try_omm_propagation.py](../try_omm_propagation.py) to manually fetch `"STATIONS"` via `fetch_omm_group`, find ISS (`25544`), and print its position and velocity at epoch (running it timed out after 20s waiting on CelesTrak: `urllib.error.URLError: <urlopen error timed out>`).
- Ran `pytest -v` inside `orbital/`: **23 passed in 1.27s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- Unlike fixed-width legacy TLEs (which limit catalog numbers to 5 digits without Alpha-5 encoding), OMM CSV stores `NORAD_CAT_ID` as a normal integer column and naturally supports 6-digit IDs (e.g., `100001`).
- Because `SatelliteCatalogue` only relies on `.catalogue_id` and `.name` (duck typing), `OMMRecord` works directly inside the existing catalogue with zero changes to `catalogue.py`.
- Validating `reader.fieldnames` against a `required_fields` list catches schema problems loudly before iterating rows.
- `sgp4.omm.initialize(sat, fields)` requires additional OMM metadata fields beyond the 10 currently checked in `parse_omm_csv` (e.g., `MEAN_MOTION_DOT`, `MEAN_MOTION_DDOT`, `EPHEMERIS_TYPE`, `ELEMENT_SET_NO`, `REV_AT_EPOCH`, `CLASSIFICATION_TYPE`, `OBJECT_ID`, `CENTER_NAME`, `REF_FRAME`, `TIME_SYSTEM`, `MEAN_ELEMENT_THEORY`) — preserving `raw_fields=dict(row)` passes CelesTrak's full row directly into SGP4.

## Decisions Made
- Add OMM CSV parsing alongside existing TLE parsing instead of replacing TLE immediately, so both formats remain supported during the transition.
- Keep `OMMRecord.catalogue_id` typed as `int` and store orbital elements as `float` values alongside `raw_fields: dict` for direct `sgp4.omm.initialize(...)` compatibility.

## Blockers / Open Questions
- `calculate_omm_position_at_epoch` currently propagates only at epoch and returns raw `TEME` `(position, velocity)` tuples — it does not yet accept an arbitrary `obstime` or convert to geodetic `(lat, lon, alt)` like [propagation.py](../orbital_engine/propagation.py).
- Error type inconsistency: `omm_propagation.py` raises `RuntimeError` on non-zero SGP4 errors, whereas [propagation.py](../orbital_engine/propagation.py) raises `ValueError`.
- `parse_omm_csv` does not yet validate the extra OMM metadata keys expected by `sgp4.omm.initialize`, handle empty CSV strings / malformed numeric cells, or strip whitespace on `OBJECT_NAME` / `EPOCH`.
- Live verification of [try_omm_propagation.py](../try_omm_propagation.py) timed out after 20s waiting on CelesTrak (`fetch_omm_group` still has no local cache or offline fixture fallback, same as `fetch_satellite_group`).
- `SatelliteRecord` and `SatellitePosition` in [models.py](../orbital_engine/models.py) still annotate `catalogue_id: str` while `OMMRecord` uses `int`.
- No `requirements.txt` yet, and root [README.md](../README.md) still does not reflect `scripts/`, `orbital_engine/`, or `tests/`.

## Next Steps
- Extend OMM propagation to accept an optional `obstime` and reuse the `TEME → ITRS → geodetic` conversion to return a `SatellitePosition` (and unify `ValueError` vs. `RuntimeError` for SGP4 errors).
- Test [try_omm_propagation.py](../try_omm_propagation.py) once CelesTrak responds and save a sample CSV fixture for offline propagation tests (then decide whether to move/remove the root helper script).
- Validate any required `sgp4.omm.initialize` columns in `parse_omm_csv` and add tests for headerless/empty CSV input, malformed numeric values, and `fetch_omm_group` parsing.
- Align `catalogue_id: int` annotations on `SatelliteRecord` and `SatellitePosition` in [models.py](../orbital_engine/models.py).
- Add local caching, `requirements.txt`, and update root [README.md](../README.md).
