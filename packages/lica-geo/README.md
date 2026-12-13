# lica-geo

## Introduction

`lica-geo` is a small geolocation and time-conversion service layer for LICA Python applications. It defines protocol-based interfaces for reverse geocoding, distance calculation, and conversion between naive local and naive UTC datetimes, and supplies adapters built on GeoPy, TimezoneFinder, and pytz.

The package keeps application code dependent on the `GeoLocationService`, `GeoDistanceService`, and `DateObsConverter` contracts. Concrete behaviour is provided by adapters, so applications can use synchronous or asynchronous geolocation without changing their own interfaces.

## Installation

Install `lica-geo` from the package index used by your environment:

```bash
pip install lica-geo
```

or add it to your `pyproject.toml`:

```toml
[project]
dependencies = [
    "lica-geo",
]
```

The base package is **just the contracts** and has no mandatory third-party dependencies. 
Install the `geo` extra for geolocation and distance services:

```toml
[project]
dependencies = [
    "lica-geo[geo]",
]
```

The `geo` extra includes `pytz`, `geopy`, `timezonefinder`, and `aiohttp`. The last one is required by the asynchronous GeoPy adapter.

For time conversion only, install the `time` extra:

```toml
[project]
dependencies = [
    "lica-geo[time]",
]
```

## Interfaces

`lica-geo` defines its contracts with `typing.Protocol`. Adapters do not need to inherit from the protocols explicitly; they only need to implement the required methods.

### Geolocation

```python
from typing import Protocol

from lica_geo.models import Location


class GeoLocationService(Protocol):
    def geolocate(self, longitude: float, latitude: float) -> Location: ...
```

The asynchronous variant has the same method with an `async` definition:

```python
from typing import Protocol

from lica_geo.models import Location


class GeoLocationService(Protocol):
    async def geolocate(self, longitude: float, latitude: float) -> Location: ...
```

### Distance calculation

```python
from typing import Protocol


class GeoDistanceService(Protocol):
    def distance(
        self,
        lat1: float,
        long1: float,
        lat2: float,
        long2: float,
        fast: bool = False,
    ) -> float: ...
```

### Date and time conversion

`DateObsConverter` converts between naive local datetimes and naive UTC datetimes. This is useful for databases, such as SQLite, that do not preserve timezone information in their native datetime types.

```python
from datetime import datetime
from typing import Protocol


class DateObsConverter(Protocol):
    def naive_local_to_naive_utc(
        self,
        naive_local_dt: datetime,
        timezone: str,
    ) -> datetime: ...

    def naive_utc_to_naive_local(
        self,
        naive_utc_dt: datetime,
        timezone: str,
    ) -> datetime: ...
```

Both methods expect a naive `datetime`. If the input has `tzinfo`, the adapter raises `TzAwareDatetimeError`.

## Adapters

| Adapter | Module | Extra | Description |
|---|---|---|---|
| `NominatimGeolocator` | `lica_geo.adapters.geopy` | `geo` | Synchronous reverse geocoding through Nominatim. |
| `NominatimGeolocator` | `lica_geo.asyncio.adapters.geopy` | `geo` | Asynchronous reverse geocoding through Nominatim and `AioHTTPAdapter`. |
| `GeoPyDistanceService` | `lica_geo.adapters.geopy` | `geo` | Calculates distances with GeoPy's `geodesic` or `great_circle` functions. |
| `PyTzDateObsConverter` | `lica_geo.adapters.pytz` | `time` | Converts naive local and UTC datetimes using pytz timezones. |

The Nominatim adapters use the user agent `STARS4ALL project` and apply rate limiting with one second between requests, three retries, and a three second wait after an error.

## Models

`Location` is a frozen dataclass containing the result of a reverse geocoding operation:

```python
from dataclasses import dataclass

from lica_geo.models import Place, PopulationCentre


@dataclass(frozen=True)
class Location:
    longitude: float
    latitude: float
    masl: float | None
    place: str
    place_type: Place
    population_centre: str
    population_centre_type: PopulationCentre
    sub_region: str | None
    sub_region_type: str | None
    region: str | None
    country: str
    timezone: str
    comment: str
```

`Place` describes the kind of place returned by Nominatim, such as a road, building, or amenity. `PopulationCentre` describes settlement types such as village, town, city, province, or region.

## Usage example

### Synchronous reverse geocoding

```python
from lica_geo.adapters.geopy import NominatimGeolocator

geolocator = NominatimGeolocator()
location = geolocator.geolocate(-3.728675, 40.4508601)

print(location.place)
print(location.country)
print(location.timezone)
```

The arguments are longitude and latitude, in that order.

### Asynchronous reverse geocoding

```python
import asyncio

from lica_geo.asyncio.adapters.geopy import NominatimGeolocator


async def main() -> None:
    geolocator = NominatimGeolocator()
    location = await geolocator.geolocate(-3.728675, 40.4508601)
    print(location.place)


if __name__ == "__main__":
    asyncio.run(main())
```

### Distance calculation

```python
from lica_geo.adapters.geopy import GeoPyDistanceService

geometer = GeoPyDistanceService()
distance = geometer.distance(
    40.4508601,
    -3.728675,
    40.4203543,
    -3.5572671,
)

print(f"Distance: {distance / 1000:.2f} Km")
```

`fast=True` uses `geodesic`; `fast=False` uses `great_circle`.

### Date conversion

```python
from datetime import datetime

from lica_geo.adapters.pytz import PyTzDateObsConverter

converter = PyTzDateObsConverter()
utc_time = converter.naive_local_to_naive_utc(
    datetime(2000, 1, 1),
    "Europe/Madrid",
)

print(utc_time)  # 1999-12-31 23:00:00
```

## Errors

All package-specific exceptions derive from `LicaGeoError`:

- `GeoLocationError` indicates that a pair of coordinates could not be geolocated.
- `TzAwareDatetimeError` indicates that a datetime expected to be naive already contains `tzinfo`.

```python
from lica_geo.errors import GeoLocationError, LicaGeoError, TzAwareDatetimeError
```

## Logging

The package uses the standard `logging` module. Each adapter creates a module-level logger, but `lica-geo` does not install handlers or configure global logging. Applications can configure logging in the usual way:

```python
import logging

logging.basicConfig(level=logging.INFO)
```

## Requirements

- Python 3.12 or later
- `pytz` for date and time conversion
- `geopy` and `timezonefinder` for geolocation
- `aiohttp` for asynchronous Nominatim access
