# lica-sqa

## Introduction

`lica-sqa` is a lightweight SQLAlchemy utility layer for day-to-day LICA Python applications. It defines minimal synchronous and asynchronous database interfaces, provides shared declarative-model metadata, and includes adapters that create SQLAlchemy engines and session factories from a configuration value.

The package supports conventional SQLAlchemy ORM models, optional asynchronous models based on `AsyncAttrs`, consistent database-object naming conventions, and a small helper for creating and dropping SQL views. Application code depends only on the `Database` protocol, while the concrete database behaviour is supplied by an adapter.

## Installation

Install `lica-sqa` directly from the `lica-ng` Git repository:

```bash
pip install lica-sqa
```

Or add it to your `pyproject.toml`:

```toml
[project]
dependencies = [
    "lica-sqa",
]
```

The decouple adapter requires the `decouple` extra:

```bash
pip install "lica-sqa[decouple]"
```

For asynchronous applications, enable the `asyncio` extra as well:

```bash
pip install "lica-sqa[asyncio,decouple]"
```

For asynchronous SQLite applications, add an async driver such as `aiosqlite`:

```toml
[project]
dependencies = [
    "lica-sqa[asyncio,decouple]",
    "aiosqlite",
]
```

## Interfaces

`lica-sqa` defines its database contracts using `typing.Protocol`. Adapters do not need to inherit from these protocols explicitly; they only need to provide the required methods.

### Synchronous database

```python
from contextlib import AbstractContextManager
from typing import Protocol

from sqlalchemy.orm import Session


class Database(Protocol):
    """Application software uses this interface as the dependency."""

    def session(self) -> AbstractContextManager[Session]: ...
```

### Asynchronous database

```python
from contextlib import AbstractAsyncContextManager
from typing import Protocol

from sqlalchemy.ext.asyncio import AsyncSession


class Database(Protocol):
    """Application software uses this interface as the dependency."""

    def session(self) -> AbstractAsyncContextManager[AsyncSession]: ...
```

## Adapters

| Adapter        | Module                                  | Extra                           | Description                                                                                                 |
| -------------- | --------------------------------------- | ------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `DcplDatabase` | `lica_sqa.adapters.decouple`            | `sqlalchemy`, `python-decouple` | Creates a synchronous SQLAlchemy engine and session factory from a `python-decouple` configuration value.   |
| `DcplDatabase` | `lica_sqa.asyncio.adapters.decouple`    | `sqlalchemy`, `python-decouple` | Creates an asynchronous SQLAlchemy engine and session factory from a `python-decouple` configuration value. |

Both adapters accept the name of the environment variable or configuration key containing the database URL:

```python
DcplDatabase(env_var: str = "DATABASE_URL", default: str | None = None) -> None
```

Call `init()` before using the adapter. It reads the database URL, creates the engine with `pool_pre_ping=True`, and creates a session factory with `autoflush=False` and `expire_on_commit=False`.

The expected configuration value is a standard SQLAlchemy database URL, for example:

```bash
DATABASE_URL=sqlite:///app.db
```

For an asynchronous SQLite database:

```bash
DATABASE_URL=sqlite+aiosqlite:///app.db
```

### Session usage

The `session()` method returns a context manager that yields a SQLAlchemy session and closes it automatically on exit.

```python
with database.session() as session:
    session.add(obj)
    session.commit()
```

For asynchronous adapters:

```python
async with database.session() as session:
    session.add(obj)
    await session.commit()
```

## Models and metadata

`lica-sqa` provides shared SQLAlchemy `MetaData` objects with a consistent naming convention for indexes, unique constraints, check constraints, foreign keys, and primary keys.

### A model valid for synchronous and asynchronous I/O

We strongly recommend defining the application data model with the regular `Model` base class, even when the application performs asynchronous I/O.

A single model based on `Model` keeps the data layer independent of the sync or async flavour of the processing functions. The same model can then be used with either a synchronous `Session` or an asynchronous `AsyncSession`.

When using `Model` with asynchronous I/O, do not rely on implicit lazy loading through `await obj.awaitable_attrs...`. Instead, load relationships explicitly with `selectinload`, `joinedload`, or `session.refresh(obj, attribute_names=[...])`. This keeps the model portable between synchronous and asynchronous applications.

```python
from sqlalchemy.orm import Mapped, mapped_column

from lica_sqa import Model


class User(Model):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
```

### Asynchronous models

`AsyncModel` is also available for applications that specifically want the `AsyncAttrs` lazy-loading behaviour:

```python
from sqlalchemy.orm import Mapped, mapped_column

from lica_sqa.asyncio import AsyncModel


class User(AsyncModel):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
```

Although `AsyncModel` can be used, `Model` is the recommended default. It allows a single data model to support both synchronous and asynchronous applications.

