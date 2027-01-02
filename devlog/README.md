# ORBITAL Devlog

A chronological learning and development journal tracking progress, concepts learned, decisions made, and open questions as **ORBITAL** evolves.

---

## How to Use This Folder

- Create one file per working day using zero-padded numbering: `day-01.md`, `day-02.md`, `day-03.md`, etc.
- Copy [template.md](template.md) when starting a new entry so entries stay consistent and quick to write.
- Keep notes honest and lightweight: record what you *actually* did, what you learned, what blocked you, and what comes next.

---

## Entries

| Day | Date | Summary |
| :--- | :--- | :--- |
| [day-01.md](day-01.md) | 2026-12-24 | Phase 0 docs & foundation + first Python prototype (`scripts/inspect_tle.py`) fetching and parsing live ISS TLE data from CelesTrak. |
| [day-02.md](day-02.md) | 2026-12-25 | Added `scripts/propagate_iss.py` using `sgp4` to compute live ISS 3D position, velocity, distance from Earth's centre, and orbital speed. |
| [day-03.md](day-03.md) | 2026-12-26 | Added `locate_iss.py`, `ground_track.py`, `catalogue.py`, the `orbital_engine/` package (with `SatelliteCatalogue` & stricter TLE validation), and `pytest` suite (16 passing). |
| [day-04.md](day-04.md) | 2026-12-27 | Added `OMMRecord`, OMM CSV parsing & fetching (`omm.py`), OMM-to-SGP4 propagation (`omm_propagation.py`), and tests (23 passing). |
| [day-05.md](day-05.md) | 2026-12-28 | Extracted `teme_to_geodetic` (`coordinates.py`), added `calculate_omm_geodetic_position`, removed `try_omm_propagation.py`, and expanded tests (26 passing). |
| [day-06.md](day-06.md) | 2026-12-29 | Added time-varying OMM propagation, multi-track & dateline helpers, `SatelliteTrajectory` API, local web `frontend/`, and `pytest` suite (47 passing). |
| [day-07.md](day-07.md) | 2026-12-30 | Added HTTP practice scripts, FastAPI backend (`api/main.py`) with 15-min TTL caching, `POST /satellites/refresh`, `502`/`503` handling, and tests (57 passing). |
| [day-08.md](day-08.md) | 2027-01-01 | Added auth module (`api/auth.py`: SQLite, `pwdlib`, JWT), `POST /auth/register`, `.gitignore` rules for `.env` & DB, restored `orbital_engine` imports in `api/main.py` (57 passing). |
| [day-09.md](day-09.md) | 2027-01-02 | Added `POST /auth/token`, protected `GET /users/me`, `tmp_path` SQLite fixture, and 6 auth API tests (63 passing). |
