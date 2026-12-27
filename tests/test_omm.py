import pytest

from orbital_engine.omm import parse_omm_csv
from orbital_engine.models import OMMRecord
from orbital_engine.catalogue import SatelliteCatalogue


SAMPLE_CSV = """OBJECT_NAME,OBJECT_ID,EPOCH,MEAN_MOTION,ECCENTRICITY,INCLINATION,RA_OF_ASC_NODE,ARG_OF_PERICENTER,MEAN_ANOMALY,NORAD_CAT_ID,BSTAR
ISS (ZARYA),1998-067A,2026-12-26T00:00:00,15.49,0.0004,51.63,288.58,205.00,155.07,25544,0.0001
TEST SATELLITE,2026-001A,2026-12-26T00:00:00,14.20,0.001,45.0,120.0,90.0,180.0,100001,0.0002
"""


def test_parse_omm_csv_returns_records():

    satellites = parse_omm_csv(SAMPLE_CSV)

    assert len(satellites) == 2


def test_parse_omm_csv_creates_omm_record():

    satellites = parse_omm_csv(SAMPLE_CSV)

    satellite = satellites[0]

    assert isinstance(satellite, OMMRecord)
    assert satellite.name == "ISS (ZARYA)"
    assert satellite.catalogue_id == 25544


def test_parse_omm_csv_supports_six_digit_ids():

    satellites = parse_omm_csv(SAMPLE_CSV)

    satellite = satellites[1]

    assert satellite.catalogue_id == 100001


def test_omm_records_work_with_catalogue():

    satellites = parse_omm_csv(SAMPLE_CSV)

    catalogue = SatelliteCatalogue(satellites)

    result = catalogue.find_by_catalogue_id(100001)

    assert result.name == "TEST SATELLITE"


def test_parse_omm_csv_rejects_missing_headers():

    bad_csv = "OBJECT_NAME,NORAD_CAT_ID\nISS,25544"

    with pytest.raises(ValueError):
        parse_omm_csv(bad_csv)
        