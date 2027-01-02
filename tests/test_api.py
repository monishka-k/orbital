
from types import SimpleNamespace

from fastapi.testclient import TestClient

import api.main as api_module
import pytest
import api.auth as auth_module

client = TestClient(api_module.app)


# --------------------------------------------------
# TEST DATA
# --------------------------------------------------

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
        lambda force_refresh=False: catalogue
    )

    return catalogue


# --------------------------------------------------
# BASIC API TESTS
# --------------------------------------------------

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


# --------------------------------------------------
# POSITION TEST
# --------------------------------------------------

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


# --------------------------------------------------
# TRAJECTORY TEST
# --------------------------------------------------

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
    print("ACTUAL RESPONSE:", response.json())

    assert response.status_code == 200

    data = response.json()

    assert data["catalogue_id"] == 25544
    assert len(data["points"]) == 1


# --------------------------------------------------
# CACHING TESTS
# --------------------------------------------------

def test_catalogue_is_cached(monkeypatch):

    calls = []

    fake_record = make_record()

    def fake_fetch(group):

        calls.append(group)

        return [fake_record]

    monkeypatch.setattr(
        api_module,
        "fetch_omm_group",
        fake_fetch
    )

    api_module._catalogue = None
    api_module._catalogue_last_updated = 0

    first = api_module.get_catalogue()
    second = api_module.get_catalogue()

    assert first is second
    assert len(calls) == 1
    assert calls[0] == "STATIONS"


def test_force_refresh_fetches_new_data(monkeypatch):

    calls = []

    fake_record = make_record()

    def fake_fetch(group):

        calls.append(group)

        return [fake_record]

    monkeypatch.setattr(
        api_module,
        "fetch_omm_group",
        fake_fetch
    )

    api_module._catalogue = None
    api_module._catalogue_last_updated = 0

    api_module.get_catalogue()

    api_module.get_catalogue(force_refresh=True)

    assert len(calls) == 2


# --------------------------------------------------
# MANUAL REFRESH TEST
# --------------------------------------------------

def test_refresh_endpoint(monkeypatch):

    fake_catalogue = FakeCatalogue([make_record()])

    refresh_calls = []

    def fake_get_catalogue(force_refresh=False):

        refresh_calls.append(force_refresh)

        return fake_catalogue

    monkeypatch.setattr(
        api_module,
        "get_catalogue",
        fake_get_catalogue
    )

    response = client.post("/satellites/refresh")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "refreshed"
    assert data["satellite_count"] == 1

    assert refresh_calls == [True]

@pytest.fixture
def auth_database(monkeypatch, tmp_path):

    test_database = tmp_path / "test_users.db"

    monkeypatch.setattr(
        auth_module,
        "DB_PATH",
        test_database
    )

    auth_module.init_auth_db()

def test_user_registration(auth_database):

    response = client.post(
        "/auth/register",
        json={
            "username": "test_user",
            "password": "securepassword123"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "test_user"

def test_duplicate_registration(auth_database):

    user_data = {
        "username": "test_user",
        "password": "securepassword123"
    }

    client.post("/auth/register", json=user_data)

    response = client.post(
        "/auth/register",
        json=user_data
    )

    assert response.status_code == 409

def test_login(auth_database):

    client.post(
        "/auth/register",
        json={
            "username": "test_user",
            "password": "securepassword123"
        }
    )

    response = client.post(
        "/auth/token",
        data={
            "username": "test_user",
            "password": "securepassword123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_with_wrong_password(auth_database):

    client.post(
        "/auth/register",
        json={
            "username": "test_user",
            "password": "securepassword123"
        }
    )

    response = client.post(
        "/auth/token",
        data={
            "username": "test_user",
            "password": "wrongpassword123"
        }
    )

    assert response.status_code == 401

def test_protected_endpoint_without_token(auth_database):

    response = client.get("/users/me")

    assert response.status_code == 401

def test_protected_endpoint_with_token(auth_database):

    client.post(
        "/auth/register",
        json={
            "username": "test_user",
            "password": "securepassword123"
        }
    )

    login_response = client.post(
        "/auth/token",
        data={
            "username": "test_user",
            "password": "securepassword123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/users/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["username"] == "test_user"