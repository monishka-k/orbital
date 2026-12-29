from datetime import datetime, timezone
from types import SimpleNamespace

from orbital_engine import generate_multiple_ground_tracks
import orbital_engine.ground_track as ground_track_module


def make_records():
    return [
        SimpleNamespace(catalogue_id=25544),
        SimpleNamespace(catalogue_id=49044),
        SimpleNamespace(catalogue_id=48274),
    ]


def test_multiple_ground_tracks_returns_dictionary(monkeypatch):

    records = make_records()

    def fake_ground_track(record, start_time, duration_hours, interval_minutes):
        return [f"track_for_{record.catalogue_id}"]

    monkeypatch.setattr(
        ground_track_module,
        "generate_omm_ground_track",
        fake_ground_track
    )

    result = generate_multiple_ground_tracks(
        records,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert isinstance(result, dict)


def test_multiple_ground_tracks_contains_all_satellite_ids(monkeypatch):

    records = make_records()

    def fake_ground_track(record, start_time, duration_hours, interval_minutes):
        return [f"track_for_{record.catalogue_id}"]

    monkeypatch.setattr(
        ground_track_module,
        "generate_omm_ground_track",
        fake_ground_track
    )

    result = generate_multiple_ground_tracks(
        records,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert set(result.keys()) == {25544, 49044, 48274}


def test_each_satellite_gets_its_own_track(monkeypatch):

    records = make_records()

    def fake_ground_track(record, start_time, duration_hours, interval_minutes):
        return [f"track_for_{record.catalogue_id}"]

    monkeypatch.setattr(
        ground_track_module,
        "generate_omm_ground_track",
        fake_ground_track
    )

    result = generate_multiple_ground_tracks(
        records,
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert result[25544] == ["track_for_25544"]
    assert result[49044] == ["track_for_49044"]
    assert result[48274] == ["track_for_48274"]


def test_empty_satellite_list_returns_empty_dictionary():

    result = generate_multiple_ground_tracks(
        [],
        datetime(2026, 12, 29, tzinfo=timezone.utc)
    )

    assert result == {}