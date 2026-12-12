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
from ..models import Location

class AsyncGeoLocationService(Protocol):
    async def geolocate(self, longitude: float, latitude: float) -> Location: ...
