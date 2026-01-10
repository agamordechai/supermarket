"""
Shared database configuration and models for supermarket microservices.

This module re-exports from the modular structure for backward compatibility.
New code should import directly from the specific modules:
    - shared.config for configuration
    - shared.connection for database utilities
    - shared.models for SQLAlchemy models
"""

# Re-export everything for backward compatibility
from .config import (
    DatabaseSettings,
    get_database_settings,
    get_database_url,
)

from .connection import (
    create_db_engine,
    get_engine,
    reset_engine,
    get_session_factory,
    get_db,
    get_db_session,
    init_db as create_tables,
    drop_db as drop_tables,
)

from .models import (
    Base,
    Supermarket,
    Product,
    Customer,
    Purchase,
    PurchaseItem,
)

from .logging_config import (
    setup_logging,
    get_logger,
    RequestLogger,
    ServiceFormatter,
)

# Legacy exports
DATABASE_URL = get_database_url()
engine = get_engine()
SessionLocal = get_session_factory()

__all__ = [
    # Config
    "DatabaseSettings",
    "get_database_settings",
    "get_database_url",
    "DATABASE_URL",
    # Connection
    "create_db_engine",
    "get_engine",
    "reset_engine",
    "get_session_factory",
    "get_db",
    "get_db_session",
    "create_tables",
    "drop_tables",
    "engine",
    "SessionLocal",
    # Models
    "Base",
    "Supermarket",
    "Product",
    "Customer",
    "Purchase",
    "PurchaseItem",
    # Logging
    "setup_logging",
    "get_logger",
    "RequestLogger",
    "ServiceFormatter",
]


