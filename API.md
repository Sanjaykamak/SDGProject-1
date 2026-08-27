# API

Base URL: `http://127.0.0.1:8000`

Interactive documentation: `/docs`

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Liveness |
| GET | `/api/dashboard` | Operations summary, charts, alerts |
| GET | `/api/locations` | Seeded neighbourhoods |
| POST | `/api/flood/predict` | ML flood-risk prediction |
| GET | `/api/flood/zones` | Map polygons and risk |
| GET | `/api/flood/zones/{id}` | Zone detail |
| GET | `/api/flood/history` | Rainfall, river, flood events |
| GET | `/api/shelters` | Shelter registry |
| GET | `/api/shelters/nearby` | Ranked nearby shelters |
| POST | `/api/evacuation/recommend` | Shelter + safer route |
| GET | `/api/roads` | Demo road graph |
| GET | `/api/alerts` | Alert feed |
| POST | `/api/alerts` | Create operator alert |
| POST | `/api/alerts/{id}/ack` | Acknowledge alert |
| POST | `/api/data/upload` | CSV upload + analysis |
| GET | `/api/data/statistics` | Stored dataset stats |
| GET | `/api/data/builtin` | Training dataset preview |
| GET | `/api/demo/scenarios` | Demo scenario list |
| POST | `/api/demo/scenario/{id}` | Apply demo scenario |

## Predict body

```json
{
  "location_id": 1,
  "rainfall_mm": 180,
  "forecast_rainfall_mm": 90,
  "river_level": 8.2,
  "elevation_m": 3.4,
  "drainage_score": 3.5,
  "historical_flood_frequency": 7.0,
  "soil_saturation": 0.88,
  "population_density": 9000,
  "distance_to_river": 80,
  "slope": 1.2,
  "land_use": "residential"
}
```

Validation rejects negative rainfall, negative river level, unknown land use, and out-of-range coordinates.

## Evacuation body

```json
{
  "location_id": 1,
  "people_count": 20
}
```

Or `{ "latitude": 10.07, "longitude": 76.26, "people_count": 10 }`.
