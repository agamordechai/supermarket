"""
Cash Register Service - API Routes
"""
from app.api.supermarkets import router as supermarkets_router
from app.api.products import router as products_router
from app.api.customers import router as customers_router
from app.api.purchases import router as purchases_router

__all__ = [
    "supermarkets_router",
    "products_router",
    "customers_router",
    "purchases_router",
]

