# Data Sources

> **Status:** Research & Planning (Phase 0). ORBITAL does **not** fetch, store, or process live satellite data yet. This document records candidate public sources and the data we expect to obtain from them when Phase 1 begins.

---

## Overview

Before writing any tracking code, we need to understand **what orbital data looks like**, **where it comes from**, and **how to use it responsibly**.

An important beginner insight: public satellite tracking APIs usually do **not** stream live GPS-like `(x, y, z)` positions every second. Instead, most provide **orbital element sets** (mathematical descriptions of an orbit at a specific timestamp called the *epoch*). A propagation algorithm—such as **SGP4**—then uses those elements to estimate the satellite's position at past, present, or near-future times.

### Candidate Sources at a Glance

| Source | Primary Strength | Typical Formats | Expected Role in ORBITAL |
| :--- | :--- | :--- | :--- |
| **CelesTrak** | Curated public Earth-orbit element sets (GP data) organized by group, catalog ID, or name | OMM (`JSON`, `XML`, `CSV`, `KVN`) and legacy `TLE`/`3LE` | Primary candidate source for Earth-orbiting satellite tracking |
| **NASA Open APIs (TLE API)** | Developer-friendly JSON API serving NORAD TLE records (sourced from CelesTrak) | `JSON` | Alternative/beginner-friendly API to explore during prototyping |
| **NASA JPL Horizons API** | High-precision ephemerides (vectors, orbital elements, observer tables) for Solar System bodies & selected spacecraft | `JSON` or plain text | Potential future source for planetary/deep-space extensions |
| **NASA SSCWeb** | Geocentric spacecraft locations and geophysical region mappings for scientific missions | REST API (with Python `sscws` client) | Potential secondary source for science-mission validation & exploration |
| **NASA Open Data Portal** | Central clearinghouse for mission datasets and historical archives | Varies (`CSV`, `JSON`, `XML`, etc.) | Discovery tool for educational context and historical datasets |

---

## 1. CelesTrak

