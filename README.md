# Smart AI-Powered Bus Seat Tracking System

A complete, production-ready, full-stack system that ingests smart camera detections with GPS from buses, computes live seat occupancy, and updates a modern web dashboard in real time.

- Backend: Node.js + Express + Socket.IO
- Frontend: React + Vite + Tailwind CSS
- Edge Client Simulator: Python script that simulates an AI camera posting detections + GPS
- Optional DB: MongoDB via Docker Compose (defaults to in-memory store if not configured)

## Features
- REST API to ingest occupancy + GPS payloads from edge devices
- Real-time updates to the dashboard using WebSockets
- Nearest bus stop resolution using onboard GPS
- Modern, responsive dashboard UI with per-bus detail view and map
- Docker Compose for easy local spin-up (server + MongoDB)

## Project Structure
```
server/              # Node.js backend (Express + Socket.IO)
  src/
    controllers/
    routes/
    services/
    models/
    data/
    socket.js
    index.js
  .env.sample
  package.json
  Dockerfile

client/              # React + Vite + Tailwind dashboard
  src/
    components/
    assets/
    App.jsx
    main.jsx
  index.html
  package.json
  vite.config.js
  tailwind.config.js
  postcss.config.js

edge_client/         # Python simulator for edge device (AI camera + GPS)
  simulator.py
  requirements.txt

docker-compose.yml
README.md
```

## Quick Start

### 1) Backend
```
cd server
npm install
# Copy env
cp .env.sample .env
# Edit .env as needed
npm run dev   # or: npm start
```
Server will start on http://localhost:4000 by default.

### 2) Frontend
```
cd client
npm install
npm run dev
```
Open the URL printed by Vite (e.g. http://localhost:5173).

### 3) Edge Device Simulator
```
cd edge_client
python -m venv .venv
. .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python simulator.py --bus-id BUS-101 --server http://localhost:4000
```

### 4) Docker (optional)
```
docker compose up --build
```
This brings up MongoDB and the backend. The backend will still work without Mongo using an in-memory store.

## API Overview
- POST `/api/v1/ingest`  - ingest occupancy payloads from edge devices
- GET  `/api/v1/buses`   - list all active buses and their latest states
- GET  `/api/v1/buses/:busId` - get specific bus state
- GET  `/api/v1/stops/nearest?lat=..&lon=..` - nearest stop lookup
- GET  `/health` - health check

## Payload Example
```json
{
  "busId": "BUS-101",
  "totalSeats": 40,
  "occupiedSeats": 17,
  "seats": [
    { "id": "1A", "occupied": true },
    { "id": "1B", "occupied": false }
  ],
  "timestamp": "2025-11-13T17:22:00Z",
  "gps": { "lat": 12.9716, "lon": 77.5946 }
}
```

## Environment
Create `server/.env` based on `.env.sample`.

```
PORT=4000
CORS_ORIGIN=http://localhost:5173
USE_MONGO=false
MONGO_URI=mongodb://localhost:27017/smartbus
```

- Set `USE_MONGO=true` to persist data in MongoDB (requires Mongo running).
- If you run `docker compose up`, MongoDB will be available at the given URI.

## Notes on the AI Model
The project includes a Python simulator to emulate the edge AI device. In production, your Jetson/RPi/Coral/etc. would run your trained detection model and post results to the same `/api/v1/ingest` endpoint.

## License
MIT
