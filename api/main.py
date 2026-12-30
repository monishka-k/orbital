from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Query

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


# Cache the satellite catalogue in memory.
_catalogue = None


def get_catalogue():

    global _catalogue

    if _catalogue is None:

        satellites = fetch_omm_group("STATIONS")

        _catalogue = SatelliteCatalogue(satellites)

    return _catalogue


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

    position = calculate_omm_position_at_time(
        satellite,
        current_time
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

    trajectory = generate_omm_trajectory(
        satellite,
        start_time,
        duration_hours,
        interval_minutes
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