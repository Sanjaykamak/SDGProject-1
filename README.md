# AI FloodSafe

AI-powered hyperlocal flood prediction and evacuation decision-support system.

## Problem statement

People often receive general flood warnings but still cannot answer the questions that matter locally:

- Is **my** area at risk?
- How severe is the risk?
- Why is the area at risk?
- Which nearby areas may be affected?
- Where should I evacuate?
- Which route is safer?
- How urgent is the situation?

## Proposed solution

**AI FloodSafe** is a local-first decision-support prototype for the Kochi / Ernakulam region. It combines a trained machine-learning flood-risk model, explainable contributing factors, an interactive flood-zone map, shelter occupancy, and risk-aware evacuation routing.

It does **not** stop flooding and it is **not** an official emergency warning system. It is an academic decision-support and early-risk-assessment tool.

## Novelty

Flood prediction models and digital maps are not novel by themselves.

The contribution of this project is their integration into one localized workflow:

**AI prediction + explainable AI + GIS risk mapping + shelter availability + risk-aware evacuation routing + data analytics.**

## Features

- Random Forest flood-probability model with human-readable explanations
- Risk classes: LOW / MODERATE / HIGH / EXTREME
- Interactive Leaflet + OpenStreetMap hyperlocal map
- Shelter capacity and nearby-shelter ranking
- Safer-route planner that penalizes flooded / high-risk roads
- Operations dashboard with charts and live alerts
- Historical flood analysis
- CSV upload and dataset inspection
- Demo scenarios: Normal, Heavy Rainfall, River Overflow, Extreme Flood

## Technology stack

| Layer | Stack |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, Recharts, Leaflet |
| Backend | Python, FastAPI, Pydantic |
| AI | pandas, NumPy, scikit-learn, joblib |
| Database | SQLite + SQLAlchemy |
| Maps | Leaflet + OpenStreetMap |

No paid APIs are required. The application runs fully locally with demo data.

## AI methodology

A `RandomForestClassifier` is trained on a physically motivated synthetic dataset (rainfall, forecast rainfall, river level, elevation, drainage, historical flood frequency, soil saturation, population density, distance to river, slope, land use). The model outputs a flood probability. Local explanations compare each input against a safer baseline, weighted by feature importance.

Details: [AI_MODEL.md](AI_MODEL.md)

## SDG mapping

- **SDG 11 — Sustainable Cities and Communities:** neighbourhood-scale risk and evacuation support
- **SDG 13 — Climate Action:** climate-related flood hazard interpretation
- **SDG 9 — Industry, Innovation and Infrastructure:** open local digital infrastructure for later live-data integration

Details: [SDG_MAPPING.md](SDG_MAPPING.md)

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md).

## Installation and running

See [SETUP.md](SETUP.md). Short version:

```bash
# backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m ml.train_model
uvicorn app.main:app --reload --port 8000

# frontend (second terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Demo instructions

1. Start backend and frontend.
2. Open **Dashboard** to see monitored areas, alerts, and charts.
3. Use the header **Demo scenario** selector:
   - Normal Conditions
   - Heavy Rainfall
   - River Overflow
   - Extreme Flood
4. Open **Flood Prediction**, choose an area such as Aluva or Varapuzha, and click **Analyze Flood Risk**.
5. Open **Risk Map** and click zones, shelters, and roads.
6. Open **Evacuation**, select a high-risk origin, and compare safer vs shorter routes.
7. Review **History**, **Alerts**, **Data**, and **About & SDGs**.

## Screenshots

Capture the dashboard, prediction explanation, map, and evacuation comparison after running the app locally. Place images in `docs/screenshots/` if needed for a report.

## API

See [API.md](API.md) or http://127.0.0.1:8000/docs

## Limitations

See [LIMITATIONS.md](LIMITATIONS.md).

## Future improvements

- Connect live weather, river-gauge, and official GIS feeds
- Replace the demo road graph with full OSM routing
- Calibrate the model on observed flood-extent labels
- Add multi-language public alerts and accessibility features
- Role-based operator authentication
