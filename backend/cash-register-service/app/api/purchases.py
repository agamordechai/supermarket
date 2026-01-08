"""
Purchases API Router
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.models import get_db
from app.schemas import (
    PurchaseCreate,
    PurchaseResponse,
    PurchaseListResponse,
)
from app.services import PurchaseService

router = APIRouter(prefix="/purchases", tags=["purchases"])


def get_purchase_service(db: Session = Depends(get_db)) -> PurchaseService:
    """Dependency to get purchase service instance."""
    return PurchaseService(db)


@router.get("", response_model=PurchaseListResponse)
def list_purchases(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    supermarket_id: Optional[int] = Query(None, description="Filter by supermarket"),
    customer_id: Optional[int] = Query(None, description="Filter by customer"),
    start_date: Optional[datetime] = Query(None, description="Filter from date"),
    end_date: Optional[datetime] = Query(None, description="Filter to date"),
    service: PurchaseService = Depends(get_purchase_service),
):
    """List all purchases with pagination and optional filtering."""
    purchases, total = service.list_purchases(
        skip=skip,
        limit=limit,
        supermarket_id=supermarket_id,
        customer_id=customer_id,
        start_date=start_date,
        end_date=end_date,
    )

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )


@router.get("/{purchase_id}", response_model=PurchaseResponse)
def get_purchase(
    purchase_id: int,
    service: PurchaseService = Depends(get_purchase_service),
):
    """Get a purchase by ID with all items."""
    purchase = service.get_purchase_with_items(purchase_id)
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")

    return service.build_purchase_response(purchase)


@router.post("", response_model=PurchaseResponse, status_code=201)
def create_purchase(
    purchase_in: PurchaseCreate,
    service: PurchaseService = Depends(get_purchase_service),
):
    """
    Create a new purchase transaction.

    This endpoint simulates a cash register transaction:
    - Validates supermarket and customer exist
    - Validates all products exist
    - Calculates prices and totals
    - Creates the purchase and all items
    """
    try:
        return service.create_purchase(purchase_in)
    except ValueError as e:
        error_message = str(e)
        if "not found" in error_message.lower():
            raise HTTPException(status_code=404, detail=error_message)
        raise HTTPException(status_code=400, detail=error_message)


@router.delete("/{purchase_id}", status_code=204)
def delete_purchase(
    purchase_id: int,
    service: PurchaseService = Depends(get_purchase_service),
):
    """Delete a purchase and all its items."""
    if not service.delete_purchase(purchase_id):
        raise HTTPException(status_code=404, detail="Purchase not found")
    return None


@router.get("/customer/{customer_id}/history", response_model=PurchaseListResponse)
def get_customer_purchase_history(
    customer_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    service: PurchaseService = Depends(get_purchase_service),
):
    """Get purchase history for a specific customer."""
    purchases, total, customer_exists = service.get_customer_purchase_history(
        customer_id=customer_id, skip=skip, limit=limit
    )

    if not customer_exists:
        raise HTTPException(status_code=404, detail="Customer not found")

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )


@router.get("/supermarket/{supermarket_id}/transactions", response_model=PurchaseListResponse)
def get_supermarket_transactions(
    supermarket_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    service: PurchaseService = Depends(get_purchase_service),
):
    """Get all transactions for a specific supermarket."""
    purchases, total, supermarket_exists = service.get_supermarket_transactions(
        supermarket_id=supermarket_id,
        skip=skip,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
    )

    if not supermarket_exists:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )
