# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# standard library
# ----------------
from typing import Protocol

# ----------------
# own dependencies
# ----------------
from .models import Location


class GeoDistanceService(Protocol):
    def distance(
        self, lat1: float, long1: float, lat2: float, long2, fast: bool = False
    ) -> float: ...


class GeoLocationService(Protocol):
    def geolocate(self, longitude: float, latitude: float) -> Location: ...
