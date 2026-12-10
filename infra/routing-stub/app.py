"""Minimal OSRM-shaped routing stub for local development.

Returns a straight-line route between the requested coordinates with
haversine-based distance and duration estimates. Stdlib only, no
dependencies. Swap for real OSRM later; the
GET /route/v1/driving/{lon,lat;lon,lat} contract stays the same.
"""

import json
import math
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

EARTH_RADIUS_M = 6371000
AVG_SPEED_MPS = 8.33
DETOUR_FACTOR = 1.3
ROUTE_RE = re.compile(r"^/route/v1/[^/]+/(.+)$")


def haversine_m(a, b):
    lon1, lat1 = math.radians(a[0]), math.radians(a[1])
    lon2, lat2 = math.radians(b[0]), math.radians(b[1])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(h))


def parse_coords(raw):
    coords = []
    for part in raw.split(";"):
        part = part.strip()
        if not part:
            continue
        lon_str, lat_str = part.split(",")
        lon = float(lon_str)
        lat = float(lat_str)
        if not -180 <= lon <= 180:
            raise ValueError(f"longitude out of range: {lon}")
        if not -90 <= lat <= 90:
            raise ValueError(f"latitude out of range: {lat}")
        coords.append([lon, lat])
    if len(coords) < 2:
        raise ValueError("at least two coordinates are required")
    return coords


def build_route_response(coords):
    legs = []
    for start, end in zip(coords, coords[1:]):
        distance = haversine_m(start, end) * DETOUR_FACTOR
        duration = distance / AVG_SPEED_MPS
        legs.append(
            {
                "summary": "",
                "weight": round(duration, 1),
                "duration": round(duration, 1),
                "distance": round(distance, 1),
                "steps": [],
            }
        )
    total_distance = round(sum(leg["distance"] for leg in legs), 1)
    total_duration = round(sum(leg["duration"] for leg in legs), 1)
    return {
        "code": "Ok",
        "routes": [
            {
                "weight_name": "routability",
                "weight": total_duration,
                "duration": total_duration,
                "distance": total_distance,
                "legs": legs,
                "geometry": {"type": "LineString", "coordinates": coords},
            }
        ],
        "waypoints": [
            {"name": "", "location": coord} for coord in coords
        ],
    }


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path.rstrip("/") or "/"
        if path in ("/health", "/healthz"):
            self._send_json({"status": "ok", "service": "routing-stub"})
            return
        if path == "/":
            self._send_json(
                {
                    "service": "routing-stub",
                    "status": "ok",
                    "usage": "GET /route/v1/driving/{lon,lat;lon,lat}",
                }
            )
            return
        match = ROUTE_RE.match(path)
        if match:
            try:
                coords = parse_coords(unquote(match.group(1)))
            except ValueError as exc:
                self._send_json(
                    {"code": "InvalidInput", "message": str(exc)}, status=400
                )
                return
            self._send_json(build_route_response(coords))
            return
        self._send_json({"code": "NotFound", "message": "not found"}, status=404)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"routing-stub listening on 0.0.0.0:{port}", flush=True)
    server.serve_forever()