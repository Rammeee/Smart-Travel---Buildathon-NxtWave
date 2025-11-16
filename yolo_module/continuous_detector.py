import os
import time
import cv2
import requests
import sys
from ultralytics import YOLO
from pathlib import Path

# Environment-configurable settings
BACKEND_BASE = os.environ.get("BACKEND_BASE", "http://localhost:4000")
YOLO_API_KEY = os.environ.get("YOLO_API_KEY", "my-secret-key")
BUS_ID = os.environ.get("BUS_ID", "BUS-101")
TOTAL_SEATS = int(os.environ.get("TOTAL_SEATS", "40"))
STOP_NAME = os.environ.get("STOP_NAME", "Unknown Stop")
SAVE_FRAMES = os.environ.get("SAVE_FRAMES", "0") == "1"

# Camera source: can be a number (0 for webcam) or a URL (for IP cameras)
CAPTURE_SOURCE = os.environ.get("CAPTURE_SOURCE", "0")
try:
    CAPTURE_SOURCE = int(CAPTURE_SOURCE)  # if it's a number, use as webcam ID
except ValueError:
    pass  # keep as string if it's a URL

INTERVAL_SECONDS = int(os.environ.get("INTERVAL_SECONDS", "5"))

# Load a lightweight YOLO model suitable for edge devices
model = YOLO("yolov8n.pt")

def open_capture():
    """Open video capture from webcam or URL"""
    cap = cv2.VideoCapture(CAPTURE_SOURCE)
    if not cap.isOpened():
        print(f"❌ Failed to open capture source: {CAPTURE_SOURCE}")
        print("If using a webcam, try CAPTURE_SOURCE=1 or 2")
        sys.exit(1)
    return cap

def count_persons(frame):
    results = model.predict(source=frame, classes=None, verbose=False)
    persons = 0
    if len(results) > 0:
        r = results[0]
        if r.boxes is not None and r.boxes.cls is not None:
            persons = int((r.boxes.cls.cpu().numpy() == 0).sum())
    return persons

def main():
    print("🚀 Starting YOLO Person Counter")
    print(f"  - Backend:     {BACKEND_BASE}")
    print(f"  - Bus ID:      {BUS_ID}")
    print(f"  - Total Seats: {TOTAL_SEATS}")
    print(f"  - Camera:      {CAPTURE_SOURCE}")
    print(f"  - Model:       {model.__class__.__name__}")
    cap = open_capture()
    if not cap.isOpened():
        print("Camera could not be opened.")
        return

    url = BACKEND_BASE.rstrip("/") + "/api/v1/bus/update"
    print(f"Posting YOLO updates to: {url}")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Failed to grab frame, retrying...")
            time.sleep(1)
            cap = open_capture()  # try to reopen
            continue

        persons = count_persons(frame)
        payload = {
            "bus_id": BUS_ID,
            "person_count": persons,
            "total_seats": TOTAL_SEATS,
            "stop_name": STOP_NAME,
        }
        headers = {
            "Content-Type": "application/json",
            "X-YOLO-API-KEY": YOLO_API_KEY,
        }
        try:
            r = requests.post(url, json=payload, headers=headers, timeout=5)
            if r.ok:
                print(
                    f"OK bus={BUS_ID} persons={persons}/{TOTAL_SEATS} stop={STOP_NAME}"
                )
            else:
                print("POST failed", r.status_code, r.text)
        except Exception as e:
            print("Error posting:", e)

        time.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
