import logging
import math

import pytest

from lica_geo import GeoLocationError, GeoLocationService
from lica_geo.adapters.geopy import NominatimGeolocator

log = logging.getLogger(__name__.split(".")[-1])


@pytest.mark.asyncio
async def test_location_search_1(asyncgeolocator, fisicas_form):
    log.info("geolocating %s", fisicas_form.place)
    location = await asyncgeolocator.geolocate(fisicas_form.longitude, fisicas_form.latitude)
    assert location is not None


def test_location_search_2(geolocator, fisicas_form):
    log.info("geolocating %s", fisicas_form.place)
    location = geolocator.geolocate(fisicas_form.longitude, fisicas_form.latitude)
    assert location is not None


def test_distance(geometer, fisicas_form, astrohenares_form):
    log.info("calculating distance between %s and %s", fisicas_form.place, astrohenares_form.place)
    distance1 = geometer.distance(
        fisicas_form.latitude,
        fisicas_form.longitude,
        astrohenares_form.latitude,
        astrohenares_form.longitude,
        fast=True
    )
    log.info("distance is %s", distance1)
    distance2 = geometer.distance(
        fisicas_form.latitude,
        fisicas_form.longitude,
        astrohenares_form.latitude,
        astrohenares_form.longitude,
        fast=False
    )
    log.info("distance is %s", distance2)
    diff = math.fabs(distance1-distance2)
    log.info("difference of distances is %s", diff)
    assert diff <= 50
