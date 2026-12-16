# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# Standard library
# ----------------
from datetime import datetime

# ---------------------
# Third party libraries
# ---------------------
import pytz

from lica_geo.errors import NaiveDateTimeError, TzAwareDateTimeError

# ----------------
# Own dependencies
# ----------------
from lica_geo.ports import DateObsConverter


class PyTzDateObsConverter(DateObsConverter):
    def naive_local_to_naive_utc(self, naive_local_dt: datetime, timezone: str) -> datetime:
        tzinfo = naive_local_dt.tzinfo
        if tzinfo is not None:
            raise TzAwareDateTimeError(tzinfo)
        tz = pytz.timezone(timezone)
        localized_dt = tz.localize(naive_local_dt, is_dst=None)
        utc_dt = localized_dt.astimezone(pytz.utc)
        return utc_dt.replace(tzinfo=None)

    def naive_utc_to_naive_local(self, naive_utc_dt: datetime, timezone: str) -> datetime:
        tzinfo = naive_utc_dt.tzinfo
        if tzinfo is not None:
            raise TzAwareDateTimeError(tzinfo)
        tz = pytz.timezone(timezone)
        utc_dt = pytz.utc.localize(naive_utc_dt ,is_dst=None)
        local_dt = utc_dt.astimezone(tz)
        return local_dt.replace(tzinfo=None)

    def local_to_utc(self, local_dt: datetime, timezone: str) -> datetime:
        """Expects a tz-aware local dt, returns tz-aware utc dt"""
        tzinfo = local_dt.tzinfo
        if tzinfo is None:
            raise NaiveDateTimeError()
        return local_dt.astimezone(pytz.utc)

    def utc_to_local(self, utc_dt: datetime, timezone: str) -> datetime:
        """Expects a tz-aware utc dt, returns tz-aware local dt"""
        tzinfo = utc_dt.tzinfo
        if tzinfo is None:
            raise NaiveDateTimeError()
        tz = pytz.timezone(timezone)
        return utc_dt.astimezone(tz)
