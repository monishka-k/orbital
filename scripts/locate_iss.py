
import urllib.request
from datetime import datetime, timezone

from sgp4.api import Satrec, SGP4_ERRORS

from astropy import units as u
from astropy.time import Time
from astropy.coordinates import TEME, ITRS, CartesianRepresentation


# STEP 1: Download the latest ISS TLE

url = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE"

with urllib.request.urlopen(url, timeout=15) as response:
    tle_data = response.read().decode("utf-8")

lines = tle_data.strip().splitlines()

name = lines[0]
line1 = lines[1]
line2 = lines[2]

print(f"Satellite: {name}")


# STEP 2: Create the satellite object

satellite = Satrec.twoline2rv(line1, line2)


# STEP 3: Get the current time in UTC

now = datetime.now(timezone.utc)
obstime = Time(now)

print(f"Calculation time: {now}")


# STEP 4: Calculate the satellite's position using SGP4

jd = float(obstime.jd1)
fr = float(obstime.jd2)

error, position, velocity = satellite.sgp4(jd, fr)

if error != 0:
    print("SGP4 calculation failed:")
    print(SGP4_ERRORS[error])

else:

    # STEP 5: Create a TEME coordinate object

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


    # STEP 6: Transform TEME into Earth-fixed ITRS

    itrs = teme.transform_to(
        ITRS(obstime=obstime)
    )


    # STEP 7: Get geodetic coordinates

    location = itrs.earth_location
    geodetic = location.geodetic

    latitude = geodetic.lat.deg
    longitude = geodetic.lon.deg
    altitude = geodetic.height.to(u.km).value


    # STEP 8: Display the result

    print("\n--- ISS LOCATION ---")

    print(f"Latitude:  {latitude:.5f} degrees")
    print(f"Longitude: {longitude:.5f} degrees")
    print(f"Altitude:  {altitude:.3f} km")

    print("\n--- LOCATION SUMMARY ---")

    if longitude < 0:
        direction = "West"
    else:
        direction = "East"

    print(f"The ISS is above {abs(longitude):.3f} degrees {direction}.")
    print(f"Its latitude is {latitude:.3f} degrees.")

