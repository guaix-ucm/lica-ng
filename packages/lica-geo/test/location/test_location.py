import logging
import math

import pytest

from lica_geo.errors import GeoLocationError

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


def test_location_search_3(geolocator, nowhere_form):
    log.info("geolocating %s", nowhere_form.place)
    with pytest.raises(Exception) as excinfo:
        _ = geolocator.geolocate(nowhere_form.longitude, nowhere_form.latitude)
    assert excinfo.type is GeoLocationError


@pytest.mark.asyncio
async def test_location_search_4(asyncgeolocator, nowhere_form):
    log.info("geolocating %s", nowhere_form.place)
    with pytest.raises(Exception) as excinfo:
        _ = await asyncgeolocator.geolocate(nowhere_form.longitude, nowhere_form.latitude)
    assert excinfo.type is GeoLocationError


def test_distance(geometer, fisicas_form, astrohenares_form):
    log.info("calculating distance between %s and %s", fisicas_form.place, astrohenares_form.place)
    distance1 = geometer.distance(
        fisicas_form.latitude,
        fisicas_form.longitude,
        astrohenares_form.latitude,
        astrohenares_form.longitude,
        fast=True,
    )
    log.info("distance is %s", distance1)
    distance2 = geometer.distance(
        fisicas_form.latitude,
        fisicas_form.longitude,
        astrohenares_form.latitude,
        astrohenares_form.longitude,
        fast=False,
    )
    log.info("distance is %s", distance2)
    diff = math.fabs(distance1 - distance2)
    log.info("difference of distances is %s", diff)
    assert diff <= 50
