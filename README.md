# Mini ESA Draft Generator

An AI-assisted backend service that produces a concise Phase I Environmental Site Assessment (ESA) executive-summary PDF for a given site address. The generator geocodes the subject property, pulls nearby regulated facilities from the U.S. EPA Facility Registry Service (FRS), and renders a formatted report that includes property context, conditional findings, and a tabular summary of the retrieved facilities.

[View the original Miami sample PDF](mini-esa-report.pdf). The current fallback text uses the requested location and radius. This draft needs professional review before use.

Live reports require access to Nominatim and EPA FRS. To try the PDF workflow offline after installation, run the [endpoint tests](#testing). They generate and inspect real PDFs with simulated service responses.

## Repository Structure

```text
backend/
  app/
    config.py         # Service configuration constants
    geocoding.py      # Nominatim-powered geocoder
    epa_frs.py        # EPA FRS ArcGIS client and distance logic
    models.py         # Pydantic data models
    narrative.py      # Optional AI descriptions and findings
    report.py         # PDF rendering with ReportLab
    schemas.py        # FastAPI/Pydantic request schema
    main.py           # FastAPI entry point exposing /generate-report
  tests/
    test_generate_report.py  # API and rendered PDF checks
    test_geocoding.py
    test_epa_frs.py   # Async unit tests using pytest-httpx
mini-esa-report.pdf   # Sample output for 5810 W Flagler St, Miami, FL
```

## Requirements

- Python 3.12+
- `pip` (latest)
- macOS or Linux recommended (developed on macOS 25.1)
- Optional: OpenAI API key (`OPENAI_API_KEY`) for AI-authored narratives

## Setup

```bash
git clone https://github.com/sahelmain/mini-esa-draft-generator.git
cd mini-esa-draft-generator/backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Running the API

Continue in the activated environment inside `backend/`. Set `OPENAI_API_KEY` before launch only if you want the optional AI features.

```bash
python -m uvicorn app.main:app --reload
```

The service exposes two endpoints:

| Method | Endpoint            | Description                                   |
| ------ | ------------------- | --------------------------------------------- |
| GET    | `/health`           | Simple status check                           |
| POST   | `/generate-report`  | Generates and returns a PDF report (bytes)    |

### Sample Request

```bash
curl -X POST "http://localhost:8000/generate-report" \
  -H "Content-Type: application/json" \
  --output mini-esa-report.pdf \
  -d '{
        "address": "5810 W Flagler St, Miami, FL 33144, USA",
        "radiusMiles": 0.5
      }'
```

The response is a binary PDF stream containing the executive summary. The `radiusMiles` field is optional; it defaults to `0.5` miles when omitted.

### AI Narrative Generation (Optional)

If `OPENAI_API_KEY` is set, the service calls OpenAI (model `gpt-4o-mini`) to draft:

- The subject property description, tailored to the geocoded address.
- A conditional findings summary based on the nearby EPA-regulated facilities.

If the key is absent or either narrative call fails, the renderer uses templates for both sections. With AI enabled, the service sends the geocoded address, coordinates and nearby facility details to OpenAI. The programmatic example below always uses templates.

## Data Source

Facility data is retrieved from the EPA Facility Registry Service (FRS) ArcGIS REST API layer `OEI/FRS_INTERESTS`[^1]. The backend issues a point-radius query (geometry type `esriGeometryPoint`) centered on the subject coordinates with the user-provided radius. Results are normalized into Pydantic models and enriched with haversine distances before rendering in the PDF table.

[^1]: EPA Facility Registry Service (FRS) ArcGIS REST Services Directory – <https://geodata.epa.gov/arcgis/rest/services/OEI/FRS_INTERESTS/MapServer>

## Generating Reports Programmatically

You can also generate a PDF directly from Python without hitting the HTTP endpoint:

```python
import asyncio

from app.geocoding import geocode_address
from app.epa_frs import fetch_facilities
from app.report import build_pdf

ADDRESS = "5810 W Flagler St, Miami, FL 33144, USA"

async def main():
    geo = await geocode_address(ADDRESS)
    facilities = await fetch_facilities(geo.latitude, geo.longitude, 0.5)
    pdf = build_pdf(geo, facilities)
    with open("mini-esa-report.pdf", "wb") as fh:
        fh.write(pdf)

asyncio.run(main())
```

## Testing

From the activated environment in `backend/`, run the full suite. The tests require no API keys or network access. They mock geocoding and EPA responses, exercise the API with and without generated text, simulate a provider failure and read the resulting PDFs with `pypdf`.

```bash
python -m pytest
```

## Deliverables

- `mini-esa-report.pdf`: Original example for the Miami address.
- `/backend/app/*.py`: FastAPI backend with geocoding, dataset integration, and PDF rendering.
- `/backend/tests`: Automated tests covering geocoding, EPA results and PDF generation.

## Notes

- The service relies on public APIs (OpenStreetMap Nominatim and EPA FRS). Respect their usage policies and consider adding caching or rate limiting for production deployments.
- The PDF table displays up to eight of the nearest returned facility records.
- The generated PDF remains fully self-contained and can be shared without additional assets.

