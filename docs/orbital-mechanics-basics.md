# Orbital Mechanics Basics

This guide introduces the core concepts needed to understand how Earth-orbiting satellites move and how ORBITAL plans to describe and visualise them.

No prior astronomy or calculus background is required. Whenever we use simplified formulas below, we clearly state the assumptions so you know where real-world orbits differ.

---

## Why Do Satellites Stay in Orbit?

A helpful way to picture an orbit is **continuous free fall**:

- Gravity is constantly pulling a satellite toward the center of Earth.
- At the same time, the satellite is moving sideways (tangentially) very fast.
- As it falls downward, Earth's curved surface drops away beneath it at the same rate (for a circular orbit).

Because space at orbital altitudes has very little air, drag is much smaller than near the ground—though for low-altitude satellites, faint upper-atmosphere drag still gradually slows them down over time.

---

## 1. Earth-Centred Coordinates

To describe *where* a satellite is, we need a coordinate system with a clear **origin** (the zero point) and **axes** (X, Y, Z directions).

For Earth-orbiting satellites, we place the origin `(0, 0, 0)` at the **center of Earth**. Two common Earth-centred 3D frames are:

### Earth-Centred Inertial (ECI)
- **Origin**: Center of Earth.
- **Orientation**: The axes point toward fixed directions relative to the distant stars (they do **not** rotate with Earth).
- **Typical setup**:
  - `X` and `Y` lie in Earth's equatorial plane (with `+X` commonly aligned with a reference astronomical direction, the vernal equinox).
  - `Z` points north along Earth's spin axis.
- **Why it is useful**: Newton's laws of motion and orbital propagation equations are much simpler in a non-rotating frame. A satellite's orbital plane stays roughly fixed in ECI over short timescales while Earth spins beneath it.

### Earth-Centred, Earth-Fixed (ECEF)
- **Origin**: Center of Earth.
- **Orientation**: The axes **rotate with Earth**.
  - `+X` points toward the intersection of the Equator and the Prime Meridian (0° latitude, 0° longitude).
  - `+Y` points toward 0° latitude, 90° east longitude.
  - `+Z` points toward the North Pole.
- **Why it is useful**: ECEF connects directly to locations on Earth's surface—**latitude, longitude, and altitude**—which is what we need to draw a ground track on a map or figure out when a satellite passes over a city.

```text
          +Z (North Pole)
           ^
           |    * Satellite (x, y, z)
           |   /
           |  / r (distance from Earth's center)
           | /
  ---------+---------> +Y (in equatorial plane)
          / Origin (0,0,0) = Center of Earth
         /
        v
       +X (reference direction)
```

> **Key Takeaway:** ECI is great for calculating *how a satellite orbits*; ECEF (and latitude/longitude/altitude) is great for showing *where it is above Earth's surface*.

---

## 2. Orbital Altitude

**Orbital altitude** ($h$) is a satellite's height **above Earth's surface**, not its distance from Earth's center.

In orbital equations, we usually need the **orbital radius** ($r$) measured from the **center of Earth**:

$$r = R_E + h$$

where:
- $r$ is the distance from Earth's center (in kilometers, km),
- $R_E$ is Earth's radius (in km), and
- $h$ is the altitude above the surface (in km).

> **Note on Earth's Radius:** Earth is slightly wider at the equator than from pole to pole (an oblate spheroid).
> - In simplified spherical-Earth textbook problems, people often use the **mean radius**: $R_E \approx 6{,}371\text{ km}$.
> - In precise geodetic standards such as **WGS 84**, Earth's **equatorial radius** is $R_{\text{eq}} = 6{,}378.137\text{ km}$.

### Common Earth Orbit Regimes
Altitudes fall into broad, commonly used regions:

- **Low Earth Orbit (LEO)**: Roughly 160 km to 2,000 km above Earth's surface. Many Earth-observation satellites, space stations, and large communications constellations operate here. For example, the International Space Station (ISS) orbits at an average altitude of roughly 400 km.
- **Medium Earth Orbit (MEO)**: Between LEO and GEO (roughly 2,000 km to 35,786 km). Navigation systems such as GPS operate in MEO (around 20,200 km altitude).
- **Geostationary Orbit (GEO)**: A special circular equatorial orbit at approximately 35,786 km above Earth's equator, where a satellite orbits at the same angular rate as Earth's rotation (one sidereal day) and appears nearly stationary over one longitude.

---

## 3. Orbital Inclination

**Inclination** ($i$) is the tilt angle between a satellite's **orbital plane** and Earth's **equatorial plane**, measured in degrees from `0°` to `180°`.

```text
                North Pole (90° N)
                     |    /
                     |   /  Inclined orbit (tilt = i)
                     |  /
   ------------------+------------------  Equatorial plane (i = 0°)
                     |
                South Pole (90° S)
```

What different inclination ranges mean:

