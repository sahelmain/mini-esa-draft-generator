"""FastAPI application entry point for the Mini ESA Draft Generator."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

from . import config
from .epa_frs import FacilityFetchError, fetch_facilities
from .geocoding import GeocodingError, geocode_address
from .report import build_pdf
from .schemas import ReportRequest

app = FastAPI(title="Mini ESA Draft Generator", version="1.0.0")


@app.get("/health")
async def health() -> dict[str, str]:
    """Simple liveness probe."""

    return {"status": "ok"}


@app.post("/generate-report", response_class=Response)
async def generate_report(payload: ReportRequest) -> Response:
    """Generate the executive summary PDF for the requested address."""

    radius = payload.radiusMiles or config.DEFAULT_RADIUS_MILES

    try:
        geocode_task = geocode_address(payload.address)
        geocode = await geocode_task
        facilities = await fetch_facilities(geocode.latitude, geocode.longitude, radius)
    except GeocodingError as exc:
        raise HTTPException(status_code=400, detail=f"Geocoding failed: {exc}") from exc
    except FacilityFetchError as exc:
        raise HTTPException(status_code=400, detail=f"Facility lookup failed: {exc}") from exc

    pdf_bytes = build_pdf(geocode, facilities)
    headers = {"Content-Disposition": 'attachment; filename="mini-esa-report.pdf"'}
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)


if __name__ == "__main__":  # pragma: no cover - convenience for uvicorn launch
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)

