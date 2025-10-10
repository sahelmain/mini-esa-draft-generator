"""FastAPI application entry point for the Mini ESA Draft Generator."""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from openai import AsyncOpenAI

from . import config
from .epa_frs import FacilityFetchError, fetch_facilities
from .geocoding import GeocodingError, geocode_address
from .report import build_pdf
from .schemas import ReportRequest
from .narrative import (
    NarrativeError,
    generate_findings_summary,
    generate_subject_description,
)

app = FastAPI(title="Mini ESA Draft Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _build_openai_client() -> AsyncOpenAI | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    return AsyncOpenAI(api_key=api_key)


@app.get("/health")
async def health() -> dict[str, str]:
    """Simple liveness probe."""

    return {"status": "ok"}


@app.post("/generate-report", response_class=Response)
async def generate_report(payload: ReportRequest) -> Response:
    """Generate the executive summary PDF for the requested address."""

    radius = payload.radiusMiles or config.DEFAULT_RADIUS_MILES

    try:
        geocode = await geocode_address(payload.address)
        facilities = await fetch_facilities(geocode.latitude, geocode.longitude, radius)
    except GeocodingError as exc:
        raise HTTPException(status_code=400, detail=f"Geocoding failed: {exc}") from exc
    except FacilityFetchError as exc:
        raise HTTPException(status_code=400, detail=f"Facility lookup failed: {exc}") from exc

    client = _build_openai_client()
    description_text = None
    findings_text = None

    if client is not None:
        try:
            description_text, findings_text = await asyncio.gather(
                generate_subject_description(client, geocode),
                generate_findings_summary(client, geocode, facilities),
            )
        except NarrativeError as exc:
            # Fallback to deterministic copy if the LLM call fails.
            description_text = None
            findings_text = None
            app.logger.warning("Narrative generation failed: %s", exc)

    pdf_bytes = build_pdf(
        geocode,
        facilities,
        description_text=description_text,
        findings_text=findings_text,
    )
    headers = {"Content-Disposition": 'attachment; filename="mini-esa-report.pdf"'}
    return Response(content=pdf_bytes, media_type="application/pdf", headers=headers)


if __name__ == "__main__":  # pragma: no cover - convenience for uvicorn launch
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)

