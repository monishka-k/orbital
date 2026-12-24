# Day 01 — Documentation, Project Foundation & First TLE Script

- **Date:** 2026-12-24
- **Phase:** Phase 0 → Phase 1 kickoff (first data-fetching & TLE parsing prototype)

## What I Did Today
- Defined the project scope and beginner-friendly documentation structure for **ORBITAL**.
- Rewrote [README.md](../README.md) with project purpose, planned features, learning objectives, candidate technology roadmap, development phases, and contribution guidelines.
- Created the `docs/` folder with:
  - [project-overview.md](../docs/project-overview.md) — vision, audience, scope boundaries, conceptual planned architecture, milestones, and open design decisions.
  - [orbital-mechanics-basics.md](../docs/orbital-mechanics-basics.md) — beginner guide covering Earth-centred coordinates (ECI/ECEF), altitude, inclination, orbital period, velocity, and worked circular-orbit examples.
  - [data-sources.md](../docs/data-sources.md) — survey of CelesTrak and NASA public data sources (TLE API, JPL Horizons, SSCWeb, and `data.nasa.gov`) plus responsible usage notes.
- Set up the `devlog/` folder with an index, reusable entry template, and this first log entry.
- Built and ran the first Python prototype, [inspect_tle.py](../scripts/inspect_tle.py), using only the standard library (`urllib.request`):
  - Fetches the latest ISS (`CATNR=25544`) TLE from CelesTrak's GP API (`FORMAT=TLE`) with a 15-second timeout.
  - Validates that the response has 3 lines starting with `"1 "` and `"2 "`.
  - Parses fixed-width TLE fields from line 2 (catalogue number, inclination, RAAN, eccentricity, argument of perigee, mean anomaly, mean motion) and computes orbital period as `1440 / mean_motion` minutes.
- Verified script output on a live fetch:
  - **Satellite:** `ISS (ZARYA)` (`25544`)
  - **Inclination:** `51.6328°` | **RAAN:** `80.8067°` | **Eccentricity:** `0.0006726`
  - **Argument of perigee:** `160.5949°` | **Mean anomaly:** `199.5297°`
  - **Mean motion:** `15.49970573 rev/day` | **Orbital period:** `92.90 minutes`

## What I Learned
- Public satellite APIs generally distribute **orbital elements** (like OMM/TLE) rather than live `(x, y, z)` coordinates; a propagator such as SGP4 is needed to compute positions over time.
- CelesTrak's GP API supports OMM JSON, which is easier to parse than legacy fixed-width TLEs and handles expanded catalog IDs cleanly.
- The TLE API on `api.nasa.gov` sources its underlying data from CelesTrak.
- For circular-orbit math, geostationary altitude (`~35,786 km`) comes from matching Earth's sidereal day (`~86,164.1 s`) and subtracting the WGS 84 equatorial radius (`6,378.137 km`), rather than using the mean radius (`6,371 km`).
- In fixed-width TLE line 2, **eccentricity** omits the leading decimal point (`line2[26:33]` must be prefixed with `"0."`), and dividing `1440` minutes/day by **mean motion** (rev/day) gives the orbital period in minutes.
- Running `python scripts/inspect_tle.py` requires being inside the nested `orbital/` repo directory (or running `python orbital/scripts/inspect_tle.py` from the parent folder).

## Decisions Made
- Start small with a zero-dependency Python CLI prototype ([inspect_tle.py](../scripts/inspect_tle.py)) to inspect real CelesTrak ISS data before introducing SGP4 or UI layers.
- Keep claims accurate: clearly label planned features, candidate technologies, and simplified orbital formulas.
- Maintain daily progress notes in `devlog/day-XX.md`.

## Blockers / Open Questions
- No local caching or sample fixtures yet — `inspect_tle.py` hits the live CelesTrak endpoint on every run.
- Still using legacy fixed-width TLE parsing rather than OMM JSON (and no epoch parsing or automated tests yet).
- Still to decide before going further into Phase 1–3 (see [Open Design Decisions](../docs/project-overview.md#8-open-design-decisions)):
  - Confirm primary language for Phases 1–2 (Python vs. JavaScript/TypeScript).
  - First visualisation style (2D ground track vs. 3D globe).
  - Client-side static app vs. backend API + frontend separation.
  - Which small set of starter satellites to use for learning and tests.

## Next Steps
- Add local caching (or a saved sample fixture) so experiments do not repeatedly query CelesTrak.
- Explore parsing **epoch** and comparing TLE vs. OMM JSON output.
- Decide on the starter satellite dataset, formal Phase 1 stack, and first visualisation approach.
- Update root [README.md](../README.md) status and directory tree to reflect `scripts/inspect_tle.py`.
