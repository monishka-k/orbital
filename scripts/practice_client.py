import urllib.request
import json


url = "http://localhost:8001/satellites"

request = urllib.request.Request(
    url,
    headers={
        "Accept": "application/json"
    }
)

with urllib.request.urlopen(request) as response:

    print("STATUS CODE:", response.status)

    response_data = response.read().decode("utf-8")

    satellites = json.loads(response_data)

    print("\nSATELLITES RECEIVED:\n")

    for satellite in satellites:

        print("Name:", satellite["name"])
        print("Catalogue ID:", satellite["catalogue_id"])
        print("Altitude:", satellite["altitude_km"], "km")
        print()