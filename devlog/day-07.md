# Day 07 — HTTP Fundamentals, Live FastAPI Backend & Cache Resilience

- **Date:** 2026-12-30
- **Phase:** Phase 3 / Backend API — FastAPI wired to `orbital_engine` with TTL caching, error handling & manual refresh

## What I Did Today
- Created [practice_server.py](../scripts/practice_server.py) using Python's standard library (`http.server.BaseHTTPRequestHandler`, `HTTPServer`, `json`):
  - Runs on `http://localhost:8001` with a reusable `send_json_response(status_code, data)` helper setting `Content-Type: application/json` and `Content-Length`.
  - Serves `GET /satellites` (`200` with 2 mock satellite records: `ISS (ZARYA)` `25544` and `ISS (NAUKA)` `49044`), `GET /health` (`200` with `{"status": "healthy"}`), and a JSON `404` fallback (`{"error": "Resource not found"}`).
- Created [practice_client.py](../scripts/practice_client.py) using `urllib.request` and `json`:
  - Sends a `GET` request to `http://localhost:8001/satellites` with `Accept: application/json`.
  - Prints the HTTP status code, decodes and parses the JSON body, and displays each satellite's name, catalogue ID, and altitude.
- Verified end-to-end locally:
  - `practice_client.py` received `STATUS CODE: 200` and printed both `ISS (ZARYA)` (`25544`, `420.5 km`) and `ISS (NAUKA)` (`49044`, `420.2 km`).
  - `GET /health` returned `{"status": "healthy"}`.
  - `GET /unknown` returned `HTTP 404`.
- Built and wired the FastAPI backend under `api/` to `orbital_engine`:
  - [api/\_\_init\_\_.py](../api/__init__.py) — empty package marker.
  - [api/main.py](../api/main.py) — defines `FastAPI(title="ORBITAL API", version="1.0.0")` with lazy in-memory catalogue caching (`get_catalogue()` fetching `"STATIONS"` via `fetch_omm_group` → `SatelliteCatalogue`), serialization helpers (`satellite_to_dict`, `position_to_dict`), `404` handling via `find_satellite(catalogue_id)`, and endpoints:
    - `GET /` (`status: "running"`) and `GET /health` (`status: "healthy"`).
    - `GET /satellites` — lists all cached satellites.
    - `GET /satellites/{catalogue_id}` — returns metadata for one satellite (`404` if missing).
    - `GET /satellites/{catalogue_id}/position` — computes current UTC position via `calculate_omm_position_at_time`.
    - `GET /satellites/{catalogue_id}/trajectory` — generates a trajectory via `generate_omm_trajectory` with validated query parameters (`duration_hours` `1..24`, default `3`; `interval_minutes` `1..60`, default `5`).
    - `POST /satellites/refresh` — forces a catalogue refresh via `get_catalogue(force_refresh=True)` and returns `{"status": "refreshed", "satellite_count": ...}`.
  - Added TTL caching (`CACHE_DURATION = 900` seconds via `time.monotonic()`) with stale-cache fallback when CelesTrak fails (returns cached data if available; otherwise HTTP `503`).
  - Added HTTP `502` error handling around propagation and trajectory calculations in `/position` and `/trajectory` (and fixed an `IndentationError` in `get_satellite_position`'s `try`/`except` block).
- Expanded [test_api.py](../tests/test_api.py) using `fastapi.testclient.TestClient`, `FakeCatalogue`, and `monkeypatch` for offline testing — 10 tests organized by section covering `/`, `/health`, `/satellites`, `/satellites/25544`, missing ID (`404`), `/position`, `/trajectory`, cache reuse (`test_catalogue_is_cached`), forced refresh (`test_force_refresh_fetches_new_data`), and `POST /satellites/refresh`.
- Ran `pytest -v` inside `orbital/`: **57 passed in 3.57s** (Python 3.15.3, pytest 9.2.0, anyio 4.17.0).

## What I Learned
- Building a tiny `BaseHTTPRequestHandler` + `urllib.request` pair clarifies the HTTP fundamentals behind REST APIs: status codes (`200`, `404`), headers (`Accept`, `Content-Type`, `Content-Length`), UTF-8 byte encoding, and JSON serialization/deserialization.
- Wrapping status code, headers, and body writing inside a helper (`send_json_response`) avoids repeating boilerplate across routes.
- Keeping practice endpoints on port `8001` avoids colliding with the local `frontend/server.py` app on port `8000`.
- FastAPI's `TestClient` combined with `monkeypatch` lets every route (including `404`s, position, and trajectory serialization) be tested fast and offline without touching CelesTrak or SGP4.
- FastAPI's `Query(default=..., gt=0, le=...)` validates query parameter bounds declaratively before endpoint code executes.
- Using `time.monotonic()` for cache TTL avoids wall-clock jump issues, and falling back to stale cached data on upstream failures keeps the API resilient (`503` only when cold cache fails; `502` on propagation errors).

## Decisions Made
- Practice HTTP API concepts with zero-dependency standard-library scripts before designing a formal backend API (e.g., FastAPI) wired to `orbital_engine`.
- Build the formal ORBITAL backend API with **FastAPI** under `api/`, caching the fetched `"STATIONS"` `SatelliteCatalogue` in memory and reusing `orbital_engine` propagation/trajectory functions directly.

## Blockers / Open Questions
- `_catalogue` in [api/main.py](../api/main.py) still hardcodes `"STATIONS"`, has no thread lock around updates, and is not yet paired with an offline sample fixture on cold-start failure.
- Minor cleanups: duplicate `from fastapi import FastAPI, HTTPException, Query` in [api/main.py](../api/main.py) lines 3 & 6, and a debug `print("ACTUAL RESPONSE:", ...)` in [test_api.py](../tests/test_api.py) line 178.
- `GET /satellites` does not yet expose a search query parameter (`?q=`) even though `SatelliteCatalogue.search_by_name` exists.
- No tests yet for TTL expiration, stale-cache fallback, `503`/`502` error paths, or invalid `duration_hours`/`interval_minutes` query bounds (`422`).
- New runtime/test dependencies (`fastapi`, `httpx`/Starlette `TestClient`, `uvicorn` if used) are not yet recorded in a `requirements.txt`.
- `practice_server.py` serves static mock data, runs `serve_forever()` at module import time (no `if __name__ == "__main__":` guard), and does not handle query parameters or live `orbital_engine` calls yet.
- `practice_client.py` has no timeout or `try/except` handling if the server isn't running.
- Carry-over items remain from earlier days: `models.py` `catalogue_id: int` annotations, unused imports (`coordinates.py`, `ground_track.py`), `requirements.txt`, root [README.md](../README.md) refresh, and CelesTrak local caching/fixtures.

## Next Steps
- Clean up duplicate import in [api/main.py](../api/main.py) and debug `print` in [test_api.py](../tests/test_api.py), and add tests for TTL expiry, stale-cache fallback, `503`/`502` errors, and `422` query bounds.
- Add `?q=` search (plus multi-group support and locking/refresh safety) to [api/main.py](../api/main.py).
- Point `frontend/` at the FastAPI service once endpoints match (or serve `frontend/` static files from FastAPI and retire `frontend/server.py`).
- Tackle repository polish: `requirements.txt` (including `fastapi`, `sgp4`, `astropy`, `matplotlib`, `pytest`), unused imports, `models.py` type annotations, and updating root [README.md](../README.md).
