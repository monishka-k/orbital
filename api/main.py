import time

from fastapi import (
    FastAPI,
    HTTPException,
    Query,
    Depends
)

from datetime import datetime, timezone

from pydantic import BaseModel, Field

from fastapi.security import OAuth2PasswordRequestForm

from api.auth import (
    init_auth_db,
    create_user,
    authenticate_user,
    create_access_token,
    get_current_user
)

from orbital_engine.catalogue import SatelliteCatalogue
from orbital_engine.omm import fetch_omm_group
from orbital_engine.omm_propagation import (
    calculate_omm_position_at_time
)
from orbital_engine.ground_track import (
    generate_omm_trajectory
)


app = FastAPI(
    title="ORBITAL API",
    description="API for exploring satellites orbiting Earth.",
    version="1.0.0"
)
init_auth_db()

class UserRegister(BaseModel):

    username: str = Field(
        min_length=3,
        max_length=30
    )

    password: str = Field(
        min_length=8
    )


# Cache the satellite catalogue in memory.
_catalogue = None
_catalogue_last_updated = 0

CACHE_DURATION = 900


def get_catalogue(force_refresh=False):
    global _catalogue
    global _catalogue_last_updated

    current_time = time.monotonic()

    cache_is_valid = (
        _catalogue is not None
        and current_time - _catalogue_last_updated < CACHE_DURATION
    )

    if cache_is_valid and not force_refresh:
        return _catalogue

    try:
        satellites = fetch_omm_group("STATIONS")

        new_catalogue = SatelliteCatalogue(satellites)

        _catalogue = new_catalogue
        _catalogue_last_updated = current_time

        return _catalogue

    except Exception as error:

        if _catalogue is not None:
            return _catalogue

        raise HTTPException(
            status_code=503,
            detail=f"Satellite data source unavailable: {error}"
        )

def find_satellite(catalogue_id):

    catalogue = get_catalogue()

    satellite = catalogue.find_by_catalogue_id(catalogue_id)

    if satellite is None:

        raise HTTPException(
            status_code=404,
            detail="Satellite not found"
        )

    return satellite


def satellite_to_dict(satellite):

    return {
        "name": satellite.name,
        "catalogue_id": satellite.catalogue_id,
        "epoch": satellite.epoch,
        "mean_motion": satellite.mean_motion,
        "eccentricity": satellite.eccentricity,
        "inclination": satellite.inclination
    }


def position_to_dict(position):

    return {
        "name": position.name,
        "catalogue_id": position.catalogue_id,
        "latitude": position.latitude,
        "longitude": position.longitude,
        "altitude_km": position.altitude_km,
        "period_minutes": position.period_minutes
    }


@app.get("/")
def root():

    return {
        "message": "Welcome to ORBITAL API",
        "status": "running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }


@app.get("/satellites")
def get_satellites():

    catalogue = get_catalogue()

    satellites = catalogue.all()

    return [
        satellite_to_dict(satellite)
        for satellite in satellites
    ]


@app.get("/satellites/{catalogue_id}")
def get_satellite(catalogue_id: int):

    satellite = find_satellite(catalogue_id)

    return satellite_to_dict(satellite)


@app.get("/satellites/{catalogue_id}/position")
def get_satellite_position(catalogue_id: int):

    satellite = find_satellite(catalogue_id)

    current_time = datetime.now(timezone.utc)
    try:
        position = calculate_omm_position_at_time(
            satellite,
            current_time
        )
    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Could not calculate satellite position: {error}"
        )

    return position_to_dict(position)


@app.get("/satellites/{catalogue_id}/trajectory")
def get_satellite_trajectory(
    catalogue_id: int,
    duration_hours: int = Query(default=3, gt=0, le=24),
    interval_minutes: int = Query(default=5, gt=0, le=60)
):

    satellite = find_satellite(catalogue_id)

    start_time = datetime.now(timezone.utc)

    try:
        trajectory = generate_omm_trajectory(
            satellite,
            start_time,
            duration_hours,
            interval_minutes
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Could not generate satellite trajectory: {error}"
        )

    return {
        "name": trajectory.name,
        "catalogue_id": trajectory.catalogue_id,
        "start_time": trajectory.start_time,
        "end_time": trajectory.end_time,
        "points": [
            {
                "timestamp": point.timestamp,
                "latitude": point.latitude,
                "longitude": point.longitude,
                "altitude_km": point.altitude_km
            }
            for point in trajectory.points
        ]
    }

@app.post("/satellites/refresh")
def refresh_satellite_catalogue():

    catalogue = get_catalogue(force_refresh=True)

    return {
        "status": "refreshed",
        "satellite_count": len(catalogue.all())
    }

@app.post("/auth/register", status_code=201)
def register(user: UserRegister):

    try:
        new_user = create_user(
            user.username,
            user.password
        )

    except ValueError:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    return {
        "message": "User registered successfully",
        "username": new_user["username"]
    }

@app.post("/auth/token")
def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):

    user = authenticate_user(
        form_data.username,
        form_data.password
    )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        user["username"]
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/users/me")
def read_current_user(
    current_user: dict = Depends(get_current_user)
):

    return {
        "id": current_user["id"],
        "username": current_user["username"]
    }