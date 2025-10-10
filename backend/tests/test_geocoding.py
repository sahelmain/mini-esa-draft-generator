from __future__ import annotations

import pytest

from app.geocoding import GeocodingError, geocode_address


@pytest.mark.asyncio
async def test_geocode_address_success(httpx_mock):
    httpx_mock.add_response(
        json=[
            {
                "display_name": "5810 W Flagler St, Miami, FL 33144, USA",
                "lat": "25.7706034",
                "lon": "-80.2902",
            }
        ]
    )

    result = await geocode_address("5810 W Flagler St, Miami, FL 33144, USA")

    assert result.address.startswith("5810 W Flagler")
    assert result.latitude == pytest.approx(25.7706034)
    assert result.longitude == pytest.approx(-80.2902)


@pytest.mark.asyncio
async def test_geocode_address_empty_raises():
    with pytest.raises(GeocodingError):
        await geocode_address("   ")


