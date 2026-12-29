from orbital_engine import split_ground_track_at_dateline
from orbital_engine.models import GroundTrackPoint


def make_point(longitude):

    return GroundTrackPoint(
        timestamp="2026-12-29T12:00:00+00:00",
        latitude=0.0,
        longitude=longitude,
        altitude_km=420.0
    )


def test_empty_ground_track_returns_empty_list():

    result = split_ground_track_at_dateline([])

    assert result == []


def test_normal_ground_track_stays_in_one_segment():

    points = [
        make_point(10),
        make_point(20),
        make_point(30)
    ]

    result = split_ground_track_at_dateline(points)

    assert len(result) == 1
    assert result[0] == points


def test_crossing_positive_to_negative_longitude_splits_track():

    points = [
        make_point(170),
        make_point(175),
        make_point(179),
        make_point(-179),
        make_point(-175)
    ]

    result = split_ground_track_at_dateline(points)

    assert len(result) == 2

    assert [p.longitude for p in result[0]] == [
        170, 175, 179
    ]

    assert [p.longitude for p in result[1]] == [
        -179, -175
    ]


def test_crossing_negative_to_positive_longitude_splits_track():

    points = [
        make_point(-170),
        make_point(-175),
        make_point(-179),
        make_point(179),
        make_point(175)
    ]

    result = split_ground_track_at_dateline(points)

    assert len(result) == 2

    assert [p.longitude for p in result[0]] == [
        -170, -175, -179
    ]

    assert [p.longitude for p in result[1]] == [
        179, 175
    ]


def test_multiple_crossings_create_multiple_segments():

    points = [
        make_point(170),
        make_point(179),
        make_point(-179),
        make_point(-170),
        make_point(179),
        make_point(-179)
    ]

    result = split_ground_track_at_dateline(points)

    assert len(result) == 4