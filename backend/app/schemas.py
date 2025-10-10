"""API request and response schemas."""

from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field


class ReportRequest(BaseModel):
    """Schema for the `/generate-report` endpoint."""

    address: str = Field(..., min_length=1, description="Street address for the subject property.")
    radiusMiles: Optional[float] = Field(
        None,
        gt=0,
        description="Search radius in miles for nearby facilities (defaults to 0.5 miles).",
    )


