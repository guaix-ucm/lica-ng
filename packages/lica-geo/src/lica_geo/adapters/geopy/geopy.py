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

from geopy.distance import geodesic, great_circle  # pyright: ignore[reportMissingImports]
from geopy.extra.rate_limiter import RateLimiter  # pyright: ignore[reportMissingImports]
from geopy.geocoders import Nominatim  # pyright: ignore[reportMissingImports]
from geopy.location import Location as GeoPyLocation  # pyright: ignore[reportMissingImports]
from timezonefinder import TimezoneFinder  # pyright: ignore[reportMissingImports]

# -----------
# Own imports
# -----------
from lica_geo.adapters.geopy.common import handle_metadata, MIN_DELAY_SECONDS, MAX_RETRIES, ERROR_WAIT_SECONDS
from lica_geo.errors import GeoLocationError
from lica_geo.models import Location
from lica_geo.ports import GeoDistanceService, GeoLocationService

# ----------------
# Global variables
# ----------------
tzfinder = TimezoneFinder()
log = logging.getLogger(__name__.split(".")[-1])


def _reverse_with_nominatim(query: str) -> GeoPyLocation | None:
    with Nominatim(user_agent="STARS4ALL project") as geolocator:
        return geolocator.reverse(query, language=False)  # pyright: ignore[reportGeneralTypeIssues]


_reverse_locator = RateLimiter(
    _reverse_with_nominatim,
    min_delay_seconds=MIN_DELAY_SECONDS,
    max_retries=MAX_RETRIES,
    error_wait_seconds=ERROR_WAIT_SECONDS,
)


def nominatim_geolocate(
    longitude: float,
    latitude: float,
) -> dict[str, Any] | None:
    location = _reverse_locator(f"{latitude}, {longitude}")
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
    def geolocate(self, longitude: float, latitude: float) -> Location:
        result = nominatim_geolocate(longitude, latitude)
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


class GeoPyDistanceService(GeoDistanceService):
    def distance(self, lat1: float, long1: float, lat2: float, long2, fast: bool = False) -> float:
        if fast:
            return geodesic((lat1, long1), (lat2, long2)).meters
        else:
            return great_circle((lat1, long1), (lat2, long2)).meters
