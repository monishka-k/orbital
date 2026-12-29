from datetime import datetime, timedelta, timezone

from orbital_engine.models import (
    GroundTrackPoint,
    SatelliteTrajectory
)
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

def generate_multiple_ground_tracks(
    records,
    start_time,
    duration_hours=3,
    interval_minutes=5
):

    tracks = {}

    for record in records:

        catalogue_id = record.catalogue_id

        track = generate_omm_ground_track(
            record,
            start_time,
            duration_hours,
            interval_minutes
        )

        tracks[catalogue_id] = track

    return tracks

def split_ground_track_at_dateline(points):

    if not points:
        return []

    segments = [[points[0]]]

    for previous, current in zip(points, points[1:]):

        longitude_difference = abs(
            current.longitude - previous.longitude
        )

        if longitude_difference > 180:
            segments.append([current])

        else:
            segments[-1].append(current)

    return segments

def generate_omm_trajectory(
    record,
    start_time,
    duration_hours=3,
    interval_minutes=5
):

    points = generate_omm_ground_track(
        record,
        start_time,
        duration_hours,
        interval_minutes
    )

    trajectory = SatelliteTrajectory(
        name=record.name,
        catalogue_id=record.catalogue_id,
        start_time=points[0].timestamp,
        end_time=points[-1].timestamp,
        points=points
    )

    return trajectory

def generate_multiple_omm_trajectories(
    records,
    start_time,
    duration_hours=3,
    interval_minutes=5
):

    tracks = generate_multiple_ground_tracks(
        records,
        start_time,
        duration_hours,
        interval_minutes
    )

    trajectories = {}

    for record in records:

        catalogue_id = record.catalogue_id

        trajectory = SatelliteTrajectory(
            name=record.name,
            catalogue_id=catalogue_id,
            start_time=tracks[catalogue_id][0].timestamp,
            end_time=tracks[catalogue_id][-1].timestamp,
            points=tracks[catalogue_id]
        )

        trajectories[catalogue_id] = trajectory

    return trajectories