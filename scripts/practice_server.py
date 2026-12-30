from http.server import BaseHTTPRequestHandler, HTTPServer
import json


satellites = [
    {
        "name": "ISS (ZARYA)",
        "catalogue_id": 25544,
        "altitude_km": 420.5
    },
    {
        "name": "ISS (NAUKA)",
        "catalogue_id": 49044,
        "altitude_km": 420.2
    }
]


class SatelliteRequestHandler(BaseHTTPRequestHandler):

    def send_json_response(self, status_code, data):

        response = json.dumps(data).encode("utf-8")

        self.send_response(status_code)

        self.send_header(
            "Content-Type",
            "application/json"
        )

        self.send_header(
            "Content-Length",
            str(len(response))
        )

        self.end_headers()

        self.wfile.write(response)

    def do_GET(self):

        if self.path == "/satellites":

            self.send_json_response(
                200,
                satellites
            )

        elif self.path == "/health":

            self.send_json_response(
                200,
                {"status": "healthy"}
            )

        else:

            self.send_json_response(
                404,
                {"error": "Resource not found"}
            )


server = HTTPServer(
    ("localhost", 8001),
    SatelliteRequestHandler
)

print("ORBITAL practice server running on port 8001")

server.serve_forever()