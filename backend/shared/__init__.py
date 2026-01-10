"""
Shared database module for supermarket microservices.

This module provides:
- Database configuration and settings
- SQLAlchemy models for all entities
- Database connection utilities and session management

Usage:
    from shared import get_db, Supermarket, Product, Customer, Purchase, PurchaseItem
    from shared.config import get_database_settings
    from shared.connection import get_db_session, init_db
"""

# Configuration
from .config import (
    DatabaseSettings,
    get_database_settings,
    get_database_url,
)

# Database connection utilities
from .connection import (
    create_db_engine,
    get_engine,
    reset_engine,
    get_session_factory,
    get_db,
    get_db_session,
    init_db,
    drop_db,
)

# SQLAlchemy models
from .models import (
    Base,
    Supermarket,
    Product,
    Customer,
    Purchase,
    PurchaseItem,
)

# Logging utilities
from .logging_config import (
    setup_logging,
    get_logger,
    RequestLogger,
    ServiceFormatter,
)

__all__ = [
    # Config
    "DatabaseSettings",
    "get_database_settings",
    "get_database_url",
    # Connection
    "create_db_engine",
    "get_engine",
    "reset_engine",
    "get_session_factory",
    "get_db",
    "get_db_session",
    "init_db",
    "drop_db",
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
