# Project Overview

> **Status:** Planning & Documentation (Phase 0). No application code, tracking engine, backend, or frontend exists yet.

---

## 1. Vision & Motivation

ORBITAL is an educational project designed to make satellite tracking and orbital mechanics approachable for people learning both **astronomy** and **computer science**.

Many existing satellite trackers are impressive but feel like black boxes: you see dots moving across Earth, yet it is not obvious what coordinate system is being used, where the orbital data came from, or why one satellite completes a lap in about 90 minutes while another appears to hover over the same spot.

ORBITAL aims to make those ideas visible and understandable—one small, well-documented step at a time.

---

## 2. Target Audience

- **Beginners in astronomy and physics** who want to connect textbook concepts (gravity, inclination, orbital period) to real Earth-orbiting objects.
- **Beginners in computer science** who want to practice API integration, caching, data parsing, coordinate math, testing, and visualisation on a motivating topic.
- **Students, educators, and hobbyists** looking for clear, open documentation explaining how public satellite tracking works.

---

## 3. Scope

### In Scope (Current Phase — Phase 0)
- Clear, beginner-friendly project documentation (`README.md` and `docs/`).
- Introductory explanations of foundational orbital mechanics concepts.
- Research and documentation of potential public data sources (CelesTrak and NASA).
- Defining a realistic roadmap, learning objectives, and contribution workflow.

### In Scope (Planned Future Phases)
- Fetching, caching, and parsing public satellite orbital elements (OMM/TLE).
- Computing satellite positions using established orbital propagation methods (starting from simplified educational formulas and progressing to SGP4).
- Building an interactive 2D or 3D visualisation showing satellite positions, orbit paths, and basic metadata.
- Adding educational overlays and transparent references to data sources and timestamps (*epochs*).

### Out of Scope
- Mission-critical flight dynamics, spacecraft operations, or collision-avoidance analysis.
- Real-time defense or proprietary tracking data.
- Building a production-grade global tracking service that replaces established institutional tools.
- Claiming exact sub-meter precision from general-perturbation (GP) public datasets.

---

## 4. Planned High-Level Architecture

The diagram below shows a **conceptual architecture** for future phases. None of these software components have been implemented yet.

```mermaid
flowchart LR
    A["External Data Sources (CelesTrak / NASA)"] --> B["Data Ingestion & Local Cache"]
    B --> C["Orbital Propagation Engine (e.g., SGP4)"]
    C --> D["Optional API / Data Layer"]
    D --> E["Interactive Visualisation UI"]
    F["Educational Docs & Glossaries"] -.-> E
```

### How the Planned Pieces Fit Together
1. **External Data Sources**: Retrieve orbital element sets (not continuous live GPS feeds) from public services such as CelesTrak or NASA APIs.
2. **Data Ingestion & Local Cache**: Store downloaded element sets locally for several hours to avoid unnecessary requests and enable offline testing.
3. **Orbital Propagation Engine**: Take an element set and a target timestamp, then estimate the satellite's position and velocity in an Earth-centred coordinate frame.
4. **Optional API / Data Layer**: Expose clean, structured JSON to the user interface (skipped if we begin with a purely browser-based or notebook prototype).
5. **Interactive Visualisation UI**: Convert positions to screen coordinates (ground track or 3D globe) and display beginner-friendly explanations alongside the visuals.

---

## 5. Learning Objectives

| Area | Learning Goal | How ORBITAL Supports It |
| :--- | :--- | :--- |
| **Coordinate Systems** | Tell the difference between Earth-centred inertial (ECI), Earth-centred Earth-fixed (ECEF), and latitude/longitude/altitude. | Visualising orbits in space vs. ground tracks on a rotating Earth. |
| **Orbital Elements** | Understand what altitude, inclination, eccentricity, period, velocity, and epoch describe. | Inspecting real OMM/TLE fields and comparing circular-orbit approximations. |
| **Data Literacy** | Recognize data formats (JSON, CSV, XML, TLE), units, update cadence, and accuracy limits. | Reading and documenting CelesTrak and NASA endpoints before writing code. |
| **APIs & Caching** | Consume public HTTP APIs politely using caching, timeouts, and error handling. | Designing a cache-first ingestion workflow for orbital data. |
| **Testing & Validation** | Verify calculations against reference examples and known physical constants. | Writing unit tests for formulas and propagation outputs in future phases. |
| **Open Collaboration** | Write readable documentation and reviewable pull requests. | Maintaining accurate, beginner-friendly docs as the project grows. |

---

## 6. Development Phases & Milestones

| Phase | Focus | Completion Criteria |
| :--- | :--- | :--- |
| **Phase 0: Foundation & Docs** *(Current)* | Documentation, concepts, data source survey, roadmap. | `README.md` and core `docs/` files reviewed and accurate; no premature app code. |
| **Phase 1: Data Prototype** | Fetch, cache, and parse sample orbital element data. | Small cached sample loads cleanly; fields are parsed into typed structures with unit tests. |
| **Phase 2: Orbit Math & Propagation** | Implement basic circular-orbit helpers and integrate SGP4 propagation. | Outputs verified for known reference satellites (e.g., period, altitude range, ground track). |
| **Phase 3: Minimal Visualisation (MVP)** | Render Earth, one or more satellites, and orbital paths. | A user can open the app, select a satellite, and view its position and basic orbital parameters. |
| **Phase 4: Exploration & Learning Features** | Filters, search, time slider, and in-app educational explanations. | Users can compare orbit regimes (LEO/MEO/GEO) and inspect data source/epoch age. |
| **Phase 5: Extensions** | Optional upgrades (pass prediction, 3D enhancements, deep-space view). | Scoped individually once Phases 1–4 are stable. |

---

## 7. Design Principles

1. **Accuracy over hype**: State clearly what is simplified, what is approximate, and what is not built yet.
2. **Clarity over cleverness**: Prefer readable explanations and straightforward code over overly compact tricks.
3. **Incremental progress**: Build and verify one small layer at a time (docs → data → math → visual MVP → polish).
4. **Respect public infrastructure**: Cache external API responses and follow provider guidelines.
5. **Reproducibility**: Keep formulas, units, constants, and assumptions explicitly documented.

---

## 8. Open Design Decisions

Before starting Phase 1 implementation, contributors should discuss and decide:

1. **Primary implementation language for Phase 1–2**: Python (great scientific/astronomy ecosystem such as `sgp4` and `skyfield`) vs. TypeScript/JavaScript (runs directly in the browser with libraries such as `satellite.js`).
2. **Initial visualisation style**: Start with a **2D ground-track map** (simpler to debug and understand latitude/longitude) or a **3D globe** (more intuitive for inclination and orbital planes)?
3. **Architecture**: Purely client-side static web app vs. backend API + frontend separation (especially considering CORS and API caching needs for CelesTrak/NASA).
4. **Minimum starter dataset**: Which small set of satellites should we use first for learning and testing (for example, a space station, a weather satellite, and a navigation satellite)?

---

## Related Documents

- [README.md](../README.md) — Project summary, roadmap, and contribution instructions.
- [orbital-mechanics-basics.md](orbital-mechanics-basics.md) — Beginner introduction to core orbital concepts.
- [data-sources.md](data-sources.md) — Candidate public orbital data sources (CelesTrak and NASA).
