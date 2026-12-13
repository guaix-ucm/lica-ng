# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# standard library
# ----------------
# ----------------------------------------------------------------------
# Copyright (c) 2026
#
# See the LICENSE file for details
# see the AUTHORS file for authors
# ----------------------------------------------------------------------

# --------------------
# System wide imports
# -------------------

import logging
from typing import Any

from geopy.adapters import AioHTTPAdapter  # pyright: ignore[reportMissingImports]
from geopy.extra.rate_limiter import AsyncRateLimiter  # pyright: ignore[reportMissingImports]
from geopy.geocoders import Nominatim  # pyright: ignore[reportMissingImports]
from geopy.location import Location  as GeoPyLocation # pyright: ignore[reportMissingImports]
from timezonefinder import TimezoneFinder  # pyright: ignore[reportMissingImports]

# -----------
# Own imports
# -----------
from lica_geo.models import Location
from lica_geo.adapters.geopy.common import handle_metadata, MIN_DELAY_SECONDS, MAX_RETRIES, ERROR_WAIT_SECONDS
from lica_geo.asyncio.ports import GeoLocationService
from lica_geo.errors import GeoLocationError


# ----------------
# Global variables
# ----------------
tzfinder = TimezoneFinder()
log = logging.getLogger(__name__.split(".")[-1])


async def _reverse_with_nominatim(query: str) -> GeoPyLocation | None:
    async with Nominatim(
        user_agent="STARS4ALL project",
        adapter_factory=AioHTTPAdapter,
    ) as geolocator:
        return await geolocator.reverse(query, language=False)  # pyright: ignore[reportGeneralTypeIssues]


_reverse_locator = AsyncRateLimiter(
    _reverse_with_nominatim,
    min_delay_seconds=1,
    max_retries=3,
    error_wait_seconds=3,
)


async def nominatim_geolocate(
    longitude: float,
    latitude: float,
) -> dict[str, Any] | None:
    location = await _reverse_locator(f"{latitude}, {longitude}")
    if location is None:
        log.error(
            "Nominatim didn't find a location for longitude=%s, latitude=%s",
            longitude,
            latitude,
        )
        return None
    metadata = location.raw["address"]
    return handle_metadata(longitude, latitude, metadata)


class NominatimGeolocator(GeoLocationService):
    async def geolocate(self, longitude: float, latitude: float) -> Location:
        result = await nominatim_geolocate(longitude, latitude)
        if result is None:
            raise GeoLocationError(f"({longitude}, {latitude})")
        location = Location(
            longitude=longitude,
            latitude=latitude,
            masl=result["masl"],
            place=result["place"],
            place_type=result["place_type"],
            population_centre=result["pop_centre"],
            population_centre_type=result["pop_centre_type"],
            sub_region=result["sub_region"],
            sub_region_type=result["sub_region_type"],
            region=result["region"],
            country=result["country"],
            timezone=result["timezone"],
            comment=result["comment"],
        )
        return location
