from astropy.time import Time

from orbital_engine.models import SatellitePosition
from orbital_engine.coordinates import teme_to_geodetic
from sgp4.api import Satrec
from sgp4 import omm
from datetime import datetime, timezone


def create_satrec_from_omm(record):

    satellite = Satrec()

    omm.initialize(
        satellite,
        record.raw_fields
    )

    return satellite

def calculate_omm_position_at_epoch(record):

    satellite = create_satrec_from_omm(record)

    error, position, velocity = satellite.sgp4(
        satellite.jdsatepoch,
        satellite.jdsatepochF
    )

    if error != 0:
        raise RuntimeError(
            f"SGP4 propagation failed with error code: {error}"
        )

    return position, velocity

def calculate_omm_geodetic_position(record):

    satellite = create_satrec_from_omm(record)

    epoch = Time(
        satellite.jdsatepoch,
        satellite.jdsatepochF,
        format="jd",
        scale="utc"
    )

    error, position, velocity = satellite.sgp4(
        satellite.jdsatepoch,
        satellite.jdsatepochF
    )

    if error != 0:
        raise RuntimeError(
            f"SGP4 propagation failed with error code: {error}"
        )

    latitude, longitude, altitude = teme_to_geodetic(
        position,
        epoch
    )

    period_minutes = 1440 / record.mean_motion

    return SatellitePosition(
        name=record.name,
        catalogue_id=record.catalogue_id,
        latitude=latitude,
        longitude=longitude,
        altitude_km=altitude,
        period_minutes=period_minutes
    )
def calculate_omm_position_at_time(record, sample_time):

    # Ensure the timestamp is in UTC.

    if sample_time.tzinfo is None:
        raise ValueError("Timestamp must be timezone-aware")

    sample_time = sample_time.astimezone(timezone.utc)

    # Convert the requested time into an Astropy Time object.

    obstime = Time(sample_time)

    # Create the SGP4 satellite object.

    satellite = create_satrec_from_omm(record)

    # Calculate position at the requested timestamp.

    error, position, velocity = satellite.sgp4(
        float(obstime.jd1),
        float(obstime.jd2)
    )

    if error != 0:
        raise RuntimeError(
            f"SGP4 propagation failed with error code: {error}"
        )

    # Convert TEME position into geographic coordinates.

    latitude, longitude, altitude = teme_to_geodetic(
        position,
        obstime
    )

    # Calculate orbital period.

    period_minutes = 1440 / record.mean_motion

    # Return a structured result.

    return SatellitePosition(
        name=record.name,
        catalogue_id=record.catalogue_id,
        latitude=latitude,
        longitude=longitude,
        altitude_km=altitude,
        period_minutes=period_minutes
    )