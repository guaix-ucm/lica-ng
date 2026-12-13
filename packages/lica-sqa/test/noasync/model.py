from datetime import date

from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lica_sqa import Model

"""
In this example we use ther regular SQLAlchemy 'Model' as the declarative base
We can use lazy loading. However to be mostly portable with an async counterpart
it is recommeded to use 'selectinload', `joinedload' and session.refresh(obj, attributes=[...])
See the examples in the tests.

We recomend always using the 'Model' class as the declarative base. It keeps the door open
for asyncio functions as well.
"""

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
