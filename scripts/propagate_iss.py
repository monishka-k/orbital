
import urllib.request
from datetime import datetime, timezone
from math import sqrt

from sgp4.api import Satrec, jday, SGP4_ERRORS


#Download the latest ISS orbital data

url = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE"

with urllib.request.urlopen(url, timeout=15) as response:
    tle_data = response.read().decode("utf-8")

lines = tle_data.strip().splitlines()

name = lines[0]
line1 = lines[1]
line2 = lines[2]

print(f"Satellite: {name}")


#Create a satellite object from the TLE

satellite = Satrec.twoline2rv(line1, line2)


#Get the current UTC time

now = datetime.now(timezone.utc)

print(f"Calculation time: {now}")


# Convert the time into Julian date

jd, fr = jday(
    now.year,
    now.month,
    now.day,
    now.hour,
    now.minute,
    now.second + now.microsecond / 1_000_000
)


# Calculate the satellite's position and velocity

error, position, velocity = satellite.sgp4(jd, fr)


# Check whether the calculation succeeded

if error != 0:
    print("SGP4 calculation failed:")
    print(SGP4_ERRORS[error])

else:
    x, y, z = position
    vx, vy, vz = velocity

    distance = sqrt(x**2 + y**2 + z**2)
    speed = sqrt(vx**2 + vy**2 + vz**2)

    print("\n ORBITAL POSITION ")
    print(f"X: {x:.3f} km")
    print(f"Y: {y:.3f} km")
    print(f"Z: {z:.3f} km")

    print("\n ORBITAL VELOCITY ")
    print(f"VX: {vx:.5f} km/s")
    print(f"VY: {vy:.5f} km/s")
    print(f"VZ: {vz:.5f} km/s")

    print("\n SUMMARY ")
    print(f"Distance from Earth's centre: {distance:.3f} km")
    print(f"Orbital speed: {speed:.5f} km/s")
