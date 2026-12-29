"""Lightweight local web server for the ORBITAL frontend.

Imports `orbital_engine` read-only without modifying any existing project files.
Run from the repository root (`orbital/`) with:
    python frontend/server.py
"""

from __future__ import annotations

import json
import math
import mimetypes
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

FRONTEND_DIR = Path(__file__).resolve().parent
REPO_ROOT = FRONTEND_DIR.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from orbital_engine.catalogue import SatelliteCatalogue
from orbital_engine.ground_track import generate_omm_ground_track
from orbital_engine.models import OMMRecord
from orbital_engine.omm import fetch_omm_group
from orbital_engine.omm_propagation import calculate_omm_position_at_time

MU_EARTH_KM3_S2 = 398600.4418
EARTH_EQUATORIAL_RADIUS_KM = 6378.137
ALLOWED_GROUPS = ("STATIONS", "WEATHER", "GPS-OPS", "SCIENCE", "VISUAL")

# Exact ISS (ZARYA) OMM fixture from tests/test_omm_propagation.py.
# Used honestly as an offline fallback when CelesTrak cannot be reached.
SAMPLE_ISS_FIELDS = {
    "OBJECT_NAME": "ISS (ZARYA)",
    "OBJECT_ID": "1998-067A",
    "CENTER_NAME": "EARTH",
    "REF_FRAME": "TEME",
    "TIME_SYSTEM": "UTC",
    "MEAN_ELEMENT_THEORY": "SGP4",
    "CLASSIFICATION_TYPE": "U",
    "NORAD_CAT_ID": "25544",
    "ELEMENT_SET_NO": "999",
    "REV_AT_EPOCH": "20248",
    "EPOCH": "2019-12-09T16:38:29.363423",
    "MEAN_MOTION": "15.50103472",
    "ECCENTRICITY": "0.0007417",
    "INCLINATION": "51.6439",
    "RA_OF_ASC_NODE": "211.2001",
    "ARG_OF_PERICENTER": "17.6667",
    "MEAN_ANOMALY": "85.6398",
    "BSTAR": "0.000038792",
    "MEAN_MOTION_DOT": "0.00001764",
    "MEAN_MOTION_DDOT": "0.0",
    "EPHEMERIS_TYPE": "0",
}


def build_sample_iss() -> OMMRecord:
    f = SAMPLE_ISS_FIELDS
    return OMMRecord(
        name=f["OBJECT_NAME"],
        catalogue_id=int(f["NORAD_CAT_ID"]),
        epoch=f["EPOCH"],
        mean_motion=float(f["MEAN_MOTION"]),
        eccentricity=float(f["ECCENTRICITY"]),
        inclination=float(f["INCLINATION"]),
        raan=float(f["RA_OF_ASC_NODE"]),
        argument_of_pericenter=float(f["ARG_OF_PERICENTER"]),
        mean_anomaly=float(f["MEAN_ANOMALY"]),
        bstar=float(f["BSTAR"]),
        raw_fields=dict(f),
    )


def estimate_orbital_metrics(record: OMMRecord) -> dict:
    period_minutes = 1440.0 / record.mean_motion
    n_rad_s = record.mean_motion * 2.0 * math.pi / 86400.0
    semi_major_axis_km = (MU_EARTH_KM3_S2 / (n_rad_s ** 2)) ** (1.0 / 3.0)
    approx_alt_km = semi_major_axis_km - EARTH_EQUATORIAL_RADIUS_KM
    circular_speed_km_s = math.sqrt(MU_EARTH_KM3_S2 / semi_major_axis_km)

    # Corrected classification order: check HEO and GEO region before MEO.
    if record.eccentricity > 0.25:
        orbit_regime = "HEO"
    elif abs(approx_alt_km - 35786.0) < 500.0:
        orbit_regime = "GEO"
    elif approx_alt_km < 2000.0:
        orbit_regime = "LEO"
    elif approx_alt_km < 35786.0:
        orbit_regime = "MEO"
    else:
        orbit_regime = "High Orbit"

    return {
        "period_minutes": round(period_minutes, 3),
        "semi_major_axis_km": round(semi_major_axis_km, 2),
        "approx_altitude_km": round(approx_alt_km, 2),
        "circular_speed_km_s": round(circular_speed_km_s, 4),
        "orbit_regime": orbit_regime,
    }


