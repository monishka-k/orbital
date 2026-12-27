from orbital_engine import (
    fetch_omm_group,
    calculate_omm_position_at_epoch
)


satellites = fetch_omm_group("STATIONS")

iss = next(
    satellite
    for satellite in satellites
    if satellite.catalogue_id == 25544
)

position, velocity = calculate_omm_position_at_epoch(iss)

print("SATELLITE:", iss.name)

print("\nPOSITION AT EPOCH (km):")
print("X:", position[0])
print("Y:", position[1])
print("Z:", position[2])

print("\nVELOCITY AT EPOCH (km/s):")
print("VX:", velocity[0])
print("VY:", velocity[1])
print("VZ:", velocity[2])