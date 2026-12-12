# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# standard library
# ----------------
from typing import Protocol
from datetime import datetime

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


class DateObsConverter(Protocol):
    """Conversiosn between UTC and Local Time
    Some databases do not store the TZinfo in their bulit-in datatypes (i.e SQLite)
    so we handle conversions using this service, keeping naive datetimes
    """

    def naive_local_to_naive_utc(self, naive_local_dt: datetime, timezone: str) -> datetime:
        """Expects a naive local dt without tzinfo, returns naive utc dt"""
        ...
    def naive_utc_to_naive_local(self, naive_utc_dt: datetime, timezone: str) -> datetime:
         """Expects a naive utc dt without tzinfo, returns naive local dt"""
         ...
