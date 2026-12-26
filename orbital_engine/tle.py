import urllib.request

from orbital_engine.models import SatelliteRecord


def fetch_satellite_group(group="STATIONS"):

    url = (
        "https://celestrak.org/NORAD/elements/"
        f"gp.php?GROUP={group}&FORMAT=TLE"
    )

    with urllib.request.urlopen(url, timeout=20) as response:
        data = response.read().decode("utf-8")

    return parse_tle_data(data)


def parse_tle_data(data):

    lines = [
        line.strip()
        for line in data.splitlines()
        if line.strip()
    ]

    satellites = []

    for i in range(0, len(lines) - 2, 3):

        name = lines[i]
        line1 = lines[i + 1]
        line2 = lines[i + 2]

        if not line1.startswith("1 ") or not line2.startswith("2 "):
            continue

        satellite = SatelliteRecord(
            name=name,
            catalogue_id=line1[2:7].strip(),
            line1=line1,
            line2=line2
        )

        satellites.append(satellite)

    return satellites