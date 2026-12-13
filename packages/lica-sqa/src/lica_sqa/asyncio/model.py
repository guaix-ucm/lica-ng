# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ---------------------
# Third party libraries
# ---------------------
from sqlalchemy import MetaData  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import DeclarativeBase  # pyright: ignore[reportMissingImports]
from sqlalchemy.ext.asyncio import AsyncAttrs  # pyright: ignore[reportMissingImports]

# ---------------
# our own imports
# ---------------
from lica_sqa.metadata import metadata

class Model(DeclarativeBase):
    """The Base class all of our models must derive.
    This is valid for both sync/async database I/O
    as long as it does not access directly to relationships
    (i.e ets = await user.awaitable_attrs.books)

    AsyncIO can be done with Model using an AsyncSession object and:
    1) session.selectinload(User.books)
    2) await session.refresh(
                user, attribute_names=["books"]
            )
    3)  query = select(ReadBooks).options(
                    joinedload(ReadBooks.othertable),

    """

    metadata: MetaData = metadata


__all__ = ["Model"]

class AsyncModel(AsyncAttrs, DeclarativeBase):
    """The Base class all of our models must derive for lazy model loading
    using the awaitable attrs feature

    (i.e ets = await user.awaitable_attrs.books)

    """

    metadata: MetaData = metadata
