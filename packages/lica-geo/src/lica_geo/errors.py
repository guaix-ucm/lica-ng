# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
class LicaGeoError(Exception):
    """LICA Geo/Time base Error"""

    def __str__(self):
        msg = self.__doc__
        return f"{msg}: {self.args[0]}." if self.args else f"{msg}."


class GeoLocationError(LicaGeoError):
    """(Long, Lat) coordinates could not be geolocated"""

class TzAwareDatetimeError(LicaGeoError):
    """datetime is not naive, has tzinfo information"""
