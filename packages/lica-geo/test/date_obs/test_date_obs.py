import logging
from datetime import datetime

import pytest



from lica_geo.errors import TzAwareDatetimeError

log = logging.getLogger(__name__.split(".")[-1])

def test_date_obs_1(converter, utc_naive):
    log.info("converting %s to local", utc_naive.isoformat())
    local_time = converter.naive_utc_to_naive_local(utc_naive, "Europe/Madrid")
    log.info("naive local dt is %s", local_time.isoformat())
    assert local_time.tzinfo is None
    assert local_time == datetime(2000, 1, 1, 1)

def test_date_obs_2(converter, utc_aware):
    log.info("converting %s to local", utc_aware.isoformat())
    with pytest.raises(TzAwareDatetimeError) as excinfo:
        _ = converter.naive_utc_to_naive_local(utc_aware, "Europe/Madrid")
    log.info(excinfo.value)

def test_date_obs_3(converter, local_naive):
    log.info("converting %s to utc", local_naive.isoformat())
    assert local_naive.tzinfo is None
    utc_time = converter.naive_local_to_naive_utc(local_naive, "Europe/Madrid")
    log.info("naive utc dt is %s", utc_time.isoformat())
    assert utc_time.tzinfo is None
    assert utc_time == datetime(1999, 12, 31, 23)

def test_date_obs_4(converter, local_aware):
    log.info("converting %s to utc", local_aware.isoformat())
    with pytest.raises(TzAwareDatetimeError) as excinfo:
        _ = converter.naive_local_to_naive_utc(local_aware, "Europe/Madrid")
    log.info(excinfo.value)
