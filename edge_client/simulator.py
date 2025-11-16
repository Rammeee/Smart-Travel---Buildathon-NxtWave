import argparse
import json
import random
import time
from datetime import datetime, timezone

import requests
import base64
from pathlib import Path

STOPS = {
    # Mirrors server/src/data/busStops.js
    "Central Station": (12.97194, 77.59369),
    "City Market": (12.96123, 77.58054),
    "Tech Park": (12.93456, 77.61021),
    "Airport Road": (12.95512, 77.66987),
}


def interpolate(a, b, t):
    return a + (b - a) * t


def generate_payload(bus_id: str, lat: float, lon: float, image_b64: str | None = None):
    total = 40
    occupied = random.randint(0, total)
    # create a simple seat grid 10 rows x 4 cols
    seats = []
    for r in range(1, 11):
        for c in ['A', 'B', 'C', 'D']:
            sid = f"{r}{c}"
            seats.append({
                "id": sid,
                "occupied": random.random() < (occupied / total),
            })
    # simple bounding box omitted in simulator

    return {
        "busId": bus_id,
        "totalSeats": total,
        "occupiedSeats": sum(1 for s in seats if s["occupied"]),
        "seats": seats,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "gps": {"lat": lat, "lon": lon},
        **({"lastImageBase64": image_b64} if image_b64 else {}),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--server', default='http://localhost:4000')
    parser.add_argument('--bus-id', default='BUS-101')
    parser.add_argument('--interval', type=float, default=2.0, help='seconds between posts')
    parser.add_argument('--route', default='Central Station,City Market,Tech Park,Central Station', help='comma-separated stop names to loop through')
    parser.add_argument('--dwell', type=int, default=3, help='number of intervals to dwell at each stop')
    parser.add_argument('--image', type=str, default='', help='optional path to a JPG/PNG frame to send for OpenCV head count')
    args = parser.parse_args()

    url = args.server.rstrip('/') + '/api/v1/ingest'

    # Build route coordinates
    stop_names = [s.strip() for s in args.route.split(',') if s.strip()]
    stops = [STOPS.get(n) for n in stop_names if STOPS.get(n)]
    if len(stops) < 2:
        # fallback to random if route invalid
        stops = [(12.97194, 77.59369), (12.93456, 77.61021), (12.95512, 77.66987)]

    segment_idx = 0
    t_step = 0
    T_STEPS = 10  # steps per segment
    dwell_left = args.dwell
    lat, lon = stops[0]
    image_b64 = None
    if args.image:
        p = Path(args.image)
        if p.exists() and p.is_file():
            try:
                image_b64 = base64.b64encode(p.read_bytes()).decode('ascii')
                print(f"Loaded image for OpenCV: {p}")
            except Exception as e:
                print("Failed to load image:", e)

    print(f"Streaming to {url} as {args.bus_id} every {args.interval}s ... Press Ctrl+C to stop")
    try:
        while True:
            # Move along the current segment or dwell at stop
            a = stops[segment_idx]
            b = stops[(segment_idx + 1) % len(stops)]
            if dwell_left > 0:
                lat, lon = a
                dwell_left -= 1
            else:
                t = t_step / T_STEPS
                lat = interpolate(a[0], b[0], t) + random.uniform(-0.0007, 0.0007)
                lon = interpolate(a[1], b[1], t) + random.uniform(-0.0007, 0.0007)
                t_step += 1
                if t_step > T_STEPS:
                    segment_idx = (segment_idx + 1) % len(stops)
                    t_step = 0
                    dwell_left = args.dwell

            payload = generate_payload(args.bus_id, lat, lon, image_b64)
            try:
                res = requests.post(url, json=payload, timeout=5)
                if res.ok:
                    data = res.json()
                    state = data.get('state', {})
                    print(f"OK {state.get('busId')} occ {state.get('occupiedSeats')}/{state.get('totalSeats')} @ {state.get('nearestStop',{}).get('name','—')}")
                else:
                    print('POST failed', res.status_code)
            except Exception as e:
                print('error posting', e)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print('\nStopped')


if __name__ == '__main__':
    main()
