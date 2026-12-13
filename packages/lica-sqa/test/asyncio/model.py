from datetime import date

from sqlalchemy import Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from lica_sqa.asyncio import AsyncModel

"""
In this example we use ther 'AsyncModel' mixin as the declarative base
We can use lazy loading with 'await obj awaitable_attrs.xxxxx'
However to be mostly portable with an no-async counterpart
it is recommeded to use 'selectinload', `joinedload' and session.refresh(obj, attributes=[...])
instead
See the examples in the tests.

Although this model is fine, we recoomedn using 'Model' instead of AsyncModel, since it allwos to
write a datamodel without comminiting to asyncio/nin-async flavours of processing functions.
"""

class Actor(AsyncModel):
    __tablename__ = "actor_t"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]

    movies: Mapped[list["Casting"]] = relationship(back_populates="actor")


class Movie(AsyncModel):
    __tablename__ = "movie_t"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]

    actors: Mapped[list["Casting"]] = relationship(back_populates="movie")


class Casting(AsyncModel):
    __tablename__ = "casting_t"

    id: Mapped[int] = mapped_column(primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("actor_t.id"))
    movie_id: Mapped[int] = mapped_column(ForeignKey("movie_t.id"))
    started_on: Mapped[date] = mapped_column(Date)
    ended_on: Mapped[date] = mapped_column(Date)
    actor: Mapped[Actor] = relationship(back_populates="movies")
    movie: Mapped[Movie] = relationship(back_populates="actors")
