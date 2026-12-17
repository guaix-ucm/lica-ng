import logging
import math

import pytest

from lica_geo.errors import InvalidSexagValueError


log = logging.getLogger(__name__.split(".")[-1])



def test_angle_converter_1(geoangle):
    log.info("converting good angles")
    angle = geoangle.to_decimal_degrees("00 00 00")
    assert angle == 0.0
    angle = geoangle.to_decimal_degrees("90 00 00")
    assert angle == 90.0
    angle = geoangle.to_decimal_degrees("-90 00 00")
    assert angle == -90.0
    angle = geoangle.to_decimal_degrees("-180 00 00")
    assert angle == -180.0

def test_angle_converter_2(geoangle):
    log.info("converting bad angles")
    with pytest.raises(InvalidSexagValueError):
        _ = geoangle.to_decimal_degrees("90")
    with pytest.raises(InvalidSexagValueError):
        _ = geoangle.to_decimal_degrees("90 0")
    with pytest.raises(InvalidSexagValueError):
        _ = geoangle.to_decimal_degrees("90 0 N")
    with pytest.raises(InvalidSexagValueError):
        _ = geoangle.to_decimal_degrees("90 0 0 N")
    with pytest.raises(InvalidSexagValueError):
        _ = geoangle.to_decimal_degrees("90º 0' 0\"")
