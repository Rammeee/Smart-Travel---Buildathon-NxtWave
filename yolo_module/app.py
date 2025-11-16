import io
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from ultralytics import YOLO
from PIL import Image
import numpy as np

app = FastAPI(title="Local YOLO Person Detector", version="1.0.0")

# Load YOLOv8 model (nano for speed on edge devices)
model = YOLO("yolov8n.pt")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/detect")
async def detect(file: UploadFile = File(...)):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid image upload")

    content = await file.read()
    try:
        image = Image.open(io.BytesIO(content)).convert("RGB")
    except Exception:
        raise HTTPException(status_code=400, detail="Could not parse image")

    frame = np.array(image)

    # Run YOLO detection
    results = model.predict(source=frame, classes=None, verbose=False)

    persons = 0
    if len(results) > 0:
        r = results[0]
        if r.boxes is not None and r.boxes.cls is not None:
            # COCO class 0 is 'person'
            persons = int((r.boxes.cls.cpu().numpy() == 0).sum())

    return JSONResponse({"persons_detected": persons})
