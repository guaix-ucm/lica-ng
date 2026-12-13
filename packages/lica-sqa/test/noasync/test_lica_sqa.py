# conftest.py
import logging
from datetime import date

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload, selectinload

from lica_sqa import LicaSqaError
from lica_sqa.adapters.decouple import DcplDatabase, Session

from .model import Actor, Casting, Model, Movie

log = logging.getLogger(__name__)


def test_lica_sqa_1(database):
    with database.session() as session:
        query = select(Casting).options(
            joinedload(Casting.actor),
            joinedload(Casting.movie),
        )
        result = session.scalars(query).all()
        assert len(result) == 5
        for item in result:
            assert item.actor.name is not None
            assert item.movie.title is not None
            log.info(
                "Actor: %s, Movie %s, worked from %s to %s",
                item.actor.name,
                item.movie.title,
                item.started_on,
                item.ended_on,
            )


def test_lica_sqa_2(database):
    with database.session() as session:
        query = select(Casting)
        castings = session.scalars(query).all()
        assert len(castings) == 5
        for casting in castings:
            session.refresh(casting, attribute_names=["actor", "movie"])
            log.info(
                "Actor: %s, Movie %s, worked from %s to %s",
                casting.actor.name,
                casting.movie.title,
                casting.started_on,
                casting.ended_on,
            )


def test_lica_sqa_3(database):
    with database.session() as session:
        query = select(Actor).options(
            selectinload(Actor.movies).selectinload(Casting.movie),
        )
        actors = session.scalars(query).all()
        for actor in actors:
            for casting in actor.movies:
                log.info("Actor: %s, Movie %s", actor.name, casting.movie.title)
        assert len(actors) == 4

def test_lica_sqa_4(database):
    with database.session() as session:
        query = select(Movie).options(
            selectinload(Movie.actors).selectinload(Casting.actor),
        )
        movies = session.scalars(query).all()
        for movie in movies:
            for casting in movie.actors:
                log.info("Movie: %s, Actor %s", movie.title, casting.actor.name)
        assert len(movies) == 4
