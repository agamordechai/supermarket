"""
Products API Router
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.models import get_db, Product
from app.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductListResponse)
def list_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = Query(None, description="Filter by category"),
    search: Optional[str] = Query(None, description="Search by product name"),
    db: Session = Depends(get_db),
):
    """List all products with pagination and optional filtering."""
    query = db.query(Product)

    if category:
        query = query.filter(Product.category == category)

    if search:
        query = query.filter(Product.product_name.ilike(f"%{search}%"))

    total = query.count()
    products = query.offset(skip).limit(limit).all()

    return ProductListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=products,
    )


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    """Get a product by ID."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.get("/by-name/{product_name}", response_model=ProductResponse)
def get_product_by_name(
    product_name: str,
    db: Session = Depends(get_db),
):
    """Get a product by name."""
    product = db.query(Product).filter(
        Product.product_name == product_name.lower().strip()
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(
    product_in: ProductCreate,
    db: Session = Depends(get_db),
):
    """Create a new product."""
    # Normalize product name
    product_name = product_in.product_name.lower().strip()

    # Check if product already exists
    existing = db.query(Product).filter(Product.product_name == product_name).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail=f"Product '{product_name}' already exists"
        )

    product = Product(
        product_name=product_name,
        unit_price=product_in.unit_price,
        description=product_in.description,
        category=product_in.category,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_in: ProductUpdate,
    db: Session = Depends(get_db),
):
    """Update a product."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = product_in.model_dump(exclude_unset=True)

    # Normalize product name if provided
    if "product_name" in update_data and update_data["product_name"]:
        update_data["product_name"] = update_data["product_name"].lower().strip()
        # Check for duplicate name
        existing = db.query(Product).filter(
            Product.product_name == update_data["product_name"],
            Product.id != product_id
        ).first()
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Product '{update_data['product_name']}' already exists"
            )

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    """Delete a product."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()
    return None


@router.get("/categories/list", response_model=list[str])
def list_categories(db: Session = Depends(get_db)):
    """List all unique product categories."""
    categories = db.query(Product.category).filter(
        Product.category.isnot(None)
    ).distinct().all()
    return [c[0] for c in categories if c[0]]

