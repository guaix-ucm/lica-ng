# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# standard library
# ----------------
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("lica-geo")
except PackageNotFoundError:
    __version__ = "0.0.0+dev"

from lica_geo.errors import GeoLocationError, LicaGeoError, NaiveDateTimeError, TzAwareDateTimeError
from lica_geo.models import Location, PopulationCentre
from lica_geo.ports import (
    DateObsConverter,
    GeoAngleConverter,
    GeoDistanceService,
    GeoLocationService,
)

__all__ = [
    "GeoLocationService",
    "GeoDistanceService",
    "Location",
    "LicaGeoError",
    "GeoLocationError",
    "DateObsConverter",
    "PopulationCentre",
    "TzAwareDateTimeError",
    "NaiveDateTimeError",
    "GeoAngleConverter",
]
