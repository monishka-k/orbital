# Day 07 — HTTP Client/Server API Fundamentals

- **Date:** 2026-12-30
- **Phase:** Phase 3 / Backend API prep — learning HTTP JSON services from scratch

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
- Ran `pytest -v` inside `orbital/`: **47 passed in 3.38s** (Python 3.15.3, pytest 9.2.0).

## What I Learned
- Building a tiny `BaseHTTPRequestHandler` + `urllib.request` pair clarifies the HTTP fundamentals behind REST APIs: status codes (`200`, `404`), headers (`Accept`, `Content-Type`, `Content-Length`), UTF-8 byte encoding, and JSON serialization/deserialization.
- Wrapping status code, headers, and body writing inside a helper (`send_json_response`) avoids repeating boilerplate across routes.
- Keeping practice endpoints on port `8001` avoids colliding with the local `frontend/server.py` app on port `8000`.

## Decisions Made
- Practice HTTP API concepts with zero-dependency standard-library scripts before designing a formal backend API (e.g., FastAPI) wired to `orbital_engine`.

## Blockers / Open Questions
- `practice_server.py` serves static mock data, runs `serve_forever()` at module import time (no `if __name__ == "__main__":` guard), and does not handle query parameters or live `orbital_engine` calls yet.
- `practice_client.py` has no timeout or `try/except` handling if the server isn't running.
- Carry-over items remain from earlier days: `models.py` `catalogue_id: int` annotations, unused imports (`coordinates.py`, `ground_track.py`), `requirements.txt`, root [README.md](../README.md) refresh, and CelesTrak local caching/fixtures.

## Next Steps
- Decide whether to build the formal ORBITAL backend API using FastAPI or keep expanding Python's built-in HTTP server (and wrap `practice_server.py` in `if __name__ == "__main__":` if reusing it).
- Add query parameters (e.g., `/satellites?q=iss`, `/satellites/25544`, `/satellites/25544/track`) backed by `orbital_engine`.
- Tackle repository polish: `requirements.txt`, unused imports, `models.py` type annotations, and updating root [README.md](../README.md).
