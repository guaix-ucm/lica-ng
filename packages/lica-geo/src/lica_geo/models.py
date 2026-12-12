# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
from dataclasses import dataclass
from enum import StrEnum

# As returned by Nominatim search
class PopulationCentre(StrEnum):
    VILLAGE = "village"
    MUNICIP = "municipality"
    TOWN = "town"
    CITY = "city"
    # For isolated places in the middle of nowhere, we must reoslve to something ...
    PROVINCE = "province"
    SUBREGION = "subregion"
    REGION = "region"
    STATE_DISTRICT = "state-district"
    STATE = "state"

class Place(StrEnum):
    LEISURE = "leisure"
    AMENITY = "amenity"
    TOURISM = "tourism"
    BUILDING = "building"
    ROAD = "road"
    HAMLET = "hamlet"
    ROAD_HOUSE = "road + house_number"

@dataclass(frozen=True)
class Location:
    longitude: float
    latitude: float
    masl: float | None
    place: str
    place_type: Place
    population_centre: str
    population_centre_type: PopulationCentre
    sub_region: str | None
    sub_region_type: str | None
    region: str | None
    country: str
    timezone: str
    comment: str
