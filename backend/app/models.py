"""Data models for the Mini ESA Draft Generator."""

from __future__ import annotations

from pydantic import BaseModel, Field


class GeocodeResult(BaseModel):
    """Latitude and longitude for a geocoded address."""

    address: str = Field(..., description="Normalized address returned by the geocoder.")
    latitude: float = Field(..., description="Latitude in decimal degrees.")
    longitude: float = Field(..., description="Longitude in decimal degrees.")


class Facility(BaseModel):
    """Regulated facility record from the EPA FRS dataset."""

    registry_id: str = Field(..., description="Facility Registry Service identifier.")
    name: str = Field(..., description="Facility name from FRS.")
    address: str = Field(..., description="Mailing or site address from FRS.")
    program: str = Field(..., description="Program acronym indicating the regulatory dataset.")
    latitude: float = Field(..., description="Facility latitude in decimal degrees.")
    longitude: float = Field(..., description="Facility longitude in decimal degrees.")
    distance_miles: float = Field(..., description="Haversine distance from the subject property in miles.")


