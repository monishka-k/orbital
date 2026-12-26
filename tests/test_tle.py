import pytest

from orbital_engine.tle import parse_tle_data


VALID_TLE = """ISS (ZARYA)
1 25544U 98067A   24001.00000000  .00000000  00000-0  00000-0 0  9999
2 25544  51.6400 100.0000 0005000  20.0000  30.0000 15.50000000    00
"""


def test_parse_valid_tle():

    satellites = parse_tle_data(VALID_TLE)

    assert len(satellites) == 1
    assert satellites[0].name == "ISS (ZARYA)"
    assert satellites[0].catalogue_id == 25544


def test_parser_returns_a_list():

    satellites = parse_tle_data(VALID_TLE)

    assert isinstance(satellites, list)


def test_parser_rejects_invalid_tle():

    invalid_data = """ISS
This is not a valid first line
This is not a valid second line
"""

    with pytest.raises(ValueError):
        parse_tle_data(invalid_data)