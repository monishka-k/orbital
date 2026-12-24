# ORBITAL

> An educational satellite-tracking and orbital visualisation project for learning astronomy, orbital mechanics, and software engineering.

> **Project Status: Documentation & Planning Phase**  
> ORBITAL is just getting started. Right now, this repository only contains project documentation and initial structure. The tracking engine, backend, frontend, and data-ingestion code have **not** been implemented yet.

---

## Purpose

Satellites orbit overhead every minute, powering weather forecasts, navigation, Earth observation, and scientific research. Yet orbital mechanics can feel abstract when studied only through equations in a textbook.

**ORBITAL** aims to bridge that gap by building an approachable, educational platform that helps beginners:

1. **Understand the science** behind how Earth-orbiting satellites move, using clear explanations and interactive visuals.
2. **Learn real-world software engineering** by connecting public orbital datasets, mathematical propagation models, APIs, and interactive visualisations.
3. **Explore space data responsibly**, learning how formats like Two-Line Element (TLE) sets and Orbit Mean-Element Messages (OMMs) work in practice.

For a deeper look at our goals, scope, and audience, see [docs/project-overview.md](docs/project-overview.md).

---

## Planned Features

All features below are **planned** and will be built incrementally across future phases. None of them exist in code yet.

### Core Tracking & Visualisation *(Planned)*
- **Interactive orbital view**: Display satellites around Earth (starting with a simple 2D ground track or 3D globe, to be decided before implementation).
- **Orbital path rendering**: Show a satellite's predicted trajectory over time based on its orbital parameters.
- **Satellite selection & details**: Click or search for a satellite to inspect its name, catalog ID, altitude, inclination, orbital period, and approximate speed.

### Exploration & Filtering *(Planned)*
- **Category browsing**: Filter satellites by group or mission type (for example, space stations, weather satellites, navigation constellations, or science missions).
- **Orbit regime highlights**: Compare Low Earth Orbit (LEO), Medium Earth Orbit (MEO), and Geostationary Orbit (GEO) side by side.
- **Time controls**: Step forward or backward in simulated time to observe how orbits evolve relative to a rotating Earth.

### Educational Companions *(Planned)*
- **Concept tooltips & guides**: Link UI terms (such as *inclination*, *epoch*, and *mean motion*) back to plain-language explanations.
- **Worked calculations**: Show how simplified circular-orbit equations compare with real propagated orbits.
- **Data source transparency**: Display the source and age (*epoch*) of orbital data so learners understand accuracy limits.

---

## Learning Objectives

ORBITAL is designed as a hands-on learning project spanning both **astronomy/physics** and **computer science**:

### Astronomy & Orbital Mechanics
- Understand Earth-centred coordinate systems (ECI and ECEF) and how they relate to latitude, longitude, and altitude.
- Learn core orbital parameters: altitude, inclination, orbital period, orbital velocity, eccentricity, and epoch.
- Distinguish between simplified two-body circular orbits and real-world perturbed orbits propagated with models such as SGP4.
- Interpret public satellite element formats (OMM/JSON and TLE) and recognize when orbital data becomes stale.

### Computer Science & Software Engineering
- Design a clean, modular project structure separating documentation, data ingestion, calculation logic, and UI.
- Work with external REST APIs responsibly using local caching, error handling, and rate-limit awareness.
- Translate mathematical formulas into testable, documented code and verify outputs against known reference cases.
- Collaborate through Git workflows, issues, pull requests, and clear technical writing.

---

## Technology Roadmap

No code stack has been locked in yet. The table below outlines **candidate technologies** under consideration for future phases so contributors can understand the direction before implementation begins.

| Layer | Candidate Options | Role & Rationale |
| :--- | :--- | :--- |
| **Orbital Calculations** | Python (`sgp4`, `skyfield`, or NumPy) or JavaScript/TypeScript (`satellite.js`) | Propagate satellite positions from TLE/OMM orbital elements without re-inventing complex perturbation math on day one. |
| **Data Ingestion & Cache** | Lightweight scripts + local JSON/SQLite cache | Fetch public orbital datasets periodically, respect rate limits, and keep development repeatable offline. |
| **Backend API** *(if needed)* | Python (`FastAPI`) or Node.js | Serve cached orbital elements and/or computed positions to the frontend cleanly. |
| **Frontend Visualisation** | HTML/CSS/TypeScript with 2D map (`Leaflet` / `D3`) or 3D globe (`Three.js` / `CesiumJS`) | Render Earth, ground tracks, or 3D orbits interactively in the browser. |
| **Testing & Quality** | `pytest` (Python) or `Vitest`/`Jest` (JS/TS), plus linting | Check unit conversions, coordinate transforms, and formula accuracy against known examples. |

