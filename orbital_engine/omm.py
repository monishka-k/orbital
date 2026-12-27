import csv
import io
import urllib.request

from orbital_engine.models import OMMRecord


def parse_omm_csv(data):

    reader = csv.DictReader(io.StringIO(data))

    required_fields = [
        "OBJECT_NAME",
        "NORAD_CAT_ID",
        "EPOCH",
        "MEAN_MOTION",
        "ECCENTRICITY",
        "INCLINATION",
        "RA_OF_ASC_NODE",
        "ARG_OF_PERICENTER",
        "MEAN_ANOMALY",
        "BSTAR"
    ]

    if reader.fieldnames is None:
        raise ValueError("CSV data has no headers")

    missing_fields = [
        field
        for field in required_fields
        if field not in reader.fieldnames
    ]

    if missing_fields:
        raise ValueError(
            f"Missing CSV fields: {missing_fields}"
        )

    satellites = []

    for row in reader:

        satellite = OMMRecord(
            name=row["OBJECT_NAME"],
            catalogue_id=int(row["NORAD_CAT_ID"]),
            epoch=row["EPOCH"],

            mean_motion=float(row["MEAN_MOTION"]),
            eccentricity=float(row["ECCENTRICITY"]),
            inclination=float(row["INCLINATION"]),

            raan=float(row["RA_OF_ASC_NODE"]),
            argument_of_pericenter=float(
                row["ARG_OF_PERICENTER"]
            ),
            mean_anomaly=float(row["MEAN_ANOMALY"]),

            bstar=float(row["BSTAR"]),
            raw_fields=dict(row)
        )

        satellites.append(satellite)

    return satellites


def fetch_omm_group(group="STATIONS"):

    url = (
        "https://celestrak.org/NORAD/elements/"
        f"gp.php?GROUP={group}&FORMAT=CSV"
    )

    with urllib.request.urlopen(url, timeout=20) as response:
        data = response.read().decode("utf-8")

    return parse_omm_csv(data)
