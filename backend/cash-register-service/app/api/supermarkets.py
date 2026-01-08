"""
Supermarkets API Router
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.models import get_db
from app.schemas import (
    SupermarketCreate,
    SupermarketUpdate,
    SupermarketResponse,
    SupermarketListResponse,
)
from app.services import SupermarketService

router = APIRouter(prefix="/supermarkets", tags=["supermarkets"])


def get_supermarket_service(db: Session = Depends(get_db)) -> SupermarketService:
    """Dependency to get supermarket service instance."""
    return SupermarketService(db)


@router.get("", response_model=SupermarketListResponse)
def list_supermarkets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: SupermarketService = Depends(get_supermarket_service),
):
    """List all supermarkets with pagination."""
    supermarkets, total = service.list_supermarkets(skip=skip, limit=limit)
    return SupermarketListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=supermarkets,
    )


@router.get("/{supermarket_id}", response_model=SupermarketResponse)
def get_supermarket(
    supermarket_id: int,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """Get a supermarket by ID."""
    supermarket = service.get_supermarket_by_id(supermarket_id)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.get("/by-code/{code}", response_model=SupermarketResponse)
def get_supermarket_by_code(
    code: str,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """Get a supermarket by its external code (e.g., SMKT001)."""
    supermarket = service.get_supermarket_by_code(code)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.post("", response_model=SupermarketResponse, status_code=201)
def create_supermarket(
    supermarket_in: SupermarketCreate,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """Create a new supermarket."""
    try:
        supermarket = service.create_supermarket(supermarket_in)
        return supermarket
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/{supermarket_id}", response_model=SupermarketResponse)
def update_supermarket(
    supermarket_id: int,
    supermarket_in: SupermarketUpdate,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """Update a supermarket."""
    supermarket = service.update_supermarket(supermarket_id, supermarket_in)
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.delete("/{supermarket_id}", status_code=204)
def delete_supermarket(
    supermarket_id: int,
    service: SupermarketService = Depends(get_supermarket_service),
):
    """Delete a supermarket."""
    if not service.delete_supermarket(supermarket_id):
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return None

