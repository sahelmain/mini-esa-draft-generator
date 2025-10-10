# Mini ESA Draft Generator – Simple Overview

## What the tool does
Given a site address, the backend geocodes the property, checks nearby EPA Facility Registry Service (FRS) records within a 0.5 mile radius, and returns a 1–2 page PDF executive summary. The report includes:
- Property title + address + generation date
- Subject property description (templated text or optional OpenAI narrative)
- Conditional findings summary (templated or optional OpenAI narrative)
- Table of nearby regulated facilities (name, program, address, distance in miles)

## How it works
1. **Geocode** the address using OpenStreetMap Nominatim to get latitude/longitude.
2. **Fetch facilities** from the EPA FRS ArcGIS API using a point-radius query.
3. **Compute distances** between the subject property and each facility (haversine).
4. **Generate narrative** sections with OpenAI GPT‑4o Mini if an API key is present (otherwise fall back to a safe template).
5. **Render the PDF** with ReportLab and send the binary response back to the caller.

## Main API endpoint
- `POST /generate-report`
```json
{
  "address": "5810 W Flagler St, Miami, FL 33144, USA",
  "radiusMiles": 0.5
}
```
- Response: PDF byte stream
- Errors: validation errors if address is empty or radius <= 0, or upstream service failures.

## Important files
- `app/main.py` – FastAPI app, CORS, `/generate-report`
- `app/geocoding.py` – Nominatim client
- `app/epa_frs.py` – EPA FRS client + distance calculations
- `app/narrative.py` – optional OpenAI narrative helpers
- `app/report.py` – PDF layout logic
- `frontend/` – optional React frontend hitting http://localhost:8000
- `streamlit_app.py` – optional Streamlit frontend (configurable `BACKEND_URL`)

## Setup (backend)
```
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=$(pwd)
# Optional: export OPENAI_API_KEY=...
uvicorn app.main:app --reload
```

## Tests
```
cd backend
source .venv/bin/activate
export PYTHONPATH=$(pwd)
pytest
```

## Notes
- Only public data sources (OpenStreetMap + EPA FRS)
- No OpenAI key required (fallback text is used)
- Facility table limited to ~8 entries for readability
