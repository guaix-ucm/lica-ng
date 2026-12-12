from datetime import datetime, timezone, timedelta

import pytest

from lica_geo.ports import DateObsConverter
from lica_geo.adapters.pytz import PyTzDateObsConverter

@pytest.fixture()
def converter() -> DateObsConverter:
    return PyTzDateObsConverter()

@pytest.fixture()
def utc_naive() -> datetime:
    return datetime(year=2000, month=1, day=1)


@pytest.fixture()
def local_naive() -> datetime:
    return datetime(year=2000, month=1, day=1)


@pytest.fixture()
def utc_aware() -> datetime:
    return datetime(year=2000, month=1, day=1, tzinfo=timezone.utc)


@pytest.fixture()
def local_aware() -> datetime:
    return datetime(year=2000, month=1, day=1, tzinfo=timezone(timedelta(hours=3)))
