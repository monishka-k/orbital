from urllib.request import urlopen


# CelesTrak's ISS orbital data endpoint
URL = (
    "https://celestrak.org/NORAD/elements/gp.php"
    "?CATNR=25544&FORMAT=TLE"
)


def fetch_iss_tle():
    """Download the latest available ISS TLE."""

    with urlopen(URL, timeout=15) as response:
        data = response.read().decode("utf-8")

    lines = data.strip().splitlines()

    if len(lines) < 3:
        raise ValueError("The downloaded TLE is incomplete.")

    name = lines[0].strip()
    line1 = lines[1].strip()
    line2 = lines[2].strip()

    if not line1.startswith("1 ") or not line2.startswith("2 "):
        raise ValueError("Invalid TLE format.")

    return name, line1, line2


def inspect_tle(name, line1, line2):
    """Extract useful orbital information from TLE."""

    # TLE uses fixed-width columns.
    satellite_number = line2[2:7]

    inclination = float(line2[8:16])
    raan = float(line2[17:25])

    # TLE omits the decimal point in eccentricity.
    eccentricity = float("0." + line2[26:33])

    argument_perigee = float(line2[34:42])
    mean_anomaly = float(line2[43:51])
    mean_motion = float(line2[52:63])

    # Convert revolutions per day into minutes per revolution.
    orbital_period = 1440 / mean_motion

    print("\n========== ORBITAL ==========")
    print(f"Satellite: {name}")
    print(f"Catalogue number: {satellite_number}")
    print(f"Inclination: {inclination} degrees")
    print(f"RAAN: {raan} degrees")
    print(f"Eccentricity: {eccentricity}")
    print(f"Argument of perigee: {argument_perigee} degrees")
    print(f"Mean anomaly: {mean_anomaly} degrees")
    print(f"Mean motion: {mean_motion} rev/day")
    print(f"Orbital period: {orbital_period:.2f} minutes")
    print("=============================\n")


def main():
    try:
        name, line1, line2 = fetch_iss_tle()
        inspect_tle(name, line1, line2)

    except Exception as error:
        print(f"Could not inspect satellite data: {error}")


if __name__ == "__main__":
    main()