- **$i = 0^\circ$ (Equatorial orbit)**: The satellite travels directly over the Equator from west to east.
- **$0^\circ < i < 90^\circ$ (Prograde inclined orbit)**: The satellite travels generally west to east (with Earth's rotation) and reaches latitudes up to $\pm i$. For example, an orbit inclined at about $51.6^\circ$ (similar to the ISS) passes between roughly $51.6^\circ\text{ N}$ and $51.6^\circ\text{ S}$.
- **$i \approx 90^\circ$ (Polar orbit)**: The satellite passes nearly over the North and South Poles on every orbit. As Earth rotates underneath, it can eventually observe almost the entire globe.
- **$90^\circ < i \le 180^\circ$ (Retrograde orbit)**: The satellite orbits partly or fully opposite to Earth's rotation (east to west).

> **Why It Matters for Visualisation:** Inclination directly shapes the wavy S-curve you see on a 2D world map (a **ground track**). Higher-inclination orbits swing closer to the poles.

---

## 4. Orbital Period

The **orbital period** ($T$) is the time it takes a satellite to complete **one full orbit** around Earth.

Under a simplified **two-body circular orbit** model (assuming only Earth's gravity acts on the satellite and its mass is negligible compared to Earth's), Kepler's Third Law gives:

$$T = 2\pi \sqrt{\frac{r^3}{\mu}}$$

where:
- $T$ is the orbital period in **seconds** (`s`),
- $r = R_E + h$ is the orbital radius from Earth's center in **kilometers** (`km`), and
- $\mu = GM \approx 398{,}600.4418\text{ km}^3/\text{s}^2$ is **Earth's standard gravitational parameter** (the product of the gravitational constant $G$ and Earth's mass $M$). Astrodynamicists use $\mu$ because it is known far more precisely than $G$ and $M$ separately.

Notice how $r^3$ sits inside the square root: **the higher the orbit, the longer it takes to go around once.**

---

## 5. Orbital Velocity

For a simplified **circular orbit**, a satellite travels at a constant speed called the **circular orbital velocity** ($v$):

$$v = \sqrt{\frac{\mu}{r}}$$

where:
- $v$ is the orbital speed in **kilometers per second** (`km/s`),
- $\mu \approx 398{,}600.4418\text{ km}^3/\text{s}^2$, and
- $r = R_E + h$ is the orbital radius from Earth's center in **kilometers** (`km`).

Notice that $r$ is in the **denominator**: **closer satellites must move faster** to balance Earth's stronger gravitational pull at lower altitudes.

---

## Worked Examples (Simplified Circular Orbits)

Using a spherical Earth with mean radius $R_E = 6{,}371\text{ km}$ and $\mu = 398{,}600.4418\text{ km}^3/\text{s}^2$:

| Regime Example | Altitude $h$ (km) | Orbital Radius $r$ (km) | Approx. Speed $v$ (km/s) | Approx. Period $T$ |
| :--- | ---: | ---: | ---: | :--- |
| **LEO** (e.g., ISS-like altitude) | 400 | 6,771 | 7.67 | 92.4 min (1.54 hr) |
| **MEO** (e.g., GPS-like altitude) | 20,200 | 26,571 | 3.87 | 11.97 hr (718.4 min) |
| **GEO** (near-geostationary height)* | 35,786 | 42,157 | 3.07 | 23.93 hr (1,435.7 min) |

*\*Geostationary note:* Earth completes one full rotation relative to the distant stars (a **sidereal day**) in about **86,164.1 seconds** (~23 hr 56 min 4 s), not a full 24-hour solar day. Matching that exact period gives $r \approx 42{,}164.17\text{ km}$. Subtracting Earth's WGS 84 **equatorial radius** ($6{,}378.137\text{ km}$) yields the widely quoted geostationary altitude of **$h \approx 35{,}786\text{ km}$** above the equator, at $v \approx 3.07\text{ km/s}$.

### Step-by-Step Check: 400 km Circular Orbit
1. Compute orbital radius:
   $$r = 6{,}371 + 400 = 6{,}771\text{ km}$$
2. Compute circular orbital velocity:
   $$v = \sqrt{\frac{398{,}600.4418}{6{,}771}} \approx 7.67\text{ km/s}$$
3. Compute orbital period:
   $$T = 2\pi \sqrt{\frac{6{,}771^3}{398{,}600.4418}} \approx 5{,}544.9\text{ s} \approx 92.4\text{ min}$$

---

## Beyond the Basics: What Real Orbits Add

These circular formulas are ideal for building intuition, **not** for exact live satellite tracking. Real satellites deviate from perfect circles because of several factors:

- **Elliptical orbits (eccentricity)**: Most orbits are slightly (or very) elliptical rather than perfectly circular, so altitude and speed vary between the closest point (*perigee*) and farthest point (*apogee*).
- **Earth's shape (oblateness)**: Because Earth bulges slightly at the equator, its gravity is not perfectly uniform, causing orbits to slowly drift (*precess*).
- **Atmospheric drag**: Satellites in LEO experience tiny amounts of friction from the upper atmosphere, gradually altering their orbits.
- **Gravity from the Moon and Sun, plus solar radiation pressure**: Significant for higher-altitude satellites and long-term predictions.

Because of these effects, ORBITAL plans to use an established propagation model—such as **SGP4** (Simplified General Perturbations 4)—when moving beyond educational examples to real orbital element sets.

---

## Quick Glossary

- **Apogee / Perigee**: The farthest and closest points of an Earth orbit relative to Earth's center.
- **Eccentricity**: A measure of how stretched an orbit is (`0` = perfect circle; between `0` and `1` = ellipse).
- **Epoch**: The exact date and time at which a set of orbital elements is measured/valid.
- **Ground Track**: The path traced directly beneath a satellite on Earth's surface as both the satellite moves and Earth rotates.
- **Mean Motion**: How many revolutions (orbits) a satellite completes per day.
- **OMM / TLE**: Standard data formats used to distribute general-perturbation orbital elements (see [data-sources.md](data-sources.md)).
- **Sidereal Day**: The time Earth takes to rotate 360° relative to the distant stars (~23 hr 56 min 4 s).
- **SGP4**: A widely used mathematical algorithm that estimates satellite position and velocity from TLE/OMM orbital elements.

---

## Related Documents

- [README.md](../README.md) — Project overview, roadmap, and contribution guide.
- [project-overview.md](project-overview.md) — Learning objectives and planned architecture.
- [data-sources.md](data-sources.md) — Where public orbital element data comes from.
