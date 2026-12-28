from orbital_engine.models import OMMRecord
from orbital_engine.omm_propagation import (
    create_satrec_from_omm,
    calculate_omm_position_at_epoch
)
from orbital_engine.omm_propagation import (
    calculate_omm_geodetic_position
)
from orbital_engine.models import SatellitePosition


def sample_omm_record():

    fields = {
        "OBJECT_NAME": "ISS (ZARYA)",
        "OBJECT_ID": "1998-067A",
        "CENTER_NAME": "EARTH",
        "REF_FRAME": "TEME",
        "TIME_SYSTEM": "UTC",
        "MEAN_ELEMENT_THEORY": "SGP4",
        "CLASSIFICATION_TYPE": "U",
        "NORAD_CAT_ID": "25544",
        "ELEMENT_SET_NO": "999",
        "REV_AT_EPOCH": "20248",
        "EPOCH": "2019-12-09T16:38:29.363423",
        "MEAN_MOTION": "15.50103472",
        "ECCENTRICITY": "0.0007417",
        "INCLINATION": "51.6439",
        "RA_OF_ASC_NODE": "211.2001",
        "ARG_OF_PERICENTER": "17.6667",
        "MEAN_ANOMALY": "85.6398",
        "BSTAR": "0.000038792",
        "MEAN_MOTION_DOT": "0.00001764",
        "MEAN_MOTION_DDOT": "0.0",
        "EPHEMERIS_TYPE": "0"
    }

    return OMMRecord(
        name="ISS (ZARYA)",
        catalogue_id=25544,
        epoch=fields["EPOCH"],
        mean_motion=float(fields["MEAN_MOTION"]),
        eccentricity=float(fields["ECCENTRICITY"]),
        inclination=float(fields["INCLINATION"]),
        raan=float(fields["RA_OF_ASC_NODE"]),
        argument_of_pericenter=float(fields["ARG_OF_PERICENTER"]),
        mean_anomaly=float(fields["MEAN_ANOMALY"]),
        bstar=float(fields["BSTAR"]),
        raw_fields=fields
    )


def test_create_satrec_from_omm():

    record = sample_omm_record()

    satellite = create_satrec_from_omm(record)

    assert satellite.satnum == 25544


def test_calculate_omm_position_at_epoch():

    record = sample_omm_record()

    position, velocity = calculate_omm_position_at_epoch(record)

    assert len(position) == 3
    assert len(velocity) == 3

    assert all(isinstance(value, float) for value in position)
    assert all(isinstance(value, float) for value in velocity)

def test_calculate_omm_geodetic_position_returns_satellite_position():

    record = sample_omm_record()

    result = calculate_omm_geodetic_position(record)

    assert isinstance(result, SatellitePosition)


def test_calculate_omm_geodetic_position_has_valid_coordinates():

    record = sample_omm_record()

    result = calculate_omm_geodetic_position(record)

    assert -90 <= result.latitude <= 90
    assert -180 <= result.longitude <= 180
    assert result.altitude_km > 0


def test_calculate_omm_geodetic_position_has_correct_identity():

    record = sample_omm_record()

    result = calculate_omm_geodetic_position(record)

    assert result.name == record.name
    assert result.catalogue_id == record.catalogue_id