## Example data model: Actors, Movies, and Casting

The following example follows the model used by `test/asyncmix`. It defines `Actor`, `Movie`, and `Casting`, all inheriting from the regular `Model` class.

```python
from datetime import date

from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lica_sqa import Model


class Actor(Model):
    __tablename__ = "actor_t"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]

    movies: Mapped[list["Casting"]] = relationship(back_populates="actor")


class Movie(Model):
    __tablename__ = "movie_t"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]

    actors: Mapped[list["Casting"]] = relationship(back_populates="movie")


class Casting(Model):
    __tablename__ = "casting_t"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("actor_t.id"))
    movie_id: Mapped[int] = mapped_column(ForeignKey("movie_t.id"))
    started_on: Mapped[date] = mapped_column(Date)
    ended_on: Mapped[date] = mapped_column(Date)

    actor: Mapped[Actor] = relationship(back_populates="movies")
    movie: Mapped[Movie] = relationship(back_populates="actors")
```

The same model can be created through an asynchronous engine:

```python
from lica_sqa import Model
from lica_sqa.asyncio.adapters.decouple import DcplDatabase


database = DcplDatabase("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
database.init()

async with database.engine.begin() as connection:
    await connection.run_sync(Model.metadata.create_all)
```

## Asynchronous queries with the shared model

The following examples mirror the operations in `test/asyncmix/test_lica_sqa.py`. They use an `AsyncSession` with the same `Model`-based data model.

### Load castings with their actor and movie

```python
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from .model import Casting


async with database.session() as session:
    query = select(Casting).options(
        joinedload(Casting.actor),
        joinedload(Casting.movie),
    )
    castings = (await session.scalars(query)).all()

    for casting in castings:
        print(
            casting.actor.name,
            casting.movie.title,
            casting.started_on,
            casting.ended_on,
        )
```

### Refresh relationships explicitly

```python
from sqlalchemy import select

from .model import Casting


async with database.session() as session:
    castings = (await session.scalars(select(Casting))).all()

    for casting in castings:
        await session.refresh(casting, attribute_names=["actor", "movie"])
        print(
            casting.actor.name,
            casting.movie.title,
            casting.started_on,
            casting.ended_on,
        )
```

### Load actors with their castings and movies

```python
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .model import Actor, Casting


async with database.session() as session:
    query = select(Actor).options(
        selectinload(Actor.movies).selectinload(Casting.movie),
    )
    actors = (await session.scalars(query)).all()

    for actor in actors:
        for casting in actor.movies:
            print(actor.name, casting.movie.title)
```

### Load movies with their castings and actors

```python
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from .model import Casting, Movie


async with database.session() as session:
    query = select(Movie).options(
        selectinload(Movie.actors).selectinload(Casting.actor),
    )
    movies = (await session.scalars(query)).all()

    for movie in movies:
        for casting in movie.actors:
            print(movie.title, casting.actor.name)
```

## SQL views

The `view()` helper creates a SQLAlchemy table-like object associated with a SQL view. It registers `CREATE VIEW` and `DROP VIEW` events on the supplied `MetaData`, creating the view only if it does not already exist and dropping it only if it exists.

```python
from sqlalchemy import select

from lica_sqa import metadata, view
from myapp.models import User

user_view = view(
    "user_names",
    metadata,
    select(User.id, User.name),
)
```

The helper is based on the [SQLAlchemy views recipe](https://github.com/sqlalchemy/sqlalchemy/wiki/Views) and has been updated for SQLAlchemy 2.0.

## Logging

Use `sqa_logging()` to configure the verbosity of SQLAlchemy engine logging:

```python
from lica_sqa import sqa_logging

sqa_logging(debug=True)
```

When `debug=True`, the `sqlalchemy.engine` and `aiosqlite` loggers are set to `INFO`. Otherwise, `sqlalchemy.engine` is set to `WARNING`.

## Usage example with the lica-cli package

```python
import sys
from argparse import ArgumentParser, Namespace

from lica_cli import parse_args, run_cli

from lica_sqa import Database
from lica_sqa.adapters.decouple import DcplDatabase

from myapp.models import User
from myprog import __version__

DESCRIPTION = "My program short description"


def add_args(parser: ArgumentParser) -> None:
    """Add extra CLI arguments here."""
    pass


def cli_main(args: Namespace, database: Database) -> None:
    with database.session() as session:
        session.add(User(name="Alice"))
        session.commit()


def main() -> None:
    args = parse_args(add_args, __name__, __version__, DESCRIPTION)

    database: Database = DcplDatabase()
    database.init()

    return_code = run_cli(
        cli_main,
        args,
        __name__,
        __version__,
        database=database,
    )
    sys.exit(return_code)


if __name__ == "__main__":
    main()
```
