
import pytest

from orbital_engine.models import SatelliteRecord
from orbital_engine.catalogue import SatelliteCatalogue


@pytest.fixture
def sample_satellites():

    return [
        SatelliteRecord(
            name="ISS (ZARYA)",
            catalogue_id=25544,
            line1="1 25544 example",
            line2="2 25544 example"
        ),

        SatelliteRecord(
            name="STARLINK-1000",
            catalogue_id=48274,
            line1="1 48274 example",
            line2="2 48274 example"
        ),

        SatelliteRecord(
            name="GPS BIIR-2",
            catalogue_id=24876,
            line1="1 24876 example",
            line2="2 24876 example"
        )
    ]


def test_catalogue_returns_all_satellites(sample_satellites):

    catalogue = SatelliteCatalogue(sample_satellites)

    assert len(catalogue.all()) == 3


def test_find_satellite_by_id(sample_satellites):

    catalogue = SatelliteCatalogue(sample_satellites)

    satellite = catalogue.find_by_catalogue_id(25544)

    assert satellite.name == "ISS (ZARYA)"


def test_missing_catalogue_id_returns_none(sample_satellites):

    catalogue = SatelliteCatalogue(sample_satellites)

    satellite = catalogue.find_by_catalogue_id(99999)

    assert satellite is None


def test_search_by_name(sample_satellites):

    catalogue = SatelliteCatalogue(sample_satellites)

    results = catalogue.search_by_name("iss")

    assert len(results) == 1
    assert results[0].name == "ISS (ZARYA)"


def test_search_is_case_insensitive(sample_satellites):

    catalogue = SatelliteCatalogue(sample_satellites)

    results = catalogue.search_by_name("starlink")

    assert len(results) == 1


def test_duplicate_catalogue_ids_are_rejected(sample_satellites):

    duplicate = SatelliteRecord(
        name="ANOTHER SATELLITE",
        catalogue_id=25544,
        line1="1 25544 example",
        line2="2 25544 example"
    )

    satellites = sample_satellites + [duplicate]

    with pytest.raises(ValueError):
        SatelliteCatalogue(satellites)

