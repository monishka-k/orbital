from datetime import datetime, timezone

from orbital_engine.ground_track import generate_omm_ground_track
from orbital_engine.models import GroundTrackPoint

from tests.test_omm_propagation import sample_omm_record


def test_generate_omm_ground_track_returns_points():

    record = sample_omm_record()

    start_time = datetime.now(timezone.utc)

    points = generate_omm_ground_track(
        record,
        start_time,
        duration_hours=1,
        interval_minutes=5
    )

    assert len(points) == 13


def test_ground_track_points_have_valid_coordinates():

    record = sample_omm_record()

    points = generate_omm_ground_track(
        record,
        datetime.now(timezone.utc),
        duration_hours=1,
        interval_minutes=5
    )

    for point in points:

        assert isinstance(point, GroundTrackPoint)

        assert -90 <= point.latitude <= 90
        assert -180 <= point.longitude <= 180
        assert point.altitude_km > 0


def test_ground_track_timestamps_are_ordered():

    record = sample_omm_record()

    points = generate_omm_ground_track(
        record,
        datetime.now(timezone.utc),
        duration_hours=1,
        interval_minutes=5
    )

    timestamps = [
        point.timestamp
        for point in points
    ]

    assert timestamps == sorted(timestamps)