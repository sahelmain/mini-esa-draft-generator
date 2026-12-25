from __future__ import annotations

import pytest

from app.epa_frs import FacilityFetchError, fetch_facilities


@pytest.mark.asyncio
async def test_fetch_facilities_success(httpx_mock):
    sample_feature = {
        "attributes": {
            "REGISTRY_ID": "110007082735",
            "PRIMARY_NAME": "TROPICAL DRY CLEANER",
            "LOCATION_ADDRESS": "5718 W FLAGLER STREET",
            "CITY_NAME": "MIAMI",
            "STATE_CODE": "FL",
            "POSTAL_CODE": "33144",
            "PGM_SYS_ACRNM": "RCRAINFO",
            "LATITUDE83": 25.77078,
            "LONGITUDE83": -80.28858,
        }
    }

    httpx_mock.add_response(json={"features": [sample_feature]})

    facilities = await fetch_facilities(25.7706034, -80.2902, 0.5)

    assert len(facilities) == 1
    facility = facilities[0]
    assert facility.registry_id == "110007082735"
    assert facility.program == "RCRAINFO"
    assert facility.distance_miles >= 0


@pytest.mark.asyncio
async def test_fetch_facilities_invalid_radius():
    with pytest.raises(FacilityFetchError):
        await fetch_facilities(25.7706034, -80.2902, 0)


@pytest.mark.asyncio
async def test_service_error_is_not_an_empty_result(httpx_mock):
    httpx_mock.add_response(json={"error": {"code": 400, "message": "Bad query"}})

    with pytest.raises(FacilityFetchError):
        await fetch_facilities(25.7706034, -80.2902, 0.5)
