
import urllib.request
import csv

from pathlib import Path
from datetime import datetime, timezone
from math import pi

from sgp4.api import Satrec, SGP4_ERRORS

from astropy import units as u
from astropy.time import Time
from astropy.coordinates import TEME, ITRS, CartesianRepresentation


# STEP 1: Download the station catalogue

url = (
    "https://celestrak.org/NORAD/elements/"
    "gp.php?GROUP=STATIONS&FORMAT=TLE"
)

with urllib.request.urlopen(url, timeout=20) as response:
    tle_data = response.read().decode("utf-8")

lines = [
    line.strip()
    for line in tle_data.splitlines()
    if line.strip()
]

print("Downloaded satellite catalogue.")


# STEP 2: Prepare the current time

now = datetime.now(timezone.utc)
obstime = Time(now)

jd = float(obstime.jd1)
fr = float(obstime.jd2)


# STEP 3: Prepare our satellite catalogue

satellites = []

# Earth's gravitational parameter, in km^3/s^2
MU = 398600.4418

# Approximate Earth equatorial radius, in km
EARTH_RADIUS = 6378.137


# STEP 4: Read every three-line satellite record

for i in range(0, len(lines) - 2):

    name = lines[i]
    line1 = lines[i + 1]
    line2 = lines[i + 2]

    # Check whether these are actually a valid TLE record.

    if not line1.startswith("1 ") or not line2.startswith("2 "):
        continue

    # Extract orbital information.

    satellite_id = line1[2:7]

    eccentricity = float(
        "0." + line2[26:33]
    )

    mean_motion = float(
        line2[52:63]
    )

    # Calculate approximate orbital period.

    period = 1440 / mean_motion

    # Estimate the semi-major axis using Kepler's third law.

    mean_motion_radians = (
        mean_motion * 2 * pi / 86400
    )

    semi_major_axis = (
        MU / mean_motion_radians**2
    ) ** (1 / 3)

    approximate_altitude = (
        semi_major_axis - EARTH_RADIUS
    )

    # Classify the orbital regime.

    if eccentricity > 0.25:
        orbit_type = "HEO candidate"

    elif approximate_altitude < 2000:
        orbit_type = "LEO"

    elif approximate_altitude < 35786:
        orbit_type = "MEO"

    elif abs(approximate_altitude - 35786) < 500:
        orbit_type = "GEO region"

    else:
        orbit_type = "High orbit"


    # STEP 5: Calculate the current satellite position.

    satellite = Satrec.twoline2rv(line1, line2)

    error, position, velocity = satellite.sgp4(jd, fr)

    if error != 0:
        print(f"Could not calculate {name}: {SGP4_ERRORS[error]}")
        continue

    x, y, z = position

    teme_position = CartesianRepresentation(
        x * u.km,
        y * u.km,
        z * u.km
    )

    teme = TEME(
        teme_position,
        obstime=obstime
    )

    itrs = teme.transform_to(
        ITRS(obstime=obstime)
    )

    location = itrs.earth_location
    geodetic = location.geodetic

    latitude = geodetic.lat.deg
    longitude = geodetic.lon.deg
    altitude = geodetic.height.to(u.km).value


    # STEP 6: Store the satellite information.

    satellites.append({
        "name": name,
        "catalogue_id": satellite_id,
        "orbit_type": orbit_type,
        "period_minutes": period,
        "eccentricity": eccentricity,
        "approximate_orbit_altitude_km": approximate_altitude,
        "latitude": latitude,
        "longitude": longitude,
        "current_altitude_km": altitude
    })


# STEP 7: Display the results.

print(f"\nTotal satellites processed: {len(satellites)}")

print("\n--- SATELLITE CATALOGUE ---")

for sat in satellites:

    print(f"\nName: {sat['name']}")
    print(f"Catalogue ID: {sat['catalogue_id']}")
    print(f"Orbit: {sat['orbit_type']}")
    print(f"Period: {sat['period_minutes']:.2f} minutes")
    print(f"Latitude: {sat['latitude']:.3f}°")
    print(f"Longitude: {sat['longitude']:.3f}°")
    print(f"Current altitude: {sat['current_altitude_km']:.2f} km")


# STEP 8: Save everything to CSV.

output_folder = Path("output")
output_folder.mkdir(exist_ok=True)

csv_path = output_folder / "satellite_catalogue.csv"

if satellites:

    with open(csv_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=satellites[0].keys()
        )

        writer.writeheader()
        writer.writerows(satellites)

    print(f"\nCatalogue saved to: {csv_path}")

else:
    print("\nNo valid satellites were processed.")