def serialize_record(record: OMMRecord, position=None, metrics=None) -> dict:
    metrics = metrics or estimate_orbital_metrics(record)
    payload = {
        "name": record.name.strip(),
        "catalogue_id": record.catalogue_id,
        "epoch": record.epoch,
        "object_id": record.raw_fields.get("OBJECT_ID", ""),
        "mean_motion": record.mean_motion,
        "eccentricity": record.eccentricity,
        "inclination": record.inclination,
        "raan": record.raan,
        "argument_of_pericenter": record.argument_of_pericenter,
        "mean_anomaly": record.mean_anomaly,
        "bstar": record.bstar,
        **metrics,
        "position": None,
    }
    if position is not None:
        payload["position"] = {
            "latitude": round(position.latitude, 5),
            "longitude": round(position.longitude, 5),
            "altitude_km": round(position.altitude_km, 3),
        }
    return payload


class DataStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._group_cache: dict[str, dict] = {}
        self._track_cache: dict[tuple, tuple[float, dict]] = {}

    def _load_sample(self, group: str, reason: str) -> dict:
        sample = build_sample_iss()
        cat = SatelliteCatalogue([sample])
        entry = {
            "group": group,
            "source": "sample",
            "source_label": "Offline Sample Fixture (tests/test_omm_propagation.py)",
            "warning": reason,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "catalogue": cat,
            "records": [sample],
            "default_time_mode": "epoch",
        }
        return entry

    def get_group(self, group: str, force_refresh: bool = False) -> dict:
        group = group.upper()
        if group not in ALLOWED_GROUPS:
            group = "STATIONS"

        with self._lock:
            cached = self._group_cache.get(group)
            if cached and not force_refresh:
                age = (
                    datetime.now(timezone.utc)
                    - datetime.fromisoformat(cached["fetched_at"])
                ).total_seconds()
                if cached["source"] == "live" and age < 900:
                    return cached
                if cached["source"] == "sample" and age < 60:
                    return cached

        try:
            records = fetch_omm_group(group)
            # Deduplicate defensively if upstream repeats a NORAD ID.
            seen = set()
            unique_records = []
            for rec in records:
                if rec.catalogue_id not in seen:
                    seen.add(rec.catalogue_id)
                    unique_records.append(rec)
            # Cap oversized groups so the interactive browser UI stays fast.
            max_items = 60
            truncated = len(unique_records) > max_items
            if truncated:
                unique_records = unique_records[:max_items]

            entry = {
                "group": group,
                "source": "live",
                "source_label": f"CelesTrak Live OMM ({group})",
                "warning": (
                    f"Showing first {max_items} of {len(seen)} satellites for performance."
                    if truncated
                    else None
                ),
                "fetched_at": datetime.now(timezone.utc).isoformat(),
                "catalogue": SatelliteCatalogue(unique_records),
                "records": unique_records,
                "default_time_mode": "now",
            }
        except Exception as exc:
            entry = self._load_sample(
                group,
                f"Could not reach CelesTrak ({exc.__class__.__name__}). "
                "Using the verified offline ISS sample fixture (epoch 2019-12-09).",
            )

        with self._lock:
            self._group_cache[group] = entry
            if force_refresh:
                self._track_cache.clear()
        return entry

    def get_satellites_payload(self, group: str, query: str = "", force_refresh: bool = False) -> dict:
        entry = self.get_group(group, force_refresh=force_refresh)
        cat: SatelliteCatalogue = entry["catalogue"]
        records = cat.search_by_name(query) if query.strip() else cat.all()

        if entry["source"] == "live":
            calc_time = datetime.now(timezone.utc)
        else:
            calc_time = datetime.fromisoformat(SAMPLE_ISS_FIELDS["EPOCH"]).replace(
                tzinfo=timezone.utc
            )

        satellites_json = []
        for rec in records:
            pos = None
            try:
                pos = calculate_omm_position_at_time(rec, calc_time)
            except Exception:
                pos = None
            satellites_json.append(serialize_record(rec, position=pos))

        return {
            "group": entry["group"],
            "available_groups": list(ALLOWED_GROUPS),
            "source": entry["source"],
            "source_label": entry["source_label"],
            "warning": entry["warning"],
            "fetched_at": entry["fetched_at"],
            "calculation_time": calc_time.isoformat(),
            "total": len(satellites_json),
            "satellites": satellites_json,
        }

    def get_track_payload(
        self,
        group: str,
        catalogue_id: int,
        duration_hours: int = 3,
        interval_minutes: int = 5,
    ) -> dict:
        entry = self.get_group(group)
        record = entry["catalogue"].find_by_catalogue_id(catalogue_id)
        if record is None:
            raise LookupError(f"Satellite {catalogue_id} not found in group {entry['group']}")

        duration_hours = max(1, min(12, int(duration_hours)))
        interval_minutes = max(1, min(15, int(interval_minutes)))

        if entry["source"] == "live":
            now = datetime.now(timezone.utc)
            bucket = now.replace(second=0, microsecond=0)
        else:
            bucket = datetime.fromisoformat(record.epoch).replace(tzinfo=timezone.utc)

        cache_key = (
            entry["group"],
            entry["source"],
            catalogue_id,
            duration_hours,
            interval_minutes,
            bucket.isoformat(),
        )
        with self._lock:
            cached = self._track_cache.get(cache_key)
            if cached and (time.time() - cached[0]) < 120:
                return cached[1]

        points = generate_omm_ground_track(
            record,
            start_time=bucket,
            duration_hours=duration_hours,
            interval_minutes=interval_minutes,
        )

        # Also compute 15 minutes of past trail for visual context.
        past_start = bucket - timedelta(minutes=interval_minutes * 6)
        past_points = generate_omm_ground_track(
            record,
            start_time=past_start,
            duration_hours=1,
            interval_minutes=interval_minutes,
        )
        # Keep only points strictly before bucket.
        past_points = [
            p for p in past_points if p.timestamp < bucket.isoformat()
        ][-6:]

        current_pos = calculate_omm_position_at_time(record, bucket)
        payload = {
            "group": entry["group"],
            "source": entry["source"],
            "source_label": entry["source_label"],
            "calculation_time": bucket.isoformat(),
            "duration_hours": duration_hours,
            "interval_minutes": interval_minutes,
            "satellite": serialize_record(record, position=current_pos),
            "points": [
                {
                    "timestamp": p.timestamp,
                    "latitude": round(p.latitude, 5),
                    "longitude": round(p.longitude, 5),
                    "altitude_km": round(p.altitude_km, 3),
                }
                for p in points
            ],
            "trail": [
                {
                    "timestamp": p.timestamp,
                    "latitude": round(p.latitude, 5),
                    "longitude": round(p.longitude, 5),
                    "altitude_km": round(p.altitude_km, 3),
                }
                for p in past_points
            ],
        }
        with self._lock:
            self._track_cache[cache_key] = (time.time(), payload)
        return payload


