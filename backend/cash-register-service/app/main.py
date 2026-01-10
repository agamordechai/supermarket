"""
Cash Register Service - FastAPI Application
"""
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.models import get_db
from app.api import (
    supermarkets_router,
    products_router,
    customers_router,
    purchases_router,
)

app = FastAPI(
    title="Cash Register Service",
    description="Cash register microservice for supermarket system",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(supermarkets_router, prefix="/api")
app.include_router(products_router, prefix="/api")
app.include_router(customers_router, prefix="/api")
app.include_router(purchases_router, prefix="/api")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "cash-register-service"}


@app.get("/health/db")
async def health_check_db(db: Session = Depends(get_db)):
    """Health check endpoint with database connectivity."""
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "service": "cash-register-service",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "cash-register-service",
            "database": f"error: {str(e)}"
        }


