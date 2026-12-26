from orbital_engine import (
    fetch_satellite_group,
    calculate_position
)


def main():

    print("================================")
    print("         ORBITAL ENGINE")
    print("================================")

    # Fetch satellite data.

    satellites = fetch_satellite_group("STATIONS")

    print(f"\nSatellites downloaded: {len(satellites)}")

    # Calculate each satellite's position.

    print("\n--- CURRENT SATELLITE POSITIONS ---")

    for record in satellites:

        try:

            position = calculate_position(record)

            print(f"\n{position.name}")

            print(
                f"Latitude: {position.latitude:.3f}°"
            )

            print(
                f"Longitude: {position.longitude:.3f}°"
            )

            print(
                f"Altitude: {position.altitude_km:.2f} km"
            )

            print(
                f"Orbital period: {position.period_minutes:.2f} minutes"
            )

        except ValueError as error:

            print(f"Could not process {record.name}: {error}")


if __name__ == "__main__":
    main()