STORE = DataStore()


class OrbitalHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(FRONTEND_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        # Keep console output crisp.
        print(f"[ORBITAL] {self.address_string()} - {format % args}")

    def _send_json(self, data: dict, status: int = 200) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)

        if path == "/api/health":
            self._send_json({"status": "ok", "time": datetime.now(timezone.utc).isoformat()})
            return

        if path == "/api/satellites":
            group = params.get("group", ["STATIONS"])[0]
            query = params.get("q", [""])[0]
            refresh = params.get("refresh", ["0"])[0] == "1"
            try:
                payload = STORE.get_satellites_payload(
                    group=group, query=query, force_refresh=refresh
                )
                self._send_json(payload)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        if path == "/api/track":
            group = params.get("group", ["STATIONS"])[0]
            catnr_raw = params.get("catnr", [""])[0]
            duration_raw = params.get("duration", ["3"])[0]
            interval_raw = params.get("interval", ["5"])[0]
            try:
                catnr = int(catnr_raw)
                duration = int(duration_raw)
                interval = int(interval_raw)
                payload = STORE.get_track_payload(
                    group=group,
                    catalogue_id=catnr,
                    duration_hours=duration,
                    interval_minutes=interval,
                )
                self._send_json(payload)
            except ValueError:
                self._send_json({"error": "Invalid numeric query parameter."}, status=400)
            except LookupError as exc:
                self._send_json({"error": str(exc)}, status=404)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        if path == "/":
            self.path = "/index.html"

        return super().do_GET()


def main() -> None:
    mimetypes.add_type("application/javascript", ".js")
    host = "127.0.0.1"
    port = 8000
    server = ThreadingHTTPServer((host, port), OrbitalHandler)
    print(f"ORBITAL Mission Control running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down ORBITAL server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
