# Day 04 — OMM CSV Support & Six-Digit Catalogue IDs

- **Date:** 2026-12-27
- **Phase:** Phase 1 / Phase 2 — Data ingestion modernisation & `orbital_engine` expansion

## What I Did Today
- Added the `OMMRecord` dataclass to [models.py](../orbital_engine/models.py) with typed fields for orbital elements: `name`, `catalogue_id: int`, `epoch: str`, `mean_motion`, `eccentricity`, `inclination`, `raan`, `argument_of_pericenter`, `mean_anomaly`, and `bstar`.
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
- Ran `pytest -v` inside `orbital/`: **21 passed in 1.11s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- Unlike fixed-width legacy TLEs (which limit catalog numbers to 5 digits without Alpha-5 encoding), OMM CSV stores `NORAD_CAT_ID` as a normal integer column and naturally supports 6-digit IDs (e.g., `100001`).
- Because `SatelliteCatalogue` only relies on `.catalogue_id` and `.name` (duck typing), `OMMRecord` works directly inside the existing catalogue with zero changes to `catalogue.py`.
- Validating `reader.fieldnames` against a `required_fields` list catches schema problems loudly before iterating rows.

## Decisions Made
- Add OMM CSV parsing alongside existing TLE parsing instead of replacing TLE immediately, so both formats remain supported during the transition.
- Keep `OMMRecord.catalogue_id` typed as `int` and store orbital elements as `float` values ready for future propagation or analysis.

## Blockers / Open Questions
- `OMMRecord` is not yet wired into [propagation.py](../orbital_engine/propagation.py) — `calculate_position` still only accepts TLE-based `SatelliteRecord` objects (using `Satrec.twoline2rv`).
- `parse_omm_csv` does not yet catch empty CSV strings (zero rows with valid headers), `ValueError` from malformed numeric cells, or strip whitespace on `OBJECT_NAME` / `EPOCH`.
- `fetch_omm_group` still queries CelesTrak directly with no local cache or offline fixture fallback (same as `fetch_satellite_group`).
- `SatelliteRecord` and `SatellitePosition` in [models.py](../orbital_engine/models.py) still annotate `catalogue_id: str` while `OMMRecord` uses `int`.
- No `requirements.txt` yet, and root [README.md](../README.md) still does not reflect `scripts/`, `orbital_engine/`, or `tests/`.

## Next Steps
- Add OMM-to-SGP4 propagation support (e.g., via `sgp4.omm.initialize` or `Satrec.sgp4init`) so `OMMRecord` can feed `calculate_position`.
- Test `fetch_omm_group("STATIONS")` live against CelesTrak and save a sample CSV fixture for offline tests.
- Add tests for headerless/empty CSV input, malformed numeric values, and `fetch_omm_group` parsing.
- Align `catalogue_id: int` annotations on `SatelliteRecord` and `SatellitePosition` in [models.py](../orbital_engine/models.py).
- Add local caching, `requirements.txt`, and update root [README.md](../README.md).
