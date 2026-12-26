
class SatelliteCatalogue:

    def __init__(self, satellites):

        self._satellites = satellites
        self._by_id = {}

        for satellite in satellites:

            catalogue_id = satellite.catalogue_id

            if catalogue_id in self._by_id:
                raise ValueError(
                    f"Duplicate catalogue ID: {catalogue_id}"
                )

            self._by_id[catalogue_id] = satellite

    def all(self):

        return list(self._satellites)

    def find_by_catalogue_id(self, catalogue_id):

        return self._by_id.get(int(catalogue_id))

    def search_by_name(self, query):

        query = query.strip().casefold()

        if not query:
            return []

        matches = []

        for satellite in self._satellites:

            name = satellite.name.casefold()

            if query in name:
                matches.append(satellite)

        return matches