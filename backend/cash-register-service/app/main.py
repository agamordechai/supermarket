"""
Cash Register Service - FastAPI Application
"""
import time
import logging
import sys
import os
from pathlib import Path
from fastapi import FastAPI, Depends, Request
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

# Add parent directory to path to import shared module
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
from shared.logging_config import setup_logging, get_logger

# Setup logging for this service
SERVICE_NAME = "cash-register-service"
# Get log level from environment variable (defaults to INFO)
log_level_name = os.getenv("LOG_LEVEL", "INFO").upper()
log_level = getattr(logging, log_level_name, logging.INFO)

# Enable file logging - logs will be written to /app/{service-name}/logs/
# This path works both locally and in Docker (with volume mount)
log_dir = Path("/app") / SERVICE_NAME / "logs"
try:
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file_path = str(log_dir / f"{SERVICE_NAME}.log")
    log_to_file = True
except (PermissionError, OSError) as e:
    # Fallback: try local path if /app doesn't exist (running locally without Docker)
    log_dir = Path(__file__).resolve().parent.parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file_path = str(log_dir / f"{SERVICE_NAME}.log")
    log_to_file = True

logger = setup_logging(
    SERVICE_NAME,
    level=log_level,
    log_to_file=log_to_file,
    log_file_path=log_file_path
)
logger.info(f"Logging initialized with level: {log_level_name}")
logger.info(f"Log file: {log_file_path}")

app = FastAPI(
    title="Cash Register Service",
    description="Cash register microservice for supermarket system",
    version="1.0.0",
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware to log all incoming requests and their responses."""
    start_time = time.time()

    # Log incoming request
    logger.info(
        f"Incoming request: {request.method} {request.url.path} | "
        f"Client: {request.client.host if request.client else 'unknown'}"
    )

    # Process request
    response = await call_next(request)

    # Calculate duration
    duration = (time.time() - start_time) * 1000

    # Log response
    logger.info(
        f"Request completed: {request.method} {request.url.path} | "
        f"Status: {response.status_code} | Duration: {duration:.2f}ms"
    )

    return response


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

logger.info(f"{SERVICE_NAME} started successfully")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    logger.debug("Health check requested")
    return {"status": "healthy", "service": "cash-register-service"}


@app.get("/health/db")
async def health_check_db(db: Session = Depends(get_db)):
    """Health check endpoint with database connectivity."""
    try:
        db.execute(text("SELECT 1"))
        logger.debug("Database health check passed")
        return {
            "status": "healthy",
            "service": "cash-register-service",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "service": "cash-register-service",
            "database": f"error: {str(e)}"
        }


