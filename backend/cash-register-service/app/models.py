"""
Cash Register Service - Database Models

This service uses the shared database module for all models and utilities.
Import from shared module (available via PYTHONPATH in Docker).
"""

# Import from shared module
from shared import (
    # Database utilities
    get_db,
    get_db_session,
    get_engine,
    get_session_factory,
    init_db,
    Base,
    # Models
    Supermarket,
    Product,
    Customer,
    Purchase,
    PurchaseItem,
)

# Re-export for convenience
__all__ = [
    "get_db",
    "get_db_session",
    "get_engine",
    "get_session_factory",
    "init_db",
    "Base",
    "Supermarket",
    "Product",
    "Customer",
    "Purchase",
    "PurchaseItem",
]

