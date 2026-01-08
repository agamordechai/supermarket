"""
Supermarkets API Router
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.models import get_db, Supermarket
from app.schemas import (
    SupermarketCreate,
    SupermarketUpdate,
    SupermarketResponse,
    SupermarketListResponse,
)

router = APIRouter(prefix="/supermarkets", tags=["supermarkets"])


@router.get("", response_model=SupermarketListResponse)
def list_supermarkets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """List all supermarkets with pagination."""
    total = db.query(Supermarket).count()
    supermarkets = db.query(Supermarket).offset(skip).limit(limit).all()
    return SupermarketListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=supermarkets,
    )


@router.get("/{supermarket_id}", response_model=SupermarketResponse)
def get_supermarket(
    supermarket_id: int,
    db: Session = Depends(get_db),
):
    """Get a supermarket by ID."""
    supermarket = db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.get("/by-code/{code}", response_model=SupermarketResponse)
def get_supermarket_by_code(
    code: str,
    db: Session = Depends(get_db),
):
    """Get a supermarket by its external code (e.g., SMKT001)."""
    supermarket = db.query(Supermarket).filter(Supermarket.supermarket_id == code).first()
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")
    return supermarket


@router.post("", response_model=SupermarketResponse, status_code=201)
def create_supermarket(
    supermarket_in: SupermarketCreate,
    db: Session = Depends(get_db),
):
    """Create a new supermarket."""
    # Check if supermarket_id already exists
    existing = db.query(Supermarket).filter(
        Supermarket.supermarket_id == supermarket_in.supermarket_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Supermarket with ID '{supermarket_in.supermarket_id}' already exists"
        )

    supermarket = Supermarket(
        supermarket_id=supermarket_in.supermarket_id,
        name=supermarket_in.name,
        location=supermarket_in.location,
    )
    db.add(supermarket)
    db.commit()
    db.refresh(supermarket)
    return supermarket


@router.put("/{supermarket_id}", response_model=SupermarketResponse)
def update_supermarket(
    supermarket_id: int,
    supermarket_in: SupermarketUpdate,
    db: Session = Depends(get_db),
):
    """Update a supermarket."""
    supermarket = db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    update_data = supermarket_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(supermarket, field, value)

    db.commit()
    db.refresh(supermarket)
    return supermarket


@router.delete("/{supermarket_id}", status_code=204)
def delete_supermarket(
    supermarket_id: int,
    db: Session = Depends(get_db),
):
    """Delete a supermarket."""
    supermarket = db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    db.delete(supermarket)
    db.commit()
    return None

