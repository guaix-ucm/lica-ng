# ----------------------------------------------------------------------
# Copyright (c) 2026
#
# See the LICENSE file for details
# see the AUTHORS file for authors
# ----------------------------------------------------------------------

import logging
from typing import Any, Final

from timezonefinder import TimezoneFinder  # pyright: ignore[reportMissingImports]

from lica_geo.models import Place, PopulationCentre

# ---------
# Constants
# ---------

MIN_DELAY_SECONDS: Final[int] = 1
MAX_RETRIES: Final[int] = 3
ERROR_WAIT_SECONDS: Final[int] =3

# ----------------
# Global variables
# ----------------
tzfinder = TimezoneFinder()


log = logging.getLogger(__name__.split(".")[-1])


def handle_metadata(longitude: float, latitude: float, metadata) -> dict[str, Any] | None:
    result: dict[str, Any] = {}
    result["latitude"] = latitude
    result["longitude"] = longitude
    result["masl"] = None # we don't know yet how to estimate this
    found = False
    for place_type in Place:
        try:
            result["place"] = metadata[place_type.value]
        except KeyError:
            continue
        else:
            found = True
            if place_type == Place.ROAD  and metadata.get("house_number"):
                result["place"] = metadata[place_type.value] + ", " + metadata["house_number"]
                result["place_type"] = Place.ROAD_HOUSE
            else:
                result["place_type"] = place_type
            break
    if found:
        log.info("geolocated place name proposal: '%s' (%s)", result["place"], result["place_type"])
    else:
        result["place"] = None
        result["place_type"] = None
        log.warning("No valid Nominatim place name to suggest")

    for location_type in [loc.value for loc in PopulationCentre]:  # Village, town, city, etc.
        try:
            result["pop_centre"] = metadata[location_type]
            result["pop_centre_type"] = PopulationCentre(location_type)
        except KeyError:
            result["pop_centre"] = None
            result["pop_centre_type"] = None
            continue
        else:
            found = True
            break
    if found:
        log.info(
            "geolocated population centre name proposal: '%s' (%s)",
            result["pop_centre"],
            result["pop_centre_type"],
        )
    else:
        log.warning("No valid Nominatim population centre name to suggest")

    for province_type in ("state_district", "province"):
        try:
            result["sub_region"] = metadata[province_type]
            result["sub_region_type"] = province_type
        except KeyError:
            result["sub_region"] = None
            result["sub_region_type"] = None
            continue
        else:
            found = True
            break
    if found:
        log.info(
            "geolocated sub_region name proposal: '%s' (%s)",
            result["sub_region"],
            result["sub_region_type"],
        )
    else:
        log.warning("No valid Nominatim sub_region name to suggest")
    result["region"] = metadata.get("state", None)
    result["region_type"] = "state"
    log.info("geolocated region name proposal: '%s' (%s)", result["region"], result["region_type"])
    result["country"] = metadata.get("country", None)
    log.info("geolocated country proposal: '%s'", result["country"])
    result["timezone"] = tzfinder.timezone_at(lng=longitude, lat=latitude)
    log.info("TZFinder suggested the following timezone: '%s'", result["timezone"])
    result["comment"] = "Geolocated with Nominatim"
    # fixes unknown population centre
    if result["pop_centre"] is None:
        for item, kind in (
            (result["sub_region"], result["sub_region_type"]),
            (result["region"], result["region_type"]),
        ):
            if item is not None:
                result["pop_centre"] = item
                result["pop_centre_type"] = kind or "subregion"  # Never happens with "region"
                log.warning(
                    "fallback population centre proposal: '%s' ('%s')",
                    result["pop_centre"],
                    result["pop_centre_type"],
                )
                break
    return result
