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

# ----------------
# Own dependencies
# ----------------
from lica_geo.ports import DateObsConverter
from lica_geo.errors import TzAwareDatetimeError


class PyTzDateObsConverter(DateObsConverter):
    def naive_local_to_naive_utc(self, naive_local_dt: datetime, timezone: str) -> datetime:
        tzinfo = naive_local_dt.tzinfo
        if tzinfo is not None:
            raise TzAwareDatetimeError(tzinfo)
        tz = pytz.timezone(timezone)
        localized_dt = tz.localize(naive_local_dt)
        utc_dt = localized_dt.astimezone(pytz.utc)
        return utc_dt.replace(tzinfo=None)


    def naive_utc_to_naive_local(self, naive_utc_dt: datetime, timezone: str) -> datetime:
        tzinfo = naive_utc_dt.tzinfo
        if tzinfo is not None:
            raise TzAwareDatetimeError(tzinfo)
        tz = pytz.timezone(timezone)
        utc_dt = pytz.utc.localize(naive_utc_dt)
        local_dt = utc_dt.astimezone(tz)
        return local_dt.replace(tzinfo=None)
