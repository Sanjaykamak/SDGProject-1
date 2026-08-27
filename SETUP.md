# Setup

## Prerequisites

- Python 3.11+ (developed against a current CPython install)
- Node.js 20+
- npm

Paid cloud APIs are not required.

## Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m ml.train_model
python scripts/init_db.py
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

On first API start the application will also create tables, seed Kochi demo data if the database is empty, train the model if it is missing, and refresh zone predictions.

Health check: http://127.0.0.1:8000/api/health  
Interactive docs: http://127.0.0.1:8000/docs

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

The Vite dev server proxies `/api` to `http://127.0.0.1:8000`. Open http://localhost:5173

## Tests

```powershell
cd backend
.venv\Scripts\activate
pytest -q
```

```powershell
cd frontend
npm run build
```

## Demo walkthrough

1. Start both servers.
2. In the header, switch **Demo scenario** between Normal, Heavy Rainfall, River Overflow, and Extreme Flood.
3. Dashboard cards and alerts should change with the scenario.
4. Predict flood risk for Varapuzha or Aluva.
5. On Evacuation, request a route from a high-risk origin and confirm a safer path can be longer than the shortest path.
