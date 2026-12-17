from collections import namedtuple
from datetime import datetime, timezone

import pytest
import pytest_asyncio

from lica_geo import GeoAngleConverter, GeoDistanceService, GeoLocationService
from lica_geo.adapters.geopy import GeoPyAngleConverter, GeoPyDistanceService, NominatimGeolocator
from lica_geo.asyncio.adapters.geopy import NominatimGeolocator as AsyncNominatimGeolocator
from lica_geo.asyncio.ports import GeoLocationService as AsyncGeoLocationService

LocationForm = namedtuple("LocationForm", ["place", "longitude", "latitude"])


@pytest.fixture()
def geoangle() -> GeoAngleConverter:
    return GeoPyAngleConverter()


@pytest.fixture()
def geolocator() -> GeoLocationService:
    return NominatimGeolocator()


@pytest.fixture()
def asyncgeolocator() -> AsyncGeoLocationService:
    return AsyncNominatimGeolocator()


@pytest.fixture()
def geometer() -> GeoDistanceService:
    return GeoPyDistanceService()


@pytest.fixture()
def nowhere_form() -> LocationForm:
    return LocationForm(
        place="Nowhere",
        longitude=0,
        latitude=0,
    )


@pytest.fixture()
def fisicas_form() -> LocationForm:
    return LocationForm(
        place="Facultad de Ciencias Físicas",
        longitude=-3.728675,
        latitude=40.4508601,
    )


@pytest.fixture()
def asaaf_form() -> LocationForm:
    return LocationForm(
        place="Sede ASAAF Facultad de Ciencias Físicas",
        longitude=-3.728675,
        latitude=40.4508602,
    )


@pytest.fixture()
def astrohenares_form() -> LocationForm:
    return LocationForm(
        place="AstroHenares",
        longitude=-3.5572671,
        latitude=40.4203543,
    )


@pytest.fixture()
def aam_form() -> LocationForm:
    return LocationForm(
        place="AAM premises",
        longitude=-3.6989181,
        latitude=40.4681192,
    )
