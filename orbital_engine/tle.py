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

    # Every satellite needs exactly three lines.
    if len(lines) % 3 != 0:
        raise ValueError("Incomplete TLE record")

    satellites = []

    for i in range(0, len(lines), 3):

        name = lines[i]
        line1 = lines[i + 1]
        line2 = lines[i + 2]

        # Validate TLE line identifiers.
        if not line1.startswith("1 ") or not line2.startswith("2 "):
            raise ValueError("Invalid TLE record")

        # Validate line lengths.
        if len(line1) < 69 or len(line2) < 69:
            raise ValueError("TLE lines are incomplete")

        # Extract and convert the catalogue ID.
        catalogue_id = int(line1[2:7].strip())

        satellite = SatelliteRecord(
            name=name,
            catalogue_id=catalogue_id,
            line1=line1,
            line2=line2
        )

        satellites.append(satellite)

    return satellites
