# Day 07 — HTTP Fundamentals & Initial FastAPI Backend

- **Date:** 2026-12-30
- **Phase:** Phase 3 / Backend API — HTTP fundamentals & FastAPI service skeleton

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
- Created the initial FastAPI backend package under `api/`:
  - [api/\_\_init\_\_.py](../api/__init__.py) — empty package marker.
  - [api/main.py](../api/main.py) — defines `FastAPI(title="ORBITAL API", version="1.0.0")` with `GET /` (`status: "running"`), `GET /health` (`status: "healthy"`), and placeholder `GET /satellites` (`status: "not_connected"`).
- Added [test_api.py](../tests/test_api.py) using `fastapi.testclient.TestClient` with 3 tests verifying `/`, `/health`, and `/satellites` return HTTP `200` with the expected status fields.
- Ran `pytest -v` inside `orbital/`: **50 passed in 3.28s** (Python 3.15.3, pytest 9.2.0, anyio 4.17.0).

## What I Learned
- Building a tiny `BaseHTTPRequestHandler` + `urllib.request` pair clarifies the HTTP fundamentals behind REST APIs: status codes (`200`, `404`), headers (`Accept`, `Content-Type`, `Content-Length`), UTF-8 byte encoding, and JSON serialization/deserialization.
- Wrapping status code, headers, and body writing inside a helper (`send_json_response`) avoids repeating boilerplate across routes.
- Keeping practice endpoints on port `8001` avoids colliding with the local `frontend/server.py` app on port `8000`.
- FastAPI's `TestClient` lets API routes be unit-tested in-process with `pytest` without starting a live server.

## Decisions Made
- Practice HTTP API concepts with zero-dependency standard-library scripts before designing a formal backend API (e.g., FastAPI) wired to `orbital_engine`.
- Build the formal ORBITAL backend API with **FastAPI** under `api/`, keeping `GET /satellites` explicitly marked `not_connected` until `orbital_engine` is wired in.

## Blockers / Open Questions
- `api/main.py` is currently a skeleton — `GET /satellites` returns `status: "not_connected"` and is not yet connected to `orbital_engine` (`fetch_omm_group`, `SatelliteCatalogue`, `generate_omm_trajectory`).
- New runtime/test dependencies (`fastapi`, `httpx`/Starlette `TestClient`, `uvicorn` if used) are not yet recorded in a `requirements.txt`.
- `practice_server.py` serves static mock data, runs `serve_forever()` at module import time (no `if __name__ == "__main__":` guard), and does not handle query parameters or live `orbital_engine` calls yet.
- `practice_client.py` has no timeout or `try/except` handling if the server isn't running.
- Carry-over items remain from earlier days: `models.py` `catalogue_id: int` annotations, unused imports (`coordinates.py`, `ground_track.py`), `requirements.txt`, root [README.md](../README.md) refresh, and CelesTrak local caching/fixtures.

## Next Steps
- Wire `api/main.py` to `orbital_engine` (with local caching/offline fallback) and add endpoints such as `/satellites?q=...`, `/satellites/{catalogue_id}`, and `/satellites/{catalogue_id}/track`.
- Point `frontend/` at the FastAPI service once those endpoints exist (or retire `frontend/server.py`).
- Tackle repository polish: `requirements.txt` (including `fastapi`, `sgp4`, `astropy`, `matplotlib`, `pytest`), unused imports, `models.py` type annotations, and updating root [README.md](../README.md).
