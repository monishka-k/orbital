from datetime import datetime, timezone

from sgp4.api import Satrec, SGP4_ERRORS

from astropy import units as u
from astropy.time import Time

from astropy.coordinates import (
    TEME,
    ITRS,
    CartesianRepresentation
)

from orbital_engine.models import SatellitePosition


def calculate_position(record):

    # Get current UTC time.

    now = datetime.now(timezone.utc)
    obstime = Time(now)

    # Convert the TLE into a satellite object.

    satellite = Satrec.twoline2rv(
        record.line1,
        record.line2
    )

    # Calculate its position.

    error, position, velocity = satellite.sgp4(
        float(obstime.jd1),
        float(obstime.jd2)
    )

    if error != 0:
        raise ValueError(SGP4_ERRORS[error])

    # Convert TEME coordinates into ITRS.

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

    # Extract geographical coordinates.

    geodetic = itrs.earth_location.geodetic

    # Calculate orbital period.

    mean_motion = float(record.line2[52:63])

    period_minutes = 1440 / mean_motion

    # Return a structured result.

    return SatellitePosition(
        name=record.name,
        catalogue_id=record.catalogue_id,
        latitude=geodetic.lat.deg,
        longitude=geodetic.lon.deg,
        altitude_km=geodetic.height.to(u.km).value,
        period_minutes=period_minutes
    )