from types import SimpleNamespace

from fastapi.testclient import TestClient

import api.main as api_module


client = TestClient(api_module.app)


def make_record():

    return SimpleNamespace(
        name="ISS (ZARYA)",
        catalogue_id=25544,
        epoch="2026-12-30T00:00:00",
        mean_motion=15.5,
        eccentricity=0.0005,
        inclination=51.6
    )


class FakeCatalogue:

    def __init__(self, satellites):

        self.satellites = satellites

    def all(self):

        return list(self.satellites)

    def find_by_catalogue_id(self, catalogue_id):

        for satellite in self.satellites:

            if satellite.catalogue_id == catalogue_id:

                return satellite

        return None


def install_fake_catalogue(monkeypatch):

    catalogue = FakeCatalogue([make_record()])

    monkeypatch.setattr(
        api_module,
        "get_catalogue",
        lambda: catalogue
    )

    return catalogue


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_satellites_endpoint(monkeypatch):

    install_fake_catalogue(monkeypatch)

    response = client.get("/satellites")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["name"] == "ISS (ZARYA)"


def test_get_individual_satellite(monkeypatch):

    install_fake_catalogue(monkeypatch)

    response = client.get("/satellites/25544")

    assert response.status_code == 200
    assert response.json()["catalogue_id"] == 25544


def test_missing_satellite(monkeypatch):

    install_fake_catalogue(monkeypatch)

    response = client.get("/satellites/999999999")

    assert response.status_code == 404


def test_get_satellite_position(monkeypatch):

    install_fake_catalogue(monkeypatch)

    fake_position = SimpleNamespace(
        name="ISS (ZARYA)",
        catalogue_id=25544,
        latitude=28.5,
        longitude=77.2,
        altitude_km=420.0,
        period_minutes=92.9
    )

    monkeypatch.setattr(
        api_module,
        "calculate_omm_position_at_time",
        lambda satellite, current_time: fake_position
    )

    response = client.get(
        "/satellites/25544/position"
    )

    assert response.status_code == 200
    assert response.json()["catalogue_id"] == 25544


def test_get_satellite_trajectory(monkeypatch):

    install_fake_catalogue(monkeypatch)

    fake_trajectory = SimpleNamespace(
        name="ISS (ZARYA)",
        catalogue_id=25544,
        start_time="2026-12-30T10:00:00+00:00",
        end_time="2026-12-30T11:00:00+00:00",
        points=[
            SimpleNamespace(
                timestamp="2026-12-30T10:00:00+00:00",
                latitude=28.5,
                longitude=77.2,
                altitude_km=420.0
            )
        ]
    )

    monkeypatch.setattr(
        api_module,
        "generate_omm_trajectory",
        lambda *args: fake_trajectory
    )

    response = client.get(
        "/satellites/25544/trajectory"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["catalogue_id"] == 25544
    assert len(data["points"]) == 1
    