"""
Database connection utilities and session management.
"""
import logging
from contextlib import contextmanager
from typing import Generator, Optional

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool

from .config import get_database_url, get_database_settings

# Setup logger for this module
logger = logging.getLogger("shared.connection")


def create_db_engine(database_url: str = None, echo: bool = None):
    """
    Create a SQLAlchemy engine with connection pooling.

    Args:
        database_url: Database connection URL. If None, uses config.
        echo: Whether to echo SQL statements. If None, uses config.

    Returns:
        SQLAlchemy Engine instance.
    """
    settings = get_database_settings()

    if database_url is None:
        database_url = get_database_url()

    if echo is None:
        echo = settings.echo_sql

    logger.info(f"Creating database engine: host={settings.postgres_host}, db={settings.postgres_db}")

    return create_engine(
        database_url,
        poolclass=QueuePool,
        pool_size=settings.pool_size,
        max_overflow=settings.max_overflow,
        pool_timeout=settings.pool_timeout,
        pool_recycle=settings.pool_recycle,
        echo=echo,
    )


# Default engine instance
_engine: Optional[Engine] = None


def get_engine() -> Engine:
    """Get or create the default database engine."""
    global _engine
    if _engine is None:
        _engine = create_db_engine()
    return _engine


def reset_engine() -> None:
    """Reset the engine (useful for testing)."""
    global _engine
    if _engine is not None:
        _engine.dispose()
        _engine = None


# Session factory
_SessionLocal = None


def get_session_factory() -> sessionmaker:
    """Get or create the session factory."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=get_engine()
        )
    return _SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency for database sessions.

    Yields:
        Database session that will be automatically closed.

    Usage:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    SessionLocal = get_session_factory()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_db_session() -> Generator[Session, None, None]:
    """
    Context manager for database sessions.

    Usage:
        with get_db_session() as db:
            db.query(Item).all()
    """
    SessionLocal = get_session_factory()
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    """Initialize database tables."""
    logger.info("Initializing database tables")
    from .models import Base
    Base.metadata.create_all(bind=get_engine())
    logger.info("Database tables initialized successfully")


def drop_db():
    """Drop all database tables."""
    logger.warning("Dropping all database tables")
    from .models import Base
    Base.metadata.drop_all(bind=get_engine())
    logger.info("Database tables dropped")

