from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all ReliefNet AI models."""


def create_configured_engine() -> AsyncEngine:
    """Create the SQLAlchemy async engine with safe validation and pooler settings."""
    try:
        db_url = settings.effective_database_url
    except ValueError as exc:
        # Surface clear, secret-free diagnostic error during startup
        raise RuntimeError(str(exc)) from None

    connect_args: dict = {}
    if db_url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    elif db_url.startswith("postgresql+asyncpg://"):
        # Disable prepared statement cache for Supabase PgBouncer Transaction Pooler (port 6543)
        # and enforce TLS encryption for remote Supabase connections.
        is_local = "@localhost" in db_url or "@127.0.0.1" in db_url
        connect_args = {"statement_cache_size": 0}
        if not is_local:
            connect_args["ssl"] = "require"

    return create_async_engine(
        db_url,
        echo=False,
        future=True,
        pool_pre_ping=True,
        connect_args=connect_args,
    )


engine = create_configured_engine()

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session per request."""
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    """Create all database tables if they do not exist."""
    import app.models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
