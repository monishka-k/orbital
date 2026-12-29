from datetime import datetime, timezone
from types import SimpleNamespace

from orbital_engine import (
    SatelliteTrajectory,
    generate_omm_trajectory,
    generate_multiple_omm_trajectories
)

import orbital_engine.ground_track as ground_track_module


def make_record(catalogue_id, name):

    return SimpleNamespace(
        catalogue_id=catalogue_id,
        name=name
    )


def make_fake_points(record):

    from orbital_engine.models import GroundTrackPoint

    return [
        GroundTrackPoint(
            timestamp="2026-12-29T12:00:00+00:00",
            latitude=20.0,
            longitude=70.0,
            altitude_km=420.0
        ),
        GroundTrackPoint(
            timestamp="2026-12-29T12:05:00+00:00",
            latitude=21.0,
            longitude=71.0,
            altitude_km=421.0
        )
    ]


def test_satellite_trajectory_model():

    record = make_record(25544, "ISS (ZARYA)")
    points = make_fake_points(record)

    trajectory = SatelliteTrajectory(
        name=record.name,
        catalogue_id=record.catalogue_id,
        start_time=points[0].timestamp,
        end_time=points[-1].timestamp,
        points=points
    )

    assert trajectory.name == "ISS (ZARYA)"
    assert trajectory.catalogue_id == 25544
    assert len(trajectory.points) == 2


def test_generate_omm_trajectory_returns_trajectory(monkeypatch):

    record = make_record(25544, "ISS (ZARYA)")
    points = make_fake_points(record)

    monkeypatch.setattr(
        ground_track_module,
        "generate_omm_ground_track",
        lambda *args, **kwargs: points
    )

    trajectory = generate_omm_trajectory(
        record,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert isinstance(trajectory, SatelliteTrajectory)


def test_trajectory_contains_correct_satellite_identity(monkeypatch):

    record = make_record(25544, "ISS (ZARYA)")
    points = make_fake_points(record)

    monkeypatch.setattr(
        ground_track_module,
        "generate_omm_ground_track",
        lambda *args, **kwargs: points
    )

    trajectory = generate_omm_trajectory(
        record,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert trajectory.name == record.name
    assert trajectory.catalogue_id == record.catalogue_id


def test_trajectory_has_correct_time_boundaries(monkeypatch):

    record = make_record(25544, "ISS (ZARYA)")
    points = make_fake_points(record)

    monkeypatch.setattr(
        ground_track_module,
        "generate_omm_ground_track",
        lambda *args, **kwargs: points
    )

    trajectory = generate_omm_trajectory(
        record,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert trajectory.start_time == points[0].timestamp
    assert trajectory.end_time == points[-1].timestamp


def test_multiple_trajectories_returns_all_satellites(monkeypatch):

    records = [
        make_record(25544, "ISS (ZARYA)"),
        make_record(49044, "ISS (NAUKA)")
    ]

    def fake_multiple_tracks(records, *args, **kwargs):
        return {
            record.catalogue_id: make_fake_points(record)
            for record in records
        }

    monkeypatch.setattr(
        ground_track_module,
        "generate_multiple_ground_tracks",
        fake_multiple_tracks
    )

    result = generate_multiple_omm_trajectories(
        records,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert set(result.keys()) == {25544, 49044}
    assert isinstance(result[25544], SatelliteTrajectory)
    assert isinstance(result[49044], SatelliteTrajectory)


def test_multiple_trajectories_preserve_satellite_identity(monkeypatch):

    records = [
        make_record(25544, "ISS (ZARYA)"),
        make_record(49044, "ISS (NAUKA)")
    ]

    def fake_multiple_tracks(records, *args, **kwargs):
        return {
            record.catalogue_id: make_fake_points(record)
            for record in records
        }

    monkeypatch.setattr(
        ground_track_module,
        "generate_multiple_ground_tracks",
        fake_multiple_tracks
    )

    result = generate_multiple_omm_trajectories(
        records,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert result[25544].name == "ISS (ZARYA)"
    assert result[49044].name == "ISS (NAUKA)"