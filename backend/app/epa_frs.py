"""Client for querying the EPA Facility Registry Service ArcGIS endpoint."""

from __future__ import annotations

import json
import math
from typing import Any

import httpx

from . import config
from .models import Facility


class FacilityFetchError(RuntimeError):
    """Raised when the FRS service cannot be queried."""


def _haversine_miles(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute the great-circle distance between two points in miles."""

    r_km = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return (r_km * c) * 0.621371


async def fetch_facilities(latitude: float, longitude: float, radius_miles: float) -> list[Facility]:
    """Retrieve facilities within the given radius using the ArcGIS REST API."""

    if radius_miles <= 0:
        raise FacilityFetchError("radius must be greater than zero")

    geometry = json.dumps({"x": longitude, "y": latitude, "spatialReference": {"wkid": 4326}})
    params = {
        "f": "json",
        "where": "1=1",
        "geometryType": "esriGeometryPoint",
        "geometry": geometry,
        "inSR": "4326",
        "spatialRel": "esriSpatialRelIntersects",
        "distance": str(radius_miles),
        "units": "esriSRUnit_StatuteMile",
        "outFields": "REGISTRY_ID,PRIMARY_NAME,LOCATION_ADDRESS,CITY_NAME,STATE_CODE,POSTAL_CODE,PGM_SYS_ACRNM,LATITUDE83,LONGITUDE83",
        "returnGeometry": "false",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(config.EPA_FRS_LAYER_URL, params=params)
        response.raise_for_status()
        payload: dict[str, Any] = response.json()

    features = payload.get("features")
    if "error" in payload or not isinstance(features, list):
        raise FacilityFetchError("invalid response from EPA facility service")

    results: list[Facility] = []
    for item in features:
        attributes = item.get("attributes") or {}
        try:
            fac_lat = float(attributes["LATITUDE83"])
            fac_lon = float(attributes["LONGITUDE83"])
        except (KeyError, TypeError, ValueError) as exc:  # pragma: no cover
            raise FacilityFetchError("facility record missing coordinates") from exc

        distance = _haversine_miles(latitude, longitude, fac_lat, fac_lon)
        results.append(
            Facility(
                registry_id=str(attributes.get("REGISTRY_ID", "")),
                name=str(attributes.get("PRIMARY_NAME", "")),
                address=" ".join(
                    filter(
                        None,
                        [
                            attributes.get("LOCATION_ADDRESS"),
                            attributes.get("CITY_NAME"),
                            attributes.get("STATE_CODE"),
                            attributes.get("POSTAL_CODE"),
                        ],
                    )
                ).strip(),
                program=str(attributes.get("PGM_SYS_ACRNM", "")),
                latitude=fac_lat,
                longitude=fac_lon,
                distance_miles=round(distance, 2),
            )
        )

    results.sort(key=lambda facility: facility.distance_miles)
    return results

