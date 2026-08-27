# Architecture

AI FloodSafe is a local full-stack application with a React client and a FastAPI service.

```
Browser (React + Leaflet + Recharts)
        |
        |  /api/*  (Vite proxy in development)
        v
FastAPI
  ├── REST routers (dashboard, flood, shelters, evacuation, alerts, history, data, demo)
  ├── ML predictor (Random Forest via joblib)
  ├── Domain services
  │     ├── WeatherService   (demo now, live URL/key later)
  │     ├── RiverService
  │     ├── GisService
  │     ├── RoutingService   (local road graph + Dijkstra)
  │     └── EvacuationService
  └── SQLAlchemy / SQLite
        locations, environmental_readings, flood_predictions,
        flood_zones, shelters, roads, road_nodes, alerts,
        historical_floods, users, uploaded_datasets
```

## Request flow

1. User selects a location or edits environmental inputs.
2. Backend optionally wraps values through weather/river service abstractions.
3. The trained model returns a flood probability.
4. Probability is classified using configurable thresholds.
5. Feature contributions are computed against a safer baseline.
6. High-risk results generate alerts and can trigger evacuation planning.
7. Evacuation ranks shelters by distance, remaining capacity, local risk, and route safety.

## Design choices

- **SQLite** keeps the academic demo portable.
- **Random Forest** balances accuracy with inspectable feature importances.
- **Local routing** avoids paid map APIs and still demonstrates “longer but safer”.
- **Demo scenarios** rebuild environmental readings, roads, predictions, and alerts so the app can be presented without live sensors.

## Extensibility

Environment variables exist for weather, river, GIS, and routing endpoints. If they are empty, demo implementations are used. API keys are never hard-coded.
