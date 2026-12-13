# ----------------------------------------------------------------------
# Copyright (c) 2026 Rafael Gonzalez.
#
# See the LICENSE file for details
# ----------------------------------------------------------------------
# ----------------
# standard library
# ----------------
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

# ---------------------
# Third party libraries
# ---------------------
import decouple  # pyright: ignore[reportMissingImports]
from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from lica_sqa.errors import DatabaseNotFoundError

# -----------------
# Local dependecies
# -----------------
from lica_sqa.asyncio.ports import Database


class DcplDatabase(Database):
    @staticmethod
    def _set_sqlite_pragma(
        dbapi_connection,
        connection_record,
    ) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    def __init__(self, env_var: str = "DATABASE_URL", default: str | None= None) -> None:
        self._env_var = env_var
        self._engine = None
        self._default = default

    def init(self) -> None:
        url: str = decouple.config(self._env_var, default=self._default)  # pyright: ignore[reportAssignmentType]
        if url is None:
            raise DatabaseNotFoundError(self._env_var)  # pyright: ignore[reportUnreachable]
        self._engine = create_async_engine(
            url,
            pool_pre_ping=True,
            connect_args={"check_same_thread": False},
        )
        self._session_factory = async_sessionmaker(
            self._engine, autoflush=False, expire_on_commit=False
        )
        if url.startswith("sqlite"):
            event.listen(
                self._engine.sync_engine,
                "connect",
                self._set_sqlite_pragma,
            )

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession]:
        async with self._session_factory() as _session:
            yield _session

    @property
    def engine(self) -> AsyncEngine | None:
        return self._engine


__all__ = ["DcplDatabase"]