**Website:** [https://celestrak.org](https://celestrak.org)

CelesTrak is a widely used, community-oriented resource that redistributes public satellite orbital data in accessible formats. It is our **leading candidate** for Earth-orbiting satellites in Phase 1.

### Endpoint We Expect to Use
CelesTrak exposes a General Perturbations (GP) endpoint:

```text
https://celestrak.org/NORAD/elements/gp.php?[QUERY_PARAMETERS]
```

Common query parameters documented for this endpoint include:
- **`GROUP`**: Predefined category sets (for example, `stations`, `weather`, `gps-ops`, `starlink`, or `last-30-days`).
- **`CATNR`**: A specific NORAD catalog number (for example, `25544` for the International Space Station).
- **`INTDES`**: International (COSPAR) launch designator (for example, `1998-067A`).
- **`NAME`**: Search by full or partial satellite name (for example, `HUBBLE`).
- **`FORMAT`**: Output format such as `json`, `json-pretty`, `xml`, `csv`, `kvn`, or traditional `tle`/`3le`.

> **Format Recommendation (OMM JSON vs. Legacy TLE):** Traditional fixed-width TLE lines cannot directly store standard catalog numbers above `99,999` without special extensions. Using CCSDS-compliant **OMM JSON** (`FORMAT=json`) is easier to parse in modern code and supports expanded catalog IDs cleanly.

### Data Fields We Expect to Obtain
When querying GP data in OMM JSON format, we expect records containing fields such as:

| Field | Meaning (Beginner-Friendly) | Why ORBITAL Needs It |
| :--- | :--- | :--- |
| `OBJECT_NAME` | Human-readable name of the object | Display labels and search |
| `OBJECT_ID` | International launch designator (e.g., year + launch + piece) | Unique historical identification |
| `NORAD_CAT_ID` | Numeric catalog identifier | Reliable lookups and deduplication |
| `EPOCH` | Timestamp when this element set applies | Estimating data age and initializing propagation |
| `MEAN_MOTION` | Average number of orbits completed per day | Estimating orbital period and semi-major axis |
| `ECCENTRICITY` | How elliptical vs. circular the orbit is | Orbit shape modelling |
| `INCLINATION` | Tilt of the orbital plane relative to the Equator (degrees) | Orbit orientation and ground-track bounds |
| `RA_OF_ASC_NODE` | Orientation of where the orbit crosses the Equator heading north | Positioning the orbital plane in 3D space |
| `ARG_OF_PERICENTER` | Orientation of the closest point (*perigee*) inside the orbital plane | Aligning elliptical orbits |
| `MEAN_ANOMALY` | Position angle along the orbit at the `EPOCH` | Starting position for propagation |
| `BSTAR`, `MEAN_MOTION_DOT`, `MEAN_MOTION_DDOT` | Drag and mean-motion rate terms | Used internally by SGP4 to account for drag/drift |

*Illustrative schema only (not live telemetry):*
```json
[
  {
    "OBJECT_NAME": "EXAMPLE SAT",
    "OBJECT_ID": "YYYY-NNNA",
    "NORAD_CAT_ID": 0,
    "EPOCH": "YYYY-MM-DDTHH:MM:SS.ssssss",
    "MEAN_MOTION": 0.0,
    "ECCENTRICITY": 0.0,
    "INCLINATION": 0.0,
    "RA_OF_ASC_NODE": 0.0,
    "ARG_OF_PERICENTER": 0.0,
    "MEAN_ANOMALY": 0.0,
    "EPHEMERIS_TYPE": 0,
    "ELEMENT_SET_NO": 0,
    "REV_AT_EPOCH": 0,
    "BSTAR": 0.0,
    "MEAN_MOTION_DOT": 0.0,
    "MEAN_MOTION_DDOT": 0.0
  }
]
```

### Responsible Usage Guidelines
CelesTrak is maintained as a public community resource, so Phase 1 must be designed politely from the start:
- **Cache locally**: GP datasets update only a few times per day (roughly every 6–8 hours). Caching responses locally for several hours avoids unnecessary traffic.
- **No tight polling loops**: Never call the endpoint repeatedly on every UI render or animation frame.
- **Respect limits & blocks**: Heavy automated polling can trigger rate limits or IP blocks.
- **Store a small fixture for tests**: Automated tests should read a tiny local sample file rather than hitting live servers.

---

## 2. NASA Public Data Sources

NASA provides several distinct open-data portals and APIs. Rather than a single satellite feed, we expect to evaluate specific NASA services depending on what a future feature needs:

### A. NASA Open APIs — TLE API (`api.nasa.gov`)
- **Overview**: Listed on NASA's Open API portal (`https://api.nasa.gov/`), the TLE API provides NORAD Two-Line Element sets in a developer-friendly JSON format.
- **Important relationship to CelesTrak**: The underlying TLE data is sourced and refreshed from **CelesTrak**, so choosing it does not provide an independent orbital catalog—it offers a convenient JSON wrapper.
- **Expected data**: Satellite names, catalog IDs, TLE lines, and filtering options by common orbit types.
- **Access notes**: Free API keys are available through `api.nasa.gov` (useful for avoiding shared demo-key rate limits during development).

### B. NASA JPL Horizons API
- **Endpoint**: `https://ssd.jpl.nasa.gov/api/horizons.api`
- **Documentation**: [https://ssd.jpl.nasa.gov/horizons/api.html](https://ssd.jpl.nasa.gov/horizons/api.html)
- **Expected data**: High-precision ephemerides—including **state vectors** (position and velocity), **orbital elements**, and **observer tables**—for planets, moons, asteroids, comets, and supported deep-space/Earth-orbiting spacecraft.
- **Potential role in ORBITAL**: Not required for a basic LEO/MEO/GEO Earth-satellite MVP, but a strong candidate for **Phase 5 stretch features** (such as visualising the Moon, planets, or deep-space missions).

### C. NASA SSCWeb (Satellite Situation Center Web Services)
- **Portal**: [https://sscweb.gsfc.nasa.gov/WebServices/REST/](https://sscweb.gsfc.nasa.gov/WebServices/REST/)
- **Overview**: Operated by NASA's Space Physics Data Facility (SPDF), SSCWeb offers RESTful web services (plus an official Python client package, `sscws`) focused on scientific missions.
- **Expected data**: Geocentric spacecraft orbit coordinates (in scientific coordinate frames such as GSE/GSM), multi-spacecraft conjunction info, and geophysical region mappings.
- **Potential role in ORBITAL**: Useful for learning about alternative coordinate systems or comparing propagated positions of selected scientific spacecraft.

### D. NASA Open Data Portal (`data.nasa.gov`)
- **Website**: [https://data.nasa.gov/](https://data.nasa.gov/)
- **Expected data**: A searchable catalog linking to mission archives, historical trajectory files, and educational datasets across formats such as CSV, JSON, and XML.
- **Potential role in ORBITAL**: Reference discovery for educational write-ups, background context, or optional static datasets.

---

## 3. Data Gaps & Limitations to Keep in Mind

1. **Elements vs. live positions**: Obtaining a TLE/OMM record is only step one. To animate a satellite smoothly, ORBITAL will still need an orbital propagator (such as SGP4) to compute positions over time.
2. **Epoch staleness**: Orbital predictions lose accuracy the farther you propagate away from the element set's `EPOCH`, especially for low-altitude satellites affected by atmospheric drag. Future UI versions should clearly display data age.
3. **General-perturbation accuracy**: Public GP data is well suited for education and visualisation, not high-precision operational navigation or conjunction assessment.
4. **External availability & schemas**: Public APIs can change URLs, rate limits, or query parameters over time. We should re-verify exact endpoints and response fields before implementing Phase 1 ingestion.

---

## 4. Attribution, Privacy & Security Notes

- **Attribution**: Clearly credit CelesTrak and/or the specific NASA service whenever displaying their data in documentation or future app screens.
- **Secrets management**: If a contributor registers for a personal `api.nasa.gov` API key in the future, it must be stored in local environment variables (never committed to Git).
- **No bulk mirrors in Git**: Do not commit large downloaded catalogs or frequently changing cache files into the repository.

---

## 5. Pre-Implementation Verification Checklist (Before Phase 1)

Before writing the first data-fetcher, contributors should verify:

- [ ] Confirm current CelesTrak GP query parameters, update frequency, and usage policies.
- [ ] Decide whether to fetch directly from CelesTrak (OMM JSON) or start with a local static sample fixture.
- [ ] Decide whether any NASA API (TLE API, Horizons, or SSCWeb) is needed for the MVP or deferred to later phases.
- [ ] Agree on cache storage location, refresh interval, and error-handling behavior.
- [ ] Check browser CORS behavior if considering client-side fetching.

---

## Related Documents

- [README.md](../README.md) — Project overview, roadmap, and contribution guide.
- [project-overview.md](project-overview.md) — Architecture concept and Phase 1 milestones.
- [orbital-mechanics-basics.md](orbital-mechanics-basics.md) — How orbital parameters map to position, period, and speed.
