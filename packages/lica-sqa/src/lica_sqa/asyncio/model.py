# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ---------------------
# Third party libraries
# ---------------------
from sqlalchemy.ext.asyncio import AsyncAttrs  # pyright: ignore[reportMissingImports]
from sqlalchemy.orm import DeclarativeBase  # pyright: ignore[reportMissingImports]

# ---------------
# our own imports
# ---------------
from lica_sqa.metadata import metadata
from lica_sqa.model import Model # re-exports models


class AsyncModel(AsyncAttrs, DeclarativeBase):
    """The Base class all of our models must derive for lazy model loading
    using the awaitable attrs feature

    (i.e ets = await user.awaitable_attrs.books)

    """

    metadata = metadata


__all__ = ["Model", "AsyncModel"]
