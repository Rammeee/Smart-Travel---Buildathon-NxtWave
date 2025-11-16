from flask import Flask, request, jsonify
import base64
import cv2
import numpy as np

app = Flask(__name__)

# Use a simple HAAR face detector as a proxy for "head count"
# In production, replace with a better head/person detector (e.g., YOLO, SSD, etc.)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

@app.route('/count', methods=['POST'])
def count_heads():
    data = request.get_json(silent=True) or {}
    b64 = data.get('image_base64')
    if not b64:
        return jsonify({"error": "image_base64_required"}), 400
    try:
        img_bytes = base64.b64decode(b64)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return jsonify({"error": "decode_failed"}), 400
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(24, 24))
        return jsonify({"head_count": int(len(faces))})
    except Exception as e:
        return jsonify({"error": "processing_error", "detail": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
