"""
Shared pytest fixtures for all test modules.

Session fixture: applies Alembic migrations once against the test database.
Function fixture: wraps each test in a transaction that is rolled back on teardown,
so tests are isolated from each other without needing to truncate tables.
"""
import asyncio

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from alembic import command
from alembic.config import Config

from settings import settings

TEST_DATABASE_URL = settings.asyncpg_database_url.replace("/ac", "/ac_test")


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session", autouse=True)
def apply_migrations():
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", TEST_DATABASE_URL)
    command.upgrade(cfg, "head")


@pytest_asyncio.fixture
async def db(apply_migrations):
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.connect() as conn:
        await conn.begin()
        async with async_session(bind=conn) as session:
            yield session
            await session.rollback()

    await engine.dispose()
