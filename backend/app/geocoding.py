"""Utilities for geocoding addresses using OpenStreetMap Nominatim."""

from __future__ import annotations

from typing import Any

import httpx

from . import config
from .models import GeocodeResult


class GeocodingError(RuntimeError):
    """Raised when the geocoding service fails or returns no results."""


async def geocode_address(address: str) -> GeocodeResult:
    """Resolve an address string into latitude/longitude coordinates."""

    if not address.strip():
        raise GeocodingError("address must not be empty")

    headers = {"User-Agent": config.GEOCODER_USER_AGENT}
    params = {"format": "json", "limit": "1", "q": address}

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(config.GEOCODER_URL, params=params, headers=headers)
        response.raise_for_status()
        payload: list[dict[str, Any]] = response.json()

    if not payload:
        raise GeocodingError("no geocoding results returned")

    first = payload[0]
    return GeocodeResult(
        address=first.get("display_name", address),
        latitude=float(first["lat"]),
        longitude=float(first["lon"]),
    )


