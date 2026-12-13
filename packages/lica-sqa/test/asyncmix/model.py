from datetime import date

from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lica_sqa.asyncio import Model

"""
In this example we use ther regular SQLAlchemy 'Model' as the declarative base
However, we will perform I/O with asyncio functionc methods.
This only works if we do not load xxxx relationship with 'await obj awaitable_attrs.xxxxx'
We must use the session object, which is indeed an AsyncSession object
See the examples in the tests.

This is the best strategy for we can share a single datamodel, inheriting from Model,
and we can write asyncio or non-async applicaions around it, depending on the circunstances.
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
