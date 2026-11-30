from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
import os
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy.pool import NullPool
from app.config import settings

def _engine_args(url: str) -> tuple[str, dict]:
    """Accept hosted Postgres URLs (postgres://...?sslmode=require) and adapt them for asyncpg."""
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = "postgresql+asyncpg://" + url[len(prefix):]
    if not url.startswith("postgresql+asyncpg://"):
        return url, {"pool_size": settings.DATABASE_POOL_SIZE, "max_overflow": settings.DATABASE_MAX_OVERFLOW}
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    ssl = query.pop("sslmode", None)
    query.pop("channel_binding", None)
    url = urlunsplit(parts._replace(query=urlencode(query)))
    connect_args = {"ssl": "require"} if ssl and ssl != "disable" else {}
    if os.getenv("VERCEL"):
        # Serverless: no long-lived pool, and no prepared-statement cache (works with PgBouncer poolers).
        connect_args["statement_cache_size"] = 0
        return url, {"poolclass": NullPool, "connect_args": connect_args}
    return url, {"pool_size": settings.DATABASE_POOL_SIZE, "max_overflow": settings.DATABASE_MAX_OVERFLOW, "connect_args": connect_args}


_url, _kwargs = _engine_args(settings.DATABASE_URL)
engine = create_async_engine(_url, echo=settings.DEBUG, **_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
