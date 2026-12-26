import pytest

from orbital_engine.models import (
    SatelliteRecord,
    SatellitePosition
)


def test_satellite_record_creation():

    satellite = SatelliteRecord(
        name="ISS",
        catalogue_id=25544,
        line1="1 25544 example",
        line2="2 25544 example"
    )

    assert satellite.name == "ISS"
    assert satellite.catalogue_id == 25544


def test_satellite_position_creation():

    position = SatellitePosition(
        name="ISS",
        catalogue_id=25544,
        latitude=28.5,
        longitude=77.2,
        altitude_km=420.0,
        period_minutes=92.9
    )

    assert position.name == "ISS"
    assert -90 <= position.latitude <= 90
    assert -180 <= position.longitude <= 180
    assert position.altitude_km > 0
    assert position.period_minutes > 0

    


@pytest.mark.parametrize(
    "latitude",
    [-90, -45, 0, 45, 90]
)
def test_valid_latitudes(latitude):

    assert -90 <= latitude <= 90