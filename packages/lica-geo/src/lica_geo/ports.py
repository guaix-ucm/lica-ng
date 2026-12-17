# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# standard library
# ----------------
from datetime import datetime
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

    def local_to_utc(self, local_dt: datetime) -> datetime:
        """Expects a tz-aware local dt, returns tz-aware utc dt"""
        ...

    def utc_to_local(self, utc_dt: datetime, timezone: str) -> datetime:
        """Expects a tz-aware utc dt, returns tz-aware local dt"""
        ...

class GeoAngleConverter(Protocol):
    def to_decimal_degrees(self, sexag_coord: str) -> float:
        """Converts a "DD MM SS" space separated coordinate into decimal degrees value"""
        ...
