from sgp4.api import Satrec
from sgp4 import omm


def create_satrec_from_omm(record):

    satellite = Satrec()

    omm.initialize(
        satellite,
        record.raw_fields
    )

    return satellite

def calculate_omm_position_at_epoch(record):

    satellite = create_satrec_from_omm(record)

    error, position, velocity = satellite.sgp4(
        satellite.jdsatepoch,
        satellite.jdsatepochF
    )

    if error != 0:
        raise RuntimeError(
            f"SGP4 propagation failed with error code: {error}"
        )

    return position, velocity