> **Design Note:** We will decide whether to start as a Python-first prototype, a browser-only prototype, or a split backend/frontend app before writing Phase 1 code. See [Open Design Decisions](docs/project-overview.md#8-open-design-decisions) for details.

---

## Repository Structure

### Current Structure (Exists Today)
```text
orbital/
├── .gitignore
├── LICENSE
├── README.md
├── devlog/
│   ├── README.md
│   ├── template.md
│   └── day-01.md
└── docs/
    ├── project-overview.md
    ├── orbital-mechanics-basics.md
    └── data-sources.md
```

### Planned Future Structure *(Not Created Yet)*
As development progresses, directories may be added along these lines:
```text
orbital/
├── docs/          # Learning guides, architecture notes, and references
├── data/          # Local cache / sample fixtures (gitignored where appropriate)
├── engine/        # Orbital mechanics & propagation logic (planned)
├── backend/       # Optional API service for fetching & caching data (planned)
├── frontend/      # Interactive 2D/3D visualisation app (planned)
└── tests/         # Unit and accuracy verification tests (planned)
```

---

## Documentation Guide

Start here to explore the project documentation:

| Document | What You'll Learn |
| :--- | :--- |
| [docs/project-overview.md](docs/project-overview.md) | Project vision, target audience, scope, planned architecture, and open design decisions. |
| [docs/orbital-mechanics-basics.md](docs/orbital-mechanics-basics.md) | Beginner-friendly introduction to Earth-centred coordinates, altitude, inclination, period, and velocity with worked examples. |
| [docs/data-sources.md](docs/data-sources.md) | Overview of CelesTrak and NASA public data sources, expected data formats, and responsible usage guidelines. |
| [devlog/](devlog/README.md) | Day-by-day development and learning journal (`day-01.md`, etc.) with a reusable entry template. |

---

## Development Roadmap

| Phase | Status | Goals |
| :--- | :--- | :--- |
| **Phase 0: Foundation & Documentation** | **In Progress** | Establish repository structure, beginner-friendly docs, orbital mechanics primer, data source research, and contribution guidelines. |
| **Phase 1: Data Fetching & Parsing Prototype** | Planned | Finalize language choice, fetch a small sample dataset (with local caching), parse OMM/TLE fields, and write parsing tests. |
| **Phase 2: Basic Orbital Calculations** | Planned | Compute simplified circular-orbit properties first, then integrate an SGP4 propagator to produce time-varying satellite positions and ground tracks. |
| **Phase 3: Minimal Visualisation (MVP)** | Planned | Plot Earth and at least one tracked satellite's orbit path and live/simulated position in a simple, readable interface. |
| **Phase 4: Interactive Exploration & Education** | Planned | Add satellite search, category/regime filters, time controls, and links to educational explanations and data-age indicators. |
| **Phase 5: Polish & Stretch Ideas** | Planned | Explore pass predictions for an observer location, 3D upgrades, or deep-space extensions (e.g., JPL Horizons). |

---

## Contributing

Contributions from beginners and experienced developers alike are welcome! During Phase 0, the most helpful contributions are documentation improvements, learning resources, and thoughtful design discussions.

### Ways to Contribute Right Now
- **Improve documentation**: Fix typos, clarify confusing wording, or suggest better analogies for beginners.
- **Suggest learning resources**: Propose beginner-friendly astronomy or orbital mechanics references.
- **Open discussions / issues**: Share ideas about planned features, open design decisions, or potential edge cases.

### Standard Workflow
1. **Fork** the repository on GitHub and create a new branch from `main`:
   ```bash
   git checkout -b docs/clarify-inclination
   ```
2. **Make your changes** in small, focused commits. Keep explanations accessible and avoid presenting planned features as already built.
3. **Double-check accuracy**: Verify links, markdown formatting, and any scientific formulas or numbers you add. Cite reliable sources when introducing new orbital facts or API details.
4. **Open a Pull Request** describing what you changed, why it helps, and any questions you'd like feedback on.

### Contribution Ground Rules
- Do not add tracking engine, backend, or frontend implementation code until the team agrees on the Phase 1 design.
- Never invent scientific figures or claim unimplemented features already work.
- Respect external data providers: do not commit large scraped datasets or private API keys to the repository.

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.
