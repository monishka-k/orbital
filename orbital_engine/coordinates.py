import astropy.units as u

from astropy.coordinates import (
    TEME,
    ITRS,
    CartesianRepresentation,
    EarthLocation
)

from astropy.time import Time


def teme_to_geodetic(position, epoch):

    x, y, z = position

    cartesian_position = CartesianRepresentation(
        x * u.km,
        y * u.km,
        z * u.km
    )

    teme_position = TEME(
        cartesian_position,
        obstime=epoch
    )

    itrs_position = teme_position.transform_to(
        ITRS(obstime=epoch)
    )

    location = EarthLocation.from_geocentric(
        itrs_position.x,
        itrs_position.y,
        itrs_position.z
    )

    geodetic = location.to_geodetic()

    latitude = geodetic.lat.to_value(u.deg)
    longitude = geodetic.lon.to_value(u.deg)
    altitude = geodetic.height.to_value(u.km)

    return latitude, longitude, altitude
    