
import urllib.request
import csv

from datetime import datetime, timedelta, timezone
from pathlib import Path

import matplotlib.pyplot as plt

from sgp4.api import Satrec, SGP4_ERRORS

from astropy import units as u
from astropy.time import Time
from astropy.coordinates import TEME, ITRS, CartesianRepresentation


# STEP 1: Download the latest ISS orbital data

url = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE"

with urllib.request.urlopen(url, timeout=15) as response:
    tle_data = response.read().decode("utf-8")

lines = tle_data.strip().splitlines()

if len(lines) < 3:
    raise ValueError("The downloaded TLE data is incomplete.")

name = lines[0]
line1 = lines[1]
line2 = lines[2]

satellite = Satrec.twoline2rv(line1, line2)

print(f"Satellite: {name}")


# STEP 2: Set our simulation parameters

start_time = datetime.now(timezone.utc)

duration_hours = 3
interval_minutes = 5

number_of_steps = duration_hours * 60 // interval_minutes

print(f"Starting at: {start_time}")
print(f"Sampling every {interval_minutes} minutes")


# STEP 3: Prepare lists to store coordinates

latitudes = []
longitudes = []
timestamps = []


# STEP 4: Calculate the satellite position at each time

for step in range(number_of_steps + 1):

    sample_time = start_time + timedelta(
        minutes=step * interval_minutes
    )

    obstime = Time(sample_time)

    jd = float(obstime.jd1)
    fr = float(obstime.jd2)

    error, position, velocity = satellite.sgp4(jd, fr)

    if error != 0:
        raise RuntimeError(SGP4_ERRORS[error])

    # Convert the SGP4 position into a TEME coordinate.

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

    # Convert TEME into Earth-fixed ITRS coordinates.

    itrs = teme.transform_to(
        ITRS(obstime=obstime)
    )

    # Extract latitude and longitude.

    location = itrs.earth_location
    geodetic = location.geodetic

    latitude = geodetic.lat.deg
    longitude = geodetic.lon.deg

    latitudes.append(latitude)
    longitudes.append(longitude)
    timestamps.append(sample_time)

    print(
        f"Step {step:02d}: "
        f"Lat {latitude:8.3f}°, "
        f"Lon {longitude:8.3f}°"
    )


# STEP 5: Save the coordinates into a CSV file

output_folder = Path("output")
output_folder.mkdir(exist_ok=True)

csv_path = output_folder / "iss_ground_track.csv"

with open(csv_path, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow([
        "timestamp_utc",
        "latitude",
        "longitude"
    ])

    for timestamp, latitude, longitude in zip(
        timestamps, latitudes, longitudes
    ):

        writer.writerow([
            timestamp.isoformat(),
            latitude,
            longitude
        ])

print(f"\nCoordinates saved to {csv_path}")


# STEP 6: Plot the ground track

plt.figure(figsize=(13, 6))

# Split the line when it crosses the 180° longitude boundary.
# This prevents a false line across the entire graph.

segment_start = 0

for i in range(1, len(longitudes)):

    if abs(longitudes[i] - longitudes[i - 1]) > 180:

        plt.plot(
            longitudes[segment_start:i],
            latitudes[segment_start:i],
            marker="o",
            markersize=3
        )

        segment_start = i

# Draw the final segment.

plt.plot(
    longitudes[segment_start:],
    latitudes[segment_start:],
    marker="o",
    markersize=3,
    label="ISS ground track"
)

# Mark the starting and ending positions.

plt.scatter(
    longitudes[0],
    latitudes[0],
    color="green",
    s=90,
    label="Start",
    zorder=5
)

plt.scatter(
    longitudes[-1],
    latitudes[-1],
    color="red",
    s=90,
    label="End",
    zorder=5
)

plt.title("ISS Ground Track — Next 3 Hours")
plt.xlabel("Longitude (degrees)")
plt.ylabel("Latitude (degrees)")

plt.xlim(-180, 180)
plt.ylim(-90, 90)

plt.xticks(range(-180, 181, 30))
plt.yticks(range(-90, 91, 15))

plt.grid(True, alpha=0.3)
plt.legend()

plt.tight_layout()

plot_path = output_folder / "iss_ground_track.png"

plt.savefig(plot_path, dpi=150)
plt.show()

print(f"Ground track saved to {plot_path}")
