# FabricMap

Understand the social fabric before you design.

A web-based dashboard that visualises demographic data across Copenhagen parishes, helping architects and planners understand the social context of a neighbourhood before designing.

## Features

- Interactive choropleth map of Copenhagen with 6 toggleable data layers
- Indicators: Income, Education, Diversity, Density, Household Size, Youth Ratio
- Click any parish to see detailed statistics in a side panel
- Summary bar with city-wide aggregated metrics
- CSV export for selected or all parishes

## Data Sources

- **Geographic boundaries**: [Dataforsyningen](https://dataforsyningen.dk/) (Danish Agency for Data Supply)
- **Demographics**: [Statistics Denmark](https://www.dst.dk/) (DST StatBank API) — population, age, ancestry, education
- **Income & Household**: Synthetic data anchored to municipality averages, correlated with education levels

Data is licensed under CC 4.0 BY.

## Setup

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Run data pipeline (fetches live data from DST API)
python scripts/fetch_geo.py
python scripts/fetch_dst.py
python scripts/generate_synthetic.py
python scripts/process_data.py

# Start API server
uvicorn app:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

### Production

```bash
cd frontend && npm run build
cd ../backend && uvicorn app:app --port 8000
```

Open http://localhost:8000.

## Tech Stack

- **Frontend**: React + TypeScript, Vite, Leaflet, react-leaflet
- **Backend**: Python, FastAPI
- **Data**: Statistics Denmark API, Dataforsyningen API

## Attribution

Built for the AEC Hackathon 2026 at BLOXHUB, Copenhagen.

Data: Statistics Denmark (CC 4.0 BY), Dataforsyningen, Copenhagen Municipality.
