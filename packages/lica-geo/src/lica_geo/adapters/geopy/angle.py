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

from geopy.point import Point

# -----------
# Own imports
# -----------
from lica_geo.errors import InvalidSexagValueError
from lica_geo.ports import GeoAngleConverter

# ----------------
# Global variables
# ----------------
log = logging.getLogger(__name__.split(".")[-1])

class GeoPyAngleConverter(GeoAngleConverter):
    def to_decimal_degrees(self, sexag_coord: str) -> float:
        try:
            degrees, minutes, seconds = map(float, sexag_coord.split())
            angle = Point.parse_degrees(degrees, minutes, seconds)
        except Exception as excp:
            raise InvalidSexagValueError(sexag_coord) from excp
        else:
            return angle
