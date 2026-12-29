from datetime import datetime, timedelta, timezone

from orbital_engine.models import GroundTrackPoint
from orbital_engine.omm_propagation import (
    calculate_omm_position_at_time
)


def generate_omm_ground_track(
    record,
    start_time,
    duration_hours=3,
    interval_minutes=5
):

    if start_time.tzinfo is None:
        raise ValueError("Start time must be timezone-aware")

    if duration_hours <= 0:
        raise ValueError("Duration must be positive")

    if interval_minutes <= 0:
        raise ValueError("Interval must be positive")

    start_time = start_time.astimezone(timezone.utc)

    number_of_steps = (
        duration_hours * 60 // interval_minutes
    )

    points = []

    for step in range(number_of_steps + 1):

        sample_time = start_time + timedelta(
            minutes=step * interval_minutes
        )

        position = calculate_omm_position_at_time(
            record,
            sample_time
        )

        point = GroundTrackPoint(
            timestamp=sample_time.isoformat(),
            latitude=position.latitude,
            longitude=position.longitude,
            altitude_km=position.altitude_km
        )

        points.append(point)

    return points