"""
Purchases API Router
"""
from datetime import datetime, timezone
from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import Optional

from app.models import get_db, Purchase, PurchaseItem, Product, Customer, Supermarket
from app.schemas import (
    PurchaseCreate,
    PurchaseResponse,
    PurchaseSummary,
    PurchaseListResponse,
    PurchaseItemResponse,
)

router = APIRouter(prefix="/purchases", tags=["purchases"])


@router.get("", response_model=PurchaseListResponse)
def list_purchases(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    supermarket_id: Optional[int] = Query(None, description="Filter by supermarket"),
    customer_id: Optional[int] = Query(None, description="Filter by customer"),
    start_date: Optional[datetime] = Query(None, description="Filter from date"),
    end_date: Optional[datetime] = Query(None, description="Filter to date"),
    db: Session = Depends(get_db),
):
    """List all purchases with pagination and optional filtering."""
    query = db.query(Purchase)

    if supermarket_id:
        query = query.filter(Purchase.supermarket_id == supermarket_id)

    if customer_id:
        query = query.filter(Purchase.customer_id == customer_id)

    if start_date:
        query = query.filter(Purchase.timestamp >= start_date)

    if end_date:
        query = query.filter(Purchase.timestamp <= end_date)

    total = query.count()
    purchases = query.order_by(Purchase.timestamp.desc()).offset(skip).limit(limit).all()

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )


@router.get("/{purchase_id}", response_model=PurchaseResponse)
def get_purchase(
    purchase_id: int,
    db: Session = Depends(get_db),
):
    """Get a purchase by ID with all items."""
    purchase = db.query(Purchase).options(
        joinedload(Purchase.items).joinedload(PurchaseItem.product)
    ).filter(Purchase.id == purchase_id).first()

    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")

    # Build response with product names
    items = []
    for item in purchase.items:
        items.append(PurchaseItemResponse(
            id=item.id,
            purchase_id=item.purchase_id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            subtotal=item.subtotal,
            product_name=item.product.product_name if item.product else None,
        ))

    return PurchaseResponse(
        id=purchase.id,
        supermarket_id=purchase.supermarket_id,
        customer_id=purchase.customer_id,
        timestamp=purchase.timestamp,
        total_amount=purchase.total_amount,
        created_at=purchase.created_at,
        items=items,
    )


@router.post("", response_model=PurchaseResponse, status_code=201)
def create_purchase(
    purchase_in: PurchaseCreate,
    db: Session = Depends(get_db),
):
    """
    Create a new purchase transaction.

    This endpoint simulates a cash register transaction:
    - Validates supermarket and customer exist
    - Validates all products exist
    - Calculates prices and totals
    - Creates the purchase and all items
    """
    # Validate supermarket exists
    supermarket = db.query(Supermarket).filter(
        Supermarket.id == purchase_in.supermarket_id
    ).first()
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    # Validate customer exists
    customer = db.query(Customer).filter(
        Customer.id == purchase_in.customer_id
    ).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    # Validate items are provided
    if not purchase_in.items:
        raise HTTPException(status_code=400, detail="At least one item is required")

    # Fetch all products and validate
    product_ids = [item.product_id for item in purchase_in.items]
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    products_dict = {p.id: p for p in products}

    # Check all products exist
    missing_products = set(product_ids) - set(products_dict.keys())
    if missing_products:
        raise HTTPException(
            status_code=404,
            detail=f"Products not found: {list(missing_products)}"
        )

    # Use provided timestamp or current time
    timestamp = purchase_in.timestamp or datetime.now(timezone.utc)

    # Calculate total and create purchase items
    total_amount = Decimal("0.00")
    purchase_items = []

    for item_in in purchase_in.items:
        product = products_dict[item_in.product_id]
        unit_price = product.unit_price
        subtotal = unit_price * item_in.quantity
        total_amount += subtotal

        purchase_items.append({
            "product_id": item_in.product_id,
            "quantity": item_in.quantity,
            "unit_price": unit_price,
            "subtotal": subtotal,
        })

    # Create purchase
    purchase = Purchase(
        supermarket_id=purchase_in.supermarket_id,
        customer_id=purchase_in.customer_id,
        timestamp=timestamp,
        total_amount=total_amount,
    )
    db.add(purchase)
    db.flush()  # Get the purchase ID

    # Create purchase items
    items_response = []
    for item_data in purchase_items:
        purchase_item = PurchaseItem(
            purchase_id=purchase.id,
            product_id=item_data["product_id"],
            quantity=item_data["quantity"],
            unit_price=item_data["unit_price"],
            subtotal=item_data["subtotal"],
        )
        db.add(purchase_item)
        db.flush()

        product = products_dict[item_data["product_id"]]
        items_response.append(PurchaseItemResponse(
            id=purchase_item.id,
            purchase_id=purchase.id,
            product_id=item_data["product_id"],
            quantity=item_data["quantity"],
            unit_price=item_data["unit_price"],
            subtotal=item_data["subtotal"],
            product_name=product.product_name,
        ))

    db.commit()
    db.refresh(purchase)

    return PurchaseResponse(
        id=purchase.id,
        supermarket_id=purchase.supermarket_id,
        customer_id=purchase.customer_id,
        timestamp=purchase.timestamp,
        total_amount=purchase.total_amount,
        created_at=purchase.created_at,
        items=items_response,
    )


@router.delete("/{purchase_id}", status_code=204)
def delete_purchase(
    purchase_id: int,
    db: Session = Depends(get_db),
):
    """Delete a purchase and all its items."""
    purchase = db.query(Purchase).filter(Purchase.id == purchase_id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")

    db.delete(purchase)
    db.commit()
    return None


@router.get("/customer/{customer_id}/history", response_model=PurchaseListResponse)
def get_customer_purchase_history(
    customer_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Get purchase history for a specific customer."""
    # Validate customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    query = db.query(Purchase).filter(Purchase.customer_id == customer_id)
    total = query.count()
    purchases = query.order_by(Purchase.timestamp.desc()).offset(skip).limit(limit).all()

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
    db: Session = Depends(get_db),
):
    """Get all transactions for a specific supermarket."""
    # Validate supermarket exists
    supermarket = db.query(Supermarket).filter(Supermarket.id == supermarket_id).first()
    if not supermarket:
        raise HTTPException(status_code=404, detail="Supermarket not found")

    query = db.query(Purchase).filter(Purchase.supermarket_id == supermarket_id)

    if start_date:
        query = query.filter(Purchase.timestamp >= start_date)
    if end_date:
        query = query.filter(Purchase.timestamp <= end_date)

    total = query.count()
    purchases = query.order_by(Purchase.timestamp.desc()).offset(skip).limit(limit).all()

    return PurchaseListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=purchases,
    )

