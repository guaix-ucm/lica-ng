# conftest.py
import logging
from datetime import date

import pytest
import pytest_asyncio

from lica_sqa import Model
from lica_sqa.asyncio import  AsyncSession, LicaSqaError
from lica_sqa.asyncio.adapters.decouple import AsyncDcplDatabase

from .model import Actor, Casting, Movie

log = logging.getLogger(__name__)


def populate(session: AsyncSession):
    """
    * Robert De Niro y Al Pacino coinciden en The Godfather Part II y Heat.
    * Meryl Streep aparece sola en el ejemplo en Sophie's Choice.
    * Denzel Washington no aparece en ninguna película del ejemplo.
    * Jaws queda como película sin ningún Casting asociado.
    """
    robert = Actor(name="Robert De Niro")
    al = Actor(name="Al Pacino")
    meryl = Actor(name="Meryl Streep")
    denzel = Actor(name="Denzel Washington")
    godfather_2 = Movie(title="The Godfather Part II")
    heat = Movie(title="Heat")
    sophies_choice = Movie(title="Sophie's Choice")
    jaws = Movie(title="Jaws")
    session.add_all(
        [
            robert,
            al,
            meryl,
            denzel,
            godfather_2,
            heat,
            sophies_choice,
            jaws,
        ]
    )
    session.add_all(
        [
            Casting(
                actor=robert,
                movie=godfather_2,
                started_on=date(1973, 10, 1),
                ended_on=date(1974, 6, 30),
            ),
            Casting(
                actor=al,
                movie=godfather_2,
                started_on=date(1973, 10, 1),
                ended_on=date(1974, 6, 30),
            ),
            Casting(
                actor=robert,
                movie=heat,
                started_on=date(1994, 3, 1),
                ended_on=date(1994, 8, 31),
            ),
            Casting(
                actor=al,
                movie=heat,
                started_on=date(1994, 3, 1),
                ended_on=date(1994, 8, 31),
            ),
            Casting(
                actor=meryl,
                movie=sophies_choice,
                started_on=date(1981, 9, 1),
                ended_on=date(1982, 2, 28),
            ),
        ]
    )


@pytest_asyncio.fixture()
async def database():
    db = None
    try:
        db = AsyncDcplDatabase("TEST_DATABASE_URL", "sqlite+aiosqlite:///:memory:")
        db.init()
        log.info("Creating data model")
        async with db.engine.begin() as conn:  # pyright: ignore[reportOptionalMemberAccess]
            await conn.run_sync(Model.metadata.create_all)
        async with db.session() as session, session.begin():
            populate(session)
        yield db
    except LicaSqaError as e:
        log.error(e)
    finally:
        if db is not None and db.engine is not None:
           await db.engine.dispose()
