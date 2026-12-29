from dataclasses import dataclass


@dataclass
class SatelliteRecord:
    name: str
    catalogue_id: str
    line1: str
    line2: str


@dataclass
class SatellitePosition:
    name: str
    catalogue_id: str
    latitude: float
    longitude: float
    altitude_km: float
    period_minutes: float

@dataclass
class OMMRecord:
    name: str
    catalogue_id: int
    epoch: str

    mean_motion: float
    eccentricity: float
    inclination: float

    raan: float
    argument_of_pericenter: float
    mean_anomaly: float

    bstar: float
    raw_fields: dict

@dataclass
class GroundTrackPoint:

    timestamp: str
    latitude: float
    longitude: float
    altitude_km: float

@dataclass
class SatelliteTrajectory:

    name: str
    catalogue_id: int
    start_time: str
    end_time: str
    points: list[GroundTrackPoint]