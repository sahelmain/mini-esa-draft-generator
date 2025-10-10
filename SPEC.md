# Mini ESA Draft Generator – Technical Spec

## Goal
Generate a concise Phase I ESA executive‑summary PDF (1–2 pages) for a single site address by geocoding the property, retrieving nearby EPA‑regulated facilities, and rendering a clean report. Optional: use OpenAI to draft the narrative sections.

## Inputs
- Address (string, required)
- Radius (miles, optional, default 0.5)

## Outputs
- application/pdf byte stream containing:
  - Title (Mini ESA Executive Summary) + Site Address + Date
  - Subject Property Description (LLM‑authored when enabled; otherwise deterministic text)
  - Conditional Findings Summary (LLM‑authored when enabled; otherwise deterministic text)
  - Table of nearby facilities (name, program, address, distance in miles)

## External Data Sources
- Geocoding: OpenStreetMap Nominatim (HTTPS GET, json)
- Facilities: EPA Facility Registry Service (FRS) ArcGIS REST service
  - Layer: `OEI/FRS_INTERESTS/MapServer/8`
  - Point‑radius query with `esriGeometryPoint` and `distance` in statute miles

## API Surface (FastAPI)
- `GET /health` → `{ "status": "ok" }`
- `POST /generate-report` (JSON)
  ```json
  { "address": "5810 W Flagler St, Miami, FL 33144, USA", "radiusMiles": 0.5 }
  ```
  Returns: `application/pdf` bytes

## Data Flow
1) Geocode address → lat/lon (Nominatim)
2) Query FRS for facilities within radius → normalize records
3) Compute haversine distance (subject ↔ facility)
4) Optional narrative generation (OpenAI GPT‑4o‑mini) for:
   - Subject description
   - Conditional findings summary
   (Fallback to deterministic copy if the key is not set or calls fail)
5) Render PDF with ReportLab (title, sections, table) and return

## Key Modules
- `app/geocoding.py`: async Nominatim client (`geocode_address`)
- `app/epa_frs.py`: async FRS client (`fetch_facilities`) + haversine
- `app/narrative.py`: optional OpenAI chat completions (subject + findings)
- `app/report.py`: PDF builder (`build_pdf`) with styled table (no column bleed)
- `app/main.py`: FastAPI app + CORS middleware + `/generate-report`
- `app/models.py`: `GeocodeResult`, `Facility`
- `app/schemas.py`: `ReportRequest`

## PDF Layout
- Title page header, normalized address, generation date
- Section: Subject Property Description
- Section: Conditional Findings Summary
- Section: Nearby Regulated Facilities (table; columns: Facility | Program | Address | Distance (mi))
  - Column widths tuned to prevent overflow; header row repeated if paginated

## Configuration
- `DEFAULT_RADIUS_MILES=0.5`
- `OPENAI_MODEL=gpt-4o-mini`
- Optional env vars:
  - `OPENAI_API_KEY` (enables LLM narratives)
  - `BACKEND_URL` (used by Streamlit client)

## Testing
- `backend/tests/test_geocoding.py` – happy‑path geocoding
- `backend/tests/test_epa_frs.py` – facility fetch + distance + input validation
- Run: `cd backend && source .venv/bin/activate && export PYTHONPATH=$(pwd) && pytest`

## Local Run (Backend)
```
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=$(pwd)
# Optional (for LLM copy): export OPENAI_API_KEY=...
uvicorn app.main:app --reload
```

## Optional UIs
- React (Vite + Tailwind) in `frontend/` (talks to `http://localhost:8000` by default)
- Streamlit app at repo root `streamlit_app.py` (set `BACKEND_URL` if backend is hosted)

## Assumptions & Notes
- Single address scope; no multi‑site batching
- Public datasets only; no API keys for FRS/Nominatim
- LLM is optional and never blocks report generation
- Table limited to top N records (currently 8) for readability
